#!/usr/bin/env -S cargo +nightly -Zscript
---cargo
[package]
edition = "2021"

[profile.dev]
opt-level = 3
debug-assertions = false
overflow-checks = false
codegen-units = 1
lto = "fat"
incremental = false
panic = "abort"
---
// tfwr_sim.rs - The Farmer Was Replaced, reimplemented as a headless one-file Rust harness.
//
// This is a port of the game's own code (decompiled Core.dll / Utils.dll), not an approximation:
// the tokenizer, parser, tree-walking interpreter (each drone's program runs as plain recursion on a
// stack of its own, a fiber, and steps out to the scheduler exactly where the game's C# iterators
// yield),
// per-drone op counting, Execution.Execute scheduling loop, Simulation timers, Farm, grid, drones,
// plants (grass, bush, tree, carrot, pumpkin, sunflower, cactus), mazes, the dinosaur hat, water,
// fertilizer, power, polyculture, unlocks and System.Random are translated function by function.
// Function and variable names follow the C# so the two can be compared side by side.
//
// Run it as a script from the save folder (nightly Rust, no crates; cargo builds it once into its
// own cache, not next to this file):
//     cargo +nightly -Zscript path/to/tfwr_sim.rs cactus.py --seeds 8 --quiet
//     cargo +nightly -Zscript path/to/tfwr_sim.rs cactus.py cactus_new.py --seed 1 --seeds 8 --quiet
//     cargo +nightly -Zscript path/to/tfwr_sim.rs pumpkins.py --item pumpkin --seed 7
//     cargo +nightly -Zscript path/to/tfwr_sim.rs --help
// It reads unlock levels and items from save.json next to the script it runs.
//
// Not ported (the script stops with an error if it reaches one): the mining DLC (dig, push, place,
// hover, prospect_*, jump, bamboo, rice, dynamite, mushrooms, underground world generation),
// simulate() and leaderboard_run() called from a script (a leaderboard attempt is run from the
// command line instead: --leaderboard, or give the launcher script), the "feature not unlocked yet" checks on language keywords, and
// anything that is only visual or audio. The farm starts as a freshly generated field.
#![allow(dead_code, unused_variables, unused_mut, unused_assignments, non_snake_case, non_upper_case_globals)]
#![allow(clippy::all)]

use std::cell::{Cell, RefCell};
use std::collections::{HashMap, HashSet, VecDeque};
use std::rc::Rc;

type R<T> = Result<T, String>;

/// FxHash (rustc's hasher): far cheaper than the default SipHash for the short keys of variable
/// tables and dict indexes. Only lookups use it; iteration order comes from insertion order.
#[derive(Default, Clone, Copy)]
struct Fx(u64);
impl std::hash::Hasher for Fx {
    #[inline]
    fn write(&mut self, bytes: &[u8]) {
        let mut b = bytes;
        while b.len() >= 8 {
            self.add(u64::from_le_bytes(b[..8].try_into().unwrap()));
            b = &b[8..];
        }
        if b.len() >= 4 {
            self.add(u32::from_le_bytes(b[..4].try_into().unwrap()) as u64);
            b = &b[4..];
        }
        for &x in b {
            self.add(x as u64);
        }
    }
    #[inline]
    fn write_u8(&mut self, i: u8) {
        self.add(i as u64);
    }
    #[inline]
    fn write_u32(&mut self, i: u32) {
        self.add(i as u64);
    }
    #[inline]
    fn write_u64(&mut self, i: u64) {
        self.add(i);
    }
    #[inline]
    fn write_usize(&mut self, i: usize) {
        self.add(i as u64);
    }
    #[inline]
    fn finish(&self) -> u64 {
        self.0
    }
}
impl Fx {
    #[inline]
    fn add(&mut self, w: u64) {
        self.0 = (self.0.rotate_left(5) ^ w).wrapping_mul(0x51_7c_c1_b7_27_22_0a_95);
    }
}
type FxBuild = std::hash::BuildHasherDefault<Fx>;
type FxMap<K, V> = HashMap<K, V, FxBuild>;

thread_local! {
    static NAMES: RefCell<HashSet<Rc<str>, FxBuild>> = RefCell::new(HashSet::default());
}
/// The one shared copy of a name. Every name that reaches a variable table is interned (the parser
/// interns identifiers; builtins and `__name__` are interned where they are registered), so the
/// tables can key on the string's address instead of hashing and comparing its text.
fn intern(s: &str) -> Rc<str> {
    NAMES.with(|n| {
        let mut n = n.borrow_mut();
        if let Some(r) = n.get(s) {
            return r.clone();
        }
        let r: Rc<str> = Rc::from(s);
        n.insert(r.clone());
        r
    })
}
#[inline]
fn name_key(name: &str) -> usize {
    name.as_ptr() as usize
}
#[inline]
fn bloom_bit(key: usize) -> u64 {
    1u64 << (((key >> 4) ^ (key >> 10)) & 63)
}

/// Every drone's program runs on a stack of its own, so the interpreter can be plain recursion
/// that steps out to the scheduler wherever the game's iterators would yield, without a heap
/// coroutine per syntax node. Windows has fibers for this; elsewhere each drone gets a thread and
/// the two take turns (correct, only slower).
mod stacks {
    #[cfg(windows)]
    mod imp {
        use std::cell::Cell;
        use std::ffi::c_void;
        #[link(name = "kernel32")]
        extern "system" {
            fn ConvertThreadToFiber(param: *mut c_void) -> *mut c_void;
            fn CreateFiberEx(commit: usize, reserve: usize, flags: u32, start: extern "system" fn(*mut c_void), param: *mut c_void) -> *mut c_void;
            fn SwitchToFiber(fiber: *mut c_void);
            fn DeleteFiber(fiber: *mut c_void);
        }
        thread_local! {
            /// the scheduler's own fiber on this thread
            static MAIN: Cell<*mut c_void> = const { Cell::new(std::ptr::null_mut()) };
        }
        struct Start {
            body: Option<Box<dyn FnOnce()>>,
            done: Cell<bool>,
        }
        pub struct Stack {
            fiber: *mut c_void,
            start: *mut Start,
        }
        extern "system" fn trampoline(p: *mut c_void) {
            let start = p as *mut Start;
            let body = unsafe { (*start).body.take() };
            if let Some(body) = body {
                body();
            }
            unsafe { (*start).done.set(true) };
            // A fiber must never return: that would end the thread.
            loop {
                suspend();
            }
        }
        impl Stack {
            pub fn new(body: Box<dyn FnOnce()>) -> Stack {
                MAIN.with(|m| {
                    if m.get().is_null() {
                        let f = unsafe { ConvertThreadToFiber(std::ptr::null_mut()) };
                        assert!(!f.is_null(), "ConvertThreadToFiber failed");
                        m.set(f);
                    }
                });
                let start = Box::into_raw(Box::new(Start { body: Some(body), done: Cell::new(false) }));
                // The interpreter recurses with the script's call depth: reserve a deep stack
                // (address space only; pages are committed as they are touched).
                let fiber = unsafe { CreateFiberEx(64 << 10, 256 << 20, 0, trampoline, start as *mut c_void) };
                assert!(!fiber.is_null(), "CreateFiberEx failed");
                Stack { fiber, start }
            }
            /// Runs the program until it calls suspend() or ends.
            pub fn resume(&self) {
                unsafe { SwitchToFiber(self.fiber) };
            }
            pub fn done(&self) -> bool {
                unsafe { (*self.start).done.get() }
            }
        }
        impl Drop for Stack {
            fn drop(&mut self) {
                // Whatever an unfinished program still holds on its stack is leaked, not dropped.
                unsafe {
                    DeleteFiber(self.fiber);
                    drop(Box::from_raw(self.start));
                }
            }
        }
        /// Called by a running program: back to the scheduler.
        pub fn suspend() {
            let main = MAIN.with(|m| m.get());
            unsafe { SwitchToFiber(main) };
        }
    }

    #[cfg(not(windows))]
    mod imp {
        use std::cell::RefCell;
        use std::sync::{Arc, Condvar, Mutex};
        /// whose turn it is: false the scheduler's, true the program's
        struct Baton {
            turn: Mutex<(bool, bool)>, // (program's turn, program done)
            cv: Condvar,
        }
        struct SendBox(Box<dyn FnOnce()>);
        unsafe impl Send for SendBox {}
        thread_local! {
            static CURRENT: RefCell<Option<Arc<Baton>>> = const { RefCell::new(None) };
        }
        pub struct Stack {
            baton: Arc<Baton>,
            thread: RefCell<Option<std::thread::JoinHandle<()>>>,
        }
        impl Stack {
            pub fn new(body: Box<dyn FnOnce()>) -> Stack {
                let baton = Arc::new(Baton { turn: Mutex::new((false, false)), cv: Condvar::new() });
                let b = baton.clone();
                let body = SendBox(body);
                let thread = std::thread::Builder::new()
                    .stack_size(256 << 20)
                    .spawn(move || {
                        let body = body;
                        {
                            let mut t = b.turn.lock().unwrap();
                            while !t.0 {
                                t = b.cv.wait(t).unwrap();
                            }
                        }
                        CURRENT.with(|c| *c.borrow_mut() = Some(b.clone()));
                        (body.0)();
                        let mut t = b.turn.lock().unwrap();
                        *t = (false, true);
                        b.cv.notify_all();
                    })
                    .expect("cannot start a drone thread");
                Stack { baton, thread: RefCell::new(Some(thread)) }
            }
            pub fn resume(&self) {
                let done = {
                    let mut t = self.baton.turn.lock().unwrap();
                    if t.1 {
                        return;
                    }
                    t.0 = true;
                    self.baton.cv.notify_all();
                    while t.0 {
                        t = self.baton.cv.wait(t).unwrap();
                    }
                    t.1
                };
                if done {
                    // Wait for the thread to end before the scheduler goes on: its thread-local
                    // caches (scopes, code, builtins) hold Rcs shared with the run, and dropping
                    // them while the scheduler runs races on their counts and corrupts the heap.
                    if let Some(h) = self.thread.borrow_mut().take() {
                        let _ = h.join();
                    }
                }
            }
            pub fn done(&self) -> bool {
                self.baton.turn.lock().unwrap().1
            }
        }
        impl Drop for Stack {
            fn drop(&mut self) {
                // An unfinished program's thread stays parked forever; it holds nothing shared.
                if self.done() {
                    if let Some(t) = self.thread.borrow_mut().take() {
                        let _ = t.join();
                    }
                }
            }
        }
        pub fn suspend() {
            let b = CURRENT.with(|c| c.borrow().clone()).expect("suspend outside a drone");
            let mut t = b.turn.lock().unwrap();
            t.0 = false;
            b.cv.notify_all();
            while !t.0 {
                t = b.cv.wait(t).unwrap();
            }
        }
    }
    pub use imp::{suspend, Stack};
}

/// Small-block allocator: the interpreter makes millions of short-lived allocations per run (one
/// boxed coroutine per node it evaluates), and the Windows heap spends about half of all run time
/// on them. Blocks up to 8 KiB come from per-thread free lists of size classes, carved from 4 MiB
/// regions that are never handed back; anything bigger goes to the system allocator.
/// A block freed on another thread joins that thread's list, which is fine: memory is memory.
mod pool {
    use std::alloc::{GlobalAlloc, Layout, System};
    use std::cell::UnsafeCell;
    // 16-byte classes up to 512 bytes, then 256-byte classes up to 8 KiB (a node's coroutine is
    // several hundred bytes to a few KiB).
    const CLASSES: usize = 62;
    const MAX: usize = 8192;
    struct Lists {
        free: [*mut u8; CLASSES],
        /// the part of the current region no block has been carved from yet
        cur: *mut u8,
        end: *mut u8,
        /// set once this thread has looked for an ended thread's lists to take over (see Heir)
        adopted: bool,
    }
    thread_local! {
        static LISTS: UnsafeCell<Lists> = const { UnsafeCell::new(Lists { free: [std::ptr::null_mut(); CLASSES], cur: std::ptr::null_mut(), end: std::ptr::null_mut(), adopted: false }) };
        static HEIR: Heir = const { Heir };
    }
    /// The lists of threads that have ended, for the next new thread to take over. Every script of
    /// a comparison runs on worker threads of its own, and a thread's lists hold everything it
    /// ever carved (its syntax trees and compiled code included: ~50 MB after one reset run), so
    /// without this each compared script left that much per worker behind for good: 25 scripts x
    /// 4 seeds peaked at 4.9 GB, 50 at 9.5 GB, and a batch of mutants got the process killed.
    /// A fixed table, so that stashing allocates nothing; lists that do not fit are left behind
    /// as before.
    const STASH: usize = 256;
    struct Stash {
        n: usize,
        lists: [[usize; CLASSES + 2]; STASH],
    }
    static STASHED: std::sync::Mutex<Stash> = std::sync::Mutex::new(Stash { n: 0, lists: [[0; CLASSES + 2]; STASH] });
    /// Its destructor hands the thread's lists on. A thread registers it at its first small
    /// allocation, so before any other thread-local with a destructor, and destructors run in
    /// reverse order: the thread's caches have been freed into the lists by then.
    struct Heir;
    impl Drop for Heir {
        fn drop(&mut self) {
            let _ = LISTS.try_with(|cell| {
                let lists = unsafe { &mut *cell.get() };
                if lists.cur.is_null() && lists.free.iter().all(|p| p.is_null()) {
                    return;
                }
                if let Ok(mut s) = STASHED.lock() {
                    if s.n < STASH {
                        let n = s.n;
                        for c in 0..CLASSES {
                            s.lists[n][c] = lists.free[c] as usize;
                            lists.free[c] = std::ptr::null_mut();
                        }
                        s.lists[n][CLASSES] = lists.cur as usize;
                        s.lists[n][CLASSES + 1] = lists.end as usize;
                        lists.cur = std::ptr::null_mut();
                        lists.end = std::ptr::null_mut();
                        s.n = n + 1;
                    }
                }
            });
        }
    }
    /// A thread's first refill: take over an ended thread's lists if there are any.
    #[cold]
    unsafe fn adopt(lists: &mut Lists) {
        lists.adopted = true;
        let _ = HEIR.try_with(|_| ());
        if let Ok(mut s) = STASHED.lock() {
            if s.n > 0 {
                let n = s.n - 1;
                s.n = n;
                for c in 0..CLASSES {
                    let theirs = s.lists[n][c] as *mut u8;
                    if lists.free[c].is_null() {
                        lists.free[c] = theirs;
                    } else if !theirs.is_null() {
                        // (a block freed here before this thread's first refill) keep both: the
                        // stashed list goes after the end of this thread's short one
                        let mut p = lists.free[c];
                        loop {
                            let next = *(p as *mut *mut u8);
                            if next.is_null() {
                                break;
                            }
                            p = next;
                        }
                        *(p as *mut *mut u8) = theirs;
                    }
                }
                lists.cur = s.lists[n][CLASSES] as *mut u8;
                lists.end = s.lists[n][CLASSES + 1] as *mut u8;
            }
        }
    }
    pub struct Pool;
    #[inline(always)]
    fn class(l: &Layout) -> Option<usize> {
        let n = l.size();
        if n == 0 || n > MAX || l.align() > 16 {
            None
        } else if n <= 512 {
            Some((n - 1) >> 4)
        } else {
            Some(30 + ((n - 1) >> 8))
        }
    }
    /// Blocks are carved one at a time, as they are first needed, from regions that every size
    /// class shares, so a page is touched only once a block on it is used (carving a whole chunk
    /// per class touched megabytes for classes that hold a handful of blocks). On Linux a region
    /// is 2 MiB-aligned and asks for transparent huge pages: a worker thread's first run (its
    /// syntax trees, compiled code, the farm) faults in ~100 MB, one 4 KiB page at a time before.
    #[cold]
    unsafe fn refill(lists: &mut Lists, c: usize) -> *mut u8 {
        if !lists.adopted {
            adopt(lists);
            if !lists.free[c].is_null() {
                let p = lists.free[c];
                lists.free[c] = *(p as *mut *mut u8);
                return p;
            }
        }
        let size = if c < 32 { (c + 1) * 16 } else { (c - 29) << 8 };
        if (lists.end as usize) - (lists.cur as usize) < size {
            let r = region();
            if r.is_null() {
                return r;
            }
            lists.cur = r;
            lists.end = r.add(REGION);
        }
        let p = lists.cur;
        lists.cur = p.add(size);
        p
    }
    const REGION: usize = 4 << 20;
    #[cfg(target_os = "linux")]
    unsafe fn region() -> *mut u8 {
        extern "C" {
            fn mmap(addr: *mut u8, len: usize, prot: i32, flags: i32, fd: i32, off: i64) -> *mut u8;
            fn madvise(addr: *mut u8, len: usize, advice: i32) -> i32;
        }
        const HUGE: usize = 2 << 20;
        // PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS; never unmapped (nor were chunks)
        let m = mmap(std::ptr::null_mut(), REGION + HUGE, 3, 0x22, -1, 0);
        if m as isize == -1 {
            return std::ptr::null_mut();
        }
        let p = ((m as usize + HUGE - 1) & !(HUGE - 1)) as *mut u8;
        madvise(p, REGION, 14); // MADV_HUGEPAGE
        p
    }
    #[cfg(not(target_os = "linux"))]
    unsafe fn region() -> *mut u8 {
        System.alloc(Layout::from_size_align_unchecked(REGION, 16))
    }
    unsafe impl GlobalAlloc for Pool {
        #[inline(always)]
        unsafe fn alloc(&self, l: Layout) -> *mut u8 {
            match class(&l) {
                Some(c) => LISTS
                    .try_with(|cell| {
                        let lists = &mut *cell.get();
                        if lists.free[c].is_null() {
                            return refill(lists, c);
                        }
                        let p = lists.free[c];
                        lists.free[c] = *(p as *mut *mut u8);
                        p
                    })
                    .unwrap_or_else(|_| System.alloc(Layout::from_size_align_unchecked(MAX, 16))),
                None => System.alloc(l),
            }
        }
        #[inline(always)]
        unsafe fn dealloc(&self, p: *mut u8, l: Layout) {
            match class(&l) {
                Some(c) => {
                    // During thread teardown the list is gone; the block is simply leaked.
                    let _ = LISTS.try_with(|cell| {
                        let lists = &mut *cell.get();
                        *(p as *mut *mut u8) = lists.free[c];
                        lists.free[c] = p;
                    });
                }
                None => System.dealloc(p, l),
            }
        }
    }
    #[global_allocator]
    static GLOBAL: Pool = Pool;
}

const ACTION_OPS: f64 = 200.0;
const OPERATION_OPS: f64 = 1.0;

// ---------------------------------------------------------------------------------------------
// System.Random (the seeded subtractive generator used by Mono and .NET's compatibility mode)
// ---------------------------------------------------------------------------------------------
struct SysRandom {
    seed_array: [i32; 56],
    inext: usize,
    inextp: usize,
}

impl SysRandom {
    fn new(seed: i32) -> SysRandom {
        let mut sa = [0i32; 56];
        let subtraction = if seed == i32::MIN { i32::MAX } else { seed.abs() };
        let mut mj = 161803398i32.wrapping_sub(subtraction);
        sa[55] = mj;
        let mut mk = 1i32;
        for i in 1..55 {
            let ii = (21 * i) % 55;
            sa[ii] = mk;
            mk = mj.wrapping_sub(mk);
            if mk < 0 {
                mk = mk.wrapping_add(i32::MAX);
            }
            mj = sa[ii];
        }
        for _ in 1..5 {
            for i in 1..56 {
                sa[i] = sa[i].wrapping_sub(sa[1 + (i + 30) % 55]);
                if sa[i] < 0 {
                    sa[i] = sa[i].wrapping_add(i32::MAX);
                }
            }
        }
        SysRandom { seed_array: sa, inext: 0, inextp: 21 }
    }
    fn internal_sample(&mut self) -> i32 {
        let mut loc_inext = self.inext + 1;
        if loc_inext >= 56 {
            loc_inext = 1;
        }
        let mut loc_inextp = self.inextp + 1;
        if loc_inextp >= 56 {
            loc_inextp = 1;
        }
        let mut ret = self.seed_array[loc_inext].wrapping_sub(self.seed_array[loc_inextp]);
        if ret == i32::MAX {
            ret -= 1;
        }
        if ret < 0 {
            ret = ret.wrapping_add(i32::MAX);
        }
        self.seed_array[loc_inext] = ret;
        self.inext = loc_inext;
        self.inextp = loc_inextp;
        ret
    }
    fn sample(&mut self) -> f64 {
        self.internal_sample() as f64 * (1.0 / i32::MAX as f64)
    }
    /// n draws whose values nobody looks at (the same as n internal_sample calls)
    fn advance(&mut self, n: usize) {
        let (mut a, mut b) = (self.inext, self.inextp);
        let sa = &mut self.seed_array;
        for _ in 0..n {
            a = if a + 1 >= 56 { 1 } else { a + 1 };
            b = if b + 1 >= 56 { 1 } else { b + 1 };
            let mut r = sa[a].wrapping_sub(sa[b]);
            if r == i32::MAX {
                r -= 1;
            }
            if r < 0 {
                r = r.wrapping_add(i32::MAX);
            }
            sa[a] = r;
        }
        self.inext = a;
        self.inextp = b;
    }
    fn next(&mut self) -> i32 {
        self.internal_sample()
    }
    fn next_max(&mut self, max: i32) -> i32 {
        (self.sample() * max as f64) as i32
    }
    fn next_range(&mut self, min: i32, max: i32) -> i32 {
        let range = max as i64 - min as i64;
        (self.sample() * range as f64) as i32 + min
    }
    fn next_double(&mut self) -> f64 {
        self.sample()
    }
    fn next_bytes(&mut self, buf: &mut [u8]) {
        for b in buf.iter_mut() {
            *b = (self.internal_sample() % 256) as u8;
        }
    }
}

fn sha256(data: &[u8]) -> [u8; 32] {
    const K: [u32; 64] = [
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98,
        0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786,
        0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da, 0x983e5152, 0xa831c66d, 0xb00327c8,
        0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
        0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819,
        0xd6990624, 0xf40e3585, 0x106aa070, 0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a,
        0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7,
        0xc67178f2,
    ];
    let mut h: [u32; 8] =
        [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    let mut msg = data.to_vec();
    let bit_len = (data.len() as u64) * 8;
    msg.push(0x80);
    while msg.len() % 64 != 56 {
        msg.push(0);
    }
    msg.extend_from_slice(&bit_len.to_be_bytes());
    for chunk in msg.chunks(64) {
        let mut w = [0u32; 64];
        for i in 0..16 {
            w[i] = u32::from_be_bytes([chunk[4 * i], chunk[4 * i + 1], chunk[4 * i + 2], chunk[4 * i + 3]]);
        }
        for i in 16..64 {
            let s0 = w[i - 15].rotate_right(7) ^ w[i - 15].rotate_right(18) ^ (w[i - 15] >> 3);
            let s1 = w[i - 2].rotate_right(17) ^ w[i - 2].rotate_right(19) ^ (w[i - 2] >> 10);
            w[i] = w[i - 16].wrapping_add(s0).wrapping_add(w[i - 7]).wrapping_add(s1);
        }
        let mut v = h;
        for i in 0..64 {
            let s1 = v[4].rotate_right(6) ^ v[4].rotate_right(11) ^ v[4].rotate_right(25);
            let ch = (v[4] & v[5]) ^ (!v[4] & v[6]);
            let t1 = v[7].wrapping_add(s1).wrapping_add(ch).wrapping_add(K[i]).wrapping_add(w[i]);
            let s0 = v[0].rotate_right(2) ^ v[0].rotate_right(13) ^ v[0].rotate_right(22);
            let maj = (v[0] & v[1]) ^ (v[0] & v[2]) ^ (v[1] & v[2]);
            let t2 = s0.wrapping_add(maj);
            v[7] = v[6];
            v[6] = v[5];
            v[5] = v[4];
            v[4] = v[3].wrapping_add(t1);
            v[3] = v[2];
            v[2] = v[1];
            v[1] = v[0];
            v[0] = t1.wrapping_add(t2);
        }
        for i in 0..8 {
            h[i] = h[i].wrapping_add(v[i]);
        }
    }
    let mut out = [0u8; 32];
    for i in 0..8 {
        out[4 * i..4 * i + 4].copy_from_slice(&h[i].to_be_bytes());
    }
    out
}

/// Helper.JustSha256It
fn just_sha256_it(random: &mut SysRandom) -> i32 {
    let mut buffer = [0u8; 16];
    random.next_bytes(&mut buffer);
    let hash = sha256(&buffer);
    i32::from_le_bytes([hash[0], hash[1], hash[2], hash[3]]) & 0x7FFFFFFF
}

// Duration: nanoseconds as i64, with the same truncating arithmetic as the C# struct.
fn dur_from_seconds(seconds: f64) -> i64 {
    (seconds * 1000000000.0) as i64
}
fn dur_mul(a: i64, b: f64) -> i64 {
    (a as f64 * b) as i64
}
fn dur_seconds(a: i64) -> f64 {
    a as f64 / 1000000000.0
}

/// System.Collections.Generic.PriorityQueue (quaternary heap, same sift rules, so equal
/// priorities come out in the same order as in the game).
struct PriorityQueue<T> {
    nodes: Vec<(T, i64)>,
}

impl<T: Clone> PriorityQueue<T> {
    fn new() -> Self {
        PriorityQueue { nodes: Vec::new() }
    }
    fn enqueue(&mut self, element: T, priority: i64) {
        let node = (element, priority);
        self.nodes.push(node.clone());
        let mut idx = self.nodes.len() - 1;
        while idx > 0 {
            let parent = (idx - 1) >> 2;
            if node.1 >= self.nodes[parent].1 {
                break;
            }
            self.nodes[idx] = self.nodes[parent].clone();
            idx = parent;
        }
        self.nodes[idx] = node;
    }
    fn peek(&self) -> Option<&(T, i64)> {
        self.nodes.first()
    }
    fn dequeue(&mut self) -> Option<(T, i64)> {
        if self.nodes.is_empty() {
            return None;
        }
        let root = self.nodes[0].clone();
        let node = self.nodes.pop().unwrap();
        let size = self.nodes.len();
        if size > 0 {
            let mut idx = 0usize;
            loop {
                let first = (idx << 2) + 1;
                if first >= size {
                    break;
                }
                let mut min_child = first;
                let upper = (first + 4).min(size);
                let mut i = first + 1;
                while i < upper {
                    if self.nodes[i].1 < self.nodes[min_child].1 {
                        min_child = i;
                    }
                    i += 1;
                }
                if node.1 <= self.nodes[min_child].1 {
                    break;
                }
                self.nodes[idx] = self.nodes[min_child].clone();
                idx = min_child;
            }
            self.nodes[idx] = node;
        }
        Some(root)
    }
}

// ---------------------------------------------------------------------------------------------
// Values (IPyObject and friends)
// ---------------------------------------------------------------------------------------------
const NS_ENTITIES: u8 = 0;
const NS_ITEMS: u8 = 1;
const NS_GROUNDS: u8 = 2;
const NS_UNLOCKS: u8 = 3;
const NS_HATS: u8 = 4;
const NS_LEADERBOARDS: u8 = 5;
static NS_NAMES: [&str; 6] = ["Entities", "Items", "Grounds", "Unlocks", "Hats", "Leaderboards"];

static ITEM_NAMES: &[&str] = &[
    "bamboo", "block", "bone", "cactus", "carrot", "coal", "dynamite", "fertilizer", "gold", "hay", "iron",
    "mushroom", "piggy", "power", "pumpkin", "quartz", "rice", "water", "weird_substance", "wood",
];
/// Guesses the item a script farms from the start of its file name, so `maze1.py`,
/// `pumpkins2drones.py` and `cactus_v2.py` report gold, pumpkin and cactus.
fn item_from_stem(stem: &str) -> Option<String> {
    const ALIASES: &[(&str, &str)] = &[
        ("maze", "gold"), ("treasure", "gold"), ("dinosaur", "bone"), ("dino", "bone"),
        ("wheat", "hay"), ("grass", "hay"), ("tree", "wood"), ("bush", "wood"),
        ("weird", "weird_substance"), ("sunflower", "power"),
    ];
    let stem = stem.to_ascii_lowercase();
    let mut names: Vec<(&str, &str)> = ITEM_NAMES.iter().map(|n| (*n, *n)).chain(ALIASES.iter().copied()).collect();
    names.sort_by_key(|(prefix, _)| std::cmp::Reverse(prefix.len()));
    names.into_iter().find(|(prefix, _)| stem.starts_with(prefix)).map(|(_, item)| item.to_string())
}
static GROUND_NAMES: &[&str] = &[
    "basalt", "bedrock", "block_blue", "block_green", "block_red", "clay", "coal", "dirt", "dry_rice_terrace",
    "dynamite", "grassland", "iron", "limestone", "loam", "perlite", "petrified_pumpkin", "quartz", "rice_terrace",
    "rock", "sand", "soil", "soot", "treasure_goal", "treasure_map", "treasure_path",
];
static HAT_NAMES: &[&str] = &[
    "bamboo_hat", "brown_hat", "bucket", "cactus_hat", "carrot_hat", "coal_hat", "dinosaur_hat", "dynamite_hat",
    "explosive_drill", "gold_hat", "gold_trophy_hat", "golden_cactus_hat", "golden_carrot_hat", "golden_gold_hat",
    "golden_pumpkin_hat", "golden_sunflower_hat", "golden_tree_hat", "gray_hat", "green_hat", "low_orbit_potato",
    "mining_hat", "mushroom_hat", "olexas_hood", "pumpkin_hat", "purple_hat", "quartz_hat", "rice_hat",
    "silver_trophy_hat", "straw_hat", "sunflower_hat", "the_farmers_remains", "top_hat", "traffic_cone",
    "traffic_cone_stack", "tree_hat", "wizard_hat", "wood_trophy_hat",
];
static LEADERBOARD_NAMES: &[&str] = &[
    "bamboo", "bamboo_single", "cactus", "cactus_single", "carrots", "carrots_single", "dinosaur", "dynamite",
    "dynamite_single", "fastest_reset", "fastest_underground_reset", "hay", "hay_single", "maze", "maze_single",
    "mushrooms", "mushrooms_single", "ores", "ores_single", "pumpkins", "pumpkins_single", "pyramids",
    "pyramids_single", "rice", "rice_single", "sunflowers", "sunflowers_single", "treasure_map", "wood",
    "wood_single",
];

fn ns_members(ns: u8) -> Vec<&'static str> {
    match ns {
        NS_ENTITIES => ENTITIES.iter().map(|e| e.name).collect(),
        NS_ITEMS => ITEM_NAMES.to_vec(),
        NS_GROUNDS => GROUND_NAMES.to_vec(),
        NS_UNLOCKS => UNLOCKS.iter().map(|u| u.name).collect(),
        NS_HATS => HAT_NAMES.to_vec(),
        _ => LEADERBOARD_NAMES.to_vec(),
    }
}

fn entity_so(name: &str) -> &'static EntSO {
    ENTITIES.iter().find(|e| e.name == name).unwrap_or_else(|| panic!("unknown entity {name}"))
}
fn unlock_so(name: &str) -> Option<&'static UnlockSO> {
    UNLOCKS.iter().find(|u| u.name == name)
}
/// ITEM_NAMES' index of an item (a match, so a literal name folds to its index)
#[inline(always)]
fn item_id(name: &str) -> usize {
    match name {
        "bamboo" => 0,
        "block" => 1,
        "bone" => 2,
        "cactus" => 3,
        "carrot" => 4,
        "coal" => 5,
        "dynamite" => 6,
        "fertilizer" => 7,
        "gold" => 8,
        "hay" => 9,
        "iron" => 10,
        "mushroom" => 11,
        "piggy" => 12,
        "power" => 13,
        "pumpkin" => 14,
        "quartz" => 15,
        "rice" => 16,
        "water" => 17,
        "weird_substance" => 18,
        "wood" => 19,
        _ => panic!("unknown item {name}"),
    }
}

struct PyFunc {
    name: Rc<str>,
    syntax_tree: Option<Rc<Node>>,
    parent_scope: Option<ScopeRef>,
    binding: Option<&'static str>,
    /// the builtin's index in FUNCTION_LIST (u8::MAX for a user function)
    bidx: u8,
    method_object: Option<V>,
    is_free: bool,
}

struct PyModule {
    /// the module's global scope; its vars are the module's `elements`
    scope: ScopeRef,
    name: String,
    fully_initialized: Cell<bool>,
}

struct DroneHandle {
    id: i32,
    generation: i32,
    return_value: RefCell<Option<V>>,
}

enum V {
    None,
    Num(f64),
    Bool(bool),
    Str(Rc<str>),
    List(Rc<RefCell<Vec<V>>>),
    Tuple(Rc<Vec<V>>),
    Dict(Rc<RefCell<DMap>>),
    Set(Rc<RefCell<DMap>>),
    Range(f64, f64, f64),
    Func(Rc<PyFunc>),
    Module(Rc<PyModule>),
    Bag(u8),
    Const(u8, &'static str),
    Dir(u8),
    Handle(Rc<DroneHandle>),
    Unassigned,
    /// InternalPySequence (argument lists, statement blocks, index lists)
    Seq(Rc<Vec<V>>),
}

impl Clone for V {
    /// Inlined for the plain values the interpreter copies all the time; the rest (a reference
    /// count to bump) out of line.
    #[inline(always)]
    fn clone(&self) -> V {
        match self {
            V::None => V::None,
            V::Num(n) => V::Num(*n),
            V::Bool(b) => V::Bool(*b),
            V::Dir(d) => V::Dir(*d),
            V::Const(n, s) => V::Const(*n, s),
            V::Bag(n) => V::Bag(*n),
            V::Range(a, b, c) => V::Range(*a, *b, *c),
            V::Unassigned => V::Unassigned,
            _ => self.clone_rc(),
        }
    }
}

/// Drops a value, skipping the (out of line) drop glue for the plain values that hold nothing.
#[inline(always)]
fn vdrop(v: V) {
    match v {
        V::None | V::Num(_) | V::Bool(_) | V::Dir(_) | V::Const(..) | V::Bag(_) | V::Range(..) | V::Unassigned => std::mem::forget(v),
        other => drop(other),
    }
}

impl V {
    #[inline(never)]
    fn clone_rc(&self) -> V {
        match self {
            V::Str(s) => V::Str(s.clone()),
            V::List(l) => V::List(l.clone()),
            V::Tuple(t) => V::Tuple(t.clone()),
            V::Dict(d) => V::Dict(d.clone()),
            V::Set(d) => V::Set(d.clone()),
            V::Func(f) => V::Func(f.clone()),
            V::Module(m) => V::Module(m.clone()),
            V::Handle(h) => V::Handle(h.clone()),
            V::Seq(q) => V::Seq(q.clone()),
            V::None => V::None,
            V::Num(n) => V::Num(*n),
            V::Bool(b) => V::Bool(*b),
            V::Dir(d) => V::Dir(*d),
            V::Const(n, s) => V::Const(*n, s),
            V::Bag(n) => V::Bag(*n),
            V::Range(a, b, c) => V::Range(*a, *b, *c),
            V::Unassigned => V::Unassigned,
        }
    }
}

/// What C# Dictionary/HashSet use to decide that two keys are the same key.
#[derive(Clone, PartialEq, Eq, Hash)]
enum Key {
    None,
    Num(u64),
    Str(Rc<str>),
    Tuple(Vec<Key>),
    Range(i64, u64, u64),
    Const(u8, &'static str),
    Bag(u8),
    Dir(u8),
    Handle(i32),
    Ref(usize),
}

/// Dictionary<IPyObject, PyObjectBox> / HashSet<IPyObject>: entries live in slots, removed slots go
/// on a LIFO free list and are reused by the next insert, and iteration walks the slots in order.
struct DMap {
    slots: Vec<Option<(V, V)>>,
    free: Vec<usize>,
    index: FxMap<Key, usize>,
    version: u64,
    is_set: bool,
}

impl DMap {
    fn new(is_set: bool) -> DMap {
        DMap { slots: Vec::new(), free: Vec::new(), index: FxMap::default(), version: 0, is_set }
    }
    fn len(&self) -> usize {
        self.index.len()
    }
    fn contains(&self, k: &Key) -> bool {
        self.index.contains_key(k)
    }
    fn get(&self, k: &Key) -> Option<V> {
        self.index.get(k).map(|i| self.slots[*i].as_ref().unwrap().1.clone())
    }
    /// dict[key] = value for a key that is not present yet / HashSet.Add
    fn insert_new(&mut self, key: Key, k: V, v: V) {
        let i = match self.free.pop() {
            Some(i) => {
                self.slots[i] = Some((k, v));
                i
            }
            None => {
                self.slots.push(Some((k, v)));
                self.slots.len() - 1
            }
        };
        self.index.insert(key, i);
        self.version += 1;
    }
    /// existing PyObjectBox.obj = value (does not count as a modification of the collection)
    fn set_existing(&mut self, key: &Key, v: V) {
        let i = self.index[key];
        self.slots[i].as_mut().unwrap().1 = v;
    }
    fn put(&mut self, key: Key, k: V, v: V) {
        if let Some(&i) = self.index.get(&key) {
            vdrop(std::mem::replace(&mut self.slots[i].as_mut().unwrap().1, v));
        } else {
            self.insert_new(key, k, v);
        }
    }
    fn remove(&mut self, key: &Key) -> Option<V> {
        let i = self.index.remove(key)?;
        let e = self.slots[i].take();
        self.version += 1;
        if self.is_set && self.index.is_empty() {
            self.slots.clear();
            self.free.clear();
        } else {
            self.free.push(i);
        }
        e.map(|e| e.1)
    }
    fn keys(&self) -> Vec<V> {
        self.slots.iter().flatten().map(|e| e.0.clone()).collect()
    }
    fn entries(&self) -> Vec<(V, V)> {
        self.slots.iter().flatten().cloned().collect()
    }
}

fn orc_mode() -> u8 {
    thread_local! { static M: u8 = std::env::var("MZ_ORACLE").ok().and_then(|v| v.parse().ok()).unwrap_or(0); }
    M.with(|m| *m)
}
fn new_list(v: Vec<V>) -> V {
    V::List(Rc::new(RefCell::new(v)))
}
fn new_str(s: &str) -> V {
    V::Str(Rc::from(s))
}
fn tuple2(a: f64, b: f64) -> V {
    V::Tuple(Rc::new(vec![V::Num(a), V::Num(b)]))
}

impl V {
    /// `is PyNumber` (PyBool derives from PyNumber)
    fn num(&self) -> Option<f64> {
        match self {
            V::Num(n) => Some(*n),
            V::Bool(b) => Some(if *b { 1.0 } else { 0.0 }),
            _ => None,
        }
    }
    fn is_none(&self) -> bool {
        matches!(self, V::None)
    }
    /// `is IPySequence`
    fn is_seq(&self) -> bool {
        matches!(self, V::Str(_) | V::List(_) | V::Tuple(_) | V::Range(..) | V::Seq(_))
    }
    /// PyDict, PyList, PySet or PyModule: the types that cannot be dictionary keys
    fn is_unhashable(&self) -> bool {
        matches!(self, V::Dict(_) | V::List(_) | V::Set(_) | V::Module(_))
    }
    fn ptr(&self) -> usize {
        match self {
            V::List(r) => Rc::as_ptr(r) as *const u8 as usize,
            V::Tuple(r) => Rc::as_ptr(r) as *const u8 as usize,
            V::Dict(r) | V::Set(r) => Rc::as_ptr(r) as *const u8 as usize,
            V::Func(r) => Rc::as_ptr(r) as *const u8 as usize,
            V::Module(r) => Rc::as_ptr(r) as *const u8 as usize,
            V::Seq(r) => Rc::as_ptr(r) as *const u8 as usize,
            _ => 0,
        }
    }
}

fn range_count(start: f64, end: f64, step: f64) -> usize {
    ((end - start) / step).max(0.0).ceil() as i32 as usize
}

fn seq_len(v: &V) -> usize {
    match v {
        V::Str(s) => s.chars().count(),
        V::List(l) => l.borrow().len(),
        V::Tuple(t) | V::Seq(t) => t.len(),
        V::Range(s, e, st) => range_count(*s, *e, *st),
        _ => 0,
    }
}
/// seq_len / seq_get of a list or tuple, inline for the interpreter's indexing fast paths
#[inline(always)]
fn lt_len(v: &V) -> usize {
    match v {
        V::List(l) => unsafe { &*l.as_ptr() }.len(),
        V::Tuple(t) => t.len(),
        _ => unreachable!(),
    }
}
#[inline(always)]
fn lt_get(v: &V, i: usize) -> V {
    match v {
        V::List(l) => (unsafe { &*l.as_ptr() })[i].clone(),
        V::Tuple(t) => t[i].clone(),
        _ => unreachable!(),
    }
}
fn seq_get(v: &V, i: usize) -> V {
    match v {
        V::Str(s) => V::Str(Rc::from(s.chars().nth(i).unwrap().to_string().as_str())),
        V::List(l) => l.borrow()[i].clone(),
        V::Tuple(t) | V::Seq(t) => t[i].clone(),
        V::Range(s, _, st) => V::Num(*s + i as f64 * *st),
        _ => V::None,
    }
}
fn seq_items(v: &V) -> Vec<V> {
    match v {
        V::List(l) => l.borrow().clone(),
        V::Tuple(t) | V::Seq(t) => t.to_vec(),
        _ => (0..seq_len(v)).map(|i| seq_get(v, i)).collect(),
    }
}

fn to_upper_snake(a: &str) -> String {
    let mut out = String::new();
    let mut prev = '_';
    for (i, c) in a.chars().enumerate() {
        if i == 0 || prev == '_' {
            out.extend(c.to_uppercase());
        } else {
            out.push(c);
        }
        prev = c;
    }
    out
}

/// double.ToString("0.##", InvariantCulture)
fn fmt_num(x: f64) -> String {
    if x.is_nan() {
        return "NaN".into();
    }
    if x.is_infinite() {
        return if x > 0.0 { "Infinity".into() } else { "-Infinity".into() };
    }
    let mut s = format!("{:.2}", (x * 100.0).round() / 100.0);
    while s.ends_with('0') {
        s.pop();
    }
    if s.ends_with('.') {
        s.pop();
    }
    if s == "-0" {
        s = "0".into();
    }
    s
}
/// double.ToString()
fn fmt_double(x: f64) -> String {
    if x == x.trunc() && x.abs() < 1e15 {
        format!("{}", x as i64)
    } else {
        format!("{}", x)
    }
}

/// CodeUtilities.ToNiceString
fn to_nice_string(obj: &V, depth: i32, loop_detector: &mut Vec<usize>, is_sequence_element: bool) -> String {
    if depth > 100 {
        return String::new();
    }
    if obj.is_none() {
        return "None".into();
    }
    if obj.ptr() != 0 && loop_detector.contains(&obj.ptr()) {
        return "...".into();
    }
    fn close(mut s: String, open: char, close_c: char) -> String {
        if s.len() > 1 {
            s.pop();
        }
        s.push(close_c);
        let _ = open;
        s
    }
    match obj {
        V::List(l) => {
            loop_detector.push(obj.ptr());
            let mut s = String::from("[");
            let items = l.borrow().clone();
            for it in items.iter() {
                s += &to_nice_string(it, depth + 1, loop_detector, true);
                s.push(',');
            }
            close(s, '[', ']')
        }
        V::Dict(d) => {
            loop_detector.push(obj.ptr());
            let mut s = String::from("{");
            let entries = d.borrow().entries();
            for (k, v) in entries.iter() {
                s += &to_nice_string(k, depth + 1, loop_detector, true);
                s.push(':');
                s += &to_nice_string(v, depth + 1, loop_detector, true);
                s.push(',');
            }
            close(s, '{', '}')
        }
        V::Set(d) => {
            let mut s = String::from("{");
            let keys = d.borrow().keys();
            for k in keys.iter() {
                s += &to_nice_string(k, depth + 1, loop_detector, true);
                s.push(',');
            }
            close(s, '{', '}')
        }
        V::Tuple(t) => {
            let mut s = String::from("(");
            for it in t.iter() {
                s += &to_nice_string(it, depth + 1, loop_detector, true);
                s.push(',');
            }
            close(s, '(', ')')
        }
        V::Num(n) => fmt_num(*n),
        V::Str(s) if is_sequence_element => format!("'{}'", s),
        _ => to_string(obj),
    }
}
fn nice(obj: &V) -> String {
    to_nice_string(obj, 0, &mut Vec::new(), false)
}
/// what LocalizeAndFormat puts into error messages
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn nice_el(obj: &V) -> String {
    to_nice_string(obj, 0, &mut Vec::new(), true)
}

/// Convert.ToString(obj)
fn to_string(obj: &V) -> String {
    match obj {
        V::None => "None".into(),
        V::Num(n) => fmt_double(*n),
        V::Bool(b) => if *b { "True".into() } else { "False".into() },
        V::Str(s) => s.to_string(),
        V::Range(s, e, st) => {
            if *st == 1.0 {
                format!("range({},{})", fmt_double(*s), fmt_double(*e))
            } else {
                format!("range({},{},{})", fmt_double(*s), fmt_double(*e), fmt_double(*st))
            }
        }
        V::Func(f) => f.name.to_string(),
        V::Module(m) => format!("<Module {}>", m.name),
        V::Bag(ns) => NS_NAMES[*ns as usize].into(),
        V::Const(ns, name) => format!("{}.{}", NS_NAMES[*ns as usize], to_upper_snake(name)),
        V::Dir(d) => ["North", "East", "South", "West"][*d as usize].into(),
        V::Handle(h) => format!("<drone {}>", h.generation),
        V::Unassigned => "PyUnassigned".into(),
        _ => nice(obj),
    }
}

/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn err(key: &str, args: &[String]) -> String {
    if args.is_empty() {
        key.to_string()
    } else {
        format!("{} [{}]", key, args.join(", "))
    }
}

/// CodeUtilities.AssertMaxComparisonDepth
fn assert_max_comparison_depth(steps: &mut i32) -> R<()> {
    if *steps > 1000 {
        return Err("error_max_comparison_depth".into());
    }
    if *steps >= 0 {
        *steps += 1;
    }
    Ok(())
}

/// IPySequence.PySequenceDeepEquals
fn seq_deep_equals(one: &V, two: &V, steps: &mut i32) -> R<bool> {
    let n = seq_len(one);
    if n != seq_len(two) {
        return Ok(false);
    }
    for i in 0..n {
        if !py_equals(&seq_get(one, i), &seq_get(two, i), steps)? {
            return Ok(false);
        }
    }
    Ok(true)
}

/// IPyObject.PyEquals, dispatched on the type of `a` like the C# virtual call
fn py_equals(a: &V, b: &V, steps: &mut i32) -> R<bool> {
    assert_max_comparison_depth(steps)?;
    Ok(match a {
        V::None => b.is_none(),
        V::Num(_) | V::Bool(_) => match b.num() {
            Some(y) => a.num().unwrap() == y,
            None => false,
        },
        V::Str(x) => match b {
            V::Str(y) => x == y,
            _ if b.is_seq() => seq_deep_equals(a, b, steps)?,
            _ => false,
        },
        V::List(_) | V::Seq(_) => {
            if b.is_seq() {
                seq_deep_equals(a, b, steps)?
            } else {
                false
            }
        }
        V::Tuple(_) => match b {
            V::Tuple(_) => seq_deep_equals(a, b, steps)?,
            _ => false,
        },
        V::Range(s, e, st) => match b {
            V::Range(s2, e2, st2) => {
                let c = range_count(*s, *e, *st);
                if range_count(*s2, *e2, *st2) != c {
                    false
                } else if c == 0 {
                    true
                } else {
                    *s2 == *s && *s2 + (c - 1) as f64 * *st2 == *s + (c - 1) as f64 * *st
                }
            }
            _ if b.is_seq() => seq_deep_equals(a, b, steps)?,
            _ => false,
        },
        V::Dict(d) => match b {
            V::Dict(d2) => {
                if d.borrow().len() != d2.borrow().len() {
                    false
                } else {
                    let entries = d.borrow().entries();
                    let mut same = true;
                    for (k, v) in entries.iter() {
                        let key = to_key(k)?;
                        let other = d2.borrow().get(&key);
                        match other {
                            None => {
                                same = false;
                                break;
                            }
                            Some(o) => {
                                if !py_equals(v, &o, steps)? {
                                    same = false;
                                    break;
                                }
                            }
                        }
                    }
                    same
                }
            }
            _ => false,
        },
        V::Set(d) => match b {
            V::Set(d2) => {
                if d.borrow().len() != d2.borrow().len() {
                    false
                } else {
                    let keys = d.borrow().keys();
                    let mut same = true;
                    for k in keys.iter() {
                        if !d2.borrow().contains(&to_key(k)?) {
                            same = false;
                            break;
                        }
                    }
                    same
                }
            }
            _ => false,
        },
        V::Func(f) => matches!(b, V::Func(g) if Rc::ptr_eq(f, g)),
        V::Module(m) => matches!(b, V::Module(n) if Rc::ptr_eq(m, n)),
        V::Bag(x) => matches!(b, V::Bag(y) if x == y),
        V::Const(ns, name) => matches!(b, V::Const(ns2, name2) if ns == ns2 && name == name2),
        V::Dir(x) => matches!(b, V::Dir(y) if x == y),
        V::Handle(h) => matches!(b, V::Handle(g) if g.generation == h.generation),
        V::Unassigned => false,
    })
}

/// GetHashCode + Equals as seen by Dictionary/HashSet
fn to_key(v: &V) -> R<Key> {
    Ok(match v {
        V::None | V::Unassigned => Key::None,
        V::Num(_) | V::Bool(_) => {
            let n = v.num().unwrap();
            Key::Num(if n == 0.0 { 0 } else { n.to_bits() })
        }
        V::Str(s) => Key::Str(s.clone()),
        V::Tuple(t) => {
            let mut ks = Vec::with_capacity(t.len());
            for e in t.iter() {
                if e.is_unhashable() {
                    return Err(err("error_bad_key", &[nice_el(v)]));
                }
                ks.push(to_key(e)?);
            }
            Key::Tuple(ks)
        }
        V::Range(s, e, st) => {
            let c = range_count(*s, *e, *st);
            if c == 0 {
                Key::Range(0, 0, 0)
            } else {
                Key::Range(c as i64, s.to_bits(), (*s + (c - 1) as f64 * *st).to_bits())
            }
        }
        V::Const(ns, name) => Key::Const(*ns, name),
        V::Bag(ns) => Key::Bag(*ns),
        V::Dir(d) => Key::Dir(*d),
        V::Handle(h) => Key::Handle(h.generation),
        _ => Key::Ref(v.ptr()),
    })
}

/// IPyObject.Size
fn py_size(v: &V) -> i32 {
    match v {
        V::Str(s) => (s.chars().count() as i32 / 8).max(1),
        V::List(l) => l.borrow().iter().map(py_size).sum(),
        V::Tuple(t) => t.iter().map(py_size).sum(),
        V::Dict(d) | V::Set(d) => d.borrow().keys().iter().map(py_size).sum(),
        V::Module(m) => m.scope.borrow().vars.len() as i32,
        _ => 1,
    }
}

/// CodeUtilities.DeepCompare
fn deep_compare(a: &V, b: &V, op: &str, steps: &mut i32) -> R<i32> {
    if a.is_none() && b.is_none() {
        return Ok(0);
    }
    if *steps > 1000 {
        return Err("error_max_comparison_depth".into());
    }
    *steps += 1;
    let bad = || err("error_bad_bin_operator", &[op.to_string(), nice_el(a), nice_el(b)]);
    if a.is_none() || b.is_none() {
        return Err(bad());
    }
    if let (Some(x), Some(y)) = (a.num(), b.num()) {
        return Ok(if x > y { 1 } else if x < y { -1 } else { 0 });
    }
    if let (V::Str(x), V::Str(y)) = (a, b) {
        return Ok(match x.as_ref().cmp(y.as_ref()) {
            std::cmp::Ordering::Less => -1,
            std::cmp::Ordering::Equal => 0,
            std::cmp::Ordering::Greater => 1,
        });
    }
    if a.is_seq() && b.is_seq() {
        let (n1, n2) = (seq_len(a), seq_len(b));
        let mut i = 0;
        while i < n1 && i < n2 {
            let (x, y) = (seq_get(a, i), seq_get(b, i));
            if !py_equals(&x, &y, steps)? {
                return deep_compare(&x, &y, op, steps);
            }
            i += 1;
        }
        return Ok(if n1 > n2 { 1 } else if n2 > n1 { -1 } else { 0 });
    }
    Err(bad())
}

/// Scope.IsTrueValue ("error forgot call" is enabled, as in the default options)
fn is_true_value(o: &V) -> R<bool> {
    Ok(match o {
        V::None => false,
        V::Num(_) | V::Bool(_) => o.num().unwrap() != 0.0,
        V::Str(_) | V::List(_) | V::Tuple(_) | V::Range(..) | V::Seq(_) => seq_len(o) > 0,
        V::Dict(d) | V::Set(d) => d.borrow().len() > 0,
        V::Bag(_) => true,
        V::Func(f) => return Err(err("error_function_as_condition", &[f.name.to_string()])),
        _ => true,
    })
}

/// IEnumerable<IPyObject>
fn is_enumerable(v: &V) -> bool {
    matches!(v, V::Str(_) | V::List(_) | V::Tuple(_) | V::Range(..) | V::Seq(_) | V::Dict(_) | V::Set(_) | V::Bag(_))
}
fn enumerate(v: &V) -> Vec<V> {
    match v {
        V::Dict(d) | V::Set(d) => d.borrow().keys(),
        V::Bag(ns) => ns_members(*ns).into_iter().map(|n| V::Const(*ns, n)).collect(),
        V::Range(s, e, st) => {
            let mut out = Vec::new();
            let mut it = PyIter::new(v);
            while let Ok(Some(x)) = it.next() {
                out.push(x);
            }
            out
        }
        _ => seq_items(v),
    }
}

/// The enumerators the `for` loop walks: lists by live index, ranges by repeated addition,
/// dicts and sets with the "collection was modified" check.
enum PyIter {
    Index(V, i64),
    Fixed(Vec<V>, usize),
    Range { i: f64, end: f64, step: f64 },
    Coll(Rc<RefCell<DMap>>, u64, usize),
}

impl PyIter {
    fn new(v: &V) -> PyIter {
        match v {
            V::List(_) | V::Tuple(_) | V::Seq(_) => PyIter::Index(v.clone(), -1),
            V::Range(s, e, st) => PyIter::Range { i: *s - *st, end: *e, step: *st },
            V::Dict(d) | V::Set(d) => PyIter::Coll(d.clone(), d.borrow().version, 0),
            _ => PyIter::Fixed(enumerate(v), 0),
        }
    }
    fn next(&mut self) -> R<Option<V>> {
        match self {
            PyIter::Index(v, i) => {
                *i += 1;
                Ok(if (*i as usize) < seq_len(v) { Some(seq_get(v, *i as usize)) } else { None })
            }
            PyIter::Fixed(items, i) => {
                *i += 1;
                Ok(items.get(*i - 1).cloned())
            }
            PyIter::Range { i, end, step } => {
                *i += *step;
                let more = if !(*step >= 0.0) { *end < *i } else { *i < *end };
                Ok(if more { Some(V::Num(*i)) } else { None })
            }
            PyIter::Coll(d, version, pos) => {
                let m = d.borrow();
                if m.version != *version {
                    return Err("error_collection_changed_size_during_iteration".into());
                }
                while *pos < m.slots.len() {
                    *pos += 1;
                    if let Some(e) = &m.slots[*pos - 1] {
                        return Ok(Some(e.0.clone()));
                    }
                }
                Ok(None)
            }
        }
    }
}

/// PyNumber.Modulo / FloorDivision
fn py_modulo(lhs: f64, rhs: f64) -> f64 {
    let num = lhs % rhs;
    if num * rhs < 0.0 { num + rhs } else { num }
}

/// IPyIndexable.At for sequences and PyDict.At
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn index_at(target: &V, indices: &[V], steps: &mut i32, value_to_set: Option<V>) -> R<V> {
    if let V::Dict(d) = target {
        if indices.len() != 1 {
            return Err("error_slice_dict".into());
        }
        let k = &indices[0];
        if k.is_unhashable() {
            return Err(err("error_bad_key", &[nice_el(k)]));
        }
        let key = to_key(k)?;
        if let Some(v) = value_to_set {
            *steps = py_size(k).max(1);
            let r = v.clone();
            d.borrow_mut().put(key, k.clone(), v);
            return Ok(r);
        }
        return match d.borrow().get(&key) {
            Some(v) => {
                *steps = py_size(k).max(1);
                Ok(v)
            }
            None => Err(err("error_key", &[nice_el(k)])),
        };
    }
    let count = seq_len(target) as f64;
    let all_num_or_none = indices.iter().all(|o| o.num().is_some() || o.is_none());
    if !all_num_or_none && (indices.len() < 3 || !indices[2].is_none()) {
        return Err(err("error_index", &[nice_el(&indices[0]), nice_el(target)]));
    }
    let index_from = |o: &V, is_start: bool| -> R<f64> {
        let mut num = match o.num() {
            Some(n) => n,
            None => {
                if !o.is_none() {
                    return Err(err("error_index", &[nice_el(o), nice_el(target)]));
                }
                let neg_step = indices.len() == 3 && (indices[2].num().unwrap_or(1.0) as i32) < 0;
                if neg_step == is_start { count } else { -1.0 }
            }
        };
        if num < 0.0 && !o.is_none() {
            num += count;
        }
        Ok(num)
    };
    let mut num = index_from(&indices[0], true)?;
    if indices.len() == 1 {
        if indices[0].is_none() {
            return Err(err("error_index", &[nice_el(&indices[0]), nice_el(target)]));
        }
        if num < 0.0 || num >= count || num.is_nan() {
            return Err(err("error_index_out_of_bounds", &[fmt_num(num), nice_el(target)]));
        }
        *steps = 1;
        if let Some(v) = value_to_set {
            match target {
                V::List(l) => l.borrow_mut()[num as i32 as usize] = v,
                V::Tuple(_) => return Err("error_index_on_tuple".into()),
                _ => return Err(err("error_index", &[nice_el(&indices[0]), nice_el(target)])),
            }
        }
        return Ok(seq_get(target, num as i32 as usize));
    }
    let mut val = index_from(&indices[1], false)?;
    let step = if indices.len() == 3 {
        indices[2].num().ok_or_else(|| "error_index".to_string())?
    } else {
        1.0
    };
    if step == 0.0 {
        return Err("error_zero_step".into());
    }
    if step > 0.0 {
        num = num.max(0.0);
        val = val.min(count);
    } else {
        val = val.max(-1.0);
        num = num.min(count - 1.0);
    }
    let mut out = Vec::new();
    let mut i = num;
    while i >= 0.0 && i < count && ((step >= 0.0 && i < val) || (step < 0.0 && i > val)) {
        out.push(seq_get(target, i as i32 as usize));
        i += step;
    }
    *steps = (out.len() as i32).max(1);
    Ok(match target {
        V::Tuple(_) => V::Tuple(Rc::new(out)),
        V::Str(_) => new_str(&out.iter().map(to_string).collect::<String>()),
        _ => new_list(out),
    })
}

/// PyContains on a sequence
fn seq_contains(container: &V, obj: &V, steps: &mut i32) -> R<bool> {
    match container {
        V::Str(s) => {
            *steps += s.chars().count() as i32;
            match obj {
                V::Str(o) => Ok(s.contains(o.as_ref())),
                _ => Err(err("error_in_string", &[nice_el(obj)])),
            }
        }
        V::Range(start, end, step) => {
            *steps += 8;
            let num = match obj.num() {
                Some(n) => n,
                None => return Ok(false),
            };
            Ok(if *step > 0.0 {
                num >= *start && num < *end && (num - *start) % *step == 0.0
            } else {
                num <= *start && num > *end && (*start - num) % *step == 0.0
            })
        }
        _ => {
            for el in seq_items(container).iter() {
                if py_equals(obj, el, steps)? {
                    return Ok(true);
                }
            }
            Ok(false)
        }
    }
}

// DeepCopy (spawn_drone and wait_for copy everything that crosses between drones)
struct Copies {
    values: FxMap<usize, V>,
    scopes: FxMap<usize, ScopeRef>,
    filled: HashSet<usize, FxBuild>,
    /// spawn_drone's copy only (see spawn_reach): the names (name_key) whose variables are
    /// copied; the others are left unassigned
    reach: Option<HashSet<usize, FxBuild>>,
    /// functions copied whose names are not in `reach` yet, and those already looked at
    trees: Vec<Rc<Node>>,
    scanned: HashSet<usize, FxBuild>,
    /// every scope copied with some variables left out: (original, copy)
    partial: Vec<(ScopeRef, ScopeRef)>,
}

thread_local! {
    /// the sizes the last copy's tables grew to: the next copy (usually of the same things) starts there
    static COPY_SIZES: Cell<(usize, usize)> = const { Cell::new((0, 0)) };
}
impl Copies {
    fn new() -> Copies {
        let (v, sc) = COPY_SIZES.with(|c| c.get());
        Copies {
            values: FxMap::with_capacity_and_hasher(v, Default::default()),
            scopes: FxMap::with_capacity_and_hasher(sc, Default::default()),
            filled: HashSet::with_capacity_and_hasher(sc, Default::default()),
            reach: None,
            trees: Vec::new(),
            scanned: HashSet::default(),
            partial: Vec::new(),
        }
    }
}
impl Drop for Copies {
    fn drop(&mut self) {
        let sizes = (self.values.len(), self.scopes.len());
        COPY_SIZES.with(|c| c.set(sizes));
    }
}

/// deep_copy, with the values that need no copying handled in line
#[inline(always)]
fn deep_copy_el(v: &V, copies: &mut Copies) -> V {
    match v {
        V::List(_) | V::Tuple(_) | V::Dict(_) | V::Set(_) | V::Func(_) | V::Module(_) => deep_copy(v, copies),
        _ => v.clone(),
    }
}

/// whether a value can never change and holds nothing that can: a copy of it is the value itself
/// (no script can tell a tuple from an equal copy of it)
fn immutable_value(v: &V) -> bool {
    match v {
        V::List(_) | V::Dict(_) | V::Set(_) | V::Func(_) | V::Module(_) => false,
        V::Tuple(t) => t.iter().all(immutable_value),
        _ => true,
    }
}

/// every name a function's code mentions (variables read or set, functions called, members,
/// parameters, definitions, imports), by name_key
fn tree_names(t: &Rc<Node>) -> Rc<[usize]> {
    fn walk(n: &Node, out: &mut Vec<usize>) {
        match &n.kind {
            NK::Value(v) | NK::Def(v, _) => out.push(name_key(v)),
            NK::Function { params, name, vars } => {
                out.push(name_key(name));
                out.extend(params.iter().map(|p| name_key(p)));
                out.extend(vars.iter().map(|p| name_key(p)));
            }
            NK::Import { module_names, vars_to_unpack, .. } => {
                out.extend(module_names.iter().map(|p| name_key(p)));
                out.extend(vars_to_unpack.iter().map(|p| name_key(p)));
            }
            _ => {}
        }
        for c in n.slots.iter() {
            walk(c, out);
        }
    }
    t.names
        .get_or_init(|| {
            let mut out = Vec::new();
            walk(t, &mut out);
            out.sort_unstable();
            out.dedup();
            out.into()
        })
        .clone()
}

/// Not in the game: a shortcut with the same outcome. spawn_drone copies everything the
/// function can see, but a drone reads a variable only through code that names it: its
/// function's, or that of a function it holds (in a variable, an argument, a list...). Every
/// variable copied is looked at for such functions; the names their code mentions are copied too,
/// until none is new. The variables left out are never read: their slots (which the lookup
/// caches point into) stay where they are, unassigned. A drone it spawns in turn copies from these
/// copies, which hold everything its own code could name.
fn spawn_reach(copies: &mut Copies) {
    while let Some(t) = copies.trees.pop() {
        for &key in tree_names(&t).iter() {
            if !copies.reach.as_mut().unwrap().insert(key) {
                continue;
            }
            // (scopes copied from here on have it already)
            let known = copies.partial.len();
            let mut i = 0;
            while i < known {
                let (orig, copy) = copies.partial[i].clone();
                let found = orig.borrow().vars.find(key);
                if let Some(slot) = found {
                    let v = {
                        let b = orig.borrow();
                        deep_copy_el(&b.vars.items[slot].1, copies)
                    };
                    pass_note_bulk(copy.as_ptr() as usize);
                    copy.borrow_mut().vars.items[slot].1 = v;
                }
                i += 1;
            }
        }
    }
}

/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn deep_copy(v: &V, copies: &mut Copies) -> V {
    let p = v.ptr();
    match v {
        V::List(l) => {
            // Held only here, it cannot come up again in this copy (not even inside itself): no
            // need to remember its copy.
            let alone = Rc::strong_count(l) == 1 && Rc::weak_count(l) == 0;
            if !alone {
                if let Some(c) = copies.values.get(&p) {
                    return c.clone();
                }
            }
            let out = Rc::new(RefCell::new(Vec::new()));
            if !alone {
                copies.values.insert(p, V::List(out.clone()));
            }
            // (a list that holds itself gets the copy, which is not borrowed here)
            let items: Vec<V> = {
                let b = l.borrow();
                let mut v = Vec::with_capacity(b.len());
                for it in b.iter() {
                    v.push(deep_copy_el(it, copies));
                }
                v
            };
            *out.borrow_mut() = items;
            V::List(out)
        }
        V::Tuple(t) => {
            if t.iter().all(immutable_value) {
                return v.clone();
            }
            let alone = Rc::strong_count(t) == 1 && Rc::weak_count(t) == 0;
            if !alone {
                if let Some(c) = copies.values.get(&p) {
                    return c.clone();
                }
            }
            let out = V::Tuple(Rc::new(t.iter().map(|e| deep_copy_el(e, copies)).collect()));
            if !alone {
                copies.values.insert(p, out.clone());
            }
            out
        }
        V::Dict(d) | V::Set(d) => {
            if let Some(c) = copies.values.get(&p) {
                return c.clone();
            }
            let is_set = d.borrow().is_set;
            let out = Rc::new(RefCell::new(DMap::new(is_set)));
            let res = if is_set { V::Set(out.clone()) } else { V::Dict(out.clone()) };
            copies.values.insert(p, res.clone());
            let entries = d.borrow().entries();
            for (k, val) in entries.iter() {
                let k2 = deep_copy_el(k, copies);
                let v2 = deep_copy_el(val, copies);
                if let Ok(key) = to_key(&k2) {
                    out.borrow_mut().put(key, k2, v2);
                }
            }
            res
        }
        V::Func(f) => {
            // a builtin (no scope, tree or bound object) is shared, not copied (see BUILTINS)
            if f.syntax_tree.is_none() && f.parent_scope.is_none() && f.method_object.is_none() {
                return V::Func(f.clone());
            }
            if let Some(c) = copies.values.get(&p) {
                return c.clone();
            }
            // The copy is registered before its parent scope is filled in, like `copies[this] = new PyFunction`.
            let parent = f.parent_scope.as_ref().map(|s| scope_shell(s, copies));
            let method_object = f.method_object.as_ref().map(|m| deep_copy(m, copies));
            let out = V::Func(Rc::new(PyFunc {
                name: f.name.clone(),
                syntax_tree: f.syntax_tree.clone(),
                parent_scope: parent,
                binding: f.binding,
                bidx: f.bidx,
                method_object,
                is_free: f.is_free,
            }));
            copies.values.insert(p, out.clone());
            if copies.reach.is_some() {
                if let Some(t) = &f.syntax_tree {
                    if copies.scanned.insert(Rc::as_ptr(t) as usize) {
                        copies.trees.push(t.clone());
                    }
                }
            }
            if let Some(s) = &f.parent_scope {
                scope_deep_copy(s, copies);
            }
            out
        }
        V::Module(m) => {
            if let Some(c) = copies.values.get(&p) {
                return c.clone();
            }
            let scope = new_scope(None, None, &[]);
            let nm = Rc::new(PyModule {
                scope: scope.clone(),
                name: m.name.clone(),
                fully_initialized: Cell::new(m.fully_initialized.get()),
            });
            copies.values.insert(p, V::Module(nm.clone()));
            let (map, bloom, entries) = {
                let b = m.scope.borrow();
                (b.vars.map.clone(), b.vars.bloom, b.vars.entries())
            };
            let mut items = Vec::with_capacity(entries.len());
            for (k, val, st) in entries.iter() {
                items.push((k.clone(), deep_copy(val, copies), *st));
            }
            pass_note_bulk(scope.as_ptr() as usize);
            scope.borrow_mut().vars = Vars { map, bloom, items };
            V::Module(nm)
        }
        _ => v.clone(),
    }
}

// ---- data decoded from the game's assets (EntitySO / UnlockSO) ----
struct EntSO { name: &'static str, class: &'static str, swappable: bool, placeable_on: &'static [&'static str], mean_grow: f32, grow_dev: f32, companion: bool, random_rotation: bool, can_be_planted: bool, overplant: bool, can_be_weird: bool, drop_item: &'static str, drop_amount: f64, yield_upgrade: &'static str, cost: &'static [(&'static str, f64)] }
static ENTITIES: &[EntSO] = &[
    EntSO { name: "apple", class: "Apple", swappable: false, placeable_on: &["soil", "grassland"], mean_grow: 0.2, grow_dev: 0.0, companion: false, random_rotation: true, can_be_planted: false, overplant: false, can_be_weird: true, drop_item: "", drop_amount: 0.0, yield_upgrade: "dinosaurs", cost: &[("cactus", 2.0)] },
    EntSO { name: "bamboo", class: "Bamboo", swappable: false, placeable_on: &["soil", "dirt", "perlite"], mean_grow: 1.0, grow_dev: 0.0, companion: false, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: false, drop_item: "bamboo", drop_amount: 1.0, yield_upgrade: "bamboo", cost: &[("rice", 1.0)] },
    EntSO { name: "bush", class: "BushPlant", swappable: false, placeable_on: &["grassland", "soil", "perlite"], mean_grow: 4.0, grow_dev: 0.2, companion: true, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "wood", drop_amount: 1.0, yield_upgrade: "trees", cost: &[] },
    EntSO { name: "cactus", class: "Cactus", swappable: true, placeable_on: &["soil", "perlite"], mean_grow: 1.0, grow_dev: 0.0, companion: false, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "cactus", drop_amount: 1.0, yield_upgrade: "cactus", cost: &[("pumpkin", 2.0)] },
    EntSO { name: "carrot", class: "Growable", swappable: false, placeable_on: &["soil", "loam"], mean_grow: 6.0, grow_dev: 0.2, companion: true, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "carrot", drop_amount: 1.0, yield_upgrade: "carrots", cost: &[("wood", 1.0), ("hay", 1.0)] },
    EntSO { name: "dead_pumpkin", class: "DeadPumpkin", swappable: false, placeable_on: &[], mean_grow: 0.0, grow_dev: 0.0, companion: false, random_rotation: true, can_be_planted: false, overplant: true, can_be_weird: true, drop_item: "", drop_amount: 0.0, yield_upgrade: "", cost: &[] },
    EntSO { name: "dinosaur", class: "Dinosaur", swappable: false, placeable_on: &["soil", "grassland"], mean_grow: 0.2, grow_dev: 0.1, companion: false, random_rotation: true, can_be_planted: false, overplant: false, can_be_weird: true, drop_item: "bone", drop_amount: 1.0, yield_upgrade: "dinosaurs", cost: &[] },
    EntSO { name: "dynamite", class: "Dynamite", swappable: false, placeable_on: &["all"], mean_grow: 0.0, grow_dev: 0.0, companion: false, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "dynamite", drop_amount: 1.0, yield_upgrade: "", cost: &[("dynamite", 1.0)] },
    EntSO { name: "grass", class: "Growable", swappable: false, placeable_on: &["soil", "grassland"], mean_grow: 0.5, grow_dev: 0.0, companion: true, random_rotation: true, can_be_planted: true, overplant: true, can_be_weird: true, drop_item: "hay", drop_amount: 1.0, yield_upgrade: "grass", cost: &[] },
    EntSO { name: "hedge", class: "HedgePlant", swappable: false, placeable_on: &["soil", "grassland"], mean_grow: 0.0, grow_dev: 0.0, companion: false, random_rotation: false, can_be_planted: false, overplant: false, can_be_weird: true, drop_item: "", drop_amount: 1.0, yield_upgrade: "mazes", cost: &[("weird_substance", 1.0)] },
    EntSO { name: "pumpkin", class: "Pumpkin", swappable: false, placeable_on: &["soil"], mean_grow: 2.0, grow_dev: 0.9, companion: false, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "pumpkin", drop_amount: 1.0, yield_upgrade: "pumpkins", cost: &[("carrot", 1.0)] },
    EntSO { name: "rice", class: "Rice", swappable: false, placeable_on: &["clay"], mean_grow: 6.0, grow_dev: 0.2, companion: false, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "rice", drop_amount: 1.0, yield_upgrade: "rice", cost: &[] },
    EntSO { name: "sunflower", class: "Sunflower", swappable: false, placeable_on: &["soil", "loam"], mean_grow: 7.0, grow_dev: 0.2, companion: false, random_rotation: false, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "power", drop_amount: 1.0, yield_upgrade: "", cost: &[("carrot", 1.0)] },
    EntSO { name: "treasure", class: "Treasure", swappable: false, placeable_on: &["soil", "grassland"], mean_grow: 0.0, grow_dev: 0.0, companion: false, random_rotation: false, can_be_planted: false, overplant: false, can_be_weird: true, drop_item: "gold", drop_amount: 1.0, yield_upgrade: "mazes", cost: &[("weird_substance", 1.0)] },
    EntSO { name: "tree", class: "TreePlant", swappable: false, placeable_on: &["soil", "grassland", "perlite"], mean_grow: 7.0, grow_dev: 0.2, companion: true, random_rotation: true, can_be_planted: true, overplant: false, can_be_weird: true, drop_item: "wood", drop_amount: 5.0, yield_upgrade: "trees", cost: &[] },
    EntSO { name: "underground_treasure", class: "UndergroundTreasure", swappable: false, placeable_on: &[], mean_grow: 0.0, grow_dev: 0.0, companion: false, random_rotation: false, can_be_planted: false, overplant: false, can_be_weird: true, drop_item: "gold", drop_amount: 1.0, yield_upgrade: "treasure_map", cost: &[] },
];
struct UnlockSO { name: &'static str, unlocks: &'static [&'static str], parent: &'static str, req: (&'static str, i32), cost: &'static [(&'static str, f64)], multi_cost: &'static [&'static [(&'static str, f64)]], multi_factor: f32, max_level: i32 }
static UNLOCKS: &[UnlockSO] = &[
    UnlockSO { name: "auto_unlock", unlocks: &["Unlocks", "unlock", "num_unlocked"], parent: "costs", req: ("", 0), cost: &[("pumpkin", 5000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "bamboo", unlocks: &["bamboo", "measure", "hover", "get_hover"], parent: "rice", req: ("", 0), cost: &[("rice", 50.0)], multi_cost: &[&[("rice", 400.0)], &[("rice", 800.0)], &[("mushroom", 100.0)]], multi_factor: 4.0, max_level: 8 },
    UnlockSO { name: "cactus", unlocks: &["swap", "cactus_seed", "measure"], parent: "pumpkins", req: ("", 0), cost: &[("pumpkin", 5000.0)], multi_cost: &[&[("pumpkin", 20000.0)]], multi_factor: 6.0, max_level: 6 },
    UnlockSO { name: "carrots", unlocks: &["carrot", "till", "can_trade", "trade", "Items", "carrot_seed"], parent: "plant", req: ("", 0), cost: &[("wood", 50.0)], multi_cost: &[&[("wood", 250.0)]], multi_factor: 5.0, max_level: 10 },
    UnlockSO { name: "coal", unlocks: &[], parent: "mining", req: ("", 0), cost: &[("block", 20.0)], multi_cost: &[&[("rice", 150.0)], &[("rice", 1000.0)]], multi_factor: 4.0, max_level: 5 },
    UnlockSO { name: "costs", unlocks: &["get_cost", "Unlocks"], parent: "dictionaries", req: ("", 0), cost: &[("pumpkin", 2500.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "debug", unlocks: &["print", "quick_print", "Unlocks", "str", "output"], parent: "plant", req: ("", 0), cost: &[("hay", 50.0), ("wood", 50.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "debug_2", unlocks: &["set_execution_speed", "set_world_size", "debug2"], parent: "debug", req: ("", 0), cost: &[("gold", 500.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "debug_place", unlocks: &["place", "Grounds", "num_items", "None", "block_red", "block_green", "block_blue"], parent: "bamboo", req: ("", 0), cost: &[("bamboo", 1200.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "dictionaries", unlocks: &["dicts", "sets", "add", "dict", "set"], parent: "lists", req: ("", 0), cost: &[("pumpkin", 2500.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "dinosaurs", unlocks: &["dinosaur", "egg", "bone", "change_hat", "hats", "dinosaur_hat", "apple", "can_move"], parent: "cactus", req: ("", 0), cost: &[("cactus", 2000.0)], multi_cost: &[&[("cactus", 12000.0)]], multi_factor: 6.0, max_level: 6 },
    UnlockSO { name: "dynamite", unlocks: &["dynamite", "dynamite_ground", "soot"], parent: "mushrooms", req: ("expand", 4), cost: &[("mushroom", 80.0), ("gold", 4000.0)], multi_cost: &[&[("mushroom", 400.0)], &[("quartz", 50.0)]], multi_factor: 4.0, max_level: 5 },
    UnlockSO { name: "expand", unlocks: &["move", "North", "South", "East", "West", "expand_1", "2for", "2range", "2get_world_size", "2expand_2"], parent: "speed", req: ("", 0), cost: &[("hay", 30.0)], multi_cost: &[&[("wood", 20.0)], &[("wood", 30.0), ("carrot", 20.0)], &[("wood", 100.0), ("carrot", 50.0)], &[("pumpkin", 1000.0)]], multi_factor: 8.0, max_level: 9 },
    UnlockSO { name: "explosive_drill", unlocks: &["explosive_drill"], parent: "dynamite", req: ("", 0), cost: &[("dynamite", 12000000.0), ("mushroom", 120000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "fertilizer", unlocks: &["use_item", "weird_substance"], parent: "watering", req: ("", 0), cost: &[("wood", 500.0)], multi_cost: &[&[("wood", 1500.0)]], multi_factor: 6.0, max_level: 4 },
    UnlockSO { name: "functions", unlocks: &["functions", "def", "return", "global", "tuples", "scopes"], parent: "variables", req: ("", 0), cost: &[("carrot", 40.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "grass", unlocks: &[], parent: "loops", req: ("", 0), cost: &[("hay", 100.0)], multi_cost: &[&[("hay", 300.0)], &[("wood", 500.0)]], multi_factor: 5.0, max_level: 10 },
    UnlockSO { name: "hats", unlocks: &["change_hat", "gray_hat", "purple_hat", "green_hat", "brown_hat"], parent: "loops", req: ("", 0), cost: &[("hay", 50.0)], multi_cost: &[&[]], multi_factor: 4.0, max_level: 1 },
    UnlockSO { name: "import", unlocks: &["from"], parent: "functions", req: ("", 0), cost: &[("carrot", 80.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "iron", unlocks: &[], parent: "coal", req: ("expand", 3), cost: &[("block", 90.0)], multi_cost: &[&[("coal", 50.0)], &[("coal", 150.0)], &[("coal", 450.0)], &[("bamboo", 10000000.0)]], multi_factor: 3.0, max_level: 5 },
    UnlockSO { name: "jump", unlocks: &["Unlocks"], parent: "coal", req: ("", 0), cost: &[("iron", 5.0), ("coal", 30.0)], multi_cost: &[], multi_factor: 4.0, max_level: 1 },
    UnlockSO { name: "leaderboard", unlocks: &["leaderboard_run", "Leaderboards"], parent: "simulation", req: ("", 0), cost: &[("gold", 1000000.0), ("bone", 2000000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "lists", unlocks: &["append", "remove", "pop", "insert", "len", "list"], parent: "variables", req: ("", 0), cost: &[("carrot", 500.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "loops", unlocks: &["while", "True", "False", "break", "continue"], parent: "", req: ("", 0), cost: &[("hay", 5.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "mazes", unlocks: &["hedge", "treasure", "gold", "measure", "can_move"], parent: "fertilizer", req: ("", 0), cost: &[("weird_substance", 1000.0)], multi_cost: &[&[("cactus", 12000.0)]], multi_factor: 6.0, max_level: 6 },
    UnlockSO { name: "megafarm", unlocks: &["get_drone_id", "num_drones", "max_drones", "wait_for", "spawn_drone", "has_finished"], parent: "mazes", req: ("", 0), cost: &[("gold", 2000.0)], multi_cost: &[&[("gold", 8000.0)]], multi_factor: 4.0, max_level: 5 },
    UnlockSO { name: "mining", unlocks: &["dig", "dirt", "rock", "mining_hat", "block", "limestone"], parent: "expand", req: ("", 0), cost: &[("carrot", 20.0)], multi_cost: &[&[("block", 50.0)], &[("rice", 60.0)], &[("coal", 30.0)], &[("bamboo", 200.0)], &[("iron", 70.0)], &[("quartz", 90.0)], &[("mushroom", 250.0)]], multi_factor: 2.0, max_level: 8 },
    UnlockSO { name: "mushrooms", unlocks: &["push", "can_push", "mushroom", "measure", "place"], parent: "quartz", req: ("", 0), cost: &[("quartz", 60.0), ("pumpkin", 100.0)], multi_cost: &[&[("gold", 600.0)]], multi_factor: 5.0, max_level: 5 },
    UnlockSO { name: "operators", unlocks: &["and", "or", "not"], parent: "plant", req: ("", 0), cost: &[("hay", 150.0), ("wood", 10.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "ore_boost", unlocks: &[], parent: "quartz", req: ("expand", 3), cost: &[("coal", 200.0), ("iron", 100.0), ("quartz", 20.0)], multi_cost: &[], multi_factor: 3.0, max_level: 1 },
    UnlockSO { name: "petrified_pumpkins", unlocks: &["pumpkin", "petrified_pumpkin"], parent: "rice", req: ("expand", 3), cost: &[("rice", 50.0), ("iron", 5.0)], multi_cost: &[&[("bamboo", 1000.0), ("iron", 10.0)], &[("bamboo", 30000.0)]], multi_factor: 5.0, max_level: 7 },
    UnlockSO { name: "plant", unlocks: &["wood", "bush", "Entities", "clear"], parent: "speed", req: ("", 0), cost: &[("hay", 50.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "polyculture", unlocks: &["get_companion"], parent: "pumpkins", req: ("", 0), cost: &[("pumpkin", 3000.0)], multi_cost: &[&[("bone", 10000.0)]], multi_factor: 5.0, max_level: 5 },
    UnlockSO { name: "prospecting", unlocks: &["prospect_iron"], parent: "iron", req: ("", 0), cost: &[("coal", 32.0)], multi_cost: &[], multi_factor: 5.0, max_level: 1 },
    UnlockSO { name: "pumpkins", unlocks: &["pumpkin", "pumpkin_seed", "dead_pumpkin"], parent: "trees", req: ("", 0), cost: &[("wood", 500.0), ("carrot", 200.0)], multi_cost: &[&[("carrot", 1000.0)]], multi_factor: 4.0, max_level: 10 },
    UnlockSO { name: "pyramid", unlocks: &["limestone", "block", "place", "sand", "Grounds"], parent: "bamboo", req: ("expand", 4), cost: &[("bamboo", 10000.0)], multi_cost: &[&[("gold", 400.0)]], multi_factor: 4.0, max_level: 5 },
    UnlockSO { name: "quartz", unlocks: &["prospect_quartz"], parent: "iron", req: ("", 0), cost: &[("iron", 50.0)], multi_cost: &[&[("iron", 200.0)]], multi_factor: 2.0, max_level: 4 },
    UnlockSO { name: "rice", unlocks: &["clay", "dry_rice_terrace", "rice_terrace"], parent: "mining", req: ("expand", 2), cost: &[("coal", 10.0)], multi_cost: &[&[("block", 100.0)], &[("block", 500.0)], &[("block", 1000.0)]], multi_factor: 2.0, max_level: 8 },
    UnlockSO { name: "senses", unlocks: &["get_entity_type", "get_pos_x", "get_pos_y", "None", "num_items", "Items", "num_unlocked", "get_ground_type", "Grounds"], parent: "operators", req: ("", 0), cost: &[("hay", 100.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "simulation", unlocks: &["simulate"], parent: "timing", req: ("", 0), cost: &[("gold", 5000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "special_soils", unlocks: &["loam", "perlite"], parent: "rice", req: ("", 0), cost: &[("rice", 800.0), ("bamboo", 1000.0)], multi_cost: &[], multi_factor: 4.0, max_level: 1 },
    UnlockSO { name: "speed", unlocks: &["can_harvest", "if", "else", "elif"], parent: "loops", req: ("", 0), cost: &[("hay", 20.0)], multi_cost: &[&[("wood", 20.0)], &[("wood", 50.0), ("carrot", 50.0)], &[("carrot", 500.0)]], multi_factor: 2.0, max_level: 5 },
    UnlockSO { name: "sunflowers", unlocks: &["sunflower_seed", "sunflower", "power", "get_active_power", "measure"], parent: "watering", req: ("", 0), cost: &[("carrot", 500.0)], multi_cost: &[], multi_factor: 0.0, max_level: 1 },
    UnlockSO { name: "the_farmers_remains", unlocks: &["change_hat"], parent: "dinosaurs", req: ("", 0), cost: &[("bone", 100000000.0)], multi_cost: &[&[]], multi_factor: 4.0, max_level: 1 },
    UnlockSO { name: "timing", unlocks: &["get_time", "get_tick_count"], parent: "debug", req: ("", 0), cost: &[("pumpkin", 1000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "top_hat", unlocks: &["change_hat"], parent: "mazes", req: ("", 0), cost: &[("gold", 100000000.0), ("cactus", 1000000000.0), ("hay", 1000000000.0), ("carrot", 1000000000.0), ("wood", 10000000000.0)], multi_cost: &[&[]], multi_factor: 4.0, max_level: 1 },
    UnlockSO { name: "treasure_map", unlocks: &["treasure_map", "basalt", "treasure_path", "treasure_goal", "underground_treasure", "measure"], parent: "iron", req: ("expand", 3), cost: &[("bamboo", 40000.0)], multi_cost: &[&[("pumpkin", 200.0)], &[("quartz", 40.0)]], multi_factor: 4.0, max_level: 5 },
    UnlockSO { name: "trees", unlocks: &["tree"], parent: "carrots", req: ("", 0), cost: &[("wood", 50.0), ("carrot", 70.0)], multi_cost: &[&[("hay", 300.0)]], multi_factor: 4.0, max_level: 10 },
    UnlockSO { name: "underground_leaderboard", unlocks: &["leaderboard_run", "Leaderboards"], parent: "dynamite", req: ("simulation", 1), cost: &[("dynamite", 20000.0), ("bamboo", 200000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "underground_senses", unlocks: &["get_ground_type", "Grounds", "get_pos_z", "get_hardness", "get_stability", "num_unlocked", "None"], parent: "mining", req: ("", 0), cost: &[("block", 50.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "utilities", unlocks: &["min", "max", "abs", "random"], parent: "functions", req: ("", 0), cost: &[("pumpkin", 1000.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "variables", unlocks: &[], parent: "operators", req: ("", 0), cost: &[("carrot", 35.0)], multi_cost: &[], multi_factor: 2.0, max_level: 1 },
    UnlockSO { name: "watering", unlocks: &["water", "use_item", "get_water"], parent: "carrots", req: ("", 0), cost: &[("wood", 50.0)], multi_cost: &[&[("wood", 200.0)]], multi_factor: 4.0, max_level: 9 },
];

// ---------------------------------------------------------------------------------------------
// Scope
// ---------------------------------------------------------------------------------------------
/// Dictionary<string, (IPyObject val, bool isStatic)> with insertion order kept
/// Scopes this small are searched name by name; a larger one also keeps a map.
const SMALL_VARS: usize = 16;

#[derive(Clone)]
struct Vars {
    /// keyed by the interned name's address (see intern); empty while there are at most
    /// SMALL_VARS names
    map: FxMap<usize, usize>,
    /// one bit per name held (bloom_bit): a clear bit means the name is certainly not here
    bloom: u64,
    items: Vec<(Rc<str>, V, bool)>,
}

impl Vars {
    fn new() -> Vars {
        Vars { map: FxMap::default(), bloom: 0, items: Vec::new() }
    }
    fn len(&self) -> usize {
        self.items.len()
    }
    /// the slot of the name with this key
    #[inline]
    fn find(&self, key: usize) -> Option<usize> {
        if self.bloom & bloom_bit(key) == 0 {
            return None;
        }
        if self.items.len() <= SMALL_VARS {
            self.items.iter().position(|e| name_key(&e.0) == key)
        } else {
            self.map.get(&key).copied()
        }
    }
    #[inline]
    fn get(&self, name: &str) -> Option<&(Rc<str>, V, bool)> {
        self.find(name_key(name)).map(|i| &self.items[i])
    }
    #[inline]
    fn contains(&self, name: &str) -> bool {
        self.find(name_key(name)).is_some()
    }
    fn set(&mut self, name: &str, v: V, is_static: bool) {
        match self.find(name_key(name)) {
            Some(i) => {
                let it = &mut self.items[i];
                it.1 = v;
                it.2 = is_static;
            }
            None => self.push(intern(name), v, is_static),
        }
    }
    /// sets a name already interned (an Rc from the parser)
    fn set_interned(&mut self, name: &Rc<str>, v: V, is_static: bool) {
        match self.find(name_key(name)) {
            Some(i) => {
                let it = &mut self.items[i];
                it.1 = v;
                it.2 = is_static;
            }
            None => self.push(name.clone(), v, is_static),
        }
    }
    fn push(&mut self, k: Rc<str>, v: V, is_static: bool) {
        let key = name_key(&k);
        self.bloom |= bloom_bit(key);
        self.items.push((k, v, is_static));
        let n = self.items.len();
        if n == SMALL_VARS + 1 {
            for (i, e) in self.items.iter().enumerate() {
                self.map.insert(name_key(&e.0), i);
            }
        } else if n > SMALL_VARS + 1 {
            self.map.insert(key, n - 1);
        }
    }
    fn entries(&self) -> Vec<(Rc<str>, V, bool)> {
        self.items.clone()
    }
}

struct Scope {
    function_node: Option<Rc<Node>>,
    parent_scope: Option<ScopeRef>,
    vars: Vars,
}
type ScopeRef = Rc<RefCell<Scope>>;

/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn new_scope(function_node: Option<Rc<Node>>, parent: Option<ScopeRef>, variable_names: &[Rc<str>]) -> ScopeRef {
    let mut vars = Vars::new();
    vars.items.reserve(variable_names.len());
    for n in variable_names {
        vars.set_interned(n, V::Unassigned, false);
    }
    register_scope(Rc::new(RefCell::new(Scope { function_node, parent_scope: parent, vars })))
}

thread_local! {
    /// a function's call scopes that no one holds any more, by the function's node: (how many
    /// names a fresh one has, the scopes, all reset to unassigned)
    static SCOPE_POOL: RefCell<FxMap<usize, (usize, Vec<ScopeRef>)>> = RefCell::new(FxMap::default());
}

/// new_scope for a call of the function `tree`: a pooled one if there is one (the same names in
/// the same slots, all unassigned), with this call's parent
#[inline]
fn call_scope(tree: &Rc<Node>, parent: &Option<ScopeRef>, vars: &[Rc<str>]) -> ScopeRef {
    let key = Rc::as_ptr(tree) as usize;
    let pooled = SCOPE_POOL.with(|p| p.borrow_mut().get_mut(&key).and_then(|e| e.1.pop()));
    if let Some(sc) = pooled {
        sc.borrow_mut().parent_scope = parent.clone();
        return sc;
    }
    let sc = new_scope(Some(tree.clone()), parent.clone(), vars);
    let len = sc.borrow().vars.items.len();
    SCOPE_POOL.with(|p| {
        p.borrow_mut().entry(key).or_insert((len, Vec::new()));
    });
    sc
}

/// A call scope popped off the call stack: pooled for the next call of its function when nothing
/// else holds it (no function made in it, no drone copy) and it has just its own names; dropped
/// otherwise. Pooling drops its values and parent now, as dropping it would.
fn release_scope(sc: ScopeRef) {
    if Rc::strong_count(&sc) != 1 {
        return;
    }
    let key = match &sc.borrow().function_node {
        Some(n) => Rc::as_ptr(n) as usize,
        None => return,
    };
    SCOPE_POOL.with(|p| {
        let mut p = p.borrow_mut();
        if let Some(e) = p.get_mut(&key) {
            let ok = {
                let mut b = sc.borrow_mut();
                if b.vars.items.len() == e.0 {
                    pass_note_bulk(&*b as *const Scope as usize);
                    for it in b.vars.items.iter_mut() {
                        vdrop(std::mem::replace(&mut it.1, V::Unassigned));
                        it.2 = false;
                    }
                    b.parent_scope = None;
                    true
                } else {
                    false
                }
            };
            if ok {
                e.1.push(sc);
            }
        }
    });
}

thread_local! {
    /// every scope made by the current run on this thread (see ScopeSweep)
    static SCOPES: RefCell<Vec<std::rc::Weak<RefCell<Scope>>>> = RefCell::new(Vec::new());
}
fn register_scope(s: ScopeRef) -> ScopeRef {
    SCOPES.with(|v| v.borrow_mut().push(Rc::downgrade(&s)));
    s
}
/// A function value holds the scope it was defined in, which holds the function: such cycles
/// would keep every run's scopes (and all they hold) alive for good. When a run is over, this
/// empties every scope it made, which breaks them.
struct ScopeSweep;
impl Drop for ScopeSweep {
    fn drop(&mut self) {
        let pooled = SCOPE_POOL.with(|p| std::mem::take(&mut *p.borrow_mut()));
        drop(pooled);
        let scopes = SCOPES.with(|v| std::mem::take(&mut *v.borrow_mut()));
        for w in scopes {
            if let Some(sc) = w.upgrade() {
                let (vars, parent, f) = {
                    let mut b = sc.borrow_mut();
                    (std::mem::replace(&mut b.vars, Vars::new()), b.parent_scope.take(), b.function_node.take())
                };
                drop((vars, parent, f));
            }
        }
    }
}

/// whether a value holds no user function or module, so nothing in it leads to a scope (None
/// when it nests too deep to tell, e.g. a list that holds itself)
fn holds_no_code(v: &V, depth: u32) -> Option<bool> {
    let mut budget = HOLDS_NO_CODE_BUDGET;
    holds_no_code_in(v, depth, &mut budget)
}

/// How many values release_spawn_scopes looks at before giving up. A drone returning a big value
/// then keeps its copied scopes until the run ends (ScopeSweep frees them); nothing observable
/// changes. Scanning every returned value in full was 4.7% of a fastest_reset run's CPU.
const HOLDS_NO_CODE_BUDGET: u32 = 256;

fn holds_no_code_in(v: &V, depth: u32, budget: &mut u32) -> Option<bool> {
    if depth > 64 || *budget == 0 {
        return None;
    }
    *budget -= 1;
    match v {
        V::Func(f) => Some(f.syntax_tree.is_none() && f.parent_scope.is_none() && f.method_object.is_none()),
        V::Module(_) => Some(false),
        V::List(l) => {
            for e in l.borrow().iter() {
                if holds_no_code_in(e, depth + 1, budget)? == false {
                    return Some(false);
                }
            }
            Some(true)
        }
        V::Tuple(t) | V::Seq(t) => {
            for e in t.iter() {
                if holds_no_code_in(e, depth + 1, budget)? == false {
                    return Some(false);
                }
            }
            Some(true)
        }
        V::Dict(d) | V::Set(d) => {
            for (k, val) in d.borrow().entries().iter() {
                if holds_no_code_in(k, depth + 1, budget)? == false || holds_no_code_in(val, depth + 1, budget)? == false {
                    return Some(false);
                }
            }
            Some(true)
        }
        _ => Some(true),
    }
}

/// Not in the game: frees what a spawned drone's copied scopes hold when it ends, as ScopeSweep
/// would when the run ends. Its functions hold those scopes, which hold the functions, so they
/// would otherwise stay until then. Drones share nothing (spawn_drone and wait_for hand over
/// copies), so once a drone has ended only its return value could still lead into them: a value
/// with no function or module in it cannot.
fn release_spawn_scopes(st: &StRef, value: &V) {
    if st.borrow().spawn_scopes.is_empty() || holds_no_code(value, 0) != Some(true) {
        return;
    }
    let scopes = std::mem::take(&mut st.borrow_mut().spawn_scopes);
    for sc in scopes {
        let (vars, parent, f) = {
            let mut b = sc.borrow_mut();
            pass_note_bulk(&*b as *const Scope as usize);
            (std::mem::replace(&mut b.vars, Vars::new()), b.parent_scope.take(), b.function_node.take())
        };
        drop((vars, parent, f));
    }
}

/// Scope.SetVar
fn scope_set_var(scope: &ScopeRef, name: &str, value: V, is_static: bool) {
    let key = name_key(name);
    // Nothing else holds a scope while a variable is set.
    let mut s: &mut Scope = unsafe { &mut *scope.as_ptr() };
    let mut outer = false;
    loop {
        if outer {
            OUTER_STORE.with(|o| o.set(true));
        }
        outer = true;
        if let Some(i) = s.vars.find(key) {
            pass_note_store(s, i);
            let it = &mut s.vars.items[i];
            vdrop(std::mem::replace(&mut it.1, value));
            it.2 = is_static;
            return;
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &mut *p.as_ptr() },
            None => {
                s.vars.set(name, value, is_static);
                return;
            }
        }
    }
}

/// Scope.ImportVar
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn scope_import_var(scope: &ScopeRef, name: &str, value: V, mut is_static: bool) {
    pass_note_bulk(scope.as_ptr() as usize);
    let mut s = scope.borrow_mut();
    if let Some(e) = s.vars.get(name) {
        if !matches!(e.1, V::Unassigned) {
            is_static = false;
        }
    }
    s.vars.set(name, value, is_static);
}

/// Scope.Evaluate
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn scope_evaluate(scope: &ScopeRef, name: &str) -> R<(V, bool)> {
    scope_lookup(scope, name, None)
}

/// Scope.Evaluate, remembering in `cache` which scope up the chain held the name and at which
/// slot. Drones running the same function have scopes with the same names in the same order, so
/// the next lookup usually goes straight there: the scopes it passes must not hold the name (their
/// filter bit is clear) and the slot must hold this very name, or it falls back to the full search.
/// Either way the answer is the first scope up the chain that holds the name.
#[inline(always)]
fn scope_lookup(scope: &ScopeRef, name: &str, cache: Option<&Cell<u64>>) -> R<(V, bool)> {
    if let Some(c) = cache {
        if let Some(r) = scope_lookup_cached(scope, name_key(name), c.get()) {
            return Ok(r);
        }
    }
    scope_lookup_search(scope, name, cache)
}

/// The cached path of scope_lookup: the value if the cache still holds (and is assigned).
#[inline(always)]
fn scope_lookup_cached(scope: &ScopeRef, key: usize, c: u64) -> Option<(V, bool)> {
    if c == 0 {
        return None;
    }
    let bit = bloom_bit(key);
    let hops = (c & 0xff) - 1;
    let idx = (c >> 8) as usize;
    let mut s: &Scope = unsafe { &*scope.as_ptr() };
    for _ in 0..hops {
        if s.vars.bloom & bit != 0 && s.vars.find(key).is_some() {
            return None;
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &*p.as_ptr() },
            None => return None,
        }
    }
    match s.vars.items.get(idx) {
        Some(e) if name_key(&e.0) == key && !matches!(e.1, V::Unassigned) => Some((e.1.clone(), e.2)),
        _ => None,
    }
}

#[inline(never)]
fn scope_lookup_search(scope: &ScopeRef, name: &str, cache: Option<&Cell<u64>>) -> R<(V, bool)> {
    let key = name_key(name);
    let bit = bloom_bit(key);
    if let Some(c) = cache {
        let c = c.get();
        if c != 0 {
            let hops = (c & 0xff) - 1;
            let idx = (c >> 8) as usize;
            let mut s: &Scope = unsafe { &*scope.as_ptr() };
            let mut ok = true;
            for _ in 0..hops {
                if s.vars.bloom & bit != 0 {
                    ok = false;
                    break;
                }
                match &s.parent_scope {
                    Some(p) => s = unsafe { &*p.as_ptr() },
                    None => {
                        ok = false;
                        break;
                    }
                }
            }
            if ok {
                if let Some(e) = s.vars.items.get(idx) {
                    if name_key(&e.0) == key {
                        if matches!(e.1, V::Unassigned) {
                            return Err(err("error_use_before_assign", &[name.to_string()]));
                        }
                        return Ok((e.1.clone(), e.2));
                    }
                }
            }
        }
    }
    let mut hops = 0u64;
    let mut s: &Scope = unsafe { &*scope.as_ptr() };
    loop {
        if s.vars.bloom & bit != 0 {
            if let Some(i) = s.vars.find(key) {
                if let Some(c) = cache {
                    c.set(((i as u64) << 8) | (hops + 1));
                }
                let e = &s.vars.items[i];
                if matches!(e.1, V::Unassigned) {
                    return Err(err("error_use_before_assign", &[name.to_string()]));
                }
                return Ok((e.1.clone(), e.2));
            }
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &*p.as_ptr() },
            None => return Err(err("error_name_not_defined", &[name.to_string()])),
        }
        hops += 1;
    }
}

#[allow(dead_code)]
fn scope_evaluate_uncached(scope: &ScopeRef, name: &str) -> R<(V, bool)> {
    // Nothing else holds a scope mutably while a name is looked up.
    let mut s: &Scope = unsafe { &*scope.as_ptr() };
    loop {
        if let Some(e) = s.vars.get(name) {
            if matches!(e.1, V::Unassigned) {
                return Err(err("error_use_before_assign", &[name.to_string()]));
            }
            return Ok((e.1.clone(), e.2));
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &*p.as_ptr() },
            None => return Err(err("error_name_not_defined", &[name.to_string()])),
        }
    }
}

fn scope_ptr(s: &ScopeRef) -> usize {
    Rc::as_ptr(s) as *const u8 as usize
}

/// The registered (possibly still empty) copy of a scope.
fn scope_shell(s: &ScopeRef, copies: &mut Copies) -> ScopeRef {
    let p = scope_ptr(s);
    if let Some(c) = copies.scopes.get(&p) {
        return c.clone();
    }
    let ns = register_scope(Rc::new(RefCell::new(Scope {
        function_node: s.borrow().function_node.clone(),
        parent_scope: None,
        vars: Vars::new(),
    })));
    copies.scopes.insert(p, ns.clone());
    ns
}

/// Scope.DeepCopy
fn scope_deep_copy(s: &ScopeRef, copies: &mut Copies) -> ScopeRef {
    let ns = scope_shell(s, copies);
    if !copies.filled.insert(scope_ptr(s)) {
        return ns;
    }
    let parent = s.borrow().parent_scope.clone();
    if let Some(p) = parent {
        let np = scope_deep_copy(&p, copies);
        ns.borrow_mut().parent_scope = Some(np);
    }
    // Setting every name in order into the empty copy gives the same slots, name index and
    // bloom bits as the original's: copy those, and deep-copy the values.
    // (copying a value only reads the scopes it copies from, and fills in copies)
    let vars = {
        let b = s.borrow();
        let mut items = Vec::with_capacity(b.vars.items.len());
        let mut partial = false;
        for (k, v, st) in b.vars.items.iter() {
            let wanted = match &copies.reach {
                None => true,
                Some(r) => r.contains(&name_key(k)),
            };
            if wanted {
                items.push((k.clone(), deep_copy_el(v, copies), *st));
            } else {
                // never read (see spawn_reach): copied when a name it holds becomes reachable
                items.push((k.clone(), V::Unassigned, *st));
                partial = true;
            }
        }
        if partial {
            copies.partial.push((s.clone(), ns.clone()));
        }
        Vars { map: b.vars.map.clone(), bloom: b.vars.bloom, items }
    };
    pass_note_bulk(ns.as_ptr() as usize);
    ns.borrow_mut().vars = vars;
    ns
}

/// Scope.EvaluateConstant
fn evaluate_constant(s: &str) -> Option<V> {
    Some(match s {
        "True" => V::Bool(true),
        "False" => V::Bool(false),
        "None" => V::None,
        "Items" => V::Bag(NS_ITEMS),
        "Entities" => V::Bag(NS_ENTITIES),
        "Grounds" => V::Bag(NS_GROUNDS),
        "Unlocks" => V::Bag(NS_UNLOCKS),
        "Leaderboards" => V::Bag(NS_LEADERBOARDS),
        "Hats" => V::Bag(NS_HATS),
        "North" => V::Dir(0),
        "East" => V::Dir(1),
        "South" => V::Dir(2),
        "West" => V::Dir(3),
        _ => return None,
    })
}

/// PyConstBag.Evaluate
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn bag_evaluate(ns: u8, value: &str) -> R<V> {
    // The member names in scripts are interned (see intern): the same text, the same address,
    // so a found member is remembered by its address.
    thread_local! {
        static FOUND: RefCell<FxMap<(u8, usize, usize), &'static str>> = RefCell::new(FxMap::default());
    }
    let key = (ns, value.as_ptr() as usize, value.len());
    if let Some(n) = FOUND.with(|f| f.borrow().get(&key).copied()) {
        return Ok(V::Const(ns, n));
    }
    let r = bag_evaluate_uncached(ns, value);
    if let Ok(V::Const(_, n)) = &r {
        // only an interned name keeps its address for good
        if NAMES.with(|t| t.borrow().get(value).map_or(false, |i| i.as_ptr() == value.as_ptr())) {
            FOUND.with(|f| f.borrow_mut().insert(key, n));
        }
    }
    r
}

fn bag_evaluate_uncached(ns: u8, value: &str) -> R<V> {
    let lower = value.to_lowercase();
    match ns_members(ns).into_iter().find(|n| *n == lower) {
        Some(n) => Ok(V::Const(ns, n)),
        None => Err(err("error_invalid_const", &[format!("{}.{}", NS_NAMES[ns as usize], to_upper_snake(&lower))])),
    }
}

static ALL_KEY_WORDS: &[&str] = &[
    "def", "while", "for", "if", "else", "elif", "and", "or", "not", "True", "False", "None", "Entities", "Grounds",
    "Items", "Unlocks", "Leaderboards", "Hats", "North", "South", "West", "East", "pass", "break", "continue",
    "return", "global", "import", "from",
];

// ---------------------------------------------------------------------------------------------
// Tokenizer
// ---------------------------------------------------------------------------------------------
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum TT {
    NoToken, Ignore, Num, Identifier, Str, Def, BracketOpen, BracketClose, SquareBracketOpen, SquareBracketClose,
    CurlBraceOpen, CurlBraceClose, Comma, Colon, Dot, NewLine, Assign, If, Else, Elif, For, In, While, Or, And, Not,
    Compare, Add, Mult, Exp, Arrow, Union, Pass, Return, Break, Continue, Global, Import, From, Unknown,
}

#[derive(Clone)]
struct Token {
    ty: TT,
    /// (a keyword or symbol's text is the constant itself, not a copy)
    value: std::borrow::Cow<'static, str>,
    start: usize,
}

static CONSTANT_TOKENS: &[(&str, bool, TT)] = &[
    ("if", true, TT::If), ("else", true, TT::Else), ("for", true, TT::For), ("or", true, TT::Or),
    ("and", true, TT::And), ("return", true, TT::Return), ("def", true, TT::Def), ("while", true, TT::While),
    ("elif", true, TT::Elif), ("break", true, TT::Break), ("continue", true, TT::Continue), ("pass", true, TT::Pass),
    ("**", false, TT::Exp), ("==", false, TT::Compare), ("=", false, TT::Assign), ("!=", false, TT::Compare),
    ("<=", false, TT::Compare), (">=", false, TT::Compare), ("<", false, TT::Compare), (">", false, TT::Compare),
    ("(", false, TT::BracketOpen), (")", false, TT::BracketClose), ("+=", false, TT::Assign), ("+", false, TT::Add),
    ("-=", false, TT::Assign), ("->", false, TT::Arrow), ("-", false, TT::Add), ("*=", false, TT::Assign),
    ("//=", false, TT::Assign), ("//", false, TT::Mult), ("/=", false, TT::Assign), ("%=", false, TT::Assign),
    ("*", false, TT::Mult), ("/", false, TT::Mult), ("%", false, TT::Mult), ("[", false, TT::SquareBracketOpen),
    ("]", false, TT::SquareBracketClose), ("{", false, TT::CurlBraceOpen), ("}", false, TT::CurlBraceClose),
    (",", false, TT::Comma), (":", false, TT::Colon), ("|", false, TT::Union), ("global", true, TT::Global),
    ("import", true, TT::Import), ("from", true, TT::From),
];

fn is_word(c: char) -> bool {
    c.is_alphanumeric() || c == '_'
}

/// The tokens of a text, read front to back: one list per text for the whole process (see
/// shared_tokens), each parse with its own position in it.
struct TokenStream {
    toks: &'static [Token],
    pos: usize,
    last_string_index: usize,
}

impl TokenStream {
    #[inline]
    fn current(&self) -> Option<&Token> {
        self.toks.get(self.pos)
    }
    #[inline]
    fn cur_ty(&self) -> TT {
        self.toks.get(self.pos).map(|t| t.ty).unwrap_or(TT::NoToken)
    }
    #[inline]
    fn look_ahead_ty(&self) -> TT {
        self.toks.get(self.pos + 1).map(|t| t.ty).unwrap_or(TT::NoToken)
    }
    fn pop_front(&mut self) -> Option<Token> {
        let t = self.toks.get(self.pos)?.clone();
        self.pos += 1;
        Some(t)
    }
    fn current_string_end_index(&self) -> usize {
        match self.current() {
            None => self.last_string_index,
            Some(t) => t.start + t.value.chars().count(),
        }
    }
    fn current_string_start_index(&self) -> usize {
        match self.current() {
            None => self.last_string_index,
            Some(t) => t.start,
        }
    }
}

/// tokenize's output as it is built
struct TokenList {
    tokens: Vec<Token>,
    last_string_index: usize,
}
impl TokenList {
    fn add(&mut self, t: Token) {
        self.last_string_index = t.start + t.value.chars().count();
        self.tokens.push(t);
    }
}

/// Every text's tokens, made once per process: the worker threads all parse the same script, and
/// tokenizing it on each of them at once costs several times what it costs alone. (The text and
/// its tokens are kept for good; token values are slices of the text.)
static TOKEN_CACHE: std::sync::Mutex<Vec<(&'static str, Result<(&'static [Token], usize), String>)>> = std::sync::Mutex::new(Vec::new());
fn shared_tokens(code: &str) -> R<TokenStream> {
    let mut cache = TOKEN_CACHE.lock().unwrap_or_else(|e| e.into_inner());
    let found = cache.iter().find(|e| e.0 == code).map(|e| e.1.clone());
    let r = match found {
        Some(r) => r,
        None => {
            let original: &'static str = Box::leak(code.to_string().into_boxed_str());
            let r = tokenize(original).map(|l| (&*Box::leak(l.tokens.into_boxed_slice()), l.last_string_index));
            cache.push((original, r.clone()));
            r
        }
    };
    let (toks, last_string_index) = r?;
    Ok(TokenStream { toks, pos: 0, last_string_index })
}

/// Tokenizer.Tokenize; the regex alternatives are matched by hand in the same order.
fn tokenize(code: &'static str) -> R<TokenList> {
    let mut text: Vec<char> = Vec::with_capacity(code.len());
    text.extend(code.chars().map(|c| if c == '\u{0B}' { '\n' } else { c }));
    let mut stream = TokenList { tokens: Vec::with_capacity(code.len() / 3 + 16), last_string_index: 0 };
    // A token's value: its text as a slice of the code (the text with \u{0B} read as \n: the same
    // bytes, but for that one, so such a token gets its own copy).
    let ascii = code.is_ascii();
    let byte_at: Vec<usize> = if ascii { Vec::new() } else { code.char_indices().map(|(b, _)| b).chain(std::iter::once(code.len())).collect() };
    let slice = |from: usize, to: usize| -> std::borrow::Cow<'static, str> {
        let (b0, b1) = if ascii { (from, to) } else { (byte_at[from], byte_at[to]) };
        let v = &code[b0..b1];
        if v.contains('\u{0B}') { std::borrow::Cow::Owned(v.replace('\u{0B}', "\n")) } else { std::borrow::Cow::Borrowed(v) }
    };
    stream.add(Token { ty: TT::NewLine, value: "\n".into(), start: 0 });
    let n = text.len();
    let mut num = 0usize;
    let starts_with = |pos: usize, s: &str| -> bool {
        let mut i = pos;
        for c in s.chars() {
            if i >= n || text[i] != c {
                return false;
            }
            i += 1;
        }
        true
    };
    // CONSTANT_TOKENS as chars, tried in the same order
    let consts: Vec<(Vec<char>, bool, TT)> = CONSTANT_TOKENS.iter().map(|(t, b, ty)| (t.chars().collect(), *b, *ty)).collect();
    // the ones starting with each ASCII character, in that order (they all start with one)
    let mut by_first: Vec<Vec<usize>> = vec![Vec::new(); 128];
    for (i, (t, _, _)) in consts.iter().enumerate() {
        by_first[t[0] as usize].push(i);
    }
    let none: Vec<usize> = Vec::new();
    let boundary = |pos: usize| -> bool {
        // \b after a word character
        pos >= n || !is_word(text[pos])
    };
    'outer: while num < n {
        let first = text[num] as usize;
        for &ci in (if first < 128 { &by_first[first] } else { &none }).iter() {
            let (t, needs_boundary, ty) = &consts[ci];
            let len = t.len();
            if num + len > n || text[num..num + len] != t[..] {
                continue;
            }
            if *needs_boundary && num + len < n {
                let c = text[num + len];
                if c.is_alphanumeric() || c == '_' {
                    continue;
                }
            }
            stream.add(Token { ty: *ty, value: std::borrow::Cow::Borrowed(CONSTANT_TOKENS[ci].0), start: num });
            num += len;
            continue 'outer;
        }
        let c = text[num];
        let mut m: Option<(TT, usize)> = None;
        // NUM: (\d*\.)?\d+\b
        {
            let mut i = num;
            while i < n && text[i].is_ascii_digit() {
                i += 1;
            }
            if i < n && text[i] == '.' {
                let mut j = i + 1;
                while j < n && text[j].is_ascii_digit() {
                    j += 1;
                }
                if j > i + 1 && boundary(j) {
                    m = Some((TT::Num, j - num));
                }
            }
            if m.is_none() && i > num && boundary(i) {
                m = Some((TT::Num, i - num));
            }
        }
        // IN: (?:in|not\s+in)\b
        if m.is_none() {
            if starts_with(num, "in") && boundary(num + 2) {
                m = Some((TT::In, 2));
            } else if starts_with(num, "not") {
                let mut i = num + 3;
                while i < n && text[i].is_whitespace() {
                    i += 1;
                }
                if i > num + 3 && starts_with(i, "in") && boundary(i + 2) {
                    m = Some((TT::In, i + 2 - num));
                }
            }
        }
        // NOT: not\b
        if m.is_none() && starts_with(num, "not") && boundary(num + 3) {
            m = Some((TT::Not, 3));
        }
        // IDENTIFIER: [a-zA-Z_]\w*
        if m.is_none() && (c.is_ascii_alphabetic() || c == '_') {
            let mut i = num + 1;
            while i < n && is_word(text[i]) {
                i += 1;
            }
            m = Some((TT::Identifier, i - num));
        }
        // STRING: (['"])(.*?)\1
        if m.is_none() && (c == '\'' || c == '"') {
            let mut i = num + 1;
            while i < n && text[i] != '\n' && text[i] != c {
                i += 1;
            }
            if i < n && text[i] == c {
                m = Some((TT::Str, i + 1 - num));
            }
        }
        // NEW_LINE: \n( |\t)*
        if m.is_none() && c == '\n' {
            let mut i = num + 1;
            while i < n && (text[i] == ' ' || text[i] == '\t') {
                i += 1;
            }
            m = Some((TT::NewLine, i - num));
        }
        // IGNORE: whitespace other than \n
        if m.is_none() && c.is_whitespace() {
            let mut i = num;
            while i < n && text[i].is_whitespace() && text[i] != '\n' {
                i += 1;
            }
            m = Some((TT::Ignore, i - num));
        }
        // IGNORE: #.*
        if m.is_none() && c == '#' {
            let mut i = num;
            while i < n && text[i] != '\n' {
                i += 1;
            }
            m = Some((TT::Ignore, i - num));
        }
        if m.is_none() && c == '.' {
            m = Some((TT::Dot, 1));
        }
        if m.is_none() {
            let mut i = num;
            while i < n && !text[i].is_whitespace() {
                i += 1;
            }
            m = Some((TT::Unknown, i - num));
        }
        let (ty, len) = m.unwrap();
        if ty == TT::Unknown {
            let line = text[..num].iter().filter(|c| **c == '\n').count() + 1;
            return Err(format!("line {}: error_unknown_token `{}`", line, text[num..num + len].iter().collect::<String>()));
        }
        if ty != TT::Ignore {
            stream.add(Token { ty, value: slice(num, num + len), start: num });
        }
        num += len;
    }
    while let Some(last) = stream.tokens.last() {
        if last.ty != TT::NewLine {
            break;
        }
        stream.tokens.pop();
        stream.last_string_index = match stream.tokens.last() {
            Some(l) => l.start + l.value.chars().count(),
            None => 0,
        };
    }
    Ok(stream)
}

// ---------------------------------------------------------------------------------------------
// Syntax tree
// ---------------------------------------------------------------------------------------------
/// A binary operator, decided from its text once at parse time.
#[derive(Clone, Copy, PartialEq)]
enum BOp {
    And, Or, Dot, Index, Add, Sub, Mul, Div, FloorDiv, Mod, Pow, Other,
}
impl BOp {
    fn of(op: &str) -> BOp {
        match op {
            "and" => BOp::And,
            "or" => BOp::Or,
            "." => BOp::Dot,
            "[]" => BOp::Index,
            "+" => BOp::Add,
            "-" => BOp::Sub,
            "*" => BOp::Mul,
            "/" => BOp::Div,
            "//" => BOp::FloorDiv,
            "%" => BOp::Mod,
            "**" => BOp::Pow,
            _ => BOp::Other,
        }
    }
}
/// A comparison operator, decided from its text once at parse time. `Other` is text the game
/// does not recognise (e.g. "not  in" with two spaces), which it treats as true.
#[derive(Clone, Copy, PartialEq)]
enum COp {
    Eq, Ne, Ge, Le, Gt, Lt, In, NotIn, Other,
}
impl COp {
    fn of(op: &str) -> COp {
        match op {
            "==" => COp::Eq,
            "!=" => COp::Ne,
            ">=" => COp::Ge,
            "<=" => COp::Le,
            ">" => COp::Gt,
            "<" => COp::Lt,
            "in" => COp::In,
            "not in" => COp::NotIn,
            _ => COp::Other,
        }
    }
}

#[derive(Clone)]
enum NK {
    Seq,
    Value(Rc<str>),
    Literal(V),
    Call,
    Binary(Rc<str>, TT, BOp),
    Unary(Rc<str>),
    Comparison(Vec<Rc<str>>, Vec<COp>),
    Branch(bool),
    /// slots: [iterable, body, pattern]
    For,
    Assignment(Rc<str>),
    Def(Rc<str>, bool),
    /// slots: [body, default values...]
    Function { params: Vec<Rc<str>>, name: Rc<str>, vars: Vec<Rc<str>> },
    Return,
    Pass,
    Break,
    Continue,
    Global,
    Import { module_names: Vec<Rc<str>>, unpack: bool, unpack_all: bool, vars_to_unpack: Vec<Rc<str>>, is_static: bool },
    List,
    Tuple,
    Dict,
    Set,
    Bracket,
}

struct Node {
    kind: NK,
    slots: Vec<Rc<Node>>,
    word_start: usize,
    word_end: usize,
    file: Rc<FileInfo>,
    /// for a Value node: where its name was found last time, as (slot index << 8) | (scopes up + 1),
    /// 0 for not yet; see scope_lookup
    lookup: Cell<u64>,
    /// for a module's root or a FunctionNode: its compiled code (code_of)
    code: std::cell::OnceCell<Rc<Code>>,
    /// for a FunctionNode: every name its code mentions (tree_names)
    names: std::cell::OnceCell<Rc<[usize]>>,
}

struct FileInfo {
    name: String,
    line_starts: Vec<usize>,
}

impl FileInfo {
    fn line_of(&self, pos: usize) -> usize {
        match self.line_starts.binary_search(&pos) {
            Ok(i) => i + 1,
            Err(i) => i,
        }
    }
}

/// Parser-side node: owned so the parser can rotate operator chains the way the C# does.
struct PN {
    kind: NK,
    slots: Vec<PN>,
    start: usize,
    end: usize,
}

impl PN {
    fn new(kind: NK, start: usize, end: usize) -> PN {
        PN { kind, slots: Vec::new(), start, end }
    }
    fn with(kind: NK, start: usize, end: usize, slots: Vec<PN>) -> PN {
        PN { kind, slots, start, end }
    }
    fn into_node(self, file: &Rc<FileInfo>) -> Rc<Node> {
        Rc::new(Node {
            kind: self.kind,
            slots: self.slots.into_iter().map(|s| s.into_node(file)).collect(),
            word_start: self.start,
            word_end: self.end,
            file: file.clone(),
            lookup: Cell::new(0),
            code: std::cell::OnceCell::new(),
            names: std::cell::OnceCell::new(),
        })
    }
}

type SetRef = Rc<RefCell<HashSet<String>>>;
fn new_set() -> SetRef {
    Rc::new(RefCell::new(HashSet::new()))
}

struct Parser {
    stream: TokenStream,
    file: Rc<FileInfo>,
}

static OPERATORS: &[(&[TT], u8)] = &[
    (&[TT::Or], 0),
    (&[TT::And], 0),
    (&[TT::Not], 1),
    (&[TT::Compare, TT::In], 0),
    (&[TT::Add], 0),
    (&[TT::Mult], 0),
    (&[TT::Add], 1),
    (&[TT::Exp], 0),
    (&[TT::BracketOpen, TT::SquareBracketOpen, TT::Dot], 2),
];

impl Parser {
    fn perr<T>(&self, msg: &str, start: usize) -> R<T> {
        Err(format!("{}.py line {}: {}", self.file.name, self.file.line_of(start), msg))
    }
    fn cur(&self) -> TT {
        self.stream.cur_ty()
    }
    fn consume_any(&mut self) -> R<Token> {
        match self.stream.pop_front() {
            Some(t) => Ok(t),
            None => self.perr("error_unexpected_token", self.stream.last_string_index),
        }
    }
    /// TokenStream.Consume
    fn consume(&mut self, ty: TT, error: Option<&str>) -> R<Token> {
        let (cur_ty, start) = match self.stream.current() {
            None => {
                return self.perr(
                    error.unwrap_or(&format!("error_unexpected_token (expected {:?})", ty)),
                    self.stream.last_string_index,
                )
            }
            Some(t) => (t.ty, t.start),
        };
        if ty != TT::NoToken && cur_ty != ty {
            return self.perr(error.unwrap_or(&format!("error_unexpected_token (expected {:?})", ty)), start);
        }
        Ok(self.stream.pop_front().unwrap())
    }

    /// Parser.Parse
    fn parse(mut self) -> R<Rc<Node>> {
        let all_vars = new_set();
        let imported = new_set();
        let hash_set = new_set();
        let tree = self.block(-1, &hash_set, &hash_set, &all_vars, &imported, true, true)?;
        if self.stream.current().is_some() {
            return self.perr("error_code_after_block", self.stream.current_string_start_index());
        }
        let file = self.file.clone();
        Ok(tree.into_node(&file))
    }

    fn function(&mut self, indentation: i32, all_vars: &SetRef, imported: &SetRef, global: bool, is_static: bool) -> R<PN> {
        let token = self.consume(TT::Def, None)?;
        let token2 = self.consume(TT::Identifier, None)?;
        self.optional_generic_type_annotation()?;
        self.consume(TT::BracketOpen, None)?;
        self.line_breaks();
        let hash_set = new_set();
        let mut list: Vec<Rc<str>> = Vec::new();
        let mut list2: Vec<PN> = Vec::new();
        let mut flag = false;
        loop {
            if self.cur() == TT::BracketClose {
                break;
            }
            let value = self.consume(TT::Identifier, None)?.value;
            list.push(intern(value.as_ref()));
            hash_set.borrow_mut().insert(value.to_string());
            all_vars.borrow_mut().insert(value.into_owned());
            self.optional_variable_type_annotation()?;
            self.line_breaks();
            if self.cur() == TT::Assign {
                self.consume(TT::Assign, None)?;
                self.line_breaks();
                list2.push(self.expression(0, true, TT::NoToken, false)?);
                flag = true;
            } else if flag {
                return self.perr("error_missing_default_parameter", token.start);
            }
            if self.cur() != TT::Comma {
                break;
            }
            self.consume(TT::Comma, None)?;
            self.line_breaks();
        }
        self.consume(TT::BracketClose, None)?;
        self.optional_return_type_annotation()?;
        let token3 = self.consume_colon()?;
        let body = self.block(indentation, &hash_set, &new_set(), all_vars, imported, false, true)?;
        let mut vars: Vec<Rc<str>> = hash_set.borrow().iter().map(|s| intern(s.as_str())).collect();
        vars.sort();
        let name: Rc<str> = intern(token2.value.as_ref());
        let mut function_node = PN::new(
            NK::Function { params: list, name: name.clone(), vars },
            token.start,
            token3.start + token3.value.chars().count(),
        );
        function_node.slots.push(body);
        for item in list2 {
            function_node.slots.push(item);
        }
        Ok(PN::with(NK::Def(name, is_static), token.start, token.start + token.value.len(), vec![function_node]))
    }

    fn block(&mut self, prev_indentation: i32, vars: &SetRef, global_vars: &SetRef, all_vars: &SetRef, imported: &SetRef, global: bool, is_static: bool) -> R<PN> {
        if global && self.stream.current().is_none() {
            return Ok(PN::new(NK::Seq, 0, 0));
        }
        if self.cur() != TT::NewLine {
            return self.perr("error_no_statements", self.stream.current_string_start_index());
        }
        let mut start_index = self.stream.current_string_start_index() + 1;
        let indentation = self.get_indentation()?;
        if indentation <= prev_indentation {
            return self.perr("error_not_enough_indentation", start_index);
        }
        let mut list = Vec::new();
        let mut num = indentation;
        while num == indentation {
            self.consume(TT::NewLine, None)?;
            list.push(self.statement(indentation, vars, global_vars, all_vars, imported, global, is_static)?);
            if self.cur() != TT::NewLine {
                break;
            }
            num = self.get_indentation()?;
        }
        start_index = self.stream.current_string_start_index() + 1;
        if num > indentation {
            return self.perr("error_too_much_indentation", start_index);
        }
        if !global && list.is_empty() {
            return self.perr("error_no_statements", start_index);
        }
        Ok(PN::with(NK::Seq, 0, 0, list))
    }

    fn statement(&mut self, indentation: i32, vars: &SetRef, global_vars: &SetRef, all_vars: &SetRef, imported: &SetRef, global: bool, is_static: bool) -> R<PN> {
        let add_var = |name: &str| {
            if !global_vars.borrow().contains(name) {
                vars.borrow_mut().insert(name.to_string());
            }
            all_vars.borrow_mut().insert(name.to_string());
        };
        match self.cur() {
            TT::Def => {
                let def_node = self.function(indentation, all_vars, imported, global, is_static)?;
                if let NK::Def(name, _) = &def_node.kind {
                    add_var(name);
                }
                return Ok(def_node);
            }
            TT::Pass => {
                let t = self.consume(TT::Pass, None)?;
                return Ok(PN::new(NK::Pass, t.start, t.start + t.value.len()));
            }
            TT::Break => {
                let t = self.consume(TT::Break, None)?;
                return Ok(PN::new(NK::Break, t.start, t.start + t.value.len()));
            }
            TT::Continue => {
                let t = self.consume(TT::Continue, None)?;
                return Ok(PN::new(NK::Continue, t.start, t.start + t.value.len()));
            }
            TT::Return => {
                let t = self.consume(TT::Return, None)?;
                let mut node = PN::new(NK::Return, t.start, t.start + t.value.len());
                if self.stream.current().is_some() && self.cur() != TT::NewLine {
                    node.slots.push(self.tuple_or_expression(false, TT::BracketClose, None, false)?);
                }
                return Ok(node);
            }
            TT::Global => {
                self.consume(TT::Global, None)?;
                let t = self.consume(TT::Identifier, None)?;
                self.optional_variable_type_annotation()?;
                if vars.borrow().contains(t.value.as_ref()) {
                    return self.perr(&err("error_assign_before_global", &[t.value.to_string()]), t.start);
                }
                global_vars.borrow_mut().insert(t.value.to_string());
                return Ok(PN::new(NK::Global, t.start, t.start + t.value.len()));
            }
            TT::Import => {
                let t = self.consume(TT::Import, None)?;
                let list = self.sequence_of_identifiers(Some("error_invalid_import"))?;
                for item in list.iter() {
                    add_var(item);
                }
                let end = self.stream.current_string_start_index().saturating_sub(1);
                return Ok(PN::new(
                    NK::Import {
                        module_names: list.iter().map(|s| intern(s.as_str())).collect(),
                        unpack: false,
                        unpack_all: false,
                        vars_to_unpack: Vec::new(),
                        is_static,
                    },
                    t.start,
                    end,
                ));
            }
            TT::From => {
                let t = self.consume(TT::From, None)?;
                let t8 = self.consume(TT::Identifier, Some("error_invalid_import"))?;
                self.consume(TT::Import, Some("error_invalid_import"))?;
                let module: Rc<str> = intern(t8.value.as_ref());
                if self.stream.current().map(|c| c.value == "*").unwrap_or(false) {
                    if !global {
                        return self.perr("error_wildcard_imports_not_allowed_in_function", self.stream.current_string_start_index());
                    }
                    self.consume(TT::Mult, None)?;
                    imported.borrow_mut().insert(t8.value.to_string());
                    return Ok(PN::new(
                        NK::Import { module_names: vec![module], unpack: true, unpack_all: true, vars_to_unpack: Vec::new(), is_static },
                        t.start,
                        self.stream.current_string_start_index(),
                    ));
                }
                let list2 = self.sequence_of_identifiers(None)?;
                for item in list2.iter() {
                    add_var(item);
                }
                return Ok(PN::new(
                    NK::Import {
                        module_names: vec![module],
                        unpack: true,
                        unpack_all: false,
                        vars_to_unpack: list2.iter().map(|s| intern(s.as_str())).collect(),
                        is_static,
                    },
                    t.start,
                    self.stream.current_string_start_index(),
                ));
            }
            TT::While | TT::For | TT::If => {
                return self.flow_controll(indentation, vars, global_vars, all_vars, imported, false);
            }
            _ => {}
        }
        let node2 = self.tuple_or_expression(false, TT::Assign, None, true)?;
        if self.cur() == TT::Assign {
            return self.assignment(node2, vars, global_vars, all_vars);
        }
        if let NK::Value(value) = &node2.kind {
            if is_builtin_name(value) {
                return self.perr(&err("error_not_a_statement2", &[format!("{}()", value)]), node2.start);
            }
        }
        Ok(node2)
    }

    fn sequence_of_identifiers(&mut self, error: Option<&str>) -> R<Vec<String>> {
        let mut list = Vec::new();
        if self.cur() == TT::BracketOpen {
            self.consume(TT::BracketOpen, None)?;
            self.line_breaks();
            list.push(self.consume(TT::Identifier, error)?.value.into_owned());
            self.line_breaks();
            loop {
                if self.cur() == TT::Comma {
                    self.consume(TT::Comma, None)?;
                    self.line_breaks();
                    if self.cur() == TT::BracketClose {
                        self.consume(TT::BracketClose, None)?;
                        break;
                    }
                    list.push(self.consume(TT::Identifier, error)?.value.into_owned());
                    self.line_breaks();
                    continue;
                }
                self.consume(TT::BracketClose, error)?;
                break;
            }
        } else {
            list.push(self.consume(TT::Identifier, error)?.value.into_owned());
            while self.cur() == TT::Comma {
                self.consume(TT::Comma, None)?;
                list.push(self.consume(TT::Identifier, error)?.value.into_owned());
            }
            if let Some(e) = error {
                if self.stream.current().is_some() && self.cur() != TT::NewLine {
                    return self.perr(e, self.stream.current_string_start_index());
                }
            }
        }
        Ok(list)
    }

    fn assignment(&mut self, lhs: PN, vars: &SetRef, global_vars: &SetRef, all_vars: &SetRef) -> R<PN> {
        let token = self.consume(TT::Assign, None)?;
        let item = self.tuple_or_expression(false, TT::BracketClose, None, false)?;
        self.check_assignment_lhs_rec(&lhs, vars, global_vars, all_vars)?;
        Ok(PN::with(
            NK::Assignment(Rc::from(token.value.as_ref())),
            token.start,
            token.start + token.value.len(),
            vec![lhs, item],
        ))
    }

    fn check_assignment_lhs_rec(&self, lhs: &PN, vars: &SetRef, global_vars: &SetRef, all_vars: &SetRef) -> R<()> {
        match &lhs.kind {
            NK::Value(value) => {
                if ALL_KEY_WORDS.contains(&value.as_ref()) || evaluate_constant(value).is_some() {
                    return self.perr(&err("error_reserved_keyword", &[value.to_string()]), lhs.start);
                }
                if !global_vars.borrow().contains(value.as_ref()) {
                    vars.borrow_mut().insert(value.to_string());
                }
                all_vars.borrow_mut().insert(value.to_string());
                Ok(())
            }
            NK::Tuple | NK::List => {
                for slot in lhs.slots[0].slots.iter() {
                    self.check_assignment_lhs_rec(slot, vars, global_vars, all_vars)?;
                }
                Ok(())
            }
            NK::Bracket => self.check_assignment_lhs_rec(&lhs.slots[0], vars, global_vars, all_vars),
            NK::Binary(op, _, _) if op.as_ref() == "." || (op.as_ref() == "[]" && lhs.slots[1].slots.len() == 1) => Ok(()),
            _ => self.perr("error_invalid_assign_expr", lhs.start),
        }
    }

    fn flow_controll(&mut self, indentation: i32, vars: &SetRef, global_vars: &SetRef, all_vars: &SetRef, imported: &SetRef, is_elif: bool) -> R<PN> {
        let mut flag = false;
        let mut pattern: Option<PN> = None;
        let mut node;
        if self.cur() == TT::While {
            let t = self.consume(TT::While, None)?;
            node = PN::new(NK::Branch(true), t.start, t.start + t.value.len());
        } else if self.cur() == TT::For {
            let t = self.consume(TT::For, None)?;
            let node2 = self.tuple_or_expression(false, TT::In, None, false)?;
            self.check_assignment_lhs_rec(&node2, vars, global_vars, all_vars)?;
            node = PN::new(NK::For, t.start, t.start + t.value.len());
            self.consume(TT::In, Some("error_invalid_for_syntax"))?;
            pattern = Some(node2);
        } else {
            let t = self.consume(if is_elif { TT::Elif } else { TT::If }, None)?;
            node = PN::new(NK::Branch(false), t.start, t.start + t.value.len());
            flag = true;
        }
        let item = self.tuple_or_expression(false, TT::BracketClose, None, false)?;
        if self.cur() == TT::Assign {
            return self.perr("error_unexpected_assign", self.stream.current_string_start_index());
        }
        self.consume_colon()?;
        let item2 = self.block(indentation, vars, global_vars, all_vars, imported, false, false)?;
        node.slots.push(item);
        node.slots.push(item2);
        if let Some(p) = pattern {
            node.slots.push(p);
        }
        if flag && self.stream.look_ahead_ty() == TT::Else && self.get_indentation()? == indentation {
            self.consume(TT::NewLine, Some("error_new_line_expected"))?;
            self.consume(TT::Else, None)?;
            self.consume_colon()?;
            node.slots.push(self.block(indentation, vars, global_vars, all_vars, imported, false, false)?);
            return Ok(node);
        }
        if flag && self.stream.look_ahead_ty() == TT::Elif && self.get_indentation()? == indentation {
            self.consume(TT::NewLine, Some("error_new_line_expected"))?;
            node.slots.push(self.flow_controll(indentation, vars, global_vars, all_vars, imported, true)?);
        }
        Ok(node)
    }

    /// Parser.Sequence; returns (node, keyValuePairs)
    fn sequence(&mut self, end_token: TT, allow_key_value_pairs: bool, line_breaks: bool) -> R<(PN, bool)> {
        let mut key_value_pairs = true;
        let mut node = PN::new(NK::Seq, 0, 0);
        if line_breaks {
            self.line_breaks();
        }
        if self.cur() == end_token && self.stream.current().is_some() {
            return Ok((node, key_value_pairs));
        }
        let cur_is_newline = self.cur() == TT::NewLine;
        if !((!cur_is_newline || line_breaks) && (self.stream.current().is_some() || line_breaks)) {
            return Ok((node, key_value_pairs));
        }
        loop {
            let item = self.expression(0, line_breaks, end_token, false)?;
            if line_breaks {
                self.line_breaks();
            }
            if self.cur() == TT::Colon {
                if !key_value_pairs || !allow_key_value_pairs {
                    return self.perr("error_invalid_expression", self.stream.current_string_start_index());
                }
                self.consume(TT::Colon, Some("error_wrong_dict_literal"))?;
                if line_breaks {
                    self.line_breaks();
                }
                let item2 = self.expression(0, line_breaks, end_token, false)?;
                node.slots.push(item);
                node.slots.push(item2);
            } else {
                if key_value_pairs && !node.slots.is_empty() {
                    return self.perr("error_invalid_expression", self.stream.current_string_start_index());
                }
                node.slots.push(item);
                key_value_pairs = false;
            }
            if line_breaks {
                self.line_breaks();
            }
            let flag = self.cur() == TT::Comma;
            if flag {
                self.consume(TT::Comma, None)?;
                if line_breaks {
                    self.line_breaks();
                }
            }
            let flag2 = if self.stream.current().is_some() && self.cur() == end_token {
                true
            } else if self.cur() == TT::NewLine && !line_breaks {
                true
            } else {
                self.stream.current().is_none() && !line_breaks
            };
            if flag2 {
                break;
            }
            if !flag {
                let key = if line_breaks { "error_expected_close_token" } else { "error_invalid_expression" };
                return self.perr(key, self.stream.current_string_start_index());
            }
        }
        Ok((node, key_value_pairs))
    }

    fn tuple_or_expression(&mut self, can_line_break: bool, end_of_tuple: TT, start_expr: Option<PN>, is_leftmost: bool) -> R<PN> {
        if start_expr.is_none() && self.stream.current().is_some() && self.cur() == end_of_tuple {
            let p = self.stream.current_string_start_index();
            return Ok(PN::with(NK::Tuple, p, p, vec![PN::new(NK::Seq, 0, 0)]));
        }
        let node = match start_expr {
            Some(n) => n,
            None => self.expression(0, can_line_break, end_of_tuple, is_leftmost)?,
        };
        if self.cur() == TT::Comma {
            self.consume(TT::Comma, None)?;
            let (mut node2, _) = self.sequence(end_of_tuple, false, can_line_break)?;
            node2.slots.insert(0, node);
            let p = self.stream.current_string_start_index();
            return Ok(PN::with(NK::Tuple, p, p, vec![node2]));
        }
        Ok(node)
    }

    fn expression(&mut self, mut op_index: usize, can_line_break: bool, exclude_token: TT, is_leftmost: bool) -> R<PN> {
        if can_line_break {
            self.line_breaks();
        }
        // A number, string or name right before `,` `]` `}` `)` (or a number or string before `:`)
        // passes through every operator level untouched: straight to the atom.
        match (self.cur(), self.stream.look_ahead_ty()) {
            (TT::Num | TT::Str | TT::Identifier, TT::Comma | TT::SquareBracketClose | TT::CurlBraceClose | TT::BracketClose)
            | (TT::Num | TT::Str, TT::Colon) => return self.atomic_expression(is_leftmost),
            _ => {}
        }
        if op_index < OPERATORS.len() && OPERATORS[op_index].0.contains(&exclude_token) {
            op_index += 1;
        }
        if op_index < OPERATORS.len() {
            return match OPERATORS[op_index].1 {
                0 => self.binary_expression(op_index, can_line_break, exclude_token, is_leftmost),
                1 => self.unary_expression(op_index, can_line_break, exclude_token, is_leftmost),
                _ => self.index_dot_or_call_expression(op_index, can_line_break, exclude_token, is_leftmost),
            };
        }
        self.atomic_expression(is_leftmost)
    }

    fn line_breaks(&mut self) {
        while self.cur() == TT::NewLine {
            self.stream.pop_front();
        }
    }

    fn optional_variable_type_annotation(&mut self) -> R<()> {
        if self.cur() != TT::Colon {
            return Ok(());
        }
        let la = self.stream.look_ahead_ty();
        if la != TT::Str && la != TT::Identifier {
            return Ok(());
        }
        self.consume(TT::Colon, None)?;
        self.type_expression(false)
    }
    fn optional_return_type_annotation(&mut self) -> R<()> {
        if self.cur() == TT::Arrow {
            self.consume(TT::Arrow, None)?;
            self.type_expression(false)?;
        }
        Ok(())
    }
    fn optional_generic_type_annotation(&mut self) -> R<()> {
        if self.cur() == TT::SquareBracketOpen {
            self.type_expression_list()?;
        }
        Ok(())
    }
    fn type_expression(&mut self, identifier_is_optional: bool) -> R<()> {
        if self.cur() == TT::Str {
            self.consume(TT::Str, None)?;
            return Ok(());
        }
        if identifier_is_optional {
            if self.cur() == TT::Identifier {
                self.consume(TT::Identifier, None)?;
            }
        } else {
            self.consume(TT::Identifier, None)?;
        }
        if self.cur() == TT::SquareBracketOpen {
            self.type_expression_list()?;
        }
        if self.cur() == TT::Union {
            self.consume(TT::Union, None)?;
            self.type_expression(false)?;
        }
        Ok(())
    }
    fn type_expression_list(&mut self) -> R<()> {
        self.consume(TT::SquareBracketOpen, None)?;
        if self.cur() == TT::BracketOpen {
            self.consume(TT::BracketOpen, None)?;
            self.consume(TT::BracketClose, None)?;
        } else {
            self.type_expression(true)?;
            while self.cur() == TT::Comma {
                self.consume(TT::Comma, None)?;
                if self.cur() == TT::SquareBracketClose {
                    break;
                }
                self.type_expression(true)?;
            }
        }
        self.consume(TT::SquareBracketClose, None)?;
        Ok(())
    }

    fn bracket_expression(&mut self) -> R<PN> {
        self.consume(TT::BracketOpen, None)?;
        let node = self.tuple_or_expression(true, TT::BracketClose, None, false)?;
        self.line_breaks();
        self.consume(TT::BracketClose, None)?;
        Ok(PN::with(NK::Bracket, node.start, node.end, vec![node]))
    }

    fn binary_expression(&mut self, op_index: usize, can_line_break: bool, exclude_token: TT, is_leftmost: bool) -> R<PN> {
        if can_line_break {
            self.line_breaks();
        }
        let node = self.expression(op_index + 1, can_line_break, exclude_token, is_leftmost)?;
        if can_line_break {
            self.line_breaks();
        }
        let types = OPERATORS[op_index].0;
        for item in types.iter() {
            if self.cur() != *item {
                continue;
            }
            if *item == TT::Compare || *item == TT::In {
                let start = node.start;
                let mut list = vec![node];
                let mut list2: Vec<Rc<str>> = Vec::new();
                while self.cur() == TT::Compare || self.cur() == TT::In {
                    let token = self.consume_any()?;
                    list.push(self.binary_expression(op_index + 1, can_line_break, exclude_token, false)?);
                    list2.push(Rc::from(token.value.as_ref()));
                }
                let cops = list2.iter().map(|o| COp::of(o)).collect();
                return Ok(PN::with(NK::Comparison(list2, cops), start, self.stream.current_string_end_index(), list));
            }
            let token2 = self.consume(*item, None)?;
            let mut node2 = self.binary_expression(op_index, can_line_break, exclude_token, false)?;
            let mut node3 = PN::new(
                NK::Binary(Rc::from(token2.value.as_ref()), token2.ty, BOp::of(&token2.value)),
                token2.start,
                token2.start + token2.value.len(),
            );
            node3.slots.push(node);
            let same_level = |n: &PN| matches!(&n.kind, NK::Binary(_, t, _) if types.contains(t));
            if !same_level(&node2) {
                node3.slots.push(node2);
                return Ok(node3);
            }
            // Re-hang the right-recursive parse so the operators associate to the left.
            let mut node4: &mut PN = &mut node2;
            while same_level(&node4.slots[0]) {
                node4 = &mut node4.slots[0];
            }
            let left = std::mem::replace(&mut node4.slots[0], PN::new(NK::Pass, 0, 0));
            node3.slots.push(left);
            node4.slots[0] = node3;
            return Ok(node2);
        }
        Ok(node)
    }

    fn unary_expression(&mut self, op_index: usize, can_line_break: bool, exclude_token: TT, is_leftmost: bool) -> R<PN> {
        if can_line_break {
            self.line_breaks();
        }
        for item2 in OPERATORS[op_index].0.iter() {
            if self.cur() == *item2 {
                let token = self.consume(*item2, None)?;
                let item = self.expression(op_index, can_line_break, TT::NoToken, false)?;
                return Ok(PN::with(
                    NK::Unary(Rc::from(token.value.as_ref())),
                    token.start,
                    token.start + token.value.len(),
                    vec![item],
                ));
            }
        }
        self.expression(op_index + 1, can_line_break, exclude_token, is_leftmost)
    }

    fn index_dot_or_call_expression(&mut self, op_index: usize, can_line_break: bool, exclude_token: TT, is_leftmost: bool) -> R<PN> {
        if can_line_break {
            self.line_breaks();
        }
        let mut node = self.expression(op_index + 1, can_line_break, exclude_token, is_leftmost)?;
        if can_line_break {
            self.line_breaks();
        }
        loop {
            match self.cur() {
                TT::SquareBracketOpen => {
                    let token = self.consume(TT::SquareBracketOpen, None)?;
                    let mut node2 = PN::new(NK::Seq, 0, 0);
                    node2.slots.push(self.slice_index(false)?);
                    if self.cur() == TT::Colon {
                        self.consume(TT::Colon, None)?;
                        node2.slots.push(self.slice_index(true)?);
                        if self.cur() == TT::Colon {
                            self.consume(TT::Colon, None)?;
                            self.line_breaks();
                            if self.cur() != TT::SquareBracketClose {
                                node2.slots.push(self.expression(0, true, TT::NoToken, false)?);
                            }
                        }
                    }
                    self.line_breaks();
                    self.consume(TT::SquareBracketClose, None)?;
                    node = PN::with(
                        NK::Binary(Rc::from("[]"), TT::BracketOpen, BOp::Index),
                        token.start,
                        token.start + token.value.len(),
                        vec![node, node2],
                    );
                }
                TT::BracketOpen => {
                    let token2 = self.consume(TT::BracketOpen, None)?;
                    let (item, _) = self.sequence(TT::BracketClose, false, true)?;
                    self.consume(TT::BracketClose, None)?;
                    node = PN::with(NK::Call, token2.start, token2.start + token2.value.len(), vec![node, item]);
                }
                TT::Dot => {
                    let token3 = self.consume(TT::Dot, None)?;
                    let token4 = self.consume(TT::Identifier, None)?;
                    if let NK::Literal(V::Bag(ns)) = &node.kind {
                        match bag_evaluate(*ns, &token4.value) {
                            Ok(v) => {
                                node = PN::new(NK::Literal(v), node.start, token4.start + token4.value.len());
                            }
                            Err(e) => return self.perr(&e, node.start),
                        }
                    } else {
                        let item2 = PN::new(
                            NK::Value(intern(token4.value.as_ref())),
                            token4.start,
                            token4.start + token4.value.len(),
                        );
                        node = PN::with(
                            NK::Binary(Rc::from("."), TT::Dot, BOp::Dot),
                            token3.start,
                            token3.start + token3.value.len(),
                            vec![node, item2],
                        );
                    }
                }
                _ => break,
            }
        }
        Ok(node)
    }

    fn slice_index(&mut self, could_be_last_slice: bool) -> R<PN> {
        self.line_breaks();
        let node;
        if self.cur() != TT::Colon && !(self.cur() == TT::SquareBracketClose && could_be_last_slice) {
            let mut n = self.expression(0, true, TT::NoToken, false)?;
            if self.cur() != TT::Colon {
                n = self.tuple_or_expression(true, TT::SquareBracketClose, Some(n), false)?;
            }
            node = n;
        } else {
            let p = self.stream.current_string_start_index();
            node = PN::new(NK::Literal(V::None), p, p);
        }
        self.line_breaks();
        Ok(node)
    }

    fn atomic_expression(&mut self, can_be_type_annotated: bool) -> R<PN> {
        match self.cur() {
            TT::BracketOpen => self.bracket_expression(),
            TT::SquareBracketOpen => {
                let s = self.stream.current_string_start_index();
                let e = self.stream.current_string_end_index();
                self.consume(TT::SquareBracketOpen, None)?;
                let (item, _) = self.sequence(TT::SquareBracketClose, false, true)?;
                self.consume(TT::SquareBracketClose, None)?;
                Ok(PN::with(NK::List, s, e, vec![item]))
            }
            TT::CurlBraceOpen => {
                let s = self.stream.current_string_start_index();
                let e = self.stream.current_string_end_index();
                self.consume(TT::CurlBraceOpen, None)?;
                let (item2, kv) = self.sequence(TT::CurlBraceClose, true, true)?;
                self.consume(TT::CurlBraceClose, None)?;
                Ok(PN::with(if kv { NK::Dict } else { NK::Set }, s, e, vec![item2]))
            }
            TT::Num => {
                let token = self.consume(TT::Num, None)?;
                let num: f64 = match token.value.parse::<f64>() {
                    Ok(n) => n,
                    Err(_) => return self.perr("error_invalid_number_format", token.start),
                };
                Ok(PN::new(NK::Literal(V::Num(num)), token.start, token.start + token.value.len()))
            }
            TT::Str => {
                let token2 = self.consume(TT::Str, None)?;
                let chars: Vec<char> = token2.value.chars().collect();
                let inner: String = chars[1..chars.len() - 1].iter().collect();
                Ok(PN::new(NK::Literal(new_str(&inner)), token2.start, token2.start + chars.len()))
            }
            TT::Identifier => {
                let token3 = self.consume(TT::Identifier, None)?;
                if can_be_type_annotated {
                    self.optional_variable_type_annotation()?;
                }
                let end = token3.start + token3.value.chars().count();
                if let Some(v) = evaluate_constant(&token3.value) {
                    return Ok(PN::new(NK::Literal(v), token3.start, end));
                }
                Ok(PN::new(NK::Value(intern(token3.value.as_ref())), token3.start, end))
            }
            _ => self.perr("error_invalid_expression", self.stream.current_string_start_index()),
        }
    }

    fn get_indentation(&mut self) -> R<i32> {
        if self.cur() != TT::NewLine {
            return self.perr("error_new_line_expected", self.stream.current_string_start_index());
        }
        while self.stream.look_ahead_ty() == TT::NewLine {
            self.stream.pop_front();
        }
        let value = &self.stream.current().unwrap().value;
        let spaces = value.bytes().filter(|b| *b == b' ').count();
        let tabs = value.bytes().filter(|b| *b == b'\t').count();
        if tabs > 0 && spaces > 0 {
            return self.perr("error_mixed_indentation", self.stream.current_string_start_index() + 1);
        }
        Ok((spaces + tabs * 4) as i32)
    }

    fn consume_colon(&mut self) -> R<Token> {
        if self.cur() == TT::NewLine {
            return self.perr("error_missing_colon", self.stream.current_string_start_index());
        }
        self.consume(TT::Colon, None)
    }
}

/// CodeWindow.Parse
thread_local! {
    static PARSED: RefCell<HashMap<(String, String), Rc<Node>>> = RefCell::new(HashMap::new());
}
/// parse_source, once per (module name, source text) on each thread: runs never change a tree
/// (only the lookup caches in it, which hold for any run).
fn parse_source(name: &str, code: &str) -> R<Rc<Node>> {
    let k = (name.to_string(), code.to_string());
    if let Some(t) = PARSED.with(|p| p.borrow().get(&k).cloned()) {
        return Ok(t);
    }
    let t = parse_source_uncached(name, code)?;
    cov_tree(&t);
    PARSED.with(|p| p.borrow_mut().insert(k, t.clone()));
    Ok(t)
}

thread_local! {
    /// parse_source for the texts read_source keeps (they live as long as the thread, so the
    /// address names the text): no hashing of the whole text on every run
    static PARSED_KEPT: RefCell<FxMap<usize, Vec<(String, Rc<Node>)>>> = RefCell::new(FxMap::default());
}
fn parse_kept_source(name: &str, code: &Rc<String>) -> R<Rc<Node>> {
    let key = Rc::as_ptr(code) as usize;
    if let Some(t) = PARSED_KEPT.with(|p| p.borrow().get(&key).and_then(|v| v.iter().find(|e| e.0 == name).map(|e| e.1.clone()))) {
        return Ok(t);
    }
    let t = parse_source(name, code)?;
    PARSED_KEPT.with(|p| p.borrow_mut().entry(key).or_default().push((name.to_string(), t.clone())));
    Ok(t)
}

fn parse_source_uncached(name: &str, code: &str) -> R<Rc<Node>> {
    let text = code.replace('\u{0B}', "\n");
    let mut line_starts = vec![0usize];
    for (i, c) in text.chars().enumerate() {
        if c == '\n' {
            line_starts.push(i + 1);
        }
    }
    let file = Rc::new(FileInfo { name: name.to_string(), line_starts });
    let stream = shared_tokens(code).map_err(|e| format!("{}.py {}", name, e))?;
    Parser { stream, file }.parse()
}

// ---------------------------------------------------------------------------------------------
// ProgramState
// ---------------------------------------------------------------------------------------------
enum Ctrl {
    Break,
    Continue,
    Return,
    Err(String),
}
impl From<String> for Ctrl {
    fn from(s: String) -> Ctrl {
        Ctrl::Err(s)
    }
}
type Res = Result<(), Ctrl>;
/// a node's value, or how its evaluation was cut short
type Ev = Result<V, Ctrl>;
/// One C# IEnumerator<double>: resuming it is MoveNext(), a yield is `yield return`.

#[derive(Clone)]
enum SE {
    None,
    Harvest,
    CanHarvest,
    Swap(u8),
    Plant(&'static str),
    Move(u8),
    CanMove(u8),
    Till,
    GetPosX,
    GetPosY,
    GetPosZ,
    GetWorldSize,
    GetEntityType(Option<u8>),
    GetGroundType(Option<u8>),
    UseItem(&'static str, i32),
    GetWater,
    ChangeHat(&'static str),
    NumItems(&'static str),
    GetCost(V, Option<V>),
    Clear,
    GetCompanion,
    Unlock(&'static str),
    NumUnlocked(V),
    Measure(Option<u8>),
    SetExecutionSpeed(f64),
    SetWorldSize(f64),
    GetTime,
    SpawnDrone(Vec<V>),
    NumDrones,
    MaxDrones,
    Await(Rc<DroneHandle>),
    HasFinished(Rc<DroneHandle>),
    Terminated,
    Error,
    DoAFlip,
    PetThePiggy,
    Print(String),
    NotPorted(&'static str),
}

struct ModuleState {
    global_scope: ScopeRef,
    call_stack: Vec<ScopeRef>,
    return_value: V,
    is_expression_static: bool,
}

/// The bits of Simulation / MainSim the interpreter itself reads.
/// Where print / quick_print go: straight to stdout, into the run's report (when several runs
/// share the terminal), or nowhere (--quiet).
#[derive(Clone, Copy, PartialEq)]
enum Echo {
    Live,
    Buffered,
    Off,
}

struct Shared {
    op_duration_ns: Cell<i64>,
    current_time: Cell<i64>,
    echo: Echo,
    dir: std::path::PathBuf,
    output: RefCell<Vec<String>>,
    warnings: RefCell<HashMap<String, u64>>,
    /// Execution.leaderboardCodeNodeCount; None outside a leaderboard run, where nothing is counted
    lb_nodes: Cell<Option<usize>>,
    /// Execution.leaderboardCodeModules
    lb_modules: RefCell<HashSet<String>>,
    /// every syntax tree the run has parsed (main file and imports)
    trees: RefCell<Vec<Rc<Node>>>,
}

thread_local! {
    static SOURCES: RefCell<HashMap<std::path::PathBuf, Option<Rc<String>>>> = RefCell::new(HashMap::new());
}
/// an imported file's text, read once per thread (files do not change during a command).
/// A variant path `file.py@NAME=value@NAME2=value` reads file.py with those top-level
/// assignments' values replaced (see split_variant / apply_defines).
fn read_source(path: &std::path::Path) -> Option<Rc<String>> {
    run_cache::note_dep(path);
    if let Some(c) = SOURCES.with(|s| s.borrow().get(path).cloned()) {
        return c;
    }
    let (real, defines) = split_variant(path);
    let c = std::fs::read_to_string(&real).ok().map(|t| {
        if defines.is_empty() {
            return Rc::new(t);
        }
        match apply_defines(&t, &defines) {
            Ok(t) => Rc::new(t),
            Err(e) => {
                eprintln!("{}: {}", path.display(), e);
                std::process::exit(2);
            }
        }
    });
    SOURCES.with(|s| s.borrow_mut().insert(path.to_path_buf(), c.clone()));
    c
}

/// `dir/file.py@A=1@B=[2, 3]` -> (`dir/file.py`, [(A, 1), (B, [2, 3])]), split at the first
/// `.py@`; a plain path has no defines
fn split_variant(path: &std::path::Path) -> (std::path::PathBuf, Vec<(String, String)>) {
    let s = path.to_string_lossy();
    let at = match s.find(".py@") {
        Some(i) => i + 3,
        None => return (path.to_path_buf(), Vec::new()),
    };
    let mut defines = Vec::new();
    for d in s[at + 1..].split('@') {
        if let Some((k, v)) = d.split_once('=') {
            defines.push((k.trim().to_string(), v.trim().to_string()));
        }
    }
    (std::path::PathBuf::from(&s[..at]), defines)
}

/// Replaces the value of every top-level (column 0) `NAME = ...` assignment of each define, the
/// old value's continuation lines included (an open bracket runs on until it closes). The new
/// value's text goes in as it is. A name with no such assignment is an error, so a typo cannot
/// pass for a variant that changes nothing.
fn apply_defines(text: &str, defines: &[(String, String)]) -> Result<String, String> {
    let lines: Vec<&str> = text.split('\n').collect();
    let mut out: Vec<String> = Vec::with_capacity(lines.len());
    let mut found = vec![false; defines.len()];
    let mut i = 0;
    while i < lines.len() {
        let line = lines[i];
        let hit = defines.iter().position(|(k, _)| {
            line.strip_prefix(k.as_str()).map(|r| {
                let r = r.trim_start_matches([' ', '\t']);
                r.starts_with('=') && !r.starts_with("==")
            }) == Some(true)
        });
        let Some(di) = hit else {
            out.push(line.to_string());
            i += 1;
            continue;
        };
        found[di] = true;
        out.push(format!("{} = {}", defines[di].0, defines[di].1));
        // skip the old value's lines: until its brackets close
        let mut depth: i32 = 0;
        loop {
            let l = lines[i].split('#').next().unwrap_or("");
            for c in l.chars() {
                match c {
                    '(' | '[' | '{' => depth += 1,
                    ')' | ']' | '}' => depth -= 1,
                    _ => {}
                }
            }
            i += 1;
            if depth <= 0 || i >= lines.len() {
                break;
            }
        }
    }
    for (di, f) in found.iter().enumerate() {
        if !f {
            return Err(format!("no top-level assignment to {} to replace", defines[di].0));
        }
    }
    Ok(out.join("\n"))
}

thread_local! {
    static TREE_SIZES: RefCell<FxMap<usize, usize>> = RefCell::new(FxMap::default());
}
/// the number of nodes in a tree (trees never change, so each is counted once)
fn tree_size(tree: &Rc<Node>) -> usize {
    let key = Rc::as_ptr(tree) as usize;
    if let Some(n) = TREE_SIZES.with(|t| t.borrow().get(&key).copied()) {
        return n;
    }
    let mut n = 0;
    let mut stack: Vec<&Rc<Node>> = vec![tree];
    while let Some(node) = stack.pop() {
        n += 1;
        stack.extend(node.slots.iter());
    }
    TREE_SIZES.with(|t| t.borrow_mut().insert(key, n));
    n
}

/// Execution.RegisterLeaderboardCode: a leaderboard run may hold at most 100,000 syntax nodes,
/// counted over the main file and every module it imports (each module once).
const LEADERBOARD_CODE_LIMIT: usize = 100000;
fn register_leaderboard_code(sh: &Shared, module_name: &str, tree: &Rc<Node>) -> R<()> {
    let mut count = match sh.lb_nodes.get() {
        Some(c) => c,
        None => return Ok(()),
    };
    if count <= LEADERBOARD_CODE_LIMIT && !sh.lb_modules.borrow_mut().insert(module_name.to_string()) {
        return Ok(());
    }
    // Only whether the count passes the limit matters, so adding the tree's size (counted once per
    // tree) is the same as counting node by node up to the limit.
    count += tree_size(tree);
    sh.lb_nodes.set(Some(count.min(LEADERBOARD_CODE_LIMIT + 1)));
    if count <= LEADERBOARD_CODE_LIMIT {
        return Ok(());
    }
    Err("error_leaderboard_code_too_large".into())
}

impl Shared {
    fn log(&self, msg: &str) {
        let line = format!("[{:10.3}s] {}", dur_seconds(self.current_time.get()), msg);
        if std::env::var("QP_STDERR").is_ok() {
            eprintln!("QP {}", line);
        }
        match self.echo {
            Echo::Live => println!("{}", line),
            Echo::Buffered => self.output.borrow_mut().push(line),
            Echo::Off => {}
        }
    }
    fn warn(&self, msg: String) {
        *self.warnings.borrow_mut().entry(msg).or_insert(0) += 1;
    }
}

/// What the scheduler reads for every drone on every pass, kept for all drones in one array
/// (Execution::hot) so that a pass over them reads a few cache lines instead of every drone's state.
#[derive(Clone, Copy)]
struct Hot {
    target_op_count: f64,
    awaited_drone_id: i32,
    /// resumes in the current PerformExecutionStep (the game stops at 1000)
    resumes: i32,
}
const SE_NONE: u8 = 0;
const SE_GET_TIME: u8 = 1;
const SE_NUM_ITEMS: u8 = 2;
const SE_OTHER: u8 = 3;
const HOT_EMPTY: Hot = Hot { target_op_count: 0.0, awaited_drone_id: -1, resumes: 0 };
/// Execution::flags bits: a drone is in the slot, it waits for another drone (wait_for), and the
/// kind of its pending side effect (SE_* << 2)
const F_PRESENT: u8 = 1;
const F_AWAIT: u8 = 2;
const F_SE: u8 = 0b1100;
/// in Sim::sleepers (an item-count spinner asleep to the end of the Execute call)
const F_SLEEP: u8 = 16;
/// skip_busy_waits found its pending get_time / num_items / pure read in no wait it could skip,
/// for reasons that stay while the side effect is pending (no deadline, no item spin, not at a
/// steady pass's first read): it only bounds the limit. Cleared with every set_se.
const F_LONLY: u8 = 32;
/// skip_busy_waits found it asleep at its cell anchor (a pure read pending at op count
/// cell_anchor; see Sim::cell_sleepers): skipped. Cleared with every set_se and wherever its op
/// count or cell_anchor changes while the read is pending.
const F_ANCHOR: u8 = 64;

/// Execution::fbits: flag bits 0-3 (present, await, the side effect kind's two bits) and, in words
/// 4 and 5, F_LONLY and F_ANCHOR of drones 0..64 as one bit per drone, kept with every write of
/// those bits, so the scheduler's masks are a few logic operations
type FBits = [u64; 6];
/// writes flags byte `f` of drone `i` and, below 64, its bits
#[inline(always)]
fn write_flags(fp: *mut u8, bits: *mut FBits, i: usize, f: u8) {
    unsafe {
        *fp = f;
        if i < 64 && !bits.is_null() {
            let m = 1u64 << i;
            let b = &mut *bits;
            for k in 0..4 {
                if f >> k & 1 != 0 {
                    b[k] |= m;
                } else {
                    b[k] &= !m;
                }
            }
            b[4] = (b[4] & !m) | (((f >> 5) & 1) as u64) << i;
            b[5] = (b[5] & !m) | (((f >> 6) & 1) as u64) << i;
        }
    }
}

struct PState {
    /// this drone's slot in Execution::hot (which never moves while the execution lasts)
    hot: *mut Hot,
    /// and its op count, consumed op count and flags in Execution::ops / lasts / flags
    opp: *mut f64,
    lastp: *mut f64,
    flagp: *mut u8,
    fbitp: *mut FBits,
    current_side_effect: SE,
    sh: Rc<Shared>,
    module_state: ModuleState,
    current_execute_exception: Option<String>,
    random_random: SysRandom,
    /// the program; None until the drone's state is set up (and while it runs)
    program: Option<Box<Vm>>,
    /// skip_busy_waits' last answer for this drone: (deadline bits, clock origin, op duration,
    /// first op count that reads the deadline, the wait's period)
    wait_cache: (u64, i64, i64, f64, f64),
    /// ProgramState's execution stack, as a count: 1 for the program, +1 per user function call
    /// still running; 0 once the program has ended
    frames: usize,
    module_cache: HashMap<String, Rc<PyModule>>,
    start_op_count: f64,
    drone_id: i32,
    drone_handle: Option<Rc<DroneHandle>>,
    /// the node being run, for error reports; the trees it points into are kept alive by
    /// Shared::trees for the whole run
    current_executing_node: *const Node,
    /// Set while this drone is asking for the time in the condition of `while get_time() < x: pass`
    /// (second pass onwards): the value of x. Execute uses it to skip the passes that cannot end.
    wait_deadline: Option<f64>,
    /// that loop's wait_period (2 for `pass`, 1 for `continue`)
    wait_period: f64,
    /// Set while this drone reads the count in the condition of `while num_items(i) < x: pass`
    /// (any one comparison, second pass onwards). Execute uses it, with `spin_read` and
    /// `spin_period`, to skip the passes that read an unchanged count.
    spin_loop: bool,
    /// The last count read in that loop: the op count it was read at and the value.
    spin_read: Option<(f64, f64)>,
    /// Ops from one read to the next, once two reads have been seen.
    spin_period: Option<f64>,
    /// Steady loop passes (see Op::PassMark): the while loop being recorded and its frame depth,
    /// whether a pass of it is under way, the reads of that pass and of the last whole pass (bad
    /// unless it was steady), and an undo log of the innermost scope's values: the scope
    /// (`pass_scope`, 0 while not logging) and its length when the pass under way began, and the
    /// value each slot written since held then (once per slot: `pass_marks[i] == pass_epoch`);
    /// `pass_dirty` if the scope may have changed in a way not logged.
    pass_node: *const Node,
    pass_depth: usize,
    pass_rec: bool,
    pass_scope: usize,
    pass_len: usize,
    pass_log: Vec<(u32, V)>,
    pass_marks: Vec<u32>,
    pass_epoch: u32,
    pass_dirty: bool,
    pass_snap_ok: bool,
    pass_stack: (usize, usize),
    cell_cur: CellPass,
    cell_prev: CellPass,
    /// for a spawned drone: the scopes spawn_drone copied for it (see Sim::release_spawn_scopes)
    spawn_scopes: Vec<ScopeRef>,
    /// the op count a cell sleeper (Sim::cell_sleepers) was left at, NaN when it is not one
    cell_anchor: f64,
    /// COMPUTE_FN what-if: interpreter ops (not actions) cost this many times their ticks while
    /// the frame matches (1 otherwise), and the fraction of a tick carried to the next op
    cfn_scale: f64,
    cfn_carry: f64,
    /// COMPUTE_LINES what-if: the node whose line factor was looked up last, and that factor
    cln_node: *const Node,
    cln_f: f64,
}

/// One read of a loop pass: (read kind and argument, see pure_read_code; the op count it was
/// made at; its value, see encode_read).
#[derive(Clone, Copy)]
struct PassRead {
    kind: u8,
    arg: u8,
    op: f64,
    val: [u64; 3],
}
/// The reads one loop pass made (up to 6), and where the program stood (frame code, pc) at the
/// first. `bad` once the pass did anything but pure reads and work on its own local variables.
#[derive(Clone, Copy)]
struct CellPass {
    n: u8,
    bad: bool,
    pos: (usize, usize),
    reads: [PassRead; 6],
}
const PASS_READ_NONE: PassRead = PassRead { kind: 0, arg: 0, op: 0.0, val: [0; 3] };
const CELL_PASS_EMPTY: CellPass = CellPass { n: 0, bad: false, pos: (0, 0), reads: [PASS_READ_NONE; 6] };
const CELL_PASS_BAD: CellPass = CellPass { n: 0, bad: true, pos: (0, 0), reads: [PASS_READ_NONE; 6] };
impl CellPass {
    fn push(&mut self, kind: u8, arg: u8, op: f64, val: [u64; 3], pos: (usize, usize)) {
        if self.n == 0 {
            self.pos = pos;
        }
        if (self.n as usize) < 6 {
            self.reads[self.n as usize] = PassRead { kind, arg, op, val };
            self.n += 1;
        } else {
            self.bad = true;
        }
    }
}

/// The side effects that only read the farm (and the drone's own place), as (kind, argument):
/// what they give depends on nothing but what is on the cells, the world size and where the drone
/// is. Every one costs OPERATION_OPS. (num_items and get_time are left out: they change on their
/// own.)
fn pure_read_code(se: &SE) -> Option<(u8, u8)> {
    let d = |d: &Option<u8>| d.unwrap_or(255);
    if orc_mode() > 0 && matches!(se, SE::CanMove(_) | SE::Measure(Some(_))) {
        return None;
    }
    Some(match se {
        SE::CanHarvest => (0, 0),
        SE::GetEntityType(dir) => (1, d(dir)),
        SE::GetGroundType(dir) => (2, d(dir)),
        SE::GetPosX => (3, 0),
        SE::GetPosY => (4, 0),
        SE::GetWorldSize => (5, 0),
        SE::Measure(dir) => (6, d(dir)),
        SE::CanMove(dir) => (7, *dir),
        SE::GetWater => (8, 0),
        _ => return None,
    })
}

/// a read's value as three words (None for a value no read gives)
fn encode_read(v: &V) -> Option<[u64; 3]> {
    Some(match v {
        V::None => [0, 0, 0],
        V::Bool(b) => [1, *b as u64, 0],
        V::Num(x) => [2, x.to_bits(), 0],
        V::Const(ns, name) => [3, ((*ns as u64) << 32) | name.len() as u64, name.as_ptr() as u64],
        V::Tuple(t) if t.len() == 2 => match (&t[0], &t[1]) {
            (V::Num(a), V::Num(b)) => [4, a.to_bits(), b.to_bits()],
            _ => return None,
        },
        _ => return None,
    })
}

fn decode_read(e: &[u64; 3]) -> V {
    match e[0] {
        0 => V::None,
        1 => V::Bool(e[1] != 0),
        2 => V::Num(f64::from_bits(e[1])),
        3 => {
            let name: &'static str = unsafe {
                std::str::from_utf8_unchecked(std::slice::from_raw_parts(e[2] as *const u8, (e[1] & 0xffff_ffff) as usize))
            };
            V::Const((e[1] >> 32) as u8, name)
        }
        _ => tuple2(f64::from_bits(e[1]), f64::from_bits(e[2])),
    }
}

/// where a paused program stands: its frame's code and pc
fn vm_pos(b: &PState) -> (usize, usize) {
    match &b.program {
        Some(vm) => match vm.frames.last() {
            Some(f) => (Rc::as_ptr(&f.code) as usize, f.pc),
            None => (0, 0),
        },
        None => (0, 0),
    }
}

/// a variable's value at two loop pass starts: the same object for anything that can change in
/// place, an equal value for the rest
fn same_state(a: &V, b: &V) -> bool {
    match (a, b) {
        (V::None, V::None) | (V::Unassigned, V::Unassigned) => true,
        (V::Num(x), V::Num(y)) => x.to_bits() == y.to_bits(),
        (V::Bool(x), V::Bool(y)) => x == y,
        (V::Str(x), V::Str(y)) => x == y,
        (V::Const(n, x), V::Const(m, y)) => n == m && std::ptr::eq(*x, *y),
        (V::Dir(x), V::Dir(y)) | (V::Bag(x), V::Bag(y)) => x == y,
        (V::Range(a, b, c), V::Range(d, e, f)) => a.to_bits() == d.to_bits() && b.to_bits() == e.to_bits() && c.to_bits() == f.to_bits(),
        (V::Tuple(x), V::Tuple(y)) => Rc::ptr_eq(x, y) || (x.len() == y.len() && x.iter().zip(y.iter()).all(|(p, q)| same_state(p, q))),
        (V::List(x), V::List(y)) => Rc::ptr_eq(x, y),
        (V::Dict(x), V::Dict(y)) | (V::Set(x), V::Set(y)) => Rc::ptr_eq(x, y),
        (V::Func(x), V::Func(y)) => Rc::ptr_eq(x, y),
        (V::Module(x), V::Module(y)) => Rc::ptr_eq(x, y),
        (V::Handle(x), V::Handle(y)) => Rc::ptr_eq(x, y),
        (V::Seq(x), V::Seq(y)) => Rc::ptr_eq(x, y),
        _ => false,
    }
}

thread_local! {
    /// set by a store to a variable of a scope further out than the innermost (see PassMark)
    static OUTER_STORE: Cell<bool> = const { Cell::new(false) };
    /// while a drone runs (vm_run) and logs its pass (see PassMark): the scope whose stores are
    /// logged (its address, Scope inside the RefCell) and the drone's state holding the log
    static PASS_CUR: Cell<(usize, *mut PState)> = const { Cell::new((0, std::ptr::null_mut())) };
}

/// A store to slot `i` of scope `s` (see PassMark): logs the value it held if `s` is the scope
/// of the pass being logged and the slot was not written yet this pass.
#[inline(always)]
fn pass_note_store(s: &Scope, i: usize) {
    let (sp, ps) = PASS_CUR.with(|c| c.get());
    if sp == s as *const Scope as usize {
        pass_log_slot(ps, s, i);
    }
}
#[inline(never)]
#[cold]
fn pass_log_slot(ps: *mut PState, s: &Scope, i: usize) {
    let p = unsafe { &mut *ps };
    // (a slot past the scope's length at the pass's start: the length differs, not steady)
    if let Some(m) = p.pass_marks.get_mut(i) {
        if *m != p.pass_epoch {
            *m = p.pass_epoch;
            p.pass_log.push((i as u32, s.vars.items[i].1.clone()));
        }
    }
}
/// The scope at this address changes other than by a logged store (see PassMark).
#[inline]
fn pass_note_bulk(addr: usize) {
    let (sp, ps) = PASS_CUR.with(|c| c.get());
    if sp == addr && sp != 0 {
        unsafe { (*ps).pass_dirty = true };
    }
}
type StRef = Rc<RefCell<PState>>;

static FUNCTION_LIST: &[(&str, bool)] = &[
    ("harvest", false), ("can_harvest", false), ("swap", false), ("range", false), ("plant", false), ("move", false),
    ("can_move", false), ("till", false), ("get_pos_x", false), ("get_pos_y", false), ("get_pos_z", false),
    ("get_world_size", false), ("get_entity_type", false), ("get_ground_type", false), ("get_time", true),
    ("get_tick_count", true), ("use_item", false), ("place", false), ("get_water", false), ("do_a_flip", false),
    ("change_hat", false), ("print", false), ("quick_print", true), ("len", false), ("num_items", false),
    ("get_cost", false), ("clear", false), ("get_companion", false), ("unlock", false), ("num_unlocked", false),
    ("leaderboard_run", false), ("measure", false), ("min", false), ("max", false), ("abs", false), ("str", false),
    ("random", false), ("simulate", false), ("list", false), ("set", false), ("dict", false),
    ("set_execution_speed", false), ("set_world_size", false), ("spawn_drone", false), ("num_drones", false),
    ("max_drones", false), ("wait_for", false), ("has_finished", false), ("pet_the_piggy", false), ("tap", false),
    ("dig", false), ("get_hardness", false), ("get_stability", false), ("prospect_iron", false),
    ("prospect_quartz", false), ("push", false), ("can_push", false), ("jump", false), ("hover", false),
    ("get_hover", false),
    // methodList
    ("append", false), ("add", false), ("remove", false), ("pop", false), ("insert", false),
];

/// each builtin's index in FUNCTION_LIST (PyFunc::bidx)
const B_HARVEST: u8 = 0;
const B_CAN_HARVEST: u8 = 1;
const B_SWAP: u8 = 2;
const B_RANGE: u8 = 3;
const B_PLANT: u8 = 4;
const B_MOVE: u8 = 5;
const B_CAN_MOVE: u8 = 6;
const B_TILL: u8 = 7;
const B_GET_POS_X: u8 = 8;
const B_GET_POS_Y: u8 = 9;
const B_GET_POS_Z: u8 = 10;
const B_GET_WORLD_SIZE: u8 = 11;
const B_GET_ENTITY_TYPE: u8 = 12;
const B_GET_GROUND_TYPE: u8 = 13;
const B_GET_TIME: u8 = 14;
const B_GET_TICK_COUNT: u8 = 15;
const B_USE_ITEM: u8 = 16;
const B_PLACE: u8 = 17;
const B_GET_WATER: u8 = 18;
const B_DO_A_FLIP: u8 = 19;
const B_CHANGE_HAT: u8 = 20;
const B_PRINT: u8 = 21;
const B_QUICK_PRINT: u8 = 22;
const B_LEN: u8 = 23;
const B_NUM_ITEMS: u8 = 24;
const B_GET_COST: u8 = 25;
const B_CLEAR: u8 = 26;
const B_GET_COMPANION: u8 = 27;
const B_UNLOCK: u8 = 28;
const B_NUM_UNLOCKED: u8 = 29;
const B_LEADERBOARD_RUN: u8 = 30;
const B_MEASURE: u8 = 31;
const B_MIN: u8 = 32;
const B_MAX: u8 = 33;
const B_ABS: u8 = 34;
const B_STR: u8 = 35;
const B_RANDOM: u8 = 36;
const B_SIMULATE: u8 = 37;
const B_LIST: u8 = 38;
const B_SET: u8 = 39;
const B_DICT: u8 = 40;
const B_SET_EXECUTION_SPEED: u8 = 41;
const B_SET_WORLD_SIZE: u8 = 42;
const B_SPAWN_DRONE: u8 = 43;
const B_NUM_DRONES: u8 = 44;
const B_MAX_DRONES: u8 = 45;
const B_WAIT_FOR: u8 = 46;
const B_HAS_FINISHED: u8 = 47;
const B_PET_THE_PIGGY: u8 = 48;
const B_TAP: u8 = 49;
const B_DIG: u8 = 50;
const B_GET_HARDNESS: u8 = 51;
const B_GET_STABILITY: u8 = 52;
const B_PROSPECT_IRON: u8 = 53;
const B_PROSPECT_QUARTZ: u8 = 54;
const B_PUSH: u8 = 55;
const B_CAN_PUSH: u8 = 56;
const B_JUMP: u8 = 57;
const B_HOVER: u8 = 58;
const B_GET_HOVER: u8 = 59;
const B_APPEND: u8 = 60;
const B_ADD: u8 = 61;
const B_REMOVE: u8 = 62;
const B_POP: u8 = 63;
const B_INSERT: u8 = 64;

fn is_builtin_name(name: &str) -> bool {
    FUNCTION_LIST.iter().any(|(n, _)| *n == name)
}

/// The global scope every ProgramState and module starts with: __name__ plus all builtins as statics.
thread_local! {
    /// the builtin function objects, made once per thread and shared by every scope: they never
    /// change, and a copy of one would be indistinguishable from it
    static BUILTINS: Vec<(Rc<str>, Rc<PyFunc>)> = FUNCTION_LIST
        .iter()
        .enumerate()
        .map(|(i, (name, is_free))| {
            (
                intern(name),
                Rc::new(PyFunc {
                    bidx: i as u8,
                    name: Rc::from(*name),
                    syntax_tree: None,
                    parent_scope: None,
                    binding: Some(name),
                    method_object: None,
                    is_free: *is_free,
                }),
            )
        })
        .collect();
}

fn register_builtins(scope: &ScopeRef) {
    // A new module's scope holds only __name__ here: the builtins then always go in the same
    // way, so the names, slots and index come from a copy made once.
    let only_name = {
        let b = scope.borrow();
        b.parent_scope.is_none() && b.vars.items.len() == 1 && b.vars.items[0].0.as_ref() == "__name__"
    };
    if only_name {
        BUILTIN_GLOBALS.with(|t| {
            let mut b = scope.borrow_mut();
            pass_note_bulk(&*b as *const Scope as usize);
            let mut vars = t.clone();
            vars.items[0] = b.vars.items[0].clone();
            b.vars = vars;
        });
        return;
    }
    set_builtins(scope);
}
fn set_builtins(scope: &ScopeRef) {
    BUILTINS.with(|b| {
        for (name, f) in b.iter() {
            scope_set_var(scope, name, V::Func(f.clone()), true);
        }
    });
}
thread_local! {
    /// a module scope's names after register_builtins, with __name__ (its value a placeholder) first
    static BUILTIN_GLOBALS: Vars = {
        let scope = new_scope(None, None, &[]);
        scope.borrow_mut().vars.set("__name__", V::None, false);
        set_builtins(&scope);
        let vars = std::mem::replace(&mut scope.borrow_mut().vars, Vars::new());
        vars
    };
}

impl PState {
    fn new(op_count: f64, random: &mut SysRandom, drone_id: i32, sh: Rc<Shared>) -> PState {
        let global_scope = new_scope(None, None, &[]);
        scope_import_var(&global_scope, &intern("__name__"), new_str("__main__"), false);
        PState {
            sh,
            module_state: ModuleState {
                global_scope,
                call_stack: Vec::new(),
                return_value: V::None,
                is_expression_static: false,
            },
            hot: std::ptr::null_mut(),
            opp: std::ptr::null_mut(),
            lastp: std::ptr::null_mut(),
            flagp: std::ptr::null_mut(),
            fbitp: std::ptr::null_mut(),
            current_side_effect: SE::None,
            current_execute_exception: None,
            random_random: SysRandom::new(random.next()),
            program: None,
            wait_cache: (0, 0, 0, f64::NAN, 0.0),
            frames: 1,
            module_cache: HashMap::new(),
            start_op_count: op_count,
            drone_id,
            drone_handle: None,
            current_executing_node: std::ptr::null(),
            wait_deadline: None,
            wait_period: 2.0,
            spin_loop: false,
            spin_read: None,
            spin_period: None,
            pass_node: std::ptr::null(),
            pass_depth: 0,
            pass_rec: false,
            pass_scope: 0,
            pass_len: 0,
            pass_log: Vec::new(),
            pass_marks: Vec::new(),
            pass_epoch: 0,
            pass_dirty: false,
            pass_snap_ok: false,
            pass_stack: (0, 0),
            cell_cur: CELL_PASS_EMPTY,
            cell_prev: CELL_PASS_EMPTY,
            spawn_scopes: Vec::new(),
            cell_anchor: f64::NAN,
            cfn_scale: 1.0,
            cfn_carry: 0.0,
            cln_node: std::ptr::null(),
            cln_f: 1.0,
        }
    }
    fn current_scope(&self) -> ScopeRef {
        match self.module_state.call_stack.last() {
            Some(s) => s.clone(),
            None => self.module_state.global_scope.clone(),
        }
    }
    #[inline(always)]
    fn h(&self) -> &mut Hot {
        unsafe { &mut *self.hot }
    }
    #[inline(always)]
    fn op(&self) -> &mut f64 {
        unsafe { &mut *self.opp }
    }
    #[inline(always)]
    fn last(&self) -> &mut f64 {
        unsafe { &mut *self.lastp }
    }
    #[inline(always)]
    fn flg(&self) -> &mut u8 {
        unsafe { &mut *self.flagp }
    }
    #[inline(always)]
    fn has_side_effect(&self) -> bool {
        *self.flg() & F_SE != 0
    }
    /// sets current_side_effect, keeping its kind in the flags
    fn set_se(&mut self, se: SE) {
        let k = match &se {
            SE::None => SE_NONE,
            SE::GetTime => {
                self.cell_cur.bad |= self.pass_rec;
                SE_GET_TIME
            }
            SE::NumItems(_) => {
                self.cell_cur.bad |= self.pass_rec;
                SE_NUM_ITEMS
            }
            // a pure read in a recorded loop pass: skip_busy_waits looks at it with the item counts
            se if self.pass_rec && pure_read_code(se).is_some() => SE_NUM_ITEMS,
            _ => {
                self.cell_cur.bad |= self.pass_rec;
                SE_OTHER
            }
        };
        // Side effects skip_busy_waits can tell now only bound its limit while pending (the program,
        // which sets the wait and pass markers before asking, runs again only after it is applied):
        // a get_time outside a clock wait, a num_items outside an item spin, a pure read that is not
        // at a steady pass's first read. (Its op count only grows from here until it is applied,
        // so it cannot stand at its cell anchor, which only a steady pass's first read gets.)
        let lonly = match k {
            SE_GET_TIME => self.wait_deadline.is_none(),
            SE_NUM_ITEMS => match &se {
                SE::NumItems(_) => !self.spin_loop,
                _ => self.cell_cur.n != 0 || self.cell_cur.bad || self.cell_prev.bad || self.cell_prev.n == 0,
            },
            _ => false,
        };
        let lonly = if lonly { F_LONLY } else { 0 };
        let f = (*self.flg() & !(F_SE | F_LONLY | F_ANCHOR)) | (k << 2) | lonly;
        write_flags(self.flagp, self.fbitp, self.drone_id as usize, f);
        self.current_side_effect = se;
    }
    /// sets awaited_drone_id, keeping the flag
    fn set_awaited(&mut self, id: i32) {
        self.h().awaited_drone_id = id;
        let f = *self.flg();
        let f = if id >= 0 { f | F_AWAIT } else { f & !F_AWAIT };
        write_flags(self.flagp, self.fbitp, self.drone_id as usize, f);
    }
    fn add_and_consume_ops(&mut self, ops: f64) {
        (*self.op()) += ops;
        (*self.last()) += ops;
    }
    fn consume_ops(&mut self) -> f64 {
        let result = (*self.op()) - (*self.last());
        (*self.last()) = (*self.op());
        result
    }
}

/// The drone's state, for the leaf helpers below. They never call out while holding it, and a
/// drone's state is only ever touched by its own program or by the scheduler while the program is
/// suspended, so the RefCell check would never fire here.
#[inline(always)]
fn stm(st: &StRef) -> &mut PState {
    unsafe { &mut *st.as_ptr() }
}
#[inline]
fn rv(st: &StRef) -> V {
    stm(st).module_state.return_value.clone()
}
#[inline]
fn set_rv(st: &StRef, v: V) {
    stm(st).module_state.return_value = v;
}
#[inline]
fn set_static(st: &StRef, b: bool) {
    stm(st).module_state.is_expression_static = b;
}

/// Set (with the flag itself) whenever COMPUTE_FN, COMPUTE_LINES, TICK_TSV or CRIT_TICK_TSV is on:
/// only then does check_inc do more than add the ops (cfn_scale stays 1 without COMPUTE_FN).
static CHARGE_SLOW: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
fn set_charge_slow() {
    CHARGE_SLOW.store(true, std::sync::atomic::Ordering::Relaxed);
}

/// Node.CheckIncrementOpCount
#[inline]
fn check_inc(st: &StRef, ops: f64) -> bool {
    if CHARGE_SLOW.load(std::sync::atomic::Ordering::Relaxed) {
        return check_inc_slow(st, ops);
    }
    let s = stm(st);
    (*s.op()) += ops;
    (*s.op()) >= s.h().target_op_count || s.has_side_effect()
}

/// check_inc with a what-if scale or a tick log on
#[inline(never)]
fn check_inc_slow(st: &StRef, ops: f64) -> bool {
    let s = stm(st);
    let ops = if cln_on() {
        cln_scaled(s, ops)
    } else if s.cfn_scale != 1.0 {
        cfn_scaled(s, ops)
    } else {
        ops
    };
    if (tick_on() || crit_tick_on()) && ops > 0.0 {
        tick_record(s, ops);
    }
    (*s.op()) += ops;
    (*s.op()) >= s.h().target_op_count || s.has_side_effect()
}

/// Node.ErrorsAndBreakpoints (breakpoints, step mode and unlock checks are not needed headless)
fn eb(st: &StRef, node: &Rc<Node>, depth: i32) -> R<()> {
    if depth > 1100 {
        return Err("error_max_stack_size_reached".into());
    }
    stm(st).current_executing_node = Rc::as_ptr(node);
    Ok(())
}

/// ProgramState.PushOntoExecutionStack, for a user function call
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn push_frame(st: &StRef) -> R<()> {
    let mut s = st.borrow_mut();
    if s.frames >= 1101 {
        return Err("error_max_stack_size_reached".into());
    }
    // (a user function's call is not part of a steady pass)
    s.cell_cur.bad |= s.pass_rec;
    s.frames += 1;
    Ok(())
}

/// A point where the game's iterator yields. PerformExecutionStep resumes the program again right
/// away unless it is past its target op count, has a side effect for the scheduler, or has
/// already been resumed 1000 times this step; otherwise the drone hands back to the scheduler.
#[inline]
fn yp(st: &StRef) {
    let stop = {
        let s = stm(st);
        s.h().resumes += 1;
        !((*s.op()) <= s.h().target_op_count) || s.has_side_effect() || s.h().resumes >= 1000
    };
    if stop {
        stacks::suspend();
    }
}

/// How a drone's program ends: ProgramState.PerformExecutionStep's handling of the last iterator.
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn program_finished(st: &StRef, r: Res) {
    let mut s = st.borrow_mut();
    s.frames = 0;
    if let Err(c) = r {
        s.current_execute_exception = Some(match c {
            Ctrl::Break => "error_no_loop_to_break".to_string(),
            Ctrl::Continue => "error_no_loop_to_continue".to_string(),
            Ctrl::Return => "error_no_function_to_return_from".to_string(),
            Ctrl::Err(e) => e,
        });
        s.set_se(SE::Error);
    }
}

/// ProgramState.PerformExecutionStep
fn perform_execution_step(st: &StRef, target_op_count: f64) {
    let mut vm = {
        let mut s = st.borrow_mut();
        s.h().target_op_count = target_op_count;
        if s.frames == 0 {
            s.set_se(SE::Terminated);
            return;
        }
        if s.h().awaited_drone_id >= 0 {
            (*s.op()) += 1.0;
            (*s.last()) += 1.0;
            return;
        }
        s.h().resumes = 0;
        match s.program.take() {
            Some(p) => p,
            None => return,
        }
    };
    OUTER_STORE.with(|o| o.set(false));
    vm_run(st, &mut vm);
    if OUTER_STORE.with(|o| o.get()) {
        let s = stm(st);
        s.cell_cur.bad |= s.pass_rec;
    }
    stm(st).program = Some(vm);
}

// ---------------------------------------------------------------------------------------------
// Node.Execute for every node type
// ---------------------------------------------------------------------------------------------

fn is_literal_node(node: &Rc<Node>) -> Option<V> {
    let mut n = node;
    while let NK::Bracket = &n.kind {
        if n.slots.is_empty() {
            break;
        }
        n = &n.slots[0];
    }
    match &n.kind {
        NK::Literal(v) => Some(v.clone()),
        _ => None,
    }
}

/// The name x if this loop is exactly `while get_time() < x: pass`, the busy-wait scripts use to
/// act at a set time. Every pass of it costs two ops and changes nothing but the drone's op count.
fn busy_wait_name(node: &Rc<Node>) -> Option<Rc<str>> {
    if node.slots.len() != 2 {
        return None;
    }
    let cond = &node.slots[0];
    match &cond.kind {
        NK::Comparison(ops, _) if ops.len() == 1 && ops[0].as_ref() == "<" && cond.slots.len() == 2 => {}
        _ => return None,
    }
    let call = &cond.slots[0];
    let is_get_time = matches!(&call.kind, NK::Call)
        && call.slots.len() == 2
        && matches!(&call.slots[0].kind, NK::Value(v) if v.as_ref() == "get_time")
        && call.slots[1].slots.is_empty();
    if !is_get_time {
        return None;
    }
    if !body_only_pass(node) {
        return None;
    }
    match &cond.slots[1].kind {
        NK::Value(name) if !is_builtin_name(name) => Some(name.clone()),
        _ => None,
    }
}

/// The body is a lone `pass` or a lone `continue` (`continue` costs no op, `pass` one: see
/// wait_period).
fn body_only_pass(node: &Rc<Node>) -> bool {
    let body = &node.slots[1];
    match &body.kind {
        NK::Pass | NK::Continue => true,
        NK::Seq => body.slots.len() == 1 && matches!(&body.slots[0].kind, NK::Pass | NK::Continue),
        _ => false,
    }
}

/// Ops from one read of a busy wait's condition to the next (body_only_pass): the read's one op,
/// plus one for a `pass` body (a `continue` costs none).
fn wait_period(node: &Node) -> f64 {
    let body = &node.slots[1];
    let b = match &body.kind {
        NK::Seq if body.slots.len() == 1 => &body.slots[0].kind,
        k => k,
    };
    if matches!(b, NK::Continue) { 1.0 } else { 2.0 }
}

fn has_call(node: &Rc<Node>) -> bool {
    matches!(&node.kind, NK::Call) || node.slots.iter().any(has_call)
}

/// `while num_items(i) <op> x: pass` with one comparison, x a literal or a plain variable and i
/// free of calls (e.g. `Items.Power`). Each pass reads the count and nothing else that can change.
fn is_items_spin(node: &Rc<Node>) -> bool {
    if node.slots.len() != 2 || !body_only_pass(node) {
        return false;
    }
    let cond = &node.slots[0];
    match &cond.kind {
        NK::Comparison(ops, _) if ops.len() == 1 && cond.slots.len() == 2 => {}
        _ => return false,
    }
    let is_num_items = |n: &Rc<Node>| {
        matches!(&n.kind, NK::Call)
            && n.slots.len() == 2
            && matches!(&n.slots[0].kind, NK::Value(v) if v.as_ref() == "num_items")
            && n.slots[1].slots.len() == 1
            && !has_call(&n.slots[1].slots[0])
    };
    let is_operand = |n: &Rc<Node>| {
        is_literal_node(n).is_some() || matches!(&n.kind, NK::Value(name) if !is_builtin_name(name))
    };
    let (a, b) = (&cond.slots[0], &cond.slots[1]);
    (is_num_items(a) && is_operand(b)) || (is_num_items(b) && is_operand(a))
}

/// Runs a block of statements (a function body, a loop or branch body, a module). The game's
/// SequenceNode also collects each statement's value into a list, but nothing ever reads a block's
/// value, so it is not built here.
fn exec_block(node: &Rc<Node>, st: &StRef, depth: i32) -> Res {
    if let NK::Seq = &node.kind {
        for slot in node.slots.iter() {
            exec(slot, st, depth + 1)?;
        }
        Ok(())
    } else {
        exec(node, st, depth).map(|_| ())
    }
}

/// Node.Execute: runs a node and returns its value (the game's returnValue).
fn exec(node: &Rc<Node>, st: &StRef, depth: i32) -> Ev {
    {
        {
            match &node.kind {
                NK::Seq => {
                    let mut elements = Vec::with_capacity(node.slots.len());
                    for slot in node.slots.iter() {
                        elements.push(exec(slot, st, depth + 1)?);
                    }
                    Ok(V::Seq(Rc::new(elements)))
                }
                NK::Value(name) => {
                    eb(&st, &node, depth)?;
                    let s = stm(st);
                    let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                    let (v, is_static) = scope_lookup(scope, name, Some(&node.lookup))?;
                    s.module_state.is_expression_static = is_static;
                    Ok(v)
                }
                NK::Literal(v) => {
                    eb(&st, &node, depth)?;
                    stm(st).module_state.is_expression_static = false;
                    Ok(v.clone())
                }
                NK::Bracket => exec(&node.slots[0], st, depth + 1),
                NK::Call => {
                    eb(&st, &node, depth)?;
                    let func = match exec(&node.slots[0], st, depth + 1)? {
                        V::Func(f) => f,
                        _ => {
                            st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                            return Err(Ctrl::Err("error_not_a_function".into()));
                        }
                    };
                    let is_static = st.borrow().module_state.is_expression_static;
                    let args = exec(&node.slots[1], st, depth + 1)?;
                    let mut parameters: Vec<V> = match &args {
                        V::Seq(s) => s.to_vec(),
                        _ => Vec::new(),
                    };
                    if let Some(m) = &func.method_object {
                        parameters.insert(0, m.clone());
                    }
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    if let Some(tree) = &func.syntax_tree {
                        if check_inc(&st, if is_static { 0.0 } else { OPERATION_OPS }) {
                            yp(st);
                        }
                        let vars = match &tree.kind {
                            NK::Function { vars, .. } => vars.clone(),
                            _ => Vec::new(),
                        };
                        let scope = new_scope(Some(tree.clone()), func.parent_scope.clone(), &vars);
                        st.borrow_mut().module_state.call_stack.push(scope);
                        push_frame(st)?;
                        yp(st);
                        let r = exec_function(tree, st, parameters, 0);
                        st.borrow_mut().frames -= 1;
                        return r;
                    }
                    // A builtin's result arrives in returnValue: set by the builtin itself, or by the
                    // scheduler when it applies the side effect. One that sets none leaves the
                    // argument list there, as in the game.
                    stm(st).module_state.return_value = args;
                    let mut num = call_builtin(func.bidx, &parameters, &st)?;
                    if func.is_free && !is_static {
                        num = num.max(OPERATION_OPS);
                    }
                    if check_inc(&st, num) {
                        yp(st);
                    }
                    Ok(std::mem::replace(&mut stm(st).module_state.return_value, V::None))
                }
                NK::Unary(op) => {
                    eb(&st, &node, depth)?;
                    let value = exec(&node.slots[0], st, depth + 1)?;
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    if let V::Func(f) = &value {
                        if op.as_ref() != "not" {
                            return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), op.to_string()])));
                        }
                    }
                    match op.as_ref() {
                        "+" => {
                            if value.num().is_none() {
                                return Err(Ctrl::Err(err("error_bad_unary_operator", &[op.to_string(), nice_el(&value)])));
                            }
                            Ok(value)
                        }
                        "-" => match value.num() {
                            Some(n) => Ok(V::Num(0.0 - n)),
                            None => {
                                return Err(Ctrl::Err(err("error_bad_unary_operator", &[op.to_string(), nice_el(&value)])))
                            }
                        },
                        _ => {
                            let b = !is_true_value(&value)?;
                            Ok(V::Bool(b))
                        }
                    }
                }
                NK::Binary(op, _, bop) => {
                    let op: &str = op.as_ref();
                    let bop = *bop;
                    eb(&st, &node, depth)?;
                    let lhs = exec(&node.slots[0], st, depth + 1)?;
                    if bop == BOp::And && !is_true_value(&lhs)? {
                        if check_inc(&st, OPERATION_OPS) {
                            yp(st);
                        }
                        return Ok(lhs);
                    }
                    if bop == BOp::Or && is_true_value(&lhs)? {
                        if check_inc(&st, OPERATION_OPS) {
                            yp(st);
                        }
                        return Ok(lhs);
                    }
                    if bop == BOp::Dot && matches!(lhs, V::Module(_) | V::Bag(_)) {
                        let member = match &node.slots[1].kind {
                            NK::Value(v) => v.clone(),
                            _ => return Err(Ctrl::Err("error_invalid_const2".into())),
                        };
                        let is_static = st.borrow().module_state.is_expression_static;
                        if check_inc(&st, if is_static { 0.0 } else { OPERATION_OPS }) {
                            yp(st);
                        }
                        let (v, flag) = match &lhs {
                            V::Module(m) => module_export(m, &member)?,
                            V::Bag(ns) => (bag_evaluate(*ns, &member)?, true),
                            _ => unreachable!(),
                        };
                        stm(st).module_state.is_expression_static &= flag;
                        return Ok(v);
                    }
                    let rhs = exec(&node.slots[1], st, depth + 1)?;
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    if !matches!(bop, BOp::And | BOp::Or | BOp::Dot) {
                        let f = match (&lhs, &rhs) {
                            (V::Func(f), _) => Some(f.clone()),
                            (_, V::Func(f)) => Some(f.clone()),
                            _ => None,
                        };
                        if let Some(f) = f {
                            return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), op.to_string()])));
                        }
                    }
                    let bad = || Ctrl::Err(err("error_bad_bin_operator", &[op.to_string(), nice_el(&lhs), nice_el(&rhs)]));
                    let mut steps: i32 = 0;
                    let result: V = match bop {
                        BOp::And | BOp::Or => {
                            steps = 1;
                            rhs.clone()
                        }
                        BOp::Index => {
                            if !(lhs.is_seq() || matches!(lhs, V::Dict(_))) {
                                return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(&lhs)])));
                            }
                            let indices = match &rhs {
                                V::Seq(s) => s.clone(),
                                _ => Rc::new(Vec::new()),
                            };
                            index_at(&lhs, &indices, &mut steps, None)?
                        }
                        BOp::Add => {
                            if let (Some(a), Some(b)) = (lhs.num(), rhs.num()) {
                                steps = 1;
                                V::Num(a + b)
                            } else if let (V::List(a), true) = (&lhs, rhs.is_seq()) {
                                let mut out = a.borrow().clone();
                                out.extend(seq_items(&rhs));
                                steps = (out.len() as i32).max(1);
                                new_list(out)
                            } else if let (V::Tuple(a), V::Tuple(b)) = (&lhs, &rhs) {
                                let mut out = a.to_vec();
                                out.extend(b.iter().cloned());
                                steps = (out.len() as i32).max(1);
                                V::Tuple(Rc::new(out))
                            } else if let (V::Str(a), V::Str(b)) = (&lhs, &rhs) {
                                steps = ((a.chars().count() + b.chars().count()) as i32).max(1);
                                new_str(&format!("{}{}", a, b))
                            } else {
                                return Err(bad());
                            }
                        }
                        BOp::Dot => match &rhs {
                            V::Func(f) => {
                                steps = 0;
                                V::Func(Rc::new(PyFunc {
                                    name: f.name.clone(),
                                    syntax_tree: f.syntax_tree.clone(),
                                    parent_scope: f.parent_scope.clone(),
                                    binding: f.binding,
                                    bidx: f.bidx,
                                    method_object: Some(lhs.clone()),
                                    is_free: f.is_free,
                                }))
                            }
                            _ => return Err(Ctrl::Err("error_unknown_method".into())),
                        },
                        _ => {
                            if matches!(bop, BOp::Div | BOp::FloorDiv | BOp::Mod) && rhs.num() == Some(0.0) {
                                return Err(Ctrl::Err("error_division_by_zero".into()));
                            }
                            let (a, b) = match (lhs.num(), rhs.num()) {
                                (Some(a), Some(b)) => (a, b),
                                _ => return Err(bad()),
                            };
                            steps = 1;
                            V::Num(match bop {
                                BOp::Sub => a - b,
                                BOp::Mul => a * b,
                                BOp::Div => a / b,
                                BOp::FloorDiv => (a / b).floor(),
                                BOp::Mod => py_modulo(a, b),
                                BOp::Pow => a.powf(b),
                                _ => return Err(bad()),
                            })
                        }
                    };
                    if check_inc(&st, OPERATION_OPS * steps as f64) {
                        yp(st);
                    }
                    Ok(result)
                }
                NK::Comparison(ops, cops) => {
                    eb(&st, &node, depth)?;
                    let mut operands = Vec::with_capacity(node.slots.len());
                    for slot in node.slots.iter() {
                        operands.push(exec(slot, st, depth + 1)?);
                    }
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    let mut steps: i32 = 0;
                    let mut flag = true;
                    for i in 0..ops.len() {
                        let text: &str = ops[i].as_ref();
                        let cop = cops[i];
                        let a = &operands[i];
                        let b = &operands[i + 1];
                        if text != "==" && text != "!=" && text != "in" && text != "not in" || true {
                            // "error forgot call" is enabled: functions are never valid operands
                            let f = match (a, b) {
                                (V::Func(f), _) => Some(f.clone()),
                                (_, V::Func(f)) => Some(f.clone()),
                                _ => None,
                            };
                            if let Some(f) = f {
                                return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), text.to_string()])));
                            }
                        }
                        let is_in = matches!(cop, COp::In | COp::NotIn);
                        if is_in && !(matches!(b, V::Dict(_) | V::Set(_)) || b.is_seq()) {
                            return Err(Ctrl::Err(err("error_bad_unary_operator", &[text.to_string(), nice_el(b)])));
                        }
                        let flag2 = match cop {
                            COp::Eq => py_equals(a, b, &mut steps)?,
                            COp::Ne => !py_equals(a, b, &mut steps)?,
                            COp::Ge => deep_compare(a, b, text, &mut steps)? >= 0,
                            COp::Le => deep_compare(a, b, text, &mut steps)? <= 0,
                            COp::Gt => deep_compare(a, b, text, &mut steps)? > 0,
                            COp::Lt => deep_compare(a, b, text, &mut steps)? < 0,
                            COp::In | COp::NotIn => {
                                let found = match b {
                                    V::Dict(d) | V::Set(d) => {
                                        let key = to_key(a)?;
                                        let r = d.borrow().contains(&key);
                                        steps += py_size(a);
                                        r
                                    }
                                    _ => seq_contains(b, a, &mut steps)?,
                                };
                                if cop == COp::In { found } else { !found }
                            }
                            // e.g. "not  in" written with extra spaces: the game leaves the result true
                            _ => true,
                        };
                        flag = flag && flag2;
                        if !flag {
                            break;
                        }
                    }
                    if check_inc(&st, OPERATION_OPS * steps as f64) {
                        yp(st);
                    }
                    Ok(V::Bool(flag))
                }
                NK::Branch(looping) => {
                    let looping = *looping;
                    eb(&st, &node, depth)?;
                    let mut first_loop = true;
                    let wait_name = if looping { busy_wait_name(&node) } else { None };
                    let items_spin = looping && wait_name.is_none() && is_items_spin(&node);
                    loop {
                        let condition;
                        if let Some(lit) = is_literal_node(&node.slots[0]) {
                            condition = is_true_value(&lit)?;
                        } else {
                            if let (Some(name), false) = (&wait_name, first_loop) {
                                let scope = st.borrow().current_scope();
                                let deadline = match scope_evaluate(&scope, name) {
                                    Ok((V::Num(n), _)) => Some(n),
                                    _ => None,
                                };
                                let mut b = st.borrow_mut();
                                b.wait_deadline = deadline;
                                b.wait_period = wait_period(&node);
                            }
                            if items_spin && !first_loop {
                                st.borrow_mut().spin_loop = true;
                            }
                            let cond_result = exec(&node.slots[0], st, depth + 1);
                            {
                                let mut s = st.borrow_mut();
                                s.wait_deadline = None;
                                s.spin_loop = false;
                            }
                            if cond_result.is_err() && items_spin {
                                let mut s = st.borrow_mut();
                                s.spin_read = None;
                                s.spin_period = None;
                            }
                            let cv = cond_result?;
                            condition = is_true_value(&cv)?;
                            if !condition && items_spin {
                                let mut s = st.borrow_mut();
                                s.spin_read = None;
                                s.spin_period = None;
                            }
                        }
                        if first_loop {
                            if check_inc(&st, OPERATION_OPS) {
                                yp(st);
                            }
                            first_loop = false;
                        }
                        if !condition {
                            break;
                        }
                        match exec_block(&node.slots[1], st, depth + 1) {
                            Ok(()) => {}
                            Err(Ctrl::Break) => {
                                if !looping {
                                    return Err(Ctrl::Break);
                                }
                                return Ok(V::None);
                            }
                            Err(Ctrl::Continue) => {
                                if !looping {
                                    return Err(Ctrl::Continue);
                                }
                            }
                            Err(e) => return Err(e),
                        }
                        if !looping {
                            return Ok(V::None);
                        }
                        eb(&st, &node, depth)?;
                        yp(st);
                    }
                    if node.slots.len() > 2 {
                        exec_block(&node.slots[2], st, depth + 1)?;
                    }
                    Ok(V::None)
                }
                NK::For => {
                    eb(&st, &node, depth)?;
                    let iterable = exec(&node.slots[0], st, depth + 1)?;
                    if !is_enumerable(&iterable) {
                        st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                        return Err(Ctrl::Err(err("error_for_requires_iterable", &[nice_el(&iterable)])));
                    }
                    let mut enumerator = PyIter::new(&iterable);
                    if check_inc(&st, OPERATION_OPS) {
                        yp(st);
                    }
                    let assign_op: Rc<str> = Rc::from("=");
                    loop {
                        let current = match enumerator.next()? {
                            Some(c) => c,
                            None => break,
                        };
                        assign(st, depth, &node.slots[2], current, &assign_op)?;
                        match exec_block(&node.slots[1], st, depth + 1) {
                            Ok(()) | Err(Ctrl::Continue) => {}
                            Err(Ctrl::Break) => return Ok(V::None),
                            Err(e) => return Err(e),
                        }
                        eb(&st, &node, depth)?;
                    }
                    Ok(V::None)
                }
                NK::Assignment(op) => {
                    eb(&st, &node, depth)?;
                    let value = exec(&node.slots[1], st, depth + 1)?;
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    assign(st, depth, &node.slots[0], value, &op)?;
                    Ok(V::None)
                }
                NK::Def(func_name, is_static) => {
                    eb(&st, &node, depth)?;
                    let scope = st.borrow().current_scope();
                    let f = Rc::new(PyFunc {
                        name: func_name.clone(),
                        syntax_tree: Some(node.slots[0].clone()),
                        parent_scope: Some(scope.clone()),
                        binding: None,
                        bidx: u8::MAX,
                        method_object: None,
                        is_free: false,
                    });
                    scope_set_var(&scope, func_name, V::Func(f), *is_static);
                    if check_inc(&st, OPERATION_OPS) {
                        yp(st);
                    }
                    Ok(V::None)
                }
                NK::Function { .. } => Err(Ctrl::Err("a function body cannot be executed without a call".into())),
                NK::Return => {
                    eb(&st, &node, depth)?;
                    let v = if !node.slots.is_empty() { exec(&node.slots[0], st, depth + 1)? } else { V::None };
                    stm(st).module_state.return_value = v;
                    if check_inc(&st, 0.0) {
                        yp(st);
                    }
                    st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                    Err(Ctrl::Return)
                }
                NK::Pass => {
                    eb(&st, &node, depth)?;
                    if check_inc(&st, OPERATION_OPS) {
                        yp(st);
                    }
                    Ok(V::None)
                }
                NK::Break => {
                    eb(&st, &node, depth)?;
                    if check_inc(&st, 0.0) {
                        yp(st);
                    }
                    Err(Ctrl::Break)
                }
                NK::Continue => {
                    eb(&st, &node, depth)?;
                    if check_inc(&st, 0.0) {
                        yp(st);
                    }
                    Err(Ctrl::Continue)
                }
                NK::Global => {
                    eb(&st, &node, depth)?;
                    yp(st);
                    Ok(V::None)
                }
                NK::Import { module_names, unpack, unpack_all, vars_to_unpack, is_static } => {
                    eb(&st, &node, depth)?;
                    if check_inc(&st, 0.0) {
                        yp(st);
                    }
                    for name in module_names.iter() {
                        let name: &str = name.as_ref();
                        if name == "__builtins__" || name == "builtins" {
                            continue;
                        }
                        let cached = st.borrow().module_cache.contains_key(name);
                        if !cached {
                            let path = st.borrow().sh.dir.join(format!("{}.py", name));
                            run_cache::note_dep(&path);
                            let code = match std::fs::read_to_string(&path) {
                                Ok(c) => c,
                                Err(_) => return Err(Ctrl::Err("error_module_not_found".into())),
                            };
                            let tree = match parse_source(name, &code) {
                                Ok(t) => t,
                                Err(e) => return Err(Ctrl::Err(format!("error_syntax_error_in_import: {}", e))),
                            };
                            let sh = st.borrow().sh.clone();
                            sh.trees.borrow_mut().push(tree.clone());
                            if let Err(e) = register_leaderboard_code(&sh, name, &tree) {
                                return Err(Ctrl::Err(e));
                            }
                            let scope = new_scope(None, None, &[]);
                            scope_import_var(&scope, &intern("__name__"), new_str(name), false);
                            let module = Rc::new(PyModule {
                                scope: scope.clone(),
                                name: name.to_string(),
                                fully_initialized: Cell::new(false),
                            });
                            st.borrow_mut().module_cache.insert(name.to_string(), module.clone());
                            register_builtins(&scope);
                            let module_state = ModuleState {
                                global_scope: scope,
                                call_stack: Vec::new(),
                                return_value: V::None,
                                is_expression_static: false,
                            };
                            let old = std::mem::replace(&mut st.borrow_mut().module_state, module_state);
                            let r = exec_block(&tree, st, depth);
                            st.borrow_mut().module_state = old;
                            r?;
                            module.fully_initialized.set(true);
                        }
                        let module = st.borrow().module_cache[name].clone();
                        let scope = st.borrow().current_scope();
                        if *unpack {
                            if *unpack_all {
                                let entries = module.scope.borrow().vars.entries();
                                for (k, v, s) in entries.iter() {
                                    if !k.starts_with('_') {
                                        scope_import_var(&scope, k, v.clone(), *s);
                                    }
                                }
                                continue;
                            }
                            for item in vars_to_unpack.iter() {
                                let (v, s) = module_export(&module, item)?;
                                scope_import_var(&scope, item, v, s);
                            }
                        } else {
                            scope_import_var(&scope, name, V::Module(module), *is_static);
                        }
                    }
                    Ok(V::None)
                }
                NK::List => {
                    eb(&st, &node, depth)?;
                    let elements = match exec(&node.slots[0], st, depth + 1)? {
                        V::Seq(s) => Rc::try_unwrap(s).unwrap_or_else(|s| s.to_vec()),
                        _ => Vec::new(),
                    };
                    let count = elements.len();
                    let value = new_list(elements);
                    set_static(&st, false);
                    if check_inc(&st, OPERATION_OPS * (count.max(1) as f64)) {
                        yp(st);
                    }
                    Ok(value)
                }
                NK::Tuple => {
                    eb(&st, &node, depth)?;
                    let elements = match exec(&node.slots[0], st, depth + 1)? {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let value = V::Tuple(Rc::new(Rc::try_unwrap(elements).unwrap_or_else(|s| s.to_vec())));
                    set_static(&st, false);
                    if check_inc(&st, OPERATION_OPS) {
                        yp(st);
                    }
                    Ok(value)
                }
                NK::Dict => {
                    eb(&st, &node, depth)?;
                    let elements = match exec(&node.slots[0], st, depth + 1)? {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let mut dictionary = DMap::new(false);
                    let mut i = 0;
                    while i < elements.len() {
                        let k = &elements[i];
                        if k.is_unhashable() {
                            st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                            return Err(Ctrl::Err(err("error_bad_key", &[nice_el(k)])));
                        }
                        dictionary.put(to_key(k)?, k.clone(), elements[i + 1].clone());
                        i += 2;
                    }
                    let count = dictionary.len();
                    let value = V::Dict(Rc::new(RefCell::new(dictionary)));
                    set_static(&st, false);
                    if check_inc(&st, OPERATION_OPS * (1 + count) as f64) {
                        yp(st);
                    }
                    Ok(value)
                }
                NK::Set => {
                    eb(&st, &node, depth)?;
                    let elements = match exec(&node.slots[0], st, depth + 1)? {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let mut hash_set = DMap::new(true);
                    for k in elements.iter() {
                        if k.is_unhashable() {
                            st.borrow_mut().current_executing_node = Rc::as_ptr(node);
                            return Err(Ctrl::Err(err("error_bad_key", &[nice_el(k)])));
                        }
                        let key = to_key(k)?;
                        if !hash_set.contains(&key) {
                            hash_set.insert_new(key, k.clone(), V::None);
                        }
                    }
                    let value = V::Set(Rc::new(RefCell::new(hash_set)));
                    let size = py_size(&value);
                    set_static(&st, false);
                    if check_inc(&st, OPERATION_OPS * size.max(1) as f64) {
                        yp(st);
                    }
                    Ok(value)
                }
            }
        }
    }
}

/// PyModule.Export
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn module_export(m: &Rc<PyModule>, value: &str) -> R<(V, bool)> {
    match m.scope.borrow().vars.get(value) {
        Some(e) => Ok((e.1.clone(), e.2)),
        None => Err(err("error_invalid_const", &[format!("{}.{}", m.name, value)])),
    }
}

/// FunctionNode.Execute
fn exec_function(node: &Rc<Node>, st: &StRef, mut arguments: Vec<V>, depth: i32) -> Ev {
    {
        {
            let (param_names, func_name) = match &node.kind {
                NK::Function { params, name, .. } => (params, name),
                _ => return Err(Ctrl::Err("not a function".into())),
            };
            let num = param_names.len() as i32 - arguments.len() as i32;
            let num_default_values = node.slots.len() as i32 - 1;
            if num < 0 || num > num_default_values {
                return Err(Ctrl::Err(err(
                    "error_wrong_number_args",
                    &[func_name.to_string(), param_names.len().to_string(), nice_el(&V::Tuple(Rc::new(arguments.clone())))],
                )));
            }
            eb(&st, &node, depth)?;
            let mut i = num_default_values - num;
            while i < num_default_values {
                arguments.push(exec(&node.slots[(i + 1) as usize], st, depth + 1)?);
                i += 1;
            }
            {
                let scope = st.borrow().current_scope();
                for j in 0..param_names.len() {
                    scope_set_var(&scope, &param_names[j], arguments[j].clone(), false);
                }
            }
            match exec_block(&node.slots[0], st, depth + 1) {
                Ok(()) => {}
                Err(Ctrl::Break) => return Err(Ctrl::Err("error_no_loop_to_break".into())),
                Err(Ctrl::Continue) => return Err(Ctrl::Err("error_no_loop_to_continue".into())),
                Err(Ctrl::Return) => {
                    let s = stm(st);
                    s.module_state.call_stack.pop();
                    return Ok(std::mem::replace(&mut s.module_state.return_value, V::None));
                }
                Err(e) => return Err(e),
            }
            let s = stm(st);
            s.module_state.is_expression_static = false;
            s.module_state.call_stack.pop();
            Ok(V::None)
        }
    }
}

/// AssignmentNode.GetValueToAssign; returns (value, execTime)
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn get_value_to_assign(before: Option<&V>, rhs: &V, op: &str) -> R<(V, f64)> {
    if op == "=" {
        return Ok((rhs.clone(), 0.0));
    }
    let before = before.unwrap();
    if op == "+=" {
        if let (Some(a), Some(b)) = (before.num(), rhs.num()) {
            return Ok((V::Num(a + b), 1.0));
        }
        if let (V::List(l), true) = (before, is_enumerable(rhs)) {
            let items = enumerate(rhs);
            let n = items.len();
            l.borrow_mut().extend(items);
            return Ok((before.clone(), n as f64));
        }
        if let (V::Str(a), V::Str(b)) = (before, rhs) {
            let s = format!("{}{}", a, b);
            let n = s.chars().count();
            return Ok((new_str(&s), n as f64));
        }
        if let (V::Tuple(a), V::Tuple(b)) = (before, rhs) {
            let mut out = a.to_vec();
            out.extend(b.iter().cloned());
            let n = out.len();
            return Ok((V::Tuple(Rc::new(out)), n as f64));
        }
        return Err(err("error_bad_bin_operator", &[op.to_string(), nice_el(before), nice_el(rhs)]));
    }
    let (a, b) = match (before.num(), rhs.num()) {
        (Some(a), Some(b)) => (a, b),
        _ => return Err(err("error_arith_assign_not_used_on_number", &[op.to_string()])),
    };
    let v = match op {
        "-=" => a - b,
        "*=" => a * b,
        "/=" => a / b,
        "//=" => (a / b).floor(),
        "%=" => py_modulo(a, b),
        _ => return Err(err("error_arith_assign_not_used_on_number", &[op.to_string()])),
    };
    Ok((V::Num(v), 1.0))
}

/// AssignmentNode.Assign
fn assign(st: &StRef, depth: i32, lhs: &Rc<Node>, rhs: V, op: &Rc<str>) -> Res {
    {
        {
            match &lhs.kind {
                NK::Value(value) => {
                    let scope = st.borrow().current_scope();
                    let before = if op.as_ref() == "=" { None } else { Some(scope_evaluate(&scope, value)?.0) };
                    let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, &op)?;
                    scope_set_var(&scope, value, v, false);
                    if check_inc(&st, OPERATION_OPS * exec_time) {
                        yp(st);
                    }
                    Ok(())
                }
                NK::Binary(bop, _, _) => {
                    let target = exec(&lhs.slots[0], st, depth + 1)?;
                    if bop.as_ref() == "." {
                        let module = match target {
                            V::Module(m) => m,
                            other => {
                                st.borrow_mut().current_executing_node = Rc::as_ptr(lhs);
                                return Err(Ctrl::Err(err("error_attribute_on_non_module", &[nice_el(&other)])));
                            }
                        };
                        let value2 = match &lhs.slots[1].kind {
                            NK::Value(v) => v.clone(),
                            _ => return Err(Ctrl::Err("error_invalid_const2".into())),
                        };
                        let num = if !st.borrow().module_state.is_expression_static { 1.0 } else { 0.0 };
                        let before = if op.as_ref() == "=" { None } else { Some(module_export(&module, &value2)?.0) };
                        let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, &op)?;
                        module.scope.borrow_mut().vars.set(&value2, v, false);
                        if check_inc(&st, OPERATION_OPS * (exec_time + num)) {
                            yp(st);
                        }
                        return Ok(());
                    }
                    if bop.as_ref() == "[]" {
                        let indexable = target;
                        if !(indexable.is_seq() || matches!(indexable, V::Dict(_))) {
                            st.borrow_mut().current_executing_node = Rc::as_ptr(lhs);
                            return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(&indexable)])));
                        }
                        let indices = match exec(&lhs.slots[1], st, depth + 1)? {
                            V::Seq(s) => s,
                            _ => Rc::new(Vec::new()),
                        };
                        let mut steps = 0;
                        let before =
                            if op.as_ref() == "=" { None } else { Some(index_at(&indexable, &indices, &mut steps, None)?) };
                        steps = 0;
                        let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, &op)?;
                        index_at(&indexable, &indices, &mut steps, Some(v))?;
                        if check_inc(&st, OPERATION_OPS * (steps as f64 + exec_time)) {
                            yp(st);
                        }
                        return Ok(());
                    }
                    st.borrow_mut().current_executing_node = Rc::as_ptr(lhs);
                    Err(Ctrl::Err("error_assign_type_mismatch".into()))
                }
                NK::List | NK::Tuple => {
                    if !rhs.is_seq() {
                        return Err(Ctrl::Err("error_assign_type_mismatch".into()));
                    }
                    let left_nodes = &lhs.slots[0].slots;
                    let count = seq_len(&rhs);
                    if left_nodes.len() < count {
                        return Err(Ctrl::Err("error_too_many_values_to_unpack".into()));
                    }
                    if left_nodes.len() > count {
                        return Err(Ctrl::Err("error_not_enough_values".into()));
                    }
                    let right_values = seq_items(&rhs);
                    if matches!(rhs, V::List(_)) && check_inc(&st, OPERATION_OPS) {
                        yp(st);
                    }
                    for i in 0..left_nodes.len() {
                        assign(st, depth, &left_nodes[i], right_values[i].clone(), &op)?;
                    }
                    Ok(())
                }
                NK::Bracket => assign(st, depth, &lhs.slots[0], rhs.clone(), &op),
                _ => Err(Ctrl::Err("error_assign_type_mismatch".into())),
            }
        }
    }
}

// ---------------------------------------------------------------------------------------------
// Bytecode: every syntax tree is compiled once into a flat list of instructions that perform the
// game's Node.Execute effects in the same order (ErrorsAndBreakpoints, op counts, yields, the
// static-expression flag, returnValue), and each drone's program is a small machine (Vm) that can
// stop after any instruction and carry on later. PerformExecutionStep runs it until the game's
// iterator would stop: past the target op count, a side effect, or 1000 resumes.
// ---------------------------------------------------------------------------------------------

#[derive(Clone, Copy, Debug)]
enum Op {
    /// ErrorsAndBreakpoints: the depth check and the error location
    Eb(*const Node, u32),
    SetNode(*const Node),
    /// Value: Eb, look the name up, set the static flag
    Load(*const Node, u32),
    /// Literal: Eb, push constant k, static flag off
    Lit(*const Node, u32, u32),
    MakeSeq(u32),
    Pop,
    PushNone,
    /// after the callee expression: it must be a function; push the static flag
    CallFunc(*const Node),
    /// Load of a plain name as the callee (Value node, depth) + CallFunc(call node)
    LoadCallee(*const Node, *const Node, u32),
    /// LoadCallee of a call whose arguments are all names or literals (Code::calls): a builtin
    /// that CallA would call in place is called right here, and the run goes on after the TakeRv;
    /// anything else does just what LoadCallee does
    CallF(u32),
    /// StoreName for an assignment straight to a name: sets the assignment node first (the
    /// SetNode it replaces); the operator comes from the assignment node
    StoreAssign(*const Node, *const Node),
    /// Bin / Cmp of two operands taken from code.fused[k]: each a name or a literal (evaluated
    /// here, Eb and all, as their own instructions would) or the value on the stack
    BinF(*const Node, u32),
    CmpF(*const Node, u32),
    /// x[i] with one index: x (a name, literal or the stack) and i (a name or literal) from
    /// code.fused[k], without building the index list
    IndexF(*const Node, u32),
    /// IndexF, then the StoreAssign that follows it (kept as the fallback, where a stopped drone
    /// resumes and where jumps land)
    IndexStoreF(*const Node, u32),
    /// a name or literal (code.fused[k].0, evaluated as its Load / Lit), then the StoreAssign that
    /// follows (kept as the fallback where jumps land; neither charges before the store)
    StoreF(u32),
    /// x[e] with one computed index: x and then e on the stack (no index list)
    IndexSS(*const Node),
    /// CmpF, then the CondJumpF (+ JumpIfFalse) / LoopCond that follows it, likewise
    CmpJF(*const Node, u32),
    /// pops the arguments (this many, or one argument list for u32::MAX), the static flag and the
    /// function; a builtin is called here (then TakeRv, 3 on), a user function charges its op and
    /// goes on to CallB
    CallA(*const Node, u32),
    CallB,
    CallC,
    TakeRv,
    Unary(*const Node),
    /// and / or: short-circuits to the jump target with the left value
    AndOr(*const Node, bool, u32),
    AndOrRhs,
    /// `.` on a module or a constant bag: check_inc then CallDotFinish at the target
    DotMod(*const Node, u32),
    DotModFinish(*const Node),
    Bin(*const Node),
    Cmp(*const Node),
    MkList,
    MkTuple,
    MkDict(*const Node),
    MkSet(*const Node),
    Jump(u32),
    JumpIfFalse(u32),
    /// a literal condition: push its truth (no Eb, no ops)
    CondLit(u32),
    /// after a condition: clear the busy-wait markers, push its truth
    CondTest(bool),
    /// CondTest + ChargeFirst + JumpIfFalse(target) for a first pass; a JumpIfFalse(target) follows
    /// it, where the drone resumes if the charge stops it
    CondJumpF(bool, u32),
    /// CondTest + JumpIfFalse(else) + Jump(body) for a later pass of a loop
    LoopCond(bool, u32, u32),
    /// the first pass of a branch or loop costs one op
    ChargeFirst,
    /// before a later pass of `while get_time() < x` / `while num_items(...)`: set the markers
    WaitPre(*const Node, bool),
    Yp,
    /// pops the iterable, starts the iterator, one op
    ForInit(*const Node),
    /// next item, or pop the iterator and jump
    ForNext(u32),
    /// a for loop's back edge: Eb(node, depth), then Jump to its ForNext
    EbJump(*const Node, u32, u32),
    /// a while loop's pass begins (see its handler); not in the game, costs no ops
    PassMark(*const Node),
    IterPop,
    /// assignment targets: each pops the value (and what it evaluated)
    StoreName(*const Node, u32),
    StoreAttr(*const Node, u32),
    IndexTarget(*const Node),
    StoreIndex(u32),
    /// StoreIndex with one index, pushed bare (no MakeSeq)
    StoreIndex1(u32),
    /// `if <literal>:`'s first pass: its Eb (null for none), CondLit(k) and ChargeFirst, then the
    /// JumpIfFalse that follows (kept for a resume after a stop at the charge)
    IfLit(*const Node, u32, u32),
    /// a loop's back edge: Eb then Yp
    YpE(*const Node, u32),
    /// a list literal of literals: the elements' Lit (the last one's node and their depth; null for
    /// none), MakeSeq and MkList in one; consts[k] holds the elements
    MkConstList(*const Node, u32, u32),
    /// the statement `x[i] op= y` (its node) with x, i and y names or literals: y's Load / Lit,
    /// SetNode, x's Load / Lit (fused[k]), IndexTarget, i's Load / Lit (fused[k + 1].0) and
    /// StoreIndex1(op) in one
    StoreIdxF(*const Node, u32, u32),
    Unpack(*const Node),
    Fail(u32),
    FailAt(*const Node, u32),
    Def(*const Node, u32),
    Pass(*const Node, u32),
    /// Break / Continue: Eb, check_inc(0), then go to the target
    BrkCont(*const Node, u32, u32),
    /// Return: store the value (popped), check_inc(0)
    RetA,
    RetB(*const Node),
    ImportStart(*const Node, u32),
    ImportLoad(*const Node, u32),
    ImportBind(*const Node, u32),
    /// function prologue
    ArgCheck(*const Node),
    Defaults(*const Node, u32),
    PushArg,
    BindParams(*const Node),
    FuncEnd,
    ModuleEnd,
}

/// an operand of a fused instruction
#[derive(Clone, Copy)]
enum Opnd {
    Stack,
    /// a Value node and its depth
    Load(*const Node, u32),
    /// a Literal node, its depth, its constant
    Lit(*const Node, u32, u32),
}

struct Code {
    ops: Vec<Op>,
    fused: Vec<(Opnd, Opnd)>,
    consts: Vec<V>,
    strs: Vec<Rc<str>>,
    calls: Vec<CallSite>,
    /// the tree this was compiled from (which owns this code and outlives it)
    root: std::rc::Weak<Node>,
    /// COVERAGE=<path>: per-op execution counts (None when coverage is off)
    cov: Option<Rc<CovRec>>,
}

// ---------------------------------------------------------------------------------------------
// COVERAGE=<path>: line/function execution coverage over every seed run. Not in the game.
// Each compiled Code counts how often each op ran; after each run the counts are folded into
// per-(file, line) totals and written as TSV to <path> (rewritten after every run).
// ---------------------------------------------------------------------------------------------

static COV_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
fn cov_on() -> bool {
    COV_ON.load(std::sync::atomic::Ordering::Relaxed)
}

// TICK_TSV=<path>: exact per-(line, AST-node-kind) VM ticks and game-seconds charged in check_inc
// (excluding 200-tick actions, which charge via Execute, so this isolates pure VM compute + 1t reads).
static TICK_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
static CRIT_TICK_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[inline(always)]
fn tick_on() -> bool {
    TICK_ON.load(std::sync::atomic::Ordering::Relaxed)
}
#[inline(always)]
fn crit_tick_on() -> bool {
    CRIT_TICK_ON.load(std::sync::atomic::Ordering::Relaxed)
}

#[derive(Default)]
struct CritTickAgg {
    runs: u64,
    // (line, nk_tag) -> [main_act_ticks, main_act_sec, main_poll_sec, all_act_sec, all_poll_sec]
    entries: HashMap<(u32, &'static str), [f64; 5]>,
    path: String,
}

static CRIT_TICK_AGG: std::sync::Mutex<Option<CritTickAgg>> = std::sync::Mutex::new(None);

thread_local! {
    static CRIT_PEND: RefCell<Vec<Vec<(u32, &'static str, f64, f64)>>> = RefCell::new(Vec::new());
    static CRIT_LOCAL: RefCell<HashMap<(u32, &'static str), [f64; 5]>> = RefCell::new(HashMap::new());
}

fn crit_flush(di: usize, is_main: bool, is_poll: bool) {
    CRIT_PEND.with(|p| {
        let mut pv = p.borrow_mut();
        if di >= pv.len() || pv[di].is_empty() {
            return;
        }
        let items = std::mem::take(&mut pv[di]);
        CRIT_LOCAL.with(|m| {
            let mut map = m.borrow_mut();
            for (ln, tag, ops, dt) in items {
                let e = map.entry((ln, tag)).or_insert([0.0; 5]);
                if is_poll {
                    if is_main { e[2] += dt; }
                    e[4] += dt;
                } else {
                    if is_main {
                        e[0] += ops;
                        e[1] += dt;
                    }
                    e[3] += dt;
                }
            }
        });
    });
}

#[derive(Default)]
struct TickAgg {
    runs: u64,
    // (line, nk_tag) -> [main_ticks, main_sec, all_ticks, all_sec]
    entries: HashMap<(u32, &'static str), [f64; 4]>,
    path: String,
}

static TICK_AGG: std::sync::Mutex<Option<TickAgg>> = std::sync::Mutex::new(None);

thread_local! {
    static TICK_LOCAL: RefCell<HashMap<(u32, &'static str), [f64; 4]>> = RefCell::new(HashMap::new());
}

fn nk_tag(nk: &NK) -> &'static str {
    match nk {
        NK::Binary(_, _, bop) => match bop {
            BOp::Index => "idx",
            BOp::Add => "add",
            BOp::Sub => "sub",
            BOp::Mul => "mul",
            BOp::Div | BOp::FloorDiv | BOp::Mod => "div",
            BOp::And | BOp::Or => "andor",
            BOp::Dot => "dot",
            _ => "bin",
        },
        NK::Comparison(_, cops) => {
            if cops.iter().any(|c| matches!(c, COp::In | COp::NotIn)) { "in" } else { "cmp" }
        }
        NK::Unary(_) => "un",
        NK::Assignment(op) => if op.as_ref() == "=" { "assign" } else { "aug" },
        NK::Branch(is_while) => if *is_while { "while" } else { "if" },
        NK::For => "for",
        NK::Call => "call",
        NK::List => "list",
        NK::Tuple => "tuple",
        NK::Dict => "dict",
        NK::Set => "set",
        NK::Return => "ret",
        NK::Pass => "pass",
        NK::Break | NK::Continue => "jmp",
        NK::Value(_) => "val",
        NK::Literal(_) => "lit",
        _ => "other",
    }
}

#[inline(never)]
fn tick_record(s: &PState, ops: f64) {
    let n = s.current_executing_node;
    let (ln, tag) = if let Some(nd) = unsafe { n.as_ref() } {
        (nd.file.line_of(nd.word_start) as u32, nk_tag(&nd.kind))
    } else {
        (0u32, "none")
    };
    let dt = ops * (s.sh.op_duration_ns.get() as f64) * 1e-9;
    let is_main = s.drone_id == 0;
    if tick_on() {
        TICK_LOCAL.with(|m| {
            let mut map = m.borrow_mut();
            let e = map.entry((ln, tag)).or_insert([0.0; 4]);
            if is_main {
                e[0] += ops;
                e[1] += dt;
            }
            e[2] += ops;
            e[3] += dt;
        });
    }
    if crit_tick_on() {
        let di = s.drone_id as usize;
        CRIT_PEND.with(|p| {
            let mut pv = p.borrow_mut();
            if pv.len() <= di {
                pv.resize_with(di + 1, Vec::new);
            }
            pv[di].push((ln, tag, ops, dt));
        });
    }
}

fn tick_harvest() {
    if tick_on() {
        let local = TICK_LOCAL.with(|m| std::mem::take(&mut *m.borrow_mut()));
        let mut g = TICK_AGG.lock().unwrap();
        if let Some(agg) = g.as_mut() {
            agg.runs += 1;
            for (k, v) in local {
                let e = agg.entries.entry(k).or_insert([0.0; 4]);
                for i in 0..4 { e[i] += v[i]; }
            }
            let r = agg.runs as f64;
            let mut rows: Vec<_> = agg.entries.iter().map(|(&(ln, tag), &v)| (ln, tag, v)).collect();
            rows.sort_by(|a, b| b.2[1].partial_cmp(&a.2[1]).unwrap_or(std::cmp::Ordering::Equal));
            let mut o = String::from("line\top\tmain_ticks\tmain_sec\tall_ticks\tall_sec\n");
            for (ln, tag, v) in rows {
                o.push_str(&format!("{}\t{}\t{:.1}\t{:.5}\t{:.1}\t{:.5}\n", ln, tag, v[0]/r, v[1]/r, v[2]/r, v[3]/r));
            }
            let _ = std::fs::write(&agg.path, o);
        }
    }
    if crit_tick_on() {
        let pend = CRIT_PEND.with(|p| std::mem::take(&mut *p.borrow_mut()));
        for (di, items) in pend.into_iter().enumerate() {
            if !items.is_empty() {
                CRIT_LOCAL.with(|m| {
                    let mut map = m.borrow_mut();
                    let is_main = di == 0;
                    for (ln, tag, ops, dt) in items {
                        let e = map.entry((ln, tag)).or_insert([0.0; 5]);
                        if is_main {
                            e[0] += ops;
                            e[1] += dt;
                        }
                        e[3] += dt;
                    }
                });
            }
        }
        let local = CRIT_LOCAL.with(|m| std::mem::take(&mut *m.borrow_mut()));
        let mut g = CRIT_TICK_AGG.lock().unwrap();
        if let Some(agg) = g.as_mut() {
            agg.runs += 1;
            for (k, v) in local {
                let e = agg.entries.entry(k).or_insert([0.0; 5]);
                for i in 0..5 { e[i] += v[i]; }
            }
            let r = agg.runs as f64;
            let mut rows: Vec<_> = agg.entries.iter().map(|(&(ln, tag), &v)| (ln, tag, v)).collect();
            rows.sort_by(|a, b| b.2[1].partial_cmp(&a.2[1]).unwrap_or(std::cmp::Ordering::Equal));
            let mut o = String::from("line\top\tmain_act_ticks\tmain_act_sec\tmain_poll_sec\tall_act_sec\tall_poll_sec\n");
            for (ln, tag, v) in rows {
                o.push_str(&format!("{}\t{}\t{:.1}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\n", ln, tag, v[0]/r, v[1]/r, v[2]/r, v[3]/r, v[4]/r));
            }
            let _ = std::fs::write(&agg.path, o);
        }
    }
}

// ACT_WASTE=1: per-(kind, line) detector for wasted/failed/equal-swap/water-on-ripe/overflow actions.
// Zero overhead and byte-identical output when unset.
static ACT_WASTE_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
// GOLD_DIAG=1: stderr GDB (unlock bought: gold/ws left), GDF (gold from a treasure find: R reposition,
// H harvest), GDM (maze made) lines per run, for the gold budget. Off: output unchanged.
static GOLD_DIAG_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
fn gold_diag_on() -> bool {
    GOLD_DIAG_ON.load(std::sync::atomic::Ordering::Relaxed)
}

#[inline(always)]
fn act_waste_on() -> bool {
    ACT_WASTE_ON.load(std::sync::atomic::Ordering::Relaxed)
}

#[derive(Default)]
struct ActWasteAgg {
    runs: u64,
    // (kind, line) -> [main_cnt, main_sec, all_cnt, all_sec]
    entries: HashMap<(&'static str, u32), [f64; 4]>,
}

static ACT_WASTE_AGG: std::sync::Mutex<Option<ActWasteAgg>> = std::sync::Mutex::new(None);

thread_local! {
    static ACT_WASTE_LOCAL: RefCell<HashMap<(&'static str, u32), [f64; 4]>> = RefCell::new(HashMap::new());
}

#[inline(never)]
/// MAZE_END_SOIL=all|<size>[,<size>]: diagnostic oracle, not in the game. When a maze of that size is
/// removed (treasure harvested), every one of its cells is left as soil (ceiling for pre-tilling under hedges).
fn maze_end_soil(size: i32) -> bool {
    match std::env::var("MAZE_END_SOIL") {
        Ok(v) => v == "all" || v.split(',').any(|t| t.trim().parse::<i32>().ok() == Some(size)),
        Err(_) => false,
    }
}

/// POLL_RIPE=a-b[,c-d...] (+POLL_RIPE_MODULE=mod): diagnostic oracle, not in the game. A main-drone
/// can_harvest() on an unripe growable whose current node is on one of these lines (of mod.py) ripens it at once.
fn poll_ripe_hit(st: &StRef) -> bool {
    // POLL_RIPE=mod:a-b,c-d;mod2:e-f  (mod "*" = any module)
    static PR: std::sync::OnceLock<Vec<(String, Vec<(u32, u32)>)>> = std::sync::OnceLock::new();
    let cfg = PR.get_or_init(|| {
        let mut out = Vec::new();
        let Ok(v) = std::env::var("POLL_RIPE") else { return out };
        for grp in v.split(';').filter(|g| !g.is_empty()) {
            let (m, ls) = grp.split_once(':').unwrap();
            let mut r = Vec::new();
            for p in ls.split(',') {
                let mut it = p.split('-');
                let a: u32 = it.next().unwrap().trim().parse().unwrap();
                let b: u32 = it.next().map(|x| x.trim().parse().unwrap()).unwrap_or(a);
                r.push((a, b));
            }
            out.push((m.to_string(), r));
        }
        out
    });
    if cfg.is_empty() { return false; }
    let b = st.borrow();
    let Some(nd) = (unsafe { b.current_executing_node.as_ref() }) else { return false };
    let ln = nd.file.line_of(nd.word_start) as u32;
    cfg.iter().any(|(m, rs)| (m == "*" || &*nd.file.name == m.as_str()) && rs.iter().any(|(a, bb)| ln >= *a && ln <= *bb))
}

fn act_waste_record(st: &StRef, is_main: bool, kind: &'static str, ops: f64) {
    let b = st.borrow();
    let ln = if let Some(nd) = unsafe { b.current_executing_node.as_ref() } {
        nd.file.line_of(nd.word_start) as u32
    } else {
        0u32
    };
    let dt = ops * (b.sh.op_duration_ns.get() as f64) * 1e-9;
    drop(b);
    ACT_WASTE_LOCAL.with(|m| {
        let mut map = m.borrow_mut();
        let e = map.entry((kind, ln)).or_insert([0.0; 4]);
        if is_main {
            e[0] += 1.0;
            e[1] += dt;
        }
        e[2] += 1.0;
        e[3] += dt;
    });
}

// ACT_WASTE_PH=1 (with ACT_WASTE=1): break unripe harvests down by (kind, line, last unlock, live drones, world size, crop, grow fraction bin).
fn act_waste_ph_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("ACT_WASTE_PH").map_or(false, |v| !v.is_empty() && v != "0"))
}
static ACT_WASTE_PH_AGG: std::sync::Mutex<Option<HashMap<(&'static str, u32, String), [f64; 4]>>> = std::sync::Mutex::new(None);
thread_local! {
    static ACT_WASTE_PH_LOCAL: RefCell<HashMap<(&'static str, u32, String), [f64; 4]>> = RefCell::new(HashMap::new());
}
#[inline(never)]
fn act_waste_ph_record(st: &StRef, is_main: bool, kind: &'static str, ctx: String, ops: f64) {
    let b = st.borrow();
    let ln = if let Some(nd) = unsafe { b.current_executing_node.as_ref() } { nd.file.line_of(nd.word_start) as u32 } else { 0u32 };
    let dt = ops * (b.sh.op_duration_ns.get() as f64) * 1e-9;
    drop(b);
    ACT_WASTE_PH_LOCAL.with(|m| {
        let mut map = m.borrow_mut();
        let e = map.entry((kind, ln, ctx)).or_insert([0.0; 4]);
        if is_main { e[0] += 1.0; e[1] += dt; }
        e[2] += 1.0;
        e[3] += dt;
    });
}

fn act_waste_harvest() {
    if !act_waste_on() {
        return;
    }
    if act_waste_ph_on() {
        let local = ACT_WASTE_PH_LOCAL.with(|m| std::mem::take(&mut *m.borrow_mut()));
        let mut g = ACT_WASTE_PH_AGG.lock().unwrap();
        let agg = g.get_or_insert_with(HashMap::new);
        for (k, v) in local {
            let e = agg.entry(k).or_insert([0.0; 4]);
            for i in 0..4 { e[i] += v[i]; }
        }
    }
    let local = ACT_WASTE_LOCAL.with(|m| std::mem::take(&mut *m.borrow_mut()));
    let mut g = ACT_WASTE_AGG.lock().unwrap();
    let Some(agg) = g.as_mut() else { return; };
    agg.runs += 1;
    for (k, v) in local {
        let e = agg.entries.entry(k).or_insert([0.0; 4]);
        for i in 0..4 { e[i] += v[i]; }
    }
}

fn act_waste_print() {
    if !act_waste_on() {
        return;
    }
    let g = ACT_WASTE_AGG.lock().unwrap();
    let Some(agg) = g.as_ref() else { return; };
    if agg.runs == 0 {
        return;
    }
    let r = agg.runs as f64;
    let mut by_kind: HashMap<&'static str, [f64; 4]> = HashMap::new();
    let mut rows: Vec<(&'static str, u32, [f64; 4])> = Vec::new();
    for (&(kind, ln), &v) in &agg.entries {
        let e = by_kind.entry(kind).or_insert([0.0; 4]);
        for i in 0..4 { e[i] += v[i]; }
        rows.push((kind, ln, v));
    }
    let mut krows: Vec<(&'static str, [f64; 4])> = by_kind.into_iter().collect();
    krows.sort_by(|a, b| b.1[3].partial_cmp(&a.1[3]).unwrap_or(std::cmp::Ordering::Equal));
    println!("\nACT_WASTE (mean per run over {} runs):", agg.runs);
    println!("  Summary by waste kind:");
    println!("    {:<16} {:>9} {:>9} {:>9} {:>9}", "kind", "main_cnt", "main_s", "all_cnt", "all_s");
    for (k, v) in &krows {
        println!("    {:<16} {:>9.1} {:>8.3}s {:>9.1} {:>8.3}s", k, v[0]/r, v[1]/r, v[2]/r, v[3]/r);
    }
    rows.sort_by(|a, b| (b.2[1] * 4.0 + b.2[3]).partial_cmp(&(a.2[1] * 4.0 + a.2[3])).unwrap_or(std::cmp::Ordering::Equal));
    // ACT_WASTE_TOP=<n>: print n rows instead of 35 (unset: unchanged)
    let top: usize = std::env::var("ACT_WASTE_TOP").ok().and_then(|v| v.parse().ok()).unwrap_or(35);
    println!("  Top {} (kind, line) waste sites:", top);
    println!("    {:<16} {:>6} {:>9} {:>9} {:>9} {:>9}", "kind", "line", "main_cnt", "main_s", "all_cnt", "all_s");
    for (k, ln, v) in rows.into_iter().take(top) {
        println!("    {:<16} {:>6} {:>9.1} {:>8.3}s {:>9.1} {:>8.3}s", k, ln, v[0]/r, v[1]/r, v[2]/r, v[3]/r);
    }
    if act_waste_ph_on() {
        let g = ACT_WASTE_PH_AGG.lock().unwrap();
        if let Some(m) = g.as_ref() {
            let mut rows: Vec<(&(&'static str, u32, String), &[f64; 4])> = m.iter().collect();
            rows.sort_by(|a, b| (b.1[1] * 4.0 + b.1[3]).partial_cmp(&(a.1[1] * 4.0 + a.1[3])).unwrap_or(std::cmp::Ordering::Equal));
            println!("  ACT_WASTE_PH: unripe harvests by (kind, line, after-unlock, live drones, world size, crop, grow%) (top 80):");
            println!("    {:<15} {:>6} {:<14} {:>3} {:>3} {:<9} {:<5} {:>9} {:>9} {:>9} {:>9}", "kind", "line", "after", "dr", "w", "crop", "grow", "main_cnt", "main_s", "all_cnt", "all_s");
            for ((k, ln, c), v) in rows.into_iter().take(80) {
                println!("    {:<15} {:>6} {} {:>9.1} {:>8.3}s {:>9.1} {:>8.3}s", k, ln, c, v[0]/r, v[1]/r, v[2]/r, v[3]/r);
            }
        }
    }
}


// LAP_FLOW=1: RES_FLOW's transit view for every drone and every stretch. Each drone's time is cut
// into visits (arrival on a cell by a move -> the next move off it). A visit is productive when the
// drone does any non-move action there other than an unripe harvest; empty visits are split into
// unripe passes (with the crop's remaining grow time in move-durations), ripe passes and transit.
// Dry streaks = consecutive non-productive visits (closed by the next productive visit); a streak
// at least the world width long is a "long" streak (an empty lap or long walk). Wait = idle time
// (dwell minus action time) on visits that end in a ripe harvest; stale = how long that crop was
// already ripe when the drone arrived. Keyed by (stretch, routine, main/worker, live drones, width).
// Not in the game; off: byte-identical.
static LAP_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[inline(always)]
fn lap_on() -> bool {
    LAP_ON.load(std::sync::atomic::Ordering::Relaxed)
}
const LAP_N: usize = 28;
// 0 visits, 1 productive, 2 ripe-harvest visits, 3 empty, 4 empty-unripe, 5 empty-ripe, 6 empty-transit,
// 7 move s, 8 move s leaving empty visits, 9 idle s, 10 idle s on ripe-harvest visits, 11 stale s,
// 12 stale n, 13..17 unripe-pass remaining (<1,<2,<4,<8,>=8 moves), 18 streaks closed, 19 streak visits,
// 20 long streaks, 21 move s in long streaks, 22 zero-harvest visits, 23 dwell s total, 24 act s (non-move),
// 25 empty laps (a dry streak re-entering a cell it already left), 26 their move s, 27 their visits
#[derive(Default, Clone)]
struct LapDr {
    live: bool,
    arrived: f64,
    act_s: f64,
    prod: bool,
    rharv: bool,
    zharv: bool,
    stale: f64,
    streak: f64,
    streak_s: f64,
    rkey: String,
    seen: Vec<(i32, i32)>,
    lap_s: f64,
    lap_v: f64,
}
thread_local! {
    static LAP_DR: RefCell<Vec<LapDr>> = RefCell::new(Vec::new());
    static LAP_LOCAL: RefCell<HashMap<(String, String, bool, usize, i32), [f64; LAP_N]>> = RefCell::new(HashMap::new());
    static LAP_LN: RefCell<HashMap<(String, bool, u32), [f64; 6]>> = RefCell::new(HashMap::new());
}
static LAP_LN_AGG: std::sync::Mutex<Option<HashMap<(String, bool, u32), [f64; 6]>>> = std::sync::Mutex::new(None);
static LAP_AGG: std::sync::Mutex<Option<(u64, HashMap<(String, String, bool, usize, i32), [f64; LAP_N]>)>> = std::sync::Mutex::new(None);

fn lap_routine(st: &StRef) -> String {
    // the first three frames below the plan/spawn wrappers ("routine>callee>callee")
    const SKIP: [&str; 9] = ["run_plan", "farm", "mixed_round", "weird_round", "with_seeds", "all_drones_v", "spawn_node", "spawn_node_v", "fan"];
    let b = st.borrow();
    let mut out: Vec<String> = Vec::new();
    if let Some(vm) = &b.program {
        for f in vm.frames.iter() {
            if let Some(n) = f.code.root.upgrade() {
                if let NK::Function { name, .. } = &n.kind {
                    if !SKIP.contains(&&**name) && out.last().map_or(true, |l| l != &**name) {
                        out.push(name.to_string());
                        if out.len() == 3 {
                            break;
                        }
                    }
                }
            }
        }
    }
    if out.is_empty() { "?".to_string() } else { out.join(">") }
}

/// pre: 0 other action, 1 ripe harvest, 2 unripe harvest, 3 move;
/// cell: for a move, 0 unripe (rem = remaining s), 1 ripe, 2 other
#[allow(clippy::too_many_arguments)]
fn lap_record(di: usize, key: (String, String, bool, usize, i32), ln: u32, pos: (i32, i32), pre: u8, cell: u8, rem: f64, stale: f64, t: f64, secs: f64) {
    LAP_DR.with(|v| {
        let mut v = v.borrow_mut();
        if v.len() <= di {
            v.resize(di + 1, LapDr::default());
        }
        let d = &mut v[di];
        if !d.live {
            *d = LapDr { live: true, arrived: t, stale: -1.0, ..Default::default() };
        }
        if d.rkey != key.1 {
            // a dry streak does not carry over into another routine
            d.rkey = key.1.clone();
            d.streak = 0.0;
            d.streak_s = 0.0;
            d.seen.clear();
            d.lap_s = 0.0;
            d.lap_v = 0.0;
        }
        LAP_LOCAL.with(|m| {
            let mut m = m.borrow_mut();
            let wy = key.4 as f64;
            let lkey = (key.1.clone(), key.2, ln);
            let e = m.entry(key).or_insert([0.0; LAP_N]);
            match pre {
                3 => {
                    let dwell = (t - d.arrived).max(0.0);
                    let idle = (dwell - d.act_s).max(0.0);
                    e[0] += 1.0;
                    e[7] += secs;
                    e[9] += idle;
                    e[23] += dwell + secs;
                    if d.rharv {
                        e[2] += 1.0;
                        e[10] += idle;
                        if d.stale >= 0.0 {
                            e[11] += d.stale;
                            e[12] += 1.0;
                        }
                    }
                    if d.zharv {
                        e[22] += 1.0;
                    }
                    if d.prod {
                        e[1] += 1.0;
                        e[18] += 1.0;
                        e[19] += d.streak;
                        if d.streak >= wy {
                            e[20] += 1.0;
                            e[21] += d.streak_s;
                        }
                        d.streak = 0.0;
                        d.streak_s = 0.0;
                        d.seen.clear();
                        d.lap_s = 0.0;
                        d.lap_v = 0.0;
                    } else {
                        LAP_LN.with(|l| {
                            let mut l = l.borrow_mut();
                            // moves leaving empty visits: n, s, unripe, ripe, unripe < 2 moves, streak >= width
                            let f = l.entry(lkey).or_insert([0.0; 6]);
                            f[0] += 1.0;
                            f[1] += secs;
                            if cell == 0 { f[2] += 1.0; if rem < 2.0 * secs { f[4] += 1.0; } }
                            if cell == 1 { f[3] += 1.0; }
                            if d.streak + 1.0 >= wy { f[5] += secs; }
                        });
                        e[3] += 1.0;
                        e[8] += secs;
                        e[4 + cell as usize] += 1.0;
                        if cell == 0 {
                            let r = rem / secs.max(1e-9);
                            let b = if r < 1.0 { 0 } else if r < 2.0 { 1 } else if r < 4.0 { 2 } else if r < 8.0 { 3 } else { 4 };
                            e[13 + b] += 1.0;
                        }
                        d.streak += 1.0;
                        d.streak_s += secs;
                        d.lap_s += secs;
                        d.lap_v += 1.0;
                        if d.seen.contains(&pos) {
                            // back on a cell this dry streak already left: an empty lap
                            e[25] += 1.0;
                            e[26] += d.lap_s;
                            e[27] += d.lap_v;
                            d.seen.clear();
                            d.lap_s = 0.0;
                            d.lap_v = 0.0;
                        }
                        d.seen.push(pos);
                    }
                    d.arrived = t + secs;
                    d.act_s = 0.0;
                    d.prod = false;
                    d.rharv = false;
                    d.zharv = false;
                    d.stale = -1.0;
                }
                _ => {
                    d.act_s += secs;
                    e[24] += secs;
                    if pre == 2 {
                        d.zharv = true;
                    } else {
                        d.prod = true;
                        if pre == 1 && !d.rharv {
                            d.rharv = true;
                            d.stale = (d.arrived - stale).max(0.0);
                        }
                    }
                }
            }
        });
    });
}
fn lap_drone_gone(di: usize) {
    LAP_DR.with(|v| {
        if let Some(d) = v.borrow_mut().get_mut(di) {
            d.live = false;
        }
    });
}
fn lap_harvest_run() {
    if !lap_on() {
        return;
    }
    LAP_DR.with(|v| v.borrow_mut().clear());
    let ll = LAP_LN.with(|m| std::mem::take(&mut *m.borrow_mut()));
    {
        let mut g = LAP_LN_AGG.lock().unwrap();
        let agg = g.get_or_insert_with(HashMap::new);
        for (k, v) in ll {
            let e = agg.entry(k).or_insert([0.0; 6]);
            for i in 0..6 {
                e[i] += v[i];
            }
        }
    }
    let local = LAP_LOCAL.with(|m| std::mem::take(&mut *m.borrow_mut()));
    let mut g = LAP_AGG.lock().unwrap();
    let agg = g.get_or_insert_with(|| (0, HashMap::new()));
    agg.0 += 1;
    for (k, v) in local {
        let e = agg.1.entry(k).or_insert([0.0; LAP_N]);
        for i in 0..LAP_N {
            e[i] += v[i];
        }
    }
}
fn lap_print() {
    if !lap_on() {
        return;
    }
    let g = LAP_AGG.lock().unwrap();
    let Some((runs, map)) = g.as_ref() else { return; };
    let n = (*runs).max(1) as f64;
    let hdr = " visits prod% unr% rps% trn% mv/pr r<1m r<2m |  long  long_s  emp_s  idle_s  dwl_s wait/h stal/h | elaps elap_s elen";
    let row = |e: &[f64; LAP_N]| -> String {
        let v = e[0].max(1.0);
        let ur = e[4].max(1.0);
        format!(
            "{:>7.0} {:>4.0}% {:>3.0}% {:>3.0}% {:>3.0}% {:>5.1} {:>3.0}% {:>3.0}% | {:>5.1} {:>7.2} {:>6.2} {:>7.2} {:>6.1} {:>6.3} {:>6.2} | {:>5.1} {:>6.2} {:>4.1}",
            e[0] / n,
            100.0 * e[1] / v,
            100.0 * e[4] / v,
            100.0 * e[5] / v,
            100.0 * e[6] / v,
            e[0] / e[1].max(1.0),
            100.0 * e[13] / ur,
            100.0 * (e[13] + e[14]) / ur,
            e[20] / n,
            e[21] / n,
            e[8] / n,
            e[9] / n,
            e[23] / n,
            e[10] / e[2].max(1.0),
            e[11] / e[12].max(1.0),
            e[25] / n,
            e[26] / n,
            e[27] / e[25].max(1.0),
        )
    };
    let filt: Option<String> = std::env::var("LAP_FILTER").ok().filter(|v| !v.is_empty());
    let keep = |r: &str| filt.as_ref().map_or(true, |f| f.split(',').any(|x| r.contains(x)));
    println!("\nLAP_FLOW: visits (arrive by move -> next move) per drone, mean over {} runs. prod = any non-move action except an unripe harvest; harv = ripe harvest;", runs);
    println!("unr/rps/trn = empty visits (no productive action) on an unripe crop / ripe crop / anything else; mv/pr = visits per productive visit; r<1m/r<2m = unripe passes ripening within 1/2 move-durations;");
    println!("long = dry streaks >= world width per run (empty laps / long walks), long_s their move s; emp_s = move s leaving empty visits; idle_s = dwell minus actions; dwl_s = all time;");
    println!("elaps = empty laps per run (a dry streak moving back onto a cell it already left; elap_s their move s, elen visits per lap);");
    println!("wait/h = mean idle s on ripe-harvest visits (waiting on arrival); stal/h = mean s the harvested crop had been ripe before arrival. s = drone-seconds per run. LAP_FILTER=a,b keeps routines containing a or b.");
    // A: by routine x main/worker x drones x width
    let mut a: HashMap<(String, bool, usize, i32), [f64; LAP_N]> = HashMap::new();
    for ((_, r, m, l, w), v) in map.iter() {
        let e = a.entry((r.clone(), *m, *l, *w)).or_insert([0.0; LAP_N]);
        for i in 0..LAP_N {
            e[i] += v[i];
        }
    }
    let mut ak: Vec<_> = a.iter().collect();
    ak.sort_by(|x, y| y.1[8].partial_cmp(&x.1[8]).unwrap());
    println!("\nA. by routine x drone (M main / W worker) x live drones x width, by empty-visit move s (top 45)");
    println!("{:<40} {} {:>2} {:>2} {}", "routine", "d", "dr", "w", hdr);
    for ((r, m, l, w), e) in ak.iter().filter(|x| x.1[0] > 0.0 && keep(&x.0 .0)).take(45) {
        println!("{:<40.40} {} {:>2} {:>2} {}", r, if *m { "M" } else { "W" }, l, w, row(e));
    }
    // B: by stretch x routine x main/worker
    let mut b: HashMap<(String, String, bool), [f64; LAP_N]> = HashMap::new();
    for ((s, r, m, _, _), v) in map.iter() {
        let e = b.entry((s.clone(), r.clone(), *m)).or_insert([0.0; LAP_N]);
        for i in 0..LAP_N {
            e[i] += v[i];
        }
    }
    let mut bk: Vec<_> = b.iter().collect();
    bk.sort_by(|x, y| y.1[21].partial_cmp(&x.1[21]).unwrap());
    let lim: usize = std::env::var("LAP_ROWS").ok().and_then(|v| v.parse().ok()).unwrap_or(40);
    println!("\nB. by stretch (last unlock bought) x routine x drone, by long-streak move s (top {})", lim);
    println!("{:<12} {:<40} {} {}", "after", "routine", "d", hdr);
    for ((s, r, m), e) in bk.iter().filter(|x| x.1[0] > 0.0 && keep(&x.0 .1)).take(lim) {
        println!("{:<12.12} {:<40.40} {} {}", s, r, if *m { "M" } else { "W" }, row(e));
    }
    if let Some(ln) = LAP_LN_AGG.lock().unwrap().as_ref() {
        let mut lk: Vec<_> = ln.iter().filter(|x| keep(&x.0 .0)).collect();
        lk.sort_by(|x, y| y.1[1].partial_cmp(&x.1[1]).unwrap());
        println!("\nC. moves leaving empty visits by routine x drone x move line (top {}): n/run, drone-s/run, unripe%, ripe%, unripe ripening < 2 moves %, s/run inside streaks >= width", lim);
        for ((r, m, l), e) in lk.iter().take(lim) {
            println!("{:<40.40} {} L{:<6} {:>8.1} {:>7.2}s {:>4.0}% {:>4.0}% {:>4.0}% {:>7.2}s", r, if *m { "M" } else { "W" }, l, e[0] / n, e[1] / n, 100.0 * e[2] / e[0].max(1.0), 100.0 * e[3] / e[0].max(1.0), 100.0 * e[4] / e[0].max(1.0), e[5] / n);
        }
    }
}
// RES_FLOW=1: single-drone-era resource-flow diagnostic (main drone, until Megafarm 1).
// Per unlock stretch: main-drone action seconds attributed to the items they produced (moves,
// plants, pours and the harvest at a cell are charged to that cell's next harvest), transit moves,
// each cost item's slack at the buy (how long the stock had covered the cost; 0 = last item),
// and FIFO aging of every produced unit until it is spent (seed or unlock), so actions spent on
// units that sit unused for several unlocks show up as `late_s`. Zero overhead and byte-identical
// output when unset.
static RF_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[inline(always)]
fn rf_on() -> bool {
    RF_ON.load(std::sync::atomic::Ordering::Relaxed)
}
const RF_NI: usize = 20;
const RF_NB: usize = 7; // consumption buckets: seed same stretch, buy ending it, lag1, lag2, lag3-5, lag>=6, never
#[derive(Default, Clone)]
struct RfStretch {
    n: f64,
    t_start: f64,
    t_end: f64,
    act_s: [f64; 10],
    act_n: [f64; 10],
    transit_s: f64,
    prod: [f64; RF_NI],
    attr_s: [f64; RF_NI],
    harv: [f64; RF_NI],
    slack: [f64; RF_NI],
    slack_n: [f64; RF_NI],
    last: [f64; RF_NI],
    // FIFO of units produced in this stretch: units per bucket, act-seconds per bucket, idle unit-seconds
    cons_u: [[f64; RF_NB]; RF_NI],
    cons_s: [[f64; RF_NB]; RF_NI],
    idle: [f64; RF_NI],
    stock_end: [f64; RF_NI],
}
struct RfRun {
    over: bool,
    si: usize,
    labels: Vec<String>,
    st: Vec<RfStretch>,
    t0: f64,
    cell_pend: HashMap<(i32, i32), f64>,
    pend_move: Option<(f64, (i32, i32))>,
    fifo: Vec<std::collections::VecDeque<(f64, f64, usize, f64)>>,
    hist: Vec<Vec<(f64, f64)>>,
    in_buy: bool,
    cells: HashMap<(usize, i32, i32, &'static str), [f64; 4]>,
}
impl RfRun {
    fn new() -> Self {
        RfRun {
            over: false,
            si: 0,
            labels: vec![],
            st: vec![RfStretch::default()],
            t0: 0.0,
            cell_pend: HashMap::new(),
            pend_move: None,
            fifo: (0..RF_NI).map(|_| std::collections::VecDeque::new()).collect(),
            hist: vec![Vec::new(); RF_NI],
            in_buy: false,
            cells: HashMap::new(),
        }
    }
}
thread_local! {
    static RF_RUN: RefCell<Option<RfRun>> = RefCell::new(None);
}
#[derive(Default)]
struct RfAgg {
    runs: u64,
    st: HashMap<String, RfStretch>,
    cells: HashMap<(String, i32, i32, &'static str), [f64; 4]>,
}
static RF_AGG: std::sync::Mutex<Option<RfAgg>> = std::sync::Mutex::new(None);

fn rf_with<F: FnOnce(&mut RfRun)>(f: F) {
    RF_RUN.with(|r| {
        let mut b = r.borrow_mut();
        if b.is_none() {
            *b = Some(RfRun::new());
        }
        f(b.as_mut().unwrap());
    });
}
/// kind: 0 move 1 harvest 2 plant 3 till 4 water 5 fert 6 weird 7 other use 8 swap 9 other
fn rf_action(kind: usize, pos: (i32, i32), secs: f64) {
    rf_with(|r| {
        if r.over {
            return;
        }
        let si = r.si;
        r.st[si].act_s[kind] += secs;
        r.st[si].act_n[kind] += 1.0;
        if kind == 0 {
            if let Some((s, _)) = r.pend_move.take() {
                r.st[si].transit_s += s;
            }
            r.pend_move = Some((secs, pos));
            return;
        }
        if let Some((s, p)) = r.pend_move {
            if p == pos {
                *r.cell_pend.entry(pos).or_insert(0.0) += s;
                r.pend_move = None;
            }
        }
        if kind != 1 {
            *r.cell_pend.entry(pos).or_insert(0.0) += secs;
        }
    });
}
fn rf_produce(main: bool, pos: (i32, i32), ent: &'static str, items: &[f64], stock: &[f64], t: f64, harv_s: f64) {
    rf_with(|r| {
        let si = if r.over { usize::MAX } else { r.si };
        let mut prim = usize::MAX;
        let mut best = 0.0;
        for i in 0..RF_NI {
            if items[i] > best {
                best = items[i];
                prim = i;
            }
        }
        // weird substance is the point of harvesting a weird plant: charge the actions to it
        let wsi = item_id("weird_substance");
        if items[wsi] > 0.0 {
            prim = wsi;
            best = items[wsi];
        }
        let mut attr = 0.0;
        if main && !r.over {
            // a move onto this cell counts toward it
            if let Some((s, p)) = r.pend_move {
                if p == pos {
                    attr += s;
                    r.pend_move = None;
                }
            }
            attr += r.cell_pend.remove(&pos).unwrap_or(0.0) + harv_s;
        }
        for i in 0..RF_NI {
            let a = items[i];
            if a <= 0.0 {
                continue;
            }
            let spu = if i == prim && main && !r.over { attr / a } else { 0.0 };
            r.fifo[i].push_back((t, a, si, spu));
            if !r.over {
                r.hist[i].push((t, stock[i] + a));
                if main {
                    let s = &mut r.st[r.si];
                    s.prod[i] += a;
                    s.harv[i] += 1.0;
                    if i == prim {
                        s.attr_s[i] += attr;
                    }
                }
            }
        }
        if main && !r.over && prim != usize::MAX {
            let c = r.cells.entry((r.si, pos.0, pos.1, ent)).or_insert([0.0; 4]);
            c[0] += 1.0;
            c[1] += best;
            c[2] += attr;
        }
    });
}
fn rf_consume(cost: &[f64], stock: &[f64], t: f64) {
    rf_with(|r| {
        let cur = r.si;
        let over = r.over;
        let in_buy = r.in_buy;
        for i in 0..RF_NI {
            let mut need = cost[i];
            if need <= 0.0 {
                continue;
            }
            if !over {
                r.hist[i].push((t, stock[i]));
            }
            while need > 1e-9 {
                let Some(front) = r.fifo[i].front_mut() else { break };
                let take = need.min(front.1);
                let (tp, psi, spu) = (front.0, front.2, front.3);
                front.1 -= take;
                need -= take;
                if front.1 <= 1e-9 {
                    r.fifo[i].pop_front();
                }
                if psi == usize::MAX || psi >= r.st.len() {
                    continue;
                }
                let lag = if over { 99 } else { cur - psi };
                let b = if lag == 0 { if in_buy { 1 } else { 0 } } else if lag == 1 { 2 } else if lag == 2 { 3 } else if lag <= 5 { 4 } else { 5 };
                let s = &mut r.st[psi];
                s.cons_u[i][b] += take;
                s.cons_s[i][b] += take * spu;
                s.idle[i] += take * (t - tp);
            }
        }
    });
}
fn rf_pre_buy(cost: &[f64], stock: &[f64], t: f64) {
    rf_with(|r| {
        if r.over {
            return;
        }
        let si = r.si;
        let mut best = (f64::INFINITY, usize::MAX);
        for i in 0..RF_NI {
            if cost[i] <= 0.0 {
                continue;
            }
            // last time the stock was below the cost -> it covered the cost from the next event on
            let h = &r.hist[i];
            let mut ready = r.t0;
            let mut k = h.len();
            while k > 0 {
                k -= 1;
                if h[k].1 < cost[i] {
                    ready = if k + 1 < h.len() { h[k + 1].0 } else { t };
                    break;
                }
            }
            let slack = (t - ready).max(0.0);
            r.st[si].slack[i] += slack;
            r.st[si].slack_n[i] += 1.0;
            if slack < best.0 {
                best = (slack, i);
            }
            let _ = stock;
        }
        if best.1 != usize::MAX {
            r.st[si].last[best.1] += 1.0;
        }
        r.in_buy = true;
    });
}
fn rf_boundary(label: String, stock: &[f64], t: f64, megafarm: bool) {
    rf_with(|r| {
        r.in_buy = false;
        if r.over {
            return;
        }
        let si = r.si;
        r.st[si].n = 1.0;
        r.st[si].t_start = r.t0;
        r.st[si].t_end = t;
        for i in 0..RF_NI {
            r.st[si].stock_end[i] = stock[i];
        }
        r.labels.push(label);
        r.t0 = t;
        if megafarm {
            r.over = true;
            if let Some((s, _)) = r.pend_move.take() {
                r.st[si].transit_s += s;
            }
            r.hist = vec![Vec::new(); RF_NI];
            return;
        }
        r.si += 1;
        r.st.push(RfStretch::default());
    });
}
fn rf_harvest_run() {
    if !rf_on() {
        return;
    }
    let run = RF_RUN.with(|r| r.borrow_mut().take());
    let Some(mut run) = run else { return };
    // units never spent
    for i in 0..RF_NI {
        for &(_, a, psi, spu) in run.fifo[i].iter() {
            if psi < run.st.len() {
                run.st[psi].cons_u[i][6] += a;
                run.st[psi].cons_s[i][6] += a * spu;
            }
        }
    }
    let mut g = RF_AGG.lock().unwrap();
    let Some(agg) = g.as_mut() else { return };
    agg.runs += 1;
    for (k, lab) in run.labels.iter().enumerate() {
        let s = &run.st[k];
        let e = agg.st.entry(lab.clone()).or_default();
        e.n += 1.0;
        e.t_start += s.t_start;
        e.t_end += s.t_end;
        for j in 0..10 {
            e.act_s[j] += s.act_s[j];
            e.act_n[j] += s.act_n[j];
        }
        e.transit_s += s.transit_s;
        for i in 0..RF_NI {
            e.prod[i] += s.prod[i];
            e.attr_s[i] += s.attr_s[i];
            e.harv[i] += s.harv[i];
            e.slack[i] += s.slack[i];
            e.slack_n[i] += s.slack_n[i];
            e.last[i] += s.last[i];
            e.idle[i] += s.idle[i];
            e.stock_end[i] += s.stock_end[i];
            for b in 0..RF_NB {
                e.cons_u[i][b] += s.cons_u[i][b];
                e.cons_s[i][b] += s.cons_s[i][b];
            }
        }
    }
    for (&(si, x, y, ent), v) in run.cells.iter() {
        if si < run.labels.len() {
            let e = agg.cells.entry((run.labels[si].clone(), x, y, ent)).or_insert([0.0; 4]);
            for j in 0..3 {
                e[j] += v[j];
            }
        }
    }
}
fn rf_print() {
    if !rf_on() {
        return;
    }
    let g = RF_AGG.lock().unwrap();
    let Some(agg) = g.as_ref() else { return };
    if agg.runs == 0 {
        return;
    }
    let r = agg.runs as f64;
    let mut rows: Vec<(&String, &RfStretch)> = agg.st.iter().collect();
    rows.sort_by(|a, b| (a.1.t_end / a.1.n).partial_cmp(&(b.1.t_end / b.1.n)).unwrap());
    let items = [("hay", item_id("hay")), ("wood", item_id("wood")), ("carrot", item_id("carrot")), ("power", item_id("power")), ("weird", item_id("weird_substance"))];
    println!("\nRES_FLOW: main-drone resource flow by unlock stretch (mean over {} runs; stretch named by the unlock that ends it)", agg.runs);
    println!("  A. time & actions: took, act = action s (mv/hv/pl/wa/oth), trn = transit moves (no action at the destination), per item: units / attributed act-s");
    println!("    {:<14} {:>4} {:>7} {:>6} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5} | {:>15} {:>15} {:>15} {:>13} {:>13}", "stretch", "n", "end", "took", "act", "mv", "hv", "pl", "wa", "trn", "hay u/s", "wood u/s", "carrot u/s", "power u/s", "weird u/s");
    for (lab, s) in &rows {
        let n = s.n;
        let oth = s.act_s[3] + s.act_s[5] + s.act_s[6] + s.act_s[7] + s.act_s[8] + s.act_s[9];
        let _ = oth;
        let act: f64 = s.act_s.iter().sum::<f64>() / n;
        let mut line = format!("    {:<14} {:>4} {:>7.1} {:>6.1} {:>5.1} {:>5.1} {:>5.1} {:>5.1} {:>5.1} {:>5.1} |", lab, n, s.t_end / n, (s.t_end - s.t_start) / n, act, s.act_s[0] / n, s.act_s[1] / n, s.act_s[2] / n, s.act_s[4] / n, s.transit_s / n);
        for (nm, i) in items.iter() {
            let w = if *nm == "power" || *nm == "weird" { 13 } else { 15 };
            let txt = format!("{:.0}/{:.1}", s.prod[*i] / n, s.attr_s[*i] / n);
            line += &format!(" {:>w$}", txt, w = w);
        }
        println!("{}", line);
    }
    println!("  B. at the buy: per cost item mean slack s (how long the stock had covered it) and % of runs it was the last item; stock at the buy");
    for (lab, s) in &rows {
        let n = s.n;
        let mut line = format!("    {:<14}", lab);
        for i in 0..RF_NI {
            if s.slack_n[i] > 0.0 {
                line += &format!(" {}: slack {:.1}s last {:.0}%;", ITEM_NAMES[i], s.slack[i] / s.slack_n[i], 100.0 * s.last[i] / n);
            }
        }
        line += "  stock";
        for (nm, i) in items.iter() {
            line += &format!(" {}={:.0}", nm, s.stock_end[*i] / n);
        }
        println!("{}", line);
    }
    println!("  C. FIFO fate of units produced in the stretch (main drone): % spent as seed in-stretch / by the buy ending it / next stretch / +2 / +3..5 / +6.. or after MF1 / never;");
    println!("     idle = mean s from harvest to spend; late_s = attributed action s of units spent >= 2 stretches later or never (per run)");
    for (lab, s) in &rows {
        let n = s.n;
        for (nm, i) in items.iter() {
            let tot: f64 = s.cons_u[*i].iter().sum();
            if tot < 1.0 * n || s.attr_s[*i] < 0.05 * n {
                continue;
            }
            let p: Vec<String> = (0..RF_NB).map(|b| format!("{:>3.0}", 100.0 * s.cons_u[*i][b] / tot)).collect();
            let late = s.cons_s[*i][3] + s.cons_s[*i][4] + s.cons_s[*i][5] + s.cons_s[*i][6];
            let spent: f64 = tot - s.cons_u[*i][6];
            println!("    {:<14} {:<7} u {:>6.0} act {:>5.1}s  s/100u {:>5.2}  fate% {}  idle {:>6.1}s  late_s {:>5.2}", lab, nm, tot / n, s.attr_s[*i] / n, 100.0 * s.attr_s[*i] / s.prod[*i].max(1e-9), p.join(" "), s.idle[*i] / spent.max(1e-9), late / n);
        }
    }
    println!("  D. top producing cells per stretch (harvests/run, units/run, attributed s/run, s per unit)");
    let mut cr: Vec<(&(String, i32, i32, &'static str), &[f64; 4])> = agg.cells.iter().collect();
    let order: HashMap<&String, f64> = rows.iter().map(|(l, s)| (*l, s.t_end / s.n)).collect();
    cr.sort_by(|a, b| {
        let oa = order.get(&a.0 .0).copied().unwrap_or(0.0);
        let ob = order.get(&b.0 .0).copied().unwrap_or(0.0);
        oa.partial_cmp(&ob).unwrap().then(b.1[2].partial_cmp(&a.1[2]).unwrap())
    });
    let lim: usize = std::env::var("RES_FLOW_CELLS").ok().and_then(|v| v.parse().ok()).unwrap_or(8);
    let mut cnt: HashMap<&String, usize> = HashMap::new();
    for (k, v) in cr {
        let c = cnt.entry(&k.0).or_insert(0);
        *c += 1;
        if *c > lim || v[0] / r < 0.5 {
            continue;
        }
        println!("    {:<14} ({},{}) {:<10} harv {:>6.1} units {:>7.1} act {:>6.2}s  s/u {:>6.3}", k.0, k.1, k.2, k.3, v[0] / r, v[1] / r, v[2] / r, v[2] / v[1].max(1e-9));
    }
}

// TRANSIT=1: per (stretch, move line, destination class) transit moves for ALL drones, whole run.
// A move is transit when the drone's next action is another move (no harvest/plant/water/... at the
// cell it moved onto). Class at arrival: U = growable crop not yet harvestable, R = harvestable crop
// skipped, N = empty/other. Zero overhead when unset.
static TR_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[inline(always)]
fn tr_on() -> bool {
    TR_ON.load(std::sync::atomic::Ordering::Relaxed)
}
#[derive(Default)]
struct TrRun {
    si: usize,
    labels: Vec<String>,
    tb: Vec<f64>,
    pend: HashMap<usize, (u32, f64, (i32, i32), u8, &'static str, usize)>,
    ent: HashMap<(usize, u32, u8, &'static str), [f64; 4]>,
    act: HashMap<usize, [f64; 4]>,
}
thread_local! {
    static TR_RUN: RefCell<TrRun> = RefCell::new(TrRun::default());
}
#[derive(Default)]
struct TrAgg {
    runs: u64,
    ent: HashMap<(String, u32, u8, &'static str), [f64; 4]>,
    act: HashMap<String, [f64; 6]>,
}
static TR_AGG: std::sync::Mutex<Option<TrAgg>> = std::sync::Mutex::new(None);
fn tr_action(di: usize, is_move: bool, line: u32, pos: (i32, i32), secs: f64, cls: u8, ent: &'static str) {
    TR_RUN.with(|r| {
        let mut r = r.borrow_mut();
        let si = r.si;
        let main = di == 0;
        if let Some((ln, s, p, c, en, psi)) = r.pend.remove(&di) {
            if is_move || p != pos {
                let e = r.ent.entry((psi, ln, c, en)).or_insert([0.0; 4]);
                if main {
                    e[0] += 1.0;
                    e[1] += s;
                }
                e[2] += 1.0;
                e[3] += s;
                let a = r.act.entry(psi).or_insert([0.0; 4]);
                if main {
                    a[1] += s;
                }
                a[3] += s;
            }
        }
        {
            let a = r.act.entry(si).or_insert([0.0; 4]);
            if main {
                a[0] += secs;
            }
            a[2] += secs;
        }
        if is_move {
            r.pend.insert(di, (line, secs, pos, cls, ent, si));
        }
    });
}
fn tr_boundary(label: String, t: f64) {
    TR_RUN.with(|r| {
        let mut r = r.borrow_mut();
        r.labels.push(label);
        r.tb.push(t);
        r.si += 1;
    });
}
fn tr_harvest_run() {
    if !tr_on() {
        return;
    }
    let run = TR_RUN.with(|r| std::mem::take(&mut *r.borrow_mut()));
    let lab = |i: usize| -> String { if i < run.labels.len() { run.labels[i].clone() } else { "end".to_string() } };
    let mut g = TR_AGG.lock().unwrap();
    let Some(agg) = g.as_mut() else { return };
    agg.runs += 1;
    for (&(si, ln, c, en), v) in run.ent.iter() {
        let e = agg.ent.entry((lab(si), ln, c, en)).or_insert([0.0; 4]);
        for j in 0..4 {
            e[j] += v[j];
        }
    }
    for i in 0..=run.labels.len() {
        let e = agg.act.entry(lab(i)).or_insert([0.0; 6]);
        if let Some(v) = run.act.get(&i) {
            for j in 0..4 {
                e[j] += v[j];
            }
        }
        if i < run.tb.len() {
            let t0 = if i == 0 { 0.0 } else { run.tb[i - 1] };
            e[4] += run.tb[i] - t0;
            e[5] += run.tb[i];
        }
    }
}
fn tr_print() {
    if !tr_on() {
        return;
    }
    let g = TR_AGG.lock().unwrap();
    let Some(agg) = g.as_ref() else { return };
    if agg.runs == 0 {
        return;
    }
    let r = agg.runs as f64;
    let mut rows: Vec<(&String, &[f64; 6])> = agg.act.iter().collect();
    rows.sort_by(|a, b| a.1[5].partial_cmp(&b.1[5]).unwrap());
    let minsec: f64 = std::env::var("TRANSIT_MIN").ok().and_then(|v| v.parse().ok()).unwrap_or(0.15);
    println!("\nTRANSIT (mean per run over {} runs): stretch named by the unlock that ends it; U unripe-crop, R ripe-skipped, N empty/other", agg.runs);
    println!("  {:<16} {:>7} {:>6} {:>7} {:>7} {:>8} {:>8}", "stretch", "end", "took", "mainAct", "mainTrn", "allAct", "allTrn");
    for (lab, v) in &rows {
        println!("  {:<16} {:>7.1} {:>6.1} {:>7.2} {:>7.2} {:>8.2} {:>8.2}", lab, v[5] / r, v[4] / r, v[0] / r, v[1] / r, v[2] / r, v[3] / r);
    }
    let order: HashMap<&String, f64> = rows.iter().map(|(l, v)| (*l, v[5])).collect();
    let mut er: Vec<(&(String, u32, u8, &'static str), &[f64; 4])> = agg.ent.iter().collect();
    er.sort_by(|a, b| {
        let oa = order.get(&a.0 .0).copied().unwrap_or(f64::MAX);
        let ob = order.get(&b.0 .0).copied().unwrap_or(f64::MAX);
        oa.partial_cmp(&ob).unwrap().then(b.1[3].partial_cmp(&a.1[3]).unwrap())
    });
    println!("  per (stretch, move line, class, entity) with all-drone transit >= {}s/run:", minsec);
    println!("  {:<16} {:>6} {:>2} {:<10} {:>7} {:>7} {:>7} {:>7}", "stretch", "line", "c", "entity", "mainN", "main_s", "allN", "all_s");
    for (k, v) in er {
        if v[3] / r < minsec {
            continue;
        }
        let c = match k.2 { 0 => "U", 1 => "R", _ => "N" };
        println!("  {:<16} {:>6} {:>2} {:<10} {:>7.1} {:>7.2} {:>7.1} {:>7.2}", k.0, k.1, c, k.3, v[0] / r, v[1] / r, v[2] / r, v[3] / r);
    }
}

struct CovRec {
    file: String,
    /// source line of each op (0: none)
    lines: Vec<u32>,
    counts: Vec<Cell<u64>>,
    /// COV_DUMP=<line>: each op, as text
    ops_dbg: Vec<String>,
    /// for a function's code: (name, def line)
    func: Option<(String, u32)>,
}

thread_local! {
    static COV_RECS: RefCell<Vec<Rc<CovRec>>> = RefCell::new(Vec::new());
}

#[derive(Default)]
struct CovAgg {
    runs: u64,
    /// (file, line) -> (total op-max count, runs hit)
    lines: HashMap<(String, u32), (u64, u64)>,
    /// (file, def line) -> (name, calls, runs called)
    funcs: HashMap<(String, u32), (String, u64, u64)>,
    /// (file, line) -> AST nodes starting on that line
    nodes: HashMap<(String, u32), u64>,
    /// (file, def line) -> (name, first line, last line, subtree nodes)
    fdefs: HashMap<(String, u32), (String, u32, u32, u64)>,
    path: String,
}

static COV_AGG: std::sync::Mutex<Option<CovAgg>> = std::sync::Mutex::new(None);

fn op_node(op: &Op) -> Option<*const Node> {
    use Op::*;
    match *op {
        Eb(n, _) | SetNode(n) | Load(n, _) | Lit(n, _, _) | CallFunc(n) | LoadCallee(n, _, _) | StoreAssign(n, _) | BinF(n, _) | CmpF(n, _) | IndexF(n, _)
        | IndexStoreF(n, _) | IndexSS(n) | CmpJF(n, _) | CallA(n, _) | Unary(n) | AndOr(n, _, _) | DotMod(n, _) | DotModFinish(n) | Bin(n) | Cmp(n) | MkDict(n)
        | MkSet(n) | WaitPre(n, _) | ForInit(n) | EbJump(n, _, _) | PassMark(n) | StoreName(n, _) | StoreAttr(n, _) | IndexTarget(n) | IfLit(n, _, _) | YpE(n, _)
        | MkConstList(n, _, _) | StoreIdxF(n, _, _) | Unpack(n) | FailAt(n, _) | Def(n, _) | Pass(n, _) | BrkCont(n, _, _) | RetB(n) | ImportStart(n, _)
        | ImportLoad(n, _) | ImportBind(n, _) | ArgCheck(n) | Defaults(n, _) | BindParams(n) => Some(n),
        _ => None,
    }
}

fn cov_make(node: &Rc<Node>, ops: &[Op], calls: &[CallSite], fused: &[(Opnd, Opnd)]) -> Option<Rc<CovRec>> {
    if !cov_on() {
        return None;
    }
    let line = |p: *const Node| {
        let n = node_ref(p);
        n.file.line_of(n.word_start) as u32
    };
    // Only ops that name a node count toward a line: a node-less op (a jump, a pop, the loop
    // step) can be the target of a jump from elsewhere, so it is not tied to the line before it.
    let mut lines = Vec::with_capacity(ops.len());
    for op in ops {
        let mut last = 0u32;
        let n = match op {
            Op::CallF(k) => calls.get(*k as usize).map(|c| c.cn),
            // a fused store: its value operand (the StoreAssign after it is only a fallback)
            Op::StoreF(k) => match fused.get(*k as usize).map(|f| f.0) {
                Some(Opnd::Load(n, _)) | Some(Opnd::Lit(n, _, _)) => Some(n),
                _ => None,
            },
            _ => op_node(op),
        };
        if let Some(p) = n {
            if !p.is_null() && !(matches!(node_ref(p).kind, NK::Seq) && node_ref(p).word_end == 0) {
                last = line(p);
            }
        }
        lines.push(last);
    }
    let func = match &node.kind {
        NK::Function { name, .. } => Some((name.to_string(), node.file.line_of(node.word_start) as u32)),
        _ => None,
    };
    let ops_dbg = if std::env::var("COV_DUMP").is_ok() { ops.iter().map(|o| format!("{:?}", o)).collect() } else { Vec::new() };
    let rec = Rc::new(CovRec { file: node.file.name.clone(), counts: (0..ops.len()).map(|_| Cell::new(0)).collect(), lines, ops_dbg, func });
    COV_RECS.with(|r| r.borrow_mut().push(rec.clone()));
    Some(rec)
}

/// a freshly parsed tree: AST nodes per line and every function's line span
fn cov_tree(tree: &Rc<Node>) {
    if !cov_on() {
        return;
    }
    let file = tree.file.name.clone();
    let mut g = COV_AGG.lock().unwrap();
    let agg = g.get_or_insert_with(CovAgg::default);
    if agg.nodes.keys().any(|k| k.0 == file) {
        return;
    }
    // (Seq nodes carry no position: they count on their parent's line)
    fn walk(n: &Node, file: &str, agg: &mut CovAgg, pl: u32) -> (u32, u32, u64) {
        let l = if matches!(n.kind, NK::Seq) && n.word_start == 0 && n.word_end == 0 { pl } else { n.file.line_of(n.word_start) as u32 };
        *agg.nodes.entry((file.to_string(), l)).or_insert(0) += 1;
        let (mut lo, mut hi, mut cnt) = (l, l, 1u64);
        for s in n.slots.iter() {
            let (a, b, c) = walk(s, file, agg, l);
            lo = lo.min(a);
            hi = hi.max(b);
            cnt += c;
        }
        if let NK::Function { name, .. } = &n.kind {
            agg.fdefs.insert((file.to_string(), l), (name.to_string(), lo, hi, cnt));
        }
        (lo, hi, cnt)
    }
    walk(tree, &file, agg, 1);
}

/// after a run: fold this thread's counts into the totals, reset them, write the TSV
fn cov_harvest(seed: i32, elapsed: f64) {
    if !cov_on() {
        return;
    }
    let recs: Vec<Rc<CovRec>> = COV_RECS.with(|r| {
        let mut r = r.borrow_mut();
        r.retain(|c| Rc::strong_count(c) > 1);
        r.clone()
    });
    if let Ok(dl) = std::env::var("COV_DUMP") {
        let dl: u32 = dl.parse().unwrap_or(0);
        for c in recs.iter() {
            for (i, l) in c.lines.iter().enumerate() {
                if *l + 1 >= dl && *l <= dl + 1 {
                    eprintln!("COVDUMP line {} pc {} count {} {}", l, i, c.counts[i].get(), c.ops_dbg.get(i).map_or("", |x| x.as_str()));
                }
            }
        }
    }
    let mut lines: HashMap<(String, u32), u64> = HashMap::new();
    let mut funcs: Vec<((String, u32), String, u64)> = Vec::new();
    for c in recs.iter() {
        for (i, cnt) in c.counts.iter().enumerate() {
            let l = c.lines[i];
            if l == 0 {
                continue;
            }
            let e = lines.entry((c.file.clone(), l)).or_insert(0);
            *e = (*e).max(cnt.get());
        }
        if let Some((name, l)) = &c.func {
            funcs.push(((c.file.clone(), *l), name.clone(), c.counts.first().map_or(0, |x| x.get())));
        }
        for cnt in c.counts.iter() {
            cnt.set(0);
        }
    }
    let mut g = COV_AGG.lock().unwrap();
    // COV_SEEDS=<path>: one appended line per run: seed, run time, then line:count for every line
    // that ran (count = how often its busiest op ran). cov_time.py relates these to run times.
    if let Ok(sp) = std::env::var("COV_SEEDS") {
        if !sp.is_empty() {
            use std::io::Write;
            let mut ks: Vec<(u32, u64)> = lines.iter().filter(|(_, v)| **v > 0).map(|(k, v)| (k.1, *v)).collect();
            ks.sort();
            let mut row = format!("{}\t{:.3}", seed, elapsed);
            for (l, v) in ks {
                row.push_str(&format!("\t{}:{}", l, v));
            }
            row.push('\n');
            if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&sp) {
                let _ = f.write_all(row.as_bytes());
            }
        }
    }
    let agg = g.get_or_insert_with(CovAgg::default);
    agg.runs += 1;
    for (k, v) in lines {
        let e = agg.lines.entry(k).or_insert((0, 0));
        e.0 += v;
        if v > 0 {
            e.1 += 1;
        }
    }
    for (k, name, calls) in funcs {
        let e = agg.funcs.entry(k).or_insert((name, 0, 0));
        e.1 += calls;
        if calls > 0 {
            e.2 += 1;
        }
    }
    if agg.path.is_empty() {
        return;
    }
    let mut out = String::new();
    out.push_str(&format!("#runs\t{}\n", agg.runs));
    let mut keys: Vec<&(String, u32)> = agg.nodes.keys().collect();
    keys.sort();
    for k in keys {
        let (cnt, hit) = match agg.lines.get(k) {
            Some(v) => (v.0 as i64, v.1 as i64),
            None => (-1, 0),
        };
        out.push_str(&format!("L\t{}\t{}\t{}\t{}\t{}\n", k.0, k.1, agg.nodes[k], cnt, hit));
    }
    let mut fk: Vec<&(String, u32)> = agg.fdefs.keys().collect();
    fk.sort();
    for k in fk {
        let d = &agg.fdefs[k];
        let (calls, hit) = agg.funcs.get(k).map_or((0, 0), |f| (f.1, f.2));
        out.push_str(&format!("F\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n", k.0, k.1, d.0, d.1, d.2, d.3, calls, hit));
    }
    let _ = std::fs::write(&agg.path, out);
}

/// error message ids used by Fail / FailAt
const FAIL_MSGS: &[&str] = &[
    "error_no_loop_to_break",
    "error_no_loop_to_continue",
    "error_assign_type_mismatch",
    "error_invalid_const2",
    "a function body cannot be executed without a call",
];

/// see Op::CallF
#[derive(Clone, Copy)]
struct CallSite {
    /// LoadCallee's operands
    vn: *const Node,
    cn: *const Node,
    d: u32,
    /// the arguments, as their Load / Lit would evaluate them
    args: [Opnd; 2],
    argc: u32,
    /// where the call's TakeRv is
    take_rv: u32,
}

struct Compiler {
    ops: Vec<Op>,
    fused: Vec<(Opnd, Opnd)>,
    calls: Vec<CallSite>,
    consts: Vec<V>,
    strs: Vec<Rc<str>>,
    /// innermost loop last: (break target fixups, continue target fixups)
    loops: Vec<(Vec<usize>, Vec<usize>)>,
    /// an Eb not yet emitted: dropped if the next instruction does its own Eb (see emit)
    pending_eb: Option<(*const Node, u32)>,
}

impl Compiler {
    fn here(&mut self) -> u32 {
        self.flush_eb();
        self.ops.len() as u32
    }
    fn flush_eb(&mut self) {
        if let Some((n, d)) = self.pending_eb.take() {
            self.ops.push(Op::Eb(n, d));
        }
    }
    fn eb(&mut self, n: *const Node, d: u32) {
        if let Some((pn, pd)) = self.pending_eb.take() {
            if pd >= 1000 {
                self.ops.push(Op::Eb(pn, pd));
            }
        }
        self.pending_eb = Some((n, d));
    }
    /// An Eb right before an instruction that starts with its own Eb (a child node's) is dropped:
    /// the child at once overwrites the error location, and its depth check (one deeper) fails
    /// whenever the parent's would, short of the 1100 limit the scripts come nowhere near.
    fn emit(&mut self, op: Op) -> usize {
        if let Some((n, d)) = self.pending_eb.take() {
            let starts_with_eb = matches!(op, Op::Load(..) | Op::Lit(..) | Op::Eb(..) | Op::Def(..) | Op::Pass(..) | Op::BrkCont(..) | Op::ImportStart(..) | Op::LoadCallee(..));
            // (BinF / CmpF with a name or literal on the left are pushed through emit too)
            let starts_with_eb = starts_with_eb
                || matches!(op, Op::BinF(_, k) | Op::CmpF(_, k) | Op::IndexF(_, k) | Op::IndexStoreF(_, k) | Op::CmpJF(_, k) | Op::StoreF(k) if !matches!(self.fused[k as usize].0, Opnd::Stack));
            if !(starts_with_eb && d < 1000) {
                self.ops.push(Op::Eb(n, d));
            }
        }
        self.ops.push(op);
        self.ops.len() - 1
    }
    fn patch(&mut self, at: usize, target: u32) {
        match &mut self.ops[at] {
            Op::Jump(t) | Op::JumpIfFalse(t) | Op::ForNext(t) | Op::AndOr(_, _, t) | Op::DotMod(_, t) | Op::BrkCont(_, _, t) | Op::CondJumpF(_, t) => *t = target,
            Op::LoopCond(_, t, _) => *t = target,
            _ => panic!("patch of a non-jump"),
        }
    }
    /// a condition that ends in CmpF: let the CmpF also do the jump that follows
    fn fuse_cmp(&mut self) {
        if self.pending_eb.is_none() {
            if let Some(Op::CmpF(n, k)) = self.ops.last().copied() {
                *self.ops.last_mut().unwrap() = Op::CmpJF(n, k);
            }
        }
    }
    /// a name or a literal operand, compiled into the fused instruction instead of its own
    fn operand(&mut self, node: &Rc<Node>, depth: u32) -> Opnd {
        match &node.kind {
            NK::Value(_) => Opnd::Load(Rc::as_ptr(node), depth),
            NK::Literal(v) => {
                self.consts.push(v.clone());
                Opnd::Lit(Rc::as_ptr(node), depth, (self.consts.len() - 1) as u32)
            }
            _ => unreachable!(),
        }
    }
    /// Bin / Cmp of slots a and b: fused when b is a name or literal
    fn binop(&mut self, np: *const Node, a: &Rc<Node>, b: &Rc<Node>, depth: u32, cmp: bool) {
        let simple = |n: &Rc<Node>| matches!(&n.kind, NK::Value(_) | NK::Literal(_));
        if !simple(b) {
            self.expr(a, depth + 1);
            self.expr(b, depth + 1);
            self.emit(if cmp { Op::Cmp(np) } else { Op::Bin(np) });
            return;
        }
        let left = if simple(a) {
            self.operand(a, depth + 1)
        } else {
            self.expr(a, depth + 1);
            Opnd::Stack
        };
        let right = self.operand(b, depth + 1);
        self.fused.push((left, right));
        let k = (self.fused.len() - 1) as u32;
        let op = if cmp { Op::CmpF(np, k) } else { Op::BinF(np, k) };
        if matches!(left, Opnd::Stack) {
            // after the left operand's code: no Eb of the parent can be pending here
            self.flush_eb();
            self.ops.push(op);
        } else {
            // starts with the left operand's Eb, so a pending parent Eb is dropped
            self.emit(op);
        }
    }
    fn s(&mut self, v: &Rc<str>) -> u32 {
        self.strs.push(v.clone());
        (self.strs.len() - 1) as u32
    }

    /// statements: leave nothing on the stack
    fn block(&mut self, node: &Rc<Node>, depth: u32) {
        if let NK::Seq = &node.kind {
            for slot in node.slots.iter() {
                self.stmt(slot, depth + 1);
            }
        } else {
            self.stmt(node, depth);
        }
    }

    fn stmt(&mut self, node: &Rc<Node>, depth: u32) {
        let np = Rc::as_ptr(node);
        match &node.kind {
            NK::Seq => {
                for slot in node.slots.iter() {
                    self.stmt(slot, depth + 1);
                }
            }
            NK::Branch(looping) => self.branch(node, *looping, depth),
            NK::For => {
                self.eb(np, depth);
                self.expr(&node.slots[0], depth + 1);
                self.emit(Op::ForInit(np));
                let next = self.here();
                let fnext = self.emit(Op::ForNext(0));
                self.target(&node.slots[2], depth);
                self.loops.push((Vec::new(), Vec::new()));
                self.block(&node.slots[1], depth + 1);
                let (brks, conts) = self.loops.pop().unwrap();
                let tail = self.here();
                for c in conts {
                    self.patch(c, tail);
                }
                self.eb(np, depth);
                let (en, ed) = self.pending_eb.take().unwrap();
                if ed < 1000 {
                    self.ops.push(Op::EbJump(en, ed, next as u32));
                } else {
                    self.ops.push(Op::Eb(en, ed));
                    self.ops.push(Op::Jump(next as u32));
                }
                let brk = self.here();
                for b in brks {
                    self.patch(b, brk);
                }
                self.emit(Op::IterPop);
                let end = self.here();
                self.patch(fnext, end);
            }
            NK::Assignment(op) => {
                self.eb(np, depth);
                self.expr(&node.slots[1], depth + 1);
                if let NK::Value(_) = &node.slots[0].kind {
                    if self.pending_eb.is_none() {
                        match self.ops.last().copied() {
                            Some(Op::IndexF(n, k)) => *self.ops.last_mut().unwrap() = Op::IndexStoreF(n, k),
                            Some(Op::Load(n, d)) => {
                                self.fused.push((Opnd::Load(n, d), Opnd::Stack));
                                *self.ops.last_mut().unwrap() = Op::StoreF((self.fused.len() - 1) as u32);
                            }
                            Some(Op::Lit(n, d, k)) => {
                                self.fused.push((Opnd::Lit(n, d, k), Opnd::Stack));
                                *self.ops.last_mut().unwrap() = Op::StoreF((self.fused.len() - 1) as u32);
                            }
                            _ => {}
                        }
                    }
                    self.emit(Op::StoreAssign(np, Rc::as_ptr(&node.slots[0])));
                } else {
                    self.emit(Op::SetNode(np));
                    let k = self.s(op);
                    self.assign(&node.slots[0], depth, k);
                }
            }
            NK::Def(..) => {
                self.emit(Op::Def(np, depth));
            }
            NK::Return => {
                self.eb(np, depth);
                if !node.slots.is_empty() {
                    self.expr(&node.slots[0], depth + 1);
                } else {
                    self.emit(Op::PushNone);
                }
                self.emit(Op::RetA);
                self.emit(Op::RetB(np));
            }
            NK::Pass => {
                self.emit(Op::Pass(np, depth));
            }
            NK::Break | NK::Continue => {
                let is_break = matches!(&node.kind, NK::Break);
                if self.loops.is_empty() {
                    // no loop around it: Eb and check_inc(0) as usual, then the game's error
                    let at = self.emit(Op::BrkCont(np, depth, 0));
                    let t = self.here();
                    self.patch(at, t);
                    self.emit(Op::Fail(if is_break { 0 } else { 1 }));
                } else {
                    let at = self.emit(Op::BrkCont(np, depth, 0));
                    let l = self.loops.last_mut().unwrap();
                    if is_break {
                        l.0.push(at);
                    } else {
                        l.1.push(at);
                    }
                }
            }
            NK::Global => {
                self.eb(np, depth);
                self.emit(Op::Yp);
            }
            NK::Import { module_names, .. } => {
                self.emit(Op::ImportStart(np, depth));
                for i in 0..module_names.len() {
                    self.emit(Op::ImportLoad(np, i as u32));
                    self.emit(Op::ImportBind(np, i as u32));
                }
            }
            NK::Function { .. } => {
                self.emit(Op::Fail(4));
            }
            _ => {
                self.expr(node, depth);
                self.emit(Op::Pop);
            }
        }
    }

    fn branch(&mut self, node: &Rc<Node>, looping: bool, depth: u32) {
        let np = Rc::as_ptr(node);
        self.eb(np, depth);
        let wait_name = if looping { busy_wait_name(node) } else { None };
        let items_spin = looping && wait_name.is_none() && is_items_spin(node);
        let lit = is_literal_node(&node.slots[0]);
        let lit_k = lit.map(|v| {
            self.consts.push(v);
            (self.consts.len() - 1) as u32
        });
        // first pass
        let mut jf_first = Vec::new();
        match lit_k {
            Some(k) => {
                let (en, ed) = self.pending_eb.take().unwrap_or((std::ptr::null(), 0));
                self.ops.push(Op::IfLit(en, ed, k));
                jf_first.push(self.emit(Op::JumpIfFalse(0)));
            }
            None => {
                self.expr(&node.slots[0], depth + 1);
                self.fuse_cmp();
                jf_first.push(self.emit(Op::CondJumpF(items_spin, 0)));
                jf_first.push(self.emit(Op::JumpIfFalse(0)));
            }
        }
        let body = self.here();
        if looping {
            self.loops.push((Vec::new(), Vec::new()));
        }
        self.block(&node.slots[1], depth + 1);
        let mut jf_later = None;
        let mut to_end = Vec::new();
        if looping {
            let (brks, conts) = self.loops.pop().unwrap();
            let tail = self.here();
            for c in conts {
                self.patch(c, tail);
            }
            self.eb(np, depth);
            let (en, ed) = self.pending_eb.take().unwrap();
            self.ops.push(Op::YpE(en, ed));
            // later passes
            if wait_name.is_some() || items_spin {
                if lit_k.is_none() {
                    self.emit(Op::WaitPre(np, items_spin));
                }
            } else {
                self.emit(Op::PassMark(np));
            }
            match lit_k {
                Some(k) => {
                    self.emit(Op::CondLit(k));
                    jf_later = Some(self.emit(Op::JumpIfFalse(0)));
                    self.emit(Op::Jump(body));
                }
                None => {
                    self.expr(&node.slots[0], depth + 1);
                    self.fuse_cmp();
                    jf_later = Some(self.emit(Op::LoopCond(items_spin, 0, body)));
                }
            }
            to_end = brks;
        } else if node.slots.len() > 2 {
            to_end.push(self.emit(Op::Jump(0)));
        }
        let else_at = self.here();
        for j in jf_first {
            self.patch(j, else_at);
        }
        if let Some(j) = jf_later {
            self.patch(j, else_at);
        }
        if node.slots.len() > 2 {
            self.block(&node.slots[2], depth + 1);
        }
        let end = self.here();
        for j in to_end {
            self.patch(j, end);
        }
    }

    /// an assignment target; the value to store is on the stack
    fn target(&mut self, lhs: &Rc<Node>, depth: u32) {
        let k = {
            let eq: Rc<str> = Rc::from("=");
            self.s(&eq)
        };
        self.assign(lhs, depth, k);
    }

    fn assign(&mut self, lhs: &Rc<Node>, depth: u32, op: u32) {
        let lp = Rc::as_ptr(lhs);
        match &lhs.kind {
            NK::Value(_) => {
                self.emit(Op::StoreName(lp, op));
            }
            NK::Binary(bop, _, _) => {
                self.expr(&lhs.slots[0], depth + 1);
                if bop.as_ref() == "." {
                    self.emit(Op::StoreAttr(lp, op));
                } else if bop.as_ref() == "[]" {
                    self.emit(Op::IndexTarget(lp));
                    let ix = &lhs.slots[1];
                    if matches!(ix.kind, NK::Seq) && ix.slots.len() == 1 {
                        self.expr(&ix.slots[0], depth + 2);
                        let simple = |o: Op| match o {
                            Op::Load(n, d) => Some(Opnd::Load(n, d)),
                            Op::Lit(n, d, k) => Some(Opnd::Lit(n, d, k)),
                            _ => None,
                        };
                        let m = self.ops.len();
                        let fused = if self.pending_eb.is_none() && m >= 5 {
                            match (simple(self.ops[m - 5]), self.ops[m - 4], simple(self.ops[m - 3]), self.ops[m - 2], simple(self.ops[m - 1])) {
                                (Some(y), Op::SetNode(an), Some(x), Op::IndexTarget(tn), Some(i))
                                    if tn == lp && matches!(node_ref(an).kind, NK::Assignment(_)) && Rc::as_ptr(&node_ref(an).slots[0]) == lp =>
                                {
                                    Some((an, y, x, i))
                                }
                                _ => None,
                            }
                        } else {
                            None
                        };
                        match fused {
                            Some((an, y, x, i)) => {
                                self.ops.truncate(m - 5);
                                self.fused.push((y, x));
                                self.fused.push((i, Opnd::Stack));
                                let k = (self.fused.len() - 2) as u32;
                                self.ops.push(Op::StoreIdxF(an, k, op));
                            }
                            None => {
                                self.emit(Op::StoreIndex1(op));
                            }
                        }
                    } else {
                        self.expr(ix, depth + 1);
                        self.emit(Op::StoreIndex(op));
                    }
                } else {
                    self.emit(Op::FailAt(lp, 2));
                }
            }
            NK::List | NK::Tuple => {
                self.emit(Op::Unpack(lp));
                for el in lhs.slots[0].slots.iter() {
                    self.assign(el, depth, op);
                }
            }
            NK::Bracket => self.assign(&lhs.slots[0], depth, op),
            _ => {
                self.emit(Op::Fail(2));
            }
        }
    }

    /// expressions: leave exactly one value on the stack
    fn expr(&mut self, node: &Rc<Node>, depth: u32) {
        let np = Rc::as_ptr(node);
        match &node.kind {
            NK::Seq => {
                for slot in node.slots.iter() {
                    self.expr(slot, depth + 1);
                }
                self.emit(Op::MakeSeq(node.slots.len() as u32));
            }
            NK::Value(_) => {
                self.emit(Op::Load(np, depth));
            }
            NK::Literal(v) => {
                self.consts.push(v.clone());
                let k = (self.consts.len() - 1) as u32;
                self.emit(Op::Lit(np, depth, k));
            }
            NK::Bracket => self.expr(&node.slots[0], depth + 1),
            NK::Call => {
                self.eb(np, depth);
                let mut load_callee = None;
                if let NK::Value(_) = &node.slots[0].kind {
                    load_callee = Some(self.emit(Op::LoadCallee(Rc::as_ptr(&node.slots[0]), np, depth + 1)));
                } else {
                    self.expr(&node.slots[0], depth + 1);
                    self.emit(Op::CallFunc(np));
                }
                let args = &node.slots[1];
                if let NK::Seq = &args.kind {
                    for slot in args.slots.iter() {
                        self.expr(slot, depth + 2);
                    }
                    self.emit(Op::CallA(np, args.slots.len() as u32));
                } else {
                    self.expr(args, depth + 1);
                    self.emit(Op::CallA(np, u32::MAX));
                }
                self.emit(Op::CallB);
                self.emit(Op::CallC);
                let take_rv = self.emit(Op::TakeRv);
                // LoadCallee, then up to two Load / Lit, then CallA: a CallF site
                if let (Some(at), NK::Seq) = (load_callee, &args.kind) {
                    let argc = args.slots.len();
                    if argc <= 2 && take_rv == at + argc + 4 {
                        let mut a = [Opnd::Stack; 2];
                        let mut ok = true;
                        for i in 0..argc {
                            a[i] = match self.ops[at + 1 + i] {
                                Op::Load(n, d) => Opnd::Load(n, d),
                                Op::Lit(n, d, k) => Opnd::Lit(n, d, k),
                                _ => {
                                    ok = false;
                                    Opnd::Stack
                                }
                            };
                        }
                        if ok && matches!(self.ops[at + 1 + argc], Op::CallA(..)) {
                            if let Op::LoadCallee(vn, cn, d) = self.ops[at] {
                                self.calls.push(CallSite { vn, cn, d, args: a, argc: argc as u32, take_rv: take_rv as u32 });
                                self.ops[at] = Op::CallF((self.calls.len() - 1) as u32);
                            }
                        }
                    }
                }
            }
            NK::Unary(_) => {
                self.eb(np, depth);
                self.expr(&node.slots[0], depth + 1);
                self.emit(Op::Unary(np));
            }
            NK::Binary(_, _, bop) => {
                self.eb(np, depth);
                let simple = |n: &Rc<Node>| matches!(&n.kind, NK::Value(_) | NK::Literal(_));
                if *bop == BOp::Index && matches!(&node.slots[1].kind, NK::Seq) && node.slots[1].slots.len() == 1 && !simple(&node.slots[1].slots[0]) {
                    // the index list's one element is computed: lhs, then that element, on the stack
                    self.expr(&node.slots[0], depth + 1);
                    self.expr(&node.slots[1].slots[0], depth + 2);
                    self.emit(Op::IndexSS(np));
                    return;
                }
                if *bop == BOp::Index && matches!(&node.slots[1].kind, NK::Seq) && node.slots[1].slots.len() == 1 && simple(&node.slots[1].slots[0]) {
                    let a = &node.slots[0];
                    let left = if simple(a) {
                        self.operand(a, depth + 1)
                    } else {
                        self.expr(a, depth + 1);
                        Opnd::Stack
                    };
                    // the index list is node.slots[1] (depth + 1), its one element one deeper
                    let right = self.operand(&node.slots[1].slots[0], depth + 2);
                    self.fused.push((left, right));
                    let k = (self.fused.len() - 1) as u32;
                    if matches!(left, Opnd::Stack) {
                        self.flush_eb();
                        self.ops.push(Op::IndexF(np, k));
                    } else {
                        self.emit(Op::IndexF(np, k));
                    }
                    return;
                }
                if !matches!(bop, BOp::And | BOp::Or | BOp::Dot) {
                    self.binop(np, &node.slots[0], &node.slots[1], depth, false);
                    return;
                }
                self.expr(&node.slots[0], depth + 1);
                match bop {
                    BOp::And | BOp::Or => {
                        let at = self.emit(Op::AndOr(np, *bop == BOp::And, 0));
                        self.expr(&node.slots[1], depth + 1);
                        self.emit(Op::SetNode(np));
                        self.emit(Op::AndOrRhs);
                        let end = self.here();
                        self.patch(at, end);
                    }
                    BOp::Dot => {
                        let at = self.emit(Op::DotMod(np, 0));
                        self.expr(&node.slots[1], depth + 1);
                        self.emit(Op::Bin(np));
                        let j = self.emit(Op::Jump(0));
                        let fin = self.here();
                        self.patch(at, fin);
                        self.emit(Op::DotModFinish(np));
                        let end = self.here();
                        self.patch(j, end);
                    }
                    _ => {
                        self.expr(&node.slots[1], depth + 1);
                        self.emit(Op::Bin(np));
                    }
                }
            }
            NK::Comparison(..) => {
                self.eb(np, depth);
                if node.slots.len() == 2 {
                    self.binop(np, &node.slots[0], &node.slots[1], depth, true);
                    return;
                }
                for slot in node.slots.iter() {
                    self.expr(slot, depth + 1);
                }
                self.emit(Op::Cmp(np));
            }
            NK::List | NK::Tuple | NK::Dict | NK::Set => {
                self.eb(np, depth);
                self.expr(&node.slots[0], depth + 1);
                if let (NK::List, NK::Seq) = (&node.kind, &node.slots[0].kind) {
                    // [Lit x n, MakeSeq(n)]: one MkConstList
                    let n = node.slots[0].slots.len();
                    let m = self.ops.len();
                    if self.pending_eb.is_none() && m >= n + 1 && matches!(self.ops[m - 1], Op::MakeSeq(c) if c as usize == n) {
                        let mut elems = Vec::with_capacity(n);
                        let mut last: Option<(*const Node, u32)> = None;
                        let mut ok = true;
                        for op in &self.ops[m - 1 - n..m - 1] {
                            match *op {
                                Op::Lit(ln, d, k) if last.map_or(true, |(_, d0)| d0 == d) => {
                                    elems.push(self.consts[k as usize].clone());
                                    last = Some((ln, d));
                                }
                                _ => {
                                    ok = false;
                                    break;
                                }
                            }
                        }
                        if ok {
                            self.ops.truncate(m - 1 - n);
                            self.consts.push(V::Seq(Rc::new(elems)));
                            let k = (self.consts.len() - 1) as u32;
                            let (ln, d) = last.unwrap_or((std::ptr::null(), 0));
                            self.ops.push(Op::MkConstList(ln, d, k));
                            return;
                        }
                    }
                }
                self.emit(match &node.kind {
                    NK::List => Op::MkList,
                    NK::Tuple => Op::MkTuple,
                    NK::Dict => Op::MkDict(np),
                    _ => Op::MkSet(np),
                });
            }
            NK::Function { .. } => {
                self.emit(Op::Fail(4));
                self.emit(Op::PushNone);
            }
            // a statement where a value is wanted: run it, its value is None
            _ => {
                self.stmt(node, depth);
                self.emit(Op::PushNone);
            }
        }
    }
}

thread_local! {
    static CODES: RefCell<FxMap<usize, Rc<Code>>> = RefCell::new(FxMap::default());
}

/// The code of a module (its tree's statements) or of a function (its FunctionNode), compiled once
/// per thread. Trees live for the whole thread (parse_source keeps them), so a node's address names
/// it for good.
fn code_of(node: &Rc<Node>) -> Rc<Code> {
    node.code.get_or_init(|| compile(node)).clone()
}

/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn compile(node: &Rc<Node>) -> Rc<Code> {
    let mut c = Compiler { ops: Vec::new(), fused: Vec::new(), calls: Vec::new(), consts: Vec::new(), strs: Vec::new(), loops: Vec::new(), pending_eb: None };
    match &node.kind {
        NK::Function { .. } => {
            let np = Rc::as_ptr(node);
            c.emit(Op::ArgCheck(np));
            c.eb(np, 0);
            // default values: Defaults jumps to the first one still missing
            let ndef = node.slots.len() - 1;
            let d = c.emit(Op::Defaults(np, 0));
            let first = c.here();
            for i in 0..ndef {
                c.expr(&node.slots[i + 1], 1);
                c.emit(Op::PushArg);
            }
            let _ = (d, first);
            c.emit(Op::BindParams(np));
            c.block(&node.slots[0], 1);
            c.emit(Op::FuncEnd);
        }
        _ => {
            c.block(node, 0);
            c.emit(Op::ModuleEnd);
        }
    }
    c.flush_eb();
    // (the code holds the tree only weakly: the tree holds the code)
    let cov = cov_make(node, &c.ops, &c.calls, &c.fused);
    Rc::new(Code { ops: c.ops, fused: c.fused, consts: c.consts, strs: c.strs, calls: c.calls, root: Rc::downgrade(node), cov })
}

enum FrameKind {
    Main,
    Function,
    SpawnRoot,
    Module { module: Rc<PyModule>, old: ModuleState },
}

struct Frame {
    code: Rc<Code>,
    pc: usize,
    stack_base: usize,
    iter_base: usize,
    depth_off: u32,
    kind: FrameKind,
    args: Vec<V>,
}

struct Vm {
    frames: Vec<Frame>,
    stack: Vec<V>,
    iters: Vec<PyIter>,
    /// a user function call between CallA and CallC
    pending: Option<(Rc<PyFunc>, Vec<V>)>,
}

impl Vm {
    fn main(tree: &Rc<Node>) -> Vm {
        let code = code_of(tree);
        Vm {
            frames: vec![Frame { code, pc: 0, stack_base: 0, iter_base: 0, depth_off: 0, kind: FrameKind::Main, args: Vec::new() }],
            stack: Vec::new(),
            iters: Vec::new(),
            pending: None,
        }
    }
    fn spawned(fnode: &Rc<Node>, args: Vec<V>) -> Vm {
        let code = code_of(fnode);
        Vm {
            frames: vec![Frame { code, pc: 0, stack_base: 0, iter_base: 0, depth_off: 0, kind: FrameKind::SpawnRoot, args }],
            stack: Vec::new(),
            iters: Vec::new(),
            pending: None,
        }
    }
}

// ---------------------------------------------------------------------------------------------
// COMPUTE_FN=name:factor[:any][,name2:factor2[:any]...]: per-function compute what-if. Not in the
// game. While the drone's innermost frame (or, with :any, any frame on its call stack) is the
// function `name`, interpreter ops and 1-tick reads cost `factor` times their ticks (whole ticks,
// the fraction carried); actions keep their 200 ticks. The first matching entry wins. Unset: no
// change at all (cfn_scale stays 1). COMPUTE_FN_MODULE=mod limits it to functions defined in mod.py
// (a renamed copy of the script given next to the original, e.g. with --fork-at, scales only the
// copy, so the run prints the paired ceiling of that window directly).
// ---------------------------------------------------------------------------------------------

// GIVE_AT=[mod@]unlock=level:item=n[,item=n][;...]: not in the game. Right after the script buys
// that unlock level (in the run, not when a run starts from save unlocks), the items are added to
// stock (negative n removes, floored at 0), e.g. GIVE_AT='megafarm=2:power=200' prices power at a
// round boundary. `mod@` limits an entry to the measured script mod.py, and GIVE_MODULE=mod limits
// the entries without one; with renamed copies next to the original, one command prices several
// points against the untouched script (each script runs in its own sim, also the --fork-at base
// part, so the fork unlock itself works too). The pseudo-item `drones=N` sets max_drones() to N
// from that unlock on (e.g. 'cactus=3:drones=32' prices Megafarm 5 without its gold).
// Unset: no change at all.
fn give_parse(script: &str) -> Vec<(String, i32, Vec<(usize, f64)>)> {
    let mut v = Vec::new();
    let g = match std::env::var("GIVE_AT") {
        Ok(g) if !g.is_empty() => g,
        _ => return v,
    };
    let gm = std::env::var("GIVE_MODULE").ok().filter(|m| !m.is_empty());
    for part in g.split(';').filter(|p| !p.is_empty()) {
        let bad = || -> ! {
            eprintln!("GIVE_AT: expected [mod@]unlock=level:item=n[,item=n], got {}", part);
            std::process::exit(2)
        };
        let (m, rest) = match part.split_once('@') {
            Some((m, r)) => (Some(m), r),
            None => (gm.as_deref(), part),
        };
        if m.is_some_and(|m| m != script) {
            continue;
        }
        let (u, its) = rest.split_once(':').unwrap_or_else(|| bad());
        let (un, lv) = u.split_once('=').unwrap_or_else(|| bad());
        let lv: i32 = lv.parse().unwrap_or_else(|_| bad());
        let mut items = Vec::new();
        for it in its.split(',') {
            let (n, x) = it.split_once('=').unwrap_or_else(|| bad());
            let n = n.to_lowercase();
            if n == "drones" {
                // pseudo-item: max_drones() is this from now on (a ceiling for a Megafarm level)
                items.push((usize::MAX, x.parse::<f64>().unwrap_or_else(|_| bad())));
                continue;
            }
            if !ITEM_NAMES.iter().any(|m| *m == n.as_str()) {
                bad();
            }
            items.push((item_id(&n), x.parse::<f64>().unwrap_or_else(|_| bad())));
        }
        v.push((un.to_lowercase(), lv, items));
    }
    v
}

static CFN: std::sync::OnceLock<Vec<(String, f64, bool)>> = std::sync::OnceLock::new();
static CFN_MOD: std::sync::OnceLock<Option<String>> = std::sync::OnceLock::new();
static CFN_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
fn cfn_init() {
    let mut v = Vec::new();
    if let Ok(e) = std::env::var("COMPUTE_FN") {
        for part in e.split(',').filter(|p| !p.is_empty()) {
            let f: Vec<&str> = part.split(':').collect();
            if f.len() < 2 || f.len() > 3 || (f.len() == 3 && f[2] != "any") {
                eprintln!("COMPUTE_FN: expected name:factor[:any], got {}", part);
                std::process::exit(2);
            }
            let x: f64 = f[1].parse().unwrap_or_else(|_| {
                eprintln!("COMPUTE_FN: {} is not a number", f[1]);
                std::process::exit(2)
            });
            v.push((f[0].to_string(), x, f.len() == 3));
        }
    }
    if !v.is_empty() {
        eprintln!("COMPUTE_FN what-if: {:?}", v);
        CFN_ON.store(true, std::sync::atomic::Ordering::Relaxed);
        set_charge_slow();
    }
    let _ = CFN.set(v);
    let _ = CFN_MOD.set(std::env::var("COMPUTE_FN_MODULE").ok().filter(|m| !m.is_empty()));
}
#[inline(always)]
fn cfn_on() -> bool {
    CFN_ON.load(std::sync::atomic::Ordering::Relaxed)
}
fn cfn_name(c: &Code) -> Option<Rc<str>> {
    match c.root.upgrade() {
        Some(n) => match &n.kind {
            NK::Function { name, .. } => match CFN_MOD.get().unwrap() {
                Some(m) if &*n.file.name != m.as_str() => None,
                _ => Some(name.clone()),
            },
            _ => None,
        },
        None => None,
    }
}
/// the factor for the drone's current call stack
fn cfn_update(st: &StRef, vm: &Vm) {
    let mut scale = 1.0;
    let ents = CFN.get().unwrap();
    let inner = vm.frames.last().and_then(|f| cfn_name(&f.code));
    // COMPUTE_FN_MAIN=1: only the main drone (a run_plan frame on its stack)
    static CFN_MAIN: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    if *CFN_MAIN.get_or_init(|| std::env::var("COMPUTE_FN_MAIN").is_ok())
        && !vm.frames.iter().any(|f| cfn_name(&f.code).is_some_and(|n| &*n == "run_plan"))
    {
        stm(st).cfn_scale = 1.0;
        return;
    }
    'e: for (name, x, any) in ents.iter() {
        if *any {
            for f in vm.frames.iter().rev() {
                if let Some(n) = cfn_name(&f.code) {
                    if &*n == name.as_str() {
                        scale = *x;
                        break 'e;
                    }
                }
            }
        } else if let Some(n) = &inner {
            if &**n == name.as_str() {
                scale = *x;
                break 'e;
            }
        }
    }
    stm(st).cfn_scale = scale;
}
// COMPUTE_LINES=start-end:factor[,...]: per-line compute what-if. Not in the game. Interpreter
// ops and 1-tick reads whose current node (the statement or expression the op belongs to, as an
// error message would name it) starts on a line in [start, end] cost `factor` times their ticks;
// node-less ops (jumps, pops, the `for` step) count toward the last node run before them. The first
// matching range wins; it multiplies any COMPUTE_FN factor. COMPUTE_FN_MODULE=mod limits it to
// nodes in mod.py. Unset: no change at all.
static CLN: std::sync::OnceLock<Vec<(usize, usize, f64)>> = std::sync::OnceLock::new();
static CLN_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
fn cln_init() {
    let mut v = Vec::new();
    if let Ok(e) = std::env::var("COMPUTE_LINES") {
        for part in e.split(',').filter(|p| !p.is_empty()) {
            let bad = || -> ! {
                eprintln!("COMPUTE_LINES: expected start-end:factor, got {}", part);
                std::process::exit(2)
            };
            let (r, f) = part.split_once(':').unwrap_or_else(|| bad());
            let (a, b) = r.split_once('-').unwrap_or((r, r));
            let a: usize = a.trim().parse().unwrap_or_else(|_| bad());
            let b: usize = b.trim().parse().unwrap_or_else(|_| bad());
            let f: f64 = f.trim().parse().unwrap_or_else(|_| bad());
            v.push((a, b, f));
        }
    }
    if !v.is_empty() {
        eprintln!("COMPUTE_LINES what-if: {:?}", v);
        CLN_ON.store(true, std::sync::atomic::Ordering::Relaxed);
        set_charge_slow();
    }
    let _ = CLN.set(v);
}
#[inline(always)]
fn cln_on() -> bool {
    CLN_ON.load(std::sync::atomic::Ordering::Relaxed)
}
/// ops * (COMPUTE_FN factor * the current node's COMPUTE_LINES factor), the fraction carried
#[inline(never)]
fn cln_scaled(s: &mut PState, ops: f64) -> f64 {
    let n = s.current_executing_node;
    if n != s.cln_node {
        s.cln_node = n;
        s.cln_f = 1.0;
        if let Some(nd) = unsafe { n.as_ref() } {
            let in_mod = match CFN_MOD.get().unwrap() {
                Some(m) => nd.file.name == m.as_str(),
                None => true,
            };
            if in_mod {
                let l = nd.file.line_of(nd.word_start);
                for (a, b, f) in CLN.get().unwrap().iter() {
                    if l >= *a && l <= *b {
                        s.cln_f = *f;
                        break;
                    }
                }
            }
        }
    }
    let x = s.cfn_scale * s.cln_f;
    if x == 1.0 || ops == 0.0 {
        return ops;
    }
    let t = ops * x + s.cfn_carry;
    let w = t.floor();
    s.cfn_carry = t - w;
    w
}

/// ops * cfn_scale in whole ticks, the fraction carried
#[inline(never)]
fn cfn_scaled(s: &mut PState, ops: f64) -> f64 {
    if ops == 0.0 {
        return 0.0;
    }
    let t = ops * s.cfn_scale + s.cfn_carry;
    let w = t.floor();
    s.cfn_carry = t - w;
    w
}

// ACT_COST=<rule>[,...]: per-function or per-line action-cost ceiling oracle. Not in the game.
// Each rule is `fn:<name[*]>&:<kind>:<factor>` or `lines:<start>-<end>:<kind>:<factor>`, where
// <kind> is move|swap|plant|till|use|harvest|spawn|all, and <factor> scales the 200-tick action
// cost (floored at 1 tick, e.g. 0.005 = 1 tick). First matching rule wins. ACT_COST_MODULE=mod
// restricts it to mod.py for single-command paired ceilings. Unset: zero change.
#[derive(Debug)]
enum AcRule {
    Fn(String, bool, u8, f64),      // (pattern, prefix_wildcard, kind_mask, factor)
    Lines(usize, usize, u8, f64),   // (start, end, kind_mask, factor)
    Idiom(u8, f64),                 // (idiom bit, factor): action classes by game state, see ac_idiom_bit
    FnIdiom(String, bool, u8, f64),
    LinesIdiom(usize, usize, u8, f64),
}
/// ACT_COST idiom classes (`idiom:<name>:<factor>`): reroll (unripe harvest < 0.1 s after planting),
/// zero (unripe harvest >= 0.1 s), upass / rpass / tpass (a move off a cell the drone did not
/// harvest/plant/till/use/swap on since arriving, whose entity is an unripe growable / a ripe
/// growable / anything else), till, pour (use_item water), fert (use_item fertilizer)
fn ac_idiom_bit(n: &str) -> Option<u8> {
    Some(match n {
        "reroll" => 1,
        "zero" => 2,
        "upass" => 3,
        "rpass" => 4,
        "tpass" => 5,
        "till" => 6,
        "pour" => 7,
        "fert" => 8,
        "plant" => 9,
        "rharv" => 10,
        _ => return None,
    })
}
static AC_RULES: std::sync::OnceLock<Vec<AcRule>> = std::sync::OnceLock::new();
static AC_MOD: std::sync::OnceLock<Option<String>> = std::sync::OnceLock::new();
static AC_ON: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
static AC_RMOD: std::sync::OnceLock<Vec<Option<String>>> = std::sync::OnceLock::new();
thread_local! {
    static AC_RMODS: RefCell<Vec<Option<String>>> = RefCell::new(Vec::new());
}
fn ac_kind_mask(k: &str) -> Option<u8> {
    match k {
        "move" => Some(1 << 1),
        "swap" => Some(1 << 2),
        "plant" => Some(1 << 3),
        "till" => Some(1 << 4),
        "use" => Some(1 << 5),
        "harvest" => Some(1 << 6),
        "spawn" => Some(1 << 7),
        "all" => Some(0xfe),
        _ => None,
    }
}
fn ac_init() {
    let mut v = Vec::new();
    if let Ok(e) = std::env::var("ACT_COST") {
        for part0 in e.split(',').filter(|p| !p.is_empty()) {
            let (rmod, part) = match part0.split_once('@') {
                Some((m, r)) => (Some(m.to_string()), r),
                None => (None, part0),
            };
            AC_RMODS.with(|v| v.borrow_mut().push(rmod));
            if part.starts_with("lines:") && part.contains(":idiom:") {
                let f: Vec<&str> = part.split(':').collect();
                let bit = ac_idiom_bit(f[3]).unwrap();
                let fac: f64 = f[4].parse().unwrap();
                let (a, b) = f[1].split_once('-').unwrap_or((f[1], f[1]));
                v.push(AcRule::LinesIdiom(a.parse().unwrap(), b.parse().unwrap(), bit, fac));
                continue;
            }
            if part.starts_with("fn:") && part.contains(":idiom:") {
                let f: Vec<&str> = part.split(':').collect();
                let bit = ac_idiom_bit(f[3]).unwrap();
                let fac: f64 = f[4].parse().unwrap();
                let (pat, wild) = match f[1].strip_suffix('*') { Some(p) => (p.to_string(), true), None => (f[1].to_string(), false) };
                v.push(AcRule::FnIdiom(pat, wild, bit, fac));
                continue;
            }
            if let Some(rest) = part.strip_prefix("idiom:") {
                let (nm, fac) = rest.split_once(':').unwrap_or((rest, "0.005"));
                let bit = ac_idiom_bit(nm).unwrap_or_else(|| {
                    eprintln!("ACT_COST: unknown idiom {}", nm);
                    std::process::exit(2)
                });
                let fac: f64 = fac.parse().unwrap_or(0.005);
                v.push(AcRule::Idiom(bit, fac));
                continue;
            }
            let bad = || -> ! {
                eprintln!("ACT_COST: expected fn:<name[*]>&:<kind>:<factor> or lines:a-b:<kind>:<factor>, got {}", part);
                std::process::exit(2)
            };
            let f: Vec<&str> = part.split(':').collect();
            if f.len() != 4 {
                bad();
            }
            let mask = ac_kind_mask(f[2]).unwrap_or_else(|| bad());
            let fac: f64 = f[3].parse().unwrap_or_else(|_| bad());
            match f[0] {
                "fn" => {
                    let (pat, wild) = match f[1].strip_suffix('*') {
                        Some(p) => (p.to_string(), true),
                        None => (f[1].to_string(), false),
                    };
                    v.push(AcRule::Fn(pat, wild, mask, fac));
                }
                "lines" => {
                    let (a, b) = f[1].split_once('-').unwrap_or((f[1], f[1]));
                    let a: usize = a.trim().parse().unwrap_or_else(|_| bad());
                    let b: usize = b.trim().parse().unwrap_or_else(|_| bad());
                    v.push(AcRule::Lines(a, b, mask, fac));
                }
                _ => bad(),
            }
        }
    }
    if !v.is_empty() {
        eprintln!("ACT_COST what-if: {:?}", v);
        AC_ON.store(true, std::sync::atomic::Ordering::Relaxed);
    }
    let _ = AC_RULES.set(v);
    let _ = AC_RMOD.set(AC_RMODS.with(|m| m.borrow().clone()));
    let _ = AC_MOD.set(std::env::var("ACT_COST_MODULE").ok().filter(|m| !m.is_empty()));
}
#[inline(always)]
fn ac_on() -> bool {
    AC_ON.load(std::sync::atomic::Ordering::Relaxed)
}
#[inline(never)]
fn ac_scaled(s: &PState, act_kind: u8, idiom: u8, ops: f64) -> f64 {
    let nd = match unsafe { s.current_executing_node.as_ref() } {
        Some(n) => n,
        None => return ops,
    };
    if let Some(m) = AC_MOD.get().unwrap() {
        if nd.file.name != m.as_str() {
            return ops;
        }
    }
    let bit = 1u8 << act_kind;
    let line = nd.file.line_of(nd.word_start);
    let mut fname: Option<Rc<str>> = None;
    for sc in s.module_state.call_stack.iter().rev() {
        if let Some(fn_node) = &sc.borrow().function_node {
            if let NK::Function { name, .. } = &fn_node.kind {
                fname = Some(name.clone());
                break;
            }
        }
    }
    let rmods = AC_RMOD.get().unwrap();
    for (ri, rule) in AC_RULES.get().unwrap().iter().enumerate() {
        if let Some(Some(m)) = rmods.get(ri) {
            if nd.file.name != m.as_str() {
                continue;
            }
        }
        match rule {
            AcRule::Idiom(ib, fac) => {
                if idiom != 0 && *ib == idiom {
                    return (ops * fac).round().max(1.0);
                }
            }
            AcRule::LinesIdiom(a, b, ib, fac) => {
                if idiom != 0 && *ib == idiom && line >= *a && line <= *b {
                    return (ops * fac).round().max(1.0);
                }
            }
            AcRule::FnIdiom(pat, wild, ib, fac) => {
                if idiom != 0 && *ib == idiom {
                    if let Some(fnm) = &fname {
                        let ok = if *wild { fnm.starts_with(pat.as_str()) } else { &**fnm == pat.as_str() };
                        if ok {
                            return (ops * fac).round().max(1.0);
                        }
                    }
                }
            }
            AcRule::Fn(pat, wild, mask, fac) => {
                if (mask & bit) != 0 {
                    if let Some(fnm) = &fname {
                        let ok = if *wild { fnm.starts_with(pat.as_str()) } else { &**fnm == pat.as_str() };
                        if ok {
                            return (ops * fac).round().max(1.0);
                        }
                    }
                }
            }
            AcRule::Lines(a, b, mask, fac) => {
                if (mask & bit) != 0 && line >= *a && line <= *b {
                    return (ops * fac).round().max(1.0);
                }
            }
        }
    }
    ops
}

/// check_inc, then a yield point if it asks for one: true when the drone must stop here
#[inline(always)]
fn charge(st: &StRef, ops: f64) -> bool {
    check_inc(st, ops) && yield_stops(st)
}
/// a yield point: true when PerformExecutionStep stops here
#[inline(always)]
fn yield_stops(st: &StRef) -> bool {
    let s = stm(st);
    s.h().resumes += 1;
    !((*s.op()) <= s.h().target_op_count) || s.has_side_effect() || s.h().resumes >= 1000
}

fn node_ref<'a>(p: *const Node) -> &'a Node {
    unsafe { &*p }
}

/// Runs the drone's program until it must stop (see yield_stops) or ends.
/// StoreAssign's work for `name = rhs` / `name op= rhs`: the time it takes (in ops)
#[inline(always)]
fn store_assign(st: &StRef, an: *const Node, ln: *const Node, rhs: V) -> R<f64> {
    stm(st).current_executing_node = an;
    let value = match &node_ref(ln).kind {
        NK::Value(v) => v,
        _ => unreachable!(),
    };
    let op = match &node_ref(an).kind {
        NK::Assignment(op) => op,
        _ => unreachable!(),
    };
    let s = stm(st);
    let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
    let exec_time = if op.as_ref() == "=" {
        // get_value_to_assign for "=": the value itself, no time. scope_set_var sets
        // the first scope up the chain holding the name: the slot the target's
        // lookup cache points at, if still valid.
        let lnode = node_ref(ln);
        let slot = scope_slot_store_cached(scope, name_key(value), lnode.lookup.get());
        if !slot.is_null() {
            let e = unsafe { &mut *slot };
            vdrop(std::mem::replace(&mut e.1, rhs));
            e.2 = false;
        } else {
            scope_set_var(scope, value, rhs, false);
            remember_slot(scope, value, &lnode.lookup);
        }
        0.0
    } else {
        // `x += n` / `x -= n` on numbers: get_value_to_assign's arithmetic (one op),
        // on the slot that scope_evaluate and scope_set_var would both use
        let lnode = node_ref(ln);
        let slot = scope_slot_store_cached(scope, name_key(value), lnode.lookup.get());
        let fast = if slot.is_null() {
            None
        } else {
            match (op.as_ref(), unsafe { &(*slot).1 }, &rhs) {
                ("+=", V::Num(a), V::Num(b)) => Some(a + b),
                ("-=", V::Num(a), V::Num(b)) => Some(a - b),
                _ => None,
            }
        };
        match fast {
            Some(x) => {
                let e = unsafe { &mut *slot };
                vdrop(std::mem::replace(&mut e.1, V::Num(x)));
                e.2 = false;
                1.0
            }
            None => {
                let before = scope_evaluate(scope, value)?.0;
                let (v, exec_time) = get_value_to_assign(Some(&before), &rhs, op)?;
                scope_set_var(scope, value, v, false);
                remember_slot(scope, value, &lnode.lookup);
                exec_time
            }
        }
    };
    Ok(exec_time)
}

fn vm_run(st: &StRef, vm: &mut Vm) {
    {
        let s = stm(st);
        PASS_CUR.with(|c| c.set((s.pass_scope, s as *mut PState)));
    }
    let r = vm_loop(st, vm);
    PASS_CUR.with(|c| c.set((0, std::ptr::null_mut())));
    match r {
        Ok(()) => {}
        Err(c) => {
            // the def lines of the functions on the failing drone's call stack, outermost first,
            // appended to the error message (only built when a run fails)
            let mut stk = String::new();
            for f in &vm.frames {
                if let Some(r) = f.code.root.upgrade() {
                    stk.push_str(&format!(" {}", r.file.line_of(r.word_start)));
                }
            }
            let c = match c {
                Ctrl::Err(e) if !stk.is_empty() => Ctrl::Err(format!("{} [stack: def lines{}]", e, stk)),
                c => c,
            };
            vm.frames.clear();
            program_finished(st, Err(c));
        }
    }
}

macro_rules! cur_scope {
    ($st:expr) => {{
        let s = stm($st);
        match s.module_state.call_stack.last() {
            Some(sc) => sc.clone(),
            None => s.module_state.global_scope.clone(),
        }
    }};
}

fn vm_loop(st: &StRef, vm: &mut Vm) -> Res {
    'frames: loop {
        if cfn_on() {
            cfn_update(st, vm);
        }
        let fi = vm.frames.len() - 1;
        // Every Code is also held by its node's cache (code_of) for as long as the tree lives, which
        // outlasts the run: borrowed, not counted.
        let code: &Code = unsafe { &*Rc::as_ptr(&vm.frames[fi].code) };
        let depth_off = vm.frames[fi].depth_off;
        let mut pc = vm.frames[fi].pc;
        let ops = &code.ops;
        macro_rules! stop {
            ($next:expr) => {{
                vm.frames[fi].pc = $next;
                return Ok(());
            }};
        }
        // A result the next instruction, a StoreAssign, would at once pop and store: stored
        // directly (the same steps, without the stack).
        macro_rules! push_or_store {
            ($v:expr) => {{
                let v = $v;
                if let Op::StoreAssign(an, ln) = ops[pc] {
                    pc += 1;
                    let exec_time = store_assign(st, an, ln, v)?;
                    if charge(st, OPERATION_OPS * exec_time) {
                        stop!(pc);
                    }
                } else {
                    vm.stack.push(v);
                }
            }};
        }
        macro_rules! eb {
            ($n:expr, $d:expr) => {{
                if $d + depth_off > 1100 {
                    return Err(Ctrl::Err("error_max_stack_size_reached".into()));
                }
                stm(st).current_executing_node = $n;
            }};
        }
        // LoadCallee: pushes the function and whether it is static
        macro_rules! load_callee {
            ($vn:expr, $cn:expr, $d:expr) => {{
                let (vn, cn, d) = ($vn, $cn, $d);
                    eb!(vn, d);
                    let node = node_ref(vn);
                    let name = match &node.kind {
                        NK::Value(name) => name,
                        _ => unreachable!(),
                    };
                    let s = stm(st);
                    let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                    let e = scope_slot_cached(scope, name_key(name), node.lookup.get());
                    let is_static = if !e.is_null() {
                        let e = unsafe { &*e };
                        match &e.1 {
                            V::Func(f) => vm.stack.push(V::Func(f.clone())),
                            _ => {
                                s.module_state.is_expression_static = e.2;
                                s.current_executing_node = cn;
                                return Err(Ctrl::Err("error_not_a_function".into()));
                            }
                        }
                        e.2
                    } else {
                        let (v, is_static) = scope_lookup_search(scope, name, Some(&node.lookup))?;
                        if !matches!(v, V::Func(_)) {
                            s.module_state.is_expression_static = is_static;
                            s.current_executing_node = cn;
                            return Err(Ctrl::Err("error_not_a_function".into()));
                        }
                        vm.stack.push(v);
                        is_static
                    };
                    s.module_state.is_expression_static = is_static;
                    vm.stack.push(V::Bool(is_static));
            }};
        }
        let cov = code.cov.as_ref();
        loop {
            // matched in place (the code never changes while it runs): no copy of the
            // instruction to the stack before the dispatch
            let op: &Op = &ops[pc];
            if let Some(c) = cov {
                let x = &c.counts[pc];
                x.set(x.get() + 1);
            }
            pc += 1;
            match *op {
                Op::Eb(n, d) => eb!(n, d),
                Op::SetNode(n) => stm(st).current_executing_node = n,
                Op::Load(n, d) => {
                    eb!(n, d);
                    let node = node_ref(n);
                    let name = match &node.kind {
                        NK::Value(name) => name,
                        _ => unreachable!(),
                    };
                    let s = stm(st);
                    let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                    let e = scope_slot_cached(scope, name_key(name), node.lookup.get());
                    if !e.is_null() {
                        let e = unsafe { &*e };
                        s.module_state.is_expression_static = e.2;
                        vm.stack.push(e.1.clone());
                    } else {
                        let (v, is_static) = scope_lookup_search(scope, name, Some(&node.lookup))?;
                        s.module_state.is_expression_static = is_static;
                        vm.stack.push(v);
                    }
                }
                Op::Lit(n, d, k) => {
                    eb!(n, d);
                    stm(st).module_state.is_expression_static = false;
                    vm.stack.push(code.consts[k as usize].clone());
                }
                Op::MakeSeq(n) => {
                    let at = vm.stack.len() - n as usize;
                    let v: Vec<V> = vm.stack.split_off(at);
                    vm.stack.push(V::Seq(Rc::new(v)));
                }
                Op::Pop => {
                    vdrop(vm.stack.pop().unwrap());
                }
                Op::PushNone => vm.stack.push(V::None),
                Op::LoadCallee(vn, cn, d) => load_callee!(vn, cn, d),
                Op::CallF(k) => {
                    let cs = &code.calls[k as usize];
                    let (vn, cn, d) = (cs.vn, cs.cn, cs.d);
                    // a builtin that CallA calls in place, found where LoadCallee would find it
                    let fast = if d + depth_off > 1100 {
                        None
                    } else {
                        let node = node_ref(vn);
                        let name = match &node.kind {
                            NK::Value(name) => name,
                            _ => unreachable!(),
                        };
                        let s = stm(st);
                        let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                        let e = scope_slot_cached(scope, name_key(name), node.lookup.get());
                        if e.is_null() {
                            None
                        } else {
                            match unsafe { &*e } {
                                (_, V::Func(f), is_static) if f.syntax_tree.is_none() && f.method_object.is_none() && f.bidx != B_TAP => Some((f.bidx, f.is_free, *is_static)),
                                _ => None,
                            }
                        }
                    };
                    match fast {
                        None => load_callee!(vn, cn, d),
                        Some((bidx, is_free, is_static)) => {
                            let s = stm(st);
                            s.current_executing_node = vn;
                            s.module_state.is_expression_static = is_static;
                            let argc = cs.argc as usize;
                            let mut args = [V::None, V::None];
                            for i in 0..argc {
                                args[i] = operand(st, &code, cs.args[i], depth_off)?.into_v();
                            }
                            let s = stm(st);
                            s.current_executing_node = cn;
                            s.module_state.return_value = V::None;
                            let r = call_builtin(bidx, &args[..argc], st);
                            let [a0, a1] = args;
                            vdrop(a0);
                            vdrop(a1);
                            let mut num = r?;
                            if is_free && !is_static {
                                num = num.max(OPERATION_OPS);
                            }
                            pc = cs.take_rv as usize;
                            if charge(st, num) {
                                stop!(pc);
                            }
                            // TakeRv
                            let v = std::mem::replace(&mut stm(st).module_state.return_value, V::None);
                            pc += 1;
                            push_or_store!(v);
                        }
                    }
                }
                Op::MkConstList(ln, d, k) => {
                    if !ln.is_null() {
                        // the Lits' Eb (the first one's check; the last one's node)
                        eb!(ln, d);
                        stm(st).module_state.is_expression_static = false;
                    }
                    let elements = match &code.consts[k as usize] {
                        V::Seq(t) => t.to_vec(),
                        _ => unreachable!(),
                    };
                    let count = elements.len();
                    vm.stack.push(new_list(elements));
                    set_static(st, false);
                    if charge(st, OPERATION_OPS * (count.max(1) as f64)) {
                        stop!(pc);
                    }
                }
                Op::StoreIdxF(an, k, opk) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    let (ya, xa) = code.fused[k as usize];
                    let ia = code.fused[k as usize + 1].0;
                    let rhs = operand(st, &code, ya, depth_off)?.into_v();
                    // SetNode
                    stm(st).current_executing_node = an;
                    let x = operand(st, &code, xa, depth_off)?;
                    // IndexTarget
                    {
                        let t = x.get();
                        if !(t.is_seq() || matches!(t, V::Dict(_))) {
                            stm(st).current_executing_node = Rc::as_ptr(&node_ref(an).slots[0]);
                            return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(t)])));
                        }
                    }
                    let i = operand(st, &code, ia, depth_off)?;
                    let ops_used = store_index1(x.get(), i.get(), rhs, &code.strs[opk as usize])?;
                    if let Val::O(v) = i {
                        vdrop(v);
                    }
                    if let Val::O(v) = x {
                        vdrop(v);
                    }
                    if charge(st, OPERATION_OPS * ops_used) {
                        stop!(pc);
                    }
                }
                Op::StoreF(k) => {
                    let v = operand(st, &code, code.fused[k as usize].0, depth_off)?.into_v();
                    let (an, ln) = match ops[pc] {
                        Op::StoreAssign(an, ln) => (an, ln),
                        _ => unreachable!(),
                    };
                    pc += 1;
                    let exec_time = store_assign(st, an, ln, v)?;
                    if charge(st, OPERATION_OPS * exec_time) {
                        stop!(pc);
                    }
                }
                Op::StoreAssign(an, ln) => {
                    let rhs = vm.stack.pop().unwrap();
                    let exec_time = store_assign(st, an, ln, rhs)?;
                    if charge(st, OPERATION_OPS * exec_time) {
                        stop!(pc);
                    }
                }
                Op::CallA(n, argc) if argc != u32::MAX && {
                    let base = vm.stack.len() - argc as usize;
                    matches!(&vm.stack[base - 2], V::Func(f) if f.syntax_tree.is_none() && f.method_object.is_none() && f.bidx != B_TAP)
                } => {
                    // a builtin with its arguments on the stack: called on them in place
                    let base = vm.stack.len() - argc as usize;
                    let func = match std::mem::replace(&mut vm.stack[base - 2], V::None) {
                        V::Func(f) => f,
                        _ => unreachable!(),
                    };
                    let is_static = matches!(vm.stack[base - 1], V::Bool(true));
                    stm(st).current_executing_node = n;
                    stm(st).module_state.return_value = V::None;
                    let r = call_builtin(func.bidx, &vm.stack[base..], st);
                    vm.stack.truncate(base - 2);
                    let mut num = r?;
                    if func.is_free && !is_static {
                        num = num.max(OPERATION_OPS);
                    }
                    pc += 2;
                    if charge(st, num) {
                        stop!(pc);
                    }
                    // TakeRv
                    let v = std::mem::replace(&mut stm(st).module_state.return_value, V::None);
                    pc += 1;
                    push_or_store!(v);
                }
                Op::CallA(n, argc) if argc != u32::MAX && argc <= 3 && {
                    let base = vm.stack.len() - argc as usize;
                    matches!(&vm.stack[base - 2], V::Func(f) if f.syntax_tree.is_none() && f.method_object.is_some() && f.bidx != B_TAP)
                } => {
                    // a builtin method (list.append, ...) with its arguments on the stack: called on
                    // the object and them, as the general path below does, without building a list
                    let base = vm.stack.len() - argc as usize;
                    let func = match std::mem::replace(&mut vm.stack[base - 2], V::None) {
                        V::Func(f) => f,
                        _ => unreachable!(),
                    };
                    let is_static = matches!(vm.stack[base - 1], V::Bool(true));
                    let mut params: [V; 4] = [func.method_object.clone().unwrap(), V::None, V::None, V::None];
                    for i in 0..argc as usize {
                        params[1 + i] = std::mem::replace(&mut vm.stack[base + i], V::None);
                    }
                    vm.stack.truncate(base - 2);
                    stm(st).current_executing_node = n;
                    stm(st).module_state.return_value = V::None;
                    let r = call_builtin(func.bidx, &params[..1 + argc as usize], st);
                    drop(params);
                    let mut num = r?;
                    if func.is_free && !is_static {
                        num = num.max(OPERATION_OPS);
                    }
                    pc += 2;
                    if charge(st, num) {
                        stop!(pc);
                    }
                    // TakeRv
                    let v = std::mem::replace(&mut stm(st).module_state.return_value, V::None);
                    vm.stack.push(v);
                    pc += 1;
                }
                Op::CallA(n, argc) => {
                    // the arguments: a list taken off the stack, or one value holding them
                    let (listed, args) = if argc == u32::MAX {
                        (None, vm.stack.pop().unwrap())
                    } else {
                        let at = vm.stack.len() - argc as usize;
                        (Some(vm.stack.split_off(at)), V::None)
                    };
                    let is_static = matches!(vm.stack.pop(), Some(V::Bool(true)));
                    let func = match vm.stack.pop() {
                        Some(V::Func(f)) => f,
                        _ => unreachable!(),
                    };
                    // The builtin `tap` sets no result, so its call's value is the argument list
                    // left in returnValue; every other builtin sets one (directly or when its side
                    // effect is applied), so for them the list need not be kept.
                    let keep_args = func.syntax_tree.is_none() && func.bidx == B_TAP;
                    let mut parameters: Vec<V> = match (listed, args) {
                        (Some(v), _) => v,
                        (None, V::Seq(s)) if !keep_args => Rc::try_unwrap(s).unwrap_or_else(|s| s.to_vec()),
                        (None, V::Seq(ref s)) => s.to_vec(),
                        _ => Vec::new(),
                    };
                    let args = if keep_args { V::Seq(Rc::new(parameters.clone())) } else { V::None };
                    if let Some(m) = &func.method_object {
                        parameters.insert(0, m.clone());
                    }
                    stm(st).current_executing_node = n;
                    if func.syntax_tree.is_some() {
                        vm.pending = Some((func, parameters));
                        if charge(st, if is_static { 0.0 } else { OPERATION_OPS }) {
                            stop!(pc);
                        }
                    } else {
                        // A builtin's result arrives in returnValue: set by the builtin itself, or by
                        // the scheduler when it applies the side effect. One that sets none leaves the
                        // argument list there, as in the game.
                        stm(st).module_state.return_value = args;
                        let mut num = call_builtin(func.bidx, &parameters, st)?;
                        if func.is_free && !is_static {
                            num = num.max(OPERATION_OPS);
                        }
                        pc += 2;
                        if charge(st, num) {
                            stop!(pc);
                        }
                        // TakeRv
                        let v = std::mem::replace(&mut stm(st).module_state.return_value, V::None);
                        vm.stack.push(v);
                        pc += 1;
                    }
                }
                Op::TakeRv => {
                    let v = std::mem::replace(&mut stm(st).module_state.return_value, V::None);
                    push_or_store!(v);
                }
                Op::AndOr(_, is_and, end) => {
                    let lhs = vm.stack.last().unwrap();
                    let t = is_true_value(lhs)?;
                    if (is_and && !t) || (!is_and && t) {
                        pc = end as usize;
                        if charge(st, OPERATION_OPS) {
                            stop!(pc);
                        }
                    } else {
                        vm.stack.pop();
                    }
                }
                Op::AndOrRhs => {
                    if charge(st, OPERATION_OPS) {
                        stop!(pc);
                    }
                }
                Op::Bin(n) => {
                    stm(st).current_executing_node = n;
                    let rhs = vm.stack.pop().unwrap();
                    let lhs = vm.stack.pop().unwrap();
                    let (op, bop) = match &node_ref(n).kind {
                        NK::Binary(op, _, bop) => (op.as_ref(), *bop),
                        _ => unreachable!(),
                    };
                    let (result, steps) = binary_value(op, bop, lhs, rhs)?;
                    vm.stack.push(result);
                    if charge(st, OPERATION_OPS * steps as f64) {
                        stop!(pc);
                    }
                }
                Op::BinF(n, k) => {
                    let (a, b) = code.fused[k as usize];
                    let lhs = match a {
                        Opnd::Stack => Val::O(vm.stack.pop().unwrap()),
                        _ => operand(st, &code, a, depth_off)?,
                    };
                    let rhs = operand(st, &code, b, depth_off)?;
                    stm(st).current_executing_node = n;
                    let (op, bop) = match &node_ref(n).kind {
                        NK::Binary(op, _, bop) => (op.as_ref(), *bop),
                        _ => unreachable!(),
                    };
                    // two numbers: binary_value's arithmetic, one step
                    let fast = match (bop, lhs.get(), rhs.get()) {
                        (BOp::Add, V::Num(x), V::Num(y)) => Some(x + y),
                        (BOp::Sub, V::Num(x), V::Num(y)) => Some(x - y),
                        (BOp::Mul, V::Num(x), V::Num(y)) => Some(x * y),
                        _ => None,
                    };
                    let (result, steps) = match fast {
                        Some(r) => {
                            if let Val::O(v) = lhs {
                                vdrop(v);
                            }
                            if let Val::O(v) = rhs {
                                vdrop(v);
                            }
                            (V::Num(r), 1)
                        }
                        None => binary_value(op, bop, lhs.into_v(), rhs.into_v())?,
                    };
                    vm.stack.push(result);
                    if charge(st, OPERATION_OPS * steps as f64) {
                        stop!(pc);
                    }
                }
                Op::IndexSS(n) => {
                    let idx = vm.stack.pop().unwrap();
                    let lhs = vm.stack.pop().unwrap();
                    stm(st).current_executing_node = n;
                    // binary_value's checks for "[]" (the index list itself is never a function)
                    if let V::Func(f) = &lhs {
                        return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), "[]".to_string()])));
                    }
                    if !(lhs.is_seq() || matches!(lhs, V::Dict(_))) {
                        return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(&lhs)])));
                    }
                    let mut steps: i32 = 0;
                    let fast = match (&lhs, &idx) {
                        (V::List(_) | V::Tuple(_), V::Num(x)) => {
                            let count = lt_len(&lhs) as f64;
                            let mut num = *x;
                            if num < 0.0 {
                                num += count;
                            }
                            if num < 0.0 || num >= count || num.is_nan() {
                                None
                            } else {
                                Some(lt_get(&lhs, num as i32 as usize))
                            }
                        }
                        _ => None,
                    };
                    let result = match fast {
                        Some(v) => {
                            steps = 1;
                            v
                        }
                        None => index_get1(&lhs, &idx, &mut steps)?,
                    };
                    vdrop(idx);
                    drop(lhs);
                    vm.stack.push(result);
                    if charge(st, OPERATION_OPS * steps as f64) {
                        stop!(pc);
                    }
                }
                Op::IndexStoreF(n, k) => {
                    let (a, b) = code.fused[k as usize];
                    let lhs = match a {
                        Opnd::Stack => Val::O(vm.stack.pop().unwrap()),
                        _ => operand(st, &code, a, depth_off)?,
                    };
                    let idx = operand(st, &code, b, depth_off)?;
                    let lhs = lhs.get();
                    let idx = idx.get();
                    stm(st).current_executing_node = n;
                    // binary_value's checks for "[]" (the index list itself is never a function)
                    if let V::Func(f) = &lhs {
                        return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), "[]".to_string()])));
                    }
                    if !(lhs.is_seq() || matches!(lhs, V::Dict(_))) {
                        return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(&lhs)])));
                    }
                    let mut steps: i32 = 0;
                    // a list or tuple and a number: index_at's single index (one step)
                    let fast = match (lhs, idx) {
                        (V::List(_) | V::Tuple(_), V::Num(x)) => {
                            let count = lt_len(lhs) as f64;
                            let mut num = *x;
                            if num < 0.0 {
                                num += count;
                            }
                            if num < 0.0 || num >= count || num.is_nan() {
                                None
                            } else {
                                Some(lt_get(lhs, num as i32 as usize))
                            }
                        }
                        _ => None,
                    };
                    let result = match fast {
                        Some(v) => {
                            steps = 1;
                            v
                        }
                        None => index_get1(lhs, idx, &mut steps)?,
                    };
                    // (on the stack only if the drone stops here; the store takes it directly otherwise)
                    if charge(st, OPERATION_OPS * steps as f64) {
                        vm.stack.push(result);
                        stop!(pc);
                    }
                    // the StoreAssign after this one, done here
                    let (an, ln) = match ops[pc] {
                        Op::StoreAssign(an, ln) => (an, ln),
                        _ => unreachable!(),
                    };
                    pc += 1;
                    let exec_time = store_assign(st, an, ln, result)?;
                    if charge(st, OPERATION_OPS * exec_time) {
                        stop!(pc);
                    }
                }
                Op::CmpJF(n, k) => {
                    let (a, b) = code.fused[k as usize];
                    let lhs = match a {
                        Opnd::Stack => Val::O(vm.stack.pop().unwrap()),
                        _ => operand(st, &code, a, depth_off)?,
                    };
                    let rhs = operand(st, &code, b, depth_off)?;
                    stm(st).current_executing_node = n;
                    let (ops_t, cops) = match &node_ref(n).kind {
                        NK::Comparison(o, c) => (o, c),
                        _ => unreachable!(),
                    };
                    let (flag, steps) = compare_two(ops_t, cops, lhs.get(), rhs.get())?;
                    if let Val::O(v) = lhs {
                        vdrop(v);
                    }
                    if let Val::O(v) = rhs {
                        vdrop(v);
                    }
                    // (the result goes on the stack only if the drone stops here; the jump takes it
                    // straight from `flag` otherwise)
                    if charge(st, OPERATION_OPS * steps as f64) {
                        vm.stack.push(V::Bool(flag));
                        stop!(pc);
                    }
                    // the condition jump after this one, done here
                    match ops[pc] {
                        Op::CondJumpF(items_spin, t) => {
                            let condition = cond_truth_bool(st, flag, items_spin);
                            pc += 1;
                            // ChargeFirst; if it stops, the JumpIfFalse after decides on resume
                            if charge(st, OPERATION_OPS) {
                                vm.stack.push(V::Bool(condition));
                                stop!(pc);
                            }
                            pc = if condition { pc + 1 } else { t as usize };
                        }
                        Op::LoopCond(items_spin, e, b) => {
                            let condition = cond_truth_bool(st, flag, items_spin);
                            pc = if condition { b as usize } else { e as usize };
                        }
                        _ => unreachable!(),
                    }
                }
                Op::IndexF(n, k) => {
                    let (a, b) = code.fused[k as usize];
                    let lhs = match a {
                        Opnd::Stack => Val::O(vm.stack.pop().unwrap()),
                        _ => operand(st, &code, a, depth_off)?,
                    };
                    let idx = operand(st, &code, b, depth_off)?;
                    let lhs = lhs.get();
                    let idx = idx.get();
                    stm(st).current_executing_node = n;
                    // binary_value's checks for "[]" (the index list itself is never a function)
                    if let V::Func(f) = &lhs {
                        return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), "[]".to_string()])));
                    }
                    if !(lhs.is_seq() || matches!(lhs, V::Dict(_))) {
                        return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(&lhs)])));
                    }
                    let mut steps: i32 = 0;
                    // a list or tuple and a number: index_at's single index (one step)
                    let fast = match (lhs, idx) {
                        (V::List(_) | V::Tuple(_), V::Num(x)) => {
                            let count = lt_len(lhs) as f64;
                            let mut num = *x;
                            if num < 0.0 {
                                num += count;
                            }
                            if num < 0.0 || num >= count || num.is_nan() {
                                None
                            } else {
                                Some(lt_get(lhs, num as i32 as usize))
                            }
                        }
                        _ => None,
                    };
                    let result = match fast {
                        Some(v) => {
                            steps = 1;
                            v
                        }
                        None => index_get1(lhs, idx, &mut steps)?,
                    };
                    vm.stack.push(result);
                    if charge(st, OPERATION_OPS * steps as f64) {
                        stop!(pc);
                    }
                }
                Op::CmpF(n, k) => {
                    let (a, b) = code.fused[k as usize];
                    let lhs = match a {
                        Opnd::Stack => Val::O(vm.stack.pop().unwrap()),
                        _ => operand(st, &code, a, depth_off)?,
                    };
                    let rhs = operand(st, &code, b, depth_off)?;
                    stm(st).current_executing_node = n;
                    let (ops_t, cops) = match &node_ref(n).kind {
                        NK::Comparison(o, c) => (o, c),
                        _ => unreachable!(),
                    };
                    let (flag, steps) = compare_two(ops_t, cops, lhs.get(), rhs.get())?;
                    if let Val::O(v) = lhs {
                        vdrop(v);
                    }
                    if let Val::O(v) = rhs {
                        vdrop(v);
                    }
                    if charge(st, OPERATION_OPS * steps as f64) {
                        vm.stack.push(V::Bool(flag));
                        stop!(pc);
                    }
                    push_or_store!(V::Bool(flag));
                }
                Op::Cmp(n) => {
                    stm(st).current_executing_node = n;
                    let node = node_ref(n);
                    let (ops_t, cops) = match &node.kind {
                        NK::Comparison(o, c) => (o, c),
                        _ => unreachable!(),
                    };
                    let at = vm.stack.len() - node.slots.len();
                    // two numbers, one ordinary operator: one step (deep_compare / py_equals)
                    let fast = match (cops.len(), &vm.stack[at..]) {
                        (1, [V::Num(x), V::Num(y)]) => {
                            let (x, y) = (*x, *y);
                            let c = if x > y { 1 } else if x < y { -1 } else { 0 };
                            match cops[0] {
                                COp::Eq => Some(x == y),
                                COp::Ne => Some(x != y),
                                COp::Ge => Some(c >= 0),
                                COp::Le => Some(c <= 0),
                                COp::Gt => Some(c > 0),
                                COp::Lt => Some(c < 0),
                                _ => None,
                            }
                        }
                        _ => None,
                    };
                    let (flag, steps) = match fast {
                        Some(f) => (f, 1),
                        None => compare_values(ops_t, cops, &vm.stack[at..])?,
                    };
                    vm.stack.truncate(at);
                    vm.stack.push(V::Bool(flag));
                    if charge(st, OPERATION_OPS * steps as f64) {
                        stop!(pc);
                    }
                }
                Op::Jump(t) => pc = t as usize,
                Op::IfLit(en, ed, k) => {
                    if !en.is_null() {
                        eb!(en, ed);
                    }
                    let c = is_true_value(&code.consts[k as usize])?;
                    // ChargeFirst; if it stops, the JumpIfFalse after this decides on resume
                    if charge(st, OPERATION_OPS) {
                        vm.stack.push(V::Bool(c));
                        stop!(pc);
                    }
                    let t = match ops[pc] {
                        Op::JumpIfFalse(t) => t,
                        _ => unreachable!(),
                    };
                    pc = if c { pc + 1 } else { t as usize };
                }
                Op::YpE(en, ed) => {
                    eb!(en, ed);
                    if yield_stops(st) {
                        stop!(pc);
                    }
                }
                Op::JumpIfFalse(t) => {
                    let v = vm.stack.pop().unwrap();
                    if matches!(v, V::Bool(false)) {
                        pc = t as usize;
                    }
                    vdrop(v);
                }
                Op::CondJumpF(items_spin, t) => {
                    let cv = vm.stack.pop().unwrap();
                    let condition = cond_truth(st, &cv, items_spin)?;
                    vdrop(cv);
                    // ChargeFirst; if it stops, the JumpIfFalse after this decides on resume
                    if charge(st, OPERATION_OPS) {
                        vm.stack.push(V::Bool(condition));
                        stop!(pc);
                    }
                    pc = if condition { pc + 1 } else { t as usize };
                }
                Op::LoopCond(items_spin, e, b) => {
                    let cv = vm.stack.pop().unwrap();
                    let condition = cond_truth(st, &cv, items_spin)?;
                    vdrop(cv);
                    pc = if condition { b as usize } else { e as usize };
                }
                Op::Yp => {
                    if yield_stops(st) {
                        stop!(pc);
                    }
                }
                Op::EbJump(n, d, t) => {
                    eb!(n, d);
                    pc = t as usize;
                }
                Op::ForNext(end) => match {
                    // (not part of a steady pass, see PassMark)
                    let s = stm(st);
                    s.cell_cur.bad |= s.pass_rec;
                    vm.iters.last_mut().unwrap().next()?
                } {
                    Some(c) => {
                        // `for name in ...`: the StoreName after it, done here (see StoreName)
                        if let Op::StoreName(n, k) = ops[pc] {
                            if code.strs[k as usize].as_ref() == "=" {
                                pc += 1;
                                let value = match &node_ref(n).kind {
                                    NK::Value(v) => v,
                                    _ => unreachable!(),
                                };
                                let lnode = node_ref(n);
                                let s = stm(st);
                                let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                                let slot = scope_slot_store_cached(scope, name_key(value), lnode.lookup.get());
                                if !slot.is_null() {
                                    let e = unsafe { &mut *slot };
                                    vdrop(std::mem::replace(&mut e.1, c));
                                    e.2 = false;
                                } else {
                                    scope_set_var(scope, value, c, false);
                                    remember_slot(scope, value, &lnode.lookup);
                                }
                                if charge(st, 0.0) {
                                    stop!(pc);
                                }
                                continue;
                            }
                        }
                        vm.stack.push(c)
                    }
                    None => {
                        vm.iters.pop();
                        pc = end as usize;
                    }
                },
                Op::StoreName(n, k) => {
                    let rhs = vm.stack.pop().unwrap();
                    let value = match &node_ref(n).kind {
                        NK::Value(v) => v,
                        _ => unreachable!(),
                    };
                    let op = &code.strs[k as usize];
                    if op.as_ref() == "=" {
                        // get_value_to_assign for "=" is the value itself at no time; scope_set_var
                        // sets the first scope up the chain holding the name, the slot the
                        // target's lookup cache points at if still valid (as in store_assign)
                        let lnode = node_ref(n);
                        let s = stm(st);
                        let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
                        let slot = scope_slot_store_cached(scope, name_key(value), lnode.lookup.get());
                        if !slot.is_null() {
                            let e = unsafe { &mut *slot };
                            vdrop(std::mem::replace(&mut e.1, rhs));
                            e.2 = false;
                        } else {
                            scope_set_var(scope, value, rhs, false);
                            remember_slot(scope, value, &lnode.lookup);
                        }
                        if charge(st, 0.0) {
                            stop!(pc);
                        }
                        continue;
                    }
                    let scope = cur_scope!(st);
                    let before = if op.as_ref() == "=" { None } else { Some(scope_evaluate(&scope, value)?.0) };
                    let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, op)?;
                    scope_set_var(&scope, value, v, false);
                    if charge(st, OPERATION_OPS * exec_time) {
                        stop!(pc);
                    }
                }
                op => {
                    let (flow, next) = vm_cold(op, st, vm, fi, code, depth_off, pc)?;
                    pc = next;
                    match flow {
                        Flow::Next => {}
                        Flow::Stop => {
                            vm.frames[fi].pc = pc;
                            return Ok(());
                        }
                        Flow::Frames => continue 'frames,
                        Flow::Done => return Ok(()),
                    }
                }
            }
        }
    }
}

/// What vm_cold tells the interpreter loop to do next.
enum Flow {
    Next,
    /// stop the drone here (pc already set)
    Stop,
    /// the frame changed: pick up the top frame
    Frames,
    /// the program is over
    Done,
}

/// The instructions run rarely, kept out of vm_loop so that its hot path stays small.
#[inline(never)]
fn vm_cold(op: Op, st: &StRef, vm: &mut Vm, fi: usize, code: &Code, depth_off: u32, pc: usize) -> Result<(Flow, usize), Ctrl> {
    let mut pc = pc;
    let pc = &mut pc;
    let ops = &code.ops;
    let _ = ops;
    macro_rules! stop {
        ($next:expr) => {{
            *pc = $next;
            return Ok((Flow::Stop, *pc));
        }};
    }
    macro_rules! eb {
        ($n:expr, $d:expr) => {{
            if $d + depth_off > 1100 {
                return Err(Ctrl::Err("error_max_stack_size_reached".into()));
            }
            stm(st).current_executing_node = $n;
        }};
    }
    match op {
                Op::CallFunc(n) => {
                    if !matches!(vm.stack.last(), Some(V::Func(_))) {
                        stm(st).current_executing_node = n;
                        return Err(Ctrl::Err("error_not_a_function".into()));
                    }
                    let is_static = stm(st).module_state.is_expression_static;
                    vm.stack.push(V::Bool(is_static));
                }
                Op::CallB => {
                    let (func, parameters) = vm.pending.take().unwrap();
                    let tree = func.syntax_tree.clone().unwrap();
                    let vars: &[Rc<str>] = match &tree.kind {
                        NK::Function { vars, .. } => vars,
                        _ => &[],
                    };
                    let scope = call_scope(&tree, &func.parent_scope, vars);
                    stm(st).module_state.call_stack.push(scope);
                    push_frame(st)?;
                    vm.pending = Some((func, parameters));
                    if yield_stops(st) {
                        stop!(*pc);
                    }
                }
                Op::CallC => {
                    let (func, parameters) = vm.pending.take().unwrap();
                    let tree = func.syntax_tree.clone().unwrap();
                    vm.frames[fi].pc = (*pc) + 1; // after TakeRv
                    let fcode = code_of(&tree);
                    vm.frames.push(Frame {
                        code: fcode,
                        pc: 0,
                        stack_base: vm.stack.len(),
                        iter_base: vm.iters.len(),
                        depth_off: 0,
                        kind: FrameKind::Function,
                        args: parameters,
                    });
                    return Ok((Flow::Frames, *pc));
                }
                Op::Unary(n) => {
                    stm(st).current_executing_node = n;
                    let value = vm.stack.pop().unwrap();
                    let op = match &node_ref(n).kind {
                        NK::Unary(op) => op,
                        _ => unreachable!(),
                    };
                    if let V::Func(f) = &value {
                        if op.as_ref() != "not" {
                            return Err(Ctrl::Err(err("error_function_in_operator", &[f.name.to_string(), op.to_string()])));
                        }
                    }
                    let r = match op.as_ref() {
                        "+" => {
                            if value.num().is_none() {
                                return Err(Ctrl::Err(err("error_bad_unary_operator", &[op.to_string(), nice_el(&value)])));
                            }
                            value
                        }
                        "-" => match value.num() {
                            Some(x) => V::Num(0.0 - x),
                            None => return Err(Ctrl::Err(err("error_bad_unary_operator", &[op.to_string(), nice_el(&value)]))),
                        },
                        _ => V::Bool(!is_true_value(&value)?),
                    };
                    vm.stack.push(r);
                }
                Op::DotMod(n, fin) => {
                    if matches!(vm.stack.last(), Some(V::Module(_) | V::Bag(_))) {
                        let node = node_ref(n);
                        if !matches!(&node.slots[1].kind, NK::Value(_)) {
                            return Err(Ctrl::Err("error_invalid_const2".into()));
                        }
                        let is_static = stm(st).module_state.is_expression_static;
                        (*pc) = fin as usize;
                        if charge(st, if is_static { 0.0 } else { OPERATION_OPS }) {
                            stop!(*pc);
                        }
                    }
                }
                Op::DotModFinish(n) => {
                    let lhs = vm.stack.pop().unwrap();
                    let node = node_ref(n);
                    let member = match &node.slots[1].kind {
                        NK::Value(v) => v,
                        _ => unreachable!(),
                    };
                    let (v, flag) = match &lhs {
                        V::Module(m) => module_export(m, member)?,
                        V::Bag(ns) => (bag_evaluate(*ns, member)?, true),
                        _ => unreachable!(),
                    };
                    stm(st).module_state.is_expression_static &= flag;
                    vm.stack.push(v);
                }
                Op::MkList => {
                    let elements = match vm.stack.pop().unwrap() {
                        V::Seq(s) => Rc::try_unwrap(s).unwrap_or_else(|s| s.to_vec()),
                        _ => Vec::new(),
                    };
                    let count = elements.len();
                    vm.stack.push(new_list(elements));
                    set_static(st, false);
                    if charge(st, OPERATION_OPS * (count.max(1) as f64)) {
                        stop!(*pc);
                    }
                }
                Op::MkTuple => {
                    let elements = match vm.stack.pop().unwrap() {
                        V::Seq(s) => Rc::try_unwrap(s).unwrap_or_else(|s| s.to_vec()),
                        _ => Vec::new(),
                    };
                    vm.stack.push(V::Tuple(Rc::new(elements)));
                    set_static(st, false);
                    if charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::MkDict(n) => {
                    let elements = match vm.stack.pop().unwrap() {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let mut dictionary = DMap::new(false);
                    let mut i = 0;
                    while i < elements.len() {
                        let k = &elements[i];
                        if k.is_unhashable() {
                            stm(st).current_executing_node = n;
                            return Err(Ctrl::Err(err("error_bad_key", &[nice_el(k)])));
                        }
                        dictionary.put(to_key(k)?, k.clone(), elements[i + 1].clone());
                        i += 2;
                    }
                    let count = dictionary.len();
                    vm.stack.push(V::Dict(Rc::new(RefCell::new(dictionary))));
                    set_static(st, false);
                    if charge(st, OPERATION_OPS * (1 + count) as f64) {
                        stop!(*pc);
                    }
                }
                Op::MkSet(n) => {
                    let elements = match vm.stack.pop().unwrap() {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let mut hash_set = DMap::new(true);
                    for k in elements.iter() {
                        if k.is_unhashable() {
                            stm(st).current_executing_node = n;
                            return Err(Ctrl::Err(err("error_bad_key", &[nice_el(k)])));
                        }
                        let key = to_key(k)?;
                        if !hash_set.contains(&key) {
                            hash_set.insert_new(key, k.clone(), V::None);
                        }
                    }
                    let value = V::Set(Rc::new(RefCell::new(hash_set)));
                    let size = py_size(&value);
                    vm.stack.push(value);
                    set_static(st, false);
                    if charge(st, OPERATION_OPS * size.max(1) as f64) {
                        stop!(*pc);
                    }
                }
                Op::CondLit(k) => {
                    let c = is_true_value(&code.consts[k as usize])?;
                    vm.stack.push(V::Bool(c));
                }
                Op::CondTest(items_spin) => {
                    let cv = vm.stack.pop().unwrap();
                    {
                        let s = stm(st);
                        s.wait_deadline = None;
                        s.spin_loop = false;
                    }
                    let condition = is_true_value(&cv)?;
                    if !condition && items_spin {
                        let s = stm(st);
                        s.spin_read = None;
                        s.spin_period = None;
                    }
                    vm.stack.push(V::Bool(condition));
                }
                Op::ChargeFirst => {
                    if charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::WaitPre(n, items_spin) => {
                    let node = node_ref(n);
                    if !items_spin {
                        if let Some(name) = busy_wait_name_ref(node) {
                            let scope = cur_scope!(st);
                            let deadline = match scope_evaluate(&scope, name) {
                                Ok((V::Num(x), _)) => Some(x),
                                _ => None,
                            };
                            let s = stm(st);
                            s.wait_deadline = deadline;
                            s.wait_period = wait_period(node);
                        }
                    } else {
                        stm(st).spin_loop = true;
                    }
                }
                Op::PassMark(n) => {
                    // A while loop's pass begins (second pass on). The one that just ended was
                    // steady if it did nothing but pure reads (pure_read_code), pure builtins and
                    // work on the innermost scope's variables, and began with the same values in
                    // them as this one does: from here on every pass does exactly what it did for
                    // as long as its reads read the same (see skip_busy_waits). Not in the game;
                    // costs no ops.
                    let depth = vm.frames.len();
                    let s = stm(st);
                    let scope = match s.module_state.call_stack.last() {
                        Some(sc) => sc.clone(),
                        None => {
                            // (at module level the innermost scope is every global)
                            s.pass_rec = false;
                            s.pass_node = std::ptr::null();
                            s.pass_scope = 0;
                            s.pass_log.clear();
                            PASS_CUR.with(|c| c.set((0, std::ptr::null_mut())));
                            return Ok((Flow::Next, *pc));
                        }
                    };
                    let stacks = (vm.stack.len(), vm.iters.len());
                    let sc = scope.borrow();
                    let items = &sc.vars.items;
                    let addr = &*sc as *const Scope as usize;
                    if s.pass_rec && s.pass_node == n && s.pass_depth == depth {
                        let pure = !s.cell_cur.bad && s.cell_cur.n > 0;
                        // (the slots not written this pass hold what they did at its start)
                        let steady = pure
                            && s.pass_snap_ok
                            && s.pass_scope == addr
                            && !s.pass_dirty
                            && s.pass_stack == stacks
                            && s.pass_len == items.len()
                            && s.pass_log.iter().all(|(i, a)| same_state(a, &items[*i as usize].1));
                        s.cell_prev = if steady { s.cell_cur } else { CELL_PASS_BAD };
                        s.pass_snap_ok = pure;
                    } else {
                        // a loop's first pass: no snapshot until a pass has turned out pure (most
                        // passes are not, and copying all ~60 variables at every loop entry was ~5%
                        // of a fastest_reset run); a busy wait is then recognised one pass later
                        s.pass_node = n;
                        s.pass_depth = depth;
                        s.cell_prev = CELL_PASS_BAD;
                        s.pass_snap_ok = false;
                    }
                    s.pass_log.clear();
                    if s.pass_snap_ok {
                        // log this pass's stores to the scope instead of copying all of it
                        s.pass_scope = addr;
                        s.pass_len = items.len();
                        s.pass_dirty = false;
                        s.pass_stack = stacks;
                        s.pass_epoch = s.pass_epoch.wrapping_add(1);
                        if s.pass_epoch == 0 {
                            s.pass_marks.iter_mut().for_each(|m| *m = 0);
                            s.pass_epoch = 1;
                        }
                        if s.pass_marks.len() < items.len() {
                            s.pass_marks.resize(items.len(), 0);
                        }
                    } else {
                        s.pass_scope = 0;
                    }
                    PASS_CUR.with(|c| c.set((s.pass_scope, s as *mut PState)));
                    s.cell_cur = CELL_PASS_EMPTY;
                    s.pass_rec = true;
                }
                Op::ForInit(n) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    let iterable = vm.stack.pop().unwrap();
                    if !is_enumerable(&iterable) {
                        stm(st).current_executing_node = n;
                        return Err(Ctrl::Err(err("error_for_requires_iterable", &[nice_el(&iterable)])));
                    }
                    vm.iters.push(PyIter::new(&iterable));
                    if charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::IterPop => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    vm.iters.pop();
                }
                Op::StoreAttr(n, k) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    let target = vm.stack.pop().unwrap();
                    let rhs = vm.stack.pop().unwrap();
                    let lhs = node_ref(n);
                    let op = &code.strs[k as usize];
                    let module = match target {
                        V::Module(m) => m,
                        other => {
                            stm(st).current_executing_node = n;
                            return Err(Ctrl::Err(err("error_attribute_on_non_module", &[nice_el(&other)])));
                        }
                    };
                    let value2 = match &lhs.slots[1].kind {
                        NK::Value(v) => v.clone(),
                        _ => return Err(Ctrl::Err("error_invalid_const2".into())),
                    };
                    let num = if !stm(st).module_state.is_expression_static { 1.0 } else { 0.0 };
                    let before = if op.as_ref() == "=" { None } else { Some(module_export(&module, &value2)?.0) };
                    let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, op)?;
                    module.scope.borrow_mut().vars.set(&value2, v, false);
                    if charge(st, OPERATION_OPS * (exec_time + num)) {
                        stop!(*pc);
                    }
                }
                Op::IndexTarget(n) => {
                    let t = vm.stack.last().unwrap();
                    if !(t.is_seq() || matches!(t, V::Dict(_))) {
                        stm(st).current_executing_node = n;
                        return Err(Ctrl::Err(err("error_index_on_non_indexable", &[nice_el(t)])));
                    }
                }
                Op::StoreIndex(k) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    let indices = match vm.stack.pop().unwrap() {
                        V::Seq(s) => s,
                        _ => Rc::new(Vec::new()),
                    };
                    let indexable = vm.stack.pop().unwrap();
                    let rhs = vm.stack.pop().unwrap();
                    let op = &code.strs[k as usize];
                    let mut steps = 0;
                    let before = if op.as_ref() == "=" { None } else { Some(index_at(&indexable, &indices, &mut steps, None)?) };
                    steps = 0;
                    let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, op)?;
                    index_at(&indexable, &indices, &mut steps, Some(v))?;
                    if charge(st, OPERATION_OPS * (steps as f64 + exec_time)) {
                        stop!(*pc);
                    }
                }
                Op::StoreIndex1(k) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    let idx = vm.stack.pop().unwrap();
                    let indexable = vm.stack.pop().unwrap();
                    let rhs = vm.stack.pop().unwrap();
                    let ops_used = store_index1(&indexable, &idx, rhs, &code.strs[k as usize])?;
                    vdrop(idx);
                    if charge(st, OPERATION_OPS * ops_used) {
                        stop!(*pc);
                    }
                }
                Op::Unpack(n) => {
                    let rhs = vm.stack.pop().unwrap();
                    if !rhs.is_seq() {
                        return Err(Ctrl::Err("error_assign_type_mismatch".into()));
                    }
                    let left = node_ref(n).slots[0].slots.len();
                    let count = seq_len(&rhs);
                    if left < count {
                        return Err(Ctrl::Err("error_too_many_values_to_unpack".into()));
                    }
                    if left > count {
                        return Err(Ctrl::Err("error_not_enough_values".into()));
                    }
                    let right_values = seq_items(&rhs);
                    for v in right_values.into_iter().rev() {
                        vm.stack.push(v);
                    }
                    if matches!(rhs, V::List(_)) && charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::Fail(m) => return Err(Ctrl::Err(FAIL_MSGS[m as usize].into())),
                Op::FailAt(n, m) => {
                    stm(st).current_executing_node = n;
                    return Err(Ctrl::Err(FAIL_MSGS[m as usize].into()));
                }
                Op::Def(n, d) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    eb!(n, d);
                    let node = node_ref(n);
                    let (func_name, is_static) = match &node.kind {
                        NK::Def(f, s) => (f, *s),
                        _ => unreachable!(),
                    };
                    let scope = cur_scope!(st);
                    let f = Rc::new(PyFunc {
                        name: func_name.clone(),
                        syntax_tree: Some(node.slots[0].clone()),
                        parent_scope: Some(scope.clone()),
                        binding: None,
                        bidx: u8::MAX,
                        method_object: None,
                        is_free: false,
                    });
                    scope_set_var(&scope, func_name, V::Func(f), is_static);
                    if charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::Pass(n, d) => {
                    eb!(n, d);
                    if charge(st, OPERATION_OPS) {
                        stop!(*pc);
                    }
                }
                Op::BrkCont(n, d, t) => {
                    eb!(n, d);
                    (*pc) = t as usize;
                    if charge(st, 0.0) {
                        stop!(*pc);
                    }
                }
                Op::RetA => {
                    let v = vm.stack.pop().unwrap();
                    stm(st).module_state.return_value = v;
                    if charge(st, 0.0) {
                        stop!(*pc);
                    }
                }
                Op::RetB(n) => {
                    stm(st).current_executing_node = n;
                    // return from the innermost function frame
                    loop {
                        let f = vm.frames.last().unwrap();
                        match f.kind {
                            FrameKind::Function | FrameKind::SpawnRoot => break,
                            FrameKind::Main => return Err(Ctrl::Return),
                            FrameKind::Module { .. } => return Err(Ctrl::Return),
                        }
                    }
                    let f = vm.frames.pop().unwrap();
                    vm.stack.truncate(f.stack_base);
                    vm.iters.truncate(f.iter_base);
                    let s = stm(st);
                    if let Some(sc) = s.module_state.call_stack.pop() {
                        release_scope(sc);
                    }
                    let v = std::mem::replace(&mut s.module_state.return_value, V::None);
                    match f.kind {
                        FrameKind::SpawnRoot => {
                            s.module_state.return_value = v;
                            program_finished(st, Ok(()));
                            return Ok((Flow::Done, *pc));
                        }
                        _ => {
                            s.frames -= 1;
                            vm.stack.push(v);
                            return Ok((Flow::Frames, *pc));
                        }
                    }
                }
                Op::ImportStart(n, d) => {
                    {
                        // (not part of a steady pass, see PassMark)
                        let s = stm(st);
                        s.cell_cur.bad |= s.pass_rec;
                    }
                    eb!(n, d);
                    if charge(st, 0.0) {
                        stop!(*pc);
                    }
                }
                Op::ImportLoad(n, i) => {
                    let node = node_ref(n);
                    let name: &str = match &node.kind {
                        NK::Import { module_names, .. } => module_names[i as usize].as_ref(),
                        _ => unreachable!(),
                    };
                    if name == "__builtins__" || name == "builtins" {
                        return Ok((Flow::Next, *pc));
                    }
                    let cached = stm(st).module_cache.contains_key(name);
                    if !cached {
                        let path = stm(st).sh.dir.join(format!("{}.py", name));
                        let code_text = match read_source(&path) {
                            Some(c) => c,
                            None => return Err(Ctrl::Err("error_module_not_found".into())),
                        };
                        let tree = match parse_kept_source(name, &code_text) {
                            Ok(t) => t,
                            Err(e) => return Err(Ctrl::Err(format!("error_syntax_error_in_import: {}", e))),
                        };
                        let sh = stm(st).sh.clone();
                        sh.trees.borrow_mut().push(tree.clone());
                        if let Err(e) = register_leaderboard_code(&sh, name, &tree) {
                            return Err(Ctrl::Err(e));
                        }
                        let scope = new_scope(None, None, &[]);
                        scope_import_var(&scope, &intern("__name__"), new_str(name), false);
                        let module = Rc::new(PyModule { scope: scope.clone(), name: name.to_string(), fully_initialized: Cell::new(false) });
                        stm(st).module_cache.insert(name.to_string(), module.clone());
                        register_builtins(&scope);
                        let module_state = ModuleState { global_scope: scope, call_stack: Vec::new(), return_value: V::None, is_expression_static: false };
                        let old = std::mem::replace(&mut stm(st).module_state, module_state);
                        // the module's statements run at the import's depth
                        let d = depth_off + import_depth(&code.ops, (*pc) - 1);
                        vm.frames[fi].pc = (*pc);
                        let mcode = code_of(&tree);
                        vm.frames.push(Frame {
                            code: mcode,
                            pc: 0,
                            stack_base: vm.stack.len(),
                            iter_base: vm.iters.len(),
                            depth_off: d,
                            kind: FrameKind::Module { module, old },
                            args: Vec::new(),
                        });
                        return Ok((Flow::Frames, *pc));
                    }
                }
                Op::ImportBind(n, i) => {
                    let node = node_ref(n);
                    let (name, unpack, unpack_all, vars_to_unpack, is_static) = match &node.kind {
                        NK::Import { module_names, unpack, unpack_all, vars_to_unpack, is_static } => {
                            (module_names[i as usize].as_ref(), *unpack, *unpack_all, vars_to_unpack, *is_static)
                        }
                        _ => unreachable!(),
                    };
                    if name == "__builtins__" || name == "builtins" {
                        return Ok((Flow::Next, *pc));
                    }
                    let module = stm(st).module_cache[name].clone();
                    let scope = cur_scope!(st);
                    if unpack {
                        if unpack_all {
                            let entries = module.scope.borrow().vars.entries();
                            for (k, v, s) in entries.iter() {
                                if !k.starts_with('_') {
                                    scope_import_var(&scope, k, v.clone(), *s);
                                }
                            }
                            return Ok((Flow::Next, *pc));
                        }
                        for item in vars_to_unpack.iter() {
                            let (v, s) = module_export(&module, item)?;
                            scope_import_var(&scope, item, v, s);
                        }
                    } else {
                        scope_import_var(&scope, name, V::Module(module), is_static);
                    }
                }
                Op::ArgCheck(n) => {
                    let node = node_ref(n);
                    let (param_names, func_name) = match &node.kind {
                        NK::Function { params, name, .. } => (params, name),
                        _ => unreachable!(),
                    };
                    let arguments = &vm.frames[fi].args;
                    let num = param_names.len() as i32 - arguments.len() as i32;
                    let num_default_values = node.slots.len() as i32 - 1;
                    if num < 0 || num > num_default_values {
                        return Err(Ctrl::Err(err(
                            "error_wrong_number_args",
                            &[func_name.to_string(), param_names.len().to_string(), nice_el(&V::Tuple(Rc::new(arguments.clone())))],
                        )));
                    }
                }
                Op::Defaults(n, _) => {
                    // skip the default values the call gave arguments for
                    let node = node_ref(n);
                    let nparams = match &node.kind {
                        NK::Function { params, .. } => params.len(),
                        _ => unreachable!(),
                    };
                    let ndef = node.slots.len() - 1;
                    let missing = nparams - vm.frames[fi].args.len();
                    let skip = ndef - missing;
                    // each default is its code followed by PushArg; walk past `skip` of them
                    let mut k = 0;
                    while k < skip {
                        if let Op::PushArg = code.ops[*pc] {
                            k += 1;
                        }
                        (*pc) += 1;
                    }
                }
                Op::PushArg => {
                    let v = vm.stack.pop().unwrap();
                    vm.frames[fi].args.push(v);
                }
                Op::BindParams(n) => {
                    let node = node_ref(n);
                    let param_names = match &node.kind {
                        NK::Function { params, .. } => params,
                        _ => unreachable!(),
                    };
                    let scope = cur_scope!(st);
                    let args = std::mem::take(&mut vm.frames[fi].args);
                    for (j, a) in args.into_iter().enumerate().take(param_names.len()) {
                        scope_set_var(&scope, &param_names[j], a, false);
                    }
                }
                Op::FuncEnd => {
                    let f = vm.frames.pop().unwrap();
                    vm.stack.truncate(f.stack_base);
                    vm.iters.truncate(f.iter_base);
                    let s = stm(st);
                    s.module_state.is_expression_static = false;
                    if let Some(sc) = s.module_state.call_stack.pop() {
                        release_scope(sc);
                    }
                    match f.kind {
                        FrameKind::SpawnRoot => {
                            s.module_state.return_value = V::None;
                            program_finished(st, Ok(()));
                            return Ok((Flow::Done, *pc));
                        }
                        _ => {
                            s.frames -= 1;
                            vm.stack.push(V::None);
                            return Ok((Flow::Frames, *pc));
                        }
                    }
                }
                Op::ModuleEnd => {
                    let f = vm.frames.pop().unwrap();
                    match f.kind {
                        FrameKind::Module { module, old } => {
                            stm(st).module_state = old;
                            module.fully_initialized.set(true);
                            return Ok((Flow::Frames, *pc));
                        }
                        _ => {
                            program_finished(st, Ok(()));
                            return Ok((Flow::Done, *pc));
                        }
                    }
                }
        _ => unreachable!(),
    }
    Ok((Flow::Next, *pc))
}


/// An operand's value: borrowed where it lives (a scope slot or a constant), or owned.
enum Val<'a> {
    R(&'a V),
    O(V),
}
impl<'a> Val<'a> {
    #[inline(always)]
    fn get(&self) -> &V {
        match self {
            Val::R(r) => r,
            Val::O(v) => v,
        }
    }
    #[inline(always)]
    fn into_v(self) -> V {
        match self {
            Val::R(r) => r.clone(),
            Val::O(v) => v,
        }
    }
}

/// The slot the lookup cache points at, if it is still this name's (assigned or not: for a store).
#[inline(always)]
fn scope_slot_store_cached(scope: &ScopeRef, key: usize, c: u64) -> *mut (Rc<str>, V, bool) {
    if c == 0 {
        return std::ptr::null_mut();
    }
    let bit = bloom_bit(key);
    let hops = (c & 0xff) - 1;
    if hops > 0 {
        // (a store further out; the caller falls back to scope_set_var, which says so, when
        // this gives nothing)
        OUTER_STORE.with(|o| o.set(true));
    }
    let idx = (c >> 8) as usize;
    let mut s: &mut Scope = unsafe { &mut *scope.as_ptr() };
    for _ in 0..hops {
        if s.vars.bloom & bit != 0 && s.vars.find(key).is_some() {
            return std::ptr::null_mut();
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &mut *p.as_ptr() },
            None => return std::ptr::null_mut(),
        }
    }
    match s.vars.items.get(idx) {
        Some(e) if name_key(&e.0) == key => {
            pass_note_store(s, idx);
            &mut s.vars.items[idx] as *mut _
        }
        _ => std::ptr::null_mut(),
    }
}

/// Fills a lookup cache with where a name is found from this scope (after a store).
#[inline(never)]
fn remember_slot(scope: &ScopeRef, name: &str, cache: &Cell<u64>) {
    let key = name_key(name);
    let mut hops = 0u64;
    let mut s: &Scope = unsafe { &*scope.as_ptr() };
    loop {
        if let Some(i) = s.vars.find(key) {
            cache.set(((i as u64) << 8) | (hops + 1));
            return;
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &*p.as_ptr() },
            None => return,
        }
        hops += 1;
    }
}

/// The slot the lookup cache points at, if it still holds an assigned value for this name.
#[inline(always)]
fn scope_slot_cached(scope: &ScopeRef, key: usize, c: u64) -> *const (Rc<str>, V, bool) {
    if c == 0 {
        return std::ptr::null();
    }
    let bit = bloom_bit(key);
    let hops = (c & 0xff) - 1;
    let idx = (c >> 8) as usize;
    let mut s: &Scope = unsafe { &*scope.as_ptr() };
    for _ in 0..hops {
        // a set filter bit may be another name's: only the name itself here spoils the cache
        if s.vars.bloom & bit != 0 && s.vars.find(key).is_some() {
            return std::ptr::null();
        }
        match &s.parent_scope {
            Some(p) => s = unsafe { &*p.as_ptr() },
            None => return std::ptr::null(),
        }
    }
    match s.vars.items.get(idx) {
        Some(e) if name_key(&e.0) == key && !matches!(e.1, V::Unassigned) => e as *const _,
        _ => std::ptr::null(),
    }
}

/// A fused instruction's name or literal operand, evaluated as Load / Lit would, borrowed where
/// possible. (A borrowed scope slot stays put: evaluating the other operand only reads scopes.)
#[inline(always)]
fn operand<'a>(st: &StRef, code: &'a Code, o: Opnd, depth_off: u32) -> R<Val<'a>> {
    match o {
        Opnd::Load(n, d) => {
            if d + depth_off > 1100 {
                return Err("error_max_stack_size_reached".into());
            }
            let s = stm(st);
            s.current_executing_node = n;
            let node = node_ref(n);
            let name = match &node.kind {
                NK::Value(name) => name,
                _ => unreachable!(),
            };
            let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
            let e = scope_slot_cached(scope, name_key(name), node.lookup.get());
            if !e.is_null() {
                let e: &'a (Rc<str>, V, bool) = unsafe { &*e };
                s.module_state.is_expression_static = e.2;
                return Ok(Val::R(&e.1));
            }
            let (v, is_static) = scope_lookup_search(scope, name, Some(&node.lookup))?;
            s.module_state.is_expression_static = is_static;
            Ok(Val::O(v))
        }
        Opnd::Lit(n, d, k) => {
            if d + depth_off > 1100 {
                return Err("error_max_stack_size_reached".into());
            }
            let s = stm(st);
            s.current_executing_node = n;
            s.module_state.is_expression_static = false;
            Ok(Val::R(&code.consts[k as usize]))
        }
        Opnd::Stack => unreachable!(),
    }
}

/// A fused instruction's name or literal operand, evaluated as Load / Lit would.
#[inline(always)]
fn fused_operand(st: &StRef, code: &Code, o: Opnd, depth_off: u32) -> R<V> {
    match o {
        Opnd::Load(n, d) => {
            if d + depth_off > 1100 {
                return Err("error_max_stack_size_reached".into());
            }
            let s = stm(st);
            s.current_executing_node = n;
            let node = node_ref(n);
            let name = match &node.kind {
                NK::Value(name) => name,
                _ => unreachable!(),
            };
            let scope = s.module_state.call_stack.last().unwrap_or(&s.module_state.global_scope);
            let (v, is_static) = scope_lookup(scope, name, Some(&node.lookup))?;
            s.module_state.is_expression_static = is_static;
            Ok(v)
        }
        Opnd::Lit(n, d, k) => {
            if d + depth_off > 1100 {
                return Err("error_max_stack_size_reached".into());
            }
            let s = stm(st);
            s.current_executing_node = n;
            s.module_state.is_expression_static = false;
            Ok(code.consts[k as usize].clone())
        }
        Opnd::Stack => unreachable!(),
    }
}

/// index_at's read of one index; a dict and a number key looked up directly
#[inline(always)]
fn index_get1(target: &V, idx: &V, steps: &mut i32) -> R<V> {
    if let (V::Dict(d), V::Num(x)) = (target, idx) {
        // to_key and py_size of a number
        let key = Key::Num(if *x == 0.0 { 0 } else { x.to_bits() });
        return match d.borrow().get(&key) {
            Some(v) => {
                *steps = 1;
                Ok(v)
            }
            None => Err(err("error_key", &[nice_el(idx)])),
        };
    }
    index_at(target, std::slice::from_ref(idx), steps, None)
}

/// StoreIndex's work for `indexable[idx] op= rhs` (one index): the ops it costs
#[inline(always)]
fn store_index1(indexable: &V, idx: &V, rhs: V, op: &str) -> R<f64> {
    // a list and an in-range number: index_at's single index, done in place
    let fast = match (indexable, idx) {
        (V::List(l), V::Num(x)) => {
            let count = l.borrow().len() as f64;
            let mut num = *x;
            if num < 0.0 {
                num += count;
            }
            if num < 0.0 || num >= count || num.is_nan() { None } else { Some((l, num as i32 as usize)) }
        }
        _ => None,
    };
    Ok(match fast {
        None if op == "=" && matches!(indexable, V::Dict(_)) => {
            let V::Dict(d) = indexable else { unreachable!() };
            if idx.is_unhashable() {
                return Err(err("error_bad_key", &[nice_el(idx)]));
            }
            let key = to_key(idx)?;
            let n = py_size(idx).max(1);
            d.borrow_mut().put(key, idx.clone(), rhs);
            n as f64
        }
        Some((l, i)) if op == "=" => {
            vdrop(std::mem::replace(&mut l.borrow_mut()[i], rhs));
            1.0
        }
        Some((l, i)) if op == "+=" && matches!((&l.borrow()[i], &rhs), (V::Num(_), V::Num(_))) => {
            let mut b = l.borrow_mut();
            if let (V::Num(a), V::Num(r)) = (&mut b[i], &rhs) {
                *a += *r;
            }
            2.0
        }
        _ => store_index_slow(indexable, idx, rhs, op)?,
    })
}

#[inline(never)]
fn store_index_slow(indexable: &V, idx: &V, rhs: V, op: &str) -> R<f64> {
    let indices = std::slice::from_ref(idx);
    let mut steps = 0;
    let before = if op == "=" { None } else { Some(index_at(indexable, indices, &mut steps, None)?) };
    steps = 0;
    let (v, exec_time) = get_value_to_assign(before.as_ref(), &rhs, op)?;
    index_at(indexable, indices, &mut steps, Some(v))?;
    Ok(steps as f64 + exec_time)
}

/// a two-operand comparison: the fast path for two numbers, else compare_values
#[inline(always)]
fn compare_two(ops_t: &[Rc<str>], cops: &[COp], a: &V, b: &V) -> R<(bool, i32)> {
    if let (V::Num(x), V::Num(y)) = (a, b) {
        let (x, y) = (*x, *y);
        let c = if x > y { 1 } else if x < y { -1 } else { 0 };
        let f = match cops[0] {
            COp::Eq => Some(x == y),
            COp::Ne => Some(x != y),
            COp::Ge => Some(c >= 0),
            COp::Le => Some(c <= 0),
            COp::Gt => Some(c > 0),
            COp::Lt => Some(c < 0),
            _ => None,
        };
        if let Some(f) = f {
            return Ok((f, 1));
        }
    }
    if cops.len() == 1 {
        let mut steps = 0;
        let f = compare_one(ops_t[0].as_ref(), cops[0], a, b, &mut steps)?;
        return Ok((f, steps));
    }
    compare_values(ops_t, cops, &[a.clone(), b.clone()])
}

/// CondTest's work: clear the busy-wait markers, then the condition's truth.
#[inline(always)]
fn cond_truth(st: &StRef, cv: &V, items_spin: bool) -> R<bool> {
    let s = stm(st);
    s.wait_deadline = None;
    s.spin_loop = false;
    let condition = is_true_value(cv)?;
    if !condition && items_spin {
        s.spin_read = None;
        s.spin_period = None;
    }
    Ok(condition)
}

/// cond_truth of V::Bool(flag)
#[inline(always)]
fn cond_truth_bool(st: &StRef, flag: bool, items_spin: bool) -> bool {
    let s = stm(st);
    s.wait_deadline = None;
    s.spin_loop = false;
    if !flag && items_spin {
        s.spin_read = None;
        s.spin_period = None;
    }
    flag
}

/// the static depth of the ImportStart before an ImportLoad at `at`
fn import_depth(ops: &[Op], at: usize) -> u32 {
    let mut i = at;
    loop {
        if let Op::ImportStart(_, d) = ops[i] {
            return d;
        }
        i -= 1;
    }
}

fn busy_wait_name_ref(node: &Node) -> Option<&Rc<str>> {
    let cond = &node.slots[0];
    match &cond.slots.get(1).map(|n| &n.kind) {
        Some(NK::Value(name)) => Some(name),
        _ => None,
    }
}

/// BinaryNode.Execute's operator part, for everything but and / or / module access: the value
/// and the steps it costs.
fn binary_value(op: &str, bop: BOp, lhs: V, rhs: V) -> R<(V, i32)> {
    if !matches!(bop, BOp::And | BOp::Or | BOp::Dot) {
        let f = match (&lhs, &rhs) {
            (V::Func(f), _) => Some(f.clone()),
            (_, V::Func(f)) => Some(f.clone()),
            _ => None,
        };
        if let Some(f) = f {
            return Err(err("error_function_in_operator", &[f.name.to_string(), op.to_string()]));
        }
    }
    if let (BOp::Sub | BOp::Mul | BOp::Div | BOp::FloorDiv | BOp::Mod | BOp::Pow | BOp::Add, V::Num(a), V::Num(b)) = (bop, &lhs, &rhs) {
        let (a, b) = (*a, *b);
        if matches!(bop, BOp::Div | BOp::FloorDiv | BOp::Mod) && b == 0.0 {
            return Err("error_division_by_zero".into());
        }
        return Ok((
            V::Num(match bop {
                BOp::Add => a + b,
                BOp::Sub => a - b,
                BOp::Mul => a * b,
                BOp::Div => a / b,
                BOp::FloorDiv => (a / b).floor(),
                BOp::Mod => py_modulo(a, b),
                _ => a.powf(b),
            }),
            1,
        ));
    }
    let bad = || err("error_bad_bin_operator", &[op.to_string(), nice_el(&lhs), nice_el(&rhs)]);
    let mut steps: i32 = 0;
    let result: V = match bop {
        BOp::And | BOp::Or => {
            steps = 1;
            rhs.clone()
        }
        BOp::Index => {
            if !(lhs.is_seq() || matches!(lhs, V::Dict(_))) {
                return Err(err("error_index_on_non_indexable", &[nice_el(&lhs)]));
            }
            let indices = match &rhs {
                V::Seq(s) => s.clone(),
                _ => Rc::new(Vec::new()),
            };
            index_at(&lhs, &indices, &mut steps, None)?
        }
        BOp::Add => {
            if let (Some(a), Some(b)) = (lhs.num(), rhs.num()) {
                steps = 1;
                V::Num(a + b)
            } else if let (V::List(a), true) = (&lhs, rhs.is_seq()) {
                let mut out = a.borrow().clone();
                out.extend(seq_items(&rhs));
                steps = (out.len() as i32).max(1);
                new_list(out)
            } else if let (V::Tuple(a), V::Tuple(b)) = (&lhs, &rhs) {
                let mut out = a.to_vec();
                out.extend(b.iter().cloned());
                steps = (out.len() as i32).max(1);
                V::Tuple(Rc::new(out))
            } else if let (V::Str(a), V::Str(b)) = (&lhs, &rhs) {
                steps = ((a.chars().count() + b.chars().count()) as i32).max(1);
                new_str(&format!("{}{}", a, b))
            } else {
                return Err(bad());
            }
        }
        BOp::Dot => match &rhs {
            V::Func(f) => {
                steps = 0;
                V::Func(Rc::new(PyFunc {
                    name: f.name.clone(),
                    syntax_tree: f.syntax_tree.clone(),
                    parent_scope: f.parent_scope.clone(),
                    binding: f.binding,
                    bidx: f.bidx,
                    method_object: Some(lhs.clone()),
                    is_free: f.is_free,
                }))
            }
            _ => return Err("error_unknown_method".into()),
        },
        _ => {
            if matches!(bop, BOp::Div | BOp::FloorDiv | BOp::Mod) && rhs.num() == Some(0.0) {
                return Err("error_division_by_zero".into());
            }
            let (a, b) = match (lhs.num(), rhs.num()) {
                (Some(a), Some(b)) => (a, b),
                _ => return Err(bad()),
            };
            steps = 1;
            V::Num(match bop {
                BOp::Sub => a - b,
                BOp::Mul => a * b,
                BOp::Div => a / b,
                BOp::FloorDiv => (a / b).floor(),
                BOp::Mod => py_modulo(a, b),
                BOp::Pow => a.powf(b),
                _ => return Err(bad()),
            })
        }
    };
    Ok((result, steps))
}

/// ComparisonNode.Execute's operator part: the result and the steps it costs.
/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn compare_values(ops: &[Rc<str>], cops: &[COp], operands: &[V]) -> R<(bool, i32)> {
    let mut steps: i32 = 0;
    let mut flag = true;
    for i in 0..ops.len() {
        let flag2 = compare_one(ops[i].as_ref(), cops[i], &operands[i], &operands[i + 1], &mut steps)?;
        flag = flag && flag2;
        if !flag {
            break;
        }
    }
    Ok((flag, steps))
}

/// one link of compare_values: `a text b`
#[inline(never)]
fn compare_one(text: &str, cop: COp, a: &V, b: &V, steps: &mut i32) -> R<bool> {
    {
        let f = match (a, b) {
            (V::Func(f), _) => Some(f.clone()),
            (_, V::Func(f)) => Some(f.clone()),
            _ => None,
        };
        if let Some(f) = f {
            return Err(err("error_function_in_operator", &[f.name.to_string(), text.to_string()]));
        }
        let is_in = matches!(cop, COp::In | COp::NotIn);
        if is_in && !(matches!(b, V::Dict(_) | V::Set(_)) || b.is_seq()) {
            return Err(err("error_bad_unary_operator", &[text.to_string(), nice_el(b)]));
        }
        let flag2 = match cop {
            COp::Eq => py_equals(a, b, steps)?,
            COp::Ne => !py_equals(a, b, steps)?,
            COp::Ge => deep_compare(a, b, text, steps)? >= 0,
            COp::Le => deep_compare(a, b, text, steps)? <= 0,
            COp::Gt => deep_compare(a, b, text, steps)? > 0,
            COp::Lt => deep_compare(a, b, text, steps)? < 0,
            COp::In | COp::NotIn => {
                let found = match b {
                    V::Dict(d) | V::Set(d) => {
                        let key = to_key(a)?;
                        let r = d.borrow().contains(&key);
                        *steps += py_size(a);
                        r
                    }
                    _ => seq_contains(b, a, steps)?,
                };
                if cop == COp::In { found } else { !found }
            }
            _ => true,
        };
        Ok(flag2)
    }
}

// ---------------------------------------------------------------------------------------------
// BuiltinFunctions: each returns the ops it costs right away; world access is deferred by
// setting currentSideEffect, which Execution.ApplySideEffect performs when it is this drone's turn.
// ---------------------------------------------------------------------------------------------
fn wrong_args(i: usize, function: &str, v: &V) -> String {
    err("error_wrong_args", &[(i + 1).to_string(), format!("{}()", function), nice_el(v)])
}
#[inline(always)]
fn correct_count(parameters: &[V], n: usize, function: &str) -> R<()> {
    if parameters.len() != n {
        return wrong_count(parameters, n, function);
    }
    Ok(())
}
#[cold]
#[inline(never)]
fn wrong_count(parameters: &[V], n: usize, function: &str) -> R<()> {
    Err(err(
        "error_wrong_number_args",
        &[format!("{}()", function), n.to_string(), nice_el(&V::Tuple(Rc::new(parameters.to_vec())))],
    ))
}
fn no_params(parameters: &[V], function: &str) -> R<()> {
    if !parameters.is_empty() {
        return Err(err("error_expected_no_args", &[format!("{}()", function)]));
    }
    Ok(())
}
fn arg_dir(parameters: &[V], i: usize, function: &str) -> R<u8> {
    match &parameters[i] {
        V::Dir(d) => Ok(*d),
        v => Err(wrong_args(i, function, v)),
    }
}
fn arg_num(parameters: &[V], i: usize, function: &str) -> R<f64> {
    parameters[i].num().ok_or_else(|| wrong_args(i, function, &parameters[i]))
}
fn arg_const(parameters: &[V], i: usize, ns: u8, function: &str) -> R<&'static str> {
    match &parameters[i] {
        V::Const(n, name) if *n == ns => Ok(name),
        v => Err(wrong_args(i, function, v)),
    }
}
/// the "optional direction" pattern of get_entity_type / get_ground_type / measure / get_pos_z
fn opt_dir(parameters: &[V], function: &str) -> R<Option<u8>> {
    if parameters.is_empty() || (parameters.len() == 1 && parameters[0].is_none()) {
        return Ok(None);
    }
    correct_count(parameters, 1, function)?;
    Ok(Some(arg_dir(parameters, 0, function)?))
}

/// (kept out of line: the interpreter loop stays small)
#[inline(never)]
fn call_builtin(bidx: u8, parameters: &[V], st: &StRef) -> R<f64> {
    {
        // only these leave a loop pass steady (see PassMark): the rest change something or read
        // something that changes on its own
        let s = stm(st);
        if s.pass_rec
            && !matches!(
                bidx,
                B_LEN | B_ABS | B_MIN | B_MAX | B_STR | B_RANGE | B_LIST | B_SET | B_DICT | B_CAN_HARVEST | B_GET_ENTITY_TYPE
                    | B_GET_GROUND_TYPE | B_GET_POS_X | B_GET_POS_Y | B_GET_WORLD_SIZE | B_MEASURE | B_CAN_MOVE | B_GET_WATER
            )
        {
            s.cell_cur.bad = true;
        }
    }
    let name: &'static str = FUNCTION_LIST[bidx as usize].0;
    let p = parameters;
    let side = |se: SE| -> R<f64> {
        st.borrow_mut().set_se(se);
        Ok(0.0)
    };
    let ret = |v: V, ops: f64| -> R<f64> {
        st.borrow_mut().module_state.return_value = v;
        Ok(ops)
    };
    match bidx {
        B_DO_A_FLIP => {
            no_params(p, name)?;
            side(SE::DoAFlip)
        }
        B_PET_THE_PIGGY => {
            no_params(p, name)?;
            side(SE::PetThePiggy)
        }
        B_TAP => {
            no_params(p, name)?;
            let secs = dur_seconds(st.borrow().sh.op_duration_ns.get());
            Ok((0.1 / secs).floor())
        }
        B_PRINT => {
            let s = p.iter().map(nice).collect::<Vec<_>>().join(" ");
            side(SE::Print(s))
        }
        B_QUICK_PRINT => {
            let s = p.iter().map(nice).collect::<Vec<_>>().join(" ");
            st.borrow().sh.log(&s);
            ret(V::None, 0.0)
        }
        B_CHANGE_HAT => {
            correct_count(p, 1, name)?;
            side(SE::ChangeHat(arg_const(p, 0, NS_HATS, name)?))
        }
        B_MIN | B_MAX => {
            let is_max = name == "max";
            let key = if is_max { "error_wrong_use_of_max" } else { "error_wrong_use_of_min" };
            if p.is_empty() {
                return Err(err(key, &["[]".to_string()]));
            }
            let items: Vec<V> = if p.len() == 1 {
                if !is_enumerable(&p[0]) {
                    return Err(wrong_args(0, name, &p[0]));
                }
                enumerate(&p[0])
            } else {
                p.to_vec()
            };
            if items.is_empty() {
                return Err(err(key, &[nice_el(&p[0])]));
            }
            let mut steps = 0;
            let mut best = items[0].clone();
            for item in items.iter() {
                if deep_compare(item, &best, name, &mut steps)? * (if is_max { 1 } else { -1 }) > 0 {
                    best = item.clone();
                }
            }
            ret(best, OPERATION_OPS * steps.max(1) as f64)
        }
        B_ABS => {
            correct_count(p, 1, name)?;
            ret(V::Num(arg_num(p, 0, name)?.abs()), OPERATION_OPS)
        }
        B_SWAP => {
            correct_count(p, 1, name)?;
            side(SE::Swap(arg_dir(p, 0, name)?))
        }
        B_HARVEST => {
            no_params(p, name)?;
            side(SE::Harvest)
        }
        B_CAN_HARVEST => {
            no_params(p, name)?;
            side(SE::CanHarvest)
        }
        B_PLANT => {
            correct_count(p, 1, name)?;
            side(SE::Plant(arg_const(p, 0, NS_ENTITIES, name)?))
        }
        B_TILL => {
            no_params(p, name)?;
            side(SE::Till)
        }
        B_USE_ITEM => {
            let num;
            if p.len() == 1 {
                num = 1;
            } else {
                correct_count(p, 2, name)?;
                arg_const(p, 0, NS_ITEMS, name)?;
                num = arg_num(p, 1, name)? as i32;
            }
            let item = arg_const(p, 0, NS_ITEMS, name)?;
            if num < 1 {
                return Err(err("error_negative_use_item", &[num.to_string()]));
            }
            side(SE::UseItem(item, num))
        }
        B_GET_WATER => {
            no_params(p, name)?;
            side(SE::GetWater)
        }
        B_MOVE => {
            correct_count(p, 1, name)?;
            side(SE::Move(arg_dir(p, 0, name)?))
        }
        B_CAN_MOVE => {
            correct_count(p, 1, name)?;
            side(SE::CanMove(arg_dir(p, 0, name)?))
        }
        B_GET_ENTITY_TYPE => side(SE::GetEntityType(opt_dir(p, name)?)),
        B_GET_GROUND_TYPE => side(SE::GetGroundType(opt_dir(p, name)?)),
        B_MEASURE => side(SE::Measure(opt_dir(p, name)?)),
        B_GET_POS_Z => {
            opt_dir(p, name)?;
            side(SE::GetPosZ)
        }
        B_GET_TIME => {
            no_params(p, name)?;
            side(SE::GetTime)
        }
        B_GET_TICK_COUNT => {
            no_params(p, name)?;
            let v = {
                let s = st.borrow();
                (*s.op()) - s.start_op_count
            };
            ret(V::Num(v), 0.0)
        }
        B_RANDOM => {
            no_params(p, name)?;
            let v = st.borrow_mut().random_random.next_double();
            ret(V::Num(v), OPERATION_OPS)
        }
        B_GET_POS_X => {
            no_params(p, name)?;
            side(SE::GetPosX)
        }
        B_GET_POS_Y => {
            no_params(p, name)?;
            side(SE::GetPosY)
        }
        B_GET_WORLD_SIZE => {
            no_params(p, name)?;
            side(SE::GetWorldSize)
        }
        B_RANGE => {
            let (start, end, step);
            if p.len() >= 3 {
                correct_count(p, 3, name)?;
                start = arg_num(p, 0, name)?;
                end = arg_num(p, 1, name)?;
                step = arg_num(p, 2, name)?;
            } else if p.len() == 2 {
                start = arg_num(p, 0, name)?;
                end = arg_num(p, 1, name)?;
                step = 1.0;
            } else {
                correct_count(p, 1, name)?;
                start = 0.0;
                end = arg_num(p, 0, name)?;
                step = 1.0;
            }
            if step.abs() < 0.01 {
                return Err("error_zero_step_size".into());
            }
            ret(V::Range(start, end, step), OPERATION_OPS)
        }
        B_LEN => {
            correct_count(p, 1, name)?;
            let n = match &p[0] {
                V::Dict(d) | V::Set(d) => d.borrow().len(),
                v if v.is_seq() => seq_len(v),
                v => return Err(wrong_args(0, name, v)),
            };
            ret(V::Num(n as f64), OPERATION_OPS)
        }
        B_NUM_ITEMS => {
            correct_count(p, 1, name)?;
            side(SE::NumItems(arg_const(p, 0, NS_ITEMS, name)?))
        }
        B_GET_COST => {
            if !p.is_empty() && matches!(p[0], V::Const(NS_UNLOCKS, _)) {
                if p.len() == 1 {
                    side(SE::GetCost(p[0].clone(), None))
                } else {
                    correct_count(p, 2, name)?;
                    arg_num(p, 1, name)?;
                    side(SE::GetCost(p[0].clone(), Some(p[1].clone())))
                }
            } else {
                correct_count(p, 1, name)?;
                arg_const(p, 0, NS_ENTITIES, name)?;
                side(SE::GetCost(p[0].clone(), None))
            }
        }
        B_GET_COMPANION => {
            no_params(p, name)?;
            side(SE::GetCompanion)
        }
        B_CLEAR => {
            no_params(p, name)?;
            side(SE::Clear)
        }
        B_UNLOCK => {
            correct_count(p, 1, name)?;
            side(SE::Unlock(arg_const(p, 0, NS_UNLOCKS, name)?))
        }
        B_NUM_UNLOCKED => {
            correct_count(p, 1, name)?;
            match &p[0] {
                V::Const(ns, _) if *ns == NS_UNLOCKS || *ns == NS_ITEMS || *ns == NS_HATS || *ns == NS_ENTITIES => {
                    side(SE::NumUnlocked(p[0].clone()))
                }
                v => Err(wrong_args(0, name, v)),
            }
        }
        B_STR => {
            if p.is_empty() {
                return ret(new_str(""), OPERATION_OPS);
            }
            correct_count(p, 1, name)?;
            ret(new_str(&nice(&p[0])), OPERATION_OPS)
        }
        B_LIST => {
            if p.is_empty() {
                return ret(new_list(Vec::new()), OPERATION_OPS);
            }
            correct_count(p, 1, name)?;
            if !is_enumerable(&p[0]) {
                return Err(wrong_args(0, name, &p[0]));
            }
            if p[0].is_seq() && seq_len(&p[0]) > 100000 {
                return Err("error_sequence_too_large".into());
            }
            let items = enumerate(&p[0]);
            let n = items.len();
            ret(new_list(items), OPERATION_OPS * (1 + n) as f64)
        }
        B_SET => {
            if p.is_empty() {
                return ret(V::Set(Rc::new(RefCell::new(DMap::new(true)))), OPERATION_OPS);
            }
            correct_count(p, 1, name)?;
            if !is_enumerable(&p[0]) {
                return Err(wrong_args(0, name, &p[0]));
            }
            if p[0].is_seq() && seq_len(&p[0]) > 100000 {
                return Err("error_sequence_too_large".into());
            }
            let mut set = DMap::new(true);
            for item in enumerate(&p[0]).iter() {
                if item.is_unhashable() {
                    return Err(err("error_bad_key", &[nice_el(item)]));
                }
                let key = to_key(item)?;
                if !set.contains(&key) {
                    set.insert_new(key, item.clone(), V::None);
                }
            }
            let n = set.len();
            ret(V::Set(Rc::new(RefCell::new(set))), OPERATION_OPS * (1 + n) as f64)
        }
        B_DICT => {
            if p.is_empty() {
                return ret(V::Dict(Rc::new(RefCell::new(DMap::new(false)))), OPERATION_OPS);
            }
            correct_count(p, 1, name)?;
            let src = match &p[0] {
                V::Dict(d) => d.clone(),
                v => return Err(wrong_args(0, name, v)),
            };
            let mut copy = DMap::new(false);
            for (k, v) in src.borrow().entries().iter() {
                copy.put(to_key(k)?, k.clone(), v.clone());
            }
            let n = copy.len();
            ret(V::Dict(Rc::new(RefCell::new(copy))), OPERATION_OPS * (1 + 2 * n) as f64)
        }
        B_SET_EXECUTION_SPEED => {
            correct_count(p, 1, name)?;
            side(SE::SetExecutionSpeed(arg_num(p, 0, name)?))
        }
        B_SET_WORLD_SIZE => {
            correct_count(p, 1, name)?;
            side(SE::SetWorldSize(arg_num(p, 0, name)?))
        }
        B_SPAWN_DRONE => {
            match p.first() {
                Some(V::Func(f)) => {
                    if f.syntax_tree.is_none() {
                        return Err("error_spawn_drone_builtin".into());
                    }
                }
                Some(v) => return Err(wrong_args(0, name, v)),
                None => return Err(err("error_wrong_number_args", &["spawn_drone()".into(), "1".into(), "()".into()])),
            }
            side(SE::SpawnDrone(parameters.to_vec()))
        }
        B_WAIT_FOR | B_HAS_FINISHED => {
            correct_count(p, 1, name)?;
            let h = match &p[0] {
                V::Handle(h) => h.clone(),
                v => return Err(wrong_args(0, name, v)),
            };
            side(if name == "wait_for" { SE::Await(h) } else { SE::HasFinished(h) })
        }
        B_NUM_DRONES => {
            no_params(p, name)?;
            side(SE::NumDrones)
        }
        B_MAX_DRONES => {
            no_params(p, name)?;
            side(SE::MaxDrones)
        }
        B_APPEND => {
            correct_count(p, 2, name)?;
            match &p[0] {
                V::List(l) => l.borrow_mut().push(p[1].clone()),
                v => return Err(wrong_args(0, name, v)),
            }
            ret(V::None, OPERATION_OPS)
        }
        B_ADD => {
            correct_count(p, 2, name)?;
            let set = match &p[0] {
                V::Set(s) => s.clone(),
                v => return Err(wrong_args(0, name, v)),
            };
            if p[1].is_unhashable() {
                return Err(err("error_bad_key", &[nice_el(&p[1])]));
            }
            let key = to_key(&p[1])?;
            if !set.borrow().contains(&key) {
                set.borrow_mut().insert_new(key, p[1].clone(), V::None);
            }
            ret(V::None, OPERATION_OPS * py_size(&p[1]) as f64)
        }
        B_REMOVE => {
            if let Some(V::List(l)) = p.first() {
                correct_count(p, 2, name)?;
                let mut steps = 0;
                let mut flag = false;
                let count = l.borrow().len();
                for i in 0..count {
                    let item = l.borrow()[i].clone();
                    if py_equals(&item, &p[1], &mut steps)? {
                        l.borrow_mut().remove(i);
                        flag = true;
                        steps += (l.borrow().len() - i) as i32;
                        break;
                    }
                }
                if !flag {
                    return Err(err("error_list_element_not_found", &[nice_el(&p[1])]));
                }
                return ret(V::None, OPERATION_OPS * steps as f64);
            }
            if let Some(V::Set(s)) = p.first() {
                correct_count(p, 2, name)?;
                let key = to_key(&p[1])?;
                if !s.borrow().contains(&key) {
                    return Err(err("error_set_element_not_found", &[nice_el(&p[1])]));
                }
                s.borrow_mut().remove(&key);
                return ret(V::None, OPERATION_OPS * py_size(&p[1]) as f64);
            }
            Err(err("error_remove_on_non_list_or_set", &[nice_el(p.first().unwrap_or(&V::None))]))
        }
        B_POP => {
            if let Some(V::List(l)) = p.first() {
                let mut num: i64 = -1;
                if p.len() > 1 {
                    correct_count(p, 2, name)?;
                    num = arg_num(p, 1, name)?.floor() as i32 as i64;
                }
                let count = l.borrow().len() as i64;
                if num < 0 {
                    num += count;
                }
                if num < 0 || num >= count {
                    return Err(err("error_index_out_of_bounds", &[num.to_string(), nice_el(&p[0])]));
                }
                let value = l.borrow_mut().remove(num as usize);
                let ops = OPERATION_OPS * (l.borrow().len() as i64 - num + 1) as f64;
                return ret(value, ops);
            }
            if let Some(V::Dict(d)) = p.first() {
                correct_count(p, 2, name)?;
                let key = to_key(&p[1])?;
                if !d.borrow().contains(&key) {
                    return Err(err("error_set_element_not_found", &[nice_el(&p[1])]));
                }
                let value = d.borrow_mut().remove(&key).unwrap();
                return ret(value, OPERATION_OPS * py_size(&p[1]) as f64);
            }
            Err(err("error_pop_on_non_dict_or_list", &[nice_el(p.first().unwrap_or(&V::None))]))
        }
        B_INSERT => {
            correct_count(p, 3, name)?;
            let l = match &p[0] {
                V::List(l) => l.clone(),
                v => return Err(wrong_args(0, name, v)),
            };
            let mut num = arg_num(p, 1, name)?.floor() as i32 as i64;
            let count = l.borrow().len() as i64;
            if num < 0 {
                num += count;
            }
            if num < 0 || num > count {
                return Err(err("error_index_out_of_bounds", &[num.to_string(), nice_el(&p[0])]));
            }
            let result = OPERATION_OPS * (count - num + 1) as f64;
            l.borrow_mut().insert(num as usize, p[2].clone());
            ret(V::None, result)
        }
        B_PLACE | B_LEADERBOARD_RUN | B_SIMULATE | B_DIG | B_GET_HARDNESS | B_GET_STABILITY | B_PROSPECT_IRON
        | B_PROSPECT_QUARTZ | B_PUSH | B_CAN_PUSH | B_JUMP | B_HOVER | B_GET_HOVER => side(SE::NotPorted(name)),
        _ => Err(err("error_name_not_defined", &[name.to_string()])),
    }
}

// ---------------------------------------------------------------------------------------------
// Entities
// ---------------------------------------------------------------------------------------------
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum EC {
    Growable,
    Bush,
    Tree,
    Cactus,
    Pumpkin,
    DeadPumpkin,
    Sunflower,
    Hedge,
    Treasure,
    Dinosaur,
    Apple,
}

fn entity_class(so: &EntSO) -> Option<EC> {
    Some(match so.class {
        "Growable" => EC::Growable,
        "BushPlant" => EC::Bush,
        "TreePlant" => EC::Tree,
        "Cactus" => EC::Cactus,
        "Pumpkin" => EC::Pumpkin,
        "DeadPumpkin" => EC::DeadPumpkin,
        "Sunflower" => EC::Sunflower,
        "HedgePlant" => EC::Hedge,
        "Treasure" => EC::Treasure,
        "Dinosaur" => EC::Dinosaur,
        "Apple" => EC::Apple,
        _ => return None,
    })
}

struct Ent {
    so: &'static EntSO,
    class: EC,
    x: i32,
    y: i32,
    orientation: u8,
    // Growable
    is_grown: bool,
    grow_time: i64,
    prev_grow_time_factor: f64,
    grow_start: i64,
    grown_percent: f64,
    random_factor: f32,
    companion_type: &'static str,
    companion_pos: (i32, i32),
    comp_queried: bool,
    planted_by: usize,
    comp_ever_matched: bool,
    comp_visited_by_owner: bool,
    weird: bool,
    grow_timer: Option<Rc<Timer>>,
    // Cactus / Sunflower
    number: i32,
    is_popped: bool,
    plant_time: i64,
    grown_time: i64,
    get_boost: bool,
    // Pumpkin
    mysterious_number: f64,
    // HedgePlant / Treasure
    walls: Rc<RefCell<[bool; 4]>>,
    maze_size: i32,
    low_left_corner: (i32, i32),
    removed: bool,
    treasure_factor: i32,
    next_pos: (i32, i32),
    start_time: i64,
    repositioning: bool,
    // Dinosaur
    is_in_snake: bool,
    can_move_to: bool,
    drone_uid: u64,
    // Apple
    apple_next_pos: (i32, i32),
    has_next_pos: bool,
    // WASTE_DIAG / WATER_DIAG (audit): plant time, water tanks, pours, and soil water before/after pour
    aw_t: i64,
    aw_w: f32,
    aw_p: u16,
    aw_w0: f32,
    aw_w1: f32,
}
type E = Rc<RefCell<Ent>>;

/// An entity holds its grow timer and the timer holds the entity; when a run's farm goes away,
/// unlink them so neither keeps the other alive.
impl Drop for Sim {
    fn drop(&mut self) {
        for c in self.cells.iter() {
            if let Some(e) = &c.entity {
                if let Ok(mut b) = e.try_borrow_mut() {
                    b.grow_timer = None;
                }
            }
        }
        for (t, _) in self.timers.nodes.iter() {
            if let TimerFn::Grow(e) | TimerFn::CompleteRepositioning(e) = &t.func {
                if let Ok(mut b) = e.try_borrow_mut() {
                    b.grow_timer = None;
                }
            }
        }
    }
}

fn same(a: &E, b: &E) -> bool {
    Rc::ptr_eq(a, b)
}
fn eptr(e: &E) -> usize {
    Rc::as_ptr(e) as *const u8 as usize
}
fn is_growable(c: EC) -> bool {
    matches!(c, EC::Growable | EC::Bush | EC::Tree | EC::Cactus | EC::Pumpkin | EC::Sunflower | EC::Apple)
}
fn is_hedge(c: EC) -> bool {
    matches!(c, EC::Hedge | EC::Treasure)
}

#[derive(Clone)]
struct GridCell {
    entity: Option<E>,
    water_volume: f64,
    cactus_number: i32,
    ground: &'static str,
}

enum TimerFn {
    Grow(E),
    WaterDecay,
    ReceiveWater,
    ReceiveFertilizer,
    UsePower,
    CompleteRepositioning(E),
}
struct Timer {
    func: TimerFn,
    stopped: Cell<bool>,
}

#[derive(Clone, Copy, PartialEq, Eq)]
struct RectInt {
    x: i32,
    y: i32,
    w: i32,
    h: i32,
}
impl RectInt {
    fn x_max(&self) -> i32 {
        self.x + self.w
    }
    fn y_max(&self) -> i32 {
        self.y + self.h
    }
    fn positions(&self) -> Vec<(i32, i32)> {
        let mut out = Vec::new();
        for i in self.x..=self.x_max() {
            for j in self.y..=self.y_max() {
                out.push((i, j));
            }
        }
        out
    }
}

struct DinosaurHat {
    tail: VecDeque<E>,
    target: Option<E>,
    free_cells: Vec<(i32, i32)>,
    /// FindFreeCells' hash set: its flood fill ignores what is on a cell, so the set is every cell
    /// of the farm, and two of them differ only if the farm's size does. Kept as that size.
    snake_surface: Option<(i32, i32)>,
    ops: i32,
    equip_time: i64,
}

struct Hat {
    name: &'static str,
    default_hat: bool,
    dino: Option<Box<DinosaurHat>>,
}

fn create_hat(name: &'static str, is_default: bool) -> Hat {
    let dino = if name == "dinosaur_hat" {
        Some(Box::new(DinosaurHat {
            tail: VecDeque::new(),
            target: None,
            free_cells: Vec::new(),
            snake_surface: None,
            ops: 400,
            equip_time: 0,
        }))
    } else {
        None
    };
    Hat { name, default_hat: is_default, dino }
}
/// HatSO.preventWrapping / preventHover: only the dinosaur hat has them on the surface farm
fn hat_prevents_wrapping(name: &str) -> bool {
    name == "dinosaur_hat"
}

struct Drone {
    x: i32,
    y: i32,
    drone_id: i32,
    uid: u64,
    flight_height: i32,
    hat: Hat,
    /// ACT_COST idiom rules: the drone mutated its cell since it last moved
    ac_mut: bool,
}

/// bit i set where !(ops[i] > x) (at most 64 slots)
#[inline(always)]
fn not_above(ops: &[f64], x: f64) -> u64 {
    #[cfg(target_arch = "x86_64")]
    {
        if std::arch::is_x86_feature_detected!("avx2") {
            return unsafe { not_above_avx2(ops, x) };
        }
    }
    not_above_sse2(ops, x)
}

/// the sum of ops[i] - lasts[i], setting lasts to ops (PState::consume_ops for every drone; op
/// counts are whole numbers, so the sum is exact in any order)
#[inline(always)]
fn consume_all(ops: &[f64], lasts: &mut [f64]) -> f64 {
    #[cfg(target_arch = "x86_64")]
    {
        if std::arch::is_x86_feature_detected!("avx2") {
            return unsafe { consume_all_avx2(ops, lasts) };
        }
    }
    let n = ops.len();
    let mut acc = [0.0f64; 4];
    let mut i = 0;
    while i + 4 <= n {
        for k in 0..4 {
            acc[k] += ops[i + k] - lasts[i + k];
            lasts[i + k] = ops[i + k];
        }
        i += 4;
    }
    while i < n {
        acc[0] += ops[i] - lasts[i];
        lasts[i] = ops[i];
        i += 1;
    }
    (acc[0] + acc[1]) + (acc[2] + acc[3])
}

#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2")]
unsafe fn consume_all_avx2(ops: &[f64], lasts: &mut [f64]) -> f64 {
    use std::arch::x86_64::*;
    let n = ops.len();
    let mut acc = _mm256_setzero_pd();
    let mut i = 0;
    while i + 4 <= n {
        let o = _mm256_loadu_pd(ops.as_ptr().add(i));
        let l = _mm256_loadu_pd(lasts.as_ptr().add(i));
        acc = _mm256_add_pd(acc, _mm256_sub_pd(o, l));
        _mm256_storeu_pd(lasts.as_mut_ptr().add(i), o);
        i += 4;
    }
    let mut a = [0.0f64; 4];
    _mm256_storeu_pd(a.as_mut_ptr(), acc);
    let mut tail = 0.0;
    while i < n {
        tail += ops[i] - lasts[i];
        lasts[i] = ops[i];
        i += 1;
    }
    (a[0] + a[1]) + (a[2] + a[3]) + tail
}

/// not_above, four lanes at a time
#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2")]
unsafe fn not_above_avx2(ops: &[f64], x: f64) -> u64 {
    use std::arch::x86_64::*;
    let vx = _mm256_set1_pd(x);
    let mut out = 0u64;
    let mut i = 0;
    while i + 4 <= ops.len() {
        // !(a > x): not-greater-than, unordered true (as for NaN)
        let c = _mm256_cmp_pd::<_CMP_NGT_UQ>(_mm256_loadu_pd(ops.as_ptr().add(i)), vx);
        out |= (_mm256_movemask_pd(c) as u64) << i;
        i += 4;
    }
    while i < ops.len() {
        out |= (!(ops[i] > x) as u64) << i;
        i += 1;
    }
    out
}

#[inline(always)]
fn not_above_sse2(ops: &[f64], x: f64) -> u64 {
    #[cfg(target_arch = "x86_64")]
    unsafe {
        use std::arch::x86_64::*;
        let vx = _mm_set1_pd(x);
        let mut out = 0u64;
        let mut i = 0;
        while i + 2 <= ops.len() {
            let c = _mm_cmpngt_pd(_mm_loadu_pd(ops.as_ptr().add(i)), vx);
            out |= (_mm_movemask_pd(c) as u64) << i;
            i += 2;
        }
        if i < ops.len() {
            out |= (!(ops[i] > x) as u64) << i;
        }
        out
    }
    #[cfg(not(target_arch = "x86_64"))]
    {
        let mut out = 0u64;
        for (i, o) in ops.iter().enumerate() {
            out |= (!(*o > x) as u64) << i;
        }
        out
    }
}

/// the least ops[i] with bit i of `mask` set, or infinity (at most 64 slots; op counts are never NaN,
/// so the order of the minimum does not matter)
#[inline(always)]
fn masked_min(ops: &[f64], mask: u64) -> f64 {
    #[cfg(target_arch = "x86_64")]
    {
        if std::arch::is_x86_feature_detected!("avx2") {
            return unsafe { masked_min_avx2(ops, mask) };
        }
    }
    masked_min_sse2(ops, mask)
}

/// masked_min, four lanes at a time
#[cfg(target_arch = "x86_64")]
#[target_feature(enable = "avx2")]
unsafe fn masked_min_avx2(ops: &[f64], mask: u64) -> f64 {
    use std::arch::x86_64::*;
    let inf = _mm256_set1_pd(f64::INFINITY);
    let bits = _mm256_set_epi64x(8, 4, 2, 1);
    let (mut m0, mut m1) = (inf, inf);
    let n = ops.len();
    let mut i = 0;
    while i + 8 <= n {
        let a = _mm256_cmpeq_epi64(_mm256_and_si256(_mm256_set1_epi64x((mask >> i) as i64), bits), bits);
        let b = _mm256_cmpeq_epi64(_mm256_and_si256(_mm256_set1_epi64x((mask >> (i + 4)) as i64), bits), bits);
        let va = _mm256_loadu_pd(ops.as_ptr().add(i));
        let vb = _mm256_loadu_pd(ops.as_ptr().add(i + 4));
        m0 = _mm256_min_pd(m0, _mm256_blendv_pd(inf, va, _mm256_castsi256_pd(a)));
        m1 = _mm256_min_pd(m1, _mm256_blendv_pd(inf, vb, _mm256_castsi256_pd(b)));
        i += 8;
    }
    let m = _mm256_min_pd(m0, m1);
    let lo = _mm256_castpd256_pd128(m);
    let hi = _mm256_extractf128_pd(m, 1);
    let m2 = _mm_min_pd(lo, hi);
    let mut out = _mm_cvtsd_f64(m2).min(_mm_cvtsd_f64(_mm_unpackhi_pd(m2, m2)));
    while i < n {
        if mask >> i & 1 != 0 {
            out = out.min(ops[i]);
        }
        i += 1;
    }
    out
}

#[inline(always)]
fn masked_min_sse2(ops: &[f64], mask: u64) -> f64 {
    #[cfg(target_arch = "x86_64")]
    unsafe {
        use std::arch::x86_64::*;
        // lane masks for two bits
        let lanes = [
            _mm_castsi128_pd(_mm_set_epi64x(0, 0)),
            _mm_castsi128_pd(_mm_set_epi64x(0, -1)),
            _mm_castsi128_pd(_mm_set_epi64x(-1, 0)),
            _mm_castsi128_pd(_mm_set_epi64x(-1, -1)),
        ];
        let inf = _mm_set1_pd(f64::INFINITY);
        let (mut m0, mut m1) = (inf, inf);
        let n = ops.len();
        let mut i = 0;
        while i + 4 <= n {
            let a = lanes[(mask >> i & 3) as usize];
            let b = lanes[(mask >> (i + 2) & 3) as usize];
            let va = _mm_loadu_pd(ops.as_ptr().add(i));
            let vb = _mm_loadu_pd(ops.as_ptr().add(i + 2));
            m0 = _mm_min_pd(m0, _mm_or_pd(_mm_and_pd(a, va), _mm_andnot_pd(a, inf)));
            m1 = _mm_min_pd(m1, _mm_or_pd(_mm_and_pd(b, vb), _mm_andnot_pd(b, inf)));
            i += 4;
        }
        let m = _mm_min_pd(m0, m1);
        let mut out = _mm_cvtsd_f64(m).min(_mm_cvtsd_f64(_mm_unpackhi_pd(m, m)));
        while i < n {
            if mask >> i & 1 != 0 {
                out = out.min(ops[i]);
            }
            i += 1;
        }
        out
    }
    #[cfg(not(target_arch = "x86_64"))]
    {
        let mut out = f64::INFINITY;
        for (i, o) in ops.iter().enumerate() {
            if mask >> i & 1 != 0 {
                out = out.min(*o);
            }
        }
        out
    }
}

/// slots in Execution::hot: drone ids stay below this
const MAX_DRONE_SLOTS: usize = 1024;

struct Execution {
    states: Vec<Option<StRef>>,
    /// each drone's Hot record, by drone id; allocated once, so the drones' pointers into it hold
    hot: Vec<Hot>,
    /// by drone id, as plain arrays for the scheduler's scans: op count, consumed op count, flags
    /// (an empty slot keeps ops == lasts and flags 0)
    ops: Vec<f64>,
    lasts: Vec<f64>,
    flags: Vec<u8>,
    fbits: Box<FBits>,
    main_state: Option<StRef>,
    global_op_count: f64,
    next_execution_time: i64,
    stopped: bool,
}

type Items = Vec<f64>;
fn empty_items() -> Items {
    vec![0.0; ITEM_NAMES.len()]
}
fn one_item(name: &str, n: f64) -> Items {
    let mut it = empty_items();
    it[item_id(name)] = n;
    it
}
fn cost_block(cost: &[(&str, f64)], factor: f64) -> Items {
    let mut it = empty_items();
    for (name, n) in cost {
        it[item_id(name)] = n * factor;
    }
    it
}

const DIRS: [(i32, i32); 4] = [(0, 1), (1, 0), (0, -1), (-1, 0)];
fn reverse_dir(d: u8) -> u8 {
    (d + 2) % 4
}

fn cactus_lb_diag_level() -> usize {
    static L: std::sync::OnceLock<usize> = std::sync::OnceLock::new();
    *L.get_or_init(|| {
        std::env::var("CACTUS_LB_DIAG")
            .ok()
            .and_then(|v| v.parse::<usize>().ok())
            .unwrap_or(0)
    })
}

#[derive(Clone, Default)]
struct CactLbDroneSnap {
    di: usize,
    first_plant_pos: (i32, i32),
    arr: f64,
    last_plant: f64,
    last_grow: f64,
    work_end: f64,
    done: f64,
    moves_pre: u32,
    moves_plant: u32,
    moves_tail: u32,
    plants: u32,
    tills: u32,
    swaps_plant: u32,
    swaps_tail: u32,
    waters: u32,
    ferts: u32,
}

#[derive(Clone, Default)]
struct CactLbRoundSnap {
    round_idx: usize,
    r0: f64,
    t_harv: f64,
    dt: f64,
    cells: i32,
    weird: i32,
    harvester_di: usize,
    water_stk: f64,
    drones: Vec<CactLbDroneSnap>,
}

#[derive(Clone, Default)]
struct CactDroneRound {
    first_plant_pos: (i32, i32),
    t_first_act: f64,
    t_first_plant: f64,
    t_last_plant: f64,
    t_last_grow: f64,
    t_work_done: f64,
    t_sig_first: f64,
    t_sig_last: f64,
    t_post_sig_end: f64,
    t_last_nonmove: f64,
    t_last_water1: f64,
    moves_at_last_plant: u32,
    swaps_at_last_plant: u32,
    moves_at_water1: u32,
    moves: u32,
    pre_plant_moves: u32,
    post_sig_moves: u32,
    plants: u32,
    tills: u32,
    swaps: u32,
    waters: u32,
    ferts: u32,
    ws_uses: u32,
}

#[derive(Clone, Default)]
struct CactRoundAgg {
    rounds: u64,
    dt_sum: f64,
    avg_work_sum: f64,
    max_work_sum: f64,
    max_grow_sum: f64,
    bar_ovhd_sum: f64,
    grow_bound: u64,
    cells_hist: Vec<(i32, u64)>,
}

impl CactRoundAgg {
    fn add_cells(&mut self, cells: i32) {
        if let Some((_, c)) = self.cells_hist.iter_mut().find(|(k, _)| *k == cells) {
            *c += 1;
        } else {
            self.cells_hist.push((cells, 1));
        }
    }
    fn merge(&mut self, o: &CactRoundAgg) {
        self.rounds += o.rounds;
        self.dt_sum += o.dt_sum;
        self.avg_work_sum += o.avg_work_sum;
        self.max_work_sum += o.max_work_sum;
        self.max_grow_sum += o.max_grow_sum;
        self.bar_ovhd_sum += o.bar_ovhd_sum;
        self.grow_bound += o.grow_bound;
        for &(cells, cnt) in &o.cells_hist {
            if let Some((_, c)) = self.cells_hist.iter_mut().find(|(k, _)| *k == cells) {
                *c += cnt;
            } else {
                self.cells_hist.push((cells, cnt));
            }
        }
    }
}

struct CactProf {
    seed: i32,
    out_path: Option<String>,
    round_idx: usize,
    round_start_t: f64,
    prev_wx: i32,
    drones: Vec<CactDroneRound>,
    lines: Vec<String>,
    by_size: HashMap<i32, CactRoundAgg>,
    lb_rounds: Vec<CactLbRoundSnap>,
}

impl CactProf {
    fn new(seed: i32, out_path: Option<String>) -> Self {
        CactProf {
            seed,
            out_path,
            round_idx: 0,
            round_start_t: -1.0,
            prev_wx: -1,
            drones: Vec::new(),
            lines: Vec::new(),
            by_size: HashMap::new(),
            lb_rounds: Vec::new(),
        }
    }
    fn reset(&mut self) {
        self.round_idx = 0;
        self.round_start_t = -1.0;
        self.prev_wx = -1;
        self.drones.clear();
        self.lines.clear();
        self.by_size.clear();
        self.lb_rounds.clear();
    }
    fn d(&mut self, di: usize) -> &mut CactDroneRound {
        if self.drones.len() <= di {
            self.drones.resize_with(di + 1, CactDroneRound::default);
        }
        &mut self.drones[di]
    }
    fn note_act(&mut self, di: usize, t: f64, end_t: f64, kind: u8, x: i32, y: i32) {
        let d = self.d(di);
        if d.t_first_act == 0.0 {
            d.t_first_act = t;
        }
        match kind {
            0 => {
                d.moves += 1;
                if d.plants == 0 {
                    d.pre_plant_moves += 1;
                }
                if d.ws_uses > 0 {
                    d.post_sig_moves += 1;
                    d.t_post_sig_end = end_t;
                } else {
                    d.t_work_done = end_t;
                }
            }
            1 => {
                if d.plants == 0 {
                    d.t_first_plant = t;
                    d.first_plant_pos = (x, y);
                }
                d.plants += 1;
                d.t_last_plant = t;
                d.moves_at_last_plant = d.moves;
                d.swaps_at_last_plant = d.swaps;
                d.t_last_nonmove = end_t;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            2 => {
                d.swaps += 1;
                d.t_last_nonmove = end_t;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            3 => {
                d.waters += 1;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            4 => {
                if d.ws_uses == 0 {
                    d.t_sig_first = t;
                }
                d.ws_uses += 1;
                d.t_sig_last = t;
                d.t_post_sig_end = end_t;
            }
            5 => {
                d.tills += 1;
                d.t_last_nonmove = end_t;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            6 => {
                d.ferts += 1;
                d.t_last_nonmove = end_t;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            7 => {
                // 1-tank water pour (may be Round-A done signal if after last_plant)
                d.waters += 1;
                d.t_last_water1 = t;
                d.moves_at_water1 = d.moves;
                if d.ws_uses == 0 {
                    d.t_work_done = end_t;
                }
            }
            _ => {}
        }
    }
    fn note_grow(&mut self, di: usize, t: f64) {
        if di < 64 {
            let d = self.d(di);
            if t > d.t_last_grow {
                d.t_last_grow = t;
            }
        }
    }
    fn on_harvest(&mut self, wx: i32, harvester_di: usize, t_harv: f64, cac_got: f64, ws_got: f64, lvl_mult: f64, water_stk: f64) {
        let active: Vec<(usize, &CactDroneRound)> = self.drones.iter().enumerate().filter(|(_, d)| d.plants > 0).collect();
        if active.is_empty() {
            return;
        }
        let r0 = if self.round_start_t < 0.0 {
            if cactus_lb_diag_level() > 0 { 0.0 } else { active.iter().map(|(_, d)| d.t_first_act).fold(f64::INFINITY, f64::min) }
        } else {
            self.round_start_t
        };
        let dt = t_harv - r0;
        let cells = ((cac_got + ws_got) / lvl_mult).sqrt().round() as i32;
        if cactus_lb_diag_level() > 0 {
            let weird = if cells > 0 {
                (2.0 * ws_got / (lvl_mult * cells as f64)).round() as i32
            } else {
                0
            };
            let is_round_a = self.round_idx == 0;
            let mut snaps = Vec::with_capacity(active.len());
            for &(di, d) in &active {
                let rel = |v: f64| if v > 0.0 { (v - r0).max(0.0) } else { 0.0 };
                let arr = rel(d.t_first_plant);
                let last_plant = rel(d.t_last_plant);
                let last_grow = rel(d.t_last_grow);
                let has_w1_sig = is_round_a && d.t_last_water1 > d.t_last_plant + 0.05 && d.t_last_nonmove <= d.t_last_water1 + 1e-6;
                let work_end = if is_round_a {
                    if di == harvester_di || has_w1_sig {
                        rel(d.t_last_nonmove.max(d.t_last_plant))
                    } else {
                        rel(d.t_last_nonmove.max(d.t_work_done))
                    }
                } else {
                    rel(d.t_work_done)
                };
                let done = if is_round_a {
                    if di == harvester_di {
                        (t_harv - r0).max(0.0)
                    } else if has_w1_sig {
                        rel(d.t_last_water1).max(last_grow)
                    } else {
                        work_end.max(last_grow)
                    }
                } else {
                    work_end.max(last_grow)
                };
                let moves_plant = d.moves_at_last_plant.saturating_sub(d.pre_plant_moves);
                let moves_tail = if has_w1_sig {
                    d.moves_at_water1.saturating_sub(d.moves_at_last_plant)
                } else {
                    d.moves.saturating_sub(d.moves_at_last_plant)
                };
                snaps.push(CactLbDroneSnap {
                    di,
                    first_plant_pos: d.first_plant_pos,
                    arr,
                    last_plant,
                    last_grow,
                    work_end,
                    done,
                    moves_pre: d.pre_plant_moves,
                    moves_plant,
                    moves_tail,
                    plants: d.plants,
                    tills: d.tills,
                    swaps_plant: d.swaps_at_last_plant,
                    swaps_tail: d.swaps.saturating_sub(d.swaps_at_last_plant),
                    waters: d.waters,
                    ferts: d.ferts,
                });
            }
            self.lb_rounds.push(CactLbRoundSnap {
                round_idx: self.round_idx,
                r0,
                t_harv,
                dt,
                cells,
                weird,
                harvester_di,
                water_stk,
                drones: snaps,
            });
        }
        let agg = self.by_size.entry(wx).or_default();
        agg.add_cells(cells);
        if self.prev_wx == wx && dt < 10.0 {
            let mut sum_w = 0.0;
            let mut max_w = 0.0f64;
            let mut max_g = 0.0f64;
            for (_, d) in &active {
                let w = (d.t_work_done - r0).max(0.0);
                let g = (d.t_last_grow - r0).max(0.0);
                sum_w += w;
                if w > max_w { max_w = w; }
                if g > max_g { max_g = g; }
            }
            let avg_w = sum_w / active.len() as f64;
            let bound = max_w.max(max_g);
            agg.rounds += 1;
            agg.dt_sum += dt;
            agg.avg_work_sum += avg_w;
            agg.max_work_sum += max_w;
            agg.max_grow_sum += max_g;
            agg.bar_ovhd_sum += (dt - bound).max(0.0);
            if max_g > max_w {
                agg.grow_bound += 1;
            }
        }
        if self.out_path.is_some() {
            self.lines.push(format!(
                "H\t{}\t{}\t{}\t{:.5}\t{:.5}\t{:.5}\t{}\t{:.0}\t{:.0}\t{:.1}",
                self.seed, wx, self.round_idx, r0, t_harv, dt, cells, cac_got, ws_got, water_stk
            ));
            for (di, d) in &active {
                let rel = |v: f64| if v > 0.0 { v - r0 } else { -1.0 };
                self.lines.push(format!(
                    "D\t{}\t{}\t{}\t{}\t{},{}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\t{:.5}\t{}\t{}\t{}\t{}\t{}\t{}\t{}",
                    self.seed, wx, self.round_idx, di, d.first_plant_pos.0, d.first_plant_pos.1,
                    rel(d.t_first_act), rel(d.t_first_plant), rel(d.t_last_plant), rel(d.t_last_grow),
                    rel(d.t_work_done), rel(d.t_sig_first), rel(d.t_sig_last), rel(d.t_post_sig_end),
                    d.moves, d.pre_plant_moves, d.post_sig_moves, d.plants, d.swaps, d.waters, d.ws_uses
                ));
            }
        }
        self.round_idx += 1;
        self.round_start_t = t_harv;
        self.prev_wx = wx;
        self.drones.clear();
    }
    fn flush(&mut self) {
        if let Some(prefix) = &self.out_path {
            if self.lines.is_empty() {
                return;
            }
            use std::io::Write;
            let path = format!("{}.{}.tsv", prefix, self.seed);
            if let Ok(mut f) = std::fs::File::create(&path) {
                for l in &self.lines {
                    let _ = writeln!(f, "{}", l);
                }
            }
            self.lines.clear();
        }
    }
}

// ---------------------------------------------------------------------------------------------
// Simulation + Farm + GridManager + controllers + Execution, in one struct
// ---------------------------------------------------------------------------------------------
struct Sim {
    sh: Rc<Shared>,
    /// skip_busy_waits' list of drones it moves on (index, ops per pass, own target or NaN),
    /// kept between calls
    waiting_scratch: Vec<(usize, f64, f64, f64)>,
    /// drones in `while num_items(i) <op> x: pass` that skip_busy_waits sent to the end of this
    /// Execute call because the count they read has not changed: (index, item id, ops per pass).
    /// The apply loop wakes one as soon as an applied side effect changes its item. Each has
    /// F_SLEEP set. Nothing else moves a sleeper (it is past every op count the call reaches), so
    /// with up to 64 drones the list lasts the whole call and later passes pass over them.
    sleepers: Vec<(usize, usize, f64)>,
    /// drones in a steady loop pass (see Op::PassMark) that skip_busy_waits sent past the reads
    /// this Execute call still makes: (index, its state, first read it skipped, op count it was
    /// left at). The apply loop puts one back at its first skipped read that reads something new.
    cell_sleepers: Vec<(usize, StRef, f64, f64)>,
    // Simulation
    timers: PriorityQueue<Rc<Timer>>,
    current_time: i64,
    op_duration: i64,
    speed_factor: f64,
    paused: bool,
    has_error: bool,
    random_various: SysRandom,
    random_maze: SysRandom,
    random_snake: SysRandom,
    random_cactus: SysRandom,
    random_sunflower: SysRandom,
    random_pumpkin: SysRandom,
    random_poly: SysRandom,
    random_random: SysRandom,
    /// --crn: one stream per (kind, cell) for the plant draws, empty when off
    crn_rngs: Vec<SysRandom>,
    /// --crn: water decay's own stream (in the game it shares random_various with the plants)
    random_water: SysRandom,
    execution: Option<Execution>,
    // Farm
    drones: Vec<Option<Drone>>,
    main_drone_id: usize,
    drone_generation: i32,
    items: Items,
    unlocks: FxMap<String, i32>,
    used_power: f64,
    num_speed_upgrades: i32,
    next_uid: u64,
    max_drones_override: Option<i32>,
    // GridManager
    cells: Vec<GridCell>,
    /// cells whose water_volume is not 0 (water_decay skips a dry farm)
    wet_cells: usize,
    wx: i32,
    wy: i32,
    size_limit: i32,
    world_size_override: (i32, i32),
    had_incorrect_sunflower_harvest: bool,
    last_unlock: String,
    /// FindFreeCells' visiting order from each start cell (cell indices x * wy + y, start left
    /// out), which depends only on the farm's size: built on first use, dropped when the size
    /// changes
    flood_orders: Vec<Option<Rc<[u32]>>>,
    flood_size: (i32, i32),
    /// counts every change of what entity a cell holds
    grid_version: u64,
    /// the cells holding a treasure, in (x, y) order, as of grid_version (see entity_measure)
    treasure_cells: RefCell<(u64, Vec<(i32, i32)>)>,
    /// the run's seed, for GOLD_DIAG lines
    gd_seed: i32,
    // PumpkinController
    pumpkins: FxMap<(i32, i32), E>,
    groups: FxMap<usize, RectInt>,
    // harness bookkeeping
    collected: Vec<(i64, Items)>,
    error: Option<String>,
    finished: bool,
    // Achievements: the "items/min (highest: ...)" numbers of the inventory tooltip
    stat_window: VecDeque<(usize, f64, i64)>,
    stat_sum: Items,
    stat_best: Items,
    /// --tweak: not in the game, what-if changes to its rules (identity unless asked for)
    tweak: Tweak,
    /// --until: the time the --until unlock was bought
    until_at: Option<i64>,
    /// --fork-at: the unlock and level at which the base script hands over to the measured one,
    /// and whether it has been bought (the hand-over waits until the main drone is alone)
    fork_at: Option<(&'static str, i32)>,
    fork_hit: bool,
    /// --fork-at: game time the fork unlock was bought (the hand-over waits for main_alone)
    fork_hit_t: f64,
    /// GIVE_AT: not in the game, items added (or removed) right after buying an unlock
    give: Vec<(String, i32, Vec<(usize, f64)>)>,
    pcu_on: bool,
    sun_grow: Vec<(i32, f64)>,
    /// --profile: where each drone's time goes (see Prof)
    prof: Option<Box<Prof>>,
    /// --audit: deep efficiency diagnostics (see Audit)
    audit: Option<Box<Audit>>,
    /// --audit or CACTUS_PROF=<prefix>: per-round cactus critical-path & HOL tracker
    cact_prof: Option<Box<CactProf>>,
    /// MZ_ORACLE: per-cell bitmask of edges any drone has seen open (can_move true / moved)
    orc_seen: Vec<u8>,
    /// MZ_ORACLE: per drone, the cell it last called the oracle from at home (-1 none)
    orc_home: Vec<i64>,
    /// MZ_ORACLE=3: first drone to stand on each maze cell (-1 none)
    orc_owner: Vec<i64>,
}

static START_UNLOCKS: &[&str] = &[
    "grass", "soil", "harvest", "pass", "do_a_flip", "pet_the_piggy", "grassland", "hay", "straw_hat", "tap", "stats",
    "comments",
];

impl Sim {
    /// new Simulation(...) followed by new Farm(...)
    fn new(sh: Rc<Shared>, unlocks: &[String], items: Items, seed: i32, world_size_override: (i32, i32), max_drones_override: Option<i32>) -> Sim {
        let mut random = SysRandom::new(seed);
        let mut new_crop_random = || SysRandom::new(just_sha256_it(&mut random));
        let random_various = new_crop_random();
        let random_maze = new_crop_random();
        let random_snake = new_crop_random();
        let random_cactus = new_crop_random();
        let random_sunflower = new_crop_random();
        let random_pumpkin = new_crop_random();
        let random_poly = new_crop_random();
        let random_random = new_crop_random();
        let mut sim = Sim {
            sh,
            timers: PriorityQueue::new(),
            current_time: 0,
            op_duration: 2500000,
            speed_factor: 1.0,
            paused: false,
            has_error: false,
            random_various,
            random_maze,
            random_snake,
            random_cactus,
            random_sunflower,
            random_pumpkin,
            random_poly,
            random_random,
            crn_rngs: Vec::new(),
            random_water: SysRandom::new(seed ^ 0x5bd1e995),
            execution: None,
            drones: Vec::new(),
            main_drone_id: 0,
            drone_generation: 0,
            items,
            unlocks: FxMap::default(),
            used_power: 0.0,
            waiting_scratch: Vec::new(),
            sleepers: Vec::new(),
            cell_sleepers: Vec::new(),
            num_speed_upgrades: 0,
            next_uid: 1,
            max_drones_override,
            cells: Vec::new(),
            wet_cells: 0,
            wx: 0,
            wy: 0,
            size_limit: 0,
            world_size_override,
            had_incorrect_sunflower_harvest: false,
            last_unlock: String::new(),
            flood_orders: Vec::new(),
            flood_size: (0, 0),
            grid_version: 0,
            treasure_cells: RefCell::new((u64::MAX, Vec::new())),
            gd_seed: seed,
            pumpkins: FxMap::default(),
            groups: FxMap::default(),
            collected: Vec::new(),
            error: None,
            finished: false,
            stat_window: VecDeque::new(),
            stat_sum: empty_items(),
            stat_best: empty_items(),
            tweak: Tweak::none(),
            until_at: None,
            fork_at: None,
            fork_hit: false,
            fork_hit_t: 0.0,
            give: Vec::new(),
            pcu_on: false,
            sun_grow: Vec::new(),
            prof: None,
            audit: None,
            cact_prof: std::env::var("CACTUS_PROF").ok().filter(|p| !p.is_empty()).map(|p| Box::new(CactProf::new(seed, Some(p)))),
            orc_seen: Vec::new(),
            orc_home: Vec::new(),
            orc_owner: Vec::new(),
        };
        // GridManager constructor
        sim.start_timer(TimerFn::WaterDecay, dur_from_seconds(0.1));
        // Farm constructor
        let d = sim.new_drone(0, 0, 0);
        sim.drones.push(Some(d));
        for s in START_UNLOCKS {
            sim.unlock(s, 1);
        }
        let mut expand: Option<&String> = None;
        for u in unlocks {
            if u.starts_with("expand") {
                expand = Some(u);
            } else {
                sim.apply_unlock(u);
            }
        }
        match expand {
            None => sim.generate_world(),
            Some(u) => sim.apply_unlock(u),
        }
        if sim.cells.is_empty() {
            sim.generate_world();
        }
        let w = sim.num_unlocked("watering");
        sim.start_timer(TimerFn::ReceiveWater, dur_from_seconds(20.0 / (1i64 << w) as f64));
        let f = sim.num_unlocked("fertilizer");
        sim.start_timer(TimerFn::ReceiveFertilizer, dur_from_seconds(20.0 / (1i64 << f) as f64));
        sim.start_timer(TimerFn::UsePower, dur_from_seconds(0.2));
        let m = sim.max_speed_factor();
        sim.change_execution_speed(m);
        sim
    }

    fn set_time(&mut self, t: i64) {
        self.current_time = t;
        self.sh.current_time.set(t);
    }

    // ---- Simulation -------------------------------------------------------------------------
    fn start_timer(&mut self, func: TimerFn, time: i64) -> Rc<Timer> {
        let timer = Rc::new(Timer { func, stopped: Cell::new(false) });
        self.timers.enqueue(timer.clone(), self.current_time + time);
        timer
    }

    fn change_execution_speed(&mut self, speed_factor: f64) {
        // (tweak.speed and tweak.compute are both 1 outside a what-if: the same number)
        self.op_duration = (2500000.0 / (speed_factor * self.tweak.speed * self.tweak.action_scale())).ceil() as i64;
        self.sh.op_duration_ns.set(self.op_duration);
        self.speed_factor = speed_factor;
    }

    fn add_ops_to_current_time(&mut self, ops: f64) {
        let t = self.current_time + dur_mul(self.op_duration, ops);
        self.set_time(t);
    }

    fn is_executing(&self) -> bool {
        self.execution.is_some()
    }

    fn stop_program_execution(&mut self) {
        if self.execution.is_some() {
            self.execution = None;
            let m = self.max_speed_factor();
            self.change_execution_speed(m);
            self.has_error = false;
            if self.size_limit > 0 {
                self.set_size_limit(0);
            }
            self.remove_spawned_drones();
            self.paused = false;
            self.finished = true;
        }
    }

    fn run_timer(&mut self, timer: Rc<Timer>) {
        match &timer.func {
            TimerFn::Grow(e) => self.grow(&e.clone()),
            TimerFn::WaterDecay => self.water_decay(),
            TimerFn::ReceiveWater => {
                if self.num_unlocked("watering") > 0 {
                    self.items[item_id("water")] += 1.0;
                    if let Some(a) = &mut self.audit {
                        a.produced[item_id("water")] += 1.0;
                    }
                }
                let w = self.num_unlocked("watering");
                let rate = self.tweak.water_rate.max(1e-6);
                self.start_timer(TimerFn::ReceiveWater, dur_from_seconds(20.0 / ((1i64 << w) as f64 * rate)));
            }
            TimerFn::ReceiveFertilizer => {
                if self.num_unlocked("fertilizer") > 0 {
                    self.items[item_id("fertilizer")] += 1.0;
                    if let Some(a) = &mut self.audit {
                        a.produced[item_id("fertilizer")] += 1.0;
                    }
                }
                let f = self.num_unlocked("fertilizer");
                self.start_timer(TimerFn::ReceiveFertilizer, dur_from_seconds(20.0 / (1i64 << f) as f64));
            }
            TimerFn::UsePower => self.use_power(),
            TimerFn::CompleteRepositioning(e) => self.complete_repositioning(&e.clone()),
        }
    }

    /// Simulation.RunNextStep; returns true when the simulation thread would wait for the next frame
    fn run_next_step(&mut self, goal_time: i64) -> bool {
        if self.paused {
            return true;
        }
        if self.is_executing() && self.has_error {
            self.stop_program_execution();
        }
        loop {
            match self.timers.peek() {
                Some((element, _)) if self.current_time < goal_time && element.stopped.get() => {
                    self.timers.dequeue();
                }
                _ => break,
            }
        }
        let exec_due = match &self.execution {
            Some(ex) => ex.next_execution_time <= goal_time,
            None => false,
        };
        let timer_priority = self.timers.peek().map(|t| t.1);
        if !exec_due && !matches!(timer_priority, Some(p) if p <= goal_time) {
            self.set_time(goal_time);
            return true;
        }
        if let Some(priority2) = timer_priority {
            let timer_first = match &self.execution {
                Some(ex) => ex.next_execution_time >= priority2,
                None => true,
            };
            if timer_first {
                self.set_time(priority2);
                let (timer, _) = self.timers.dequeue().unwrap();
                self.run_timer(timer);
                return false;
            }
        }
        let next = self.execution.as_ref().unwrap().next_execution_time;
        self.set_time(next);
        self.paused = false;
        let mut priority2 = timer_priority.unwrap_or(0);
        priority2 -= 1;
        let target_run_time = priority2.min(goal_time) - self.current_time;
        self.execute(target_run_time);
        false
    }

    // ---- Farm -------------------------------------------------------------------------------
    fn num_unlocked(&self, unlock: &str) -> i32 {
        *self.unlocks.get(unlock).unwrap_or(&0)
    }
    fn is_unlocked(&self, s: &str) -> bool {
        if s.bytes().all(|b| b.is_ascii() && !b.is_ascii_uppercase()) {
            // already lower case (the names in the game's data all are)
            return self.num_unlocked(s) > 0;
        }
        self.num_unlocked(&s.to_lowercase()) > 0
    }

    /// the local function applyUnlock in the Farm constructor
    fn apply_unlock(&mut self, s: &str) {
        let (text2, result) = match s.rfind('_') {
            Some(num) if !s.starts_with("debug") && s[num + 1..].parse::<i32>().is_ok() => {
                let level = s[num + 1..].parse::<i32>().unwrap();
                let name = s[..num].to_string();
                self.unlock(&name, level);
                (name, level)
            }
            _ => (s.to_string(), 1),
        };
        if let Some(so) = unlock_so(&text2) {
            self.unlock(&text2, result);
            self.unlock_all_in(so);
        } else {
            self.unlock(&text2, result);
        }
    }

    fn rt_stock(&self) -> String {
        let ks = ["hay", "wood", "carrot", "water", "power", "fertilizer", "weird_substance"];
        let mut st = String::new();
        for k in ks.iter() {
            st.push_str(&format!(" {}", self.items[item_id(k)].floor()));
        }
        st
    }

    fn unlock(&mut self, s: &str, level: i32) {
        let text = s.to_lowercase();
        if self.num_unlocked(&text) == level {
            return;
        }
        self.unlocks.insert(text.clone(), level);
        self.last_unlock = format!("{}{}", text, level);
        if gold_diag_on() {
            eprintln!("GDB {} {:.3} {} {} gold={} ws={} drones={}", self.gd_seed, dur_seconds(self.current_time), text, level, self.items[item_id("gold")], self.items[item_id("weird_substance")], self.drones.len());
        }
        if route_trace_on() {
            eprintln!("RT {:.3} U {} {}", dur_seconds(self.current_time), text, level);
        }
        match text.as_str() {
            "expand" => {
                self.size_limit = 0;
                self.generate_world();
            }
            "speed" => {
                let num = self.max_speed_factor();
                self.num_speed_upgrades = level;
                if self.speed_factor == num {
                    let m = self.max_speed_factor();
                    self.change_execution_speed(m);
                }
            }
            _ => {}
        }
    }

    fn unlock_all_in(&mut self, so: &'static UnlockSO) {
        for unlock2 in so.unlocks {
            let first = unlock2.chars().next().unwrap();
            if *unlock2 == so.name || (first.is_ascii_digit() && first.to_digit(10).unwrap() as i32 > self.num_unlocked(so.name)) {
                continue;
            }
            let text: &str = if first.is_ascii_digit() { &unlock2[1..] } else { unlock2 };
            let was = self.is_unlocked(text);
            self.unlock(text, 1);
            if !was {
                if let Some(child) = unlock_so(text) {
                    self.unlock_all_in(child);
                }
            }
        }
    }

    fn get_unlock_cost(&self, so: &UnlockSO, num_unlocked: i32) -> Items {
        let mut cost = self.get_unlock_cost_untweaked(so, num_unlocked);
        if self.tweak.costs {
            for (v, m) in cost.iter_mut().zip(self.tweak.cost_mul.iter()) {
                *v = (*v * m).ceil();
            }
        }
        cost
    }

    fn get_unlock_cost_untweaked(&self, so: &UnlockSO, num_unlocked: i32) -> Items {
        let num = if num_unlocked >= 0 { num_unlocked } else { self.num_unlocked(so.name) };
        if num >= so.max_level {
            return empty_items();
        }
        if so.max_level > 1 {
            let count = so.multi_cost.len() as i32;
            if num > 0 {
                if count < num {
                    let factor = so.multi_factor.powf((num - count) as f32) as f64;
                    let mut block = cost_block(so.multi_cost[(count - 1) as usize], factor);
                    for v in block.iter_mut() {
                        if *v > 0.0 {
                            // Helper.RoundToNDecimalDigits(v, 3), then TruncateNumbers
                            let digits = v.abs().log10().floor() as i32;
                            let unit = 10f64.powi(digits - 3 + 1);
                            *v = ((*v / unit).round_ties_even() * unit).trunc();
                        }
                    }
                    return block;
                }
                return cost_block(so.multi_cost[(num - 1) as usize], 1.0);
            }
        }
        cost_block(so.cost, 1.0)
    }

    fn unlock_or_upgrade(&mut self, so: &'static UnlockSO) -> bool {
        if self.num_unlocked(so.name) >= so.max_level
            || (!so.req.0.is_empty() && self.num_unlocked(so.req.0) < so.req.1)
        {
            return false;
        }
        let cost = self.get_unlock_cost(so, -1);
        if rf_on() && self.items_contains(&cost) {
            rf_pre_buy(&cost[..], &self.items[..], dur_seconds(self.current_time));
        }
        if !self.items_remove(&cost) {
            return false;
        }
        if tr_on() {
            let lv = self.num_unlocked(so.name) + 1;
            tr_boundary(format!("{} {}", so.name, lv), dur_seconds(self.current_time));
        }
        if rf_on() {
            let lv = self.num_unlocked(so.name) + 1;
            rf_boundary(format!("{} {}", so.name, lv), &self.items[..], dur_seconds(self.current_time), so.name == "megafarm");
        }
        let t_now = dur_seconds(self.current_time);
        if route_trace_on() {
            let ks = ["hay", "wood", "carrot", "water", "power", "fertilizer", "weird_substance", "pumpkin", "gold"];
            let mut c = String::new();
            let mut st = String::new();
            for k in ks.iter() {
                let i = item_id(k);
                c.push_str(&format!(" {}", cost[i]));
                st.push_str(&format!(" {}", self.items[i]));
            }
            eprintln!("RT {:.3} C {} {} cost{} stock{}", t_now, so.name, self.num_unlocked(so.name) + 1, c, st);
        }
        if let Some(a) = &mut self.audit {
            for (s, c) in a.unlock_spent.iter_mut().zip(cost.iter()) {
                *s += *c;
            }
            if a.poly_time.is_none() {
                for (s, c) in a.unlock_spent_pre.iter_mut().zip(cost.iter()) {
                    *s += *c;
                }
            }
            if so.name == "polyculture" && a.poly_time.is_none() {
                a.poly_time = Some(t_now);
            }
        }
        let level = self.num_unlocked(so.name) + 1;
        if let Some(a) = &mut self.audit {
            let mut prod_since = empty_items();
            for i in 0..ITEM_NAMES.len() {
                prod_since[i] = (a.produced[i] - a.last_boundary_produced[i]).max(0.0);
                a.last_boundary_produced[i] = a.produced[i];
            }
            a.boundaries.push(BoundarySnap {
                unlock: so.name,
                level,
                time: t_now,
                took: (t_now - a.last_boundary_time).max(0.0),
                items_after: self.items.clone(),
                produced_since: prod_since,
                pours_since: a.pour_since.drain().collect(),
                decayed_since: a.water_decayed - a.decayed_at_boundary,
            });
            a.decayed_at_boundary = a.water_decayed;
            a.last_boundary_time = t_now;
        }
        self.unlock(so.name, level);
        self.unlock_all_in(so);
        if !self.give.is_empty() {
            for (gn, gl, its) in self.give.clone() {
                if gn == so.name && gl == level {
                    for (id, v) in its {
                        if id == usize::MAX {
                            self.max_drones_override = Some(v as i32);
                            continue;
                        }
                        self.items[id] = (self.items[id] + v).max(0.0);
                    }
                }
            }
        }
        if let Some((n, l)) = self.tweak.until {
            if self.until_at.is_none() && n == so.name && level >= l {
                self.until_at = Some(self.current_time);
            }
        }
        if let Some((n, l)) = self.fork_at {
            if n == so.name && level >= l && !self.fork_hit {
                self.fork_hit = true;
                self.fork_hit_t = dur_seconds(self.current_time);
            }
        }
        true
    }

    fn items_contains(&self, other: &Items) -> bool {
        self.items.iter().zip(other.iter()).all(|(a, b)| a >= b)
    }
    fn items_remove(&mut self, other: &Items) -> bool {
        if !self.items_contains(other) {
            return false;
        }
        for (a, b) in self.items.iter_mut().zip(other.iter()) {
            *a = (*a - *b).max(0.0);
        }
        if rf_on() {
            rf_consume(&other[..], &self.items[..], dur_seconds(self.current_time));
        }
        true
    }

    fn max_speed_factor(&self) -> f64 {
        let mut num = 1.5f64.powi(self.num_speed_upgrades);
        if self.items[item_id("power")] > 0.0 {
            num *= 2.0;
        }
        num
    }

    fn use_power(&mut self) {
        let p = item_id("power");
        if self.items[p] > 0.0 {
            // (tweak.power is 1 outside a what-if: the same number)
            let used = self.used_power * self.tweak.power;
            let actual = self.items[p].min(used);
            if let Some(a) = &mut self.audit {
                a.seed_use_spent[p] += actual;
            }
            let t_now = dur_seconds(self.current_time);
            let stock = self.items[p];
            if let Some(pr) = self.prof.as_mut() {
                if pr.pwd {
                    let seg = pr.segs.len() as u32;
                    let gained = if pr.pw_last_stock.is_nan() { 0.0 } else { (stock - pr.pw_last_stock).max(0.0) };
                    let dt = if pr.pw_last_t.is_nan() { 0.0 } else { t_now - pr.pw_last_t };
                    let e = pr.pw_seg.entry(seg).or_insert((0.0, 0.0, f64::INFINITY, 0.0, 0.0));
                    e.0 += actual;
                    e.1 += gained;
                    e.2 = e.2.min(stock - actual);
                    if stock < 25.0 {
                        e.3 += dt;
                    }
                    e.4 = stock - actual;
                    pr.pw_last_stock = stock - actual;
                    pr.pw_last_t = t_now;
                }
            }
            if self.items[p] < used {
                self.items[p] = 0.0;
            } else {
                self.items[p] -= used;
            }
            if self.speed_factor > self.max_speed_factor() {
                let m = self.max_speed_factor();
                self.change_execution_speed(m);
            }
        }
        self.used_power = 0.0;
        self.start_timer(TimerFn::UsePower, dur_from_seconds(0.2));
    }

    /// Achievements.CollectItem with trackRate: a harvest that took `collection_duration` to grow is
    /// spread backwards over that time in one-second slices, and the tooltip shows the 60 s window sum.
    fn record_collected_item(&mut self, item: usize, mut number: f64, mut collection_duration: i64) {
        let threshold = dur_from_seconds(1.0);
        let interval = dur_from_seconds(60.0);
        if collection_duration > interval {
            number = (number * (interval as f64 / collection_duration as f64)).max(0.0);
            collection_duration = interval;
        }
        if collection_duration > threshold {
            let num = (collection_duration as f64 / threshold as f64) as i32;
            let number2 = number / num as f64;
            let mut duration = self.current_time;
            for _ in 0..num {
                let entry = (item, number2, duration);
                duration -= threshold;
                let mut j = 0;
                while j < self.stat_window.len() && self.stat_window[j].2 > duration {
                    j += 1;
                }
                self.stat_window.insert(j, entry);
            }
        } else {
            self.stat_window.push_front((item, number, self.current_time));
        }
        self.stat_sum[item] += number;
        self.update_stat_sum();
        if self.stat_sum[item] > self.stat_best[item] {
            self.stat_best[item] = self.stat_sum[item];
        }
    }

    /// Achievements.UpdateSum
    fn update_stat_sum(&mut self) {
        let interval = dur_from_seconds(60.0);
        while let Some(&(item, number, time)) = self.stat_window.back() {
            if !(self.current_time - time > interval) {
                break;
            }
            self.stat_window.pop_back();
            if self.stat_sum[item] < number {
                self.stat_sum[item] = 0.0;
            } else {
                self.stat_sum[item] -= number;
            }
        }
    }

    fn collect_items(&mut self, items: Option<Items>, collection_duration: i64) {
        let mut items = match items {
            Some(i) if i.iter().any(|v| *v != 0.0) => i,
            _ => return,
        };
        if self.tweak.yields {
            // whole items, the fractions carried to the next harvest (scripts count exactly)
            for i in 0..items.len() {
                if items[i] > 0.0 && self.tweak.yield_mul[i] != 1.0 {
                    let x = items[i] * self.tweak.yield_mul[i] + self.tweak.yield_carry[i];
                    items[i] = x.floor();
                    self.tweak.yield_carry[i] = x - items[i];
                }
            }
        }
        for i in 0..items.len() {
            if items[i] > 0.0 {
                self.record_collected_item(i, items[i], collection_duration);
            }
        }
        let p = item_id("power");
        let boost = self.items[p] == 0.0 && items[p] > 0.0 && self.speed_factor == self.max_speed_factor();
        for (a, b) in self.items.iter_mut().zip(items.iter()) {
            *a += *b;
        }
        if let Some(au) = &mut self.audit {
            for (p, b) in au.produced.iter_mut().zip(items.iter()) {
                *p += *b;
            }
            if au.poly_time.is_none() {
                for (p, b) in au.produced_pre.iter_mut().zip(items.iter()) {
                    *p += *b;
                }
            }
        }
        if boost {
            self.used_power = 0.0;
            let m = self.max_speed_factor();
            self.change_execution_speed(m);
        }
        self.collected.push((self.current_time, items));
    }

    fn max_drones(&self) -> i32 {
        match self.max_drones_override {
            Some(n) => n,
            None => 1 << self.num_unlocked("megafarm"),
        }
    }

    fn new_drone(&mut self, x: i32, y: i32, drone_id: i32) -> Drone {
        self.next_uid += 1;
        Drone { x, y, drone_id, uid: self.next_uid, flight_height: 1, hat: create_hat("straw_hat", true), ac_mut: false }
    }

    fn add_drone(&mut self, drone_id: usize) -> R<usize> {
        self.drone_generation += 1;
        let (x, y) = {
            let d = self.drones[drone_id].as_ref().unwrap();
            (d.x, d.y)
        };
        for i in 0..self.drones.len() {
            if self.drones[i].is_none() {
                let d = self.new_drone(x, y, i as i32);
                self.drones[i] = Some(d);
                return Ok(i);
            }
        }
        if self.drones.len() as i32 >= self.max_drones() {
            return Err("error_max_drones_reached".into());
        }
        let d = self.new_drone(x, y, self.drones.len() as i32);
        self.drones.push(Some(d));
        Ok(self.drones.len() - 1)
    }

    /// --fork-at: only the main drone is left (every spawned drone has ended)
    fn main_alone(&self) -> bool {
        self.drones.iter().filter(|d| d.is_some()).count() <= 1
    }

    fn remove_spawned_drones(&mut self) {
        let mut num = self.drones.len() as i64 - 1;
        while num >= 0 {
            if num as usize != self.main_drone_id {
                self.on_remove_drone(num as usize);
                self.drones.remove(num as usize);
                if (num as usize) < self.main_drone_id {
                    self.main_drone_id -= 1;
                }
            }
            num -= 1;
        }
        self.main_drone_id = 0;
        if let Some(Some(d)) = self.drones.get_mut(0) {
            d.drone_id = 0;
        }
    }

    fn remove_drone(&mut self, drone_id: usize) {
        if lap_on() {
            lap_drone_gone(drone_id);
        }
        if drone_id == self.main_drone_id {
            for i in 0..self.drones.len() {
                if self.drones[i].is_some() && i != self.main_drone_id {
                    self.main_drone_id = i;
                    break;
                }
            }
        }
        self.on_remove_drone(drone_id);
        self.drones[drone_id] = None;
    }

    fn on_remove_drone(&mut self, drone_id: usize) {
        let hat = match self.drones[drone_id].as_mut() {
            Some(d) => std::mem::replace(&mut d.hat, create_hat("straw_hat", true)),
            None => return,
        };
        self.hat_on_unequip(hat);
    }

    // ---- GridManager ------------------------------------------------------------------------
    fn in_bounds(&self, x: i32, y: i32) -> bool {
        x >= 0 && y >= 0 && x < self.wx && y < self.wy
    }
    fn idx(&self, x: i32, y: i32) -> usize {
        (y * self.wx + x) as usize
    }
    fn wrap(&self, x: i32, y: i32) -> (i32, i32) {
        ((x + self.wx) % self.wx, (y + self.wy) % self.wy)
    }
    fn entity_at(&self, x: i32, y: i32) -> Option<E> {
        self.cells[self.idx(x, y)].entity.clone()
    }
    /// GetEntityOrNull / GetEntity<T>
    fn entity_or_null(&self, x: i32, y: i32) -> Option<E> {
        if !self.in_bounds(x, y) {
            return None;
        }
        self.entity_at(x, y)
    }
    fn neighbors(&self, x: i32, y: i32) -> [Option<E>; 4] {
        [
            self.entity_or_null(x, y + 1),
            self.entity_or_null(x + 1, y),
            self.entity_or_null(x, y - 1),
            self.entity_or_null(x - 1, y),
        ]
    }

    fn update_world_size(&mut self) {
        if self.world_size_override.0 > 0 && self.world_size_override.1 > 0 {
            self.wx = self.world_size_override.0;
            self.wy = self.world_size_override.1;
            if self.size_limit > 0 && self.size_limit < self.wy {
                self.wx = self.size_limit;
                self.wy = self.size_limit;
            }
            return;
        }
        let num = match self.num_unlocked("expand") {
            0 => 1,
            1 => 2,
            2 => 3,
            3 => 4,
            4 => 6,
            5 => 8,
            6 => 12,
            7 => 16,
            8 => 22,
            _ => 32,
        };
        if self.size_limit > 0 && self.size_limit < num {
            self.wx = self.size_limit;
            self.wy = self.size_limit;
        } else if num == 2 {
            self.wx = 1;
            self.wy = 3;
        } else {
            self.wx = num;
            self.wy = num;
        }
    }

    fn set_size_limit(&mut self, value: i32) {
        if value > 2 {
            self.size_limit = value;
            self.generate_world();
        } else if self.size_limit > 0 {
            self.size_limit = 0;
            self.generate_world();
        }
    }

    fn generate_world(&mut self) {
        for i in 0..self.cells.len() {
            let e = self.cells[i].entity.clone();
            if let Some(e) = e {
                self.free(&e);
            }
        }
        let (owx, owy) = (self.wx, self.wy);
        self.update_world_size();
        let old = std::mem::take(&mut self.cells);
        self.cells = vec![GridCell { entity: None, water_volume: 0.0, cactus_number: -1, ground: "grassland" }; (self.wx * self.wy) as usize];
        self.grid_version += 1;
        for j in 0..self.wy {
            for k in 0..self.wx {
                if !old.is_empty() && k < owx && j < owy {
                    let i = self.idx(k, j);
                    self.cells[i].water_volume = old[(j * owx + k) as usize].water_volume;
                }
            }
        }
        self.wet_cells = self.cells.iter().filter(|c| c.water_volume != 0.0).count();
        self.clear_grid();
    }

    fn clear_grid(&mut self) {
        // groundData = new GroundData(WorldSize): the surface is grassland again
        for c in self.cells.iter_mut() {
            c.ground = "grassland";
        }
        for j in 0..self.wy {
            for k in 0..self.wx {
                self.set_entity(k, j, "grass");
            }
        }
    }

    fn set_water_volume(&mut self, x: i32, y: i32, volume: f64) {
        let i = self.idx(x, y);
        let before = self.cells[i].water_volume;
        self.cells[i].water_volume = volume.clamp(0.0, 1.0);
        let after = self.cells[i].water_volume;
        if (before != 0.0) != (after != 0.0) {
            if after != 0.0 {
                self.wet_cells += 1;
            } else {
                self.wet_cells -= 1;
            }
        }
        if self.cells[i].water_volume != before {
            if let Some(e) = self.cells[i].entity.clone() {
                self.update_farm_object(&e);
            }
        }
    }

    /// --crn (common random numbers, a search aid, not the game): every plant draw comes from a
    /// stream of its own kind and cell (on a fixed 32x32 grid), and water decay from a stream of
    /// its own, instead of one stream shared by every cell in the order things happen. Two
    /// versions of a script then see the same luck for the same plant (the n-th planting on a
    /// cell grows as fast and wants the same companion in both), so a change that shifts the
    /// timing of everything after it no longer reshuffles every later draw, and paired
    /// differences between versions are less noisy. Mazes and the snake keep their streams.
    fn enable_crn(&mut self, seed: i32) {
        let mut r = SysRandom::new(seed ^ 0x2545f491);
        self.crn_rngs = (0..5 * 1024).map(|_| SysRandom::new(r.next())).collect();
    }
    /// the stream a plant draw of this kind (0 various, 1 poly, 2 cactus, 3 sunflower, 4 pumpkin)
    /// on cell (x, y) comes from
    #[inline]
    fn plant_rng(&mut self, kind: usize, x: i32, y: i32) -> &mut SysRandom {
        if self.crn_rngs.is_empty() {
            return match kind {
                0 => &mut self.random_various,
                1 => &mut self.random_poly,
                2 => &mut self.random_cactus,
                3 => &mut self.random_sunflower,
                _ => &mut self.random_pumpkin,
            };
        }
        let i = kind * 1024 + (x.rem_euclid(32) * 32 + y.rem_euclid(32)) as usize;
        &mut self.crn_rngs[i]
    }

    fn water_decay(&mut self) {
        // A dry cell stays dry (0 * 0.99 is 0): with no water anywhere only the draws matter.
        let crn = !self.crn_rngs.is_empty();
        if self.wet_cells == 0 {
            if crn {
                self.random_water.advance((self.wx * self.wy) as usize);
            } else {
                self.random_various.advance((self.wx * self.wy) as usize);
            }
            self.start_timer(TimerFn::WaterDecay, dur_from_seconds(0.1));
            return;
        }
        for j in 0..self.wy {
            for k in 0..self.wx {
                let r = if crn { self.random_water.next_double() } else { self.random_various.next_double() };
                if r < 0.1 {
                    let w = self.cells[self.idx(k, j)].water_volume;
                    if w > 0.0 && self.audit.is_some() {
                        let dw = w * 0.01 / 0.25;
                        let wd_info = if water_diag_on() {
                            let ci = self.idx(k, j);
                            let st: String = match &self.cells[ci].entity {
                                None => "empty".into(),
                                Some(e) => {
                                    let b = e.borrow();
                                    if b.so.name == "grass" || b.so.name == "hedge" || b.so.name == "dead_pumpkin" || b.so.name == "apple" || b.so.name == "dinosaur" || b.so.name == "treasure" {
                                        b.so.name.into()
                                    } else if is_growable(b.class) {
                                        if b.is_grown { format!("ripe:{}", b.so.name) } else { format!("grow:{}", b.so.name) }
                                    } else {
                                        "other".into()
                                    }
                                }
                            };
                            Some((self.max_drones(), self.wx, st))
                        } else {
                            None
                        };
                        if let Some(a) = &mut self.audit {
                            a.water_decayed += dw;
                            if let Some(key) = wd_info {
                                *a.wd_evap.entry(key).or_insert(0.0) += dw;
                            }
                        }
                    }
                    self.set_water_volume(k, j, w * 0.99);
                }
            }
        }
        self.start_timer(TimerFn::WaterDecay, dur_from_seconds(0.1));
    }

    fn set_ground(&mut self, x: i32, y: i32, ground: &'static str) {
        let i = self.idx(x, y);
        self.cells[i].ground = ground;
    }

    fn set_entity(&mut self, x: i32, y: i32, name: &str) -> E {
        if let Some(old) = self.entity_at(x, y) {
            self.free(&old);
        }
        let so = entity_so(name);
        let class = entity_class(so).expect("entity class is not ported");
        let e = Rc::new(RefCell::new(Ent {
            so,
            class,
            x,
            y,
            orientation: 2,
            is_grown: false,
            grow_time: 0,
            prev_grow_time_factor: 1.0,
            grow_start: 0,
            grown_percent: 0.0,
            random_factor: 0.0,
            companion_type: "",
            companion_pos: (0, 0),
            comp_queried: false,
            planted_by: usize::MAX,
            comp_ever_matched: false,
            comp_visited_by_owner: false,
            weird: false,
            grow_timer: None,
            number: 0,
            is_popped: false,
            plant_time: 0,
            grown_time: 0,
            get_boost: false,
            mysterious_number: 0.0,
            walls: Rc::new(RefCell::new([false; 4])),
            maze_size: 0,
            low_left_corner: (0, 0),
            removed: false,
            treasure_factor: 1,
            next_pos: (0, 0),
            start_time: 0,
            repositioning: false,
            is_in_snake: true,
            can_move_to: false,
            drone_uid: 0,
            apple_next_pos: (0, 0),
            has_next_pos: false,
            aw_t: 0,
            aw_w: 0.0,
            aw_p: 0,
            aw_w0: -1.0,
            aw_w1: 0.0,
        }));
        let i = self.idx(x, y);
        self.cells[i].entity = Some(e.clone());
        self.grid_version += 1;
        self.on_restart(&e);
        e
    }

    fn remove_entity(&mut self, x: i32, y: i32, regrow_grass: bool) {
        if let Some(e) = self.entity_at(x, y) {
            self.free(&e);
            if regrow_grass && self.cells[self.idx(x, y)].ground == "grassland" {
                self.set_entity(x, y, "grass");
            }
        }
    }

    fn free(&mut self, e: &E) {
        if self.audit.is_some() && waste_diag_on() {
            self.audit_on_destroy(e);
        }
        let (x, y) = {
            let b = e.borrow();
            (b.x, b.y)
        };
        if self.in_bounds(x, y) {
            let i = self.idx(x, y);
            if matches!(&self.cells[i].entity, Some(c) if same(c, e)) {
                self.cells[i].entity = None;
                self.grid_version += 1;
            }
        }
        self.on_free(e);
    }

    fn swap(&mut self, x: i32, y: i32, dir: u8) -> bool {
        let (x2, y2) = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
        if !self.in_bounds(x2, y2) {
            return false;
        }
        let (i, i2) = (self.idx(x, y), self.idx(x2, y2));
        let entity = self.cells[i].entity.clone();
        let entity2 = self.cells[i2].entity.clone();
        if matches!(&entity, Some(e) if !e.borrow().so.swappable) || matches!(&entity2, Some(e) if !e.borrow().so.swappable) {
            return false;
        }
        let n = self.cells[i].cactus_number;
        self.cells[i].cactus_number = self.cells[i2].cactus_number;
        self.cells[i2].cactus_number = n;
        self.grid_version += 1;
        match &entity {
            Some(e) => {
                self.cells[i2].entity = Some(e.clone());
                {
                    let mut b = e.borrow_mut();
                    b.x = x2;
                    b.y = y2;
                }
                self.update_farm_object(e);
                self.update_neighbors(x2, y2);
            }
            None => self.cells[i2].entity = None,
        }
        match &entity2 {
            Some(e) => {
                self.cells[i].entity = Some(e.clone());
                {
                    let mut b = e.borrow_mut();
                    b.x = x;
                    b.y = y;
                }
                self.update_farm_object(e);
                self.update_neighbors(x, y);
            }
            None => self.cells[i].entity = None,
        }
        true
    }

    // ---- Entity / Growable ------------------------------------------------------------------
    fn update_neighbors(&mut self, x: i32, y: i32) {
        for n in self.neighbors(x, y).iter().flatten() {
            self.update_farm_object(n);
        }
    }

    fn harvestable(&self, e: &E) -> bool {
        let b = e.borrow();
        match b.class {
            EC::Apple | EC::DeadPumpkin => false,
            EC::Treasure => !b.repositioning,
            EC::Hedge | EC::Dinosaur => true,
            _ => b.is_grown,
        }
    }

    fn grow_time_factor(&self, e: &E) -> f64 {
        let (x, y, class, name) = {
            let b = e.borrow();
            (b.x, b.y, b.class, b.so.name)
        };
        let mut num = 1.0;
        let crop_bit = match name {
            "grass" => 1u8 << 0,
            "bush" => 1u8 << 1,
            "tree" => 1u8 << 2,
            "carrot" => 1u8 << 3,
            "sunflower" => 1u8 << 4,
            "pumpkin" => 1u8 << 5,
            "cactus" => 1u8 << 6,
            _ => 0u8,
        };
        let poly = self.num_unlocked("polyculture") > 0;
        let full_w = self.tweak.full_water
            || (self.tweak.water_crop_mask & crop_bit) != 0
            || (self.tweak.water_pre && !poly)
            || (self.tweak.water_post && poly);
        if full_w {
            num += 4.0;
        } else {
            num += self.cells[self.idx(x, y)].water_volume * 4.0;
        }
        let base = 1.0 / num;
        if class == EC::Tree {
            let mut num2 = 1.0;
            for n in self.neighbors(x, y).iter().flatten() {
                if n.borrow().so.name == "tree" {
                    num2 *= 2.0;
                }
            }
            return base * num2;
        }
        base
    }

    fn get_grow_time(&mut self, e: &E) -> i64 {
        let f = self.grow_time_factor(e);
        let mut g = self.tweak.grow;
        if !self.sun_grow.is_empty() && e.borrow().so.name == "sunflower" {
            for &(sz, fac) in &self.sun_grow { if sz == self.wy { g *= fac; } }
        }
        let mut b = e.borrow_mut();
        b.prev_grow_time_factor = f;
        if g != 1.0 {
            return dur_from_seconds(f * b.so.mean_grow as f64 * b.random_factor as f64 * g);
        }
        dur_from_seconds(f * b.so.mean_grow as f64 * b.random_factor as f64)
    }

    fn stop_growing(&mut self, e: &E) {
        let mut b = e.borrow_mut();
        if !b.is_grown {
            if let Some(t) = &b.grow_timer {
                t.stopped.set(true);
            }
            if b.grow_time > 0 {
                b.grown_percent += (self.current_time - b.grow_start) as f64 / b.grow_time as f64;
            }
        }
    }

    fn try_schedule_grow(&mut self, e: &E) {
        if e.borrow().is_grown {
            return;
        }
        self.stop_growing(e);
        let gt = self.get_grow_time(e);
        let duration = {
            let mut b = e.borrow_mut();
            b.grow_time = gt;
            b.grow_start = self.current_time;
            dur_mul(gt, 1.0 - b.grown_percent)
        };
        if duration == 0 {
            self.grow(e);
            return;
        }
        let timer = self.start_timer(TimerFn::Grow(e.clone()), duration);
        e.borrow_mut().grow_timer = Some(timer);
    }

    fn grow(&mut self, e: &E) {
        let (x, y, class) = {
            let mut b = e.borrow_mut();
            b.is_grown = true;
            b.grown_time = self.current_time;
            // a grown entity never looks at its timer again (stop_growing skips it); letting go
            // of it breaks the entity <-> timer cycle
            b.grow_timer = None;
            (b.x, b.y, b.class)
        };
        // OnFullyGrown
        match class {
            EC::Cactus => {
                let i = self.idx(x, y);
                self.cells[i].cactus_number = -1;
                if let Some(cp) = &mut self.cact_prof {
                    let pby = e.borrow().planted_by;
                    let t = dur_seconds(self.current_time);
                    cp.note_grow(pby, t);
                }
            }
            EC::Pumpkin => {
                let orc = pk_oracle(self.wx);
                let dies = self.plant_rng(4, x, y).next_double() <= 0.2;
                if dies && orc == 1 {
                    // PK_ORACLE=1: a dying pumpkin is replanted on the spot for free
                    self.restart_growth(e);
                    return;
                }
                if dies && orc != 2 {
                    self.set_entity(x, y, "dead_pumpkin");
                    let wx = self.wx;
                    let md = self.max_drones();
                    if let Some(a) = &mut self.audit {
                        a.pumpkin_dead += 1;
                        a.pumpkin_by_size.entry(wx).or_default().2 += 1;
                        a.pumpkin_by_phase.entry((wx, md)).or_default().2 += 1;
                    }
                } else {
                    self.add_pumpkin(e);
                }
            }
            _ => {}
        }
        self.update_neighbors(x, y);
    }

    fn update_farm_object(&mut self, e: &E) {
        if !is_growable(e.borrow().class) {
            return;
        }
        if e.borrow().prev_grow_time_factor != self.grow_time_factor(e) {
            self.try_schedule_grow(e);
        }
    }

    fn restart_growth(&mut self, e: &E) {
        let (ex, ey) = {
            let b = e.borrow();
            (b.x, b.y)
        };
        let r = self.plant_rng(0, ex, ey).next_double() as f32;
        {
            let mut b = e.borrow_mut();
            b.is_grown = false;
            b.grow_start = self.current_time;
            b.grown_percent = 0.0;
            let dev = b.so.grow_dev;
            b.random_factor = r * dev * 2f32 + 1f32 - dev;
        }
        let gt = self.get_grow_time(e);
        e.borrow_mut().grow_time = gt;
        self.try_schedule_grow(e);
    }

    fn fertilize(&mut self, e: &E, number: i32) {
        e.borrow_mut().weird = true;
        if e.borrow().is_grown {
            return;
        }
        self.stop_growing(e);
        let gt = self.get_grow_time(e);
        {
            let mut b = e.borrow_mut();
            b.grown_percent = (b.grown_percent + dur_from_seconds(2.0 * number as f64) as f64 / gt as f64).min(1.0);
        }
        self.try_schedule_grow(e);
    }

    fn toggle_weird(&mut self, e: &E) {
        let (x, y) = {
            let mut b = e.borrow_mut();
            b.weird = !b.weird;
            (b.x, b.y)
        };
        self.plant_rng(0, x, y).next_max(1);
        for n in self.neighbors(x, y).iter().flatten() {
            let ok = {
                let b = n.borrow();
                is_growable(b.class) && b.so.can_be_weird
            };
            if ok {
                let mut b = n.borrow_mut();
                b.weird = !b.weird;
                let (nx, ny) = (b.x, b.y);
                drop(b);
                self.plant_rng(0, nx, ny).next_max(1);
            }
        }
    }

    fn choose_companion(&mut self, e: &E) {
        let (x, y, own) = {
            let b = e.borrow();
            (b.x, b.y, b.so.name)
        };
        let num = 3;
        let mut cp;
        loop {
            cp = (self.plant_rng(1, x, y).next_range(-num, num + 1), self.plant_rng(1, x, y).next_range(-num, num + 1));
            let w = self.wrap(x + cp.0, y + cp.1);
            if !((w == (x, y) || cp.0.abs() + cp.1.abs() > num) && self.wy != 1) {
                break;
            }
        }
        let pos = self.wrap(x + cp.0, y + cp.1);
        let mut ty;
        loop {
            ty = match self.plant_rng(1, x, y).next_max(4) {
                2 => "carrot",
                1 => "bush",
                0 => "grass",
                _ => "tree",
            };
            if ty != own {
                break;
            }
        }
        let mut b = e.borrow_mut();
        b.companion_pos = pos;
        b.companion_type = ty;
    }

    fn has_companion(&self, e: &E) -> bool {
        let b = e.borrow();
        if !b.so.companion {
            return false;
        }
        if self.tweak.poly_comp && self.num_unlocked("polyculture") > 0 {
            return true;
        }
        if self.tweak.pre_comp && self.num_unlocked("polyculture") == 0 {
            return true;
        }
        // diagnostic ceiling: PRE_COMP_U=unlock1,unlock2 (last unlock names, e.g. expand4,fertilizer1) [+ PRE_COMP_CROP=carrot,tree]: pre-polyculture companions always met only in those stretches
        {
            static PCU: std::sync::OnceLock<Option<(Vec<String>, Vec<String>)>> = std::sync::OnceLock::new();
            let pcu = PCU.get_or_init(|| {
                std::env::var("PRE_COMP_U").ok().map(|v| {
                    let c = std::env::var("PRE_COMP_CROP").unwrap_or_default();
                    (v.split(',').map(|t| t.to_string()).collect(), c.split(',').filter(|t| !t.is_empty()).map(|t| t.to_string()).collect())
                })
            });
            if let Some((us, cs)) = pcu {
                if self.pcu_on && self.num_unlocked("polyculture") == 0 && us.iter().any(|t| *t == self.last_unlock) && (cs.is_empty() || cs.iter().any(|t| t == b.so.name)) {
                    return true;
                }
            }
        }
        // diagnostic ceiling: POLY_COMP_ONLY=crop:size:drones (each part may be * ), post-polyculture only
        {
            static PCO: std::sync::OnceLock<Option<(String, i32, i32)>> = std::sync::OnceLock::new();
            let pco = PCO.get_or_init(|| {
                std::env::var("POLY_COMP_ONLY").ok().map(|v| {
                    let p: Vec<&str> = v.split(':').collect();
                    let g = |i: usize| p.get(i).and_then(|t| t.parse::<i32>().ok()).unwrap_or(0);
                    (p.get(0).unwrap_or(&"*").to_string(), g(1), g(2))
                })
            });
            if let Some((c, sz, dr)) = pco {
                if self.num_unlocked("polyculture") > 0
                    && (c == "*" || c == b.so.name)
                    && (*sz == 0 || *sz == self.wx)
                    && (*dr == 0 || *dr == self.max_drones())
                    && std::env::var("PCO_U").map_or(true, |u| u.split(',').any(|t| t == self.last_unlock))
                {
                    return true;
                }
            }
        }
        if let Ok(v) = std::env::var("NONC_CEIL") {
            if self.num_unlocked("polyculture") == 0 && (v == "*" || v.split(',').any(|t| t == self.last_unlock)) {
                let all = std::env::var("CEIL_ALL").is_ok();
                let crop_ok = std::env::var("CEIL_CROP").map_or(true, |c| c.split(',').any(|t| t == b.so.name));
                let bad = crop_ok && match self.entity_or_null(b.companion_pos.0, b.companion_pos.1) {
                    Some(o) => { if same(&o, e) { all } else { let nm = o.borrow().so.name; if nm == b.so.name { all } else { !(nm == "grass" || nm == "bush" || nm == "tree" || nm == "carrot") } } }
                    None => true,
                };
                if bad {
                    let h = (b.x as u64).wrapping_mul(0x9E3779B97F4A7C15) ^ (b.y as u64).wrapping_mul(0xC2B2AE3D27D4EB4F) ^ (b.plant_time as u64).wrapping_mul(0x165667B19E3779F9);
                    let h = (h ^ (h >> 29)).wrapping_mul(0xBF58476D1CE4E5B9);
                    return (h >> 33) % 3 == 0;
                }
            }
        }
        match self.entity_or_null(b.companion_pos.0, b.companion_pos.1) {
            Some(o) => {
                if same(&o, e) {
                    b.so.name == b.companion_type
                } else {
                    o.borrow().so.name == b.companion_type
                }
            }
            None => false,
        }
    }

    /// Entity.YieldFactor with the Growable and Sunflower overrides
    fn yield_factor(&self, e: &E) -> f64 {
        let (class, upgrade, boost) = {
            let b = e.borrow();
            (b.class, b.so.yield_upgrade, b.get_boost)
        };
        let n = self.num_unlocked(upgrade);
        let mut f = (1i32.wrapping_shl((n - 1) as u32)).max(1) as f64;
        if is_growable(class) {
            if self.has_companion(e) {
                f *= (5i32 << self.num_unlocked("polyculture")) as f64;
            }
            if class == EC::Sunflower && boost {
                f *= 8.0;
            }
        }
        f
    }

    /// Growable.GetYield
    fn growable_get_yield(&self, e: &E) -> Items {
        let mut block = empty_items();
        let (drop_amount, drop_item, weird) = {
            let b = e.borrow();
            (b.so.drop_amount, b.so.drop_item, b.weird)
        };
        if drop_amount <= 0.0 {
            return block;
        }
        let mut num = drop_amount * self.yield_factor(e);
        if weird {
            num *= 0.5;
            block[item_id("weird_substance")] += num.trunc();
            num = num.ceil();
        }
        block[item_id(drop_item)] += num;
        block
    }

    /// Entity.Harvest and every override; None is the C# null (nothing collected, nothing removed)
    fn entity_harvest(&mut self, e: &E) -> Option<Items> {
        let (x, y, class) = {
            let b = e.borrow();
            (b.x, b.y, b.class)
        };
        match class {
            EC::Dinosaur => None,
            EC::DeadPumpkin => {
                self.remove_entity(x, y, true);
                None
            }
            EC::Apple => Some(empty_items()),
            EC::Hedge => {
                self.remove_maze(e);
                None
            }
            EC::Treasure => {
                if e.borrow().repositioning {
                    return Some(empty_items());
                }
                self.remove_maze(e);
                let size = e.borrow().maze_size as f64;
                let n = e.borrow().so.drop_amount * size * size * self.yield_factor(e);
                if gold_diag_on() {
                    eprintln!("GDF {} {:.3} H size={} n={} stock={} tf={}", self.gd_seed, dur_seconds(self.current_time), size, n, self.items[item_id("gold")] + n, e.borrow().treasure_factor);
                }
                Some(one_item("gold", n))
            }
            EC::Cactus => Some(self.cactus_harvest(e)),
            EC::Pumpkin => {
                let (size, num_weird) = self.remove_pumpkin(e);
                Some(self.pumpkin_drops(e, size, num_weird))
            }
            EC::Sunflower => {
                let mut max = i32::MIN;
                let mut count = 0;
                for c in self.cells.iter() {
                    if let Some(s) = &c.entity {
                        let b = s.borrow();
                        if b.class == EC::Sunflower {
                            count += 1;
                            max = max.max(b.number);
                        }
                    }
                }
                let mut boost = e.borrow().number == max && count >= 10;
                let had = self.had_incorrect_sunflower_harvest;
                self.had_incorrect_sunflower_harvest = !boost;
                if had {
                    boost = false;
                }
                e.borrow_mut().get_boost = boost;
                self.growable_harvest(e)
            }
            _ => self.growable_harvest(e),
        }
    }

    fn growable_harvest(&mut self, e: &E) -> Option<Items> {
        let result = if self.harvestable(e) { self.growable_get_yield(e) } else { empty_items() };
        let (x, y) = {
            let b = e.borrow();
            (b.x, b.y)
        };
        self.remove_entity(x, y, true);
        Some(result)
    }

    fn on_restart(&mut self, e: &E) {
        let (so, class, x, y) = {
            let b = e.borrow();
            (b.so, b.class, b.x, b.y)
        };
        // Entity.OnRestart
        let orientation = if so.random_rotation { self.plant_rng(0, x, y).next_range(0, 4) as u8 } else { 2 };
        e.borrow_mut().orientation = orientation;
        if is_growable(class) {
            // gooIndex = randomVarious.Next(gooMeshes.Count - 1)
            self.plant_rng(0, x, y).next_max(1);
            if so.companion {
                self.choose_companion(e);
            }
            self.restart_growth(e);
        }
        match class {
            EC::Cactus => {
                let i = self.idx(x, y);
                if self.cells[i].cactus_number == -1 {
                    self.cells[i].cactus_number = self.plant_rng(2, x, y).next_max(10);
                }
                let mut b = e.borrow_mut();
                b.number = self.cells[i].cactus_number;
                b.is_popped = false;
                b.plant_time = self.current_time;
            }
            EC::Tree => self.update_neighbors(x, y),
            EC::Pumpkin => {
                let n = just_sha256_it(&mut self.random_pumpkin) as f64;
                e.borrow_mut().mysterious_number = n;
            }
            EC::Sunflower => {
                let n = self.plant_rng(3, x, y).next_range(7, 16);
                e.borrow_mut().number = n;
            }
            EC::Treasure => {
                let mut b = e.borrow_mut();
                b.treasure_factor = 1;
                b.start_time = self.current_time;
                b.repositioning = false;
            }
            EC::Dinosaur => {
                let i = self.idx(x, y);
                if self.cells[i].ground == "grassland" {
                    self.cells[i].ground = "soil";
                }
            }
            _ => {}
        }
    }

    fn on_free(&mut self, e: &E) {
        let (class, x, y) = {
            let b = e.borrow();
            (b.class, b.x, b.y)
        };
        if is_growable(class) {
            self.stop_growing(e);
            // the stopped timer is dropped from the queue when its time comes; the entity need
            // not hold it (which would keep both alive)
            e.borrow_mut().grow_timer = None;
        }
        match class {
            EC::Tree => self.update_neighbors(x, y),
            EC::Pumpkin => {
                self.remove_pumpkin(e);
            }
            EC::Hedge | EC::Treasure => {
                self.remove_maze(e);
                e.borrow_mut().removed = true;
            }
            EC::Dinosaur => {
                let (in_snake, uid) = {
                    let b = e.borrow();
                    (b.is_in_snake, b.drone_uid)
                };
                if in_snake {
                    let di = self.drones.iter().position(|d| matches!(d, Some(d) if d.uid == uid));
                    if let Some(di) = di {
                        let wearing = {
                            let d = self.drones[di].as_ref().unwrap();
                            d.hat.name == "dinosaur_hat" && d.hat.dino.is_some()
                        };
                        if wearing {
                            let _ = self.drone_change_hat(di, create_hat("straw_hat", true));
                        }
                    }
                }
            }
            _ => {}
        }
    }

    fn entity_measure(&self, e: &E) -> Option<V> {
        let b = e.borrow();
        match b.class {
            EC::Cactus | EC::Sunflower => Some(V::Num(b.number as f64)),
            EC::Pumpkin => Some(V::Num(b.mysterious_number)),
            EC::Treasure => Some(tuple2(b.x as f64, b.y as f64)),
            EC::Hedge => {
                // The scan over the maze's square, x then y, stops at the first treasure: the
                // same as the first of the farm's treasure cells, in that order, inside the square.
                {
                    let mut tc = self.treasure_cells.borrow_mut();
                    if tc.0 != self.grid_version {
                        tc.1.clear();
                        for (i, c) in self.cells.iter().enumerate() {
                            if matches!(&c.entity, Some(t) if t.borrow().class == EC::Treasure) {
                                tc.1.push((i as i32 % self.wx, i as i32 / self.wx));
                            }
                        }
                        tc.1.sort_unstable();
                        tc.0 = self.grid_version;
                    }
                }
                let (lx, ly, n) = (b.low_left_corner.0, b.low_left_corner.1, b.maze_size);
                for &(i, j) in self.treasure_cells.borrow().1.iter() {
                    if i >= lx && i < lx + n && j >= ly && j < ly + n {
                        if let Some(t) = self.entity_or_null(i, j) {
                            if !same(&t, e) && t.borrow().class == EC::Treasure {
                                return Some(tuple2(i as f64, j as f64));
                            }
                        }
                    }
                }
                Some(V::None)
            }
            EC::Apple => {
                if !b.has_next_pos {
                    return Some(V::None);
                }
                let np = b.apple_next_pos;
                let next_is_dino = matches!(self.entity_or_null(np.0, np.1), Some(o) if !same(&o, e) && o.borrow().class == EC::Dinosaur);
                if next_is_dino {
                    let mut num = 0;
                    let mut empty: Option<(i32, i32)> = None;
                    for (i, c) in self.cells.iter().enumerate() {
                        match &c.entity {
                            Some(o) => {
                                if !same(o, e) && o.borrow().class == EC::Dinosaur {
                                    num += 1;
                                }
                            }
                            None => {
                                if empty.is_some() {
                                    return Some(tuple2(np.0 as f64, np.1 as f64));
                                }
                                empty = Some((i as i32 % self.wx, i as i32 / self.wx));
                            }
                        }
                    }
                    let num2 = self.wx * self.wy - 2;
                    if let (true, Some(p)) = (num == num2, empty) {
                        return Some(tuple2(p.0 as f64, p.1 as f64));
                    }
                }
                Some(tuple2(np.0 as f64, np.1 as f64))
            }
            _ => None,
        }
    }

    // ---- Cactus -----------------------------------------------------------------------------
    fn cactus_at(&self, x: i32, y: i32) -> Option<E> {
        match self.entity_or_null(x, y) {
            Some(e) if e.borrow().class == EC::Cactus => Some(e),
            _ => None,
        }
    }

    fn cactus_are_sorted(one: &Option<E>, two: &Option<E>) -> bool {
        let (a, b) = match (one, two) {
            (Some(a), Some(b)) => (a.borrow(), b.borrow()),
            _ => return true,
        };
        if !a.is_grown || !b.is_grown {
            return false;
        }
        let num = a.number - b.number;
        !(num != 0 && num > 0)
    }

    fn cactus_is_sorted(&self, c: &E) -> bool {
        let (x, y, grown) = {
            let b = c.borrow();
            (b.x, b.y, b.is_grown)
        };
        if !grown {
            return false;
        }
        let me = Some(c.clone());
        Sim::cactus_are_sorted(&me, &self.cactus_at(x, y + 1))
            && Sim::cactus_are_sorted(&me, &self.cactus_at(x + 1, y))
            && Sim::cactus_are_sorted(&self.cactus_at(x, y - 1), &me)
            && Sim::cactus_are_sorted(&self.cactus_at(x - 1, y), &me)
    }

    fn cactus_pop(&mut self, c: &E, popped: &mut Vec<E>, num_weird: &mut i32) {
        // The recursion of Cactus.Pop, with an explicit stack so a 32x32 field cannot overflow.
        let mut stack = vec![c.clone()];
        while let Some(cur) = stack.pop() {
            let (x, y) = {
                let mut b = cur.borrow_mut();
                if b.is_popped || !b.is_grown {
                    continue;
                }
                b.is_popped = true;
                if b.weird {
                    *num_weird += 1;
                }
                (b.x, b.y)
            };
            popped.push(cur.clone());
            let neighbors = [self.cactus_at(x, y + 1), self.cactus_at(x + 1, y), self.cactus_at(x, y - 1), self.cactus_at(x - 1, y)];
            if !neighbors.iter().all(|n| match n {
                None => true,
                Some(n) => self.cactus_is_sorted(n),
            }) {
                continue;
            }
            for n in neighbors.iter().rev().flatten() {
                stack.push(n.clone());
            }
        }
    }

    fn cactus_harvest(&mut self, c: &E) -> Items {
        let (x, y, grown) = {
            let b = c.borrow();
            (b.x, b.y, b.is_grown)
        };
        if !grown {
            self.remove_entity(x, y, true);
            return empty_items();
        }
        let mut list = Vec::new();
        let mut num_weird = 0;
        self.cactus_pop(c, &mut list, &mut num_weird);
        let count = list.len() as f64;
        // CACTUS_MAP=<min cells>: print every harvest of at least that many cells as a map to stderr
        // (popped cells as their size 0-9, unpopped cactus as a-j, w = popped weird, '.' no cactus)
        static CMAP: std::sync::OnceLock<Option<usize>> = std::sync::OnceLock::new();
        if let Some(mc) = *CMAP.get_or_init(|| std::env::var("CACTUS_MAP").ok().and_then(|v| v.parse::<usize>().ok())) {
            if list.len() >= mc {
                let mut s = format!("CMAP cells={} weird={} at=({},{})\n", list.len(), num_weird, x, y);
                for yy in (0..self.wy).rev() {
                    for xx in 0..self.wx {
                        let ch = match self.cactus_at(xx, yy) {
                            None => '.',
                            Some(e) => {
                                let b = e.borrow();
                                if b.is_popped {
                                    if b.weird { 'w' } else { (b'0' + b.number as u8) as char }
                                } else {
                                    (b'a' + b.number as u8) as char
                                }
                            }
                        };
                        s.push(ch);
                    }
                    s.push('\n');
                }
                eprint!("{}", s);
            }
        }
        // CACTUS_SHORT_DIAG=1: print exact ungrown/unsorted cell causes on short 12x12 (<111) or 16x16 (<193) harvests
        static CSHORT: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
        if *CSHORT.get_or_init(|| std::env::var("CACTUS_SHORT_DIAG").ok().as_deref() == Some("1")) {
            let exp_cells = if self.wx == 16 { 193usize } else if self.wx == 12 { 111usize } else { 0usize };
            if exp_cells > 0 && list.len() >= 10 && list.len() < exp_cells {
                let mut tot_cac = 0usize;
                let mut issues = Vec::new();
                for yy in 0..self.wy {
                    for xx in 0..self.wx {
                        if let Some(e) = self.cactus_at(xx, yy) {
                            tot_cac += 1;
                            let (num, gr, pop) = {
                                let b = e.borrow();
                                (b.number, b.is_grown, b.is_popped)
                            };
                            if !pop || !self.cactus_is_sorted(&e) {
                                let mut bad = String::new();
                                if !gr { bad.push('U'); }
                                let me = Some(e.clone());
                                if !Sim::cactus_are_sorted(&me, &self.cactus_at(xx, yy + 1)) { bad.push('N'); }
                                if !Sim::cactus_are_sorted(&me, &self.cactus_at(xx + 1, yy)) { bad.push('E'); }
                                if !Sim::cactus_are_sorted(&self.cactus_at(xx, yy - 1), &me) { bad.push('S'); }
                                if !Sim::cactus_are_sorted(&self.cactus_at(xx - 1, yy), &me) { bad.push('W'); }
                                if !bad.is_empty() && issues.len() < 16 {
                                    issues.push(format!("({},{})={}{}[{}]", xx, yy, num, if pop { "p" } else { "u" }, bad));
                                }
                            }
                        }
                    }
                }
                eprintln!(
                    "CSHORT t={:.3} wx={} popped={}/{} tot={} at=({},{}) issues=[{}]",
                    dur_seconds(self.current_time),
                    self.wx,
                    list.len(),
                    exp_cells,
                    tot_cac,
                    x,
                    y,
                    issues.join(" ")
                );
            }
        }
        for item in list.iter() {
            let (ix, iy) = {
                let b = item.borrow();
                (b.x, b.y)
            };
            self.remove_entity(ix, iy, true);
        }
        // GetDrops
        let num = self.yield_factor(c) * count;
        let num2 = (0.5 * num_weird as f64 * num).floor();
        let mut block = one_item("cactus", count * num - num2);
        if num2 > 0.0 {
            block[item_id("weird_substance")] += num2;
        }
        block
    }

    // ---- PumpkinController ------------------------------------------------------------------
    fn add_pumpkin(&mut self, p: &E) {
        let pos = {
            let b = p.borrow();
            (b.x, b.y)
        };
        self.pumpkins.insert(pos, p.clone());
        self.merge_with_others(pos);
    }

    /// returns (size.x, numWeird); size 0 means the pumpkin was not part of a group
    fn remove_pumpkin(&mut self, p: &E) -> (i32, i32) {
        let mut num_weird = 0;
        let rect = match self.groups.get(&eptr(p)) {
            Some(r) => *r,
            None => {
                let (x, y) = {
                    let b = p.borrow();
                    (b.x, b.y)
                };
                self.remove_entity(x, y, true);
                return (0, 0);
            }
        };
        if rect.w + 1 >= 12 && std::env::var("PK_WDUMP").is_ok() {
            let mut v: Vec<f64> = Vec::new();
            let mut l: Vec<f64> = Vec::new();
            for item in rect.positions() {
                let w = self.cells[self.idx(item.0, item.1)].water_volume;
                if item.0 >= 12 || item.1 >= 12 { l.push(w); } else { v.push(w); }
            }
            let f = |a: &mut Vec<f64>| -> String { if a.is_empty() { return String::new(); } a.sort_by(|x, y| x.partial_cmp(y).unwrap()); let n = a.len(); let m: f64 = a.iter().sum::<f64>() / n as f64; format!("n={} mean={:.3} p10={:.2} p50={:.2} p90={:.2}", n, m, a[n / 10], a[n / 2], a[n * 9 / 10]) };
            eprintln!("PKW {:.3} size={} in12: {} | L: {} stock={}", dur_seconds(self.current_time), rect.w + 1, f(&mut v), f(&mut l), self.items[item_id("water")]);
        }
        for item in rect.positions() {
            if let Some(q) = self.pumpkins.get(&item).cloned() {
                self.groups.remove(&eptr(&q));
            }
            if let Some(e) = self.entity_at(item.0, item.1) {
                let b = e.borrow();
                if b.class == EC::Pumpkin && b.weird {
                    num_weird += 1;
                }
            }
            self.remove_entity(item.0, item.1, true);
            self.pumpkins.remove(&item);
        }
        (rect.w + 1, num_weird)
    }

    fn pumpkin_drops(&self, p: &E, size: i32, num_weird: i32) -> Items {
        let num = size.min(6) as f64 * self.yield_factor(p);
        let num2 = (num_weird as f64 * 0.5 * num).floor();
        let n = (size * size) as f64 * num - num2;
        let mut block = one_item("pumpkin", n);
        if num2 > 0.0 {
            block[item_id("weird_substance")] += num2;
        }
        block
    }

    fn merge_with_others(&mut self, pos: (i32, i32)) {
        let y = self.wy;
        let n = (y * y) as usize;
        // array[i].x is the size of the largest full square whose low-left corner is cell i
        let mut array = vec![0i32; n];
        for &(px, py) in self.pumpkins.keys() {
            if px >= 0 && px < y && py >= 0 && py < y {
                array[(px + y * py) as usize] = 1;
            }
        }
        // The game grows every square one size per sweep until a sweep changes nothing; that
        // ends with each cell at 1 + the smallest of its three upper/right neighbours (a pumpkin
        // off the last row and column), the size of its largest square, and `num` at the largest
        // of those (at least 1): computed here in one sweep from the top right.
        let mut num = 1;
        let yu = y as usize;
        for r in (0..yu.saturating_sub(1)).rev() {
            for c in (0..yu - 1).rev() {
                let j = c + yu * r;
                if array[j] != 0 {
                    let m = array[j + 1].min(array[j + yu]).min(array[j + yu + 1]);
                    array[j] = m + 1;
                    num = num.max(m + 1);
                }
            }
        }
        let rect = self.largest_square(&array, y, num, pos);
        let positions = rect.positions();
        let first = self.pumpkins[&positions[0]].clone();
        let mysterious = first.borrow().mysterious_number;
        for item in positions {
            let q = self.pumpkins[&item].clone();
            self.groups.insert(eptr(&q), rect);
            q.borrow_mut().mysterious_number = mysterious;
        }
    }

    fn largest_square(&self, dp: &[i32], n: i32, mut square_size: i32, pos: (i32, i32)) -> RectInt {
        while square_size > 1 {
            // (only the corners whose square holds pos, in the same order)
            let (x0, x1) = ((pos.0 - square_size + 1).max(0), pos.0.min(n - 1));
            let (y0, y1) = ((pos.1 - square_size + 1).max(0), pos.1.min(n - 1));
            for ry in y0..=y1 {
                for rx in x0..=x1 {
                    let i = (rx + n * ry) as usize;
                    let r = RectInt { x: rx, y: ry, w: square_size - 1, h: square_size - 1 };
                    if dp[i] >= square_size && !self.has_overlaps(&r) {
                        return r;
                    }
                }
            }
            square_size -= 1;
        }
        RectInt { x: pos.0, y: pos.1, w: 0, h: 0 }
    }

    fn has_overlaps(&self, r: &RectInt) -> bool {
        for item in r.positions() {
            if let Some(q) = self.pumpkins.get(&item) {
                if let Some(g) = self.groups.get(&eptr(q)) {
                    if g.x_max() > r.x_max() || g.y_max() > r.y_max() || g.x < r.x || g.y < r.y {
                        return true;
                    }
                }
            }
        }
        false
    }

    // ---- Mazes ------------------------------------------------------------------------------
    fn remove_maze(&mut self, e: &E) {
        let (removed, size, corner) = {
            let b = e.borrow();
            (b.removed, b.maze_size, b.low_left_corner)
        };
        if removed {
            return;
        }
        if self.audit.is_some() {
            self.audit_maze_end();
        }
        for i in 0..size {
            for j in 0..size {
                let (x, y) = (i + corner.0, j + corner.1);
                if !self.in_bounds(x, y) {
                    continue;
                }
                if let Some(h) = self.entity_at(x, y) {
                    let hit = {
                        let b = h.borrow();
                        is_hedge(b.class) && !b.removed
                    };
                    if hit {
                        h.borrow_mut().removed = true;
                        if maze_end_soil(size) {
                            // MAZE_END_SOIL oracle: the maze leaves soil everywhere (as if every cell was tilled under its hedge)
                            self.set_ground(x, y, "soil");
                        }
                        self.remove_entity(x, y, true);
                    }
                }
            }
        }
    }

    /// BushPlant.GenerateHedgeMaze
    fn orc_note(&mut self, x: i32, y: i32, dir: u8) {
        let n = self.wx;
        if self.orc_seen.len() != (n * self.wy) as usize {
            return;
        }
        if std::env::var("MZ_ORACLE_FREEZE").is_ok() {
            let smin: usize = std::env::var("MZ_ORACLE_SPLIT_MIN").ok().and_then(|v| v.parse().ok()).unwrap_or(16);
            if self.orc_home.iter().filter(|&&h| h >= 0).count() >= smin {
                return;
            }
        }
        let (vx, vy) = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
        if vx < 0 || vy < 0 || vx >= n || vy >= self.wy {
            return;
        }
        self.orc_seen[(x + y * n) as usize] |= 1 << dir;
        self.orc_seen[(vx + vy * n) as usize] |= 1 << reverse_dir(dir);
    }

    /// true open-edge mask of cell (x, y) in the maze
    fn orc_true_mask(&self, x: i32, y: i32) -> u8 {
        let mut m = 0u8;
        let n = self.wx;
        if let Some(e) = self.entity_at(x, y) {
            let b = e.borrow();
            if !is_hedge(b.class) {
                return 0;
            }
            let w = b.walls.borrow();
            for k in 0..4u8 {
                let (vx, vy) = (x + DIRS[k as usize].0, y + DIRS[k as usize].1);
                if vx < 0 || vy < 0 || vx >= n || vy >= self.wy {
                    continue;
                }
                if w[k as usize] {
                    continue;
                }
                if let Some(e2) = self.entity_at(vx, vy) {
                    let b2 = e2.borrow();
                    if is_hedge(b2.class) && !b2.walls.borrow()[reverse_dir(k) as usize] {
                        m |= 1 << k;
                    }
                }
            }
        }
        m
    }

    /// MZ_ORACLE=1 (true walls) / 2 (pooled observations); MZ_ORACLE_SPLIT=1 adds a Voronoi
    /// re-split over the registered homes (bit 4 = mine, bit 5 = split valid).
    /// The calling drone's position is registered as its home.
    fn orc_query(&mut self, di: usize) -> V {
        let n = self.wx;
        let nn = (n * self.wy) as usize;
        if self.orc_seen.len() != nn {
            self.orc_seen = vec![0u8; nn];
        }
        let mut mask = vec![0u8; nn];
        for c in 0..nn {
            let (x, y) = ((c as i32) % n, (c as i32) / n);
            mask[c] = if orc_mode() == 1 { self.orc_true_mask(x, y) } else { self.orc_seen[c] & self.orc_true_mask(x, y) };
        }
        let (x, y) = self.dpos(di);
        if self.orc_home.len() <= di {
            self.orc_home.resize(di + 1, -1);
        }
        self.orc_home[di] = (x + y * n) as i64;
        let split = std::env::var("MZ_ORACLE_SPLIT").map_or(false, |v| v == "1");
        let live = self.drones.iter().filter(|d| d.is_some()).count();
        let reg = self.orc_home.iter().filter(|&&h| h >= 0).count();
        let smin: usize = std::env::var("MZ_ORACLE_SPLIT_MIN").ok().and_then(|v| v.parse().ok()).unwrap_or(16);
        if split && reg >= live && live >= smin {
            // multi-source BFS, ties to the lower drone id (sources pushed in id order)
            let mut owner = vec![usize::MAX; nn];
            let mut q = std::collections::VecDeque::new();
            for (d, &h) in self.orc_home.iter().enumerate() {
                if h >= 0 && owner[h as usize] == usize::MAX {
                    owner[h as usize] = d;
                    q.push_back(h as usize);
                }
            }
            while let Some(c) = q.pop_front() {
                let (cx, cy) = ((c as i32) % n, (c as i32) / n);
                for k in 0..4u8 {
                    if mask[c] & (1 << k) == 0 {
                        continue;
                    }
                    let v = (cx + DIRS[k as usize].0 + (cy + DIRS[k as usize].1) * n) as usize;
                    if owner[v] == usize::MAX {
                        owner[v] = owner[c];
                        q.push_back(v);
                    }
                }
            }
            for c in 0..nn {
                mask[c] |= 32;
                if owner[c] == di {
                    mask[c] |= 16;
                }
            }
        }
        new_list(mask.into_iter().map(|m| V::Num(m as f64)).collect())
    }

    fn generate_hedge_maze(&mut self, bush: &E, desired_size: i32) {
        if gold_diag_on() {
            eprintln!("GDM {} {:.3} size={} ws={}", self.gd_seed, dur_seconds(self.current_time), desired_size, self.items[item_id("weird_substance")]);
        }
        self.orc_seen = vec![0u8; (self.wx * self.wy) as usize];
        self.orc_home.clear();
        self.orc_owner = vec![-1i64; (self.wx * self.wy) as usize];
        let pos = {
            let b = bush.borrow();
            (b.x, b.y)
        };
        let mut num = 1;
        let mut v = pos;
        let mut v2 = (-1, -1);
        let mut array = [false; 4];
        let idx = |d: (i32, i32)| -> usize { (if d.0 > 0 { 1 } else { 0 }) + (if d.1 > 0 { 2 } else { 0 }) };
        while num < desired_size {
            let mut v3 = v;
            let mut v4 = v;
            if v2.0 > 0 {
                v3.1 += if v2.1 > 0 { num } else { -1 };
                v4.0 += num;
                if v2.1 < 0 {
                    v4.1 += num - 1;
                }
            } else {
                v3.0 += num - 1;
                v3.1 += if v2.1 > 0 { num } else { -1 };
                v4.0 -= 1;
                if v2.1 < 0 {
                    v4.1 += num - 1;
                }
            }
            // every surface cell is at the same depth, so the strip is free if it is inside the farm
            if self.in_bounds(v3.0, v3.1) && self.in_bounds(v4.0, v4.1) {
                num += 1;
                if v2.0 < 0 {
                    v.0 -= 1;
                }
                if v2.1 < 0 {
                    v.1 -= 1;
                }
                v2 = (-v2.0, -v2.1);
                continue;
            }
            array[idx(v2)] = true;
            let mut num5 = 0;
            let mut found = false;
            while num5 < 3 {
                v2 = (-v2.1, v2.0);
                if array[idx(v2)] {
                    num5 += 1;
                    continue;
                }
                found = true;
                break;
            }
            if !found {
                break;
            }
        }
        let cells = (num * num) as usize;
        let mut array2: Vec<Option<[bool; 4]>> = vec![None; cells];
        let num6 = self.random_maze.next_max(num * num) as usize;
        array2[num6] = Some([true; 4]);
        let mut list = vec![num6];
        let mut flag = false;
        let mut list2: Vec<usize> = Vec::new();
        while let Some(&num7) = list.last() {
            let num8 = (num7 as i32) % num;
            let num9 = (num7 as i32) / num;
            // OrderBy(k => randomMaze.Next()): one key per direction, stable sort
            let mut order: Vec<(i32, u8)> = (0u8..4).map(|d| (self.random_maze.next(), d)).collect();
            order.sort_by_key(|k| k.0);
            for (_, item) in order.iter() {
                let dv = DIRS[*item as usize];
                let num10 = num8 + dv.0;
                let num11 = num9 + dv.1;
                if num10 >= 0 && num11 >= 0 && num10 < num && num11 < num && array2[(num10 + num * num11) as usize].is_none() {
                    let ni = (num10 + num * num11) as usize;
                    list.push(ni);
                    let mut w = [true; 4];
                    w[reverse_dir(*item) as usize] = false;
                    array2[ni] = Some(w);
                    array2[num7].as_mut().unwrap()[*item as usize] = false;
                    flag = false;
                    break;
                }
            }
            if *list.last().unwrap() == num7 {
                list.pop();
                if !flag {
                    list2.push(num7);
                    flag = true;
                }
            }
        }
        let num12 = list2[self.random_maze.next_max(list2.len() as i32 - 1) as usize];
        for num13 in 0..num {
            for num14 in 0..num {
                let flag2 = num12 == (num13 + num * num14) as usize;
                let (x, y) = (num13 + v.0, num14 + v.1);
                self.set_ground(x, y, "grassland");
                let hedge = self.set_entity(x, y, if flag2 { "treasure" } else { "hedge" });
                {
                    let mut b = hedge.borrow_mut();
                    b.walls = Rc::new(RefCell::new(array2[(num13 + num * num14) as usize].unwrap()));
                    b.low_left_corner = v;
                    b.maze_size = num;
                }
                if flag2 {
                    self.choose_next_position(&hedge);
                }
            }
        }
        if self.audit.is_some() {
            let tx = (num12 as i32) % num + v.0;
            let ty = (num12 as i32) / num + v.1;
            self.audit_maze_start(v, num, (tx, ty));
        }
    }

    fn choose_next_position(&mut self, t: &E) {
        let (size, corner, pos) = {
            let b = t.borrow();
            (b.maze_size, b.low_left_corner, (b.x, b.y))
        };
        if size > 1 {
            loop {
                let np = (self.random_maze.next_max(size) + corner.0, self.random_maze.next_max(size) + corner.1);
                t.borrow_mut().next_pos = np;
                if np != pos {
                    break;
                }
            }
        }
    }

    fn is_in_same_maze(t: &E, hedge: &Option<E>) -> bool {
        match hedge {
            Some(h) => {
                if same(h, t) {
                    return !t.borrow().removed;
                }
                let (a, b) = (t.borrow(), h.borrow());
                is_hedge(b.class) && !b.removed && b.maze_size == a.maze_size && b.low_left_corner == a.low_left_corner
            }
            None => false,
        }
    }

    /// returns (result, useActionTicks)
    fn reposition_treasure(&mut self, t: &E, desired_size: i32) -> (bool, bool) {
        {
            let b = t.borrow();
            if b.maze_size <= 1 || desired_size < b.maze_size || b.treasure_factor >= 301 {
                return (false, false);
            }
            if b.repositioning {
                return (false, true);
            }
        }
        t.borrow_mut().repositioning = true;
        let size = t.borrow().maze_size as f64;
        let n = t.borrow().so.drop_amount * size * size * self.yield_factor(t);
        self.collect_items(Some(one_item("gold", n)), 0);
        if gold_diag_on() {
            eprintln!("GDF {} {:.3} R size={} n={} stock={} tf={} ndr={}", self.gd_seed, dur_seconds(self.current_time), size, n, self.items[item_id("gold")], t.borrow().treasure_factor, self.drones.len());
        }
        // a game timer of 200 ticks: --tweak compute keeps it at its real time, like an action
        let d = dur_mul(self.op_duration, 200.0 * self.tweak.action_scale());
        self.start_timer(TimerFn::CompleteRepositioning(t.clone()), d);
        (true, true)
    }

    fn complete_repositioning(&mut self, t: &E) {
        let (x, y, next, size, corner, factor, start_time, walls) = {
            let mut b = t.borrow_mut();
            if !b.repositioning || b.removed {
                return;
            }
            b.repositioning = false;
            (b.x, b.y, b.next_pos, b.maze_size, b.low_left_corner, b.treasure_factor, b.start_time, b.walls.clone())
        };
        if !self.in_bounds(x, y) || !matches!(self.entity_at(x, y), Some(c) if same(&c, t)) || !self.in_bounds(next.0, next.1) {
            return;
        }
        let hedge = self.entity_at(next.0, next.1);
        if !Sim::is_in_same_maze(t, &hedge) {
            return;
        }
        let hedge = hedge.unwrap();
        hedge.borrow_mut().removed = true;
        let hedge_walls = hedge.borrow().walls.clone();
        let obj = self.set_entity(next.0, next.1, "treasure");
        {
            let mut b = obj.borrow_mut();
            b.walls = hedge_walls;
            b.treasure_factor = factor + 1;
            b.start_time = start_time;
            b.maze_size = size;
            b.low_left_corner = corner;
        }
        self.choose_next_position(&obj);
        if self.audit.is_some() {
            self.audit_maze_spawn(next, (x, y));
        }
        t.borrow_mut().removed = true;
        let obj2 = self.set_entity(x, y, "hedge");
        {
            let mut b = obj2.borrow_mut();
            b.walls = walls;
            b.maze_size = size;
            b.low_left_corner = corner;
        }
        // `this` is the old treasure: removed, but its size and corner still identify the maze
        let same_maze = |sim: &Sim, px: i32, py: i32| -> Option<E> {
            let h = sim.entity_or_null(px, py)?;
            let ok = {
                let b = h.borrow();
                is_hedge(b.class) && !b.removed && b.maze_size == size && b.low_left_corner == corner
            };
            if ok { Some(h) } else { None }
        };
        for i in corner.0..corner.0 + size {
            for j in corner.1..corner.1 + size {
                if (i + j) % 2 == 1 {
                    continue;
                }
                for item in 0u8..4 {
                    let (vx, vy) = (i + DIRS[item as usize].0, j + DIRS[item as usize].1);
                    if !(self.random_maze.next_double() > 0.002)
                        && vx >= corner.0
                        && vy >= corner.1
                        && vx < corner.0 + size
                        && vy < corner.1 + size
                    {
                        if let (Some(h2), Some(h3)) = (same_maze(self, i, j), same_maze(self, vx, vy)) {
                            h2.borrow().walls.borrow_mut()[item as usize] = false;
                            h3.borrow().walls.borrow_mut()[reverse_dir(item) as usize] = false;
                        }
                    }
                }
            }
        }
    }

    // ---- Hats -------------------------------------------------------------------------------
    fn apple_cost(&self) -> Items {
        let num = (self.num_unlocked("dinosaurs") - 1).max(0);
        cost_block(entity_so("apple").cost, (1i32 << num).max(1) as f64)
    }

    fn bone_count(&self) -> f64 {
        let num = self.cells.iter().filter(|c| matches!(&c.entity, Some(e) if e.borrow().class == EC::Dinosaur)).count();
        let num2 = (self.num_unlocked("dinosaurs") - 1).max(0);
        (num as f64).powf(2.0).floor() * (1i32 << num2) as f64
    }

    /// Drone.ChangeHat(Hat newHat, ...)
    fn drone_change_hat(&mut self, di: usize, new_hat: Hat) -> R<()> {
        let old = std::mem::replace(&mut self.drones[di].as_mut().unwrap().hat, new_hat);
        self.hat_on_unequip(old);
        self.hat_on_equip(di)
    }

    fn hat_on_unequip(&mut self, hat: Hat) {
        let mut dino = match hat.dino {
            Some(d) => d,
            None => return,
        };
        if !dino.tail.is_empty() {
            let n = self.bone_count();
            let since_equip = self.current_time - dino.equip_time;
            self.collect_items(Some(one_item("bone", n)), since_equip);
            if let Some(a) = &mut self.audit {
                a.dino_end(dur_seconds(self.current_time), n);
            }
        } else if let Some(a) = &mut self.audit {
            a.dino_end(dur_seconds(self.current_time), 0.0);
        }
        let tail: Vec<E> = dino.tail.iter().cloned().collect();
        for item in tail.iter() {
            let (x, y) = {
                let mut b = item.borrow_mut();
                b.is_in_snake = false;
                (b.x, b.y)
            };
            self.remove_entity(x, y, true);
        }
        self.dino_remove_apple(&mut dino);
        dino.tail.clear();
    }

    fn dino_remove_apple(&mut self, dino: &mut DinosaurHat) {
        if let Some(t) = dino.target.take() {
            let (x, y) = {
                let b = t.borrow();
                (b.x, b.y)
            };
            if matches!(self.entity_or_null(x, y), Some(c) if same(&c, &t)) {
                self.remove_entity(x, y, true);
            }
        }
    }

    fn hat_on_equip(&mut self, di: usize) -> R<()> {
        if self.drones[di].as_ref().unwrap().hat.name != "dinosaur_hat" {
            return Ok(());
        }
        let wearing = self.drones.iter().filter(|d| matches!(d, Some(d) if d.hat.name == "dinosaur_hat")).count();
        if wearing > 1 {
            self.drones[di].as_mut().unwrap().hat = create_hat("straw_hat", true);
            return Err("error_dino_hat_already_used".into());
        }
        let mut dino = self.drones[di].as_mut().unwrap().hat.dino.take().unwrap();
        dino.equip_time = self.current_time;
        let (x, y) = {
            let d = self.drones[di].as_ref().unwrap();
            (d.x, d.y)
        };
        let free_here = match self.entity_at(x, y) {
            None => true,
            Some(e) => e.borrow().so.overplant,
        };
        if free_here {
            let cost = self.apple_cost();
            dino.snake_surface = Some((self.wx, self.wy));
            self.find_free_cells((x, y), &mut dino.free_cells);
            let mut target_pos = (0, 0);
            if self.items_contains(&cost) && self.try_choose_target(&dino.free_cells, &mut target_pos, Some((x, y))) {
                self.items_remove(&cost);
                if let Some(a) = &mut self.audit {
                    for (s, c) in a.seed_use_spent.iter_mut().zip(cost.iter()) {
                        *s += *c;
                    }
                    a.dino_start(dur_seconds(self.current_time), (x, y), target_pos);
                }
                let apple = self.set_entity(x, y, "apple");
                {
                    let mut b = apple.borrow_mut();
                    b.apple_next_pos = target_pos;
                    b.has_next_pos = true;
                }
                dino.target = Some(apple);
            } else {
                self.sh.warn("warning_missing_seed [Entities.Apple]".into());
            }
        }
        if let Some(d) = self.drones[di].as_mut() {
            if d.hat.name == "dinosaur_hat" {
                d.hat.dino = Some(dino);
            }
        }
        Ok(())
    }

    /// DinosaurHat.FindFreeCells' visiting order from drone_pos: a depth-first flood fill from a
    /// stack of the four neighbours that goes through every in-bounds cell whatever is on it
    fn flood_order(&mut self, drone_pos: (i32, i32)) -> Rc<[u32]> {
        if self.flood_size != (self.wx, self.wy) {
            self.flood_size = (self.wx, self.wy);
            self.flood_orders.clear();
            self.flood_orders.resize((self.wx * self.wy).max(0) as usize, None);
        }
        let start = (drone_pos.0 * self.wy + drone_pos.1) as usize;
        if let Some(o) = &self.flood_orders[start] {
            return o.clone();
        }
        let mut seen = vec![false; self.flood_orders.len()];
        seen[start] = true;
        let mut order: Vec<u32> = Vec::with_capacity(seen.len());
        let mut list: Vec<(i32, i32)> = DIRS.iter().map(|d| (drone_pos.0 + d.0, drone_pos.1 + d.1)).collect();
        while let Some(v) = list.pop() {
            if !self.in_bounds(v.0, v.1) {
                continue;
            }
            let i = (v.0 * self.wy + v.1) as usize;
            if !seen[i] {
                seen[i] = true;
                list.extend(DIRS.iter().map(|d| (v.0 + d.0, v.1 + d.1)));
                order.push(i as u32);
            }
        }
        let o: Rc<[u32]> = order.into();
        self.flood_orders[start] = Some(o.clone());
        o
    }

    fn flood_cell_free(&self, i: u32) -> bool {
        let (x, y) = (i as i32 / self.wy, i as i32 % self.wy);
        !matches!(self.entity_at(x, y), Some(e) if matches!(e.borrow().class, EC::Dinosaur | EC::Apple))
    }

    /// DinosaurHat.FindFreeCells' free cell list (its hash set is kept as the farm size)
    fn find_free_cells(&mut self, drone_pos: (i32, i32), free_cells: &mut Vec<(i32, i32)>) {
        free_cells.clear();
        let order = self.flood_order(drone_pos);
        for &i in order.iter() {
            if self.flood_cell_free(i) {
                free_cells.push((i as i32 / self.wy, i as i32 % self.wy));
            }
        }
    }

    /// whether FindFreeCells from drone_pos would find any free cell
    fn any_free_cell(&mut self, drone_pos: (i32, i32)) -> bool {
        let order = self.flood_order(drone_pos);
        order.iter().any(|&i| self.flood_cell_free(i))
    }

    fn try_choose_target(&mut self, free_cells: &[(i32, i32)], target_pos: &mut (i32, i32), current: Option<(i32, i32)>) -> bool {
        if self.wy <= 1 {
            return false;
        }
        if free_cells.is_empty() || (free_cells.len() == 1 && Some(free_cells[0]) == current) {
            return false;
        }
        loop {
            *target_pos = free_cells[self.random_snake.next_max(free_cells.len() as i32) as usize];
            if Some(*target_pos) != current {
                break;
            }
        }
        true
    }

    /// DinosaurHat.OnMove
    fn dino_on_move(&mut self, di: usize, old_pos: (i32, i32), new_pos: (i32, i32)) -> i32 {
        let mut dino = self.drones[di].as_mut().unwrap().hat.dino.take().unwrap();
        let uid = self.drones[di].as_ref().unwrap().uid;
        let mut flag = false;
        // The free cell list is read further down only to pick an apple's next cell (when the
        // drone is on the apple, or when the apple's next cell is the one the drone leaves) and to
        // see whether it is empty; it is the list as it was here, before this move changes cells.
        let surface_changed = dino.snake_surface != Some((self.wx, self.wy));
        let any_free = self.any_free_cell(old_pos);
        let list_needed = !surface_changed
            && match &dino.target {
                Some(t) => {
                    let b = t.borrow();
                    (b.x, b.y) == old_pos || b.apple_next_pos == old_pos
                }
                None => false,
            };
        if list_needed {
            self.find_free_cells(old_pos, &mut dino.free_cells);
        } else {
            dino.free_cells.clear();
        }
        if dino.target.is_some() && surface_changed {
            self.dino_remove_apple(&mut dino);
        }
        let num = self.wx * self.wy - 2;
        let on_apple = match &dino.target {
            Some(t) => {
                let b = t.borrow();
                (b.x, b.y) == old_pos && matches!(self.entity_at(old_pos.0, old_pos.1), Some(c) if same(&c, t))
            }
            None => false,
        };
        if on_apple {
            let cost = self.apple_cost();
            let flag2 = self.items_contains(&cost);
            flag = true;
            let next = dino.target.as_ref().unwrap().borrow().apple_next_pos;
            let next_free = match self.entity_at(next.0, next.1) {
                None => true,
                Some(e) => e.borrow().so.overplant,
            };
            let mut target_pos = (0, 0);
            let t_now = dur_seconds(self.current_time);
            let move_dt = (dino.ops as f64) * dur_seconds(self.op_duration);
            if next_free && flag2 && self.try_choose_target(&dino.free_cells, &mut target_pos, Some(next)) {
                self.items_remove(&cost);
                if let Some(a) = &mut self.audit {
                    for (s, c) in a.seed_use_spent.iter_mut().zip(cost.iter()) {
                        *s += *c;
                    }
                    a.dino_move_apple(t_now, move_dt, true, new_pos, Some(next));
                }
                let apple = self.set_entity(next.0, next.1, "apple");
                {
                    let mut b = apple.borrow_mut();
                    b.apple_next_pos = target_pos;
                    b.has_next_pos = true;
                }
                dino.target = Some(apple);
                dino.ops -= (dino.ops as f64 * 0.03).floor() as i32;
            } else {
                if let Some(a) = &mut self.audit {
                    a.dino_move_apple(t_now, move_dt, true, new_pos, None);
                }
                if !flag2 {
                    self.sh.warn("warning_missing_seed [Entities.Apple]".into());
                }
                dino.target = None;
            }
        } else if let Some(a) = &mut self.audit {
            let move_dt = (dino.ops as f64) * dur_seconds(self.op_duration);
            a.dino_move_apple(dur_seconds(self.current_time), move_dt, false, new_pos, None);
        }
        if flag || !dino.tail.is_empty() {
            let dinosaur = self.set_entity(old_pos.0, old_pos.1, "dinosaur");
            dinosaur.borrow_mut().drone_uid = uid;
            if !dino.tail.is_empty() && !flag {
                let last = dino.tail.back().unwrap().clone();
                let (lx, ly) = {
                    let mut b = last.borrow_mut();
                    b.is_in_snake = false;
                    (b.x, b.y)
                };
                self.remove_entity(lx, ly, true);
                dino.tail.pop_back();
            }
            dino.tail.push_front(dinosaur);
            let new_is_target = match (&dino.target, self.entity_or_null(new_pos.0, new_pos.1)) {
                (Some(t), Some(c)) => same(t, &c),
                (None, None) => true,
                _ => false,
            };
            if any_free && dino.tail.len() > 1 && !new_is_target {
                dino.tail.back().unwrap().borrow_mut().can_move_to = true;
            }
        }
        let mut bfs_next: Option<u64> = None;
        if on_apple {
            if let Some(t) = &dino.target {
                if self.audit.is_some() {
                    let next = {
                        let b = t.borrow();
                        (b.x, b.y)
                    };
                    let wx = self.wx;
                    let wy = self.wy;
                    let sz = (wx * wy) as usize;
                    let mut clear_at = vec![0i32; sz];
                    let tlen = dino.tail.len() as i32;
                    for (idx, seg) in dino.tail.iter().enumerate() {
                        let sb = seg.borrow();
                        let sx = sb.x;
                        let sy = sb.y;
                        if sx >= 0 && sy >= 0 && sx < wx && sy < wy {
                            // idx=0 is closest to head (clears last, at step tlen); idx=tlen-1 is tip (clears at step 1)
                            clear_at[(sx + sy * wx) as usize] = tlen - idx as i32;
                        }
                    }
                    let mut dist = vec![-1i32; sz];
                    let mut q = VecDeque::new();
                    if new_pos.0 >= 0 && new_pos.1 >= 0 && new_pos.0 < wx && new_pos.1 < wy {
                        let si = (new_pos.0 + new_pos.1 * wx) as usize;
                        dist[si] = 0;
                        q.push_back(new_pos);
                    }
                    let mut found = -1i32;
                    while let Some((cx, cy)) = q.pop_front() {
                        let d0 = dist[(cx + cy * wx) as usize];
                        if (cx, cy) == next {
                            found = d0;
                            break;
                        }
                        let nd = d0 + 1;
                        for (dx, dy) in DIRS {
                            let nx = cx + dx;
                            let ny = cy + dy;
                            if nx >= 0 && ny >= 0 && nx < wx && ny < wy {
                                let ni = (nx + ny * wx) as usize;
                                if dist[ni] == -1 && nd >= clear_at[ni] {
                                    dist[ni] = nd;
                                    q.push_back((nx, ny));
                                }
                            }
                        }
                    }
                    if found >= 0 {
                        bfs_next = Some(found as u64);
                    } else {
                        let md = ((next.0 - new_pos.0).abs() + (next.1 - new_pos.1).abs()) as u64;
                        bfs_next = Some(md);
                    }
                }
            }
        }
        if let Some(bd) = bfs_next {
            if let Some(a) = &mut self.audit {
                if let Some(ad) = &mut a.active_dino {
                    ad.next_bfs = Some(bd);
                }
            }
        }
        let retarget = matches!(&dino.target, Some(t) if t.borrow().apple_next_pos == old_pos);
        if retarget {
            let mut target_pos2 = (0, 0);
            if self.try_choose_target(&dino.free_cells, &mut target_pos2, None) {
                dino.target.as_ref().unwrap().borrow_mut().apple_next_pos = target_pos2;
            }
        }
        let _ = num;
        let ops = dino.ops;
        if let Some(d) = self.drones[di].as_mut() {
            if d.hat.name == "dinosaur_hat" {
                d.hat.dino = Some(dino);
            }
        }
        ops
    }

    // ---- Drone ------------------------------------------------------------------------------
    fn dpos(&self, di: usize) -> (i32, i32) {
        let d = self.drones[di].as_ref().unwrap();
        (d.x, d.y)
    }
    fn entity_under_drone(&self, di: usize) -> Option<E> {
        let (x, y) = self.dpos(di);
        self.entity_at(x, y)
    }
    fn target_pos(&self, di: usize, dir: Option<u8>) -> (i32, i32) {
        let (x, y) = self.dpos(di);
        match dir {
            None => (x, y),
            Some(d) => self.wrap(x + DIRS[d as usize].0, y + DIRS[d as usize].1),
        }
    }

    fn drone_can_move(&self, di: usize, dir: u8) -> bool {
        let (x, y) = self.dpos(di);
        let v = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
        let v2 = self.wrap(v.0, v.1);
        let hat = self.drones[di].as_ref().unwrap().hat.name;
        if hat_prevents_wrapping(hat) && v2 != v {
            return false;
        }
        if let Some(entity) = self.entity_at(v2.0, v2.1) {
            let b = entity.borrow();
            let ok = match b.class {
                EC::Hedge | EC::Treasure => !b.walls.borrow()[reverse_dir(dir) as usize],
                EC::Dinosaur => b.can_move_to,
                _ => true,
            };
            if !ok {
                return false;
            }
        }
        if let Some(entity2) = self.entity_at(x, y) {
            let b = entity2.borrow();
            if is_hedge(b.class) && b.walls.borrow()[dir as usize] {
                return false;
            }
        }
        true
    }

    /// returns (moved, ops)
    fn drone_move(&mut self, di: usize, dir: u8) -> (bool, f64) {
        let (x, y) = self.dpos(di);
        let new_pos = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
        let v2 = self.wrap(new_pos.0, new_pos.1);
        if !self.drone_can_move(di, dir) {
            return (false, OPERATION_OPS);
        }
        let mut ops = -1.0;
        if self.drones[di].as_ref().unwrap().hat.dino.is_some() {
            ops = self.dino_on_move(di, (x, y), new_pos) as f64;
        }
        if ops <= 0.0 {
            ops = ACTION_OPS;
        }
        if self.audit.is_some() {
            self.audit_on_move(di, (x, y), v2, ops);
        }
        if route_trace_on() && di == 0 {
            eprintln!("RT {:.3} M ({},{})->({},{})", dur_seconds(self.current_time), x, y, v2.0, v2.1);
        }
        if orc_mode() > 0 {
            self.orc_note(x, y, dir);
            let c = (v2.0 + v2.1 * self.wx) as usize;
            if c < self.orc_owner.len() && self.orc_owner[c] < 0 {
                self.orc_owner[c] = di as i64;
            }
        }
        let d = self.drones[di].as_mut().unwrap();
        d.x = v2.0;
        d.y = v2.1;
        (true, ops)
    }

    fn drone_harvest(&mut self, di: usize) -> bool {
        let entity = match self.entity_under_drone(di) {
            Some(e) => e,
            None => return false,
        };
        if self.audit.is_some() {
            self.audit_before_harvest(di, &entity);
        }
        // Cactus.Harvest reports the time since planting; every other plant reports zero
        let collection_duration = {
            let b = entity.borrow();
            if b.class == EC::Cactus { self.current_time - b.plant_time } else { 0 }
        };
        let is_cac = self.cact_prof.is_some() && entity.borrow().class == EC::Cactus;
        let rt_pre = if route_trace_on() && di == 0 {
            let b = entity.borrow();
            Some((b.so.name, b.is_grown, b.x, b.y))
        } else {
            None
        };
        let rt_comp = if rt_pre.is_some() { self.has_companion(&entity) } else { false };
        if std::env::var("LAYOUT_DIAG").is_ok() {
            let (comp_ok, grown, ex, ey, own) = { let b = entity.borrow(); (b.so.companion, b.is_grown, b.x, b.y, b.so.name) };
            if comp_ok && grown {
                let hit = self.has_companion(&entity);
                let (mut n_own, mut n_val, mut n_nc, mut n_emp, mut n_tot) = (0, 0, 0, 0, 0);
                let mut ncn = String::new();
                for dx in -3i32..=3 { for dy in -3i32..=3 {
                    if dx.abs() + dy.abs() > 3 || (dx == 0 && dy == 0) { continue; }
                    let w = self.wrap(ex + dx, ey + dy);
                    if w == (ex, ey) && self.wy != 1 { continue; }
                    n_tot += 1;
                    match self.entity_or_null(w.0, w.1) {
                        Some(o) => {
                            let nm = o.borrow().so.name;
                            if nm == own { n_own += 1; }
                            else if nm == "grass" || nm == "bush" || nm == "tree" || nm == "carrot" { n_val += 1; }
                            else { n_nc += 1; if ncn.is_empty() { ncn = nm.to_string(); } }
                        }
                        None => { n_emp += 1; }
                    }
                }}
                eprintln!("LD {} {} {} {} {} {} {} {} {} {} {} {} {}", self.last_unlock, self.num_unlocked(&self.last_unlock), self.wx, self.drones.len(), self.num_unlocked("polyculture"), own, di, n_tot, n_own, n_val, n_nc, n_emp, hit as u8);
            }
        }
        let unripe = self.audit.is_some() && !entity.borrow().is_grown;
        if unripe {
            self.kill_cause("unripe_harvest");
        }
        let items = self.entity_harvest(&entity);
        if unripe {
            self.kill_cause("");
        }
        if let Some((nm, gr, x, y)) = rt_pre {
            let mut got = String::new();
            if let Some(it) = &items {
                for (i, v) in it.iter().enumerate() {
                    if *v > 0.0 {
                        got += &format!("{}={} ", ITEM_NAMES[i], v);
                    }
                }
            }
            let w = self.cells[self.idx(x, y)].water_volume;
            eprintln!("RT {:.3} H ({},{}) {} ripe={} comp={} w={:.2} {} |{}", dur_seconds(self.current_time), x, y, nm, gr as u8, rt_comp as u8, w, got, self.rt_stock());
        }
        if is_cac {
            if let Some(it) = &items {
                let cg = it[item_id("cactus")];
                let wg = it[item_id("weird_substance")];
                if cg + wg > 0.0 {
                    let wx = self.wx;
                    let t = dur_seconds(self.current_time);
                    let lvl = (1i32 << (self.num_unlocked("cactus") - 1).max(0)) as f64;
                    let wstk = self.items[item_id("water")];
                    if let Some(cp) = &mut self.cact_prof {
                        cp.on_harvest(wx, di, t, cg, wg, lvl, wstk);
                    }
                }
            }
        }
        if self.audit.is_some() {
            self.audit_after_harvest(di, &entity, &items);
        }
        if rf_on() {
            if let Some(it) = &items {
                let (nm, x, y) = { let b = entity.borrow(); (b.so.name, b.x, b.y) };
                let hs = ACTION_OPS * dur_seconds(self.op_duration);
                rf_produce(di == 0, (x, y), nm, &it[..], &self.items[..], dur_seconds(self.current_time), hs);
            }
        }
        self.collect_items(items, collection_duration);
        self.drones[di].as_mut().unwrap().flight_height = 1;
        true
    }

    /// Drone.ChangeGround("soil")
    fn drone_till(&mut self, di: usize) {
        let (x, y) = self.dpos(di);
        let ground = self.cells[self.idx(x, y)].ground;
        if ground != "grassland" && ground != "soil" {
            return;
        }
        if let Some(a) = &mut self.audit {
            a.mark_acted(di);
        }
        let under_hedge = |sim: &Sim| matches!(sim.entity_at(x, y), Some(e) if is_hedge(e.borrow().class));
        if !under_hedge(self) {
            self.kill_cause("till");
            self.remove_entity(x, y, false);
            self.kill_cause("");
        }
        let is_over = matches!(self.entity_at(x, y), Some(e) if e.borrow().so.name == "soil") || ground == "soil";
        if is_over {
            self.set_ground(x, y, "grassland");
            if !under_hedge(self) {
                self.set_entity(x, y, "grass");
            }
        } else {
            self.set_ground(x, y, "soil");
        }
    }

    fn drone_plant(&mut self, di: usize, name: &'static str) -> R<bool> {
        let (x, y) = self.dpos(di);
        let so = entity_so(name);
        if let Some(e) = self.entity_at(x, y) {
            if !e.borrow().so.overplant {
                return Ok(false);
            }
        }
        let ground = self.cells[self.idx(x, y)].ground;
        // EntitySO.CanBePlacedOn
        let can_place = so.can_be_planted && !so.placeable_on.is_empty() && {
            let all = so.placeable_on[0] == "all";
            let listed = so.placeable_on.contains(&ground);
            all != listed
        };
        if !can_place {
            self.sh.warn(format!("warning_cant_plant_on_ground [Entities.{}, {}]", to_upper_snake(name), ground));
            return Ok(false);
        }
        if !self.is_unlocked(name) {
            return Err(err("error_missing_x_unlock", &[format!("Entities.{}", to_upper_snake(name))]));
        }
        if entity_class(so).is_none() {
            return Err(format!("Entities.{} belongs to the mining DLC, which is not ported", to_upper_snake(name)));
        }
        let num = (self.num_unlocked(so.yield_upgrade) - 1).max(0);
        let cost = cost_block(so.cost, (1i32 << num).max(1) as f64);
        if !self.items_remove(&cost) {
            self.sh.warn(format!("warning_missing_seed [Entities.{}]", to_upper_snake(name)));
            return Ok(false);
        }
        self.kill_cause("overplant");
        let e = self.set_entity(x, y, name);
        self.kill_cause("");
        if self.cact_prof.is_some() && name == "cactus" {
            e.borrow_mut().planted_by = di;
            let t = dur_seconds(self.current_time);
            let dt_act = ACTION_OPS * self.tweak.action_scale() * dur_seconds(self.op_duration);
            self.cact_prof.as_mut().unwrap().note_act(di, t, t + dt_act, 1, x, y);
        }
        if self.audit.is_some() {
            self.audit_on_plant(di, name, &cost, &e);
        }
        if route_trace_on() && di == 0 {
            eprintln!("RT {:.3} P ({},{}) {} w={:.2} |{}", dur_seconds(self.current_time), x, y, name, self.cells[self.idx(x, y)].water_volume, self.rt_stock());
        }
        self.drones[di].as_mut().unwrap().flight_height = 1;
        Ok(true)
    }

    // ---- Execution --------------------------------------------------------------------------
    fn add_program_state(&mut self, drone_id: usize, program: Vm, op_count: f64) -> StRef {
        let st = Rc::new(RefCell::new(PState::new(op_count, &mut self.random_random, drone_id as i32, self.sh.clone())));
        register_builtins(&st.borrow().module_state.global_scope.clone());
        st.borrow_mut().program = Some(Box::new(program));
        let ex = self.execution.as_mut().unwrap();
        assert!(drone_id < MAX_DRONE_SLOTS, "more than {} drones", MAX_DRONE_SLOTS);
        ex.hot[drone_id] = Hot { target_op_count: 0.0, awaited_drone_id: -1, resumes: 0 };
        ex.ops[drone_id] = op_count;
        ex.lasts[drone_id] = op_count;
        let fbitp: *mut FBits = &mut *ex.fbits;
        write_flags(&mut ex.flags[drone_id], fbitp, drone_id, F_PRESENT);
        {
            let mut b = st.borrow_mut();
            b.hot = &mut ex.hot[drone_id] as *mut Hot;
            b.opp = &mut ex.ops[drone_id] as *mut f64;
            b.lastp = &mut ex.lasts[drone_id] as *mut f64;
            b.flagp = &mut ex.flags[drone_id] as *mut u8;
            b.fbitp = fbitp;
        }
        if drone_id >= ex.states.len() {
            ex.states.push(Some(st.clone()));
        } else {
            ex.states[drone_id] = Some(st.clone());
        }
        st
    }

    /// new Execution(sim, syntaxTree, id) + Simulation.StartProgramExecution
    fn start_program_execution(&mut self, tree: Rc<Node>) {
        self.execution = Some(Execution {
            states: Vec::new(),
            hot: vec![HOT_EMPTY; MAX_DRONE_SLOTS],
            ops: vec![0.0; MAX_DRONE_SLOTS],
            lasts: vec![0.0; MAX_DRONE_SLOTS],
            flags: vec![0; MAX_DRONE_SLOTS],
            fbits: Box::new([0; 6]),
            main_state: None,
            global_op_count: 0.0,
            next_execution_time: self.current_time,
            stopped: false,
        });
        let st = self.add_program_state(0, Vm::main(&tree), 0.0);
        self.execution.as_mut().unwrap().main_state = Some(st);
        self.paused = false;
        self.finished = false;
    }

    fn min_op_count(&self, default: f64) -> f64 {
        let ex = self.execution.as_ref().unwrap();
        let n = ex.states.len();
        if n <= 64 {
            let b = &*ex.fbits;
            let running = b[0] & !b[1];
            return if running != 0 { masked_min(&ex.ops[..n], running) } else { default };
        }
        let (ops, flags) = (&ex.ops[..n], &ex.flags[..n]);
        let mut m = [f64::INFINITY; 4];
        let mut any = false;
        let mut i = 0;
        while i + 4 <= n {
            for k in 0..4 {
                let run = flags[i + k] & (F_PRESENT | F_AWAIT) == F_PRESENT;
                any |= run;
                m[k] = m[k].min(if run { ops[i + k] } else { f64::INFINITY });
            }
            i += 4;
        }
        while i < n {
            let run = flags[i] & (F_PRESENT | F_AWAIT) == F_PRESENT;
            any |= run;
            m[0] = m[0].min(if run { ops[i] } else { f64::INFINITY });
            i += 1;
        }
        if any { m[0].min(m[1]).min(m[2].min(m[3])) } else { default }
    }

    /// Wakes the sleepers (see Sim::sleepers) whose item a side effect just changed, at global op
    /// count g, while the apply loop is at drone `at`: each goes back to its first read that sees
    /// the change (a read at g sees it if it comes later in the loop, i.e. a higher index). A
    /// sleeper put back at g after `at` is due in this same loop: its bit joins `due`.
    fn wake_sleepers(&mut self, g: f64, at: usize, due: &mut u64) {
        let mut k = 0;
        while k < self.sleepers.len() {
            let (si, id, p) = self.sleepers[k];
            let ex = self.execution.as_mut().unwrap();
            let f = ex.flags.get(si).copied().unwrap_or(0);
            let st = match &ex.states.get(si) {
                Some(Some(st)) if f & F_PRESENT != 0 && f & F_SLEEP != 0 && (f & F_SE) >> 2 == SE_NUM_ITEMS => st.clone(),
                _ => {
                    // gone, or no longer this sleeper (a new drone in its slot has no F_SLEEP)
                    if f & F_SLEEP != 0 {
                        ex.flags[si] &= !F_SLEEP;
                    }
                    self.sleepers.swap_remove(k);
                    continue;
                }
            };
            let mut b = st.borrow_mut();
            let (last_at, v) = match b.spin_read {
                Some(r) => r,
                None => {
                    *b.flg() &= !F_SLEEP;
                    drop(b);
                    self.sleepers.swap_remove(k);
                    continue;
                }
            };
            if self.items[id] == v {
                k += 1;
                continue;
            }
            // the reads are at last_at + j * p
            let mut r = last_at + p * ((g - last_at) / p).ceil();
            if r == g && si < at {
                r += p;
            }
            if r < *b.op() {
                *b.op() = r;
                if let Some((x, _)) = b.spin_read.as_mut() {
                    *x = r - p;
                }
                if r == g && si > at && si < 64 {
                    *due |= 1u64 << si;
                }
            }
            *b.flg() &= !F_SLEEP;
            drop(b);
            self.sleepers.swap_remove(k);
        }
    }

    /// Wakes the sleepers (see Sim::cell_sleepers) one of whose reads a side effect just changed, at
    /// global op count g, while the apply loop is at drone `at`. Each goes back to its first
    /// skipped read that sees the change (one at g sees it if it comes later in the loop, i.e. a
    /// higher index). If that is not the first read of its pass, the reads before it in that
    /// pass came before the change and read what the last whole pass read: they are given those
    /// values and the program runs on to the read that sees the change. One put back at g after
    /// `at` is due in this same loop: its bit joins `due`.
    fn wake_cell_sleepers(&mut self, g: f64, at: usize, due: &mut u64) {
        let mut k = 0;
        while k < self.cell_sleepers.len() {
            let (si, c0, anchor) = (self.cell_sleepers[k].0, self.cell_sleepers[k].2, self.cell_sleepers[k].3);
            let st = self.cell_sleepers[k].1.clone();
            let here = matches!(self.execution.as_ref().unwrap().states.get(si), Some(Some(s)) if Rc::ptr_eq(s, &st));
            if !here {
                // its drone is gone, or another holds the slot
                st.borrow_mut().cell_anchor = f64::NAN;
                self.cell_sleepers.swap_remove(k);
                continue;
            }
            let prev = {
                let b = st.borrow();
                let still = *b.op() == anchor
                    && b.pass_rec
                    && b.cell_cur.n == 0
                    && !b.cell_prev.bad
                    && pure_read_code(&b.current_side_effect).is_some();
                if !still {
                    drop(b);
                    self.cell_sleepers.swap_remove(k);
                    continue;
                }
                b.cell_prev
            };
            let n = prev.n as usize;
            if self.pass_reads_same(si, &prev) {
                k += 1;
                continue;
            }
            self.cell_sleepers.swap_remove(k);
            {
                let mut b = st.borrow_mut();
                b.cell_anchor = f64::NAN;
                let f = *b.flg() & !F_ANCHOR;
                write_flags(b.flagp, b.fbitp, si, f);
            }
            // reads at c0 + j * p + o[i] for j >= 0; the pending one is at anchor
            let base = prev.reads[0].op;
            let p = anchor - base;
            let lead = prev.reads[n - 1].op - base;
            let sees = |q: f64| q > g || (q == g && si > at);
            let mut j = ((g - c0 - lead) / p).floor().max(0.0);
            let (aj, i) = loop {
                let aj = c0 + j * p;
                if let Some(i) = (0..n).find(|&i| sees(aj + (prev.reads[i].op - base))) {
                    break (aj, i);
                }
                j += 1.0;
            };
            if aj >= anchor {
                // the pending read is the first to see it
                continue;
            }
            let mut b = st.borrow_mut();
            let shift = aj - anchor;
            *b.op() = aj;
            for r in b.cell_prev.reads[..n].iter_mut() {
                r.op += shift;
            }
            if i > 0 {
                // the reads before it in its pass, with the values they read
                for r in 0..i {
                    let rd = prev.reads[r];
                    let (c, pos) = (*b.op(), vm_pos(&b));
                    b.module_state.return_value = decode_read(&rd.val);
                    b.cell_cur.push(rd.kind, rd.arg, c, rd.val, pos);
                    *b.op() += OPERATION_OPS;
                    b.set_se(SE::None);
                    drop(b);
                    perform_execution_step(&st, f64::INFINITY);
                    b = st.borrow_mut();
                }
                let want = aj + (prev.reads[i].op - base);
                let kind_ok = pure_read_code(&b.current_side_effect) == Some((prev.reads[i].kind, prev.reads[i].arg));
                if *b.op() != want || !kind_ok {
                    panic!("steady pass replay ended at op {} (wanted {}) on {:?}", *b.op(), want, std::mem::discriminant(&b.current_side_effect));
                }
            }
            if *b.op() == g && si > at && si < 64 {
                *due |= 1u64 << si;
            }
        }
    }

    /// empties Sim::sleepers (the start of an Execute call, or more than 64 drones)
    fn clear_sleepers(&mut self) {
        for (_, st, _, _) in self.cell_sleepers.iter() {
            st.borrow_mut().cell_anchor = f64::NAN;
        }
        self.cell_sleepers.clear();
        if let Some(ex) = self.execution.as_mut() {
            // no drone is asleep at its anchor now
            if ex.fbits[5] != 0 || ex.states.len() > 64 {
                ex.fbits[5] = 0;
                for f in ex.flags.iter_mut() {
                    *f &= !F_ANCHOR;
                }
            }
            for &(si, _, _) in self.sleepers.iter() {
                if let Some(f) = ex.flags.get_mut(si) {
                    *f &= !F_SLEEP;
                }
            }
        }
        self.sleepers.clear();
    }

    /// Not in the game: a shortcut with the same outcome. Drones spinning in
    /// `while get_time() < x: pass` take two ops per pass and affect nothing, yet the loop below
    /// would visit every pass of every one of them. A drone waiting for the clock moves straight
    /// to the first pass whose reading ends its wait (or the end of this Execute call, past which
    /// the op duration may change): its readings depend on nothing but its own op count, so other
    /// drones' side effects in between change none of them. A drone in `while num_items(i) < x:
    /// pass` reads what other drones change, so it moves only to the pass it would have reached
    /// by the time anything else can happen: another drone's next side effect, the end of a clock
    /// wait, or the end of this Execute call. `base` is the op count the current time stands for.
    /// (The ops skipped are consumed, for power, in this pass of Execute rather than spread over
    /// the later ones, as with any skipping.)
    /// Returns min_op_count(num) when it can tell it at no cost: no drone is in a wait it could
    /// skip, so the least op count of the others is that of every running drone.
    fn skip_busy_waits(&mut self, num: f64, base: f64) -> Option<f64> {
        if self.paused {
            return None;
        }
        let mut limit = num - 1.0;
        // each skipped drone with its ops per pass
        let mut waiting = std::mem::take(&mut self.waiting_scratch);
        waiting.clear();
        let persist = self.execution.as_ref().unwrap().states.len() <= 64;
        if !persist {
            self.clear_sleepers();
        }
        let ex = self.execution.as_ref().unwrap();
        let n = ex.states.len();
        // Only a drone asking for the time or an item count can be in a skippable wait; every other
        // running one just bounds the limit. Up to 64 drones, those are a mask and a minimum.
        let mut special = u64::MAX;
        if n <= 64 {
            // (kinds 1 and 2: exactly one of the two bits)
            let b = &*ex.fbits;
            let running = b[0] & !b[1];
            // (those known to only bound the limit count as plain running drones)
            let waits = (b[2] ^ b[3]) & !b[4];
            // (and those known to be asleep at their cell anchor neither bound it nor move)
            special = running & waits & !b[5];
            if special == 0 {
                // nothing to skip (min_op_count: num when no drone is running)
                self.waiting_scratch = waiting;
                return Some(if running != 0 { masked_min(&ex.ops[..n], running) } else { num });
            }
            let m = masked_min(&ex.ops[..n], running & !waits);
            limit = limit.min(m);
        }
        for si in 0..n {
            if n <= 64 {
                if special >> si == 0 {
                    break;
                }
                if special & (1u64 << si) == 0 {
                    continue;
                }
            }
            let f = ex.flags[si];
            if f & (F_PRESENT | F_AWAIT) != F_PRESENT {
                continue;
            }
            let k = (f & F_SE) >> 2;
            if k != SE_GET_TIME && k != SE_NUM_ITEMS || f & F_LONLY != 0 {
                limit = limit.min(ex.ops[si]);
                continue;
            }
            if f & F_SLEEP != 0 && k == SE_NUM_ITEMS {
                // asleep since an earlier pass of this call, and still past its every op count
                continue;
            }
            let b = ex.states[si].as_ref().unwrap().borrow();
            // `while num_items(i) < x: pass` that last read the count it would read now: every
            // pass until another drone's next side effect reads the same count and stays in the
            // loop. (The count changes only through side effects and timers, and timers run
            // between Execute calls.)
            if let (SE::NumItems(item), true, Some((_, v)), Some(p)) =
                (&b.current_side_effect, b.spin_loop, b.spin_read, b.spin_period)
            {
                let id = item_id(item);
                if p > 0.0 && self.items[id] == v {
                    drop(b);
                    // Reads nothing new until a side effect changes item `id` (see sleepers): it
                    // sleeps to its first pass past this Execute call, where it would stand when the
                    // call ends. A count does not depend on the clock, and a timer that changes it
                    // between calls comes before that pass.
                    waiting.push((si, p, num + 1.0, 0.0));
                    if f & F_SLEEP == 0 {
                        self.sleepers.push((si, id, p));
                        *ex.states[si].as_ref().unwrap().borrow().flg() |= F_SLEEP;
                    }
                    continue;
                }
            }
            // A drone in a steady loop pass (see Op::PassMark) at its first read, where the last
            // whole pass's read too, whose reads would all read now what they read then: every
            // pass does the same until another drone acts, at its op count or later (`limit`), so
            // it moves on by whole passes while every read of the passes it skips stays before
            // that (`lead`: from a pass's first read to its last).
            let read = pure_read_code(&b.current_side_effect);
            if read.is_some() && *b.op() == b.cell_anchor {
                // asleep since an earlier pass of this call (see Sim::cell_sleepers): the apply
                // loop has woken it if a read of it changed, so it still reads what it read
                write_flags(b.flagp, b.fbitp, si, f | F_ANCHOR);
                continue;
            }
            if let (Some((kind, arg)), true) = (read, b.pass_rec && b.cell_cur.n == 0 && !b.cell_cur.bad && !b.cell_prev.bad && b.cell_prev.n > 0) {
                let prev = b.cell_prev;
                let c = *b.op();
                let first = prev.reads[0];
                let p = c - first.op;
                let at_first = vm_pos(&b) == prev.pos && b.program.as_ref().map_or(false, |vm| vm.frames.len() == b.pass_depth);
                if at_first && first.kind == kind && first.arg == arg && p > 0.0 && self.pass_reads_same(si, &prev) {
                    let lead = prev.reads[prev.n as usize - 1].op - first.op;
                    drop(b);
                    if persist {
                        // Sleeps to its first pass whose reads are not all in this call (op counts
                        // up to num): the apply loop wakes it if a read of it changes before then.
                        // Timers, which run between calls, come before every read it skips.
                        let target = num + 1.0 - lead;
                        if c < target {
                            let rc = ex.states[si].as_ref().unwrap().clone();
                            self.cell_sleepers.retain(|e| e.0 != si);
                            let anchor = c + p * ((target - c) / p).ceil();
                            rc.borrow_mut().cell_anchor = anchor;
                            self.cell_sleepers.push((si, rc, c, anchor));
                        }
                        waiting.push((si, p, -1.0, lead));
                    } else {
                        waiting.push((si, p, f64::NAN, lead));
                    }
                    continue;
                }
            }
            let deadline = match (&b.current_side_effect, b.wait_deadline) {
                (SE::GetTime, Some(d)) => d,
                _ => {
                    limit = limit.min((*b.op()));
                    // Nothing that decided this changes while the side effect is pending (the
                    // program, which sets the wait and pass markers, runs again only after it
                    // is applied): a get_time with no deadline, a num_items outside an item
                    // spin, or a pure read that is not at a steady pass's first read.
                    let fixed = match &b.current_side_effect {
                        SE::GetTime => true,
                        SE::NumItems(_) => !(b.spin_loop && b.spin_read.is_some() && matches!(b.spin_period, Some(p) if p > 0.0)),
                        _ => !b.pass_rec || b.cell_cur.n != 0 || b.cell_cur.bad || b.cell_prev.bad || b.cell_prev.n == 0,
                    };
                    if fixed {
                        write_flags(b.flagp, b.fbitp, si, f | F_LONLY);
                    }
                    continue;
                }
            };
            // the first pass of this drone that reads a time at or past its deadline
            let reads = |ops: f64| dur_seconds(self.current_time + dur_mul(self.op_duration, ops - base));
            let c = (*b.op());
            let p = b.wait_period;
            // The clock reads origin + op_duration * ops exactly (whole nanoseconds times whole op
            // counts), so that first pass stays the same while the deadline, the origin and the op
            // duration do: the passes before it at this drone's parity all read too early.
            let origin = self.current_time - dur_mul(self.op_duration, base);
            let key = (deadline.to_bits(), origin, self.op_duration);
            let wc = b.wait_cache;
            if (wc.0, wc.1, wc.2) == key && wc.4 == p && c <= wc.3 && ((wc.3 - c) / p).fract() == 0.0 {
                limit = limit.min(wc.3);
                drop(b);
                waiting.push((si, p, wc.3, 0.0));
                continue;
            }
            let estimate = (deadline * 1e9 - self.current_time as f64) / self.op_duration as f64 + base - c;
            let mut j = (estimate / p).ceil().max(0.0);
            if !j.is_finite() {
                limit = limit.min(c);
                continue;
            }
            while j > 0.0 && !(reads(c + p * (j - 1.0)) < deadline) {
                j -= 1.0;
            }
            while reads(c + p * j) < deadline {
                j += 1.0;
            }
            limit = limit.min(c + p * j);
            drop(b);
            ex.states[si].as_ref().unwrap().borrow_mut().wait_cache = (key.0, key.1, key.2, c + p * j, p);
            waiting.push((si, p, c + p * j, 0.0));
        }
        for (si, p, own, lead) in waiting.iter() {
            let target = if own.is_nan() {
                limit - lead
            } else if *own == -1.0 {
                num + 1.0 - lead
            } else if *own > num {
                *own
            } else {
                own.min(num - 1.0)
            };
            let mut b = ex.states[*si].as_ref().unwrap().borrow_mut();
            if (*b.op()) < target {
                let skip = p * ((target - (*b.op())) / p).ceil();
                (*b.op()) += skip;
                // a steady pass's last whole pass moves with it
                let n = b.cell_prev.n as usize;
                for r in b.cell_prev.reads[..n].iter_mut() {
                    r.op += skip;
                }
                // the skipped passes read the same count, the last of them one pass ago
                let c = (*b.op());
                if let Some((at, _)) = b.spin_read.as_mut() {
                    *at = c - p;
                }
            }
        }
        self.waiting_scratch = waiting;
        None
    }

    /// Execution.Execute
    fn execute(&mut self, target_run_time: i64) {
        let num = (self.execution.as_ref().unwrap().global_op_count
            + f64::min(199.0, target_run_time as f64 / self.op_duration as f64))
        .floor();
        self.clear_sleepers();
        loop {
            let global_op_count = match &self.execution {
                Some(ex) => ex.global_op_count,
                None => return,
            };
            {
                // Running a drone's program touches only its own state, never the drone list.
                let ex = self.execution.as_ref().unwrap();
                let n = ex.states.len();
                if n <= 64 {
                    // present, not waiting for a drone, no side effect pending, op count <= num
                    let b = &*ex.fbits;
                    let mut mask = (b[0] & !b[1] & !(b[2] | b[3])) & not_above(&ex.ops[..n], num);
                    while mask != 0 {
                        let i = mask.trailing_zeros() as usize;
                        mask &= mask - 1;
                        perform_execution_step(ex.states[i].as_ref().unwrap(), num);
                    }
                } else {
                    for i in 0..n {
                        if ex.flags[i] & (F_PRESENT | F_AWAIT | F_SE) == F_PRESENT && !(ex.ops[i] > num) {
                            perform_execution_step(ex.states[i].as_ref().unwrap(), num);
                        }
                    }
                }
            }
            let g = match self.skip_busy_waits(num, global_op_count) {
                Some(g) => g,
                None => self.min_op_count(num),
            };
            self.execution.as_mut().unwrap().global_op_count = g;

            let mut num2 = 0.0;
            // min(num, every running drone's op count): min_op_count just took that minimum
            // (or returned num when no drone is running)
            let num3 = num.min(g);
            self.add_ops_to_current_time(num3 - global_op_count);
            if !self.paused {
                {
                    let ex = self.execution.as_mut().unwrap();
                    let n = ex.states.len();
                    // PState::consume_ops for every drone (an empty slot keeps op == last, so adds 0).
                    // Op counts are whole numbers, so the sum is exact in any order: four lanes.
                    if let Some(pr) = self.prof.as_mut() {
                        if pr.pwd && self.items[item_id("power")] > 0.0 {
                            let div = 200.0 * self.tweak.action_scale() * 30.0;
                            for i in 0..n {
                                let d = ex.ops[i] - ex.lasts[i];
                                if d > 0.0 {
                                    pr.pw_pend_add(i, d / div);
                                }
                            }
                        }
                    }
                    num2 += consume_all(&ex.ops[..n], &mut ex.lasts[..n]);
                }
                let mut due_mask = 0u64;
                let masked = {
                    let ex = self.execution.as_ref().unwrap();
                    let n = ex.states.len();
                    if n <= 64 {
                        let g = ex.global_op_count;
                        // present, not waiting for a drone, a side effect pending, op count <= g
                        let b = &*ex.fbits;
                        let ready = b[0] & !b[1] & (b[2] | b[3]);
                        due_mask = ready & not_above(&ex.ops[..n], g);
                        true
                    } else {
                        false
                    }
                };
                let mut num6 = 0;
                loop {
                    let ex = match &self.execution {
                        Some(ex) => ex,
                        None => return,
                    };
                    if masked {
                        if due_mask == 0 || ex.global_op_count > num {
                            break;
                        }
                        num6 = due_mask.trailing_zeros() as usize;
                        due_mask &= due_mask - 1;
                    } else if num6 >= ex.states.len() || ex.global_op_count > num {
                        break;
                    }
                    let due = masked || {
                        let f = ex.flags[num6];
                        f & (F_PRESENT | F_AWAIT) == F_PRESENT && f & F_SE != 0 && !(ex.ops[num6] > ex.global_op_count)
                    };
                    if due {
                        // a due mask built before this pass can name a drone that ended mid-pass
                        // (states collapse to the main drone): skip it instead of indexing past the end
                        let s = match ex.states.get(num6) {
                            Some(Some(s)) => s.clone(),
                            _ => continue,
                        };
                        let changes_cells = !self.cell_sleepers.is_empty() && self.se_may_change_cells(num6, &s);
                        if self.prof.is_some() {
                            self.prof_before(num6, &s);
                        }
                        let applied = self.apply_side_effect(num6);
                        if self.prof.is_some() {
                            self.prof_after(num6, &s, applied.is_ok());
                        }
                        if let Err(e) = applied {
                            {
                                let mut b = s.borrow_mut();
                                b.current_execute_exception = Some(e);
                                b.set_se(SE::Error);
                            }
                            let _ = self.apply_side_effect(num6);
                        }
                        if self.execution.is_none() {
                            // the last drone ended: the op counts consume_ops reads are freed
                            self.used_power += num2 / (200.0 * self.tweak.action_scale()) / 30.0;
                            return;
                        }
                        let mut b = s.borrow_mut();
                        num2 += b.consume_ops();
                        b.set_se(SE::None);
                        drop(b);
                        if !self.sleepers.is_empty() && self.execution.is_some() {
                            let g = self.execution.as_ref().unwrap().global_op_count;
                            let mut extra = 0u64;
                            self.wake_sleepers(g, num6, &mut extra);
                            if masked {
                                due_mask |= extra;
                            }
                        }
                        if changes_cells && !self.cell_sleepers.is_empty() && self.execution.is_some() {
                            let g = self.execution.as_ref().unwrap().global_op_count;
                            let mut extra = 0u64;
                            self.wake_cell_sleepers(g, num6, &mut extra);
                            due_mask |= extra;
                        }
                    }
                    num6 += 1;
                }
                self.used_power += num2 / (200.0 * self.tweak.action_scale()) / 30.0;
            }
            if self.execution.is_none() {
                return;
            }
            let g = self.min_op_count(num);
            let ex = self.execution.as_mut().unwrap();
            ex.global_op_count = g;
            ex.next_execution_time = self.current_time + dur_mul(self.op_duration, g - num3);
            self.add_ops_to_current_time(g.min(num) - num3);
            if g > num || self.paused {
                break;
            }
        }
    }

    fn state(&self, drone_id: usize) -> StRef {
        self.execution.as_ref().unwrap().states[drone_id].clone().unwrap()
    }

    /// whether drone `di`'s pending side effect could change what is on a cell: anything but a
    /// read, or a move with the dinosaur hat (whose tail moves along)
    fn se_may_change_cells(&self, di: usize, st: &StRef) -> bool {
        match &st.borrow().current_side_effect {
            SE::CanHarvest
            | SE::GetEntityType(_)
            | SE::GetGroundType(_)
            | SE::GetPosX
            | SE::GetPosY
            | SE::GetPosZ
            | SE::GetWorldSize
            | SE::NumItems(_)
            | SE::GetTime
            | SE::Measure(_)
            | SE::GetWater
            | SE::CanMove(_)
            | SE::NumUnlocked(_)
            | SE::NumDrones
            | SE::MaxDrones
            | SE::HasFinished(_) => false,
            SE::Move(_) => matches!(self.drones.get(di), Some(Some(d)) if d.hat.dino.is_some()),
            _ => true,
        }
    }

    /// What a pure read (pure_read_code) by drone `drone_id` gives now: the value its side
    /// effect returns, as apply_side_effect computes it.
    fn read_now(&self, drone_id: usize, kind: u8, arg: u8) -> V {
        let dir = if arg == 255 { None } else { Some(arg) };
        match kind {
            0 => V::Bool(match self.entity_under_drone(drone_id) {
                Some(e) => self.harvestable(&e),
                None => false,
            }),
            1 => {
                let (x, y) = self.target_pos(drone_id, dir);
                match &self.cells[self.idx(x, y)].entity {
                    Some(e) => V::Const(NS_ENTITIES, e.borrow().so.name),
                    None => V::None,
                }
            }
            2 => {
                let (x, y) = self.target_pos(drone_id, dir);
                V::Const(NS_GROUNDS, self.cells[self.idx(x, y)].ground)
            }
            3 => V::Num(self.dpos(drone_id).0 as f64),
            4 => V::Num(self.dpos(drone_id).1 as f64),
            5 => V::Num(self.wy as f64),
            6 => {
                if dir.is_some() && std::env::var_os("DINO_PEEK").is_some() {
                    if let Some(Some(d)) = self.drones.get(drone_id) {
                        if let Some(t) = d.hat.dino.as_ref().and_then(|h| h.target.as_ref()) {
                            let t = t.borrow();
                            return tuple2(t.apple_next_pos.0 as f64, t.apple_next_pos.1 as f64);
                        }
                    }
                }
                let (x, y) = self.target_pos(drone_id, dir);
                let v = match self.entity_at(x, y) {
                    Some(e) => self.entity_measure(&e),
                    None => None,
                };
                v.unwrap_or(V::None)
            }
            7 => V::Bool(self.drone_can_move(drone_id, arg)),
            _ => {
                let (x, y) = self.dpos(drone_id);
                V::Num(self.cells[self.idx(x, y)].water_volume)
            }
        }
    }

    /// whether every read of a loop pass would read now what it read then
    fn pass_reads_same(&self, drone_id: usize, pass: &CellPass) -> bool {
        pass.reads[..pass.n as usize].iter().all(|r| encode_read(&self.read_now(drone_id, r.kind, r.arg)) == Some(r.val))
    }

    fn ho_event(&mut self, di: usize, st: &StRef, code: String) {
        let (x, y) = self.dpos(di);
        let idx = self.idx(x, y);
        let water = self.cells[idx].water_volume;
        let (crop, ripe) = match &self.cells[idx].entity {
            Some(e) => {
                let b = e.borrow();
                (if b.planted_by == usize::MAX && b.so.name != "grass" { "wild" } else { b.so.name }, b.is_grown)
            }
            None => ("none", false),
        };
        let t = dur_seconds(self.current_time);
        let ws = self.wx;
        let a = self.audit.as_mut().unwrap();
        let rt = a.routine_fn(st);
        let un = a.boundaries.last().map(|b| format!("{}{}", b.unlock, b.level)).unwrap_or("start".into());
        let lab = format!("{}@{}", rt, un);
        let c = a.ho_cells.entry((x, y)).or_insert((String::new(), None));
        let mut emit = None;
        if c.0 != lab {
            emit = c.1.take();
            c.1 = Some((c.0.clone(), lab.clone(), crop, ripe, water, code.clone(), t, di));
            c.0 = lab;
        } else if let Some(o) = &mut c.1 {
            o.5.push('>');
            o.5 += &code;
        }
        let close = match &c.1 { Some(o) => code.starts_with('P') || o.5.matches('>').count() >= 3, None => false };
        let mut emit2 = None;
        if close { emit2 = c.1.take(); }
        for o in [emit, emit2].into_iter().flatten() {
            eprintln!("HO\t{:.3}\t{}\t{}\t{}\t{},{}\t{}\t{}\t{}\t{:.2}\t{}", o.6, o.7, ws, o.0, x, y, o.1, o.2, o.3 as u8, o.4, o.5);
        }
    }

    /// Execution.ApplySideEffect
    /// ACT_COST idiom class of the action about to run (see ac_idiom_bit), from the state before it
    #[inline(never)]
    fn ac_idiom_of(&self, drone_id: usize, se: &SE) -> u8 {
        let e = self.entity_under_drone(drone_id);
        match se {
            SE::Harvest => match &e {
                Some(e) => {
                    let b = e.borrow();
                    if is_growable(b.class) && !b.is_grown {
                        if dur_seconds(self.current_time - b.grow_start) < 0.1 { 1 } else { 2 }
                    } else if is_growable(b.class) {
                        10
                    } else {
                        0
                    }
                }
                None => 0,
            },
            SE::Move(_) => {
                let d = match self.drones.get(drone_id) {
                    Some(Some(d)) => d,
                    _ => return 0,
                };
                if d.ac_mut || d.hat.dino.is_some() {
                    return 0;
                }
                match &e {
                    Some(e) => {
                        let b = e.borrow();
                        if is_growable(b.class) && b.so.name != "grass" {
                            if b.is_grown { 4 } else { 3 }
                        } else {
                            5
                        }
                    }
                    None => 5,
                }
            }
            SE::Till => 6,
            SE::UseItem(it, _) => {
                if *it == "water" { 7 } else if *it == "fertilizer" { 8 } else { 0 }
            }
            SE::Plant(_) => 9,
            _ => 0,
        }
    }

    fn apply_side_effect(&mut self, drone_id: usize) -> R<f64> {
        let st = self.state(drone_id);
        if self.audit.is_some() {
            let t = dur_seconds(self.current_time);
            let a = self.audit.as_mut().unwrap();
            a.t_now = t;
            if matches!(a.handoff_pending.get(drone_id), Some(Some(_))) {
                a.cur_leaf = a.leaf_fn(&st);
            }
        }
        // the reads (each as the match below would do it), noted for a recorded loop pass
        let read = pure_read_code(&st.borrow().current_side_effect);
        if let Some((kind, arg)) = read {
            if kind == 0 && drone_id == 0 && poll_ripe_hit(&st) {
                if let Some(e) = self.entity_under_drone(drone_id) {
                    let gr = { let b = e.borrow(); !b.is_grown && matches!(b.class, EC::Growable | EC::Bush | EC::Tree | EC::Sunflower) };
                    if gr {
                        self.stop_growing(&e);
                        self.grow(&e);
                    }
                }
            }
            let v = self.read_now(drone_id, kind, arg);
            let mut b = st.borrow_mut();
            if b.pass_rec {
                match encode_read(&v) {
                    Some(e) => {
                        let (c, pos) = (*b.op(), vm_pos(&b));
                        b.cell_cur.push(kind, arg, c, e, pos);
                    }
                    None => b.cell_cur.bad = true,
                }
            }
            b.module_state.return_value = v;
            *b.op() += OPERATION_OPS;
            return Ok(OPERATION_OPS);
        }
        let se = st.borrow().current_side_effect.clone();
        // EVT_TRACE=t0:t1 (game seconds): one stderr line per harvest / plant / use_item / swap /
        // unlock of any drone in that window: time, drone, cell, action, source line, cactus and
        // weird_substance stock before the action
        if let Some((t0, t1)) = evt_trace() {
            let t = dur_seconds(self.current_time);
            if t >= t0 && t <= t1 {
                let what = match &se {
                    SE::Harvest => Some("harvest".to_string()),
                    SE::Plant(n) => Some(format!("plant {}", n)),
                    SE::UseItem(n, k) => Some(format!("use {} x{}", n, k)),
                    SE::Swap(d) => Some(format!("swap {}", d)),
                    SE::Unlock(n) => Some(format!("unlock {}", n)),
                    _ => None,
                };
                if let Some(w) = what {
                    let (x, y) = self.drones.get(drone_id).and_then(|d| d.as_ref()).map(|d| (d.x, d.y)).unwrap_or((-1, -1));
                    let ln = { let b = st.borrow(); match unsafe { b.current_executing_node.as_ref() } { Some(n) => n.file.line_of(n.word_start), None => 0 } };
                    eprintln!("EVT {:.4} d{} ({},{}) {} L{} cactus={} weird={}", t, drone_id, x, y, w, ln, self.items[item_id("cactus")], self.items[item_id("weird_substance")]);
                }
            }
        }
        let tr_mv = tr_on() && matches!(se, SE::Move(_));
        let rf_k: usize = if rf_on() && drone_id == 0 {
            match &se {
                SE::Move(_) => 0,
                SE::Harvest => 1,
                SE::Plant(_) => 2,
                SE::Till => 3,
                SE::UseItem(it, _) => match *it { "water" => 4, "fertilizer" => 5, "weird_substance" => 6, _ => 7 },
                SE::Swap(_) => 8,
                _ => 9,
            }
        } else {
            usize::MAX
        };
        let lap_pre: Option<(u8, u8, f64, f64, (i32, i32))> = if lap_on() {
            let lpos = self.dpos(drone_id);
            let (pk, ck, rem, gt) = match &se {
                SE::Move(_) | SE::Harvest => {
                    let now = self.current_time;
                    match self.entity_under_drone(drone_id) {
                        Some(e) => {
                            let b = e.borrow();
                            if is_growable(b.class) || b.so.name == "grass" {
                                if b.is_grown {
                                    (1u8, 1u8, 0.0, dur_seconds(b.grown_time))
                                } else {
                                    let rem = if b.grow_timer.is_some() && b.grow_time > 0 {
                                        dur_seconds(b.grow_start + (b.grow_time as f64 * (1.0 - b.grown_percent)) as i64 - now).max(0.0)
                                    } else {
                                        1e9
                                    };
                                    (2u8, 0u8, rem, 0.0)
                                }
                            } else {
                                (0u8, 2u8, 0.0, 0.0)
                            }
                        }
                        None => (0u8, 2u8, 0.0, 0.0),
                    }
                }
                _ => (0u8, 2u8, 0.0, 0.0),
            };
            match &se {
                SE::Move(_) => Some((3, ck, rem, gt, lpos)),
                SE::Harvest => Some((if pk == 1 { 1 } else if pk == 2 { 2 } else { 0 }, 2, 0.0, gt, lpos)),
                SE::SpawnDrone(_) => None,
                _ => Some((0, 2, 0.0, 0.0, lpos)),
            }
        } else {
            None
        };
        let act_kind: u8 = if ac_on() || act_waste_on() {
            match &se {
                SE::Move(_) => 1,
                SE::Swap(_) => 2,
                SE::Plant(_) => 3,
                SE::Till => 4,
                SE::UseItem(_, _) => 5,
                SE::Harvest => 6,
                SE::SpawnDrone(_) => 7,
                _ => 0,
            }
        } else {
            0
        };
        let ac_idiom: u8 = if act_kind != 0 { self.ac_idiom_of(drone_id, &se) } else { 0 };
        if self.audit.is_some() && waste_diag_on() {
            let a = self.audit.as_mut().unwrap();
            a.kill_fn = a.leaf_fn(&st);
        }
        if self.audit.is_some() && ho_diag_on() {
            let code = match &se {
                SE::Harvest => Some("H".to_string()),
                SE::Plant(n) => Some(format!("P{}", n)),
                SE::Till => Some("T".to_string()),
                SE::UseItem(n, _) => Some(format!("U{}", n)),
                _ => None,
            };
            if let Some(code) = code {
                self.ho_event(drone_id, &st, code);
            }
        }
        let mut ops = 0.0;
        let mut flag = true;
        let mut ret: Option<V> = None;
        match se {
            SE::None => {}
            SE::Harvest => {
                if self.audit.is_some() {
                    // 2c: harvests of a ripe growable on dry soil (water < 0.02), and how many of
                    // them happened while water tanks sat in stock (water that could have sped regrowth)
                    let (x, y) = self.dpos(drone_id);
                    let info = match self.entity_at(x, y) {
                        Some(e) => {
                            let b = e.borrow();
                            if is_growable(b.class) && b.is_grown {
                                let grow_s = if b.aw_t > 0 && b.grown_time >= b.aw_t { dur_seconds(b.grown_time - b.aw_t) } else { 0.0 };
                                Some((b.so.name, dur_seconds(self.current_time - b.grown_time), b.aw_w as f64, b.aw_w0 as f64, b.aw_w1 as f64, grow_s))
                            } else { None }
                        }
                        None => None,
                    };
                    if let Some((cname, ripe_wait, aw_w, aw_w0, aw_w1, grow_s)) = info {
                        let w = self.cells[self.idx(x, y)].water_volume;
                        let tanks = self.items[item_id("water")];
                        let md = self.max_drones();
                        let ws = self.wx;
                        if let Some(a) = self.audit.as_mut() {
                            if water_diag_on() && aw_w > 0.0 && aw_w0 >= 0.0 {
                                let dt_saved = if grow_s > 0.0 { grow_s * ((1.0 + 4.0 * aw_w1) / (1.0 + 4.0 * aw_w0) - 1.0).max(0.0) } else { 0.0 };
                                let z = a.wd_zero.entry((md, ws, cname)).or_insert([0.0; 6]);
                                z[0] += 1.0;
                                z[1] += aw_w;
                                if ripe_wait >= dt_saved {
                                    z[2] += aw_w;
                                }
                                let frac = if dt_saved > 1e-6 { (ripe_wait / dt_saved).min(1.0) } else { 1.0 };
                                z[3] += aw_w * frac;
                                z[4] += ripe_wait;
                                z[5] += dt_saved;
                            }
                            let r = a.ripe_waits.entry((md, ws, cname)).or_insert([0.0; 4]);
                            r[0] += 1.0;
                            r[1] += ripe_wait;
                            if ripe_wait < 0.05 {
                                r[2] += 1.0;
                            }
                            if ripe_wait >= 1.0 {
                                r[3] += 1.0;
                            }
                            let e = a.dry_harvests.entry((md, ws, cname)).or_insert([0.0; 4]);
                            e[0] += 1.0;
                            if w < 0.02 {
                                e[1] += 1.0;
                                if tanks >= 1.0 {
                                    e[2] += 1.0;
                                    e[3] += tanks;
                                }
                            }
                        }
                    }
                }
                let mut aw_ctx: Option<String> = None;
                let aw_kind = if act_waste_on() {
                    let (x, y) = self.dpos(drone_id);
                    match self.entity_at(x, y) {
                        None => Some("fail_harvest"),
                        Some(e) => {
                            let b = e.borrow();
                            if is_growable(b.class) && !b.is_grown {
                                let age = dur_seconds(self.current_time - b.grow_start);
                                if act_waste_ph_on() {
                                    let live = self.drones.iter().filter(|d| d.is_some()).count();
                                    let fr = b.grown_percent + if b.grow_time > 0 { (self.current_time - b.grow_start) as f64 / b.grow_time as f64 } else { 0.0 };
                                    let bin = if age < 0.1 { "-" } else if fr < 0.25 { "<25" } else if fr < 0.5 { "<50" } else if fr < 0.75 { "<75" } else if fr < 0.9 { "<90" } else { ">=90" };
                                    aw_ctx = Some(format!("{:<14} {:>2}d {:>2}w {:<9} {}", self.last_unlock, live, self.wy, b.so.name, bin));
                                }
                                Some(if age < 0.1 { "reroll_harvest" } else { "zero_harvest" })
                            } else {
                                None
                            }
                        }
                    }
                } else {
                    None
                };
                let r = self.drone_harvest(drone_id);
                ret = Some(V::Bool(r));
                ops = if r { ACTION_OPS } else { OPERATION_OPS };
                if let Some(k) = aw_kind {
                    act_waste_record(&st, drone_id == 0, k, ops);
                    if let Some(c) = aw_ctx {
                        act_waste_ph_record(&st, drone_id == 0, k, c, ops);
                    }
                }
            }
            SE::CanHarvest => {
                let mut r = match self.entity_under_drone(drone_id) {
                    Some(e) => self.harvestable(&e),
                    None => false,
                };
                if !r && drone_id == 0 && poll_ripe_hit(&st) {
                    if let Some(e) = self.entity_under_drone(drone_id) {
                        let gr = { let b = e.borrow(); matches!(b.class, EC::Growable | EC::Bush | EC::Tree | EC::Sunflower) };
                        if gr {
                            self.stop_growing(&e);
                            self.grow(&e);
                            r = self.harvestable(&e);
                        }
                    }
                }
                ret = Some(V::Bool(r));
                ops = OPERATION_OPS;
            }
            SE::Swap(dir) => {
                let (x, y) = self.dpos(drone_id);
                let aw_eq = if act_waste_on() {
                    let (x2, y2) = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
                    if self.in_bounds(x2, y2) {
                        match (self.entity_at(x, y), self.entity_at(x2, y2)) {
                            (Some(e1), Some(e2)) => {
                                let (b1, b2) = (e1.borrow(), e2.borrow());
                                b1.class == EC::Cactus && b2.class == EC::Cactus && b1.number == b2.number
                            }
                            _ => false,
                        }
                    } else {
                        false
                    }
                } else {
                    false
                };
                let r = self.swap(x, y, dir);
                if r {
                    if self.cact_prof.is_some() {
                        let t = dur_seconds(self.current_time);
                        let dt_act = ACTION_OPS * self.tweak.action_scale() * dur_seconds(self.op_duration);
                        self.cact_prof.as_mut().unwrap().note_act(drone_id, t, t + dt_act, 2, x, y);
                    }
                    let wx = self.wx;
                    if let Some(a) = &mut self.audit {
                        a.cactus_swaps += 1;
                        a.cactus_by_size.entry(wx).or_default().1 += 1;
                        a.mark_acted(drone_id);
                    }
                } else {
                    let (x2, y2) = (x + DIRS[dir as usize].0, y + DIRS[dir as usize].1);
                    self.sh.warn(if !self.in_bounds(x2, y2) { "warning_failed_swap_wrap".into() } else { "warning_failed_swap_unswappable".into() });
                }
                ret = Some(V::Bool(r));
                ops = if r { ACTION_OPS } else { OPERATION_OPS };
                if act_waste_on() {
                    if !r {
                        act_waste_record(&st, drone_id == 0, "fail_swap", ops);
                    } else if aw_eq {
                        act_waste_record(&st, drone_id == 0, "eq_swap", ops);
                    }
                }
            }
            SE::Plant(name) => {
                let r = entity_so(name).can_be_planted && self.drone_plant(drone_id, name)?;
                ret = Some(V::Bool(r));
                ops = if r { ACTION_OPS } else { OPERATION_OPS };
                if !r && act_waste_on() {
                    act_waste_record(&st, drone_id == 0, "fail_plant", ops);
                }
            }
            SE::Move(dir) => {
                let (r, o) = self.drone_move(drone_id, dir);
                if r && self.cact_prof.is_some() {
                    let t = dur_seconds(self.current_time);
                    let dt_act = o * self.tweak.action_scale() * dur_seconds(self.op_duration);
                    let (mx, my) = self.dpos(drone_id);
                    self.cact_prof.as_mut().unwrap().note_act(drone_id, t, t + dt_act, 0, mx, my);
                }
                ret = Some(V::Bool(r));
                ops = o;
                if !r && act_waste_on() {
                    act_waste_record(&st, drone_id == 0, "fail_move", ops);
                }
            }
            SE::CanMove(dir) => {
                let cm = self.drone_can_move(drone_id, dir);
                if cm && orc_mode() > 0 {
                    let (x, y) = self.dpos(drone_id);
                    self.orc_note(x, y, dir);
                }
                ret = Some(V::Bool(cm));
                ops = OPERATION_OPS;
            }
            SE::Till => {
                self.drone_till(drone_id);
                if route_trace_on() && drone_id == 0 {
                    let (tx, ty) = self.dpos(drone_id);
                    eprintln!("RT {:.3} T ({},{}) |{}", dur_seconds(self.current_time), tx, ty, self.rt_stock());
                }
                if self.cact_prof.is_some() {
                    let t = dur_seconds(self.current_time);
                    let dt_act = ACTION_OPS * self.tweak.action_scale() * dur_seconds(self.op_duration);
                    let (mx, my) = self.dpos(drone_id);
                    self.cact_prof.as_mut().unwrap().note_act(drone_id, t, t + dt_act, 5, mx, my);
                }
                ret = Some(V::None);
                ops = ACTION_OPS;
            }
            SE::GetPosX => {
                ret = Some(V::Num(self.dpos(drone_id).0 as f64));
                ops = OPERATION_OPS;
            }
            SE::GetPosY => {
                ret = Some(V::Num(self.dpos(drone_id).1 as f64));
                ops = OPERATION_OPS;
            }
            SE::GetPosZ => {
                ret = Some(V::Num(0.0));
                ops = OPERATION_OPS;
            }
            SE::GetWorldSize => {
                ret = Some(V::Num(self.wy as f64));
                ops = OPERATION_OPS;
            }
            SE::GetEntityType(dir) => {
                let (x, y) = self.target_pos(drone_id, dir);
                ret = Some(match self.entity_at(x, y) {
                    Some(e) => V::Const(NS_ENTITIES, e.borrow().so.name),
                    None => V::None,
                });
                ops = OPERATION_OPS;
            }
            SE::GetGroundType(dir) => {
                let (x, y) = self.target_pos(drone_id, dir);
                ret = Some(V::Const(NS_GROUNDS, self.cells[self.idx(x, y)].ground));
                ops = OPERATION_OPS;
            }
            SE::UseItem(item, num3) => {
                let id = item_id(item);
                let free_w = (item == "water" && self.tweak.free_water) || (item == "fertilizer" && self.tweak.free_fert);
                if !free_w && self.items[id] < num3 as f64 {
                    self.sh.warn(format!("warning_no_item_to_use [Items.{}]", to_upper_snake(item)));
                    ret = Some(V::Bool(false));
                    ops = OPERATION_OPS;
                    if act_waste_on() {
                        act_waste_record(&st, drone_id == 0, "fail_use_stock", ops);
                    }
                } else {
                    let mut flag4 = false;
                    let mut use_action_ticks = false;
                    let (x, y) = self.dpos(drone_id);
                    let entity = self.entity_at(x, y);
                    let mut aw_u: Option<&'static str> = None;
                    match item {
                        "water" => {
                            let w = self.cells[self.idx(x, y)].water_volume;
                            if route_trace_on() && drone_id == 0 {
                                eprintln!("RT {:.3} W ({},{}) {} w={:.2} |{}", dur_seconds(self.current_time), x, y, num3, w, self.rt_stock());
                            }
                            if act_waste_on() {
                                if w + 0.25 * num3 as f64 > 1.0 + 1e-9 {
                                    aw_u = Some("water_over");
                                } else if let Some(e) = &entity {
                                    let b = e.borrow();
                                    if is_growable(b.class) && b.is_grown {
                                        aw_u = Some("water_ripe");
                                    }
                                } else {
                                    aw_u = Some("water_empty");
                                }
                            }
                            if self.audit.is_some() {
                                let cname: &'static str = match &entity {
                                    Some(e) => e.borrow().so.name,
                                    None => "empty",
                                };
                                let md = self.max_drones();
                                let ws = self.wx;
                                if let Some(a) = self.audit.as_mut() {
                                    let entry = a.water_pours.entry((md, ws, cname)).or_insert([0.0; 7]);
                                    entry[0] += num3 as f64;
                                    let b = if w < 0.02 { 1 } else if w < 0.25 { 2 } else if w < 0.50 { 3 } else if w < 0.75 { 4 } else { 5 };
                                    entry[b] += num3 as f64;
                                    let over = (w + 0.25 * num3 as f64 - 1.0).max(0.0) / 0.25;
                                    entry[6] += over;
                                    *a.pour_since.entry(cname).or_insert(0.0) += num3 as f64;
                                }
                                if let Some(e) = &entity {
                                    let mut b = e.borrow_mut();
                                    if b.aw_w0 < 0.0 {
                                        b.aw_w0 = w as f32;
                                    }
                                    b.aw_w += num3 as f32;
                                    b.aw_w1 = (w + 0.25 * num3 as f64).min(1.0) as f32;
                                    b.aw_p = b.aw_p.saturating_add(1);
                                }
                            }
                            self.set_water_volume(x, y, w + 0.25 * num3 as f64);
                            flag4 = true;
                            use_action_ticks = true;
                        }
                        "fertilizer" => {
                            if let Some(e) = &entity {
                                let (ok, grown) = {
                                    let b = e.borrow();
                                    (is_growable(b.class) && b.so.can_be_weird, b.is_grown)
                                };
                                if ok {
                                    if act_waste_on() && grown {
                                        aw_u = Some("fert_ripe");
                                    }
                                    self.fertilize(e, num3);
                                    flag4 = true;
                                }
                            }
                            use_action_ticks = flag4;
                        }
                        "weird_substance" => {
                            if let Some(e) = &entity {
                                let (class, can_be_weird) = {
                                    let b = e.borrow();
                                    (b.class, b.so.can_be_weird)
                                };
                                let mazes = self.is_unlocked("mazes");
                                if class == EC::Bush && mazes {
                                    let num4 = 1 << (self.num_unlocked("mazes") - 1);
                                    if num3 % num4 != 0 {
                                        self.sh.warn("warning_weird_substance_not_divisible".into());
                                    }
                                    let num5 = num3 / num4;
                                    if num5 < 1 {
                                        self.toggle_weird(e);
                                    } else {
                                        self.kill_cause("maze");
                                        self.generate_hedge_maze(e, num5);
                                        self.kill_cause("");
                                        flag4 = true;
                                        use_action_ticks = true;
                                    }
                                } else if class == EC::Treasure && mazes {
                                    let num6 = num3 / (1 << (self.num_unlocked("mazes") - 1));
                                    if num6 >= 1 {
                                        let (r, u) = self.reposition_treasure(e, num6);
                                        if r && self.audit.is_some() {
                                            self.audit_maze_find(drone_id);
                                        }
                                        flag4 = r;
                                        use_action_ticks = u;
                                    }
                                } else if is_growable(class) && can_be_weird {
                                    self.toggle_weird(e);
                                    flag4 = true;
                                    use_action_ticks = true;
                                }
                            }
                        }
                        "dynamite" => return Err("use_item(Items.Dynamite) belongs to the mining DLC, which is not ported".into()),
                        _ => {}
                    }
                    ret = Some(V::Bool(flag4));
                    if flag4 {
                        if self.cact_prof.is_some() && use_action_ticks {
                            let kind = if item == "water" {
                                Some(if num3 == 1 && cactus_lb_diag_level() > 0 { 7u8 } else { 3u8 })
                            } else if item == "weird_substance" {
                                Some(4u8)
                            } else if item == "fertilizer" && cactus_lb_diag_level() > 0 {
                                Some(6u8)
                            } else {
                                None
                            };
                            if let Some(k) = kind {
                                let t = dur_seconds(self.current_time);
                                let dt_act = ACTION_OPS * self.tweak.action_scale() * dur_seconds(self.op_duration);
                                self.cact_prof.as_mut().unwrap().note_act(drone_id, t, t + dt_act, k, x, y);
                            }
                        }
                        if !free_w {
                            self.items[id] -= num3 as f64;
                        }
                        if let Some(a) = &mut self.audit {
                            if !free_w {
                                a.seed_use_spent[id] += num3 as f64;
                                if a.poly_time.is_none() {
                                    a.seed_use_spent_pre[id] += num3 as f64;
                                }
                            }
                            a.mark_acted(drone_id);
                        }
                    }
                    ops = if use_action_ticks { ACTION_OPS } else { OPERATION_OPS };
                    if act_waste_on() {
                        if !flag4 {
                            act_waste_record(&st, drone_id == 0, "fail_use", ops);
                        } else if let Some(k) = aw_u {
                            act_waste_record(&st, drone_id == 0, k, ops);
                        }
                    }
                }
            }
            SE::GetWater => {
                let (x, y) = self.dpos(drone_id);
                ret = Some(V::Num(self.cells[self.idx(x, y)].water_volume));
                ops = OPERATION_OPS;
            }
            SE::ChangeHat(hat) => {
                if !self.is_unlocked(hat) {
                    return Err(err("error_missing_x_unlock", &[format!("Hats.{}", to_upper_snake(hat))]));
                }
                self.drones[drone_id].as_mut().unwrap().flight_height = 1;
                ops = ACTION_OPS;
                st.borrow_mut().module_state.return_value = V::None;
                self.kill_cause("hat");
                let r = self.drone_change_hat(drone_id, create_hat(hat, false));
                self.kill_cause("");
                r?;
                ret = Some(V::None);
            }
            SE::NumItems(item) => {
                let v = self.items[item_id(item)];
                ret = Some(V::Num(v));
                ops = OPERATION_OPS;
                let mut b = st.borrow_mut();
                if b.spin_loop {
                    let c = (*b.op());
                    if let Some((prev, _)) = b.spin_read {
                        b.spin_period = Some(c - prev);
                    }
                    b.spin_read = Some((c, v));
                }
            }
            SE::GetCost(thing, level) => {
                let block = match &thing {
                    V::Const(NS_UNLOCKS, name) => {
                        let so = unlock_so(name).unwrap();
                        let n = match &level {
                            Some(l) => l.num().unwrap_or(-1.0) as i32,
                            None => -1,
                        };
                        self.get_unlock_cost(so, n)
                    }
                    V::Const(_, name) => {
                        let so = entity_so(name);
                        if so.yield_upgrade.is_empty() {
                            cost_block(so.cost, 1.0)
                        } else {
                            let num12 = (self.num_unlocked(so.yield_upgrade) - 1).max(0);
                            cost_block(so.cost, (1i32 << num12) as f64)
                        }
                    }
                    _ => empty_items(),
                };
                // BuiltinFunctions.ItemsToNewDict
                let mut d = DMap::new(false);
                for (i, n) in block.iter().enumerate() {
                    if *n > 0.0 {
                        let k = V::Const(NS_ITEMS, ITEM_NAMES[i]);
                        d.put(to_key(&k)?, k, V::Num(*n));
                    }
                }
                ret = Some(V::Dict(Rc::new(RefCell::new(d))));
                ops = OPERATION_OPS;
            }
            SE::Clear => {
                self.remove_spawned_drones();
                self.kill_cause("clear");
                self.clear_grid();
                self.kill_cause("");
                if let Some(Some(d)) = self.drones.get_mut(0) {
                    d.flight_height = 1;
                    d.x = 0;
                    d.y = 0;
                }
                let g = {
                    let ex = self.execution.as_mut().unwrap();
                    ex.main_state = Some(st.clone());
                    ex.states = vec![Some(st.clone())];
                    ex.global_op_count
                };
                let mut b = st.borrow_mut();
                b.drone_id = 0;
                if b.h().awaited_drone_id >= 0 {
                    b.set_awaited(-1);
                    (*b.op()) = g;
                }
                drop(b);
                ops = ACTION_OPS;
                ret = Some(V::None);
            }
            SE::GetCompanion => {
                ret = Some(match self.entity_under_drone(drone_id) {
                    Some(e) => {
                        if self.audit.is_some() {
                            e.borrow_mut().comp_queried = true;
                        }
                        let b = e.borrow();
                        if is_growable(b.class) && b.so.companion {
                            V::Tuple(Rc::new(vec![
                                V::Const(NS_ENTITIES, b.companion_type),
                                tuple2(b.companion_pos.0 as f64, b.companion_pos.1 as f64),
                            ]))
                        } else {
                            V::None
                        }
                    }
                    None => V::None,
                });
                ops = OPERATION_OPS;
            }
            SE::Unlock(name) => {
                self.kill_cause("expand");
                let r = self.unlock_or_upgrade(unlock_so(name).unwrap());
                self.kill_cause("");
                ret = Some(V::Bool(r));
                ops = if r { ACTION_OPS } else { OPERATION_OPS };
            }
            SE::NumUnlocked(thing) => {
                if let V::Const(_, name) = &thing {
                    ret = Some(V::Num(self.num_unlocked(name) as f64));
                }
                ops = OPERATION_OPS;
            }
            SE::Measure(dir) if dir.is_some() && std::env::var_os("DINO_PEEK").is_some()
                && matches!(self.drones[drone_id].as_ref(), Some(d) if d.hat.dino.as_ref().map_or(false, |h| h.target.is_some())) => {
                // diagnostic oracle (DINO_PEEK=1): measure(dir) on the dinosaur-hat drone returns the
                // current apple's next cell, as if read off the apple
                let d = self.drones[drone_id].as_ref().unwrap();
                let t = d.hat.dino.as_ref().unwrap().target.as_ref().unwrap().borrow();
                ret = Some(tuple2(t.apple_next_pos.0 as f64, t.apple_next_pos.1 as f64));
                ops = OPERATION_OPS;
            }
            SE::Measure(dir) if dir.is_some() && orc_mode() > 0
                && matches!(self.entity_under_drone(drone_id), Some(e) if is_hedge(e.borrow().class)) => {
                if orc_mode() == 3 {
                    let (x, y) = self.dpos(drone_id);
                    let n = self.wx;
                    let c = (x + y * n) as usize;
                    if c < self.orc_owner.len() && self.orc_owner[c] < 0 {
                        self.orc_owner[c] = drone_id as i64;
                    }
                    let (tx, ty) = self.target_pos(drone_id, dir);
                    let t = (tx + ty * n) as usize;
                    let o = if t < self.orc_owner.len() { self.orc_owner[t] } else { -1 };
                    ret = Some(V::Num(if o >= 0 && o != drone_id as i64 { 1.0 } else { 0.0 }));
                } else {
                    ret = Some(self.orc_query(drone_id));
                }
                ops = OPERATION_OPS;
            }
            SE::Measure(dir) => {
                let (x, y) = self.target_pos(drone_id, dir);
                let v = match self.entity_at(x, y) {
                    Some(e) => self.entity_measure(&e),
                    None => None,
                };
                ret = Some(v.unwrap_or(V::None));
                ops = OPERATION_OPS;
            }
            SE::SetExecutionSpeed(num) => {
                let m = self.max_speed_factor();
                if num.is_nan() || num > m || num < 0.1 {
                    self.change_execution_speed(m);
                } else {
                    self.change_execution_speed(num);
                }
                ret = Some(V::None);
                ops = ACTION_OPS;
            }
            SE::SetWorldSize(v) => {
                let num13 = v as i32;
                if num13 != self.wy && (num13 > 2 || self.size_limit > 0) {
                    for d in self.drones.iter_mut().flatten() {
                        d.flight_height = 1;
                        d.x = 0;
                        d.y = 0;
                    }
                    self.kill_cause("set_world_size");
                    self.set_size_limit(num13);
                    self.kill_cause("");
                }
                ret = Some(V::None);
                ops = ACTION_OPS;
            }
            SE::GetTime => {
                ret = Some(V::Num(dur_seconds(self.current_time)));
                ops = 0.0;
            }
            SE::SpawnDrone(obj) => {
                let num9 = self.execution.as_ref().unwrap().states.iter().flatten().count() as i32;
                if num9 >= self.max_drones() {
                    ret = Some(V::None);
                    ops = OPERATION_OPS;
                } else {
                    let mut copies = Copies::new();
                    // (see spawn_reach)
                    copies.reach = Some(HashSet::default());
                    if let V::Func(f) = &obj[0] {
                        if let Some(t) = &f.syntax_tree {
                            copies.scanned.insert(Rc::as_ptr(t) as usize);
                            for &key in tree_names(t).iter() {
                                copies.reach.as_mut().unwrap().insert(key);
                            }
                        }
                    }
                    let py_function = match deep_copy(&obj[0], &mut copies) {
                        V::Func(f) => f,
                        _ => return Err("error_spawn_drone_builtin".into()),
                    };
                    let num11 = self.add_drone(drone_id)?;
                    let function_node = py_function.syntax_tree.clone().unwrap();
                    if let Some(a) = self.audit.as_mut() {
                        let job = match &function_node.kind {
                            NK::Function { name, .. } => name.to_string(),
                            _ => "?".to_string(),
                        };
                        if a.handoff_pending.len() <= num11 {
                            a.handoff_pending.resize(num11 + 1, None);
                        }
                        let t = a.t_now;
                        a.handoff_pending[num11] = Some((t, job));
                    }
                    let list2: Vec<V> = obj[1..].iter().map(|a| deep_copy(a, &mut copies)).collect();
                    spawn_reach(&mut copies);
                    let g = self.execution.as_ref().unwrap().global_op_count;
                    let fnode = function_node.clone();
                    let new_state =
                        self.add_program_state(num11, Vm::spawned(&fnode, list2), g + (ACTION_OPS * self.tweak.action_scale()).round());
                    let vars = match &function_node.kind {
                        NK::Function { vars, .. } => vars.clone(),
                        _ => Vec::new(),
                    };
                    let scope = new_scope(Some(function_node.clone()), py_function.parent_scope.clone(), &vars);
                    let handle = Rc::new(DroneHandle {
                        id: num11 as i32,
                        generation: self.drone_generation,
                        return_value: RefCell::new(None),
                    });
                    {
                        let mut b = new_state.borrow_mut();
                        b.module_state.call_stack.push(scope);
                        b.drone_handle = Some(handle.clone());
                        b.current_executing_node = st.borrow().current_executing_node;
                        b.spawn_scopes = copies.scopes.values().cloned().collect();
                    }
                    ret = Some(V::Handle(handle));
                    ops = ACTION_OPS;
                }
            }
            SE::NumDrones => {
                ret = Some(V::Num(self.execution.as_ref().unwrap().states.iter().flatten().count() as f64));
                ops = OPERATION_OPS;
            }
            SE::MaxDrones => {
                ret = Some(V::Num(self.max_drones() as f64));
                ops = OPERATION_OPS;
            }
            SE::Await(handle) => {
                let done = handle.return_value.borrow().clone();
                match done {
                    Some(v) => {
                        ret = Some(deep_copy(&v, &mut Copies::new()));
                        ops = OPERATION_OPS;
                    }
                    None => {
                        st.borrow_mut().set_awaited(handle.id);
                        ops = OPERATION_OPS;
                    }
                }
            }
            SE::HasFinished(handle) => {
                ret = Some(V::Bool(handle.return_value.borrow().is_some()));
                ops = OPERATION_OPS;
            }
            SE::Terminated => {
                let value = st.borrow().module_state.return_value.clone();
                let g = self.execution.as_ref().unwrap().global_op_count;
                let states = self.execution.as_ref().unwrap().states.clone();
                for other in states.iter().flatten() {
                    if other.borrow().h().awaited_drone_id == drone_id as i32 {
                        let copy = deep_copy(&value, &mut Copies::new());
                        let mut b = other.borrow_mut();
                        b.set_awaited(-1);
                        (*b.op()) = g;
                        b.module_state.return_value = copy;
                    }
                }
                if let Some(h) = &st.borrow().drone_handle {
                    *h.return_value.borrow_mut() = Some(value.clone());
                }
                release_spawn_scopes(&st, &value);
                let all_done = {
                    let ex = self.execution.as_mut().unwrap();
                    if matches!(&ex.main_state, Some(m) if Rc::ptr_eq(m, &st)) {
                        ex.main_state = None;
                    }
                    ex.states[drone_id] = None;
                    let fbitp: *mut FBits = &mut *ex.fbits;
                    write_flags(&mut ex.flags[drone_id], fbitp, drone_id, 0);
                    ex.lasts[drone_id] = ex.ops[drone_id];
                    ex.states.iter().all(|s| s.is_none())
                };
                if all_done {
                    self.stop_program_execution();
                    // The execution (and the op counts `op()` points into) is gone: touching
                    // them below would write to freed memory.
                    return Ok(ops);
                } else {
                    self.remove_drone(drone_id);
                    let main = self.main_drone_id;
                    let ex = self.execution.as_mut().unwrap();
                    ex.main_state = ex.states.get(main).cloned().flatten();
                }
            }
            SE::Error => {
                let (msg, node) = {
                    let b = st.borrow();
                    let m = b.current_execute_exception.clone().unwrap_or_else(|| "Unexpected error".into());
                    (m, b.current_executing_node)
                };
                let place = match unsafe { node.as_ref() } {
                    Some(n) => format!("{}.py line {}", n.file.name, n.file.line_of(n.word_start)),
                    None => "?".into(),
                };
                self.error = Some(format!("{} (drone {}): {}", place, drone_id, msg));
                self.has_error = true;
                self.paused = true;
            }
            SE::DoAFlip | SE::PetThePiggy => {
                ret = Some(V::None);
                ops = (1.0 / dur_seconds(self.op_duration)).floor();
                flag = false;
            }
            SE::Print(s) => {
                self.sh.log(&s);
                ret = Some(V::None);
                ops = (1.0 / dur_seconds(self.op_duration)).floor();
                flag = false;
            }
            SE::NotPorted(name) => {
                return Err(format!("{}() is not ported (mining DLC, leaderboards and simulate are out of scope)", name));
            }
        }
        if flag && ops > OPERATION_OPS && self.tweak.compute != 1.0 {
            // --tweak compute=f: an action keeps its time while the clock runs 1/f times faster
            // (whole ticks: the scheduler counts in whole numbers)
            ops = (ops * self.tweak.action_scale()).round();
        }
        if tr_on() && flag && ops > OPERATION_OPS {
            let p = self.dpos(drone_id);
            let is_move = tr_mv;
            let line = {
                let b = st.borrow();
                if let Some(nd) = unsafe { b.current_executing_node.as_ref() } { nd.file.line_of(nd.word_start) as u32 } else { 0u32 }
            };
            let (cls, en) = if is_move {
                match self.entity_at(p.0, p.1) {
                    Some(e) => {
                        let h = self.harvestable(&e);
                        let b = e.borrow();
                        (if h { 1u8 } else if matches!(b.class, EC::Hedge | EC::Treasure | EC::Apple | EC::Dinosaur | EC::DeadPumpkin) { 2u8 } else { 0u8 }, b.so.name)
                    }
                    None => (2u8, "none"),
                }
            } else {
                (2u8, "")
            };
            tr_action(drone_id, is_move, line, p, ops * dur_seconds(self.op_duration), cls, en);
        }
        if rf_k != usize::MAX && flag && ops > OPERATION_OPS {
            let p = self.dpos(drone_id);
            rf_action(rf_k, p, ops * dur_seconds(self.op_duration));
        }
        if let Some((pk, ck, rem, gt, lpos)) = lap_pre {
            if flag && ops > OPERATION_OPS && self.drones.get(drone_id).map_or(false, |d| d.is_some()) {
                let live = self.drones.iter().filter(|d| d.is_some()).count();
                let key = (self.last_unlock.clone(), lap_routine(&st), drone_id == 0, live, self.wy);
                let t = dur_seconds(self.current_time);
                let ln = match unsafe { st.borrow().current_executing_node.as_ref() } { Some(nd) => nd.file.line_of(nd.word_start) as u32, None => 0 };
                lap_record(drone_id, key, ln, lpos, pk, ck, rem, gt, t, ops * dur_seconds(self.op_duration));
            }
        }
        let mut b = st.borrow_mut();
        if flag && ops <= OPERATION_OPS && cln_on() {
            // COMPUTE_LINES (and COMPUTE_FN): a 1-tick read on a matched line
            ops = cln_scaled(&mut *b, ops);
        } else if flag && ops <= OPERATION_OPS && b.cfn_scale != 1.0 {
            // COMPUTE_FN: a 1-tick read in the matched function
            ops = cfn_scaled(&mut *b, ops);
        } else if flag && ops > OPERATION_OPS && act_kind != 0 {
            if let Some(Some(d)) = self.drones.get_mut(drone_id) {
                d.ac_mut = act_kind != 1;
            }
            if act_waste_on() && (3..=5).contains(&ac_idiom) {
                drop(b);
                act_waste_record(&st, drone_id == 0, ["upass", "rpass", "tpass"][(ac_idiom - 3) as usize], ops);
                b = st.borrow_mut();
            }
            if ac_on() {
                ops = ac_scaled(&*b, act_kind, ac_idiom, ops);
            }
        }
        if let Some(v) = ret {
            b.module_state.return_value = v;
        }
        if flag {
            (*b.op()) += ops;
        } else {
            b.add_and_consume_ops(ops);
        }
        Ok(ops)
    }
}

// ---------------------------------------------------------------------------------------------
// What-ifs (--tweak, --whatif) and the profiler (--profile). Not in the game.
// ---------------------------------------------------------------------------------------------

/// --tweak: changes to the game's rules, to measure what an improvement would be worth before
/// working on it. Tweak::none() changes nothing (every factor is exactly 1).
#[derive(Clone, Debug)]
struct Tweak {
    /// every tick this many times faster (actions and interpreter alike)
    speed: f64,
    /// interpreter work (everything but actions) costs this many times its ticks: actions cost
    /// 200 * ascale ticks on a clock ascale times faster
    compute: f64,
    ascale: f64,
    /// plants take this many times as long to grow
    grow: f64,
    /// power use (per tick of every drone) times this; 0: power never runs out
    power: f64,
    /// whether yield_mul holds anything but 1
    yields: bool,
    /// every collected item multiplied by this, by item id
    yield_mul: Vec<f64>,
    /// the fraction of an item each yield_mul has given but not handed out yet
    yield_carry: Vec<f64>,
    /// whether cost_mul holds anything but 1
    costs: bool,
    /// every unlock's cost in each item multiplied by this (rounded up), by item id
    cost_mul: Vec<f64>,
    /// --until: a leaderboard run ends (and counts as met) when this unlock reaches this level
    until: Option<(&'static str, i32)>,
    /// --crn: common random numbers (see Sim::enable_crn); not the game's draws
    crn: bool,
    /// --tweak poly_comp=1 / pre_comp=1: ceiling check for companion hit rate
    poly_comp: bool,
    pre_comp: bool,
    /// --tweak water=1 / free_water=1 / water.<crop>=1 / water.pre=1 / water.post=1 / free_fert=1 / water_rate=F
    full_water: bool,
    free_water: bool,
    water_crop_mask: u8,
    water_pre: bool,
    water_post: bool,
    free_fert: bool,
    water_rate: f64,
}
impl Tweak {
    fn none() -> Tweak {
        Tweak { speed: 1.0, compute: 1.0, ascale: 1.0, grow: 1.0, power: 1.0, yields: false, yield_mul: vec![1.0; ITEM_NAMES.len()], yield_carry: vec![0.0; ITEM_NAMES.len()], costs: false, cost_mul: vec![1.0; ITEM_NAMES.len()], until: None, crn: false, poly_comp: false, pre_comp: false, full_water: false, free_water: false, water_crop_mask: 0, water_pre: false, water_post: false, free_fert: false, water_rate: 1.0 }
    }
    #[inline]
    fn action_scale(&self) -> f64 {
        self.ascale
    }
    fn set_compute(&mut self, f: f64) {
        self.compute = f;
        // ticks stay whole numbers: an action costs a whole number of ticks
        self.ascale = (200.0 / f).round() / 200.0;
    }
    fn parse(&mut self, s: &str) -> Result<(), String> {
        for part in s.split(',') {
            let (k, v) = part.split_once('=').ok_or_else(|| format!("--tweak needs name=factor, got {}", part))?;
            let f: f64 = v.parse().map_err(|_| format!("--tweak {}: {} is not a number", k, v))?;
            if !(f > 0.0 || (k == "power" && f == 0.0)) {
                return Err(format!("--tweak {}: the factor must be above 0", k));
            }
            match k {
                "speed" => self.speed *= f,
                "compute" => self.set_compute(self.compute * f),
                "grow" => self.grow *= f,
                "power" => self.power *= f,
                "poly_comp" => self.poly_comp = f > 0.0,
                "pre_comp" => self.pre_comp = f > 0.0,
                "water" => self.full_water = f > 0.0,
                "free_water" => self.free_water = f > 0.0,
                "free_fert" => self.free_fert = f > 0.0,
                "water_rate" => self.water_rate *= f,
                "water.grass" => if f > 0.0 { self.water_crop_mask |= 1 << 0; },
                "water.bush" => if f > 0.0 { self.water_crop_mask |= 1 << 1; },
                "water.tree" => if f > 0.0 { self.water_crop_mask |= 1 << 2; },
                "water.carrot" => if f > 0.0 { self.water_crop_mask |= 1 << 3; },
                "water.sunflower" => if f > 0.0 { self.water_crop_mask |= 1 << 4; },
                "water.pumpkin" => if f > 0.0 { self.water_crop_mask |= 1 << 5; },
                "water.cactus" => if f > 0.0 { self.water_crop_mask |= 1 << 6; },
                "water.mixed" => if f > 0.0 { self.water_crop_mask |= 0b1111; },
                "water.pre" => self.water_pre = f > 0.0,
                "water.post" => self.water_post = f > 0.0,
                _ => match (k.split_once('.'), k.split_once('.').and_then(|(_, n)| ITEM_NAMES.iter().position(|x| *x == n))) {
                    (Some(("yield", _)), Some(id)) => {
                        self.yield_mul[id] *= f;
                        self.yields = true;
                    }
                    (Some(("cost", _)), Some(id)) => {
                        self.cost_mul[id] *= f;
                        self.costs = true;
                    }
                    _ => return Err(format!("--tweak: unknown {} (one of speed, compute, grow, power, yield.<item>, cost.<item>)", k)),
                },
            }
        }
        Ok(())
    }
}

/// Where a drone's time goes, by kind. An action's own ticks go to its kind (a failed action, at
/// 1 tick, counts as a read); the ticks between one side effect and the next go to compute,
/// polling (ending in a read that repeats one made since the drone's last action, on the same
/// line with the same arguments: the passes of a waiting loop, skipped ones included) or
/// wait_for (between wait_for and the awaited drone's end).
const PCAT_NAMES: [&str; 13] = [
    "move", "harvest", "plant", "till", "swap", "use_item", "spawn_drone", "other actions", "reads", "compute", "polling",
    "wait_for", "print/flip",
];
const NPC: usize = 13;
const PC_READ: u8 = 8;
const PC_COMPUTE: u8 = 9;
const PC_POLL: u8 = 10;
const PC_WAIT: u8 = 11;

/// a side effect's category and whether it is a read
fn prof_cat(se: &SE) -> (u8, bool) {
    match se {
        SE::Move(_) => (0, false),
        SE::Harvest => (1, false),
        SE::Plant(_) => (2, false),
        SE::Till => (3, false),
        SE::Swap(_) => (4, false),
        SE::UseItem(..) => (5, false),
        SE::SpawnDrone(_) => (6, false),
        SE::Unlock(_) | SE::ChangeHat(_) | SE::SetExecutionSpeed(_) | SE::SetWorldSize(_) | SE::Clear => (7, false),
        SE::DoAFlip | SE::PetThePiggy | SE::Print(_) => (12, false),
        SE::Await(_) | SE::Terminated | SE::Error | SE::None | SE::NotPorted(_) => (PC_READ, false),
        _ => (PC_READ, true),
    }
}

struct DProf {
    /// op count at which the drone's last side effect was paid for
    prev_end: f64,
    /// the function the drone was spawned with (the main file for the main drone)
    root: u32,
    /// set by a wait_for that has to wait: the awaited drone's call stack
    waiting_on: Option<u32>,
    /// the reads made since the last action (their nodes and arguments)
    reads: Vec<(usize, u64)>,
    /// the call stack and line of its last side effect
    last: (u32, u32),
}

/// a side effect being applied: what prof_before saw
struct PPend {
    op: f64,
    stack: u32,
    line: u32,
    cat: u8,
    main: bool,
    tsec: f64,
    unlock: Option<(&'static str, i32, Items)>,
    terminated: bool,
    await_on: Option<i32>,
    poll: bool,
}

/// a read's arguments, as one number (see DProf::reads)
fn prof_read_args(se: &SE) -> u64 {
    let c = |v: &V| match v {
        V::Const(_, name) => name.as_ptr() as u64,
        _ => 1,
    };
    match se {
        SE::NumItems(name) => name.as_ptr() as u64,
        SE::GetEntityType(d) | SE::GetGroundType(d) | SE::Measure(d) => d.map_or(9, |d| d as u64),
        SE::CanMove(d) => *d as u64,
        SE::NumUnlocked(v) => c(v),
        SE::GetCost(v, _) => c(v),
        SE::HasFinished(h) => h.id as u64,
        _ => 0,
    }
}

/// one unlock bought (or the end of the script): the stretch of the run that led up to it
#[derive(Clone)]
struct SegInfo {
    label: String,
    t: f64,
    /// the item of the cost that was last to be on hand, and since when the whole cost was
    bottleneck: Option<String>,
    ready: f64,
    drones: i32,
    /// SLACK_DIAG: main-drone seconds in [ready, t] by its call stack's innermost two frames
    slack_fns: Vec<(String, f64)>,
}

struct Prof {
    fn_ids: FxMap<usize, u32>,
    fn_names: Vec<String>,
    line_ids: FxMap<usize, u32>,
    line_by_name: FxMap<(String, usize), u32>,
    line_names: Vec<(String, usize)>,
    stack_ids: FxMap<Vec<u32>, u32>,
    stacks: Vec<Vec<u32>>,
    scratch: Vec<u32>,
    drones: Vec<Option<DProf>>,
    /// game seconds by (segment, call stack, line, category, main drone)
    acc: FxMap<(u32, u32, u32, u8, bool), f64>,
    /// game seconds by (call stack, drone id) -> (active, poll+wait) for worker load balance
    per_drone: FxMap<(u32, usize), (f64, f64)>,
    /// the main drone's wait_for seconds, by the awaited drone's call stack
    wait_on: FxMap<u32, f64>,
    segs: Vec<SegInfo>,
    /// drone-seconds of capacity (drone limit x time), by segment
    seg_cap: Vec<f64>,
    cap_t: f64,
    /// --fork-at: the game time the profile starts (the fork)
    start: f64,
    cap_n: i32,
    /// seconds with sunflowers unlocked but no power in stock (every drone without the x2 power bonus, i.e. at its unpowered speed), by
    /// segment; and the time this was last brought up to date
    nopower: Vec<f64>,
    pw_t: f64,
    /// the inventory every 0.1 s (and at each unlock) since the last unlock
    inv: Vec<(f64, Items)>,
    pend: Option<PPend>,
    /// POWER_DIAG=1: power demand (ops / 6000) by (segment, call stack, category, main drone)
    pwd: bool,
    pw_pend: Vec<f64>,
    pw: FxMap<(u32, u32, u8, bool), f64>,
    /// POWER_DIAG: by segment (spent, gained, min stock, seconds with stock < 25, stock at end)
    pw_seg: FxMap<u32, (f64, f64, f64, f64, f64)>,
    pw_last_stock: f64,
    pw_last_t: f64,
    /// POWER_DIAG: the main drone's current stack, and demand by (segment, main stack, stack, category)
    pw_main: u32,
    pw_ph: FxMap<(u32, u32, u32, u8), f64>,
    /// POWER_DIAG: per drone, the idle (poll/wait) streak it is in: (start time, power, stack, line)
    pw_streak: Vec<Option<(f64, f64, u32, u32)>>,
    /// by (stack, line of the streak's last read): (streaks, seconds, power, streaks >= 2 s, their power, max s)
    pw_idle: FxMap<(u32, u32), (f64, f64, f64, f64, f64, f64)>,
    /// WASTE_DIAG: the main drone's poll/wait seconds in the first 5 s after each unlock ("U ...")
    /// or routine switch ("R a > b"): key -> [windows, poll s, wait s]
    wd_on: bool,
    idle5: FxMap<String, [f64; 3]>,
    idle5_at: FxMap<(String, String), f64>,
    /// open windows (start, key); the routine of the main drone's last action and its time; idle
    /// gaps since that action (start, end, wait?)
    wd_win: Vec<(f64, String)>,
    wd_rt: (u32, f64),
    wd_gaps: Vec<(f64, f64, bool)>,
    /// SLACK_DIAG: the main drone's booked time since the last unlock: (end time, stack, seconds)
    sl_on: bool,
    sl_tl: Vec<(f64, u32, f64)>,
}

/// what a profiled run hands back (plain data, so it can leave the run's thread)
struct ProfOut {
    total: f64,
    fn_names: Vec<String>,
    line_names: Vec<(String, usize)>,
    stacks: Vec<Vec<u32>>,
    acc: Vec<((u32, u32, u32, u8, bool), f64)>,
    per_drone: Vec<((u32, usize), (f64, f64))>,
    wait_on: Vec<(u32, f64)>,
    segs: Vec<SegInfo>,
    seg_cap: Vec<f64>,
    nopower: Vec<f64>,
    pw: Vec<((u32, u32, u8, bool), f64)>,
    pw_seg: Vec<(u32, (f64, f64, f64, f64, f64))>,
    pw_ph: Vec<((u32, u32, u32, u8), f64)>,
    pw_idle: Vec<((u32, u32), (f64, f64, f64, f64, f64, f64))>,
    idle5: Vec<(String, [f64; 3])>,
    idle5_at: Vec<((String, String), f64)>,
}

impl Prof {
    /// WASTE_DIAG: opens a 5 s window at t0, crediting the idle gaps already seen after t0
    fn wd_open(&mut self, t0: f64, key: String) {
        let e = self.idle5.entry(key.clone()).or_insert([0.0; 3]);
        e[0] += 1.0;
        for &(a, b, w) in &self.wd_gaps {
            let o = (b.min(t0 + 5.0) - a.max(t0)).max(0.0);
            e[if w { 2 } else { 1 }] += o;
        }
        self.wd_win.push((t0, key));
    }

    /// WASTE_DIAG: the main drone's gap [t - gap, t] of kind pw_cat, before a side effect of kind cat
    fn wd_track(&mut self, t: f64, gap: f64, pw_cat: u8, cat: u8, stack: u32, line: u32) {
        let t0 = t - gap;
        self.wd_win.retain(|w| w.0 + 5.0 > t0);
        if pw_cat == PC_POLL || pw_cat == PC_WAIT {
            let w = pw_cat == PC_WAIT;
            let at = {
                let fs = &self.stacks[stack as usize];
                format!("{}:{}", self.fn_names[*fs.last().unwrap() as usize], self.line_names[line as usize].1)
            };
            for (s, k) in &self.wd_win {
                let o = (t.min(s + 5.0) - t0.max(*s)).max(0.0);
                if o > 0.0 {
                    self.idle5.get_mut(k).unwrap()[if w { 2 } else { 1 }] += o;
                    *self.idle5_at.entry((k.clone(), at.clone())).or_insert(0.0) += o;
                }
            }
            self.wd_gaps.push((t0, t, w));
        }
        if cat < PC_READ && cat != 6 && cat != 7 {
            // an action: its routine is the first frame that is not plan plumbing
            const SKIP: [&str; 5] = ["run_plan", "farm", "mixed_round", "weird_round", "with_seeds"];
            let fs = &self.stacks[stack as usize];
            let r = fs.iter().skip(1).copied().find(|&f| !SKIP.contains(&self.fn_names[f as usize].as_str())).unwrap_or(0);
            let (r0, ta) = self.wd_rt;
            if r != r0 && r0 != u32::MAX {
                let key = format!("R {} > {}", self.fn_names[r0 as usize], self.fn_names[r as usize]);
                self.wd_open(ta, key);
            }
            self.wd_rt = (r, t);
            self.wd_gaps.clear();
        }
    }

    fn new(drones: i32) -> Prof {
        Prof {
            fn_ids: FxMap::default(),
            fn_names: vec!["?".into()],
            line_ids: FxMap::default(),
            line_by_name: FxMap::default(),
            line_names: vec![("?".into(), 0)],
            stack_ids: FxMap::default(),
            stacks: Vec::new(),
            scratch: Vec::new(),
            drones: Vec::new(),
            acc: FxMap::default(),
            per_drone: FxMap::default(),
            wait_on: FxMap::default(),
            segs: Vec::new(),
            seg_cap: vec![0.0],
            cap_t: 0.0,
            start: 0.0,
            cap_n: drones,
            nopower: vec![0.0],
            pw_t: 0.0,
            inv: Vec::new(),
            pend: None,
            pwd: std::env::var("POWER_DIAG").map_or(false, |v| !v.is_empty() && v != "0"),
            pw_pend: Vec::new(),
            pw: FxMap::default(),
            pw_seg: FxMap::default(),
            pw_last_stock: f64::NAN,
            pw_last_t: f64::NAN,
            pw_main: 0,
            pw_ph: FxMap::default(),
            pw_streak: Vec::new(),
            pw_idle: FxMap::default(),
            wd_on: waste_diag_on(),
            idle5: FxMap::default(),
            idle5_at: FxMap::default(),
            wd_win: Vec::new(),
            wd_rt: (u32::MAX, 0.0),
            wd_gaps: Vec::new(),
            sl_on: std::env::var("SLACK_DIAG").ok().as_deref() == Some("1"),
            sl_tl: Vec::new(),
        }
    }
    /// POWER_DIAG: books `ops` of drone `di` (power demand) to a stack and category
    #[inline]
    fn pw_add(&mut self, stack: u32, cat: u8, main: bool, pw: f64) {
        if pw > 0.0 {
            *self.pw.entry((self.segs.len() as u32, stack, cat, main)).or_insert(0.0) += pw;
            *self.pw_ph.entry((self.segs.len() as u32, self.pw_main, stack, cat)).or_insert(0.0) += pw;
        }
    }
    fn pw_pend_add(&mut self, di: usize, pw: f64) {
        if self.pw_pend.len() <= di {
            self.pw_pend.resize(di + 1, 0.0);
        }
        self.pw_pend[di] += pw;
    }
    /// the drone's call stack (outermost first) as an interned id
    fn stack_of(&mut self, b: &PState) -> u32 {
        let mut v = std::mem::take(&mut self.scratch);
        v.clear();
        if let Some(vm) = &b.program {
            for f in vm.frames.iter() {
                let key = Rc::as_ptr(&f.code) as usize;
                let id = match self.fn_ids.get(&key) {
                    Some(&id) => id,
                    None => {
                        let name = match f.code.root.upgrade() {
                            Some(n) => match &n.kind {
                                NK::Function { name, .. } => name.to_string(),
                                _ => match &f.kind {
                                    FrameKind::Module { module, .. } => format!("<import {}>", module.name),
                                    _ => format!("<{}.py>", n.file.name),
                                },
                            },
                            None => "?".to_string(),
                        };
                        let id = self.fn_names.len() as u32;
                        self.fn_names.push(name);
                        self.fn_ids.insert(key, id);
                        id
                    }
                };
                v.push(id);
            }
        }
        if v.is_empty() {
            v.push(0);
        }
        let id = match self.stack_ids.get(&v[..]) {
            Some(&id) => id,
            None => {
                let id = self.stacks.len() as u32;
                self.stacks.push(v.clone());
                self.stack_ids.insert(v.clone(), id);
                id
            }
        };
        self.scratch = v;
        id
    }
    fn line_of(&mut self, node: *const Node) -> u32 {
        let key = node as usize;
        if let Some(&id) = self.line_ids.get(&key) {
            return id;
        }
        let name = match unsafe { node.as_ref() } {
            Some(n) => (n.file.name.clone(), n.file.line_of(n.word_start)),
            None => ("?".to_string(), 0),
        };
        let id = match self.line_by_name.get(&name) {
            Some(&id) => id,
            None => {
                let id = self.line_names.len() as u32;
                self.line_names.push(name.clone());
                self.line_by_name.insert(name, id);
                id
            }
        };
        self.line_ids.insert(key, id);
        id
    }
    #[inline]
    fn add(&mut self, stack: u32, line: u32, cat: u8, main: bool, dt: f64) {
        if dt > 0.0 {
            *self.acc.entry((self.segs.len() as u32, stack, line, cat, main)).or_insert(0.0) += dt;
        }
    }
    #[inline]
    fn add_drone(&mut self, stack: u32, di: usize, cat: u8, dt: f64) {
        if dt > 0.0 {
            let e = self.per_drone.entry((stack, di)).or_insert((0.0, 0.0));
            if cat == PC_POLL || cat == PC_WAIT {
                e.1 += dt;
            } else {
                e.0 += dt;
            }
        }
    }
    /// books the time since pw_t as without power if `none`
    fn power_time(&mut self, t: f64, none: bool) {
        if t > self.pw_t {
            if none {
                let i = self.nopower.len() - 1;
                self.nopower[i] += t - self.pw_t;
            }
            self.pw_t = t;
        }
    }
    fn close_cap(&mut self, t: f64) {
        let i = self.seg_cap.len() - 1;
        self.seg_cap[i] += (t - self.cap_t).max(0.0) * self.cap_n as f64;
        self.cap_t = t;
    }
}

/// the cost item that was last to be on hand, and the time from which the whole cost was, given
/// the inventory samples since the previous unlock (at t_prev)
fn prof_bottleneck(inv: &[(f64, Items)], t_prev: f64, cost: &Items) -> (Option<usize>, f64) {
    let mut best: Option<usize> = None;
    let mut ready = t_prev;
    for i in 0..cost.len() {
        if cost[i] <= 0.0 {
            continue;
        }
        let mut r = t_prev;
        for s in inv.iter().rev() {
            if s.1[i] < cost[i] {
                break;
            }
            r = s.0;
        }
        let r = r.max(t_prev);
        if best.is_none() || r > ready {
            best = Some(i);
            ready = ready.max(r);
        }
    }
    (best, ready)
}

impl Sim {
    /// --profile: books the ticks drone `di` spent since its last side effect, before the
    /// scheduler applies the one it is at
    fn prof_before(&mut self, di: usize, st: &StRef) {
        let mut prof = self.prof.take().unwrap();
        let t = dur_seconds(self.current_time);
        let tsec = dur_seconds(self.op_duration);
        let main = di == self.main_drone_id;
        prof.power_time(t, self.num_unlocked("sunflowers") > 0 && self.items[item_id("power")] <= 0.0);
        let b = st.borrow();
        let (cat, is_read) = prof_cat(&b.current_side_effect);
        let mut stack = prof.stack_of(&b);
        let node = b.current_executing_node;
        let mut line = prof.line_of(node);
        let op = *b.op();
        if prof.drones.len() <= di {
            prof.drones.resize_with(di + 1, || None);
        }
        if prof.drones[di].is_none() {
            let root = prof.stacks[stack as usize][0];
            prof.drones[di] = Some(DProf { prev_end: b.start_op_count, root, waiting_on: None, reads: Vec::new(), last: (stack, line) });
        }
        // an ended program has no frames left: its last stretch belongs where it last was
        if prof.stacks[stack as usize] == [0] {
            (stack, line) = prof.drones[di].as_ref().unwrap().last;
        }
        let pwd_div = 200.0 * self.tweak.action_scale() * 30.0;
        let pw_gap = if prof.pwd {
            if self.items[item_id("power")] > 0.0 {
                prof.pw_pend_add(di, (op - *b.last()).max(0.0) / pwd_div);
            }
            let x = prof.pw_pend.get(di).cloned().unwrap_or(0.0);
            if di < prof.pw_pend.len() {
                prof.pw_pend[di] = 0.0;
            }
            x
        } else {
            0.0
        };
        let d = prof.drones[di].as_mut().unwrap();
        d.last = (stack, line);
        let gap = (op - d.prev_end).max(0.0) * tsec;
        let waited = d.waiting_on.take();
        let pw_cat = if waited.is_some() {
            PC_WAIT
        } else if is_read {
            let key = (node as usize, prof_read_args(&b.current_side_effect));
            if d.reads.contains(&key) { PC_POLL } else { PC_COMPUTE }
        } else {
            PC_COMPUTE
        };
        if prof.pwd {
            if main {
                prof.pw_main = stack;
            }
            prof.pw_add(stack, pw_cat, main, pw_gap);
            // POWER_FREE=fn1,fn2 (POWER_FREE_MODULE=name): idle (poll/wait) power of those innermost
            // functions is not drained, for ceilings
            if (pw_cat == PC_POLL || pw_cat == PC_WAIT) && pw_gap > 0.0 {
                if let Ok(fl) = std::env::var("POWER_FREE") {
                    let leaf = &prof.fn_names[*prof.stacks[stack as usize].last().unwrap() as usize];
                    let modok = std::env::var("POWER_FREE_MODULE").map_or(true, |m| prof.line_names[line as usize].0 == m);
                    if modok && (fl == "*" || fl.split(',').any(|f| f == leaf)) {
                        self.used_power -= pw_gap;
                    }
                }
            }
            if prof.pw_streak.len() <= di {
                prof.pw_streak.resize(di + 1, None);
            }
            if pw_cat == PC_POLL || pw_cat == PC_WAIT {
                let st0 = t - gap;
                let e = prof.pw_streak[di].get_or_insert((st0, 0.0, stack, line));
                e.1 += pw_gap;
                e.2 = stack;
                e.3 = line;
            } else if let Some((t0, pw, st, ln)) = prof.pw_streak[di].take() {
                let dur = t - gap - t0;
                let e = prof.pw_idle.entry((st, ln)).or_insert((0.0, 0.0, 0.0, 0.0, 0.0, 0.0));
                e.0 += 1.0;
                e.1 += dur;
                e.2 += pw;
                if dur >= 2.0 {
                    e.3 += 1.0;
                    e.4 += pw;
                }
                e.5 = e.5.max(dur);
            }
        }
        if prof.wd_on && main {
            prof.wd_track(t, gap, pw_cat, cat, stack, line);
        }
        if drone_tl_on() {
            let leaf = prof.fn_names[*prof.stacks[stack as usize].last().unwrap() as usize].clone();
            let is_poll = if waited.is_some() { true } else if is_read {
                let key = (node as usize, prof_read_args(&b.current_side_effect));
                prof.drones[di].as_ref().unwrap().reads.contains(&key)
            } else { false };
            drone_tl_add(di, t - gap, t, if is_poll { 'i' } else { 'c' }, &leaf);
            drone_tl_t(di, Some(t));
        }
        let d = prof.drones[di].as_mut().unwrap();
        let mut is_poll_se = false;
        if waited.is_some() {
            is_poll_se = true;
            if main {
                *prof.wait_on.entry(waited.unwrap()).or_insert(0.0) += gap;
                if let Some(a) = self.audit.as_mut() {
                    if let Some(ad) = a.active_dino.as_mut() {
                        let bi = dino_bucket_idx(ad.apples);
                        ad.buckets[bi].wait_time += gap;
                        ad.buckets[bi].waits += 1;
                    }
                }
            }
            prof.add(stack, line, PC_WAIT, main, gap);
            if !main { prof.add_drone(stack, di, PC_WAIT, gap); }
        } else if is_read {
            let key = (node as usize, prof_read_args(&b.current_side_effect));
            let poll = d.reads.contains(&key);
            is_poll_se = poll;
            if !poll && d.reads.len() < 32 {
                d.reads.push(key);
            }
            let c = if poll { PC_POLL } else { PC_COMPUTE };
            prof.add(stack, line, c, main, gap);
            if !main { prof.add_drone(stack, di, c, gap); }
        } else {
            d.reads.clear();
            prof.add(stack, line, PC_COMPUTE, main, gap);
            if !main { prof.add_drone(stack, di, PC_COMPUTE, gap); }
        }
        if crit_tick_on() {
            crit_flush(di, main, is_poll_se);
        }
        let mut unlock = None;
        let mut await_on = None;
        let mut terminated = false;
        match &b.current_side_effect {
            SE::Unlock(name) => {
                if let Some(so) = unlock_so(name) {
                    unlock = Some((so.name, self.num_unlocked(so.name), self.get_unlock_cost(so, -1)));
                }
                prof.inv.push((t, self.items.clone()));
            }
            SE::SpawnDrone(_) => {
                if main {
                    if let Some(a) = self.audit.as_mut() {
                        if let Some(ad) = a.active_dino.as_mut() {
                            let bi = dino_bucket_idx(ad.apples);
                            ad.buckets[bi].spawns += 1;
                        }
                    }
                }
            }
            SE::Await(h) => await_on = Some(h.id),
            SE::Terminated => terminated = true,
            _ => {}
        }
        if prof.inv.last().map_or(true, |s| t - s.0 >= 0.1) {
            prof.inv.push((t, self.items.clone()));
        }
        prof.pend = Some(PPend { op, stack, line, cat, main, tsec, unlock, terminated, await_on, poll: is_poll_se });
        drop(b);
        self.prof = Some(prof);
    }

    /// --profile: books the side effect's own ticks, and an unlock it bought
    fn prof_after(&mut self, di: usize, st: &StRef, ok: bool) {
        let mut prof = self.prof.take().unwrap();
        let p = prof.pend.take().unwrap();
        if p.terminated || !ok {
            if di < prof.drones.len() {
                prof.drones[di] = None;
            }
            self.prof = Some(prof);
            return;
        }
        let (op_now, awaiting) = {
            let b = st.borrow();
            (*b.op(), b.h().awaited_drone_id)
        };
        let cost_ops = op_now - p.op;
        static CLEAN_PR: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
        let mut cat = if p.cat < PC_READ && cost_ops <= OPERATION_OPS { PC_READ } else { p.cat };
        if p.poll && cat == PC_READ && *CLEAN_PR.get_or_init(|| std::env::var("CLEAN_POLL_READ").ok().as_deref() == Some("1")) {
            cat = PC_POLL;
        }
        let dt = cost_ops * p.tsec;
        prof.add(p.stack, p.line, cat, p.main, dt);
        if drone_tl_on() {
            let leaf = prof.fn_names[*prof.stacks[p.stack as usize].last().unwrap() as usize].clone();
            let t0 = drone_tl_t(di, None);
            let c = if cat == PC_POLL || cat == PC_WAIT { 'i' } else if cat == PC_READ || cat == PC_COMPUTE { 'c' } else { 'a' };
            drone_tl_add(di, t0, t0 + dt, c, &leaf);
        }
        if prof.sl_on && p.main && dt > 0.0 {
            prof.sl_tl.push((dur_seconds(self.current_time), p.stack, dt));
        }
        if prof.pwd && self.items[item_id("power")] > 0.0 {
            prof.pw_add(p.stack, cat, p.main, cost_ops.max(0.0) / (200.0 * self.tweak.action_scale() * 30.0));
        }
        if !p.main { prof.add_drone(p.stack, di, cat, dt); }
        let wait_root = match p.await_on {
            // the awaited drone's call stack as of its last side effect (named in the report)
            Some(id) if awaiting >= 0 => Some(prof.drones.get(id as usize).and_then(|d| d.as_ref()).map_or(0, |d| d.last.0)),
            _ => None,
        };
        if let Some(d) = prof.drones[di].as_mut() {
            d.prev_end = op_now;
            if wait_root.is_some() {
                d.waiting_on = wait_root;
            }
        }
        if let Some((name, level, cost)) = p.unlock {
            let lv = self.num_unlocked(name);
            if lv > level {
                let t = dur_seconds(self.current_time);
                if drone_tl_on() { eprintln!("TLU {:.3} {} {}", t, name, lv); }
                prof.close_cap(t);
                prof.nopower.push(0.0);
                let t_prev = prof.segs.last().map_or(0.0, |s| s.t);
                let (bn, ready) = prof_bottleneck(&prof.inv, t_prev, &cost);
                let multi = unlock_so(name).map_or(false, |s| s.max_level > 1);
                let label = if multi { format!("{} {}", to_upper_snake(name), lv) } else { to_upper_snake(name) };
                let drones = prof.cap_n;
                if prof.wd_on {
                    prof.wd_open(t, format!("U {}", label));
                }
                let mut slack_fns: Vec<(String, f64)> = Vec::new();
                if prof.sl_on {
                    let mut m: HashMap<String, f64> = HashMap::new();
                    for &(te, st, dt) in &prof.sl_tl {
                        let o = (te.min(t) - (te - dt).max(ready)).max(0.0);
                        if o > 0.0 {
                            let fs = &prof.stacks[st as usize];
                            let k: Vec<&str> = fs.iter().rev().take(3).rev().map(|f| prof.fn_names[*f as usize].as_str()).collect();
                            *m.entry(k.join(">")).or_insert(0.0) += o;
                        }
                    }
                    slack_fns = m.into_iter().collect();
                    prof.sl_tl.clear();
                }
                prof.segs.push(SegInfo { label, t, bottleneck: bn.map(|i| ITEM_NAMES[i].to_string()), ready, drones, slack_fns });
                prof.seg_cap.push(0.0);
                prof.cap_n = self.max_drones();
                prof.inv.clear();
                prof.inv.push((t, self.items.clone()));
            }
        }
        self.prof = Some(prof);
    }

    /// where every drone is, for the error of a run that does not end: the line it is on (with
    /// its text), its call stack and whom it waits for; drones at the same place share a line
    fn drone_report(&self) -> String {
        let ex = match &self.execution {
            Some(e) => e,
            None => return String::new(),
        };
        let mut lines: Vec<(String, Vec<usize>)> = Vec::new();
        for (i, s) in ex.states.iter().enumerate() {
            let s = match s {
                Some(s) => s,
                None => continue,
            };
            let b = s.borrow();
            let place = match unsafe { b.current_executing_node.as_ref() } {
                Some(n) => {
                    let ln = n.file.line_of(n.word_start);
                    let text = std::fs::read_to_string(self.sh.dir.join(format!("{}.py", n.file.name)))
                        .ok()
                        .and_then(|t| t.lines().nth(ln.wrapping_sub(1)).map(|l| l.trim().chars().take(60).collect::<String>()))
                        .unwrap_or_default();
                    format!("{}.py line {} `{}`", n.file.name, ln, text)
                }
                None => "?".to_string(),
            };
            let mut fns: Vec<String> = Vec::new();
            if let Some(vm) = &b.program {
                for f in vm.frames.iter() {
                    if let Some(n) = f.code.root.upgrade() {
                        if let NK::Function { name, .. } = &n.kind {
                            fns.push(name.to_string());
                        }
                    }
                }
            }
            let wait = if b.h().awaited_drone_id >= 0 { format!(", in wait_for(drone {})", b.h().awaited_drone_id) } else { String::new() };
            let line = format!("{} in {}{}", place, if fns.is_empty() { "<main>".to_string() } else { fns.join(" > ") }, wait);
            match lines.iter_mut().find(|l| l.0 == line) {
                Some(l) => l.1.push(i),
                None => lines.push((line, vec![i])),
            }
        }
        let mut out = String::from("; where the drones are:");
        for (line, ids) in lines.iter() {
            let who = if ids.len() == 1 {
                let pos = self.drones.get(ids[0]).and_then(|d| d.as_ref()).map(|d| format!(" at ({},{})", d.x, d.y)).unwrap_or_default();
                format!("drone {}{}", ids[0], pos)
            } else {
                format!("drones {}", ids.iter().map(|i| i.to_string()).collect::<Vec<_>>().join(","))
            };
            out.push_str(&format!("\n      {}: {}", who, line))
        }
        // HANG_BOARD=1: the field at the moment the run was given up (top row = highest y;
        // two letters of the entity name, upper case when grown, `..` empty; then g/s ground)
        if std::env::var("HANG_BOARD").is_ok() {
            out.push_str(&format!("\n      board {}x{} at {:.1}s:", self.wx, self.wy, dur_seconds(self.current_time)));
            for y in (0..self.wy).rev() {
                out.push_str(&format!("\n      y={:<2} ", y));
                for x in 0..self.wx {
                    let c = &self.cells[self.idx(x, y)];
                    let g = if c.ground == "Soil" || c.ground == "soil" { 's' } else { 'g' };
                    match &c.entity {
                        Some(e) => {
                            let b = e.borrow();
                            let n: String = b.so.name.chars().take(2).collect();
                            let n = if b.is_grown { n.to_uppercase() } else { n.to_lowercase() };
                            out.push_str(&format!("{}{} ", n, g));
                        }
                        None => out.push_str(&format!("..{} ", g)),
                    }
                }
            }
        }
        out
    }

    fn prof_finish(&mut self) -> Option<Box<ProfOut>> {
        let mut prof = self.prof.take()?;
        let t = dur_seconds(self.current_time);
        prof.close_cap(t);
        let none = self.num_unlocked("sunflowers") > 0 && self.items[item_id("power")] <= 0.0;
        prof.power_time(t, none);
        let drones = prof.cap_n;
        prof.segs.push(SegInfo { label: "(script ends)".into(), t, bottleneck: None, ready: t, drones, slack_fns: Vec::new() });
        Some(Box::new(ProfOut {
            total: t - prof.start,
            fn_names: prof.fn_names,
            line_names: prof.line_names,
            stacks: prof.stacks,
            acc: prof.acc.into_iter().collect(),
            per_drone: prof.per_drone.into_iter().collect(),
            wait_on: prof.wait_on.into_iter().collect(),
            segs: prof.segs,
            seg_cap: prof.seg_cap,
            nopower: prof.nopower,
            pw: prof.pw.into_iter().collect(),
            pw_seg: prof.pw_seg.into_iter().collect(),
            pw_ph: prof.pw_ph.into_iter().collect(),
            pw_idle: prof.pw_idle.into_iter().collect(),
            idle5: prof.idle5.into_iter().collect(),
            idle5_at: prof.idle5_at.into_iter().collect(),
        }))
    }
}


fn rows_pw() -> usize {
    std::env::var("PROFILE_LINES").ok().and_then(|v| v.parse().ok()).unwrap_or(25usize)
}

/// POWER_DIAG=1 with --profile: power demand (1 per 6,000 ops summed over drones, while power is in
/// stock) by job/function and kind, and by unlock stretch with stock, spending and refills
fn prof_power_report(outs: &[&ProfOut]) {
    if outs.iter().all(|o| o.pw.is_empty()) {
        return;
    }
    let n = outs.len().max(1) as f64;
    // kind groups: 0 action, 1 reads+compute, 2 polling, 3 wait_for
    let grp = |c: u8| -> usize {
        if c == PC_POLL { 2 } else if c == PC_WAIT { 3 } else if c == PC_READ || c == PC_COMPUTE { 1 } else { 0 }
    };
    let gnames = ["action", "comp", "poll", "wait"];
    let mut tot = [0f64; 4];
    let mut tot_main = [0f64; 4];
    let mut by_fn: HashMap<(String, String), [f64; 4]> = HashMap::new();
    let mut by_job: HashMap<String, [f64; 4]> = HashMap::new();
    let mut seg_order: Vec<String> = Vec::new();
    let mut seg_dem: HashMap<String, ([f64; 4], f64, HashMap<String, f64>)> = HashMap::new();
    let mut seg_st: HashMap<String, (f64, f64, f64, f64, f64, f64)> = HashMap::new();
    for o in outs {
        let mut spawners: HashSet<u32> = HashSet::new();
        for ((_, stack, _, cat, _), _) in &o.acc {
            if *cat == 6 {
                spawners.insert(*o.stacks[*stack as usize].last().unwrap());
            }
        }
        let job_of = |stack: u32| -> String {
            let st = &o.stacks[stack as usize];
            let f = st.iter().find(|f| !spawners.contains(f)).unwrap_or(st.last().unwrap());
            o.fn_names[*f as usize].clone()
        };
        let mut labels: Vec<String> = Vec::new();
        let mut seen: HashMap<String, usize> = HashMap::new();
        for s in &o.segs {
            let k = seen.entry(s.label.clone()).or_insert(0);
            *k += 1;
            labels.push(if *k > 1 { format!("{} #{}", s.label, k) } else { s.label.clone() });
        }
        for l in &labels {
            if !seg_order.contains(l) {
                seg_order.push(l.clone());
            }
        }
        for ((seg, stack, cat, main), pw) in &o.pw {
            let g = grp(*cat);
            tot[g] += pw;
            let job = if *main { "(main)".to_string() } else { job_of(*stack) };
            if *main {
                tot_main[g] += pw;
            }
            let st = &o.stacks[*stack as usize];
            let leaf = o.fn_names[*st.last().unwrap() as usize].clone();
            by_fn.entry((job.clone(), leaf)).or_insert([0.0; 4])[g] += pw;
            by_job.entry(job.clone()).or_insert([0.0; 4])[g] += pw;
            if let Some(l) = labels.get(*seg as usize) {
                let e = seg_dem.entry(l.clone()).or_insert(([0.0; 4], 0.0, HashMap::new()));
                e.0[g] += pw;
                if g >= 2 {
                    *e.2.entry(job).or_insert(0.0) += pw;
                }
            }
        }
        for (seg, (sp, ga, mn, low, end)) in &o.pw_seg {
            if let Some(l) = labels.get(*seg as usize) {
                let e = seg_st.entry(l.clone()).or_insert((0.0, 0.0, 0.0, 0.0, 0.0, 0.0));
                e.0 += sp;
                e.1 += ga;
                e.2 += if mn.is_finite() { *mn } else { 0.0 };
                e.3 += low;
                e.4 += end;
                e.5 += 1.0;
            }
        }
        for (i, l) in labels.iter().enumerate() {
            if let Some(e) = seg_dem.get_mut(l) {
                if i < o.nopower.len() {
                    e.1 += 1.0;
                }
            }
        }
    }
    // by (stretch, main drone phase, worker function): POWER_DIAG_PH=1
    let mut ph: HashMap<(String, String, String), [f64; 4]> = HashMap::new();
    for o in outs {
        let mut labels: Vec<String> = Vec::new();
        let mut seen: HashMap<String, usize> = HashMap::new();
        for s in &o.segs {
            let k = seen.entry(s.label.clone()).or_insert(0);
            *k += 1;
            labels.push(if *k > 1 { format!("{} #{}", s.label, k) } else { s.label.clone() });
        }
        for ((seg, mst, st, cat), pw) in &o.pw_ph {
            let ms = &o.stacks[*mst as usize];
            let mph = o.fn_names[ms[ms.len().min(4) - 1] as usize].clone();
            let ws = &o.stacks[*st as usize];
            let wf = o.fn_names[*ws.last().unwrap() as usize].clone();
            let l = labels.get(*seg as usize).cloned().unwrap_or_default();
            ph.entry((l, mph, wf)).or_insert([0.0; 4])[grp(*cat)] += pw;
        }
    }
    let s4 = |v: &[f64; 4]| v.iter().sum::<f64>();
    let all = s4(&tot);
    {
        let mut id: HashMap<(String, String, usize), (f64, f64, f64, f64, f64, f64)> = HashMap::new();
        for o in outs {
            for ((st, ln), v) in &o.pw_idle {
                let sv = &o.stacks[*st as usize];
                let f = o.fn_names[*sv.last().unwrap() as usize].clone();
                let r = o.fn_names[sv[sv.len().min(2) - 1] as usize].clone();
                let l = o.line_names[*ln as usize].1;
                let e = id.entry((r, f, l)).or_insert((0.0, 0.0, 0.0, 0.0, 0.0, 0.0));
                e.0 += v.0;
                e.1 += v.1;
                e.2 += v.2;
                e.3 += v.3;
                e.4 += v.4;
                e.5 = e.5.max(v.5);
            }
        }
        let mut v: Vec<((String, String, usize), (f64, f64, f64, f64, f64, f64))> = id.into_iter().collect();
        v.sort_by(|a, b| b.1 .2.partial_cmp(&a.1 .2).unwrap());
        println!();
        println!("  Idle streaks (consecutive poll/wait gaps of one drone, ended by its next non-poll side effect), by");
        println!("  root(2nd frame) > innermost function : line of the last poll; per run: streaks, mean s, power, streaks >= 2s and their power, max s:");
        for ((r, f, l), x) in v.iter().take(rows_pw()) {
            println!(
                "    {:<36} {:>7.1} {:>6.2}s {:>7.1}pw  >=2s: {:>6.1} {:>7.1}pw  max {:>5.1}s",
                format!("{} > {}:{}", r, f, l),
                x.0 / n,
                x.1 / x.0.max(1.0),
                x.2 / n,
                x.3 / n,
                x.4 / n,
                x.5
            );
        }
    }
    if std::env::var("POWER_DIAG_PH").is_ok() {
        let mut v: Vec<((String, String, String), [f64; 4])> = ph.into_iter().filter(|x| s4(&x.1) / n >= 2.0).collect();
        v.sort_by(|a, b| seg_order.iter().position(|l| *l == a.0 .0).cmp(&seg_order.iter().position(|l| *l == b.0 .0)).then(s4(&b.1).partial_cmp(&s4(&a.1)).unwrap()));
        println!();
        println!("  POWER_DIAG_PH: by stretch > main drone phase (4th frame) > any drone's innermost function, power per run (>= 2):");
        for ((l, m, w), x) in &v {
            println!("    {:<16} {:<18} {:<22} total {:>6.1}  act {:>6.1} comp {:>6.1} poll {:>6.1} wait {:>5.1}", l, m, w, s4(x) / n, x[0] / n, x[1] / n, x[2] / n, x[3] / n);
        }
    }
    println!();
    println!("Power demand (POWER_DIAG): 1 power per 6,000 ops summed over live drones, booked only while power is in stock");
    println!("(wait = a drone blocked in wait_for: charged in full when it wakes; only a drone that ends stops draining).");
    println!(
        "  per run: {:.0} power; {}; main drone {:.0}",
        all / n,
        (0..4).map(|g| format!("{} {:.0} ({})", gnames[g], tot[g] / n, pct(tot[g], all))).collect::<Vec<_>>().join(", "),
        s4(&tot_main) / n
    );
    println!();
    println!("  By job (the worker's spawned function; main drone separate), power per run:");
    println!("    {:<24} {:>7} {:>7} {:>7} {:>7} {:>7}", "job", "total", "action", "comp", "poll", "wait");
    let mut jv: Vec<(String, [f64; 4])> = by_job.into_iter().collect();
    jv.sort_by(|a, b| s4(&b.1).partial_cmp(&s4(&a.1)).unwrap());
    let rows = std::env::var("PROFILE_LINES").ok().and_then(|v| v.parse().ok()).unwrap_or(25usize);
    for (j, v) in jv.iter().take(rows) {
        println!("    {:<24} {:>7.1} {:>7.1} {:>7.1} {:>7.1} {:>7.1}", j, s4(v) / n, v[0] / n, v[1] / n, v[2] / n, v[3] / n);
    }
    println!();
    println!("  Top idle burners (poll + wait) by job > innermost function, power per run:");
    let mut fv: Vec<((String, String), [f64; 4])> = by_fn.into_iter().collect();
    fv.sort_by(|a, b| (b.1[2] + b.1[3]).partial_cmp(&(a.1[2] + a.1[3])).unwrap());
    for ((j, f), v) in fv.iter().take(rows) {
        println!("    {:<40} poll {:>6.1}  wait {:>6.1}  (total {:>6.1})", format!("{} > {}", j, f), v[2] / n, v[3] / n, s4(v) / n);
    }
    println!();
    println!("  By unlock stretch (per run): demand, its poll+wait share, power spent/gained, mean min/end stock,");
    println!("  seconds with stock < 25, and the top idle burners:");
    println!(
        "    {:<20} {:>7} {:>6} {:>7} {:>7} {:>7} {:>7} {:>6}  {}",
        "stretch", "demand", "idle%", "spent", "gained", "min", "end", "low s", "idle burners"
    );
    for l in &seg_order {
        let d = match seg_dem.get(l) {
            Some(d) => d,
            None => continue,
        };
        let dem = s4(&d.0) / n;
        if dem < 0.5 {
            continue;
        }
        let st = seg_st.get(l).cloned().unwrap_or((0.0, 0.0, 0.0, 0.0, 0.0, 1.0));
        let r = st.5.max(1.0);
        let mut b: Vec<(&String, &f64)> = d.2.iter().collect();
        b.sort_by(|x, y| y.1.partial_cmp(x.1).unwrap());
        let burn = b.iter().take(3).map(|(k, v)| format!("{} {:.1}", k, *v / n)).collect::<Vec<_>>().join(", ");
        println!(
            "    {:<20} {:>7.1} {:>6} {:>7.1} {:>7.1} {:>7.0} {:>7.0} {:>6.1}  {}",
            l,
            dem,
            pct(d.0[2] + d.0[3], s4(&d.0)),
            st.0 / n,
            st.1 / n,
            st.2 / r,
            st.4 / r,
            st.3 / n,
            burn
        );
    }
}

/// a duration for the profile tables: 12.3s, 4:05, 1:02:03
fn pdur(s: f64) -> String {
    if s.abs() < 60.0 {
        return format!("{:.1}s", s);
    }
    let neg = s < 0.0;
    let t = s.abs().round() as i64;
    let body = if t >= 3600 { format!("{}:{:02}:{:02}", t / 3600, t / 60 % 60, t % 60) } else { format!("{}:{:02}", t / 60, t % 60) };
    if neg { format!("-{}", body) } else { body }
}

fn pct(a: f64, b: f64) -> String {
    if b > 0.0 { format!("{:.0}%", a / b * 100.0) } else { "-".into() }
}

/// the biggest categories of a split, as "move 40%, compute 30%, ..."
fn cat_split(c: &[f64; NPC], top: usize) -> String {
    let total: f64 = c.iter().sum();
    let mut v: Vec<(usize, f64)> = c.iter().cloned().enumerate().filter(|x| x.1 > 0.0).collect();
    v.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    v.iter().take(top).filter(|x| x.1 >= total * 0.02).map(|(i, x)| format!("{} {}", PCAT_NAMES[*i], pct(*x, total))).collect::<Vec<_>>().join(", ")
}

#[derive(Default)]
struct SegAgg {
    runs: f64,
    t: f64,
    took: f64,
    slack: f64,
    bottleneck: HashMap<String, usize>,
    cap: f64,
    drones: f64,
    nopower: f64,
    main: [f64; NPC],
    all: [f64; NPC],
    main_incl: HashMap<String, f64>,
    roots: HashMap<String, f64>,
    /// STRETCH_POLL: main-drone poll/wait seconds by "caller>leaf:line"
    idle_at: HashMap<String, (f64, f64)>,
}

/// --profile's report, averaged over the runs given
fn prof_report(script: &std::path::Path, outs: &[&ProfOut]) {
    let n = outs.len().max(1) as f64;
    let mut main_cat = [0f64; NPC];
    let mut all_cat = [0f64; NPC];
    let mut cap_total = 0.0;
    let mut total = 0.0;
    // by name: (main drone, all drones)
    let mut fn_incl: HashMap<String, ([f64; NPC], [f64; NPC])> = HashMap::new();
    let mut fn_self: HashMap<String, ([f64; NPC], [f64; NPC])> = HashMap::new();
    let mut lines: HashMap<(String, usize), ([f64; NPC], [f64; NPC])> = HashMap::new();
    let mut wait_on: HashMap<String, f64> = HashMap::new();
    // job_name -> (drones_sum, act_min_sum, act_med_sum, act_max_sum, poll_min_sum, poll_max_sum, tot_sum, runs)
    let mut load_bal: HashMap<String, (f64, f64, f64, f64, f64, f64, f64, f64)> = HashMap::new();
    let mut seg_order: Vec<String> = Vec::new();
    let mut segs: HashMap<String, SegAgg> = HashMap::new();
    let mut subsys_main: HashMap<&'static str, [f64; NPC]> = HashMap::new();
    let classify_subsys = |st: &[u32], fn_names: &[String]| -> &'static str {
        for &f in st.iter().rev() {
            let name = fn_names[f as usize].as_str();
            if name == "opening" { return "opening"; }
            if name.starts_with("mz_") || name == "maze_round" { return "mazes"; }
            if name.starts_with("dino") || name == "play" || name.starts_with("m6_") || name.starts_with("cyc_") || name == "fly" || name == "leg" || name == "plan" || name == "free_step" || name == "alive" || name == "sides" || name == "chk" || name == "chk_plan" || name == "chk_line" || name == "helper" { return "dino"; }
            if name.starts_with("b3_") || name == "cactus_round" { return "cactus"; }
            if name.starts_with("pk_") || name == "pumpkin_round" { return "pumpkins"; }
            if name.starts_with("sun_") || name.starts_with("power_") { return "sunflowers"; }
            if name == "wsub_job" || name == "weird_round" { return "wsub"; }
            if name.starts_with("mixed_") || name == "choose3" || name == "need_vars" || name == "carrots_for" || name.starts_with("c4_") || name.starts_with("c6_") || name == "tg" || name == "tt" || name == "tb" || name == "tc" { return "mixed"; }
        }
        "other"
    };
    let stretch_poll = std::env::var_os("STRETCH_POLL").is_some();
    for o in outs {
        total += o.total;
        cap_total += o.seg_cap.iter().sum::<f64>();
        // a worker is named by its job: the first function on its stack that does not spawn
        // drones itself (fan(job, ...) / spawn_node(...) style helpers are skipped)
        let mut spawners: HashSet<u32> = HashSet::new();
        for ((_, stack, _, cat, _), _) in &o.acc {
            if *cat == 6 {
                spawners.insert(*o.stacks[*stack as usize].last().unwrap());
            }
        }
        let job_of = |stack: u32| -> String {
            let st = &o.stacks[stack as usize];
            let f = st.iter().find(|f| !spawners.contains(f)).unwrap_or(st.last().unwrap());
            o.fn_names[*f as usize].clone()
        };
        for (w, dt) in &o.wait_on {
            *wait_on.entry(job_of(*w)).or_insert(0.0) += dt;
        }
        let mut by_job_di: HashMap<(String, usize), (f64, f64)> = HashMap::new();
        for &((stack, di), (act, pw)) in &o.per_drone {
            let e = by_job_di.entry((job_of(stack), di)).or_insert((0.0, 0.0));
            e.0 += act;
            e.1 += pw;
        }
        let mut by_job_vec: HashMap<String, Vec<(f64, f64)>> = HashMap::new();
        for ((job, _), v) in by_job_di {
            by_job_vec.entry(job).or_default().push(v);
        }
        for (job, mut v) in by_job_vec {
            if v.len() < 2 { continue; }
            v.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap());
            let tot: f64 = v.iter().map(|x| x.0 + x.1).sum();
            let amin = v.first().unwrap().0;
            let amed = v[v.len() / 2].0;
            let amax = v.last().unwrap().0;
            let pmin = v.iter().map(|x| x.1).fold(f64::INFINITY, f64::min);
            let pmax = v.iter().map(|x| x.1).fold(0.0f64, f64::max);
            let e = load_bal.entry(job).or_insert((0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0));
            e.0 += v.len() as f64;
            e.1 += amin;
            e.2 += amed;
            e.3 += amax;
            e.4 += pmin;
            e.5 += pmax;
            e.6 += tot;
            e.7 += 1.0;
        }
        // segments: labels repeat when a script buys the same level twice in a row; number them
        let mut labels: Vec<String> = Vec::new();
        let mut seen: HashMap<String, usize> = HashMap::new();
        for s in &o.segs {
            let k = seen.entry(s.label.clone()).or_insert(0);
            *k += 1;
            labels.push(if *k > 1 { format!("{} #{}", s.label, k) } else { s.label.clone() });
        }
        let mut t_prev = 0.0;
        for (i, s) in o.segs.iter().enumerate() {
            let l = &labels[i];
            if !segs.contains_key(l) {
                seg_order.push(l.clone());
            }
            let a = segs.entry(l.clone()).or_default();
            a.runs += 1.0;
            a.t += s.t;
            a.took += s.t - t_prev;
            a.slack += (s.t - s.ready).max(0.0);
            if let Some(b) = &s.bottleneck {
                if s.ready > t_prev + 0.2 {
                    *a.bottleneck.entry(b.clone()).or_insert(0) += 1;
                }
            }
            a.cap += o.seg_cap[i];
            a.nopower += o.nopower.get(i).cloned().unwrap_or(0.0);
            a.drones += s.drones as f64;
            t_prev = s.t;
        }
        for ((seg, stack, line, cat, main), dt) in &o.acc {
            let (cat, dt) = (*cat as usize, *dt);
            let st = &o.stacks[*stack as usize];
            all_cat[cat] += dt;
            if *main {
                main_cat[cat] += dt;
                let ss = classify_subsys(st, &o.fn_names);
                subsys_main.entry(ss).or_insert([0.0; NPC])[cat] += dt;
            }
            let leaf = &o.fn_names[*st.last().unwrap() as usize];
            let e = fn_self.entry(leaf.clone()).or_insert(([0.0; NPC], [0.0; NPC]));
            e.1[cat] += dt;
            if *main {
                e.0[cat] += dt;
            }
            let a = segs.get_mut(&labels[*seg as usize]).unwrap();
            a.all[cat] += dt;
            if *main {
                a.main[cat] += dt;
                if stretch_poll && (cat == PC_POLL as usize || cat == PC_WAIT as usize) {
                    let nl = st.len();
                    let leaf = &o.fn_names[st[nl - 1] as usize];
                    let par = if nl >= 2 { o.fn_names[st[nl - 2] as usize].as_str() } else { "" };
                    let key = format!("{}>{}:{}", par, leaf, o.line_names[*line as usize].1);
                    let e = a.idle_at.entry(key).or_insert((0.0, 0.0));
                    if cat == PC_POLL as usize { e.0 += dt; } else { e.1 += dt; }
                }
            } else {
                *a.roots.entry(job_of(*stack)).or_insert(0.0) += dt;
            }
            for (k, f) in st.iter().enumerate() {
                if st[..k].contains(f) {
                    continue;
                }
                let name = &o.fn_names[*f as usize];
                let e = fn_incl.entry(name.clone()).or_insert(([0.0; NPC], [0.0; NPC]));
                e.1[cat] += dt;
                if *main {
                    e.0[cat] += dt;
                    *a.main_incl.entry(name.clone()).or_insert(0.0) += dt;
                }
            }
            let e = lines.entry(o.line_names[*line as usize].clone()).or_insert(([0.0; NPC], [0.0; NPC]));
            e.1[cat] += dt;
            if *main {
                e.0[cat] += dt;
            }
        }
    }
    let total = total / n;
    let cap_total = cap_total / n;
    let sum = |c: &[f64; NPC]| c.iter().sum::<f64>();
    let scale = |c: &mut [f64; NPC]| c.iter_mut().for_each(|x| *x /= n);
    scale(&mut main_cat);
    scale(&mut all_cat);

    println!();
    println!("Profile of {}: mean of {} run{}, {} each", script.display(), outs.len(), if outs.len() == 1 { "" } else { "s" }, pdur(total));
    println!();
    println!("The main drone's time is the run's time (the run ends when it does). Where it went:");
    let line = |c: &[f64; NPC], denom: f64| {
        let mut v: Vec<(usize, f64)> = c.iter().cloned().enumerate().filter(|x| x.1 > 0.0).collect();
        v.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
        v.iter().map(|(i, x)| format!("{} {} ({})", PCAT_NAMES[*i], pdur(*x), pct(*x, denom))).collect::<Vec<_>>().join(", ")
    };
    println!("  {}", line(&main_cat, total));
    let mut w: Vec<(String, f64)> = wait_on.into_iter().map(|(k, v)| (k, v / n)).collect();
    w.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    if !w.is_empty() {
        println!(
            "  its wait_for time, by the function the awaited drone runs: {}",
            w.iter().take(8).map(|(k, v)| format!("{} {}", k, pdur(*v))).collect::<Vec<_>>().join(", ")
        );
        println!("  (wait_for is the main drone finishing its own share first: uneven shares or one slow worker)");
    }
    println!();
    let busy = sum(&all_cat);
    println!("All drones: {:.2} drone-hours of capacity (drone limit x time), {} of it used. Where it went:", cap_total / 3600.0, pct(busy, cap_total));
    let idle = (cap_total - busy).max(0.0);
    println!("  no drone (limit not used) {} ({}), {}", pdur(idle), pct(idle, cap_total), line(&all_cat, cap_total));

    // ---- exclusive macro subsystem wall-time budget (main drone)
    let mut ss_rows: Vec<(&'static str, f64, [f64; NPC])> = subsys_main
        .into_iter()
        .map(|(k, mut v)| {
            scale(&mut v);
            let s = sum(&v);
            (k, s, v)
        })
        .filter(|(_, s, _)| *s >= 0.05)
        .collect();
    ss_rows.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    if !ss_rows.is_empty() {
        println!();
        println!("Exclusive Macro Subsystem Wall-Time Budget (main drone, non-overlapping):");
        println!("  {:<12} {:>7} {:>5}  {:>7} {:>7} {:>7} {:>7}", "subsystem", "wall", "pct", "act", "comp", "poll", "wait");
        for (k, s, v) in &ss_rows {
            let act: f64 = v[..PC_READ as usize].iter().sum::<f64>() + v[12];
            let comp = v[PC_READ as usize] + v[PC_COMPUTE as usize];
            println!(
                "  {:<12} {:>7} {:>5}  {:>7} {:>7} {:>7} {:>7}",
                k,
                pdur(*s),
                pct(*s, total),
                pdur(act),
                pdur(comp),
                pdur(v[PC_POLL as usize]),
                pdur(v[PC_WAIT as usize]),
            );
        }
    }

    // ---- unlock timeline
    println!();
    println!("Unlocks. took = time since the previous unlock; last item = the cost item that was last to be on hand;");
    println!("slack = how long the whole cost was on hand before the script bought it; drones = drones running on average");
    println!("(of the limit); no power = time with sunflowers unlocked but no power in stock (drones lose the x2 power bonus; not slower than before Sunflowers);");
    println!("main = the main drone's split; phase = the deepest function the main drone spent half the stretch in.");
    println!(
        "  {:>8} {:>7}  {:<18} {:<16} {:>6}  {:>11} {:>8}  {:<36} {}",
        "at", "took", "unlock", "last item", "slack", "drones", "no power", "main: act / compute / poll / wait", "phase  [workers]"
    );
    let mut slack_total = 0.0;
    let mut nopower_total = 0.0;
    for l in &seg_order {
        let a = &segs[l];
        let r = a.runs;
        let took = a.took / r;
        let slack = a.slack / r;
        slack_total += a.slack / n;
        nopower_total += a.nopower / n;
        let bn = a.bottleneck.iter().max_by_key(|x| x.1).map(|x| x.0.clone()).unwrap_or_else(|| "-".into());
        let main_t = sum(&a.main);
        let act: f64 = a.main[..PC_READ as usize].iter().sum::<f64>() + a.main[12];
        let comp = a.main[PC_READ as usize] + a.main[PC_COMPUTE as usize];
        let split = format!(
            "{:>4} / {:>4} / {:>4} / {:>4}",
            pct(act, main_t),
            pct(comp, main_t),
            pct(a.main[PC_POLL as usize], main_t),
            pct(a.main[PC_WAIT as usize], main_t)
        );
        // the deepest function the main drone spent at least half the stretch in
        let mut phase = String::new();
        let mut phase_t = f64::INFINITY;
        for (f, v) in &a.main_incl {
            if *v >= main_t * 0.5 && *v < phase_t {
                phase_t = *v;
                phase = f.clone();
            }
        }
        let mut roots: Vec<(&String, &f64)> = a.roots.iter().collect();
        roots.sort_by(|x, y| y.1.partial_cmp(x.1).unwrap());
        let worker_t: f64 = a.roots.values().sum();
        let workers = roots.iter().take(2).filter(|x| *x.1 >= worker_t * 0.1).map(|x| format!("{} {}", x.0, pct(*x.1, worker_t))).collect::<Vec<_>>().join(", ");
        let used = sum(&a.all) / r / took.max(1e-9);
        println!(
            "  {:>8} {:>7}  {:<18} {:<16} {:>6}  {:>4.1} of {:<3} {:>8}  {:<36} {}{}",
            pdur(a.t / r),
            pdur(took),
            l,
            bn,
            pdur(slack),
            used,
            (a.drones / r).round(),
            if a.nopower > 0.0 { pdur(a.nopower / r) } else { "-".to_string() },
            split,
            phase,
            if workers.is_empty() { String::new() } else { format!("  [{}]", workers) }
        );
    }
    println!(
        "  total slack {} ({} of the run); total time without power {} ({} of the run)",
        pdur(slack_total),
        pct(slack_total, total),
        pdur(nopower_total),
        pct(nopower_total, total)
    );
    if std::env::var("SLACK_DIAG").ok().as_deref() == Some("1") {
        // per unlock: mean slack and the main drone's functions during it
        let mut order: Vec<String> = Vec::new();
        let mut agg: HashMap<String, (f64, f64, HashMap<String, f64>)> = HashMap::new();
        for o in outs {
            let mut seen: HashMap<String, usize> = HashMap::new();
            for s in &o.segs {
                let k = seen.entry(s.label.clone()).or_insert(0);
                *k += 1;
                let l = if *k > 1 { format!("{} #{}", s.label, k) } else { s.label.clone() };
                if !agg.contains_key(&l) { order.push(l.clone()); }
                let e = agg.entry(l).or_insert((0.0, 0.0, HashMap::new()));
                e.0 += 1.0;
                e.1 += (s.t - s.ready).max(0.0);
                for (f, v) in &s.slack_fns { *e.2.entry(f.clone()).or_insert(0.0) += v; }
            }
        }
        println!();
        println!("Unlock Slack by main-drone function (SLACK_DIAG=1; seconds per run between 'whole cost on hand' and the buy, >= 0.3 s):");
        for l in &order {
            let (r, sl, m) = &agg[l];
            let sl = sl / n;
            if sl < 0.3 { continue; }
            let mut v: Vec<(&String, &f64)> = m.iter().collect();
            v.sort_by(|a, b| b.1.partial_cmp(a.1).unwrap());
            let top: Vec<String> = v.iter().take(5).map(|(f, s)| format!("{} {:.2}", f, *s / n)).collect();
            println!("  {:<16} slack {:>6.2}s (in {:.0}/{:.0} runs)  {}", l, sl, r, n, top.join(", "));
        }
    }
    if stretch_poll {
        println!();
        println!("Stretch Idle Sites (main drone poll+wait, seconds per run; STRETCH_POLL=1; caller>leaf:line poll/wait):");
        let mut tot_rows: HashMap<String, (f64, f64)> = HashMap::new();
        for l in &seg_order {
            let a = &segs[l];
            let r = a.runs;
            let idle = (a.main[PC_POLL as usize] + a.main[PC_WAIT as usize]) / r;
            if idle < 0.3 { continue; }
            let mut v: Vec<(&String, &(f64, f64))> = a.idle_at.iter().collect();
            v.sort_by(|x, y| (y.1 .0 + y.1 .1).partial_cmp(&(x.1 .0 + x.1 .1)).unwrap());
            let parts: Vec<String> = v.iter().take(4).filter(|x| (x.1 .0 + x.1 .1) / r >= 0.1).map(|(k, (p, w))| {
                if *w / r >= 0.05 { format!("{} {:.2}/{:.2}", k, p / r, w / r) } else { format!("{} {:.2}", k, p / r) }
            }).collect();
            println!("  {:<18} {:>6.2}  {}", l, idle, parts.join(", "));
            for (k, (p, w)) in &a.idle_at {
                let e = tot_rows.entry(k.clone()).or_insert((0.0, 0.0));
                e.0 += p / n;
                e.1 += w / n;
            }
        }
        let mut v: Vec<(String, (f64, f64))> = tot_rows.into_iter().collect();
        v.sort_by(|x, y| (y.1 .0 + y.1 .1).partial_cmp(&(x.1 .0 + x.1 .1)).unwrap());
        println!("  -- whole run, top sites:");
        for (k, (p, w)) in v.iter().take(25) {
            println!("    {:<50} poll {:>6.2}  wait {:>5.2}", k, p, w);
        }
    }
    if std::env::var_os("STRETCH_DIAG").is_some() {
        println!();
        println!("Stretch Action & Overhead Breakdown (main drone, seconds per run; STRETCH_DIAG=1):");
        println!(
            "  {:<18} {:>6}  {:>6} {:>6} {:>6} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5}  {:>5}",
            "unlock", "took", "move", "harv", "plant", "till", "swap", "use", "spwn", "comp", "poll", "wait", "allD%"
        );
        for l in &seg_order {
            let a = &segs[l];
            let r = a.runs;
            let took = a.took / r;
            let cap = (a.drones / r).max(1.0) * took.max(1e-9);
            let util = 100.0 * (sum(&a.all) / r) / cap;
            let m = &a.main;
            println!(
                "  {:<18} {:>6.2}  {:>6.2} {:>6.2} {:>6.2} {:>5.2} {:>5.2} {:>5.2} {:>5.2} {:>5.2} {:>5.2} {:>5.2}  {:>4.0}%",
                l,
                took,
                m[0] / r,
                m[1] / r,
                m[2] / r,
                m[3] / r,
                m[4] / r,
                m[5] / r,
                m[6] / r,
                (m[PC_READ as usize] + m[PC_COMPUTE as usize]) / r,
                m[PC_POLL as usize] / r,
                m[PC_WAIT as usize] / r,
                util
            );
        }
    }

    // ---- functions
    let mut fi: Vec<(String, [f64; NPC], [f64; NPC])> = fn_incl.into_iter().map(|(k, (mut m, mut a))| {
        scale(&mut m);
        scale(&mut a);
        (k, m, a)
    }).collect();
    let mut fs: HashMap<String, ([f64; NPC], [f64; NPC])> = fn_self;
    for v in fs.values_mut() {
        scale(&mut v.0);
        scale(&mut v.1);
    }
    let zero = ([0.0; NPC], [0.0; NPC]);
    let non_act = |c: &[f64; NPC]| c[PC_COMPUTE as usize] + c[PC_POLL as usize] + c[PC_WAIT as usize];
    let mut fo: Vec<(&String, &[f64; NPC])> = fs.iter().map(|(k, (m, _))| (k, m)).filter(|(_, m)| non_act(m) >= std::env::var("OVH_MIN").ok().and_then(|v| v.parse().ok()).unwrap_or(0.5f64)).collect();
    fo.sort_by(|a, b| non_act(b.1).partial_cmp(&non_act(a.1)).unwrap());
    if !fo.is_empty() {
        println!();
        println!("Top main-drone overhead (polling + wait_for + compute) by function (self).");
        println!("  {:<24} {:>8} {:>5}   {:>7} {:>7} {:>7}   {}", "function", "overhead", "", "poll", "wait", "comp", "of self");
        for (k, m) in fo.iter().take(std::env::var("OVH_ROWS").ok().and_then(|v| v.parse().ok()).unwrap_or(15usize)) {
            let ov = non_act(m);
            let st = sum(m);
            println!(
                "  {:<24} {:>8} {:>5}   {:>7} {:>7} {:>7}   {} of {}",
                k,
                pdur(ov),
                pct(ov, total),
                pdur(m[PC_POLL as usize]),
                pdur(m[PC_WAIT as usize]),
                pdur(m[PC_COMPUTE as usize]),
                pct(ov, st),
                pdur(st),
            );
        }
    }
    fi.sort_by(|a, b| sum(&b.1).partial_cmp(&sum(&a.1)).unwrap().then(sum(&b.2).partial_cmp(&sum(&a.2)).unwrap()));
    println!();
    println!("Functions on the main drone's path, by its time in them (callees included); self = time in the function's own code.");
    println!("  {:<24} {:>8} {:>5} {:>8}   {}", "function", "incl", "", "self", "self is");
    for (k, m, _) in fi.iter().filter(|x| sum(&x.1) >= total * 0.005).take(30) {
        let s = &fs.get(k).unwrap_or(&zero).0;
        println!("  {:<24} {:>8} {:>5} {:>8}   {}", k, pdur(sum(m)), pct(sum(m), total), pdur(sum(s)), cat_split(s, 4));
    }
    let mut fa: Vec<(&String, &([f64; NPC], [f64; NPC]))> = fs.iter().collect();
    fa.sort_by(|a, b| sum(&b.1 .1).partial_cmp(&sum(&a.1 .1)).unwrap());
    println!();
    println!("Functions by drone time in their own code, all drones (drone-seconds; capacity {}).", pdur(cap_total));
    println!("  {:<24} {:>9} {:>5} {:>9}   {}", "function", "all", "", "on main", "is");
    for (k, (m, a)) in fa.iter().take(25) {
        if sum(a) < busy * 0.003 {
            break;
        }
        println!("  {:<24} {:>9} {:>5} {:>9}   {}", k, pdur(sum(a)), pct(sum(a), cap_total), pdur(sum(m)), cat_split(a, 4));
    }
    let mut lb: Vec<(String, (f64, f64, f64, f64, f64, f64, f64, f64))> = load_bal.into_iter().collect();
    lb.sort_by(|a, b| b.1 .6.partial_cmp(&a.1 .6).unwrap());
    if !lb.is_empty() {
        println!();
        println!("Worker Load Balance (per-worker-drone active vs poll+wait across spawned drones):");
        println!("  {:<20} {:>6}  {:>7} / {:>7} / {:>7}  {:>7}..{:<7}  {:>8}", "job", "drones", "actMin", "actMed", "actMax", "pwMin", "pwMax", "spread");
        for (job, (dc, amin, amed, amax, pmin, pmax, tot, r)) in lb.iter().take(12) {
            if tot / n < 5.0 { continue; }
            println!(
                "  {:<20} {:>6.1}  {:>7} / {:>7} / {:>7}  {:>7}..{:<7}  {:>8}",
                job,
                dc / r,
                pdur(amin / r),
                pdur(amed / r),
                pdur(amax / r),
                pdur(pmin / r),
                pdur(pmax / r),
                pdur((amax - amin) / r)
            );
        }
    }

    // ---- lines
    let mut sources: HashMap<String, Vec<String>> = HashMap::new();
    let dir = split_variant(script).0.parent().map(|p| p.to_path_buf()).unwrap_or_default();
    let mut ls: Vec<((String, usize), [f64; NPC], [f64; NPC])> = lines.into_iter().map(|(k, (mut m, mut a))| {
        scale(&mut m);
        scale(&mut a);
        (k, m, a)
    }).collect();
    let mut show_lines = |title: &str, ls: &mut Vec<((String, usize), [f64; NPC], [f64; NPC])>, mode: u8| {
        let main = mode != 1;
        let key = |x: &((String, usize), [f64; NPC], [f64; NPC])| match mode {
            0 => sum(&x.1),
            1 => sum(&x.2),
            _ => x.1[PC_COMPUTE as usize] + x.1[PC_READ as usize],
        };
        ls.sort_by(|a, b| key(b).partial_cmp(&key(a)).unwrap());
        println!();
        println!("{}", title);
        let n_top = std::env::var("PROFILE_LINES").ok().and_then(|v| v.parse().ok()).unwrap_or(25usize);
        for x in ls.iter().take(n_top) {
            let v = key(x);
            if v <= 0.0 {
                break;
            }
            let ((file, ln), m, a) = x;
            let src = sources.entry(file.clone()).or_insert_with(|| {
                std::fs::read_to_string(dir.join(format!("{}.py", file))).map(|t| t.lines().map(|l| l.trim().to_string()).collect()).unwrap_or_default()
            });
            let text: String = src.get(ln.wrapping_sub(1)).cloned().unwrap_or_default().chars().take(58).collect();
            let c = if main { m } else { a };
            println!("  {:>14} {:>8} {:>5}  {:<60} {}", format!("{}:{}", file, ln), pdur(v), pct(v, if main { total } else { cap_total }), text, cat_split(c, 3));
        }
    };
    show_lines("Lines by the main drone's time (a gap of compute or waiting is booked to the line of the side effect that ends it).", &mut ls, 0);
    show_lines("Lines by main-drone compute + reads.", &mut ls, 2);
    if let Ok(pth) = std::env::var("LINE_TSV") {
        let mut o = String::new();
        for ((file, ln), m, a) in ls.iter() {
            o.push_str(&format!("{}	{}	{:.5}	{:.5}	{:.5}	{:.5}	{:.5}	{:.5}
", file, ln, m[PC_COMPUTE as usize], m[PC_READ as usize], sum(m), a[PC_COMPUTE as usize], a[PC_READ as usize], sum(a)));
        }
        std::fs::write(pth, o).unwrap();
    }
    show_lines("Lines by drone time, all drones.", &mut ls, 1);
    // WASTE_DIAG: main-drone idle right after unlocks and routine switches
    let mut i5: HashMap<String, [f64; 3]> = HashMap::new();
    for o in outs {
        for (k, v) in &o.idle5 {
            let e = i5.entry(k.clone()).or_insert([0.0; 3]);
            for i in 0..3 {
                e[i] += v[i];
            }
        }
    }
    if !i5.is_empty() {
        let mut iv: Vec<_> = i5.into_iter().collect();
        iv.sort_by(|a, b| (b.1[1] + b.1[2]).partial_cmp(&(a.1[1] + a.1[2])).unwrap());
        let tot: f64 = iv.iter().map(|x| x.1[1] + x.1[2]).sum::<f64>() / n;
        println!();
        println!("WASTE_DIAG: main-drone poll/wait in the first 5 s after an unlock (U) or a routine switch (R, from the old routine's last action), mean per run ({:.2}s total, windows overlap):", tot);
        println!("  {:<58} {:>7} {:>8} {:>8} {:>9}", "window", "count", "poll_s", "wait_s", "per_win");
        let mut at: HashMap<String, Vec<(String, f64)>> = HashMap::new();
        for o in outs {
            for ((w, l), v) in &o.idle5_at {
                let e = at.entry(w.clone()).or_default();
                match e.iter_mut().find(|x| &x.0 == l) {
                    Some(x) => x.1 += v,
                    None => e.push((l.clone(), *v)),
                }
            }
        }
        for (k, v) in iv.iter().take(rows_pw()) {
            if (v[1] + v[2]) / n < 0.01 {
                break;
            }
            let kk: String = k.chars().take(58).collect();
            let mut ls = at.remove(k).unwrap_or_default();
            ls.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
            let top: Vec<String> = ls.iter().take(2).map(|x| format!("{} {:.2}s", x.0, x.1 / n)).collect();
            println!("  {:<58} {:>7.2} {:>7.2}s {:>7.2}s {:>8.2}s  {}", kk, v[0] / n, v[1] / n, v[2] / n, (v[1] + v[2]) / v[0], top.join(", "));
        }
    }
}

// ---------------------------------------------------------------------------------------------
// --audit: deep domain-level efficiency diagnostics. Not in the game.
// ---------------------------------------------------------------------------------------------

const AUDIT_CROPS: [&str; 7] = ["grass", "bush", "tree", "carrot", "sunflower", "pumpkin", "cactus"];

fn audit_crop_idx(name: &str) -> Option<usize> {
    match name {
        "grass" => Some(0),
        "bush" => Some(1),
        "tree" => Some(2),
        "carrot" => Some(3),
        "sunflower" => Some(4),
        "pumpkin" => Some(5),
        "cactus" => Some(6),
        _ => None,
    }
}

#[derive(Clone, Default)]
struct CropAudit {
    harvest_ripe: u64,
    harvest_unripe: u64,
    harvest_reroll: u64,
    comp_hits: u64,
    comp_misses: u64,
    comp_miss_empty: u64,
    comp_miss_wrong: u64,
    comp_miss_diff_col: u64,
    comp_miss_unqueried: u64,
    comp_miss_queried: u64,
    comp_miss_other_drone: u64,
    comp_miss_overwritten: u64,
    comp_miss_not_visited: u64,
    comp_miss_ignored: u64,
    tree_adj: u64,
    yield_got: f64,
    yield_pot: f64,
    plants: u64,
    water_sum: f64,
    water_stock_sum: f64,
    dry_with_stock: u64,
    grow_time_sum: f64,
    comp_miss_want: [u64; 4],
}

impl CropAudit {
    fn merge(&mut self, o: &CropAudit) {
        self.harvest_ripe += o.harvest_ripe;
        self.harvest_unripe += o.harvest_unripe;
        self.harvest_reroll += o.harvest_reroll;
        self.comp_hits += o.comp_hits;
        self.comp_misses += o.comp_misses;
        self.comp_miss_empty += o.comp_miss_empty;
        self.comp_miss_wrong += o.comp_miss_wrong;
        self.comp_miss_diff_col += o.comp_miss_diff_col;
        self.comp_miss_unqueried += o.comp_miss_unqueried;
        self.comp_miss_queried += o.comp_miss_queried;
        self.comp_miss_other_drone += o.comp_miss_other_drone;
        self.comp_miss_overwritten += o.comp_miss_overwritten;
        self.comp_miss_not_visited += o.comp_miss_not_visited;
        self.comp_miss_ignored += o.comp_miss_ignored;
        self.tree_adj += o.tree_adj;
        self.yield_got += o.yield_got;
        self.yield_pot += o.yield_pot;
        self.plants += o.plants;
        self.water_sum += o.water_sum;
        self.water_stock_sum += o.water_stock_sum;
        self.dry_with_stock += o.dry_with_stock;
        self.grow_time_sum += o.grow_time_sum;
        for i in 0..4 {
            self.comp_miss_want[i] += o.comp_miss_want[i];
        }
    }
}

#[derive(Clone, Default)]
struct MoveFnAudit {
    prod_n: u64,
    prod_t: f64,
    unripe_n: u64,
    unripe_t: f64,
    ripe_n: u64,
    ripe_t: f64,
    other_n: u64,
    other_t: f64,
}

impl MoveFnAudit {
    fn merge(&mut self, o: &MoveFnAudit) {
        self.prod_n += o.prod_n;
        self.prod_t += o.prod_t;
        self.unripe_n += o.unripe_n;
        self.unripe_t += o.unripe_t;
        self.ripe_n += o.ripe_n;
        self.ripe_t += o.ripe_t;
        self.other_n += o.other_n;
        self.other_t += o.other_t;
    }
}

#[derive(Clone, Default)]
struct MazeAgg {
    count: u64,
    treasures: u64,
    duration: f64,
    explore_t: f64,
    serve_t: f64,
    total_moves: u64,
    sum_nearest_dist: u64,
    sum_finder_dist: u64,
    wrong_drone: u64,
    sum_latency: f64,
    sum_ideal_latency: f64,
    sum_reposition_wait: f64,
    sum_wrong_d_t: f64,
    sum_detour_t: f64,
    sum_lag_t: f64,
    km_cnt: [f64; 17],
    km_cur: [f64; 17],
    km_opt: [f64; 17],
    km_fix: [f64; 17],
    km_home: [f64; 17],
}

impl MazeAgg {
    fn merge(&mut self, o: &MazeAgg) {
        self.count += o.count;
        self.treasures += o.treasures;
        self.duration += o.duration;
        self.explore_t += o.explore_t;
        self.serve_t += o.serve_t;
        self.total_moves += o.total_moves;
        self.sum_nearest_dist += o.sum_nearest_dist;
        self.sum_finder_dist += o.sum_finder_dist;
        self.wrong_drone += o.wrong_drone;
        self.sum_latency += o.sum_latency;
        self.sum_ideal_latency += o.sum_ideal_latency;
        self.sum_reposition_wait += o.sum_reposition_wait;
        for i in 0..17 {
            self.km_cnt[i] += o.km_cnt[i];
            self.km_cur[i] += o.km_cur[i];
            self.km_opt[i] += o.km_opt[i];
            self.km_fix[i] += o.km_fix[i];
            self.km_home[i] += o.km_home[i];
        }
        self.sum_wrong_d_t += o.sum_wrong_d_t;
        self.sum_detour_t += o.sum_detour_t;
        self.sum_lag_t += o.sum_lag_t;
    }
}

struct ActiveMaze {
    size: i32,
    drones: i32,
    corner: (i32, i32),
    start_t: f64,
    first_find_t: Option<f64>,
    last_find_t: f64,
    treasures: u64,
    total_moves: u64,
    treasure_spawn_t: f64,
    reposition_start_t: Option<f64>,
    nearest_dist_at_spawn: i32,
    drone_dists_at_spawn: Vec<i32>,
    drone_moves_since_spawn: Vec<u64>,
    action_sec_at_spawn: f64,
    sum_nearest_dist: u64,
    sum_finder_dist: u64,
    wrong_drone: u64,
    sum_latency: f64,
    sum_ideal_latency: f64,
    sum_reposition_wait: f64,
    sum_wrong_d_t: f64,
    sum_detour_t: f64,
    sum_lag_t: f64,
    km_cnt: [f64; 17],
    km_cur: [f64; 17],
    km_opt: [f64; 17],
    km_fix: [f64; 17],
    km_home: [f64; 17],
    km_hist: std::collections::HashMap<(usize, usize), u32>,
}

const DINO_BUCKETS: usize = 8;
fn dino_bucket_idx(apples: u64) -> usize {
    if apples < 20 { 0 }
    else if apples < 40 { 1 }
    else if apples < 60 { 2 }
    else if apples < 80 { 3 }
    else if apples < 120 { 4 }
    else if apples < 160 { 5 }
    else if apples < 200 { 6 }
    else { 7 }
}

#[derive(Clone, Default)]
struct DinoBucket {
    apples: u64,
    moves: u64,
    sum_manhattan: u64,
    sum_bfs: u64,
    sum_actual: u64,
    time: f64,
    move_time: f64,
    wait_time: f64,
    waits: u64,
    spawns: u64,
}

impl DinoBucket {
    fn merge(&mut self, o: &DinoBucket) {
        self.apples += o.apples;
        self.moves += o.moves;
        self.sum_manhattan += o.sum_manhattan;
        self.sum_bfs += o.sum_bfs;
        self.sum_actual += o.sum_actual;
        self.time += o.time;
        self.move_time += o.move_time;
        self.wait_time += o.wait_time;
        self.waits += o.waits;
        self.spawns += o.spawns;
    }
}

#[derive(Clone, Default)]
struct DinoAgg {
    snakes: u64,
    apples: u64,
    total_moves: u64,
    total_time: f64,
    sum_manhattan: u64,
    sum_bfs: u64,
    sum_actual_moves: u64,
    bones: f64,
    buckets: [DinoBucket; DINO_BUCKETS],
    per_snake: Vec<DinoBucket>,
}

impl DinoAgg {
    fn merge(&mut self, o: &DinoAgg) {
        self.snakes += o.snakes;
        self.apples += o.apples;
        self.total_moves += o.total_moves;
        self.total_time += o.total_time;
        self.sum_manhattan += o.sum_manhattan;
        self.sum_bfs += o.sum_bfs;
        self.sum_actual_moves += o.sum_actual_moves;
        self.bones += o.bones;
        for i in 0..DINO_BUCKETS {
            self.buckets[i].merge(&o.buckets[i]);
        }
        for (i, s) in o.per_snake.iter().enumerate() {
            if self.per_snake.len() <= i {
                self.per_snake.resize_with(i + 1, DinoBucket::default);
            }
            self.per_snake[i].merge(s);
        }
    }
}

struct ActiveDino {
    start_t: f64,
    last_apple_t: f64,
    head_at_spawn: (i32, i32),
    apple_pos: Option<(i32, i32)>,
    next_bfs: Option<u64>,
    moves_since_spawn: u64,
    apples: u64,
    total_moves: u64,
    sum_manhattan: u64,
    sum_bfs: u64,
    sum_actual_moves: u64,
    buckets: [DinoBucket; DINO_BUCKETS],
}

struct PendHarvest {
    crop: Option<usize>,
    poly: bool,
    phase: (i32, bool, i32, i32),
    is_grown: bool,
    is_reroll: bool,
    has_comp: bool,
    comp_miss_empty: bool,
    comp_miss_diff_col: bool,
    comp_queried: bool,
    comp_miss_bucket: u8,
    comp_want_crop: Option<usize>,
    comp_mul: f64,
    sf_count: i32,
    sf_is_max: bool,
    sf_had_incorrect: bool,
    sf_petals: i32,
    is_treasure: bool,
    is_pumpkin: bool,
    is_cactus: bool,
}

struct BoundarySnap {
    unlock: &'static str,
    level: i32,
    time: f64,
    took: f64,
    items_after: Items,
    produced_since: Items,
    /// water tanks poured since the previous unlock, by the crop on the cell
    pours_since: Vec<(&'static str, f64)>,
    /// tank-equivalents decayed from soil since the previous unlock
    decayed_since: f64,
}

#[derive(Clone, Default)]
struct SfPhaseAgg {
    plants: u64,
    ripe: u64,
    boosted: u64,
    lt10: u64,
    not_max: u64,
    poisoned: u64,
    power_got: f64,
    power_lost: f64,
    water_sum: f64,
    grow_sum: f64,
}

impl SfPhaseAgg {
    fn merge(&mut self, o: &SfPhaseAgg) {
        self.plants += o.plants;
        self.ripe += o.ripe;
        self.boosted += o.boosted;
        self.lt10 += o.lt10;
        self.not_max += o.not_max;
        self.poisoned += o.poisoned;
        self.power_got += o.power_got;
        self.power_lost += o.power_lost;
        self.water_sum += o.water_sum;
        self.grow_sum += o.grow_sum;
    }
}

struct Audit {
    produced: Items,
    unlock_spent: Items,
    seed_use_spent: Items,
    /// [0] = pre-polyculture, [1] = post-polyculture
    crops: [[CropAudit; 7]; 2],
    /// phase = (max_drones, poly>0, wx, wy) -> [CropAudit; 4] (grass, bush, tree, carrot)
    phase_crops: HashMap<(i32, bool, i32, i32), [CropAudit; 4]>,
    phase_mixed_mv: HashMap<(i32, bool, i32, i32), (f64, f64)>,
    /// main-drone mixed-farm moves by "phase crop parity": [unripe, ripe, prod, other] seconds
    mixmv: HashMap<String, [f64; 4]>,
    sf_ripe: u64,
    sf_unripe: u64,
    sf_boosted: u64,
    sf_unboosted_lt10: u64,
    sf_unboosted_not_max: u64,
    sf_unboosted_poisoned: u64,
    sf_power_lost: f64,
    sf_by_phase: HashMap<(i32, i32), SfPhaseAgg>,
    acted_on_cell: Vec<bool>,
    t_now: f64,
    cur_leaf: String,
    handoff_pending: Vec<Option<(f64, String)>>,
    handoffs: HashMap<String, [f64; 2]>,
    cell_last_drone: Vec<usize>,
    cell_last_phase: (i32, bool, i32, i32),
    fn_cache: FxMap<usize, String>,
    ho_cells: HashMap<(i32, i32), (String, Option<(String, String, &'static str, bool, f64, String, f64, usize)>)>,
    move_main: HashMap<String, MoveFnAudit>,
    move_all: HashMap<String, MoveFnAudit>,
    active_maze: Option<ActiveMaze>,
    mazes: HashMap<(i32, i32), MazeAgg>,
    active_dino: Option<ActiveDino>,
    dino: DinoAgg,
    pumpkin_dead: u64,
    pumpkin_merges: u64,
    pumpkin_yield_cells: u64,
    pumpkin_by_size: HashMap<i32, (u64, u64, u64)>,
    pumpkin_by_phase: HashMap<(i32, i32), (u64, u64, u64, f64, f64)>,
    cactus_harvests: u64,
    cactus_swaps: u64,
    cactus_by_size: HashMap<i32, (u64, u64, f64, f64)>,
    poly_time: Option<f64>,
    produced_pre: Items,
    unlock_spent_pre: Items,
    seed_use_spent_pre: Items,
    pend_harvest: Option<PendHarvest>,
    boundaries: Vec<BoundarySnap>,
    last_boundary_time: f64,
    last_boundary_produced: Items,
    water_decayed: f64,
    water_pours: HashMap<(i32, i32, &'static str), [f64; 7]>,
    dry_harvests: HashMap<(i32, i32, &'static str), [f64; 4]>,
    ripe_waits: HashMap<(i32, i32, &'static str), [f64; 4]>,
    pour_since: HashMap<&'static str, f64>,
    decayed_at_boundary: f64,
    /// WASTE_DIAG: what is destroying entities right now ("" = a harvest or nothing)
    kill_cause: &'static str,
    /// WASTE_DIAG: the innermost function of the side effect being applied
    kill_fn: String,
    /// WASTE_DIAG: drone-planted growables destroyed unharvested, by (stretch, cause@function,
    /// drones, size, crop): [count, age s, ripe, water tanks, actions s (plant + pours), age < 1 s,
    /// age < 3.5 s]
    waste: HashMap<(String, String, i32, i32, &'static str), [f64; 7]>,
    /// WATER_DIAG: soil water decayed (tanks) by (drones, size, state)
    wd_evap: HashMap<(i32, i32, String), f64>,
    /// WATER_DIAG: poured-harvest zero-speedup stats by (drones, size, crop):
    /// [harv, tanks, zero_spd_tanks, eaten_tanks, sum_ripe_wait, sum_dt_saved]
    wd_zero: HashMap<(i32, i32, &'static str), [f64; 6]>,
}

struct AuditOut {
    elapsed: f64,
    ast_nodes: Option<usize>,
    poly_time: Option<f64>,
    produced: Items,
    unlock_spent: Items,
    seed_use_spent: Items,
    produced_pre: Items,
    unlock_spent_pre: Items,
    seed_use_spent_pre: Items,
    end_items: Items,
    water_decayed: f64,
    water_pours: Vec<((i32, i32, &'static str), [f64; 7])>,
    dry_harvests: Vec<((i32, i32, &'static str), [f64; 4])>,
    ripe_waits: Vec<((i32, i32, &'static str), [f64; 4])>,
    waste: Vec<((String, String, i32, i32, &'static str), [f64; 7])>,
    wd_evap: Vec<((i32, i32, String), f64)>,
    wd_zero: Vec<((i32, i32, &'static str), [f64; 6])>,
    handoffs: Vec<(String, [f64; 2])>,
    boundaries: Vec<BoundarySnap>,
    crops: [[CropAudit; 7]; 2],
    phase_crops: Vec<((i32, bool, i32, i32), [CropAudit; 4])>,
    phase_mixed_mv: Vec<((i32, bool, i32, i32), (f64, f64))>,
    mixmv: Vec<(String, [f64; 4])>,
    sf_ripe: u64,
    sf_unripe: u64,
    sf_boosted: u64,
    sf_unboosted_lt10: u64,
    sf_unboosted_not_max: u64,
    sf_unboosted_poisoned: u64,
    sf_power_lost: f64,
    sf_by_phase: Vec<((i32, i32), SfPhaseAgg)>,
    move_main: Vec<(String, MoveFnAudit)>,
    move_all: Vec<(String, MoveFnAudit)>,
    mazes: Vec<((i32, i32), MazeAgg)>,
    dino: DinoAgg,
    pumpkin_dead: u64,
    pumpkin_merges: u64,
    pumpkin_yield_cells: u64,
    pumpkin_by_size: Vec<(i32, (u64, u64, u64))>,
    pumpkin_by_phase: Vec<((i32, i32), (u64, u64, u64, f64, f64))>,
    cactus_harvests: u64,
    cactus_swaps: u64,
    cactus_by_size: Vec<(i32, (u64, u64, f64, f64))>,
    cactus_rounds_by_size: Vec<(i32, CactRoundAgg)>,
}

impl Audit {
    fn new() -> Audit {
        Audit {
            produced: empty_items(),
            unlock_spent: empty_items(),
            seed_use_spent: empty_items(),
            crops: std::array::from_fn(|_| std::array::from_fn(|_| CropAudit::default())),
            phase_crops: HashMap::new(),
            phase_mixed_mv: HashMap::new(),
            mixmv: HashMap::new(),
            sf_ripe: 0,
            sf_unripe: 0,
            sf_boosted: 0,
            sf_unboosted_lt10: 0,
            sf_unboosted_not_max: 0,
            sf_unboosted_poisoned: 0,
            sf_power_lost: 0.0,
            sf_by_phase: HashMap::new(),
            acted_on_cell: Vec::new(),
            t_now: 0.0,
            cur_leaf: String::new(),
            handoff_pending: Vec::new(),
            handoffs: HashMap::new(),
            cell_last_drone: Vec::new(),
            cell_last_phase: (0, false, 0, 0),
            fn_cache: FxMap::default(),
            ho_cells: HashMap::new(),
            move_main: HashMap::new(),
            move_all: HashMap::new(),
            active_maze: None,
            mazes: HashMap::new(),
            active_dino: None,
            dino: DinoAgg::default(),
            pumpkin_dead: 0,
            pumpkin_merges: 0,
            pumpkin_yield_cells: 0,
            pumpkin_by_size: HashMap::new(),
            pumpkin_by_phase: HashMap::new(),
            cactus_harvests: 0,
            cactus_swaps: 0,
            cactus_by_size: HashMap::new(),
            poly_time: None,
            produced_pre: empty_items(),
            unlock_spent_pre: empty_items(),
            seed_use_spent_pre: empty_items(),
            pend_harvest: None,
            boundaries: Vec::new(),
            last_boundary_time: 0.0,
            last_boundary_produced: empty_items(),
            water_decayed: 0.0,
            water_pours: HashMap::new(),
            dry_harvests: HashMap::new(),
            ripe_waits: HashMap::new(),
            kill_cause: "",
            kill_fn: String::new(),
            waste: HashMap::new(),
            wd_evap: HashMap::new(),
            wd_zero: HashMap::new(),
            pour_since: HashMap::new(),
            decayed_at_boundary: 0.0,
        }
    }
    fn mark_acted(&mut self, di: usize) {
        if let Some(Some((t0, job))) = self.handoff_pending.get_mut(di).map(|x| x.take()) {
            let key = if job == self.cur_leaf { job } else { format!("{} > {}", job, self.cur_leaf) };
            let e = self.handoffs.entry(key).or_insert([0.0; 2]);
            e[0] += 1.0;
            e[1] += self.t_now - t0;
        }
        if self.acted_on_cell.len() <= di {
            self.acted_on_cell.resize(di + 1, false);
        }
        self.acted_on_cell[di] = true;
    }
    fn routine_fn(&mut self, st: &StRef) -> String {
        const SKIP: [&str; 8] = ["run_plan", "farm", "mixed_round", "weird_round", "with_seeds", "all_drones_v", "spawn_node", "spawn_node_v"];
        let b = st.borrow();
        if let Some(vm) = &b.program {
            for f in vm.frames.iter() {
                if let Some(n) = f.code.root.upgrade() {
                    if let NK::Function { name, .. } = &n.kind {
                        if !SKIP.contains(&&**name) {
                            return name.to_string();
                        }
                    }
                }
            }
        }
        "?".to_string()
    }
    fn leaf_fn(&mut self, st: &StRef) -> String {
        let b = st.borrow();
        if let Some(vm) = &b.program {
            if let Some(f) = vm.frames.last() {
                let key = Rc::as_ptr(&f.code) as usize;
                if let Some(n) = self.fn_cache.get(&key) {
                    return n.clone();
                }
                let name = match f.code.root.upgrade() {
                    Some(n) => match &n.kind {
                        NK::Function { name, .. } => name.to_string(),
                        _ => format!("<{}.py>", n.file.name),
                    },
                    None => "?".to_string(),
                };
                self.fn_cache.insert(key, name.clone());
                return name;
            }
        }
        "?".to_string()
    }
    fn dino_start(&mut self, t: f64, head: (i32, i32), next_apple: (i32, i32)) {
        self.active_dino = Some(ActiveDino {
            start_t: t,
            last_apple_t: t,
            head_at_spawn: head,
            apple_pos: Some(next_apple),
            next_bfs: None,
            moves_since_spawn: 0,
            apples: 0,
            total_moves: 0,
            sum_manhattan: 0,
            sum_bfs: 0,
            sum_actual_moves: 0,
            buckets: std::array::from_fn(|_| DinoBucket::default()),
        });
    }
    fn dino_move_apple(&mut self, t: f64, move_dt: f64, on_apple: bool, new_pos: (i32, i32), next_apple: Option<(i32, i32)>) {
        if let Some(d) = &mut self.active_dino {
            if let Ok(path) = std::env::var("DINO_PATH") {
                use std::io::Write;
                let line = format!("{}\t{}\t{}\t{}\t{}\n", d.apples, new_pos.0, new_pos.1, on_apple as i32, match next_apple { Some(a) => format!("{}\t{}", a.0, a.1), None => "-1\t-1".into() });
                if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&path) {
                    let _ = f.write_all(line.as_bytes());
                }
            }
            d.total_moves += 1;
            let bi = dino_bucket_idx(d.apples);
            d.buckets[bi].moves += 1;
            d.buckets[bi].move_time += move_dt;
            if on_apple {
                d.buckets[bi].apples += 1;
                d.buckets[bi].time += (t - d.last_apple_t).max(0.0);
                d.last_apple_t = t;
                if d.apples > 0 {
                    if let Some(ap) = d.apple_pos {
                        let md = ((ap.0 - d.head_at_spawn.0).abs() + (ap.1 - d.head_at_spawn.1).abs()) as u64;
                        let bd = d.next_bfs.unwrap_or(md).max(md);
                        d.sum_manhattan += md;
                        d.sum_bfs += bd;
                        d.sum_actual_moves += d.moves_since_spawn;
                        d.buckets[bi].sum_manhattan += md;
                        d.buckets[bi].sum_bfs += bd;
                        d.buckets[bi].sum_actual += d.moves_since_spawn;
                        if let Ok(path) = std::env::var("DINO_TRACE") {
                            use std::io::Write;
                            let line = format!("{:?}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{:.3}\n", std::thread::current().id(), d.start_t, d.apples, d.head_at_spawn.0, d.head_at_spawn.1, ap.0, ap.1, bd, d.moves_since_spawn, t - d.start_t);
                            if let Ok(mut f) = std::fs::OpenOptions::new().create(true).append(true).open(&path) {
                                let _ = f.write_all(line.as_bytes());
                            }
                        }
                    }
                }
                d.apples += 1;
                d.head_at_spawn = new_pos;
                d.apple_pos = next_apple;
                d.next_bfs = None;
                d.moves_since_spawn = 1;
            } else {
                d.moves_since_spawn += 1;
            }
        }
    }
    fn dino_end(&mut self, t: f64, bones: f64) {
        if let Some(mut d) = self.active_dino.take() {
            let bi = dino_bucket_idx(d.apples);
            d.buckets[bi].time += (t - d.last_apple_t).max(0.0);
            if d.apples > 0 {
                let idx = self.dino.snakes as usize;
                if self.dino.per_snake.len() <= idx {
                    self.dino.per_snake.resize_with(idx + 1, DinoBucket::default);
                }
                let s = &mut self.dino.per_snake[idx];
                s.apples += d.apples;
                s.moves += d.total_moves;
                s.sum_manhattan += d.sum_manhattan;
                s.sum_bfs += d.sum_bfs;
                s.sum_actual += d.sum_actual_moves;
                s.time += (t - d.start_t).max(0.0);
                s.move_time += d.buckets.iter().map(|b| b.move_time).sum::<f64>();
                self.dino.snakes += 1;
            }
            self.dino.apples += d.apples;
            self.dino.total_moves += d.total_moves;
            self.dino.total_time += (t - d.start_t).max(0.0);
            self.dino.sum_manhattan += d.sum_manhattan;
            self.dino.sum_bfs += d.sum_bfs;
            self.dino.sum_actual_moves += d.sum_actual_moves;
            self.dino.bones += bones;
            for i in 0..DINO_BUCKETS {
                self.dino.buckets[i].merge(&d.buckets[i]);
            }
        }
    }
}

impl Sim {
    fn audit_phase(&self) -> (i32, bool, i32, i32) {
        (self.max_drones(), self.num_unlocked("polyculture") > 0, self.wx, self.wy)
    }

    fn audit_maze_bfs(&self, corner: (i32, i32), size: i32, goal: (i32, i32)) -> Vec<i32> {
        let sz = size as usize;
        let mut dist = vec![-1i32; sz * sz];
        let gx = goal.0 - corner.0;
        let gy = goal.1 - corner.1;
        if gx < 0 || gy < 0 || gx >= size || gy >= size {
            return dist;
        }
        let mut q = VecDeque::new();
        let gi = (gx + gy * size) as usize;
        dist[gi] = 0;
        q.push_back((gx, gy));
        while let Some((cx, cy)) = q.pop_front() {
            let d0 = dist[(cx + cy * size) as usize];
            let walls = match self.entity_at(corner.0 + cx, corner.1 + cy) {
                Some(e) => *e.borrow().walls.borrow(),
                None => [true; 4],
            };
            for dir in 0..4usize {
                if walls[dir] {
                    continue;
                }
                let nx = cx + DIRS[dir].0;
                let ny = cy + DIRS[dir].1;
                if nx >= 0 && ny >= 0 && nx < size && ny < size {
                    let ni = (nx + ny * size) as usize;
                    if dist[ni] == -1 {
                        dist[ni] = d0 + 1;
                        q.push_back((nx, ny));
                    }
                }
            }
        }
        dist
    }

    fn audit_kmed(&self, corner: (i32, i32), size: i32, prev: (i32, i32), homes: &Vec<usize>) -> Option<(usize, f64, f64, f64, f64)> {
        let n = (size * size) as usize;
        let mut dm = vec![0i32; n * n];
        for s in 0..n {
            let b = self.audit_maze_bfs(corner, size, (corner.0 + (s as i32) % size, corner.1 + (s as i32) / size));
            for c in 0..n {
                dm[s * n + c] = if b[c] < 0 { 999 } else { b[c] };
            }
        }
        let mut pos: Vec<usize> = vec![];
        for dr in self.drones.iter().flatten() {
            let lx = dr.x - corner.0;
            let ly = dr.y - corner.1;
            if lx >= 0 && ly >= 0 && lx < size && ly < size {
                pos.push((lx + ly * size) as usize);
            }
        }
        let k = pos.len();
        if k == 0 {
            return None;
        }
        let cost = |p: &Vec<usize>| -> f64 {
            let mut t = 0i64;
            for c in 0..n {
                let mut b = i32::MAX;
                for &q in p.iter() {
                    let v = dm[q * n + c];
                    if v < b {
                        b = v;
                    }
                }
                t += b as i64;
            }
            t as f64 / n as f64
        };
        let ec = cost(&pos);
        let pi = ((prev.0 - corner.0) + (prev.1 - corner.1) * size) as usize;
        let fixed = pos.iter().position(|&q| q == pi);
        let mut res = [ec, ec];
        for pass in 0..2 {
        let mut best = pos.clone();
        let mut bc = ec;
        loop {
            let mut imp = false;
            for i in 0..k {
                if pass == 1 && Some(i) == fixed {
                    continue;
                }
                for cand in 0..n {
                    let old = best[i];
                    if cand == old {
                        continue;
                    }
                    best[i] = cand;
                    let c = cost(&best);
                    if c < bc - 1e-9 {
                        bc = c;
                        imp = true;
                    } else {
                        best[i] = old;
                    }
                }
            }
            if !imp {
                break;
            }
        }
        res[pass] = bc;
        }
        let eh = if homes.len() == k { cost(homes) } else { ec };
        Some((k, ec, res[0], res[1], eh))
    }

    fn audit_maze_record_dists(&self, corner: (i32, i32), size: i32, goal: (i32, i32)) -> (i32, Vec<i32>) {
        let bfs = self.audit_maze_bfs(corner, size, goal);
        let mut dd = vec![-1i32; self.drones.len()];
        let mut best = i32::MAX;
        for (i, dr) in self.drones.iter().enumerate() {
            if let Some(d) = dr {
                let lx = d.x - corner.0;
                let ly = d.y - corner.1;
                if lx >= 0 && ly >= 0 && lx < size && ly < size {
                    let v = bfs[(lx + ly * size) as usize];
                    dd[i] = v;
                    if v >= 0 && v < best {
                        best = v;
                    }
                }
            }
        }
        (if best == i32::MAX { -1 } else { best }, dd)
    }

    fn audit_maze_start(&mut self, corner: (i32, i32), size: i32, goal: (i32, i32)) {
        self.audit_maze_end();
        let t = dur_seconds(self.current_time);
        let (nearest, dd) = self.audit_maze_record_dists(corner, size, goal);
        let act = ACTION_OPS * dur_seconds(self.op_duration);
        let drones = self.max_drones();
        if let Some(a) = &mut self.audit {
            a.active_maze = Some(ActiveMaze {
                size,
                drones,
                corner,
                start_t: t,
                first_find_t: None,
                last_find_t: t,
                treasures: 0,
                total_moves: 0,
                treasure_spawn_t: t,
                reposition_start_t: None,
                nearest_dist_at_spawn: nearest,
                drone_dists_at_spawn: dd,
                drone_moves_since_spawn: vec![0; self.drones.len()],
                action_sec_at_spawn: act,
                sum_nearest_dist: 0,
                sum_finder_dist: 0,
                wrong_drone: 0,
                sum_latency: 0.0,
                sum_ideal_latency: 0.0,
                sum_reposition_wait: 0.0,
                sum_wrong_d_t: 0.0,
                sum_detour_t: 0.0,
                sum_lag_t: 0.0,
                km_cnt: [0.0; 17],
                km_cur: [0.0; 17],
                km_opt: [0.0; 17],
                km_fix: [0.0; 17],
                km_home: [0.0; 17],
                km_hist: std::collections::HashMap::new(),
            });
        }
    }

    fn audit_maze_spawn(&mut self, goal: (i32, i32), prev: (i32, i32)) {
        let info = self.audit.as_ref().and_then(|a| a.active_maze.as_ref().map(|m| (m.corner, m.size)));
        let Some((corner, size)) = info else { return };
        let t = dur_seconds(self.current_time);
        let (nearest, dd) = self.audit_maze_record_dists(corner, size, goal);
        let act = ACTION_OPS * dur_seconds(self.op_duration);
        let ndr = self.drones.len();
        let km_do = std::env::var("MAZE_KMED").is_ok()
            && self.audit.as_ref().and_then(|a| a.active_maze.as_ref()).map_or(false, |m| m.treasures % 4 == 1);
        if km_do {
            let mut slots: Vec<(usize, usize)> = vec![];
            for (si, dr) in self.drones.iter().enumerate() {
                if let Some(dr) = dr {
                    let lx = dr.x - corner.0;
                    let ly = dr.y - corner.1;
                    if lx >= 0 && ly >= 0 && lx < size && ly < size {
                        slots.push((si, (lx + ly * size) as usize));
                    }
                }
            }
            let pi = ((prev.0 - corner.0) + (prev.1 - corner.1) * size) as usize;
            let mut homes: Vec<usize> = vec![];
            if let Some(m) = self.audit.as_mut().and_then(|a| a.active_maze.as_mut()) {
                for &(si, p) in slots.iter() {
                    if p == pi {
                        homes.push(p);
                    } else {
                        let mut best = p;
                        let mut bc = 0u32;
                        for (&(s2, q), &c) in m.km_hist.iter() {
                            if s2 == si && c > bc {
                                bc = c;
                                best = q;
                            }
                        }
                        homes.push(best);
                    }
                }
                for &(si, p) in slots.iter() {
                    *m.km_hist.entry((si, p)).or_insert(0) += 1;
                }
            }
            if let Some((k, ec, eo, ef, eh)) = self.audit_kmed(corner, size, prev, &homes) {
                if let Some(m) = self.audit.as_mut().and_then(|a| a.active_maze.as_mut()) {
                    let k = if k >= 8 { 8 + ((m.treasures / 40) as usize).min(8) } else { k };
                    m.km_cnt[k] += 1.0;
                    m.km_cur[k] += ec;
                    m.km_opt[k] += eo;
                    m.km_fix[k] += ef;
                    m.km_home[k] += eh;
                }
            }
        }
        if let Some(a) = &mut self.audit {
            if let Some(m) = &mut a.active_maze {
                if let Some(rs) = m.reposition_start_t.take() {
                    m.sum_reposition_wait += (t - rs).max(0.0);
                }
                m.treasure_spawn_t = t;
                m.nearest_dist_at_spawn = nearest;
                m.drone_dists_at_spawn = dd;
                m.drone_moves_since_spawn = vec![0; ndr];
                m.action_sec_at_spawn = act;
            }
        }
    }

    fn audit_maze_find(&mut self, di: usize) {
        let t = dur_seconds(self.current_time);
        if let Some(a) = &mut self.audit {
            if let Some(m) = &mut a.active_maze {
                m.treasures += 1;
                if m.first_find_t.is_none() {
                    m.first_find_t = Some(t);
                    if m.size >= 16 && std::env::var("MAZE_TRACE").is_ok() {
                        eprintln!("MZT {:.3} {:.3} di={} nd=0 fd=0 mv=0 lat=0 ideal=0 wr=0 det=0 lag=0 first=1", t, t - m.start_t, di);
                    }
                } else if m.nearest_dist_at_spawn >= 0 {
                    // Only count serving stats after the initial explore treasure
                    let nd = m.nearest_dist_at_spawn as u64;
                    let fd = m.drone_dists_at_spawn.get(di).copied().unwrap_or(-1);
                    let fmv = m.drone_moves_since_spawn.get(di).copied().unwrap_or(0);
                    m.sum_nearest_dist += nd;
                    let act = m.action_sec_at_spawn;
                    let lat = (t - m.treasure_spawn_t).max(0.0);
                    let ideal = (nd as f64 + 1.0) * act;
                    m.sum_latency += lat;
                    m.sum_ideal_latency += ideal;
                    if fd >= 0 {
                        let fdu = fd as u64;
                        m.sum_finder_dist += fdu;
                        if fd > m.nearest_dist_at_spawn {
                            m.wrong_drone += 1;
                        }
                        let wrong_t = ((fd - m.nearest_dist_at_spawn).max(0) as f64) * act;
                        let detour_t = ((fmv as i64 - fdu as i64).max(0) as f64) * act;
                        let lag_t = (lat - ideal - wrong_t - detour_t).max(0.0);
                        if m.size >= 16 && std::env::var("MAZE_TRACE").is_ok() {
                            eprintln!("MZT {:.3} {:.3} di={} nd={} fd={} mv={} lat={:.3} ideal={:.3} wr={:.3} det={:.3} lag={:.3}", t, t - m.start_t, di, nd, fd, fmv, lat, ideal, wrong_t, detour_t, lag_t);
                        }
                        m.sum_wrong_d_t += wrong_t;
                        m.sum_detour_t += detour_t;
                        m.sum_lag_t += lag_t;
                    }
                }
                m.last_find_t = t;
                m.reposition_start_t = Some(t);
            }
        }
    }

    fn audit_maze_end(&mut self) {
        let t = dur_seconds(self.current_time);
        if let Some(a) = &mut self.audit {
            if let Some(m) = a.active_maze.take() {
                let agg = a.mazes.entry((m.size, m.drones)).or_default();
                agg.count += 1;
                agg.treasures += m.treasures;
                agg.duration += (t - m.start_t).max(0.0);
                if let Some(ft) = m.first_find_t {
                    agg.explore_t += (ft - m.start_t).max(0.0);
                    agg.serve_t += (m.last_find_t - ft).max(0.0);
                }
                agg.total_moves += m.total_moves;
                agg.sum_nearest_dist += m.sum_nearest_dist;
                agg.sum_finder_dist += m.sum_finder_dist;
                agg.wrong_drone += m.wrong_drone;
                agg.sum_latency += m.sum_latency;
                agg.sum_ideal_latency += m.sum_ideal_latency;
                agg.sum_reposition_wait += m.sum_reposition_wait;
                for i in 0..17 {
                    agg.km_cnt[i] += m.km_cnt[i];
                    agg.km_cur[i] += m.km_cur[i];
                    agg.km_opt[i] += m.km_opt[i];
                    agg.km_fix[i] += m.km_fix[i];
                    agg.km_home[i] += m.km_home[i];
                }
                agg.sum_wrong_d_t += m.sum_wrong_d_t;
                agg.sum_detour_t += m.sum_detour_t;
                agg.sum_lag_t += m.sum_lag_t;
            }
        }
    }

    fn audit_mark_cell_visit(&mut self, di: usize, pos: (i32, i32)) {
        let phase = self.audit_phase();
        let ncells = (self.wx * self.wy) as usize;
        let ci = self.idx(pos.0, pos.1);
        if let Some(a) = &mut self.audit {
            if a.cell_last_phase != phase || a.cell_last_drone.len() != ncells {
                a.cell_last_phase = phase;
                a.cell_last_drone = vec![usize::MAX; ncells];
            }
            if ci < a.cell_last_drone.len() {
                a.cell_last_drone[ci] = di;
            }
        }
        // Mark any live plant within Manhattan 1..=3 whose companion_pos == pos and planted_by == di
        if phase.1 {
            for dx in -3..=3i32 {
                let rem = 3 - dx.abs();
                for dy in -rem..=rem {
                    if dx == 0 && dy == 0 {
                        continue;
                    }
                    let (nx, ny) = self.wrap(pos.0 + dx, pos.1 + dy);
                    if let Some(ent) = self.entity_at(nx, ny) {
                        let mut b = ent.borrow_mut();
                        if b.companion_pos == pos && b.planted_by == di {
                            b.comp_visited_by_owner = true;
                        }
                    }
                }
            }
        }
    }

    fn audit_mark_comp_match(&mut self, pos: (i32, i32), new_name: &str) {
        if self.num_unlocked("polyculture") <= 0 {
            return;
        }
        for dx in -3..=3i32 {
            let rem = 3 - dx.abs();
            for dy in -rem..=rem {
                if dx == 0 && dy == 0 {
                    continue;
                }
                let (nx, ny) = self.wrap(pos.0 + dx, pos.1 + dy);
                if let Some(ent) = self.entity_at(nx, ny) {
                    let mut b = ent.borrow_mut();
                    if b.companion_pos == pos && b.companion_type == new_name {
                        b.comp_ever_matched = true;
                    }
                }
            }
        }
    }

    fn audit_on_move(&mut self, di: usize, old_pos: (i32, i32), new_pos: (i32, i32), ops: f64) {
        self.audit_mark_cell_visit(di, new_pos);
        let dt = ops * dur_seconds(self.op_duration);
        let main = di == self.main_drone_id;
        let phase = self.audit_phase();
        let st = self.state(di);
        let cell_name: &'static str = match self.entity_at(old_pos.0, old_pos.1) {
            Some(e) => e.borrow().so.name,
            None => "-",
        };
        let cell_state = match self.entity_at(old_pos.0, old_pos.1) {
            Some(e) => {
                let b = e.borrow();
                if is_growable(b.class) {
                    if b.is_grown { 1u8 } else { 2u8 }
                } else {
                    0u8
                }
            }
            None => 0u8,
        };
        if let Some(a) = &mut self.audit {
            if let Some(m) = &mut a.active_maze {
                m.total_moves += 1;
                if m.drone_moves_since_spawn.len() <= di {
                    m.drone_moves_since_spawn.resize(di + 1, 0);
                }
                m.drone_moves_since_spawn[di] += 1;
            }
            if a.acted_on_cell.len() <= di {
                a.acted_on_cell.resize(di + 1, false);
            }
            let acted = a.acted_on_cell[di];
            a.acted_on_cell[di] = false;
            let fname = a.leaf_fn(&st);
            let mut book = |map: &mut HashMap<String, MoveFnAudit>| {
                let e = map.entry(fname.clone()).or_default();
                if acted {
                    e.prod_n += 1;
                    e.prod_t += dt;
                } else if cell_state == 2 {
                    e.unripe_n += 1;
                    e.unripe_t += dt;
                } else if cell_state == 1 {
                    e.ripe_n += 1;
                    e.ripe_t += dt;
                } else {
                    e.other_n += 1;
                    e.other_t += dt;
                }
            };
            book(&mut a.move_all);
            if main {
                book(&mut a.move_main);
            }
            if main && (fname == "mixed_ham" || fname == "mixed_job" || fname == "mixed_blk") {
                let key = format!("{}d {} {}x{} {:<9} {}", phase.0, if phase.1 { "poly" } else { "pre " }, phase.2, phase.3, cell_name, (old_pos.0 + old_pos.1) % 2);
                let mm = a.mixmv.entry(key).or_default();
                let slot = if acted { 2 } else if cell_state == 2 { 0 } else if cell_state == 1 { 1 } else { 3 };
                mm[slot] += dt;
            }
            if fname == "mixed_ham" || fname == "mixed_job" || fname == "mixed_blk" {
                let pm = a.phase_mixed_mv.entry(phase).or_default();
                pm.1 += dt;
                if !acted && cell_state == 2 {
                    pm.0 += dt;
                }
            }
        }
    }

    fn audit_on_plant(&mut self, di: usize, name: &'static str, cost: &Items, e: &E) {
        let phase = self.audit_phase();
        let poly_i = if phase.1 { 1 } else { 0 };
        let now = self.current_time;
        let (x, y, gt, has_comp_flag) = {
            let mut b = e.borrow_mut();
            b.planted_by = di;
            b.aw_t = now;
            (b.x, b.y, dur_seconds(b.grow_time), b.so.companion)
        };
        if has_comp_flag && self.has_companion(e) {
            e.borrow_mut().comp_ever_matched = true;
        }
        self.audit_mark_cell_visit(di, (x, y));
        self.audit_mark_comp_match((x, y), name);
        let tree_adj = name == "tree" && self.neighbors(x, y).iter().flatten().any(|nb| nb.borrow().so.name == "tree");
        let w = self.cells[self.idx(x, y)].water_volume;
        let wstock = self.items[item_id("water")];
        if let Some(a) = &mut self.audit {
            a.mark_acted(di);
            for (s, c) in a.seed_use_spent.iter_mut().zip(cost.iter()) {
                *s += *c;
            }
            if a.poly_time.is_none() {
                for (s, c) in a.seed_use_spent_pre.iter_mut().zip(cost.iter()) {
                    *s += *c;
                }
            }
            if name == "pumpkin" {
                a.pumpkin_by_size.entry(phase.2).or_default().1 += 1;
                let pp = a.pumpkin_by_phase.entry((phase.2, phase.0)).or_default();
                pp.1 += 1;
                pp.3 += w;
                pp.4 += gt;
            }
            if name == "sunflower" {
                let sp = a.sf_by_phase.entry((phase.2, phase.0)).or_default();
                sp.plants += 1;
                sp.water_sum += w;
                sp.grow_sum += gt;
            }
            if let Some(ci) = audit_crop_idx(name) {
                let rec = |ca: &mut CropAudit| {
                    ca.plants += 1;
                    if tree_adj {
                        ca.tree_adj += 1;
                    }
                    ca.water_sum += w;
                    ca.water_stock_sum += wstock;
                    if w < 0.5 && wstock >= 1.0 {
                        ca.dry_with_stock += 1;
                    }
                    ca.grow_time_sum += gt;
                };
                rec(&mut a.crops[poly_i][ci]);
                if ci < 4 {
                    let pc = a.phase_crops.entry(phase).or_insert_with(|| std::array::from_fn(|_| CropAudit::default()));
                    rec(&mut pc[ci]);
                }
            }
        }
    }

    /// WASTE_DIAG: what destroys entities until the next call ("" = nothing / a ripe harvest)
    fn kill_cause(&mut self, c: &'static str) {
        if let Some(a) = &mut self.audit {
            a.kill_cause = c;
        }
    }

    /// WASTE_DIAG: a drone-planted growable is freed by something other than its harvest
    fn audit_on_destroy(&mut self, e: &E) {
        let cause = self.audit.as_ref().unwrap().kill_cause;
        let (class, name, planted_by, aw_t, aw_w, aw_p, ripe) = {
            let b = e.borrow();
            (b.class, b.so.name, b.planted_by, b.aw_t, b.aw_w, b.aw_p, b.is_grown)
        };
        if cause.is_empty() || planted_by == usize::MAX || !is_growable(class) {
            return;
        }
        let age = dur_seconds(self.current_time - aw_t);
        let act_s = (1.0 + aw_p as f64) * ACTION_OPS * self.tweak.action_scale() * dur_seconds(self.op_duration);
        let (md, ws) = (self.max_drones(), self.wx);
        let a = self.audit.as_mut().unwrap();
        let label = match a.boundaries.last() {
            Some(b) if cause == "expand" => format!("{} {}", to_upper_snake(b.unlock), b.level),
            Some(b) => format!("after {} {}", to_upper_snake(b.unlock), b.level),
            None => "start".to_string(),
        };
        // an unripe harvest within 0.1 s of planting is a deliberate companion re-roll
        let c = if cause == "unripe_harvest" && age < 0.1 { "reroll" } else { cause };
        let key = format!("{}@{}", c, a.kill_fn);
        let r = a.waste.entry((label, key, md, ws, name)).or_insert([0.0; 7]);
        r[0] += 1.0;
        r[1] += age;
        r[2] += ripe as u8 as f64;
        r[3] += aw_w as f64;
        r[4] += act_s;
        r[5] += (age < 1.0) as u8 as f64;
        r[6] += (age < 3.5) as u8 as f64;
    }

    fn audit_before_harvest(&mut self, di: usize, e: &E) {
        let phase = self.audit_phase();
        let (name, class, x, y, is_grown, grown_pct, has_comp_flag, comp_pos, comp_type, comp_queried, planted_by, comp_ever, comp_vis, petals) = {
            let b = e.borrow();
            (b.so.name, b.class, b.x, b.y, b.is_grown, b.grown_percent, b.so.companion, b.companion_pos, b.companion_type, b.comp_queried, b.planted_by, b.comp_ever_matched, b.comp_visited_by_owner, b.number)
        };
        let is_reroll = !is_grown && grown_pct < 0.05 && (self.current_time - e.borrow().grow_start) < dur_from_seconds(0.05);
        let has_comp = has_comp_flag && self.has_companion(e);
        let comp_miss_empty = has_comp_flag && !has_comp && self.entity_or_null(comp_pos.0, comp_pos.1).is_none();
        let comp_miss_diff_col = has_comp_flag && !has_comp && comp_pos.0 != x;
        let comp_miss_bucket = if !has_comp_flag || has_comp {
            0u8
        } else if !comp_queried {
            1u8 // unqueried
        } else {
            let cidx = self.idx(comp_pos.0, comp_pos.1);
            let owner = if planted_by != usize::MAX { planted_by } else { di };
            let last_v = self.audit.as_ref().and_then(|a| a.cell_last_drone.get(cidx).copied()).unwrap_or(usize::MAX);
            if last_v != usize::MAX && last_v != owner {
                2u8 // other drone's territory
            } else if comp_ever {
                3u8 // matched earlier then overwritten
            } else if !comp_vis {
                4u8 // owner never visited comp_pos after planting
            } else {
                5u8 // owner visited comp_pos yet never planted companion
            }
        };
        if is_grown && has_comp_flag && phase.1 && std::env::var("CDIAG").is_ok() {
            let (tn, tg, tpb) = match self.entity_or_null(comp_pos.0, comp_pos.1) {
                Some(t) => { let tb = t.borrow(); (tb.so.name, tb.is_grown, tb.planted_by) }
                None => ("none", false, usize::MAX),
            };
            let mut dx = comp_pos.0 - x; let mut dy = comp_pos.1 - y;
            if dx > self.wx / 2 { dx -= self.wx } if dx < -self.wx / 2 { dx += self.wx }
            if dy > self.wy / 2 { dy -= self.wy } if dy < -self.wy / 2 { dy += self.wy }
            let age = dur_seconds(self.current_time - e.borrow().grow_start);
            let lastu = self.audit.as_ref().and_then(|a| a.boundaries.last()).map(|b| format!("{}{}", b.unlock, b.level)).unwrap_or_default();
            eprintln!("CD {}d{} {} {} u={} hit={} want={} dx={} dy={} par={} bk={} tgt={} tgrown={} towner={} q={} ever={} vis={} age={:.2} x={} y={}",
                phase.0, phase.2, name, di, lastu, has_comp as u8, comp_type, dx, dy, (dx+dy).rem_euclid(2), comp_miss_bucket, tn, tg as u8,
                if tpb == usize::MAX { -1 } else { tpb as i64 }, comp_queried as u8, comp_ever as u8, comp_vis as u8, age, x, y);
        }
        let comp_mul = (5i32 << self.num_unlocked("polyculture")) as f64;
        let mut sf_count = 0;
        let mut sf_max = i32::MIN;
        if class == EC::Sunflower {
            for c in self.cells.iter() {
                if let Some(s) = &c.entity {
                    let b = s.borrow();
                    if b.class == EC::Sunflower {
                        sf_count += 1;
                        sf_max = sf_max.max(b.number);
                    }
                }
            }
        }
        let sf_had_incorrect = self.had_incorrect_sunflower_harvest;
        let ph = PendHarvest {
            crop: audit_crop_idx(name),
            poly: phase.1,
            phase,
            is_grown,
            is_reroll,
            has_comp,
            comp_miss_empty,
            comp_miss_diff_col,
            comp_queried,
            comp_miss_bucket,
            comp_want_crop: audit_crop_idx(comp_type).filter(|&i| i < 4),
            comp_mul,
            sf_count,
            sf_is_max: petals == sf_max,
            sf_had_incorrect,
            sf_petals: petals,
            is_treasure: class == EC::Treasure && !e.borrow().repositioning,
            is_pumpkin: class == EC::Pumpkin,
            is_cactus: class == EC::Cactus,
        };
        if let Some(a) = &mut self.audit {
            a.mark_acted(di);
            a.pend_harvest = Some(ph);
        }
    }

    fn audit_after_harvest(&mut self, di: usize, e: &E, items: &Option<Items>) {
        let ph = match self.audit.as_mut().and_then(|a| a.pend_harvest.take()) {
            Some(p) => p,
            None => return,
        };
        if ph.is_treasure {
            self.audit_maze_find(di);
        }
        let got: f64 = items.as_ref().map_or(0.0, |it| it.iter().sum());
        let sf_boost = e.borrow().get_boost;
        let Some(a) = &mut self.audit else { return };
        if let Some(ci) = ph.crop {
            let poly_i = if ph.poly { 1 } else { 0 };
            let rec = |ca: &mut CropAudit| {
                if ph.is_grown {
                    ca.harvest_ripe += 1;
                    if ci < 4 {
                        if ph.has_comp {
                            ca.comp_hits += 1;
                            ca.yield_got += got;
                            ca.yield_pot += got;
                        } else {
                            ca.comp_misses += 1;
                            if ph.comp_miss_empty {
                                ca.comp_miss_empty += 1;
                            } else {
                                ca.comp_miss_wrong += 1;
                            }
                            if ph.comp_miss_diff_col {
                                ca.comp_miss_diff_col += 1;
                            }
                            if ph.comp_queried {
                                ca.comp_miss_queried += 1;
                            } else {
                                ca.comp_miss_unqueried += 1;
                            }
                            match ph.comp_miss_bucket {
                                2 => ca.comp_miss_other_drone += 1,
                                3 => ca.comp_miss_overwritten += 1,
                                4 => ca.comp_miss_not_visited += 1,
                                5 => ca.comp_miss_ignored += 1,
                                _ => {}
                            }
                            if let Some(wc) = ph.comp_want_crop {
                                ca.comp_miss_want[wc] += 1;
                            }
                            ca.yield_got += got;
                            ca.yield_pot += got * ph.comp_mul;
                        }
                    } else {
                        ca.yield_got += got;
                    }
                } else {
                    ca.harvest_unripe += 1;
                    if ph.is_reroll {
                        ca.harvest_reroll += 1;
                    }
                }
            };
            rec(&mut a.crops[poly_i][ci]);
            if ci < 4 {
                let pc = a.phase_crops.entry(ph.phase).or_insert_with(|| std::array::from_fn(|_| CropAudit::default()));
                rec(&mut pc[ci]);
            }
            if ci == 4 {
                if ph.is_grown {
                    a.sf_ripe += 1;
                    let sp = a.sf_by_phase.entry((ph.phase.2, ph.phase.0)).or_default();
                    sp.ripe += 1;
                    sp.power_got += got;
                    if sf_boost {
                        a.sf_boosted += 1;
                        sp.boosted += 1;
                    } else {
                        if ph.sf_count < 10 {
                            a.sf_unboosted_lt10 += 1;
                            sp.lt10 += 1;
                        } else if !ph.sf_is_max {
                            a.sf_unboosted_not_max += 1;
                            sp.not_max += 1;
                        } else if ph.sf_had_incorrect {
                            a.sf_unboosted_poisoned += 1;
                            sp.poisoned += 1;
                        }
                        a.sf_power_lost += got * 7.0;
                        sp.power_lost += got * 7.0;
                        let _ = ph.sf_petals;
                    }
                } else {
                    a.sf_unripe += 1;
                }
            }
        }
        if ph.is_pumpkin && ph.is_grown && got > 0.0 {
            a.pumpkin_merges += 1;
            a.pumpkin_yield_cells += 1;
            a.pumpkin_by_size.entry(ph.phase.2).or_default().0 += 1;
            a.pumpkin_by_phase.entry((ph.phase.2, ph.phase.0)).or_default().0 += 1;
        }
        if ph.is_cactus && ph.is_grown && got > 0.0 {
            a.cactus_harvests += 1;
            let e = a.cactus_by_size.entry(ph.phase.2).or_default();
            e.0 += 1;
            if let Some(it) = items {
                e.2 += it[item_id("cactus")];
                e.3 += it[item_id("weird_substance")];
            }
        }
    }

    fn audit_finish(&mut self, ast_nodes: Option<usize>) -> Option<Box<AuditOut>> {
        self.audit.as_ref()?;
        self.audit_maze_end();
        let t = dur_seconds(self.current_time);
        let mut a = self.audit.take()?;
        a.dino_end(t, 0.0);
        Some(Box::new(AuditOut {
            elapsed: t,
            ast_nodes,
            poly_time: a.poly_time,
            produced: a.produced,
            unlock_spent: a.unlock_spent,
            seed_use_spent: a.seed_use_spent,
            produced_pre: a.produced_pre,
            unlock_spent_pre: a.unlock_spent_pre,
            seed_use_spent_pre: a.seed_use_spent_pre,
            end_items: self.items.clone(),
            water_decayed: a.water_decayed,
            water_pours: a.water_pours.into_iter().collect(),
            dry_harvests: a.dry_harvests.into_iter().collect(),
            ripe_waits: a.ripe_waits.into_iter().collect(),
            waste: a.waste.into_iter().collect(),
            wd_evap: a.wd_evap.into_iter().collect(),
            wd_zero: a.wd_zero.into_iter().collect(),
            handoffs: a.handoffs.into_iter().collect(),
            boundaries: a.boundaries,
            crops: a.crops,
            phase_crops: a.phase_crops.into_iter().collect(),
            phase_mixed_mv: a.phase_mixed_mv.into_iter().collect(),
            mixmv: a.mixmv.into_iter().collect(),
            sf_ripe: a.sf_ripe,
            sf_unripe: a.sf_unripe,
            sf_boosted: a.sf_boosted,
            sf_unboosted_lt10: a.sf_unboosted_lt10,
            sf_unboosted_not_max: a.sf_unboosted_not_max,
            sf_unboosted_poisoned: a.sf_unboosted_poisoned,
            sf_power_lost: a.sf_power_lost,
            sf_by_phase: a.sf_by_phase.into_iter().collect(),
            move_main: a.move_main.into_iter().collect(),
            move_all: a.move_all.into_iter().collect(),
            mazes: a.mazes.into_iter().collect(),
            dino: a.dino,
            pumpkin_dead: a.pumpkin_dead,
            pumpkin_merges: a.pumpkin_merges,
            pumpkin_yield_cells: a.pumpkin_yield_cells,
            pumpkin_by_size: a.pumpkin_by_size.into_iter().collect(),
            pumpkin_by_phase: a.pumpkin_by_phase.into_iter().collect(),
            cactus_harvests: a.cactus_harvests,
            cactus_swaps: a.cactus_swaps,
            cactus_by_size: a.cactus_by_size.into_iter().collect(),
            cactus_rounds_by_size: self.cact_prof.as_ref().map(|cp| cp.by_size.iter().map(|(&k, v)| (k, v.clone())).collect()).unwrap_or_default(),
        }))
    }
}

fn audit_report(script: &std::path::Path, outs: &[&AuditOut]) {
    let n = outs.len().max(1) as f64;
    let total_t = outs.iter().map(|o| o.elapsed).sum::<f64>() / n;
    let ast_s = match outs.first().and_then(|o| o.ast_nodes) {
        Some(c) => format!(", AST {} / {}", group(c as f64), group(LEADERBOARD_CODE_LIMIT as f64)),
        None => String::new(),
    };
    println!();
    println!("=== AUDIT of {}: mean of {} runs ({}{}) ===", script.display(), outs.len(), pdur(total_t), ast_s);

    // 1. Item economy
    let mut produced = empty_items();
    let mut unlock_spent = empty_items();
    let mut seed_use_spent = empty_items();
    let mut produced_pre = empty_items();
    let mut unlock_spent_pre = empty_items();
    let mut seed_use_spent_pre = empty_items();
    let mut end_items = empty_items();
    let mut poly_t_sum = 0.0;
    let mut poly_t_cnt = 0.0;
    for o in outs {
        if let Some(pt) = o.poly_time {
            poly_t_sum += pt;
            poly_t_cnt += 1.0;
        }
        for i in 0..ITEM_NAMES.len() {
            produced[i] += o.produced[i] / n;
            unlock_spent[i] += o.unlock_spent[i] / n;
            seed_use_spent[i] += o.seed_use_spent[i] / n;
            produced_pre[i] += o.produced_pre[i] / n;
            unlock_spent_pre[i] += o.unlock_spent_pre[i] / n;
            seed_use_spent_pre[i] += o.seed_use_spent_pre[i] / n;
            end_items[i] += o.end_items[i] / n;
        }
    }
    println!();
    println!("1. Item Economy (mean per run):");
    println!("  {:<16} {:>12} {:>12} {:>12} {:>12} {:>8}", "item", "produced", "unlocks", "seeds/use", "leftover", "left%");
    for name in ["hay", "wood", "carrot", "pumpkin", "cactus", "weird_substance", "power", "gold", "bone", "water", "fertilizer"] {
        let id = item_id(name);
        if produced[id] > 0.0 || end_items[id] > 0.0 {
            println!(
                "  {:<16} {:>12} {:>12} {:>12} {:>12} {:>8}",
                name,
                group(produced[id]),
                group(unlock_spent[id]),
                group(seed_use_spent[id]),
                group(end_items[id]),
                pct(end_items[id], produced[id])
            );
        }
    }
    let w_dec: f64 = outs.iter().map(|o| o.water_decayed).sum::<f64>() / n;
    if w_dec > 0.5 {
        println!("  [water evaporation: {:.1} tank-equivalents decayed from soil ({} of used)]", w_dec, pct(w_dec, seed_use_spent[item_id("water")]));
    }
    if poly_t_cnt > 0.0 {
        println!("  [Pre-Polyculture vs Post-Polyculture, poly unlocked at {}]", pdur(poly_t_sum / poly_t_cnt));
        println!("  {:<16} {:>12} {:>12} {:>12} {:>12}", "item", "preProd", "preSpent", "postProd", "postSpent");
        for name in ["hay", "wood", "carrot", "pumpkin", "weird_substance", "power", "gold"] {
            let id = item_id(name);
            let pre_s = unlock_spent_pre[id] + seed_use_spent_pre[id];
            let post_p = (produced[id] - produced_pre[id]).max(0.0);
            let post_s = (unlock_spent[id] + seed_use_spent[id] - pre_s).max(0.0);
            if produced[id] > 0.0 {
                println!(
                    "  {:<16} {:>12} {:>12} {:>12} {:>12}",
                    name,
                    group(produced_pre[id]),
                    group(pre_s),
                    group(post_p),
                    group(post_s)
                );
            }
        }
    }

    // 1b. Phase-boundary surplus: stock left on hand immediately after each unlock
    let mut b_order: Vec<(&'static str, i32)> = Vec::new();
    let mut b_agg: HashMap<(&'static str, i32), (f64, f64, f64, Items, Items)> = HashMap::new();
    for o in outs {
        for b in &o.boundaries {
            let k = (b.unlock, b.level);
            if !b_agg.contains_key(&k) {
                b_order.push(k);
            }
            let e = b_agg.entry(k).or_insert((0.0, 0.0, 0.0, empty_items(), empty_items()));
            e.0 += 1.0;
            e.1 += b.time;
            e.2 += b.took;
            for i in 0..ITEM_NAMES.len() {
                e.3[i] += b.items_after[i];
                e.4[i] += b.produced_since[i];
            }
        }
    }
    if !b_order.is_empty() {
        let ih = item_id("hay");
        let iw = item_id("wood");
        let ic = item_id("carrot");
        let ip = item_id("pumpkin");
        let ix = item_id("cactus");
        let iws = item_id("weird_substance");
        let ig = item_id("gold");
        let ipw = item_id("power");
        let iwt = item_id("water");
        let ifr = item_id("fertilizer");
        println!();
        println!("1b. Phase-Boundary Surplus (mean stock carried across each unlock):");
        println!(
            "  {:>7} {:>6}  {:<15} {:>7} {:>8} {:>7} {:>7} {:>9} {:>7} {:>7} {:>6} {:>5} {:>4}  {}",
            "at", "took", "unlock", "hay", "wood", "carrot", "pumpk", "cactus", "weird", "gold", "power", "water", "fert", "tier jump"
        );
        for &(u, lvl) in &b_order {
            let (cnt, tsum, tksum, items, _prod) = &b_agg[&(u, lvl)];
            let jump = match (u, lvl) {
                ("grass", l) if l >= 2 => "hay x2",
                ("trees", 1) => "wood x5",
                ("trees", l) if l >= 2 => "wood x2",
                ("carrots", l) if l >= 2 => "carrot x2",
                ("pumpkins", l) if l >= 2 => "pumpkin x2",
                ("cactus", l) if l >= 2 => "cactus x2",
                ("mazes", l) if l >= 2 => "gold x2",
                ("dinosaurs", l) if l >= 2 => "bone x2",
                ("watering", l) if l >= 2 => "water x2",
                ("fertilizer", l) if l >= 2 => "fert x2",
                ("speed", _) => "speed x1.5",
                ("expand", _) => "area+",
                ("megafarm", _) => "drones x2",
                ("polyculture", 1) => "poly x2+",
                ("sunflowers", 1) => "power x2",
                _ => "",
            };
            let lbl = format!("{} {}", u, lvl);
            println!(
                "  {:>7} {:>6}  {:<15} {:>7} {:>8} {:>7} {:>7} {:>9} {:>7} {:>7} {:>6} {:>5} {:>4}  {}",
                pdur(tsum / cnt),
                pdur(tksum / cnt),
                lbl,
                group(items[ih] / cnt),
                group(items[iw] / cnt),
                group(items[ic] / cnt),
                group(items[ip] / cnt),
                group(items[ix] / cnt),
                group(items[iws] / cnt),
                group(items[ig] / cnt),
                group(items[ipw] / cnt),
                group(items[iwt] / cnt),
                group(items[ifr] / cnt),
                jump
            );
        }
        // 1c. Tech-tree multiplier delay & pre-tier-jump over-farming audit
        println!();
        println!("1c. Tech-Tree Multiplier Delay & Pre-Jump Surplus (major compounding unlocks):");
        println!(
            "  {:<15} {:>7} {:>10} {:>14}  {}",
            "unlock", "at", "after_req", "pre_jump_left", "multiplier"
        );
        let time_of_u = |name: &str, lvl: i32| -> Option<f64> {
            b_agg.get(&(name, lvl)).map(|(cnt, tsum, _, _, _)| tsum / cnt)
        };
        for &(u, lvl) in &b_order {
            let (cnt, tsum, _, items, _) = &b_agg[&(u, lvl)];
            let at = tsum / cnt;
            let (prereq, mult, watch_item): (Option<(&str, i32)>, &str, Option<usize>) = match (u, lvl) {
                ("speed", l) if l >= 3 => (Some(("speed", l - 1)), "speed x1.5", None),
                ("expand", l) if l >= 3 => (Some(("expand", l - 1)), "area+", None),
                ("sunflowers", 1) => (Some(("watering", 1)), "power x2 (ALL)", None),
                ("megafarm", 1) => (Some(("watering", 1)), "drones x2 (ALL)", None),
                ("megafarm", l) if l >= 2 => (Some(("megafarm", l - 1)), "drones x2 (ALL)", None),
                ("polyculture", 1) => (Some(("pumpkins", 1)), "poly x2+ (H/W/C)", None),
                ("grass", l) if l >= 2 => (Some(("grass", l - 1)), "hay x2", Some(ih)),
                ("trees", 1) => (Some(("carrots", 1)), "wood x5", Some(iw)),
                ("trees", l) if l >= 2 => (Some(("trees", l - 1)), "wood x2", Some(iw)),
                ("carrots", l) if l >= 2 => (Some(("carrots", l - 1)), "carrot x2", Some(ic)),
                ("pumpkins", l) if l >= 2 => (Some(("pumpkins", l - 1)), "pumpkin x2", Some(ip)),
                ("cactus", l) if l >= 2 => (Some(("cactus", l - 1)), "cactus x2", Some(ix)),
                ("mazes", l) if l >= 2 => (Some(("mazes", l - 1)), "gold x2", Some(ig)),
                ("dinosaurs", l) if l >= 2 => (Some(("dinosaurs", l - 1)), "bone x2", None),
                _ => continue,
            };
            let wait_s = prereq.and_then(|(pn, pl)| time_of_u(pn, pl)).map(|pt| (at - pt).max(0.0));
            let left_str = match watch_item {
                Some(id) => format!("{} {}", group(items[id] / cnt), ITEM_NAMES[id]),
                None => "-".into(),
            };
            let wait_str = match wait_s {
                Some(w) if w >= 1.0 => pdur(w),
                _ => "-".into(),
            };
            if wait_s.unwrap_or(0.0) >= 20.0 || watch_item.map(|id| items[id] / cnt >= 200.0).unwrap_or(false) {
                println!(
                    "  {:<15} {:>7} {:>10} {:>14}  {}",
                    format!("{} {}", u, lvl),
                    pdur(at),
                    wait_str,
                    left_str,
                    mult
                );
            }
        }
    }

    // 2. Crop harvests, companions & watering
    let mut crops: [[CropAudit; 7]; 2] = std::array::from_fn(|_| std::array::from_fn(|_| CropAudit::default()));
    let mut phase_crops: HashMap<(i32, bool, i32, i32), [CropAudit; 4]> = HashMap::new();
    for o in outs {
        for p in 0..2 {
            for c in 0..7 {
                crops[p][c].merge(&o.crops[p][c]);
            }
        }
        for (k, v) in &o.phase_crops {
            let e = phase_crops.entry(*k).or_insert_with(|| std::array::from_fn(|_| CropAudit::default()));
            for c in 0..4 {
                e[c].merge(&v[c]);
            }
        }
    }
    println!();
    println!("2. Crops: Harvests, Companion Hit Rate & Watering (mean per run):");
    for (p, label) in [(0, "Pre-Polyculture (5x companion)"), (1, "Post-Polyculture (10x companion)")] {
        println!("  [{}]", label);
        println!(
            "  {:<10} {:>7} {:>6} {:>5} {:>7} {:>6} {:>6} {:>7} {:>7} {:>7} {:>7} {:>7} {:>10}",
            "crop", "ripe", "unripe", "rerol", "comp%", "missE", "missC", "plants", "avgW", "avgWstk", "dryW", "avgGrow", "compLost"
        );
        for c in 0..7 {
            let ca = &crops[p][c];
            if ca.harvest_ripe == 0 && ca.harvest_unripe == 0 && ca.plants == 0 {
                continue;
            }
            let comp_tot = ca.comp_hits + ca.comp_misses;
            let avg_w = if ca.plants > 0 { ca.water_sum / ca.plants as f64 } else { 0.0 };
            let avg_ws = if ca.plants > 0 { ca.water_stock_sum / ca.plants as f64 } else { 0.0 };
            let avg_g = if ca.plants > 0 { ca.grow_time_sum / ca.plants as f64 } else { 0.0 };
            let lost = (ca.yield_pot - ca.yield_got).max(0.0) / n;
            println!(
                "  {:<10} {:>7.0} {:>6.0} {:>5.0} {:>7} {:>6} {:>6} {:>7.0} {:>7.2} {:>7.1} {:>7.0} {:>6.2}s {:>10}",
                AUDIT_CROPS[c],
                ca.harvest_ripe as f64 / n,
                ca.harvest_unripe as f64 / n,
                ca.harvest_reroll as f64 / n,
                if comp_tot > 0 { pct(ca.comp_hits as f64, comp_tot as f64) } else { "-".into() },
                if ca.comp_misses > 0 { pct(ca.comp_miss_empty as f64, ca.comp_misses as f64) } else { "-".into() },
                if ca.comp_misses > 0 { pct(ca.comp_miss_diff_col as f64, ca.comp_misses as f64) } else { "-".into() },
                ca.plants as f64 / n,
                avg_w,
                avg_ws,
                ca.dry_with_stock as f64 / n,
                avg_g,
                if c < 4 && lost > 0.5 { group(lost) } else { "-".into() }
            );
        }
    }
    println!("  (rerol = unripe harvest <0.05s old; compLost = potential yield lost from missed companions; dryW = soil water <0.5 while stock >=1)");

    // Phase breakdown of mixed-farm crops (grass+bush+tree+carrot)
    let mut phase_mv: HashMap<(i32, bool, i32, i32), (f64, f64)> = HashMap::new();
    for o in outs {
        for &(k, v) in &o.phase_mixed_mv {
            let e = phase_mv.entry(k).or_default();
            e.0 += v.0;
            e.1 += v.1;
        }
    }
    let mut phases: Vec<((i32, bool, i32, i32), [CropAudit; 4])> = phase_crops.into_iter().collect();
    phases.sort_by_key(|(k, _)| (k.1, k.0, k.2, k.3));
    println!();
    println!("  Mixed-Farm Companion & Watering by Phase (drones, poly, size):");
    println!(
        "  {:<18} {:>6} {:>5} {:>5} {:>6} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5} {:>6} {:>5} {:>7} {:>10} {:>6} {:>6}  want(G/B/T/C)",
        "phase", "ripe", "unr", "rerol", "comp%", "unQ%", "othD%", "ovrW%", "noV%", "ign%", "trAdj", "plants", "avgW", "avgGrow", "compLost", "unrMv", "unrM%"
    );
    for ((d, poly, wx, wy), arr) in phases {
        let mut tot = CropAudit::default();
        for c in 0..4 {
            tot.merge(&arr[c]);
        }
        if tot.harvest_ripe < 10 && tot.plants < 10 {
            continue;
        }
        let comp_tot = tot.comp_hits + tot.comp_misses;
        let avg_w = if tot.plants > 0 { tot.water_sum / tot.plants as f64 } else { 0.0 };
        let avg_g = if tot.plants > 0 { tot.grow_time_sum / tot.plants as f64 } else { 0.0 };
        let lost = (tot.yield_pot - tot.yield_got).max(0.0) / n;
        let wm = tot.comp_misses.max(1) as f64;
        let (umv, tmv) = phase_mv.get(&(d, poly, wx, wy)).copied().unwrap_or((0.0, 0.0));
        println!(
            "  {:<18} {:>6.0} {:>5.0} {:>5.0} {:>6} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5.0} {:>6.0} {:>5.2} {:>6.2}s {:>10} {:>6} {:>6}  {:>2.0}/{:>2.0}/{:>2.0}/{:>2.0}%",
            format!("{}d {} {}x{}", d, if poly { "poly" } else { "pre " }, wx, wy),
            tot.harvest_ripe as f64 / n,
            tot.harvest_unripe as f64 / n,
            tot.harvest_reroll as f64 / n,
            pct(tot.comp_hits as f64, comp_tot as f64),
            pct(tot.comp_miss_unqueried as f64, tot.comp_misses as f64),
            pct(tot.comp_miss_other_drone as f64, tot.comp_misses as f64),
            pct(tot.comp_miss_overwritten as f64, tot.comp_misses as f64),
            pct(tot.comp_miss_not_visited as f64, tot.comp_misses as f64),
            pct(tot.comp_miss_ignored as f64, tot.comp_misses as f64),
            tot.tree_adj as f64 / n,
            tot.plants as f64 / n,
            avg_w,
            avg_g,
            if lost > 0.5 { group(lost) } else { "-".into() },
            pdur(umv / n),
            if tmv > 0.0 { pct(umv, tmv) } else { "-".into() },
            tot.comp_miss_want[0] as f64 * 100.0 / wm,
            tot.comp_miss_want[1] as f64 * 100.0 / wm,
            tot.comp_miss_want[2] as f64 * 100.0 / wm,
            tot.comp_miss_want[3] as f64 * 100.0 / wm
        );
        if std::env::var("AUDIT_CROP").is_ok() {
            for c in 0..4 {
                let ca = &arr[c];
                if ca.harvest_ripe < 5 && ca.plants < 5 {
                    continue;
                }
                let ct = ca.comp_hits + ca.comp_misses;
                let cm = ca.comp_misses.max(1) as f64;
                let lost = (ca.yield_pot - ca.yield_got).max(0.0) / n;
                println!(
                    "    {:<16} {:>6.0} {:>5.0} {:>5.0} {:>6} {:>5} {:>5} {:>5} {:>5} {:>5} {:>5} {:>6.0} {:>5.2} {:>6.2}s {:>10} yield {:.0}",
                    AUDIT_CROPS[c],
                    ca.harvest_ripe as f64 / n,
                    ca.harvest_unripe as f64 / n,
                    ca.harvest_reroll as f64 / n,
                    if ct > 0 { pct(ca.comp_hits as f64, ct as f64) } else { "-".into() },
                    pct(ca.comp_miss_unqueried as f64, cm),
                    pct(ca.comp_miss_other_drone as f64, cm),
                    pct(ca.comp_miss_overwritten as f64, cm),
                    pct(ca.comp_miss_not_visited as f64, cm),
                    pct(ca.comp_miss_ignored as f64, cm),
                    "",
                    ca.plants as f64 / n,
                    if ca.plants > 0 { ca.water_sum / ca.plants as f64 } else { 0.0 },
                    if ca.plants > 0 { ca.grow_time_sum / ca.plants as f64 } else { 0.0 },
                    if lost > 0.5 { group(lost) } else { "-".into() },
                    ca.yield_got / n
                );
            }
        }
    }
    println!("  (miss buckets: unQ=never queried, othD=other drone's cell, ovrW=matched then overwritten, noV=never visited comp_pos, ign=visited but not planted)");

    // 2b. Water Pour Efficiency & Multi-Pour Audit
    let mut wp_map: HashMap<(i32, i32, &'static str), [f64; 7]> = HashMap::new();
    for o in outs {
        for &(k, v) in &o.water_pours {
            let e = wp_map.entry(k).or_insert([0.0; 7]);
            for i in 0..7 {
                e[i] += v[i];
            }
        }
    }
    if !wp_map.is_empty() {
        let mut wp_keys: Vec<_> = wp_map.keys().copied().collect();
        wp_keys.sort_by(|a, b| a.0.cmp(&b.0).then(a.1.cmp(&b.1)).then(a.2.cmp(b.2)));
        println!();
        println!("2b. Water Pour Efficiency by Phase x Crop (mean tanks poured, binned by soil water before pour):");
        println!(
            "  {:<18} {:>6}  {:>6} {:>7} {:>7} {:>7} {:>7}  {:>6}",
            "phase_crop", "tanks", "<0.02", ".02-.25", ".25-.50", ".50-.75", ">=0.75", "overfl"
        );
        for k in wp_keys {
            let v = wp_map[&k];
            let tot = v[0] / n;
            if tot < 0.5 {
                continue;
            }
            let lbl = format!("{}d {}x{} {}", k.0, k.1, k.1, k.2);
            println!(
                "  {:<18} {:>6.1}  {:>6.1} {:>7.1} {:>7.1} {:>7.1} {:>7.1}  {:>6.1}",
                lbl,
                tot,
                v[1] / n,
                v[2] / n,
                v[3] / n,
                v[4] / n,
                v[5] / n,
                v[6] / n
            );
        }
    }

    // 2c. Dry harvests while water is banked
    let mut dh_map: HashMap<(i32, i32, &'static str), [f64; 4]> = HashMap::new();
    for o in outs {
        for &(k, v) in &o.dry_harvests {
            let e = dh_map.entry(k).or_insert([0.0; 4]);
            for i in 0..4 {
                e[i] += v[i];
            }
        }
    }
    if dh_map.values().any(|v| v[2] / n >= 0.5) {
        let mut keys: Vec<_> = dh_map.keys().copied().collect();
        keys.sort_by(|a, b| a.0.cmp(&b.0).then(a.1.cmp(&b.1)).then(a.2.cmp(b.2)));
        println!();
        println!("2c. Dry Harvests While Water Is Banked (mean per run; a dry cell regrows at 1x, a watered one up to 5x faster):");
        println!("  {:<18} {:>8} {:>8} {:>6} {:>10} {:>9}", "phase_crop", "harvests", "dry", "dry%", "dry+tanks", "avgTanks");
        for k in keys {
            let v = dh_map[&k];
            if v[2] / n < 0.5 {
                continue;
            }
            let lbl = format!("{}d {}x{} {}", k.0, k.1, k.1, k.2);
            println!(
                "  {:<18} {:>8.1} {:>8.1} {:>5.0}% {:>10.1} {:>9.1}",
                lbl,
                v[0] / n,
                v[1] / n,
                100.0 * v[1] / v[0].max(1.0),
                v[2] / n,
                v[3] / v[2].max(1.0)
            );
        }
        println!("  (dry+tanks = dry harvests with >= 1 water tank in stock: candidates for watering the cell instead)");
    }

    // 2d. Water timeline: per unlock stretch, tanks made, poured (by crop), decayed, stock after
    {
        let iwt = item_id("water");
        let mut order: Vec<(&'static str, i32)> = Vec::new();
        let mut agg: HashMap<(&'static str, i32), (f64, f64, f64, f64, f64, HashMap<&'static str, f64>)> = HashMap::new();
        for o in outs {
            for b in &o.boundaries {
                let k = (b.unlock, b.level);
                if !agg.contains_key(&k) {
                    order.push(k);
                }
                let e = agg.entry(k).or_insert((0.0, 0.0, 0.0, 0.0, 0.0, HashMap::new()));
                e.0 += 1.0;
                e.1 += b.time;
                e.2 += b.produced_since[iwt];
                e.3 += b.decayed_since;
                e.4 += b.items_after[iwt];
                for &(c, v) in &b.pours_since {
                    *e.5.entry(c).or_insert(0.0) += v;
                }
            }
        }
        if !order.is_empty() {
            println!();
            println!("2d. Water Timeline by unlock stretch (mean tanks: made, poured by crop, decayed from soil, stock after the buy):");
            println!("  {:>7}  {:<15} {:>6} {:>7} {:>7} {:>6}  poured by crop", "at", "unlock", "made", "poured", "decayed", "stock");
            for k in &order {
                let (cnt, t, made, dec, stock, pours) = &agg[k];
                let tot: f64 = pours.values().sum::<f64>() / cnt;
                if made / cnt < 0.5 && tot < 0.5 {
                    continue;
                }
                let mut pv: Vec<(&'static str, f64)> = pours.iter().map(|(c, v)| (*c, v / cnt)).filter(|x| x.1 >= 0.5).collect();
                pv.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
                let ps: Vec<String> = pv.iter().map(|(c, v)| format!("{} {:.0}", c, v)).collect();
                println!(
                    "  {:>7}  {:<15} {:>6.1} {:>7.1} {:>7.1} {:>6.1}  {}",
                    pdur(t / cnt),
                    format!("{} {}", k.0, k.1),
                    made / cnt,
                    tot,
                    dec / cnt,
                    stock / cnt,
                    ps.join(", ")
                );
            }
        }
    }

    // 2f. Ripe wait at harvest: how long each harvested growable had been ripe
    let mut rw: HashMap<(i32, i32, &'static str), [f64; 4]> = HashMap::new();
    for o in outs {
        for &(k, v) in &o.ripe_waits {
            let e = rw.entry(k).or_insert([0.0; 4]);
            for i in 0..4 {
                e[i] += v[i];
            }
        }
    }
    if !rw.is_empty() {
        let mut keys: Vec<_> = rw.keys().copied().collect();
        keys.sort_by(|a, b| a.0.cmp(&b.0).then(a.1.cmp(&b.1)).then(a.2.cmp(b.2)));
        println!();
        println!("2f. Ripe Wait at Harvest (mean per run; how long a harvested crop had already been ripe):");
        println!("  {:<18} {:>8} {:>9} {:>8} {:>8}", "phase_crop", "harvests", "meanWait", "fresh%", ">=1s%");
        for k in keys {
            let v = rw[&k];
            if v[0] / n < 5.0 {
                continue;
            }
            println!(
                "  {:<18} {:>8.1} {:>8.2}s {:>7.0}% {:>7.0}%",
                format!("{}d {}x{} {}", k.0, k.1, k.1, k.2),
                v[0] / n,
                v[1] / v[0],
                100.0 * v[2] / v[0],
                100.0 * v[3] / v[0]
            );
        }
        println!("  (fresh = harvested within 0.05s of ripening, i.e. the drone waited for it: growth-bound;");
        println!("   a long mean wait means the lap is action-bound and crops sit ripe: shorten the lap / drop filler visits, cf. 8c33449)");
    }

    // 2g. WASTE_DIAG: drone-planted growables destroyed without being harvested
    let mut wd: HashMap<(String, String, i32, i32, &'static str), [f64; 7]> = HashMap::new();
    for o in outs {
        for (k, v) in &o.waste {
            let e = wd.entry(k.clone()).or_insert([0.0; 7]);
            for i in 0..7 {
                e[i] += v[i];
            }
        }
    }
    if !wd.is_empty() {
        let mut wv: Vec<_> = wd.into_iter().collect();
        wv.sort_by(|a, b| b.1[4].partial_cmp(&a.1[4]).unwrap());
        let mut by_cause: HashMap<&str, [f64; 4]> = HashMap::new();
        for (k, v) in &wv {
            let e = by_cause.entry(k.1.split('@').next().unwrap()).or_insert([0.0; 4]);
            e[0] += v[0] / n;
            e[1] += v[4] / n;
            e[2] += v[2] / n;
            e[3] += v[3] / n;
        }
        println!();
        println!("2g. Destroyed Unharvested Plants (WASTE_DIAG; drone-planted growables freed by something other than a ripe harvest, mean per run):");
        let mut bc: Vec<_> = by_cause.into_iter().collect();
        bc.sort_by(|a, b| b.1[1].partial_cmp(&a.1[1]).unwrap());
        for (c, v) in &bc {
            println!("  cause {:<15} plants {:>8.1}  actions {:>6.2}s  ripe {:>7.1}  water {:>6.2} tanks", c, v[0], v[1], v[2], v[3]);
        }
        println!("  {:<22} {:<30} {:<12} {:>7} {:>7} {:>7} {:>6} {:>7} {:>6} {:>6}", "stretch", "cause@function", "phase_crop", "plants", "act_s", "meanAge", "ripe%", "water", "<1s%", "<3.5s%");
        let rows = std::env::var("WASTE_ROWS").ok().and_then(|v| v.parse().ok()).unwrap_or(40usize);
        for (k, v) in wv.iter().filter(|x| x.1[0] / n >= 0.05 && (std::env::var("WASTE_REROLL").is_ok() || !x.0 .1.starts_with("reroll"))).take(rows) {
            println!(
                "  {:<22} {:<30} {:<12} {:>7.2} {:>6.2}s {:>6.2}s {:>5.0}% {:>7.2} {:>5.0}% {:>5.0}%",
                k.0, k.1, format!("{}d {}x{} {}", k.2, k.3, k.3, k.4),
                v[0] / n, v[4] / n, v[1] / v[0], 100.0 * v[2] / v[0], v[3] / n, 100.0 * v[5] / v[0], 100.0 * v[6] / v[0]
            );
        }
        println!("  (act_s = plant + pour actions spent on them; ripe% = ready but never harvested (lost yield); age = seconds since planting;");
        println!("   reroll = unripe harvest < 0.1 s after planting (rows hidden unless WASTE_REROLL=1); stretch = the Expand that wiped the field, or the last unlock before it)");
    }

    // 2h. WATER_DIAG: idle-soil evaporation & zero-speedup pours
    let mut wev: HashMap<(i32, i32, String), f64> = HashMap::new();
    let mut wzr: HashMap<(i32, i32, &'static str), [f64; 6]> = HashMap::new();
    for o in outs {
        for (k, v) in &o.wd_evap {
            *wev.entry(k.clone()).or_insert(0.0) += *v;
        }
        for &(k, v) in &o.wd_zero {
            let e = wzr.entry(k).or_insert([0.0; 6]);
            for i in 0..6 {
                e[i] += v[i];
            }
        }
    }
    if !wev.is_empty() || !wzr.is_empty() {
        println!();
        println!("2h. Water Evaporation by Cell State & Zero-Speedup Pours (WATER_DIAG, mean per run):");
        let mut by_st: HashMap<String, f64> = HashMap::new();
        let mut grow_tot = 0.0;
        let mut idle_tot = 0.0;
        for ((_, _, st), &v) in &wev {
            *by_st.entry(st.clone()).or_insert(0.0) += v / n;
            if st.starts_with("grow:") {
                grow_tot += v / n;
            } else {
                idle_tot += v / n;
            }
        }
        println!("  Evaporation summary: growing {:.1} tanks ({:.0}%), idle/non-growing {:.1} tanks ({:.0}%)", grow_tot, 100.0 * grow_tot / (grow_tot + idle_tot).max(1e-9), idle_tot, 100.0 * idle_tot / (grow_tot + idle_tot).max(1e-9));
        let mut bsv: Vec<_> = by_st.into_iter().collect();
        bsv.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
        print!("  By state:");
        for (st, v) in bsv.iter().take(12) {
            print!(" {} {:.1},", st, v);
        }
        println!();
        let mut wph: HashMap<(i32, i32), (f64, f64)> = HashMap::new();
        for ((md, ws, st), &v) in &wev {
            let e = wph.entry((*md, *ws)).or_insert((0.0, 0.0));
            if st.starts_with("grow:") { e.0 += v / n; } else { e.1 += v / n; }
        }
        let mut wphv: Vec<_> = wph.into_iter().collect();
        wphv.sort_by_key(|x| (x.0 .0, x.0 .1));
        println!("  {:<12} {:>8} {:>8} {:>7}  top idle states", "phase", "grow_tk", "idle_tk", "idle%");
        for ((md, ws), (gt, it)) in &wphv {
            let mut sub: Vec<_> = wev.iter().filter(|(k, _)| k.0 == *md && k.1 == *ws && !k.2.starts_with("grow:")).map(|(k, &v)| (k.2.as_str(), v / n)).collect();
            sub.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
            let top: Vec<String> = sub.into_iter().take(3).filter(|x| x.1 >= 0.5).map(|(s, v)| format!("{} {:.1}", s, v)).collect();
            println!("  {:<12} {:>8.1} {:>8.1} {:>6.0}%  {}", format!("{}d {}x{}", md, ws, ws), gt, it, 100.0 * it / (gt + it).max(1e-9), top.join(", "));
        }
        if !wzr.is_empty() {
            let mut wzv: Vec<_> = wzr.into_iter().collect();
            wzv.sort_by(|a, b| b.1[3].partial_cmp(&a.1[3]).unwrap());
            println!("  Zero-speedup pours (ripe_wait ate part/all of this plant's pour speedup):");
            println!("  {:<18} {:>6} {:>7} {:>8} {:>8} {:>7} {:>7}", "phase_crop", "harv", "tanks", "zeroTk", "eatenTk", "ripeW", "dtSav");
            for ((md, ws, crop), v) in &wzv {
                if v[1] / n < 0.2 { continue; }
                println!("  {:<18} {:>6.1} {:>7.1} {:>8.1} {:>8.1} {:>6.2}s {:>6.2}s", format!("{}d {}x{} {}", md, ws, ws, crop), v[0] / n, v[1] / n, v[2] / n, v[3] / n, v[4] / v[0].max(1.0), v[5] / v[0].max(1.0));
            }
        }
    }

    // 2e. Drone hand-offs: spawn -> first productive action (plant/harvest/till/swap/use_item)
    let mut ho: HashMap<String, [f64; 2]> = HashMap::new();
    for o in outs {
        for (k, v) in &o.handoffs {
            let e = ho.entry(k.clone()).or_insert([0.0; 2]);
            e[0] += v[0];
            e[1] += v[1];
        }
    }
    if !ho.is_empty() {
        let mut hv: Vec<(String, [f64; 2])> = ho.into_iter().collect();
        hv.sort_by(|a, b| b.1[1].partial_cmp(&a.1[1]).unwrap());
        let tot: f64 = hv.iter().map(|x| x.1[1]).sum::<f64>() / n;
        println!();
        println!("2e. Drone Hand-offs: spawn -> first productive action, by spawned job (mean per run; {:.1} drone-s total):", tot);
        println!("  {:<34} {:>8} {:>10} {:>10}", "spawned > first acting fn", "spawns", "mean_s", "drone_s");
        for (k, v) in hv.iter().take(15) {
            if v[1] / n < 0.2 {
                continue;
            }
            println!("  {:<34} {:>8.1} {:>10.3} {:>10.1}", k, v[0] / n, v[1] / v[0].max(1.0), v[1] / n);
        }
        println!("  (drone-seconds spent spawning, walking to the block and setting up before the first plant/harvest/till/swap/use;");
        println!("   chaining workers into the next job on their own block removes most of it: 5f103df, 911642b)");
    }

    // 3. Sunflowers
    let sf_ripe: f64 = outs.iter().map(|o| o.sf_ripe as f64).sum::<f64>() / n;
    let sf_unripe: f64 = outs.iter().map(|o| o.sf_unripe as f64).sum::<f64>() / n;
    let sf_boosted: f64 = outs.iter().map(|o| o.sf_boosted as f64).sum::<f64>() / n;
    let sf_lt10: f64 = outs.iter().map(|o| o.sf_unboosted_lt10 as f64).sum::<f64>() / n;
    let sf_nmax: f64 = outs.iter().map(|o| o.sf_unboosted_not_max as f64).sum::<f64>() / n;
    let sf_pois: f64 = outs.iter().map(|o| o.sf_unboosted_poisoned as f64).sum::<f64>() / n;
    let sf_lost: f64 = outs.iter().map(|o| o.sf_power_lost).sum::<f64>() / n;
    println!();
    println!("3. Sunflowers & Power (mean per run):");
    println!(
        "  ripe {:.0}, unripe_destroyed {:.0}, boosted_8x {:.0} ({}), unboosted: lt10={:.1}, not_max={:.1}, poisoned={:.1}; power_lost={:.0}",
        sf_ripe, sf_unripe, sf_boosted, pct(sf_boosted, sf_ripe), sf_lt10, sf_nmax, sf_pois, sf_lost
    );
    let mut sf_ph: HashMap<(i32, i32), SfPhaseAgg> = HashMap::new();
    for o in outs {
        for (k, v) in &o.sf_by_phase {
            sf_ph.entry(*k).or_default().merge(v);
        }
    }
    let mut sf_rows: Vec<((i32, i32), SfPhaseAgg)> = sf_ph.into_iter().collect();
    sf_rows.sort_by_key(|(k, _)| (k.1, k.0));
    if !sf_rows.is_empty() {
        println!(
            "    {:<12} {:>6} {:>6} {:>6} {:>5} {:>6} {:>5} {:>7} {:>7} {:>5} {:>7}",
            "phase", "plants", "ripe", "8x%", "lt10", "notMx", "pois", "pwrGot", "pwrLst", "avgW", "avgGrow"
        );
        for ((sz, dr), s) in sf_rows {
            let avg_w = if s.plants > 0 { s.water_sum / s.plants as f64 } else { 0.0 };
            let avg_g = if s.plants > 0 { s.grow_sum / s.plants as f64 } else { 0.0 };
            println!(
                "    {:<12} {:>6.0} {:>6.0} {:>6} {:>5.1} {:>6.1} {:>5.1} {:>7.0} {:>7.0} {:>5.2} {:>6.2}s",
                format!("{}x{} {}d", sz, sz, dr),
                s.plants as f64 / n,
                s.ripe as f64 / n,
                pct(s.boosted as f64, s.ripe as f64),
                s.lt10 as f64 / n,
                s.not_max as f64 / n,
                s.poisoned as f64 / n,
                s.power_got / n,
                s.power_lost / n,
                avg_w,
                avg_g
            );
        }
    }

    // 4. Move / visit waste
    let mut move_main: HashMap<String, MoveFnAudit> = HashMap::new();
    let mut move_all: HashMap<String, MoveFnAudit> = HashMap::new();
    for o in outs {
        for (k, v) in &o.move_main {
            move_main.entry(k.clone()).or_default().merge(v);
        }
        for (k, v) in &o.move_all {
            move_all.entry(k.clone()).or_default().merge(v);
        }
    }
    let show_moves = |title: &str, m: &HashMap<String, MoveFnAudit>| {
        let mut tot = MoveFnAudit::default();
        for v in m.values() {
            tot.merge(v);
        }
        let all_t = (tot.prod_t + tot.unripe_t + tot.ripe_t + tot.other_t) / n;
        println!();
        println!(
            "{} (total move time {}: prod {}, skip_unripe {}, skip_ripe {}, transit_other {}):",
            title,
            pdur(all_t),
            pdur(tot.prod_t / n),
            pdur(tot.unripe_t / n),
            pdur(tot.ripe_t / n),
            pdur(tot.other_t / n)
        );
        let mut rows: Vec<(&String, &MoveFnAudit)> = m.iter().collect();
        rows.sort_by(|a, b| (b.1.unripe_t + b.1.ripe_t + b.1.other_t).partial_cmp(&(a.1.unripe_t + a.1.ripe_t + a.1.other_t)).unwrap());
        println!("  {:<22} {:>8} {:>9} {:>9} {:>9} {:>9}", "function", "prod", "unripe", "ripe", "other", "non-prod%");
        for (k, v) in rows.iter().take(15) {
            let np = v.unripe_t + v.ripe_t + v.other_t;
            let tt = np + v.prod_t;
            if tt / n < 1.0 {
                continue;
            }
            println!(
                "  {:<22} {:>8} {:>9} {:>9} {:>9} {:>9}",
                k,
                pdur(v.prod_t / n),
                pdur(v.unripe_t / n),
                pdur(v.ripe_t / n),
                pdur(v.other_t / n),
                pct(np, tt)
            );
        }
    };
    show_moves("4a. Main Drone Move Waste (moves leaving a cell without mutating it)", &move_main);
    show_moves("4b. All Drones Move Waste", &move_all);
    if std::env::var("MIXMV").is_ok() {
        let mut mm: HashMap<String, [f64; 4]> = HashMap::new();
        for o in outs {
            for (k, v) in &o.mixmv {
                let e = mm.entry(k.clone()).or_default();
                for i in 0..4 {
                    e[i] += v[i];
                }
            }
        }
        let mut rows: Vec<(String, [f64; 4])> = mm.into_iter().collect();
        rows.sort_by(|a, b| a.0.cmp(&b.0));
        println!();
        println!("4c. Main-drone mixed-farm moves by phase x crop left x parity (seconds/run):");
        println!("  {:<34} {:>7} {:>7} {:>7} {:>7}", "phase crop par", "unripe", "ripe", "prod", "other");
        for (k, v) in rows {
            if (v[0] + v[1] + v[2] + v[3]) / n < 0.05 {
                continue;
            }
            println!("  {:<34} {:>7.2} {:>7.2} {:>7.2} {:>7.2}", k, v[0] / n, v[1] / n, v[2] / n, v[3] / n);
        }
    }

    // 5. Mazes
    let mut mazes: HashMap<(i32, i32), MazeAgg> = HashMap::new();
    for o in outs {
        for (k, v) in &o.mazes {
            mazes.entry(*k).or_default().merge(v);
        }
    }
    let mut mrows: Vec<((i32, i32), MazeAgg)> = mazes.into_iter().collect();
    mrows.sort_by_key(|(k, _)| (k.1, k.0));
    println!();
    println!("5. Mazes (grouped by size x drones; serving stats exclude 1st explore treasure):");
    println!(
        "  {:<12} {:>5} {:>6} {:>7} {:>7} {:>6} {:>6} {:>6} {:>6} {:>7} {:>7} {:>7} {:>7} {:>7}",
        "maze", "cnt", "treas", "total", "serve", "s/tr", "nearD", "findD", "wrng%", "ideal", "excess", "wrngT", "detT", "lagT"
    );
    let mut tot_excess = 0.0;
    let mut tot_wrng = 0.0;
    let mut tot_det = 0.0;
    let mut tot_lag = 0.0;
    for ((sz, dr), m) in mrows.iter() {
        for k in 0..17 {
            if m.km_cnt[k] > 0.0 {
                println!("  KMED {}x{} {}d  k={:>2} samples {:>6.0}  E[nearest] at spawn {:.3}  k-median opt {:.3}  opt w/ server fixed {:.3}  gap {:.3}  others-at-mode {:.3}",
                    sz, sz, dr, k, m.km_cnt[k], m.km_cur[k] / m.km_cnt[k], m.km_opt[k] / m.km_cnt[k], m.km_fix[k] / m.km_cnt[k], (m.km_cur[k] - m.km_fix[k]) / m.km_cnt[k], m.km_home[k] / m.km_cnt[k]);
            }
        }
    }
    for ((sz, dr), m) in mrows {
        let srv_tr = (m.treasures.saturating_sub(m.count)).max(1) as f64;
        let lat = m.sum_latency / n;
        let ideal = m.sum_ideal_latency / n;
        let excess = (lat - ideal).max(0.0);
        let wt = m.sum_wrong_d_t / n;
        let dt = m.sum_detour_t / n;
        let lt = m.sum_lag_t / n;
        tot_excess += excess;
        tot_wrng += wt;
        tot_det += dt;
        tot_lag += lt;
        println!(
            "  {:<12} {:>5.1} {:>6.0} {:>7} {:>7} {:>6.3} {:>6.2} {:>6.2} {:>6} {:>7} {:>7} {:>7} {:>7} {:>7}",
            format!("{}x{} {}d", sz, sz, dr),
            m.count as f64 / n,
            m.treasures as f64 / n,
            pdur(m.duration / n),
            pdur(m.serve_t / n),
            if m.treasures > 0 { m.duration / m.treasures as f64 } else { 0.0 },
            m.sum_nearest_dist as f64 / srv_tr,
            m.sum_finder_dist as f64 / srv_tr,
            pct(m.wrong_drone as f64, srv_tr),
            pdur(ideal),
            pdur(excess),
            pdur(wt),
            pdur(dt),
            pdur(lt)
        );
    }
    println!(
        "  total maze serve excess: {} (wrong_drone={}, detour_moves={}, lag/poll/compute={})",
        pdur(tot_excess), pdur(tot_wrng), pdur(tot_det), pdur(tot_lag)
    );

    // 6. Dinosaur snake
    let mut dino = DinoAgg::default();
    for o in outs {
        dino.merge(&o.dino);
    }
    println!();
    println!("6. Dinosaur Snake (mean per run):");
    let d_ap = dino.apples as f64 / n;
    let d_mv = dino.total_moves as f64 / n;
    let d_man = dino.sum_manhattan as f64 / n;
    let d_bfs = dino.sum_bfs as f64 / n;
    let d_act = dino.sum_actual_moves as f64 / n;
    println!(
        "  snakes {:.1}, apples {:.0}, time {}, total_moves {:.0}, per-apple: manh {:.2}, bfs {:.2} vs act {:.2} ({:.2}x manh, {:.2}x bfs, excess {:.0} vs bfs)",
        dino.snakes as f64 / n,
        d_ap,
        pdur(dino.total_time / n),
        d_mv,
        if d_ap > 0.0 { d_man / d_ap } else { 0.0 },
        if d_ap > 0.0 { d_bfs / d_ap } else { 0.0 },
        if d_ap > 0.0 { d_act / d_ap } else { 0.0 },
        if d_man > 0.0 { d_act / d_man } else { 0.0 },
        if d_bfs > 0.0 { d_act / d_bfs } else { 0.0 },
        (d_act - d_bfs).max(0.0)
    );
    for (i, s) in dino.per_snake.iter().enumerate() {
        let sap = s.apples as f64 / n;
        if sap < 0.05 { continue; }
        let sman = s.sum_manhattan as f64 / n;
        let sbfs = s.sum_bfs as f64 / n;
        let sact = s.sum_actual as f64 / n;
        println!(
            "    snake #{}: apples {:.1}, time {}, moves {:.0}, manh {:.2}, bfs {:.2} vs act {:.2} ({:.2}x bfs)",
            i + 1,
            sap,
            pdur(s.time / n),
            s.moves as f64 / n,
            if sap > 0.0 { sman / sap } else { 0.0 },
            if sap > 0.0 { sbfs / sap } else { 0.0 },
            if sap > 0.0 { sact / sap } else { 0.0 },
            if sbfs > 0.0 { sact / sbfs } else { 0.0 }
        );
    }
    let multi: Vec<String> = outs.iter().enumerate()
        .filter(|(_, o)| o.dino.per_snake.iter().filter(|s| s.apples > 0).count() > 2)
        .map(|(ri, o)| {
            let ks: Vec<String> = o.dino.per_snake.iter().filter(|s| s.apples > 0).map(|s| s.apples.to_string()).collect();
            format!("#{}[{}]", ri, ks.join(","))
        })
        .collect();
    if !multi.is_empty() {
        println!("    3+ snakes ({}/{} runs): {}", multi.len(), outs.len(), multi.join(" "));
    }
    let blabels = ["k<20", "k 20-39", "k 40-59", "k 60-79", "k 80-119", "k 120-159", "k 160-199", "k>=200"];
    let mut tot_ceil = 0.0;
    let mut tot_bfs_ceil = 0.0;
    for (bi, lbl) in blabels.iter().enumerate() {
        let b = &dino.buckets[bi];
        let bap = b.apples as f64 / n;
        if bap < 0.1 { continue; }
        let bman = b.sum_manhattan as f64 / n;
        let bbfs = b.sum_bfs as f64 / n;
        let bact = b.sum_actual as f64 / n;
        let bt = b.time / n;
        let bmt = b.move_time / n;
        let bct = (bt - bmt).max(0.0);
        let save_ceil = if bact > 0.0 { bmt * (1.0 - (bman / bact).min(1.0)) } else { 0.0 };
        let bfs_ceil = if bact > 0.0 { bmt * (1.0 - (bbfs / bact).min(1.0)) } else { 0.0 };
        tot_ceil += save_ceil;
        tot_bfs_ceil += bfs_ceil;
        println!(
            "    {:<9}: apples {:>5.1}, time {:>6} (mv {:>5} + cmp {:>4}), moves {:>5.0}, manh {:>5.2}, bfs {:>5.2} vs act {:>5.2} ({:.2}x bfs, bfsSave~{:>4.1}s)",
            lbl,
            bap,
            pdur(bt),
            pdur(bmt),
            pdur(bct),
            b.moves as f64 / n,
            if bap > 0.0 { bman / bap } else { 0.0 },
            if bap > 0.0 { bbfs / bap } else { 0.0 },
            if bap > 0.0 { bact / bap } else { 0.0 },
            if bbfs > 0.0 { bact / bbfs } else { 0.0 },
            bfs_ceil
        );
    }
    println!("    [total move-time above lower bound: {:.1}s vs manh, {:.1}s vs body-aware BFS]", tot_ceil, tot_bfs_ceil);
    if std::env::var("DINO_WAIT_DIAG").ok().as_deref() == Some("1") {
        println!("    DINO_WAIT_DIAG (needs --profile + --audit; splits non-move time into pure compute vs wait_for stalls):");
        for (bi, lbl) in blabels.iter().enumerate() {
            let b = &dino.buckets[bi];
            let bap = b.apples as f64 / n;
            if bap < 0.1 { continue; }
            let bt = b.time / n;
            let bmt = b.move_time / n;
            let bwt = b.wait_time / n;
            let bct = (bt - bmt - bwt).max(0.0);
            println!(
                "      {:<9}: total {:>5.2}s = mv {:>5.2}s + wait {:>5.2}s ({:>4.1} waits, {:>4.1} spawns) + comp {:>5.2}s",
                lbl, bt, bmt, bwt, b.waits as f64 / n, b.spawns as f64 / n, bct
            );
        }
    }

    // 7. Pumpkins & Cactus
    let pk_dead: f64 = outs.iter().map(|o| o.pumpkin_dead as f64).sum::<f64>() / n;
    let pk_merges: f64 = outs.iter().map(|o| o.pumpkin_merges as f64).sum::<f64>() / n;
    let pk_plants: f64 = (crops[0][5].plants + crops[1][5].plants) as f64 / n;
    let ca_harv: f64 = outs.iter().map(|o| o.cactus_harvests as f64).sum::<f64>() / n;
    let ca_swaps: f64 = outs.iter().map(|o| o.cactus_swaps as f64).sum::<f64>() / n;
    let mut pk_ph: HashMap<(i32, i32), (u64, u64, u64, f64, f64)> = HashMap::new();
    let mut ca_sz: HashMap<i32, (u64, u64, f64, f64)> = HashMap::new();
    for o in outs {
        for &(k, v) in &o.pumpkin_by_phase {
            let e = pk_ph.entry(k).or_default();
            e.0 += v.0;
            e.1 += v.1;
            e.2 += v.2;
            e.3 += v.3;
            e.4 += v.4;
        }
        for &(sz, v) in &o.cactus_by_size {
            let e = ca_sz.entry(sz).or_default();
            e.0 += v.0;
            e.1 += v.1;
            e.2 += v.2;
            e.3 += v.3;
        }
    }
    println!();
    println!("7. Pumpkins & Cactus (mean per run):");
    println!(
        "  pumpkins: merges {:.1}, plants {:.0}, dead {:.0} ({} of plants)",
        pk_merges, pk_plants, pk_dead, pct(pk_dead, pk_plants)
    );
    let mut pk_rows: Vec<((i32, i32), (u64, u64, u64, f64, f64))> = pk_ph.into_iter().collect();
    pk_rows.sort_by_key(|x| (x.0.0, x.0.1));
    for ((sz, dr), (m, p, d, ws, gs)) in pk_rows {
        let avg_w = if p > 0 { ws / p as f64 } else { 0.0 };
        let avg_g = if p > 0 { gs / p as f64 } else { 0.0 };
        println!(
            "    {}x{} {}d: merges {:.1}, plants {:.0}, dead {:.0} ({}), avgW {:.2}, avgGrow {:.2}s",
            sz, sz, dr, m as f64 / n, p as f64 / n, d as f64 / n, pct(d as f64, p as f64), avg_w, avg_g
        );
    }
    println!(
        "  cactus: harvests {:.1}, swaps {:.0} ({:.1} swaps/harvest)",
        ca_harv, ca_swaps, if ca_harv > 0.0 { ca_swaps / ca_harv } else { 0.0 }
    );
    let mut ca_rows: Vec<(i32, (u64, u64, f64, f64))> = ca_sz.into_iter().collect();
    ca_rows.sort_by_key(|x| x.0);
    let mut ca_r: HashMap<i32, CactRoundAgg> = HashMap::new();
    for o in outs {
        for (sz, v) in &o.cactus_rounds_by_size {
            ca_r.entry(*sz).or_default().merge(v);
        }
    }
    for (sz, (h, s, cy, wy)) in ca_rows {
        let fh = (h as f64).max(1.0);
        println!(
            "    {}x{}: harvests {:.1}, swaps {:.0} ({:.1} swaps/harv), avg_yield={}/harv (cac={}, ws={})",
            sz, sz, h as f64 / n, s as f64 / n, if h > 0 { s as f64 / h as f64 } else { 0.0 },
            group((cy + wy) / fh), group(cy / fh), group(wy / fh)
        );
        if let Some(r) = ca_r.get(&sz) {
            if r.rounds > 0 {
                let fr = r.rounds as f64;
                let max_cells = r.cells_hist.iter().map(|&(c, _)| c).max().unwrap_or(0);
                let shorts: u64 = r.cells_hist.iter().filter(|&&(c, _)| c < max_cells).map(|&(_, cnt)| cnt).sum();
                let dt = r.dt_sum / fr;
                let aw = r.avg_work_sum / fr;
                let mw = r.max_work_sum / fr;
                let mg = r.max_grow_sum / fr;
                let bo = r.bar_ovhd_sum / fr;
                println!(
                    "      steady rounds {:.1}: dt {:.3}s, avgW {:.3}s, maxW {:.3}s (imbal {:.3}s), maxG {:.3}s, barOvhd {:.3}s, growBnd {}, shorts {:.2} (<{} cells)",
                    fr / n, dt, aw, mw, (mw - aw).max(0.0), mg, bo, pct(r.grow_bound as f64, fr), shorts as f64 / n, max_cells
                );
            }
        }
    }
}

// ---------------------------------------------------------------------------------------------
// Harness: save.json, command line, frame loop, report
// ---------------------------------------------------------------------------------------------
#[derive(Debug, Clone)]
enum Json {
    Null,
    Bool(bool),
    Num(f64),
    Str(String),
    Arr(Vec<Json>),
    Obj(Vec<(String, Json)>),
}

impl Json {
    fn get(&self, key: &str) -> Option<&Json> {
        match self {
            Json::Obj(o) => o.iter().find(|(k, _)| k == key).map(|(_, v)| v),
            _ => None,
        }
    }
    fn arr(&self) -> &[Json] {
        match self {
            Json::Arr(a) => a,
            _ => &[],
        }
    }
}

fn parse_json(text: &str) -> R<Json> {
    let c: Vec<char> = text.chars().collect();
    let mut p = 0usize;
    fn ws(c: &[char], p: &mut usize) {
        while *p < c.len() && c[*p].is_whitespace() {
            *p += 1;
        }
    }
    fn value(c: &[char], p: &mut usize) -> R<Json> {
        ws(c, p);
        if *p >= c.len() {
            return Err("unexpected end of json".into());
        }
        match c[*p] {
            '{' => {
                *p += 1;
                let mut out = Vec::new();
                loop {
                    ws(c, p);
                    if c[*p] == '}' {
                        *p += 1;
                        break;
                    }
                    let k = match value(c, p)? {
                        Json::Str(s) => s,
                        _ => return Err("json object key is not a string".into()),
                    };
                    ws(c, p);
                    *p += 1; // ':'
                    out.push((k, value(c, p)?));
                    ws(c, p);
                    if c[*p] == ',' {
                        *p += 1;
                    }
                }
                Ok(Json::Obj(out))
            }
            '[' => {
                *p += 1;
                let mut out = Vec::new();
                loop {
                    ws(c, p);
                    if c[*p] == ']' {
                        *p += 1;
                        break;
                    }
                    out.push(value(c, p)?);
                    ws(c, p);
                    if c[*p] == ',' {
                        *p += 1;
                    }
                }
                Ok(Json::Arr(out))
            }
            '"' => {
                *p += 1;
                let mut s = String::new();
                while c[*p] != '"' {
                    if c[*p] == '\\' {
                        *p += 1;
                        match c[*p] {
                            'n' => s.push('\n'),
                            't' => s.push('\t'),
                            'r' => s.push('\r'),
                            'u' => {
                                let hex: String = c[*p + 1..*p + 5].iter().collect();
                                s.push(char::from_u32(u32::from_str_radix(&hex, 16).unwrap_or(63)).unwrap_or('?'));
                                *p += 4;
                            }
                            other => s.push(other),
                        }
                    } else {
                        s.push(c[*p]);
                    }
                    *p += 1;
                }
                *p += 1;
                Ok(Json::Str(s))
            }
            't' => {
                *p += 4;
                Ok(Json::Bool(true))
            }
            'f' => {
                *p += 5;
                Ok(Json::Bool(false))
            }
            'n' => {
                *p += 4;
                Ok(Json::Null)
            }
            _ => {
                let start = *p;
                while *p < c.len() && (c[*p].is_ascii_digit() || "+-.eE".contains(c[*p])) {
                    *p += 1;
                }
                let s: String = c[start..*p].iter().collect();
                s.parse::<f64>().map(Json::Num).map_err(|_| format!("bad json number {s}"))
            }
        }
    }
    value(&c, &mut p)
}

/// Every run simulates this long. A script whose cycle is too slow to harvest the reported item
/// MIN_HARVESTS times in that window keeps running until it has, up to MAX_RUN_SECONDS, because
/// the steady-state rate needs at least two harvests to measure the time between them.
const RUN_SECONDS: f64 = 60.0;
const MIN_HARVESTS: usize = 3;
const MAX_RUN_SECONDS: f64 = 600.0;
/// Real (wall-clock) seconds one run may take before it is stopped with an error. Slow runs make
/// a variant search crawl, so the script being run has to be made cheaper to simulate.
const WALL_LIMIT_SECONDS: f64 = 10.0;

// ---- Leaderboards ------------------------------------------------------------------------------
// From the game's LeaderboardSO assets (resources.assets) and BuiltinFunctions.LeaderboardRun /
// MainSim.StartLeaderboard / MainSim.LeaderboardExecutionFinished in Core.dll.

#[derive(Clone, Copy, PartialEq)]
enum LbKind {
    /// LeaderboardType.reset: start from nothing, succeed by unlocking the leaderboard again
    Reset,
    /// LeaderboardType.farm_resources: everything unlocked, succeed by holding the goal items
    Farm,
}

struct Lb {
    name: &'static str,
    kind: LbKind,
    single_drone: bool,
    /// needs the mining DLC, which this simulator does not port
    dlc: bool,
    start: &'static [(&'static str, f64)],
    goal: &'static [(&'static str, f64)],
}

static LEADERBOARDS: &[Lb] = &[
    Lb { name: "bamboo", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[("power", 1e9), ("rice", 1e9)], goal: &[("bamboo", 500000000.0)] },
    Lb { name: "bamboo_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9), ("rice", 1e9)], goal: &[("bamboo", 25000000.0)] },
    Lb { name: "cactus", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("pumpkin", 1e9), ("power", 1e9)], goal: &[("cactus", 33554432.0)] },
    Lb { name: "cactus_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("pumpkin", 1e9), ("power", 1e9)], goal: &[("cactus", 131072.0)] },
    Lb { name: "carrots", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("power", 1e9), ("hay", 1e9), ("wood", 1e9)], goal: &[("carrot", 2000000000.0)] },
    Lb { name: "carrots_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("power", 1e9), ("hay", 1e9), ("wood", 1e9)], goal: &[("carrot", 100000000.0)] },
    Lb { name: "dinosaur", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("cactus", 1e9), ("power", 1e9)], goal: &[("bone", 33488928.0)] },
    Lb { name: "dynamite", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[("power", 1e9)], goal: &[("dynamite", 10000000.0)] },
    Lb { name: "dynamite_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9)], goal: &[("dynamite", 100000.0)] },
    Lb { name: "fastest_reset", kind: LbKind::Reset, single_drone: false, dlc: false, start: &[], goal: &[] },
    Lb { name: "fastest_underground_reset", kind: LbKind::Reset, single_drone: false, dlc: true, start: &[], goal: &[] },
    Lb { name: "hay", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("power", 1e9)], goal: &[("hay", 2000000000.0)] },
    Lb { name: "hay_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("power", 1e9)], goal: &[("hay", 100000000.0)] },
    Lb { name: "maze", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("weird_substance", 1e9), ("power", 1e9)], goal: &[("gold", 9863168.0)] },
    Lb { name: "maze_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("weird_substance", 1e9), ("power", 1e9)], goal: &[("gold", 616448.0)] },
    Lb { name: "mushrooms", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[("power", 1e9)], goal: &[("mushroom", 240000.0)] },
    Lb { name: "mushrooms_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9)], goal: &[("mushroom", 30000.0)] },
    Lb { name: "ores", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[("power", 1e9)], goal: &[("quartz", 20000.0)] },
    Lb { name: "ores_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9)], goal: &[("quartz", 4000.0)] },
    Lb { name: "pumpkins", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("carrot", 1e9), ("power", 1e9)], goal: &[("pumpkin", 200000000.0)] },
    Lb { name: "pumpkins_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("carrot", 1e9), ("power", 1e9)], goal: &[("pumpkin", 10000000.0)] },
    Lb { name: "pyramids", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[], goal: &[("power", 150000.0)] },
    Lb { name: "pyramids_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[], goal: &[("power", 30000.0)] },
    Lb { name: "rice", kind: LbKind::Farm, single_drone: false, dlc: true, start: &[("power", 1e9)], goal: &[("rice", 2000000.0)] },
    Lb { name: "rice_single", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9)], goal: &[("rice", 100000.0)] },
    Lb { name: "sunflowers", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("carrot", 1e9)], goal: &[("power", 100000.0)] },
    Lb { name: "sunflowers_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("carrot", 1e9)], goal: &[("power", 10000.0)] },
    Lb { name: "treasure_map", kind: LbKind::Farm, single_drone: true, dlc: true, start: &[("power", 1e9)], goal: &[("gold", 115000.0)] },
    Lb { name: "wood", kind: LbKind::Farm, single_drone: false, dlc: false, start: &[("power", 1e9)], goal: &[("wood", 10000000000.0)] },
    Lb { name: "wood_single", kind: LbKind::Farm, single_drone: true, dlc: false, start: &[("power", 1e9)], goal: &[("wood", 500000000.0)] },
];

/// BuiltinFunctions.resetUnlocks: what every leaderboard run (and a fresh reset) starts with
static RESET_UNLOCKS: &[&str] = &[
    "loops", "for", "range", "if", "else", "elif", "debug", "debug_2", "timing", "lists", "dictionaries", "costs",
    "auto_unlock", "operators", "variables", "Items", "clear", "senses", "utilities", "can_harvest", "Entities",
    "get_world_size", "till", "use_item", "trade", "move", "multi_trade", "get_active_power", "North", "East",
    "South", "West", "functions", "import", "simulation", "get_water", "measure", "max_drones", "num_drones",
    "get_drone_id", "spawn_drone", "send", "receive", "underground_senses",
];

/// Every run of a leaderboard is repeated until the runs add up to this much game time, and the
/// score is their mean (MainSim.MIN_LEADERBOARD_TIME, two hours).
const LEADERBOARD_TOTAL_SECONDS: f64 = 7200.0;
/// A leaderboard run lasts until the script ends; one that has not ended by now is stopped.
const LEADERBOARD_MAX_RUN_SECONDS: f64 = 7200.0;
/// Real seconds one leaderboard run may take (it simulates far more than the usual minute).
const LEADERBOARD_WALL_LIMIT_SECONDS: f64 = 120.0;
/// LEADERBOARD_MAX_RUN_SECONDS, or TFWR_MAX_RUN_S game seconds when set (a search aid, not the
/// game: mutation searches cap hung variants at a little over the baseline's time instead of
/// simulating two hours of a stuck farm). Not part of the run-cache key: use TFWR_RUN_CACHE=0.
fn lb_max_run_seconds() -> f64 {
    static V: std::sync::OnceLock<f64> = std::sync::OnceLock::new();
    *V.get_or_init(|| {
        std::env::var("TFWR_MAX_RUN_S").ok().and_then(|v| v.parse::<f64>().ok()).filter(|v| *v > 0.0).unwrap_or(LEADERBOARD_MAX_RUN_SECONDS)
    })
}

fn leaderboard(name: &str) -> Option<&'static Lb> {
    let n = name.trim().to_lowercase();
    let n = n.strip_prefix("leaderboards.").unwrap_or(&n);
    LEADERBOARDS.iter().find(|l| l.name == n)
}

/// BuiltinFunctions.GetUnlockStrings(ResourceManager.GetAllUnlocks(), singleDrone): every unlock
/// at its top level, except that a single-drone board gets no megafarm and expand only to level 5
/// (an 8x8 farm). Fastest reset starts from the reset unlocks alone.
fn leaderboard_unlocks(lb: &Lb) -> Vec<String> {
    let mut list: Vec<String> = RESET_UNLOCKS.iter().map(|s| s.to_string()).collect();
    if lb.kind == LbKind::Reset {
        return list;
    }
    for u in UNLOCKS.iter() {
        if u.name == "explosive_drill" {
            continue;
        }
        if !lb.single_drone || u.name != "megafarm" {
            list.push(u.name.to_string());
        }
        if u.max_level > 1 {
            if lb.single_drone && u.name == "expand" {
                list.push("expand_5".into());
            } else if !lb.single_drone || u.name != "megafarm" {
                list.push(format!("{}_{}", u.name, u.max_level));
            }
        }
    }
    list
}

fn leaderboard_items(lb: &Lb) -> Items {
    let mut items = empty_items();
    for (name, n) in lb.start.iter() {
        items[item_id(name)] = *n;
    }
    items
}

/// The success condition MainSim.LeaderboardExecutionFinished checks once the program has ended.
fn leaderboard_success(sim: &Sim, lb: &Lb) -> bool {
    match lb.kind {
        LbKind::Reset => sim.num_unlocked(if lb.name == "fastest_reset" { "leaderboard" } else { "underground_leaderboard" }) > 0,
        LbKind::Farm => lb.goal.iter().all(|(name, n)| sim.items[item_id(name)] >= *n),
    }
}

/// A script that only calls leaderboard_run(Leaderboards.X, "file", speedup) names the board and
/// the file to run; returns them.
fn leaderboard_call(code: &str) -> Option<(&'static Lb, String)> {
    let at = code.find("leaderboard_run(")?;
    let args = &code[at + "leaderboard_run(".len()..];
    let args = &args[..args.find(')')?];
    let mut parts = args.split(',');
    let lb = leaderboard(parts.next()?)?;
    let file = parts.next()?.trim().trim_matches(|c| c == '"' || c == '\'').to_string();
    Some((lb, file))
}

struct Config {
    script: std::path::PathBuf,
    item: Option<String>,
    unlocks: Vec<String>,
    items: Items,
    world_size: Option<i32>,
    max_drones: Option<i32>,
    fps: f64,
    echo: Echo,
    leaderboard: Option<&'static Lb>,
    /// --tweak (and --whatif's variants)
    tweak: Tweak,
    /// --profile: collect a ProfOut
    profile: bool,
    /// --audit: collect an AuditOut
    audit: bool,
    /// --fork-at: (base script, unlock, level): the base script runs until it has bought that
    /// level and its spawned drones have ended, then this config's script starts on that farm
    fork: Option<(std::path::PathBuf, &'static str, i32)>,
}

struct RunResult {
    elapsed: f64,
    start_items: Items,
    end_items: Items,
    collected: Vec<(i64, Items)>,
    finished: bool,
    error: Option<String>,
    warnings: Vec<(String, u64)>,
    output: Vec<String>,
    stat_best: Items,
    world: (i32, i32),
    max_drones: i32,
    ticks_per_second: f64,
    /// leaderboard runs: whether the success condition held when the program ended
    lb_success: bool,
    /// leaderboard runs: game seconds at which the success condition first held
    goal_at: Option<f64>,
    /// --profile
    prof: Option<Box<ProfOut>>,
    /// --audit
    audit: Option<Box<AuditOut>>,
    /// CACTUS_LB_DIAG=1|2
    cactus_lb: Option<Vec<CactLbRoundSnap>>,
}

/// Set by run_stream once it needs no more results: runs still under way stop at their next frame.
/// run_stream: the first job no longer needed (usize::MAX: all may be); a run of a job at or past
/// it stops at its next frame
static STOP_FROM: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(usize::MAX);
/// run_stream packs a job and the game time its run has reached into one word for the coordinator
/// (see run_stream): the job in the top PROGRESS_JOB_BITS bits, the time in whole nanoseconds below
const PROGRESS_TIME_BITS: u32 = 43;
const PROGRESS_IDLE: u64 = u64::MAX;
thread_local! {
    /// the run_stream job this thread runs and its progress word (none outside run_stream)
    static RUN_JOB: Cell<(usize, *const std::sync::atomic::AtomicU64)> = const { Cell::new((usize::MAX, std::ptr::null())) };
}

fn run_once(cfg: &Config, seed: i32) -> R<RunResult> {
    let key = run_cache::key(cfg, seed);
    if let Some(k) = key {
        if let Some(r) = run_cache::load(cfg, k) {
            return Ok(r);
        }
        run_cache::DEPS.with(|d| *d.borrow_mut() = Some(Vec::new()));
    }
    let r = run_once_inner(cfg, seed);
    if let Some(k) = key {
        let deps = run_cache::DEPS.with(|d| d.borrow_mut().take()).unwrap_or_default();
        if let Ok(r) = &r {
            run_cache::store(cfg, k, &deps, r);
        }
    }
    cov_harvest(seed, r.as_ref().map_or(-1.0, |x| x.elapsed));
    tick_harvest();
    act_waste_harvest();
    rf_harvest_run();
    tr_harvest_run();
    lap_harvest_run();
    r
}

/// Run cache: a finished run's result, by everything that decides it (this simulator's own source,
/// the config, the seed, the text of every script file the run read), so a script that has not
/// changed since an earlier command (the base of an A/B comparison, re-run for every candidate) is
/// not simulated again. Shared by every command on the machine under $TFWR_RUN_CACHE_DIR (default
/// ~/.cache/tfwr_sim_runs). Runs with --profile/--audit, COVERAGE/TICK_TSV, live echo, or any
/// environment variable this file reads set are never cached. TFWR_RUN_CACHE=0 turns it off.
mod run_cache {
    use super::*;
    use std::hash::Hasher;
    use std::sync::atomic::{AtomicUsize, Ordering};

    static SIM_SOURCE: &[u8] = include_bytes!(file!());
    pub static HITS: AtomicUsize = AtomicUsize::new(0);
    pub static LOOKUPS: AtomicUsize = AtomicUsize::new(0);
    const MAGIC: &[u8] = b"TFWRRC3\n";

    thread_local! {
        /// the script files (as read_source was asked for them) the run under way has read
        pub static DEPS: RefCell<Option<Vec<std::path::PathBuf>>> = const { RefCell::new(None) };
    }

    pub fn note_dep(path: &std::path::Path) {
        DEPS.with(|d| {
            if let Some(v) = d.borrow_mut().as_mut() {
                if !v.iter().any(|p| p == path) {
                    v.push(path.to_path_buf());
                }
            }
        });
    }

    #[derive(Clone, Copy, PartialEq, Eq)]
    pub struct Key(u64, u64);

    struct H(std::hash::DefaultHasher, std::hash::DefaultHasher);
    impl H {
        fn new() -> H {
            let mut b = std::hash::DefaultHasher::new();
            b.write_u64(0x9e37_79b9_7f4a_7c15);
            H(std::hash::DefaultHasher::new(), b)
        }
        fn bytes(&mut self, x: &[u8]) {
            self.0.write_usize(x.len());
            self.0.write(x);
            self.1.write_usize(x.len());
            self.1.write(x);
        }
        fn u64(&mut self, x: u64) {
            self.bytes(&x.to_le_bytes());
        }
        fn str(&mut self, x: &str) {
            self.bytes(x.as_bytes());
        }
        fn done(&self) -> Key {
            Key(self.0.finish(), self.1.finish())
        }
    }

    fn hash_bytes(x: &[u8]) -> Key {
        let mut h = H::new();
        h.bytes(x);
        h.done()
    }

    struct Global {
        on: bool,
        dir: std::path::PathBuf,
        source: Key,
    }

    fn global() -> &'static Global {
        static G: std::sync::OnceLock<Global> = std::sync::OnceLock::new();
        G.get_or_init(|| {
            let mut on = std::env::var("TFWR_RUN_CACHE").map_or(true, |v| v != "0" && !v.is_empty());
            // any variable this simulator reads (diagnostics, ceilings): its side output or effect
            // is not in the cached result, so such commands simulate every run
            let src = String::from_utf8_lossy(SIM_SOURCE);
            for pat in ["env::var(\"", "env::var_os(\""] {
                for (i, _) in src.match_indices(pat) {
                    let rest = &src[i + pat.len()..];
                    if let Some(end) = rest.find('"') {
                        let name = &rest[..end];
                        if !name.is_empty() && !["TFWR_RUN_CACHE", "TFWR_RUN_CACHE_DIR", "HOME", "USERPROFILE"].contains(&name) && std::env::var_os(name).map_or(false, |v| !v.is_empty()) {
                            on = false;
                        }
                    }
                }
            }
            let dir = match std::env::var_os("TFWR_RUN_CACHE_DIR") {
                Some(d) if !d.is_empty() => std::path::PathBuf::from(d),
                _ => {
                    let home = std::env::var_os("HOME").or_else(|| std::env::var_os("USERPROFILE"));
                    match home {
                        Some(h) => std::path::PathBuf::from(h).join(".cache").join("tfwr_sim_runs"),
                        None => {
                            on = false;
                            std::path::PathBuf::new()
                        }
                    }
                }
            };
            if on && std::fs::create_dir_all(&dir).is_err() {
                on = false;
            }
            if on {
                extern "C" {
                    fn atexit(cb: extern "C" fn()) -> i32;
                }
                extern "C" fn summary() {
                    let h = HITS.load(Ordering::Relaxed);
                    if h > 0 {
                        eprintln!("note: {} of {} runs came from the run cache (identical sim source, scripts, config and seed); TFWR_RUN_CACHE=0 simulates them all", h, LOOKUPS.load(Ordering::Relaxed));
                    }
                }
                unsafe {
                    atexit(summary);
                }
            }
            Global { on, dir, source: hash_bytes(SIM_SOURCE) }
        })
    }

    fn variant_name(p: &std::path::Path) -> String {
        let (real, defines) = split_variant(p);
        let mut s = real.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
        for (k, v) in defines {
            s.push('@');
            s.push_str(&k);
            s.push('=');
            s.push_str(&v);
        }
        s
    }

    fn parent_of(p: &std::path::Path) -> std::path::PathBuf {
        split_variant(p).0.parent().map(|p| p.to_path_buf()).unwrap_or_default()
    }

    pub fn key(cfg: &Config, seed: i32) -> Option<Key> {
        let g = global();
        if !g.on || cfg.profile || cfg.audit || cfg.echo == Echo::Live {
            return None;
        }
        if COV_ON.load(Ordering::Relaxed) || TICK_ON.load(Ordering::Relaxed) {
            return None;
        }
        let mut h = H::new();
        h.u64(g.source.0);
        h.u64(g.source.1);
        h.u64(seed as i64 as u64);
        h.str(&variant_name(&cfg.script));
        h.str(cfg.item.as_deref().unwrap_or("\u{0}"));
        h.u64(cfg.unlocks.len() as u64);
        for u in &cfg.unlocks {
            h.str(u);
        }
        h.u64(cfg.items.len() as u64);
        for x in &cfg.items {
            h.u64(x.to_bits());
        }
        h.u64(cfg.world_size.map_or(u64::MAX, |x| x as u64));
        h.u64(cfg.max_drones.map_or(u64::MAX, |x| x as u64));
        h.u64(cfg.fps.to_bits());
        h.u64(match cfg.echo {
            Echo::Live => 0,
            Echo::Buffered => 1,
            Echo::Off => 2,
        });
        h.str(cfg.leaderboard.map_or("\u{0}", |l| l.name));
        h.str(&format!("{:?}", cfg.tweak));
        match &cfg.fork {
            Some((b, u, l)) => {
                h.str(&variant_name(b));
                h.str(u);
                h.u64(*l as u64);
                h.u64((parent_of(b) == parent_of(&cfg.script)) as u64);
            }
            None => h.str("\u{0}"),
        }
        Some(h.done())
    }

    /// a dependency as stored: relative to the script's folder (S), the fork base's folder (F) or
    /// absolute (A), so the same files in another folder (another session's copy) match too
    fn dep_name(cfg: &Config, p: &std::path::Path) -> String {
        let parent = parent_of(p);
        let name = p.file_name().map(|n| n.to_string_lossy().into_owned()).unwrap_or_default();
        if parent == parent_of(&cfg.script) {
            format!("S{}", name)
        } else if cfg.fork.as_ref().map_or(false, |(b, _, _)| parent == parent_of(b)) {
            format!("F{}", name)
        } else {
            format!("A{}", p.to_string_lossy())
        }
    }

    fn dep_path(cfg: &Config, name: &str) -> Option<std::path::PathBuf> {
        let rest = name.get(1..)?;
        match name.as_bytes()[0] {
            b'S' => Some(parent_of(&cfg.script).join(rest)),
            b'F' => Some(parent_of(&cfg.fork.as_ref()?.0).join(rest)),
            b'A' => Some(std::path::PathBuf::from(rest)),
            _ => None,
        }
    }

    fn dep_hash(p: &std::path::Path) -> Key {
        match read_source(p) {
            Some(t) => hash_bytes(t.as_bytes()),
            None => Key(0, 0),
        }
    }

    fn file_of(k: Key) -> std::path::PathBuf {
        global().dir.join(format!("{:016x}{:016x}", k.0, k.1))
    }

    struct W(Vec<u8>);
    impl W {
        fn u64(&mut self, x: u64) {
            self.0.extend_from_slice(&x.to_le_bytes());
        }
        fn f64(&mut self, x: f64) {
            self.u64(x.to_bits());
        }
        fn str(&mut self, x: &str) {
            self.u64(x.len() as u64);
            self.0.extend_from_slice(x.as_bytes());
        }
        /// length, then (index, value) for the non-zero entries only (harvests touch one or two)
        fn items(&mut self, x: &Items) {
            self.u32(x.len() as u32);
            self.u32(x.iter().filter(|v| v.to_bits() != 0).count() as u32);
            for (i, v) in x.iter().enumerate() {
                if v.to_bits() != 0 {
                    self.u32(i as u32);
                    self.f64(*v);
                }
            }
        }
        fn u32(&mut self, x: u32) {
            self.0.extend_from_slice(&x.to_le_bytes());
        }
    }
    struct Rd<'a>(&'a [u8]);
    impl<'a> Rd<'a> {
        fn u64(&mut self) -> Option<u64> {
            let (a, b) = self.0.split_at_checked(8)?;
            self.0 = b;
            Some(u64::from_le_bytes(a.try_into().ok()?))
        }
        fn f64(&mut self) -> Option<f64> {
            Some(f64::from_bits(self.u64()?))
        }
        fn len(&mut self) -> Option<usize> {
            let n = self.u64()? as usize;
            if n > self.0.len() {
                return None;
            }
            Some(n)
        }
        fn str(&mut self) -> Option<String> {
            let n = self.len()?;
            let (a, b) = self.0.split_at_checked(n)?;
            self.0 = b;
            String::from_utf8(a.to_vec()).ok()
        }
        fn u32(&mut self) -> Option<u32> {
            let (a, b) = self.0.split_at_checked(4)?;
            self.0 = b;
            Some(u32::from_le_bytes(a.try_into().ok()?))
        }
        fn items(&mut self) -> Option<Items> {
            let n = self.u32()? as usize;
            let nz = self.u32()? as usize;
            if n > 4096 || nz > n {
                return None;
            }
            let mut x = vec![0.0; n];
            for _ in 0..nz {
                let i = self.u32()? as usize;
                *x.get_mut(i)? = self.f64()?;
            }
            Some(x)
        }
    }

    pub fn store(cfg: &Config, k: Key, deps: &[std::path::PathBuf], r: &RunResult) {
        if r.error.is_some() || r.prof.is_some() || r.audit.is_some() || r.cactus_lb.is_some() {
            return;
        }
        let mut w = W(MAGIC.to_vec());
        w.u64(k.0);
        w.u64(k.1);
        w.u64(deps.len() as u64);
        for d in deps {
            w.str(&dep_name(cfg, d));
            let h = dep_hash(d);
            w.u64(h.0);
            w.u64(h.1);
        }
        w.f64(r.elapsed);
        w.items(&r.start_items);
        w.items(&r.end_items);
        w.u64(r.collected.len() as u64);
        for (t, it) in &r.collected {
            w.u64(*t as u64);
            w.items(it);
        }
        w.u64(r.finished as u64);
        w.u64(r.warnings.len() as u64);
        for (s, n) in &r.warnings {
            w.str(s);
            w.u64(*n);
        }
        w.u64(r.output.len() as u64);
        for s in &r.output {
            w.str(s);
        }
        w.items(&r.stat_best);
        w.u64(r.world.0 as i64 as u64);
        w.u64(r.world.1 as i64 as u64);
        w.u64(r.max_drones as i64 as u64);
        w.f64(r.ticks_per_second);
        w.u64(r.lb_success as u64);
        match r.goal_at {
            Some(t) => {
                w.u64(1);
                w.f64(t);
            }
            None => w.u64(0),
        }
        w.0.extend_from_slice(b"END");
        let path = file_of(k);
        let tmp = path.with_extension(format!("tmp{}_{:?}", std::process::id(), std::thread::current().id()).replace(|c: char| !c.is_ascii_alphanumeric(), "_"));
        if std::fs::write(&tmp, &w.0).is_ok() && std::fs::rename(&tmp, &path).is_err() {
            let _ = std::fs::remove_file(&tmp);
        }
        // now and then, forget entries nobody has used for three days
        if k.0 % 512 == 0 {
            if let Ok(rd) = std::fs::read_dir(&global().dir) {
                let old = std::time::SystemTime::now() - std::time::Duration::from_secs(3 * 86400);
                for e in rd.flatten() {
                    if e.metadata().ok().and_then(|m| m.modified().ok()).map_or(false, |t| t < old) {
                        let _ = std::fs::remove_file(e.path());
                    }
                }
            }
        }
    }

    pub fn load(cfg: &Config, k: Key) -> Option<RunResult> {
        LOOKUPS.fetch_add(1, Ordering::Relaxed);
        let path = file_of(k);
        let data = std::fs::read(&path).ok()?;
        let r = parse(cfg, k, &data)?;
        HITS.fetch_add(1, Ordering::Relaxed);
        // mark it used (for the three-day sweep)
        if let Ok(f) = std::fs::File::options().append(true).open(&path) {
            let _ = f.set_modified(std::time::SystemTime::now());
        }
        Some(r)
    }

    fn parse(cfg: &Config, k: Key, data: &[u8]) -> Option<RunResult> {
        let rest = data.strip_prefix(MAGIC)?.strip_suffix(b"END")?;
        let mut r = Rd(rest);
        if (r.u64()?, r.u64()?) != (k.0, k.1) {
            return None;
        }
        let ndeps = r.len()?;
        for _ in 0..ndeps {
            let name = r.str()?;
            let want = Key(r.u64()?, r.u64()?);
            let p = dep_path(cfg, &name)?;
            if dep_hash(&p) != want {
                return None;
            }
        }
        let elapsed = r.f64()?;
        let start_items = r.items()?;
        let end_items = r.items()?;
        let n = r.len()?;
        let mut collected = Vec::with_capacity(n);
        for _ in 0..n {
            collected.push((r.u64()? as i64, r.items()?));
        }
        let finished = r.u64()? != 0;
        let n = r.len()?;
        let mut warnings = Vec::with_capacity(n);
        for _ in 0..n {
            warnings.push((r.str()?, r.u64()?));
        }
        let n = r.len()?;
        let mut output = Vec::with_capacity(n);
        for _ in 0..n {
            output.push(r.str()?);
        }
        let stat_best = r.items()?;
        let world = (r.u64()? as i64 as i32, r.u64()? as i64 as i32);
        let max_drones = r.u64()? as i64 as i32;
        let ticks_per_second = r.f64()?;
        let lb_success = r.u64()? != 0;
        let goal_at = match r.u64()? {
            0 => None,
            _ => Some(r.f64()?),
        };
        if !r.0.is_empty() {
            return None;
        }
        Some(RunResult { elapsed, start_items, end_items, collected, finished, error: None, warnings, output, stat_best, world, max_drones, ticks_per_second, lb_success, goal_at, prof: None, audit: None, cactus_lb: None })
    }
}

fn run_once_inner(cfg: &Config, seed: i32) -> R<RunResult> {
    // dropped last, once everything else of the run is gone
    let _sweep = ScopeSweep;
    let name = split_variant(&cfg.script).0.file_stem().and_then(|s| s.to_str()).unwrap_or("main").to_string();
    let code = match read_source(&cfg.script) {
        Some(c) => c,
        None => {
            let e = std::fs::read_to_string(&cfg.script).err().map(|e| e.to_string()).unwrap_or_default();
            return Err(format!("cannot read {}: {}", cfg.script.display(), e));
        }
    };
    let tree = parse_kept_source(&name, &code)?;
    let sh = Rc::new(Shared {
        op_duration_ns: Cell::new(2500000),
        current_time: Cell::new(0),
        echo: cfg.echo,
        dir: split_variant(&cfg.script).0.parent().map(|p| p.to_path_buf()).unwrap_or_default(),
        output: RefCell::new(Vec::new()),
        warnings: RefCell::new(HashMap::new()),
        lb_nodes: Cell::new(cfg.leaderboard.map(|_| 0)),
        lb_modules: RefCell::new(HashSet::new()),
        trees: RefCell::new(Vec::new()),
    });
    let override_size = match cfg.world_size {
        Some(n) => (n, n),
        None => (0, 0),
    };
    let mut sim = Sim::new(sh.clone(), &cfg.unlocks, cfg.items.clone(), seed, override_size, cfg.max_drones);
    if cfg.tweak.crn {
        sim.enable_crn(seed);
    }
    sim.give = give_parse(&name);
    sim.pcu_on = std::env::var("PRE_COMP_MODULE").map_or(true, |m| m.is_empty() || m == name);
    // SUN_GROW=[mod@]size:factor[;...]: diagnostic, sunflower grow time x factor while world size == size
    if let Ok(g) = std::env::var("SUN_GROW") {
        for part in g.split(';').filter(|p| !p.is_empty()) {
            let (m, rest) = match part.split_once('@') { Some((m, r)) => (Some(m), r), None => (None, part) };
            if m.is_some_and(|m| m != name) { continue; }
            let (a, b) = rest.split_once(':').unwrap();
            sim.sun_grow.push((a.parse().unwrap(), b.parse().unwrap()));
        }
    }
    if cfg.tweak.speed != 1.0 || cfg.tweak.compute != 1.0 || cfg.tweak.grow != 1.0 || cfg.tweak.power != 1.0 || cfg.tweak.yields || cfg.tweak.costs || cfg.tweak.until.is_some() || cfg.tweak.poly_comp || cfg.tweak.pre_comp || cfg.tweak.full_water || cfg.tweak.free_water || cfg.tweak.water_crop_mask != 0 || cfg.tweak.water_pre || cfg.tweak.water_post || cfg.tweak.free_fert || cfg.tweak.water_rate != 1.0 {
        sim.tweak = cfg.tweak.clone();
        let sf = sim.speed_factor;
        sim.change_execution_speed(sf);
    }
    if cfg.profile || std::env::var("POWER_FREE").is_ok() {
        sim.prof = Some(Box::new(Prof::new(sim.max_drones())));
    }
    if cfg.audit {
        sim.audit = Some(Box::new(Audit::new()));
        if sim.cact_prof.is_none() {
            sim.cact_prof = Some(Box::new(CactProf::new(seed, None)));
        }
    } else if cactus_lb_diag_level() > 0 && sim.cact_prof.is_none() {
        sim.cact_prof = Some(Box::new(CactProf::new(seed, None)));
    }
    let start_items = sim.items.clone();
    let world = (sim.wx, sim.wy);
    let max_drones = sim.max_drones();
    let ticks_per_second = 1e9 / sim.op_duration as f64;
    // Execution's constructor registers the main file's code; too much of it stops the run.
    let code_check = register_leaderboard_code(&sh, &name, &tree);
    sh.trees.borrow_mut().push(tree.clone());
    // --fork-at: the base script runs first; `tree` waits for the hand-over
    let mut fork_tree: Option<Rc<Node>> = None;
    match &cfg.fork {
        Some((base, n, l)) => {
            let bname = split_variant(base).0.file_stem().and_then(|s| s.to_str()).unwrap_or("base").to_string();
            let bcode = read_source(base).ok_or_else(|| format!("cannot read {}", base.display()))?;
            let btree = parse_kept_source(&bname, &bcode)?;
            sh.trees.borrow_mut().push(btree.clone());
            sim.fork_at = Some((*n, *l));
            sim.start_program_execution(btree);
            fork_tree = Some(tree);
        }
        None => sim.start_program_execution(tree),
    }
    if let Err(e) = code_check {
        sim.error = Some(e);
    }
    let lb = cfg.leaderboard;
    let mut goal_at: Option<f64> = None;
    let item_id = cfg.item.as_deref().map(item_id);
    let (mut limit, max_limit, wall_limit) = match lb {
        Some(_) => (
            dur_from_seconds(lb_max_run_seconds()),
            dur_from_seconds(lb_max_run_seconds()),
            LEADERBOARD_WALL_LIMIT_SECONDS,
        ),
        None => (dur_from_seconds(RUN_SECONDS), dur_from_seconds(MAX_RUN_SECONDS), WALL_LIMIT_SECONDS),
    };
    // MainSim.Update: goalTime = sim.CurrentTime + min(deltaTime, 0.2) * TimeFactor, once per frame
    let frame = dur_from_seconds((1.0 / cfg.fps).min(0.2));
    let wall_start = std::time::Instant::now();
    loop {
        while sim.current_time < limit && sim.error.is_none() && !sim.finished {
            if wall_start.elapsed().as_secs_f64() > wall_limit {
                sim.error = Some(format!(
                    "something in this run is taking too long, make an optimization that keeps this run under {}s for whatever code you are running and push it (stopped after {:.1}s of real time at {:.1}s game time){}",
                    wall_limit,
                    wall_start.elapsed().as_secs_f64(),
                    dur_seconds(sim.current_time),
                    sim.drone_report()
                ));
                break;
            }
            let (job, slot) = RUN_JOB.with(|j| j.get());
            if job != usize::MAX {
                if job >= STOP_FROM.load(std::sync::atomic::Ordering::Relaxed) {
                    return Err("abandoned".into());
                }
                // where this run has got to: its time can only grow from here
                let t = (sim.current_time.max(0) as u64).min((1u64 << PROGRESS_TIME_BITS) - 1);
                unsafe { (*slot).store(((job as u64) << PROGRESS_TIME_BITS) | t, std::sync::atomic::Ordering::Relaxed) };
            }
            let goal_time = (sim.current_time + frame).min(limit);
            while !sim.run_next_step(goal_time) {
                if sim.error.is_some() || sim.finished || sim.until_at.is_some() || (sim.fork_hit && fork_tree.is_some() && sim.main_alone()) {
                    break;
                }
            }
            if fork_tree.is_some() && sim.error.is_none() {
                if sim.fork_hit && sim.main_alone() {
                    // --fork-at: the base script stops here (as if the player pressed stop) and
                    // the measured script starts from its top on the same farm, items and time
                    sim.stop_program_execution();
                    {
                        // the hand-over waits until only the main drone is left: a fork point
                        // inside a multi-drone stretch silently starts much later than the buy
                        static WARNED: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
                        let late = dur_seconds(sim.current_time) - sim.fork_hit_t;
                        if late > 2.0 && !WARNED.swap(true, std::sync::atomic::Ordering::Relaxed) {
                            eprintln!(
                                "warning: --fork-at {}={}: the fork starts {:.1}s after the buy (the base script kept running until only the main drone was left); changes to code that ran in between are not measured",
                                sim.fork_at.map_or("", |f| f.0), sim.fork_at.map_or(0, |f| f.1), late
                            );
                        }
                    }
                    sim.fork_at = None;
                    if sim.prof.is_some() {
                        // --profile with --fork-at covers only the measured script's part
                        let t = dur_seconds(sim.current_time);
                        let mut p = Prof::new(sim.max_drones());
                        p.start = t;
                        p.cap_t = t;
                        p.pw_t = t;
                        p.segs.push(SegInfo { label: "(before the fork)".into(), t, bottleneck: None, ready: t, drones: 0, slack_fns: Vec::new() });
                        p.seg_cap.push(0.0);
                        p.nopower.push(0.0);
                        p.inv.push((t, sim.items.clone()));
                        sim.prof = Some(Box::new(p));
                    }
                    if sim.audit.is_some() {
                        sim.audit = Some(Box::new(Audit::new()));
                    }
                    if let Some(cp) = &mut sim.cact_prof {
                        cp.reset();
                    }
                    sim.start_program_execution(fork_tree.take().unwrap());
                    continue;
                } else if sim.finished {
                    sim.error = Some("--fork-at: the base script ended before it bought the fork unlock".into());
                }
            }
            if let Some(t) = sim.until_at {
                // --until: the run ends the moment that unlock is bought
                sim.stop_program_execution();
                sim.set_time(t);
                if fork_tree.is_some() && sim.error.is_none() {
                    // the measured script never ran: its result would be the base script's,
                    // a silent +0.000 in a paired screen
                    let (fu, fl) = sim.fork_at.unwrap_or(("?", 0));
                    let (uu, ul) = cfg.tweak.until.unwrap_or(("?", 0));
                    sim.error = Some(if sim.fork_hit {
                        format!("--fork-at {}={}: bought at {:.1}s, but --until {}={} ended the run at {:.1}s before only the main drone was left, so the measured script never ran", fu, fl, sim.fork_hit_t, uu, ul, dur_seconds(t))
                    } else {
                        format!("--fork-at {}={}: --until {}={} ended the run at {:.1}s before the fork unlock was bought, so the measured script never ran (pick a fork point the base script buys earlier)", fu, fl, uu, ul, dur_seconds(t))
                    });
                }
                break;
            }
            if let Some(lb) = lb {
                if goal_at.is_none() && leaderboard_success(&sim, lb) {
                    goal_at = Some(dur_seconds(sim.current_time));
                }
            }
        }
        if lb.is_some() {
            if !sim.finished && sim.error.is_none() {
                sim.error = Some(format!(
                    "the script had not ended after {:.0}s of game time; a leaderboard run only ends when every drone has returned{}",
                    lb_max_run_seconds(),
                    sim.drone_report()
                ));
            }
            break;
        }
        let harvests = match item_id {
            Some(id) => sim.collected.iter().filter(|(_, b)| b[id] > 0.0).count(),
            None => MIN_HARVESTS,
        };
        if harvests >= MIN_HARVESTS || limit >= max_limit || sim.error.is_some() || sim.finished {
            break;
        }
        limit = (limit + dur_from_seconds(1.0)).min(max_limit);
    }
    let mut warnings: Vec<(String, u64)> = sh.warnings.borrow().iter().map(|(k, v)| (k.clone(), *v)).collect();
    warnings.sort();
    let output = std::mem::take(&mut *sh.output.borrow_mut());
    let lb_success = match lb {
        Some(lb) => sim.finished && sim.error.is_none() && (sim.until_at.is_some() || leaderboard_success(&sim, lb)),
        None => false,
    };
    let cactus_lb = if cactus_lb_diag_level() > 0 {
        sim.cact_prof.as_mut().map(|cp| std::mem::take(&mut cp.lb_rounds))
    } else {
        None
    };
    if let Some(cp) = &mut sim.cact_prof {
        cp.flush();
    }
    Ok(RunResult {
        elapsed: dur_seconds(sim.current_time),
        start_items,
        end_items: sim.items.clone(),
        collected: std::mem::take(&mut sim.collected),
        finished: sim.finished,
        error: sim.error.clone(),
        warnings,
        output,
        stat_best: sim.stat_best.clone(),
        world,
        max_drones,
        ticks_per_second,
        lb_success,
        goal_at,
        prof: sim.prof_finish(),
        audit: sim.audit_finish(sh.lb_nodes.get()),
        cactus_lb,
    })
}

fn group(n: f64) -> String {
    let neg = n < 0.0;
    let digits = format!("{:.0}", n.abs());
    let mut out = String::new();
    for (i, ch) in digits.chars().enumerate() {
        if i > 0 && (digits.len() - i) % 3 == 0 {
            out.push(',');
        }
        out.push(ch);
    }
    if neg { format!("-{}", out) } else { out }
}

/// What one run harvested of the reported item.
struct Harvests {
    /// (seconds, amount) of every harvest that gave the item
    events: Vec<(f64, f64)>,
    /// the amount harvested after the first full-size harvest up to the last one, and the seconds
    /// between those two: the steady state, if there were two full-size harvests
    steady: Option<(f64, f64)>,
    /// harvests under half the biggest one (a stray cactus cut on its own, say)
    small: usize,
}

/// The steady state runs from full-size harvest to full-size harvest, where full-size is at least
/// half the biggest harvest of the run. Starting or ending the window on a small extra harvest
/// would cut a cycle short and misread the rate.
fn harvests(cfg: &Config, r: &RunResult) -> Option<Harvests> {
    let id = item_id(cfg.item.as_deref()?);
    let events: Vec<(f64, f64)> = r.collected.iter().filter(|(_, b)| b[id] > 0.0).map(|(t, b)| (dur_seconds(*t), b[id])).collect();
    let biggest = events.iter().map(|e| e.1).fold(0.0, f64::max);
    let full: Vec<usize> = (0..events.len()).filter(|i| events[*i].1 * 2.0 >= biggest).collect();
    let mut steady = None;
    if full.len() >= 2 {
        let (first, last) = (full[0], full[full.len() - 1]);
        let span = events[last].0 - events[first].0;
        if span > 0.0 {
            steady = Some((events[first + 1..=last].iter().map(|e| e.1).sum(), span));
        }
    }
    let small = events.len() - full.len();
    Some(Harvests { events, steady, small })
}

/// Prints one run's report and returns what its steady state is made of, if it harvested often
/// enough to have one: the amount harvested after the first full-size harvest and the seconds
/// that took.
fn report(cfg: &Config, seed: i32, r: &RunResult) -> Option<(f64, f64)> {
    let item = &cfg.item;
    let mut rate_out = None;
    let minutes = r.elapsed / 60.0;
    println!(
        "seed {}: simulated {:.1}s ({:.2} min), world {}x{}, max drones {}, {:.1} ticks/s{}",
        seed,
        r.elapsed,
        minutes,
        r.world.0,
        r.world.1,
        r.max_drones,
        r.ticks_per_second,
        if r.finished { " - the script ended on its own" } else { "" }
    );
    for line in r.output.iter() {
        println!("  {}", line);
    }
    for (id, name) in ITEM_NAMES.iter().enumerate() {
        let delta = r.end_items[id] - r.start_items[id];
        if delta != 0.0 && (item.is_none() || item.as_deref() == Some(name) || delta < 0.0) {
            println!("  {:16} {:>18}  ({:>14} /min)", name, group(delta), group(delta / minutes));
        }
    }
    if let Some(it) = item {
        let id = item_id(it);
        let h = harvests(cfg, r).unwrap();
        let events = &h.events;
        if events.len() >= 2 {
            let gaps: Vec<f64> = events.windows(2).map(|w| w[1].0 - w[0].0).collect();
            let mean_gap = gaps.iter().sum::<f64>() / gaps.len() as f64;
            let min_gap = gaps.iter().cloned().fold(f64::INFINITY, f64::min);
            let max_gap = gaps.iter().cloned().fold(0.0, f64::max);
            let mean_size = events.iter().map(|e| e.1).sum::<f64>() / events.len() as f64;
            let min_size = events.iter().map(|e| e.1).fold(f64::INFINITY, f64::min);
            println!(
                "  {}: {} harvests, {} per harvest (min {}), {:.2}s between harvests (min {:.2}, max {:.2}), first at {:.2}s",
                it,
                events.len(),
                group(mean_size),
                group(min_size),
                mean_gap,
                min_gap,
                max_gap,
                events[0].0
            );
            if let Some((total, span)) = h.steady {
                let rate = total / span * 60.0;
                if h.small == 0 {
                    println!("  steady state (first harvest to last): {} {}/min", group(rate), it);
                } else {
                    println!(
                        "  steady state (first full-size harvest to last, {} smaller harvest{} counted in): {} {}/min",
                        h.small,
                        if h.small == 1 { "" } else { "s" },
                        group(rate),
                        it
                    );
                }
                rate_out = Some((total, span));
            }
        } else if r.error.is_none() {
            println!("  {}: {} harvest(s) in {:.0}s, too few for a steady-state rate", it, events.len(), r.elapsed);
        }
        let best = r.stat_best[id];
        if best > 0.0 {
            println!("  in-game inventory tooltip would read: highest {} {}/min", group(best), it);
        }
    }
    for (w, n) in r.warnings.iter() {
        println!("  warning x{}: {}", n, w);
    }
    if let Some(e) = &r.error {
        println!("  ERROR: {}", e);
    }
    rate_out
}

/// Runs cfg once per seed on a pool of `workers` threads; results come back in seed order.
fn run_parallel(cfg: &Config, seeds: &[i32], workers: usize) -> Vec<R<RunResult>> {
    let next = std::sync::atomic::AtomicUsize::new(0);
    let results: Vec<std::sync::Mutex<Option<R<RunResult>>>> = seeds.iter().map(|_| std::sync::Mutex::new(None)).collect();
    std::thread::scope(|scope| {
        for _ in 0..workers.min(seeds.len()).max(1) {
            let spawned = std::thread::Builder::new().stack_size(256 << 20).spawn_scoped(scope, || loop {
                let job = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if job >= seeds.len() {
                    break;
                }
                let r = run_once(cfg, seeds[job]);
                *results[job].lock().unwrap() = Some(r);
            });
            if let Err(e) = spawned {
                eprintln!("error: cannot start a worker thread: {}", e);
                std::process::exit(1);
            }
        }
    });
    results.into_iter().map(|m| m.into_inner().unwrap().unwrap_or_else(|| Err("the run did not finish".into()))).collect()
}

/// Runs cfg with seeds first_seed, first_seed + 1, ... on `workers` threads, each taking the next
/// run as soon as it finishes one (at most `limit` runs). `accept` sees the results in seed order
/// and returns false once it needs no more; runs already under way past that point are dropped.
/// With `budget` (accept stops once the runs' game times add up to it), a worker waits rather than
/// start a run that the results in hand and the runs under way (at the mean time so far) already
/// look like covering with a run to spare: those would mostly be dropped, and they would take
/// cores from the runs still needed. It starts one if the runs fall short after all. Until the
/// first result, when how long a run takes is not known yet, only FIRST_RUNS start: a short run
/// is back within milliseconds and the rest follow, while a long one (a reset needs two to four)
/// does not share the CPU with many runs that would only be dropped. The game time each run under
/// way has reached is a floor for its time: once the runs before a job are sure to cover the
/// budget, that job and every later one stop (STOP_FROM), as accept would drop them.
const FIRST_RUNS: usize = 4;
fn run_stream(cfg: &Config, first_seed: i32, workers: usize, limit: Option<usize>, budget: Option<f64>, mut accept: impl FnMut(i32, R<RunResult>) -> bool) {
    use std::sync::atomic::{AtomicUsize, Ordering};
    struct Progress {
        /// game time of every result received so far, in or out of order
        known: f64,
        received: usize,
        stop: bool,
    }
    let next = AtomicUsize::new(0);
    let progress = std::sync::Mutex::new(Progress { known: 0.0, received: 0, stop: false });
    let changed = std::sync::Condvar::new();
    let (tx, rx) = std::sync::mpsc::channel::<(usize, R<RunResult>)>();
    STOP_FROM.store(usize::MAX, Ordering::Relaxed);
    let nworkers = workers.max(1).min(limit.unwrap_or(usize::MAX).max(1));
    // each worker's job and how far its run has got (see RUN_JOB)
    let slots: Vec<std::sync::atomic::AtomicU64> = (0..nworkers).map(|_| std::sync::atomic::AtomicU64::new(PROGRESS_IDLE)).collect();
    std::thread::scope(|scope| {
        for w in 0..nworkers {
            let tx = tx.clone();
            let (next, progress, changed) = (&next, &progress, &changed);
            let slot = &slots[w];
            let spawned = std::thread::Builder::new().stack_size(256 << 20).spawn_scoped(scope, move || loop {
                {
                    let mut p = progress.lock().unwrap();
                    loop {
                        if p.stop {
                            return;
                        }
                        let stopped = next.load(Ordering::Relaxed) >= STOP_FROM.load(Ordering::Relaxed);
                        let covered = stopped || match budget {
                            Some(b) if p.received > 0 => {
                                let mean = p.known / p.received as f64;
                                let under_way = next.load(Ordering::Relaxed) - p.received;
                                p.known + (under_way as f64 - 1.0) * mean >= b
                            }
                            Some(_) => next.load(Ordering::Relaxed) >= FIRST_RUNS,
                            None => false,
                        };
                        if !covered {
                            break;
                        }
                        p = changed.wait(p).unwrap();
                    }
                }
                let job = next.fetch_add(1, Ordering::Relaxed);
                if limit.map_or(false, |l| job >= l) {
                    break;
                }
                let tracked = budget.is_some() && (job as u64) < (PROGRESS_IDLE >> PROGRESS_TIME_BITS);
                if tracked {
                    slot.store((job as u64) << PROGRESS_TIME_BITS, Ordering::Relaxed);
                    RUN_JOB.with(|j| j.set((job, slot as *const _)));
                }
                let r = run_once(cfg, first_seed.wrapping_add(job as i32));
                if tracked {
                    RUN_JOB.with(|j| j.set((usize::MAX, std::ptr::null())));
                    slot.store(PROGRESS_IDLE, Ordering::Relaxed);
                }
                if tx.send((job, r)).is_err() {
                    break;
                }
            });
            if let Err(e) = spawned {
                eprintln!("error: cannot start a worker thread: {}", e);
                std::process::exit(1);
            }
        }
        drop(tx);
        let mut pending: std::collections::BTreeMap<usize, R<RunResult>> = std::collections::BTreeMap::new();
        let mut want = 0usize;
        let mut accepting = true;
        // game time of the runs accepted so far, summed in the order accept sums them
        let mut accepted = 0.0f64;
        loop {
            let (job, r) = match rx.recv_timeout(std::time::Duration::from_millis(2)) {
                Ok(m) => m,
                Err(std::sync::mpsc::RecvTimeoutError::Timeout) => {
                    if let (Some(b), true) = (budget, accepting) {
                        // Floors for the jobs from `want` on, in order: a finished run's time, a
                        // running one's time so far. Once they cover the budget at job j, accept
                        // will stop at j or before (each time only grows, and so does a sum of them).
                        let mut floors: std::collections::HashMap<usize, f64> = std::collections::HashMap::new();
                        for sl in slots.iter() {
                            let v = sl.load(Ordering::Relaxed);
                            if v != PROGRESS_IDLE {
                                let t = v & ((1u64 << PROGRESS_TIME_BITS) - 1);
                                floors.insert((v >> PROGRESS_TIME_BITS) as usize, dur_seconds(t as i64));
                            }
                        }
                        let mut sum = accepted;
                        let mut j = want;
                        loop {
                            let f = match pending.get(&j) {
                                Some(Ok(r)) => r.elapsed,
                                Some(Err(_)) => break,
                                None => match floors.get(&j) {
                                    Some(&t) => t,
                                    None => break,
                                },
                            };
                            sum += f;
                            if sum >= b {
                                if j + 1 < STOP_FROM.load(Ordering::Relaxed) {
                                    STOP_FROM.store(j + 1, Ordering::Relaxed);
                                    changed.notify_all();
                                }
                                break;
                            }
                            j += 1;
                        }
                    }
                    continue;
                }
                Err(std::sync::mpsc::RecvTimeoutError::Disconnected) => break,
            };
            if !accepting {
                continue;
            }
            {
                let mut p = progress.lock().unwrap();
                p.known += r.as_ref().map(|r| r.elapsed).unwrap_or(0.0);
                p.received += 1;
            }
            pending.insert(job, r);
            while let Some(r) = pending.remove(&want) {
                let t = r.as_ref().map(|r| r.elapsed).unwrap_or(0.0);
                if !accept(first_seed.wrapping_add(want as i32), r) {
                    accepting = false;
                    progress.lock().unwrap().stop = true;
                    STOP_FROM.store(0, Ordering::Relaxed);
                    break;
                }
                accepted += t;
                want += 1;
            }
            changed.notify_all();
        }
    });
}

fn clock(seconds: f64) -> String {
    let ms = (seconds * 1000.0) as i64;
    let (h, m, s, ms) = (ms / 3_600_000, ms / 60_000 % 60, ms / 1000 % 60, ms % 1000);
    if h > 0 { format!("{}:{:02}:{:02}.{:03}", h, m, s, ms) } else { format!("{}:{:02}.{:03}", m, s, ms) }
}

fn print_cactus_lb_diag(label: &str, runs: &[(i32, Vec<CactLbRoundSnap>)], level: usize) {
    if runs.is_empty() {
        return;
    }
    let max_rounds = runs.iter().map(|(_, rs)| rs.len()).max().unwrap_or(0);
    println!();
    println!("CACTUS_LB_DIAG ({}, {} successful runs):", label, runs.len());
    for ri in 0..max_rounds {
        let mut dts = Vec::new();
        let mut cells_sum = 0.0;
        let mut weird_sum = 0.0;
        let mut wstk_sum = 0.0;
        let mut avg_done_sum = 0.0;
        let mut max_done_sum = 0.0;
        let mut max_work_sum = 0.0;
        let mut max_grow_sum = 0.0;
        let mut max_lastp_sum = 0.0;
        let mut grow_bound = 0usize;
        let mut zero_lag_b_sum = 0.0;
        let mut cascade_hits = 0usize;
        let mut harv_lag_sum = 0.0;
        let mut harv_lag_cnt = 0usize;
        let mut other_lag_sum = 0.0;
        let mut other_lag_cnt = 0usize;
        let mut mv_pre_sum = 0.0;
        let mut mv_plt_sum = 0.0;
        let mut mv_tail_sum = 0.0;
        let mut sw_plt_sum = 0.0;
        let mut sw_tail_sum = 0.0;
        // Per-drone stats keyed by drone id (stable across runs in cactus_lb_entry)
        #[derive(Default)]
        struct DAcc {
            pos: (i32, i32),
            n: usize,
            arr: f64,
            lastp: f64,
            grow: f64,
            work: f64,
            done: f64,
            done_sq: f64,
            hol: usize,
            over_g: f64,
            mv_pre: f64,
            mv_plt: f64,
            mv_tail: f64,
            sw_plt: f64,
            sw_tail: f64,
            plt: f64,
            wat: f64,
        }
        let mut by_d: std::collections::BTreeMap<usize, DAcc> = std::collections::BTreeMap::new();
        for (_, rs) in runs {
            let Some(r) = rs.get(ri) else { continue };
            if r.drones.is_empty() {
                continue;
            }
            dts.push(r.dt);
            cells_sum += r.cells as f64;
            weird_sum += r.weird as f64;
            wstk_sum += r.water_stk;
            let mut sum_done = 0.0;
            let mut max_done = 0.0f64;
            let mut max_work = 0.0f64;
            let mut max_grow = 0.0f64;
            let mut max_lastp = 0.0f64;
            let mut max_zero_lag = 0.0f64;
            let mut hol_di = 0usize;
            let prev_harv = if ri > 0 { rs.get(ri - 1).map(|p| p.harvester_di) } else { None };
            for d in &r.drones {
                sum_done += d.done;
                if d.done > max_done {
                    max_done = d.done;
                    hol_di = d.di;
                }
                if d.work_end > max_work { max_work = d.work_end; }
                if d.last_grow > max_grow { max_grow = d.last_grow; }
                if d.last_plant > max_lastp { max_lastp = d.last_plant; }
                let zl = (d.done - d.arr).max(0.0);
                if zl > max_zero_lag { max_zero_lag = zl; }
                if let Some(ph) = prev_harv {
                    if d.di == ph {
                        harv_lag_sum += d.arr;
                        harv_lag_cnt += 1;
                    } else {
                        other_lag_sum += d.arr;
                        other_lag_cnt += 1;
                    }
                }
                mv_pre_sum += d.moves_pre as f64;
                mv_plt_sum += d.moves_plant as f64;
                mv_tail_sum += d.moves_tail as f64;
                sw_plt_sum += d.swaps_plant as f64;
                sw_tail_sum += d.swaps_tail as f64;
                let a = by_d.entry(d.di).or_default();
                a.pos = d.first_plant_pos;
                a.n += 1;
                a.arr += d.arr;
                a.lastp += d.last_plant;
                a.grow += d.last_grow;
                a.work += d.work_end;
                a.done += d.done;
                a.done_sq += d.done * d.done;
                a.over_g += (d.work_end - d.last_grow).max(0.0);
                a.mv_pre += d.moves_pre as f64;
                a.mv_plt += d.moves_plant as f64;
                a.mv_tail += d.moves_tail as f64;
                a.sw_plt += d.swaps_plant as f64;
                a.sw_tail += d.swaps_tail as f64;
                a.plt += d.plants as f64;
                a.wat += d.waters as f64;
            }
            if let Some(a) = by_d.get_mut(&hol_di) {
                a.hol += 1;
            }
            if let Some(ph) = prev_harv {
                if hol_di == ph {
                    cascade_hits += 1;
                }
            }
            avg_done_sum += sum_done / r.drones.len() as f64;
            max_done_sum += max_done;
            max_work_sum += max_work;
            max_grow_sum += max_grow;
            max_lastp_sum += max_lastp;
            zero_lag_b_sum += max_zero_lag;
            if max_grow >= max_work {
                grow_bound += 1;
            }
        }
        let m = dts.len() as f64;
        if m == 0.0 {
            continue;
        }
        let mean_dt = dts.iter().sum::<f64>() / m;
        let sd_dt = if dts.len() > 1 {
            (dts.iter().map(|x| (x - mean_dt) * (x - mean_dt)).sum::<f64>() / (m - 1.0)).sqrt()
        } else {
            0.0
        };
        let avg_done = avg_done_sum / m;
        let max_done = max_done_sum / m;
        let max_work = max_work_sum / m;
        let max_grow = max_grow_sum / m;
        let max_lastp = max_lastp_sum / m;
        let mut drone_means: Vec<f64> = by_d.values().filter(|a| a.n > 0).map(|a| a.done / a.n as f64).collect();
        let max_d_mean = drone_means.iter().cloned().fold(0.0f64, f64::max);
        let avg_d_mean = if drone_means.is_empty() { 0.0 } else { drone_means.iter().sum::<f64>() / drone_means.len() as f64 };
        let static_imb = (max_d_mean - avg_d_mean) * 1000.0;
        let stoch_imb = (max_done - max_d_mean) * 1000.0;
        let total_imb = (max_done - avg_done) * 1000.0;
        let rname = if ri == 0 { "Round A" } else if ri == 1 { "Round B" } else { "Round +" };
        println!(
            "  {} (n={}): harv {:.4}s ± {:.4}s | cells {:.1} (weird {:.1}) | water_stk {:.1} | grow-bnd {}/{} ({:.0}%)",
            rname, dts.len(), mean_dt, sd_dt, cells_sum / m, weird_sum / m, wstk_sum / m, grow_bound, dts.len(), 100.0 * grow_bound as f64 / m
        );
        println!(
            "    balance: avg_done {:.4}s, max_done {:.4}s, bar_lag {:+.1}ms | imb {:.1}ms (static {:.1}ms + stoch {:.1}ms)",
            avg_done, max_done, (mean_dt - max_done) * 1000.0, total_imb, static_imb, stoch_imb
        );
        println!(
            "    oracles: grow=0 {:+.1}ms ({:.4}s) | tail=0 {:+.1}ms ({:.4}s) | plant_only {:.4}s | moves pre/plt/tail {:.0}/{:.0}/{:.0} | swaps plt/tail {:.0}/{:.0}",
            (max_work - max_done) * 1000.0, max_work,
            (max_grow - max_done) * 1000.0, max_grow,
            max_lastp,
            mv_pre_sum / m, mv_plt_sum / m, mv_tail_sum / m,
            sw_plt_sum / m, sw_tail_sum / m
        );
        if ri > 0 && harv_lag_cnt > 0 {
            let hl = harv_lag_sum / harv_lag_cnt as f64 * 1000.0;
            let ol = if other_lag_cnt > 0 { other_lag_sum / other_lag_cnt as f64 * 1000.0 } else { 0.0 };
            println!(
                "    cascade: prev-harvester HOL {}/{} ({:.1}%) | start_lag prev_harv {:.1}ms vs others {:.1}ms | zero-lag oracle {:+.1}ms",
                cascade_hits, dts.len(), 100.0 * cascade_hits as f64 / m, hl, ol, (zero_lag_b_sum / m - max_done) * 1000.0
            );
        }
        let mut rows_d: Vec<(usize, &DAcc)> = by_d.iter().map(|(&di, a)| (di, a)).collect();
        rows_d.sort_by(|a, b| (b.1.done / b.1.n as f64).partial_cmp(&(a.1.done / a.1.n as f64)).unwrap_or(std::cmp::Ordering::Equal));
        let show = if level >= 2 { rows_d.len() } else { rows_d.len().min(12) };
        println!("    {:>4} {:>7} {:>6} {:>6} {:>6} {:>6} {:>5} {:>5} {:>6} {:>11} {:>9} {:>4}",
            "di", "pos0", "arr", "lastP", "grow", "done", "sd", "HOL%", "overG", "mv(p/c/t)", "sw(c/t)", "plt");
        for &(di, a) in rows_d.iter().take(show) {
            let an = a.n as f64;
            let dm = a.done / an;
            let sd = if a.n > 1 { ((a.done_sq - an * dm * dm).max(0.0) / (an - 1.0)).sqrt() } else { 0.0 };
            println!(
                "    {:>4} {:>2},{:<4} {:>6.3} {:>6.3} {:>6.3} {:>6.3} {:>5.3} {:>4.0}% {:>5.0}m {:>3.0}/{:>3.0}/{:>3.0} {:>4.1}/{:>4.1} {:>4.1}",
                di, a.pos.0, a.pos.1,
                a.arr / an, a.lastp / an, a.grow / an, dm, sd,
                100.0 * a.hol as f64 / m,
                a.over_g / an * 1000.0,
                a.mv_pre / an, a.mv_plt / an, a.mv_tail / an,
                a.sw_plt / an, a.sw_tail / an, a.plt / an
            );
        }
        let _ = &mut drone_means;
    }
}

/// MainSim.LeaderboardExecutionFinished: each run lasts until the script ends; the runs repeat
/// (with fresh seeds) until they add up to two hours of game time, and the score is their mean time,
/// uploaded in whole milliseconds. A run that ends without meeting the goal ends the attempt with
/// no score. Returns false if any script failed.
fn run_leaderboards(cfgs: &[Config], first_seed: i32, fixed_runs: Option<i32>, workers: usize, brief: bool) -> bool {
    let mut all_ok = true;
    let mut rows: Vec<(f64, String)> = Vec::new();
    let phase_diff = std::env::var("PHASE_DIFF").is_ok();
    let cdiag_lvl = cactus_lb_diag_level();
    // each script's time by seed, for the paired comparison at the end
    let mut by_seed: Vec<std::collections::HashMap<i32, f64>> = Vec::new();
    // STOCK_PRICE='water=0.2,carrot=0.015': seconds each unit of an item in stock at the end of a run
    // is worth (priced with GIVE_AT at the --until unlock). The paired comparison then also prints
    // each script's difference with its end stock counted at those prices: a window that ends at
    // an unlock otherwise rewards whatever reaches it with emptier pockets.
    let stock_price: Vec<(usize, f64)> = match std::env::var("STOCK_PRICE") {
        Ok(v) => v
            .split(',')
            .filter(|p| !p.trim().is_empty())
            .map(|p| {
                let bad = |why: &str| -> ! {
                    eprintln!("STOCK_PRICE: `{}` {}", p, why);
                    std::process::exit(2)
                };
                let (name, price) = match p.split_once('=') {
                    Some(np) => np,
                    None => bad("is not item=seconds"),
                };
                let name = name.trim();
                if !ITEM_NAMES.contains(&name) {
                    bad("names no item");
                }
                match price.trim().parse::<f64>() {
                    Ok(x) => (item_id(name), x),
                    Err(_) => bad("has no number"),
                }
            })
            .collect(),
        Err(_) => Vec::new(),
    };
    let mut stock_by_seed: Vec<std::collections::HashMap<i32, Vec<f64>>> = Vec::new();
    let mut cdiag_by_script: Vec<Vec<(i32, Vec<CactLbRoundSnap>)>> = Vec::new();
    let mut segs_by_seed: Vec<std::collections::BTreeMap<i32, Vec<(String, f64, f64)>>> = Vec::new();
    let mut warn_totals: Vec<std::collections::BTreeMap<String, u64>> = Vec::new();
    for (ci, cfg_in) in cfgs.iter().enumerate() {
        let cfg_owned = Config {
            script: cfg_in.script.clone(),
            item: cfg_in.item.clone(),
            unlocks: cfg_in.unlocks.clone(),
            items: cfg_in.items.clone(),
            world_size: cfg_in.world_size,
            max_drones: cfg_in.max_drones,
            fps: cfg_in.fps,
            echo: cfg_in.echo,
            leaderboard: cfg_in.leaderboard,
            tweak: cfg_in.tweak.clone(),
            profile: cfg_in.profile || phase_diff,
            audit: cfg_in.audit,
            fork: cfg_in.fork.clone(),
        };
        let cfg = &cfg_owned;
        let lb = cfg.leaderboard.unwrap();
        if !brief && cfgs.len() > 1 {
            println!("{}== {} ==", if ci > 0 { "\n" } else { "" }, cfg.script.display());
        }
        let mut runs: Vec<(i32, RunResult)> = Vec::new();
        let mut total = 0.0;
        let mut failure: Option<String> = None;
        let limit = fixed_runs.map(|n| n.max(1) as usize);
        let budget = if fixed_runs.is_none() { Some(LEADERBOARD_TOTAL_SECONDS) } else { None };
        run_stream(cfg, first_seed, workers, limit, budget, |seed, r| {
            let r = match r {
                Ok(r) => r,
                Err(e) => {
                    failure = Some(format!("run {} (seed {}): {}", runs.len() + 1, seed, e));
                    return false;
                }
            };
            total += r.elapsed;
            let ok = r.lb_success;
            runs.push((seed, r));
            if !ok {
                let (seed, r) = runs.last().unwrap();
                let why = match &r.error {
                    Some(e) => e.clone(),
                    None => format!(
                        "the script ended at {:.3}s without meeting the goal ({})",
                        r.elapsed,
                        lb.goal.iter().map(|(n, g)| format!("{} {} of {}", n, group(r.end_items[item_id(n)]), group(*g))).collect::<Vec<_>>().join(", ")
                    ),
                };
                failure = Some(format!("run {} (seed {}): {}", runs.len(), seed, why));
                return false;
            }
            !(fixed_runs.is_none() && total >= LEADERBOARD_TOTAL_SECONDS)
        });
        let n = runs.iter().filter(|(_, r)| r.lb_success).count();
        by_seed.push(runs.iter().filter(|(_, r)| r.lb_success).map(|(s, r)| (*s, r.elapsed)).collect());
        if !stock_price.is_empty() {
            stock_by_seed.push(runs.iter().filter(|(_, r)| r.lb_success).map(|(s, r)| (*s, stock_price.iter().map(|(id, _)| r.end_items[*id]).collect())).collect());
        }
        if cdiag_lvl > 0 {
            cdiag_by_script.push(
                runs.iter()
                    .filter(|(_, r)| r.lb_success)
                    .filter_map(|(s, r)| r.cactus_lb.as_ref().map(|v| (*s, v.clone())))
                    .collect(),
            );
        }
        if phase_diff {
            let mut smap = std::collections::BTreeMap::new();
            let mut wmap: std::collections::BTreeMap<String, u64> = std::collections::BTreeMap::new();
            for (s, r) in runs.iter() {
                if !r.lb_success { continue; }
                for (w, c) in r.warnings.iter() {
                    *wmap.entry(w.clone()).or_insert(0) += *c;
                }
                if let Some(p) = &r.prof {
                    let mut v = Vec::new();
                    let mut prev = 0.0;
                    for seg in p.segs.iter() {
                        v.push((seg.label.clone(), seg.t - prev, seg.t));
                        prev = seg.t;
                    }
                    smap.insert(*s, v);
                }
            }
            segs_by_seed.push(smap);
            warn_totals.push(wmap);
        }
        let times: Vec<f64> = runs.iter().filter(|(_, r)| r.lb_success).map(|(_, r)| r.elapsed).collect();
        let mean = if n > 0 { times.iter().sum::<f64>() / n as f64 } else { 0.0 };
        let score = (mean * 1000.0).floor() / 1000.0;
        let min = times.iter().cloned().fold(f64::INFINITY, f64::min);
        let max = times.iter().cloned().fold(0.0, f64::max);
        let lag: Vec<f64> = runs.iter().filter_map(|(_, r)| r.goal_at.map(|g| r.elapsed - g)).collect();
        let mean_lag = if lag.is_empty() { 0.0 } else { lag.iter().sum::<f64>() / lag.len() as f64 };
        if !brief {
            // The first run in full, and the failed one if it is another (LB_ALL_RUNS=1: every run).
            if std::env::var("LB_ALL_RUNS").is_ok() {
                for (seed, r) in runs.iter() {
                    report(cfg, *seed, r);
                }
            } else if let Some((seed, r)) = runs.first() {
                report(cfg, *seed, r);
            }
            if failure.is_some() && runs.len() > 1 && std::env::var("LB_ALL_RUNS").is_err() {
                let (seed, r) = runs.last().unwrap();
                println!();
                report(cfg, *seed, r);
            }
            println!();
            println!("Leaderboards.{} with {}", lb.name, cfg.script.display());
            if n > 1 {
                let list: Vec<String> = times.iter().map(|t| format!("{:.3}", t)).collect();
                if list.len() <= 20 {
                    println!("  run times: {}", list.join(" "));
                }
            }
        }
        let line = match &failure {
            Some(f) => {
                all_ok = false;
                format!("FAILED, no score: {}", f)
            }
            None => {
                let covered = if fixed_runs.is_none() {
                    format!("{} simulated", clock(total))
                } else {
                    format!("{} simulated, short of the game's {}h", clock(total), LEADERBOARD_TOTAL_SECONDS / 3600.0)
                };
                format!(
                    "score {} ({:.3}s) = mean of {} run{} ({}); min {:.3}s, max {:.3}s; goal met {:.3}s before the end on average",
                    clock(score),
                    score,
                    n,
                    if n == 1 { "" } else { "s" },
                    covered,
                    min,
                    max,
                    mean_lag
                )
            }
        };
        if brief {
            let key = if failure.is_some() { f64::INFINITY } else { score };
            rows.push((key, format!("{:<18} {}  {}", lb.name, line, cfg.script.display())));
        } else {
            println!("  {}", line);
        }
    }
    if brief {
        rows.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap_or(std::cmp::Ordering::Equal));
        for (_, line) in rows.iter() {
            println!("{}", line);
        }
    }
    // Every script runs the same seeds, and runs agree exactly until a change first matters, so the
    // per-seed difference to the first script is far less noisy than the two means.
    if cfgs.len() > 1 {
        println!();
        println!("Paired by seed against {}:", cfgs[0].script.display());
        for ci in 1..cfgs.len() {
            let mut d: Vec<f64> = Vec::new();
            for (seed, t0) in by_seed[0].iter() {
                if let Some(t) = by_seed[ci].get(seed) {
                    d.push(t - t0);
                }
            }
            if d.len() < 2 {
                println!("  {}: fewer than 2 seeds in common", cfgs[ci].script.display());
                continue;
            }
            let k = d.len() as f64;
            let mean = d.iter().sum::<f64>() / k;
            let var = d.iter().map(|x| (x - mean) * (x - mean)).sum::<f64>() / (k - 1.0);
            let faster = d.iter().filter(|x| **x < 0.0).count();
            let five_seconds = d.iter().filter(|delta| **delta <= -5.0).count();
            let changed = d.iter().filter(|x| x.abs() > 1e-9).count();
            println!("  {:+.4}s ± {:.4}s  (faster on {} of {} seeds, saved >=5s on {}, changed {}, slower {})  {}", mean, (var / k).sqrt(), faster, d.len(), five_seconds, changed, changed - faster, cfgs[ci].script.display());
            if !stock_price.is_empty() {
                let mut adj: Vec<f64> = Vec::new();
                let mut more = vec![0.0; stock_price.len()];
                for (seed, t0) in by_seed[0].iter() {
                    if let (Some(t), Some(s0), Some(s1)) = (by_seed[ci].get(seed), stock_by_seed[0].get(seed), stock_by_seed[ci].get(seed)) {
                        let mut a = t - t0;
                        for (k, (_, price)) in stock_price.iter().enumerate() {
                            a -= price * (s1[k] - s0[k]);
                            more[k] += s1[k] - s0[k];
                        }
                        adj.push(a);
                    }
                }
                let k = adj.len() as f64;
                let mean = adj.iter().sum::<f64>() / k;
                let var = adj.iter().map(|x| (x - mean) * (x - mean)).sum::<f64>() / (k - 1.0);
                let stock: Vec<String> = stock_price.iter().zip(more.iter()).map(|((id, _), m)| format!("{} {:+.2}", ITEM_NAMES[*id], m / k)).collect();
                println!("    stock-adjusted {:+.4}s ± {:.4}s  (end stock vs base: {})", mean, (var / k).sqrt(), stock.join(", "));
            }
            if cdiag_lvl > 0 {
                let bmap: std::collections::HashMap<i32, &[CactLbRoundSnap]> = cdiag_by_script[0].iter().map(|(s, v)| (*s, v.as_slice())).collect();
                let mut da = Vec::new();
                let mut db = Vec::new();
                for (s, v) in &cdiag_by_script[ci] {
                    if let Some(b) = bmap.get(s) {
                        if b.len() >= 1 && v.len() >= 1 { da.push(v[0].dt - b[0].dt); }
                        if b.len() >= 2 && v.len() >= 2 { db.push(v[1].dt - b[1].dt); }
                    }
                }
                let fmt_p = |xs: &[f64]| -> String {
                    if xs.len() < 2 { return "n/a".into(); }
                    let fk = xs.len() as f64;
                    let fm = xs.iter().sum::<f64>() / fk;
                    let fv = xs.iter().map(|x| (x - fm) * (x - fm)).sum::<f64>() / (fk - 1.0);
                    format!("{:+.4}s ± {:.4}s", fm, (fv / fk).sqrt())
                };
                println!("    Round A: {} | Round B: {}", fmt_p(&da), fmt_p(&db));
            }
            if phase_diff {
                let mut labels: Vec<String> = Vec::new();
                for phases in segs_by_seed[0].values() {
                    for (label, _, _) in phases {
                        if !labels.contains(label) {
                            labels.push(label.clone());
                        }
                    }
                }
                println!("  Phase deltas (mean ± SE, time at checkpoint) vs {}:", cfgs[0].script.display());
                for lbl in &labels {
                    let mut pd = Vec::new();
                    let mut checkpoint_total = 0.0;
                    for (seed, base) in &segs_by_seed[0] {
                        let Some(candidate) = segs_by_seed[ci].get(seed) else { continue };
                        let base_phase = base.iter().find(|p| &p.0 == lbl);
                        let candidate_phase = candidate.iter().find(|p| &p.0 == lbl);
                        if let (Some((_, d0, t0)), Some((_, d1, t1))) = (base_phase, candidate_phase) {
                            pd.push(d1 - d0);
                            checkpoint_total += t1 - t0;
                        }
                    }
                    if pd.len() >= 2 {
                        let pk = pd.len() as f64;
                        let pm = pd.iter().sum::<f64>() / pk;
                        let pv = pd.iter().map(|x| (x - pm) * (x - pm)).sum::<f64>() / (pk - 1.0);
                        let pse = (pv / pk).sqrt();
                        let checkpoint = checkpoint_total / pk;
                        if pm.abs() >= 0.08 || checkpoint.abs() >= 5.0 {
                            println!("    {:<20} {:+7.3}s ± {:5.3}s  (at checkpoint {:+7.3}s, {} pairs)", lbl, pm, pse, checkpoint, pd.len());
                        }
                    }
                }
                if warn_totals[ci] != warn_totals[0] {
                    println!("  Warnings base={:?} vs cand={:?}", warn_totals[0], warn_totals[ci]);
                }
            }
        }
    }
    if cdiag_lvl > 0 {
        for (ci, cfg) in cfgs.iter().enumerate() {
            if let Some(rs) = cdiag_by_script.get(ci) {
                print_cactus_lb_diag(&cfg.script.display().to_string(), rs, cdiag_lvl);
            }
        }
    }
    all_ok
}

/// --profile and --whatif: the script `runs` times as it is (profiled with --profile), and with
/// --whatif the same seeds once more per variant, each with one thing made `step` better.
fn run_profile(base: &Config, first_seed: i32, runs: usize, workers: usize, profile: bool, audit: bool, whatif: bool, step: f64) -> bool {
    let with = |tweak: Tweak, profile: bool, audit: bool| Config {
        script: base.script.clone(),
        item: base.item.clone(),
        unlocks: base.unlocks.clone(),
        items: base.items.clone(),
        world_size: base.world_size,
        max_drones: base.max_drones,
        fps: base.fps,
        echo: Echo::Off,
        leaderboard: base.leaderboard,
        tweak,
        profile,
        audit,
        fork: base.fork.clone(),
    };
    let f = 1.0 + step;
    let p = (step * 100.0).round();
    let whatif_phase = std::env::var("WHATIF_PHASE").ok().as_deref() == Some("1");
    let whatif_ceil = std::env::var("WHATIF_CEIL").ok().as_deref() == Some("1");
    let mut variants: Vec<(String, Config)> = vec![("as it is".to_string(), with(base.tweak.clone(), profile || whatif_phase, audit))];
    let whatif_set = std::env::var("WHATIF_SET").ok().filter(|s| !s.is_empty());
    let gapmap = std::env::var("WHATIF_GAPMAP").ok().as_deref() == Some("1");
    if whatif && whatif_set.is_some() {
        // WHATIF_SET="label:tweak,tweak;label2:tweak": custom variants (each parsed like --tweak) instead of the defaults
        for part in whatif_set.as_deref().unwrap().split(';').filter(|x| !x.trim().is_empty()) {
            let (label, tw) = part.split_once(':').unwrap_or((part, part));
            let mut t = base.tweak.clone();
            if let Err(e) = t.parse(tw.trim()) {
                eprintln!("WHATIF_SET {}: {}", part, e);
                std::process::exit(2);
            }
            variants.push((label.trim().to_string(), with(t, whatif_phase, false)));
        }
    } else if whatif {
        let wp = whatif_phase;
        let mut t = base.tweak.clone();
        t.speed *= f;
        variants.push((format!("every tick {}% faster", p), with(t, wp, false)));
        let mut t = base.tweak.clone();
        t.set_compute(t.compute / f);
        variants.push((format!("compute {}% faster (all but actions)", p), with(t, wp, false)));
        let mut t = base.tweak.clone();
        t.grow /= f;
        variants.push((format!("plants grow {}% faster", p), with(t, wp, false)));
        let mut t = base.tweak.clone();
        t.power /= f;
        variants.push((format!("power lasts {}% longer", p), with(t, wp, false)));
        for item in ["hay", "wood", "carrot", "pumpkin", "cactus", "weird_substance", "gold", "bone"] {
            let mut t = base.tweak.clone();
            t.cost_mul[item_id(item)] /= f;
            t.costs = true;
            variants.push((format!("unlocks need {}% less {}", p, item), with(t, wp, false)));
        }
        if whatif_ceil {
            let mut t = base.tweak.clone();
            t.full_water = true;
            variants.push(("[ceil] 100% soil water everywhere".to_string(), with(t, wp, false)));
            let mut t = base.tweak.clone();
            t.poly_comp = true;
            variants.push(("[ceil] 100% post-poly companion hit".to_string(), with(t, wp, false)));
            let mut t = base.tweak.clone();
            t.pre_comp = true;
            variants.push(("[ceil] 100% pre-poly companion hit".to_string(), with(t, wp, false)));
            let mut t = base.tweak.clone();
            t.power = 0.0;
            variants.push(("[ceil] infinite power (no sunflowers)".to_string(), with(t, wp, false)));
        }
    }
    let jobs: Vec<(usize, i32)> = (0..variants.len()).flat_map(|v| (0..runs).map(move |r| (v, first_seed.wrapping_add(r as i32)))).collect();
    let next = std::sync::atomic::AtomicUsize::new(0);
    let results: Vec<std::sync::Mutex<Option<R<RunResult>>>> = jobs.iter().map(|_| std::sync::Mutex::new(None)).collect();
    std::thread::scope(|scope| {
        for _ in 0..workers.min(jobs.len()).max(1) {
            let spawned = std::thread::Builder::new().stack_size(256 << 20).spawn_scoped(scope, || loop {
                let j = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if j >= jobs.len() {
                    break;
                }
                let (v, seed) = jobs[j];
                let r = run_once(&variants[v].1, seed);
                *results[j].lock().unwrap() = Some(r);
            });
            if let Err(e) = spawned {
                eprintln!("error: cannot start a worker thread: {}", e);
                std::process::exit(1);
            }
        }
    });
    let results: Vec<R<RunResult>> = results.into_iter().map(|m| m.into_inner().unwrap().unwrap_or_else(|| Err("the run did not finish".into()))).collect();
    // a run's time, or why it does not count
    let time_of = |r: &R<RunResult>| -> Result<f64, String> {
        match r {
            Err(e) => Err(e.clone()),
            Ok(r) => match (&r.error, base.leaderboard) {
                (Some(e), _) => Err(e.clone()),
                (None, Some(_)) if !r.lb_success => Err(format!("ended at {:.1}s without meeting the goal", r.elapsed)),
                _ => Ok(r.elapsed),
            },
        }
    };
    let mut ok = true;
    let base_times: Vec<Result<f64, String>> = results[..runs].iter().map(time_of).collect();
    println!(
        "{} with {} run{} from seed {}: {}",
        base.script.display(),
        runs,
        if runs == 1 { "" } else { "s" },
        first_seed,
        base_times.iter().map(|t| match t {
            Ok(t) => pdur(*t),
            Err(_) => "FAILED".into(),
        }).collect::<Vec<_>>().join(" ")
    );
    for (i, t) in base_times.iter().enumerate() {
        if let Err(e) = t {
            println!("  seed {}: {}", first_seed.wrapping_add(i as i32), e);
            ok = false;
        }
    }
    if profile {
        let outs: Vec<&ProfOut> = results[..runs].iter().zip(base_times.iter()).filter(|(_, t)| t.is_ok()).filter_map(|(r, _)| r.as_ref().ok().and_then(|r| r.prof.as_deref())).collect();
        if outs.is_empty() {
            println!("no run to profile");
        } else {
            prof_report(&base.script, &outs);
            prof_power_report(&outs);
        }
    }
    if audit {
        // UNLOCK_TSV=<path>: every run's unlock times (seed, unlock, level, time s), for per-seed
        // variance: which stretch makes a slow seed slow (see unlock_var.py next to this file)
        if let Ok(p) = std::env::var("UNLOCK_TSV") {
            let mut tsv = String::from("seed\tunlock\tlevel\ttime\n");
            for (i, (r, t)) in results[..runs].iter().zip(base_times.iter()).enumerate() {
                if let (Ok(r), Ok(_)) = (r, t) {
                    if let Some(a) = r.audit.as_deref() {
                        for b in &a.boundaries {
                            tsv.push_str(&format!("{}\t{}\t{}\t{:.3}\n", first_seed.wrapping_add(i as i32), b.unlock, b.level, b.time));
                        }
                    }
                }
            }
            if let Err(e) = std::fs::write(&p, tsv) {
                eprintln!("UNLOCK_TSV: {}", e);
            }
        }
        let outs: Vec<&AuditOut> = results[..runs].iter().zip(base_times.iter()).filter(|(_, t)| t.is_ok()).filter_map(|(r, _)| r.as_ref().ok().and_then(|r| r.audit.as_deref())).collect();
        if outs.is_empty() {
            println!("no run to audit");
        } else {
            audit_report(&base.script, &outs);
        }
    }
    if whatif {
        let ok_base: Vec<(usize, f64)> = base_times.iter().enumerate().filter_map(|(i, t)| t.as_ref().ok().map(|t| (i, *t))).collect();
        if ok_base.is_empty() {
            return false;
        }
        let mean_base = ok_base.iter().map(|x| x.1).sum::<f64>() / ok_base.len() as f64;
        let mut rows: Vec<(f64, String)> = Vec::new();
        for (v, (label, _)) in variants.iter().enumerate().skip(1) {
            // paired by seed: the same seed's baseline time
            let mut d: Vec<f64> = Vec::new();
            let mut failed: Option<String> = None;
            for &(i, tb) in &ok_base {
                match time_of(&results[v * runs + i]) {
                    Ok(t) => d.push(t - tb),
                    Err(e) => {
                        if failed.is_none() {
                            failed = Some(format!("seed {}: {}", first_seed.wrapping_add(i as i32), e));
                        }
                    }
                }
            }
            let m = if d.is_empty() { 0.0 } else { d.iter().sum::<f64>() / d.len() as f64 };
            let se = if d.len() > 1 { (d.iter().map(|x| (x - m) * (x - m)).sum::<f64>() / (d.len() - 1) as f64 / d.len() as f64).sqrt() } else { f64::NAN };
            let mut line = format!(
                "  {:<38} {:>8} {:>6}  ± {:<7} {}",
                label,
                pdur(-m),
                pct(-m, mean_base),
                if se.is_nan() { "?".to_string() } else { pdur(se) },
                pdur(mean_base + m)
            );
            if let Some(f) = failed {
                line.push_str(&format!("  [some runs failed: {}]", f));
            }
            rows.push((m, line));
        }
        rows.sort_by(|a, b| a.0.partial_cmp(&b.0).unwrap_or(std::cmp::Ordering::Equal));
        println!();
        println!(
            "What-ifs: the same {} seed{} with one thing {}% better (time saved per run, paired by seed; ± is the standard error)",
            ok_base.len(),
            if ok_base.len() == 1 { "" } else { "s" },
            p
        );
        println!("  {:<38} {:>8} {:>6}  {:<9} {}", "", "saves", "", "", "new time");
        println!("  {:<38} {:>8} {:>6}  {:<9} {}", "as it is", "", "", "", pdur(mean_base));
        for (_, l) in rows {
            println!("{}", l);
        }
        if whatif_phase && gapmap {
            // stretch x variant matrix: mean seconds saved per unlock stretch (paired by seed), whole-run row last
            let mut order: Vec<String> = Vec::new();
            let mut cols: Vec<HashMap<String, (f64, f64)>> = Vec::new();
            let mut tots: Vec<(f64, f64, f64)> = Vec::new();
            for (v, _) in variants.iter().enumerate().skip(1) {
                let mut per: HashMap<String, (f64, f64)> = HashMap::new();
                let (mut ts, mut ts2, mut n) = (0.0, 0.0, 0.0);
                for &(i, tb) in &ok_base {
                    let (Ok(rb), Ok(rv)) = (&results[i], &results[v * runs + i]) else { continue };
                    let (Some(pb), Some(pv)) = (&rb.prof, &rv.prof) else { continue };
                    let Ok(tv) = time_of(&results[v * runs + i]) else { continue };
                    ts += tb - tv; ts2 += (tb - tv) * (tb - tv); n += 1.0;
                    // cumulative: base time at which the stretch ends minus the variant's (robust to reorders)
                    let mut b_map: HashMap<String, f64> = HashMap::new();
                    for s in &pb.segs {
                        if v == 1 && !order.contains(&s.label) { order.push(s.label.clone()); }
                        b_map.insert(s.label.clone(), s.t);
                    }
                    for s in &pv.segs {
                        if let Some(&db) = b_map.get(&s.label) {
                            let e = per.entry(s.label.clone()).or_insert((0.0, 0.0));
                            e.0 += db - s.t; e.1 += 1.0;
                        }
                    }
                }
                cols.push(per);
                tots.push((ts, ts2, n));
            }
            println!();
            println!("GAPMAP (CUMULATIVE s saved by the end of each stretch, mean over paired seeds; + = faster). Columns:");
            for (v, (label, _)) in variants.iter().enumerate().skip(1) { println!("  c{} = {}", v, label); }
            let mut hdr = format!("{:<24}", "stretch");
            for v in 1..variants.len() { hdr.push_str(&format!(" {:>6}", format!("c{}", v))); }
            println!("{}", hdr);
            for k in &order {
                let mut line = format!("{:<24}", k.chars().take(24).collect::<String>());
                for c in &cols {
                    match c.get(k) { Some(&(s, n)) if n > 0.0 => line.push_str(&format!(" {:>6.2}", s / n)), _ => line.push_str(&format!(" {:>6}", "-")) }
                }
                println!("{}", line);
            }
            let mut line = format!("{:<24}", "WHOLE RUN");
            for &(s, _, n) in &tots { line.push_str(&format!(" {:>6.2}", if n > 0.0 { s / n } else { f64::NAN })); }
            println!("{}", line);
            let mut line = format!("{:<24}", "  +/- se");
            for &(s, s2, n) in &tots { let m = s / n; line.push_str(&format!(" {:>6.2}", if n > 1.0 { ((s2 / n - m * m).max(0.0) * n / (n - 1.0) / n).sqrt() } else { f64::NAN })); }
            println!("{}", line);
        }
        if whatif_phase {
            println!();
            println!("Per-phase breakdown of top What-Ifs (top 8 unlock stretches saved per variant):");
            for (v, (label, _)) in variants.iter().enumerate().skip(1) {
                let mut per_lbl: HashMap<String, Vec<f64>> = HashMap::new();
                let mut tot_saved = 0.0;
                let mut cnt = 0.0;
                for &(i, tb) in &ok_base {
                    let (Ok(rb), Ok(rv)) = (&results[i], &results[v * runs + i]) else { continue };
                    let (Some(pb), Some(pv)) = (&rb.prof, &rv.prof) else { continue };
                    let Ok(tv) = time_of(&results[v * runs + i]) else { continue };
                    tot_saved += tb - tv;
                    cnt += 1.0;
                    let mut b_map: HashMap<String, f64> = HashMap::new();
                    let mut tp = 0.0;
                    for s in &pb.segs {
                        b_map.insert(s.label.clone(), s.t - tp);
                        tp = s.t;
                    }
                    tp = 0.0;
                    for s in &pv.segs {
                        if let Some(&db) = b_map.get(&s.label) {
                            per_lbl.entry(s.label.clone()).or_default().push(db - (s.t - tp));
                        }
                        tp = s.t;
                    }
                }
                if cnt < 1.0 || (tot_saved / cnt).abs() < 3.0 {
                    continue;
                }
                let mut top: Vec<(String, f64)> = per_lbl
                    .into_iter()
                    .map(|(k, vals)| (k, vals.iter().sum::<f64>() / vals.len() as f64))
                    .collect();
                top.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
                let summary = top
                    .iter()
                    .filter(|(_, s)| *s >= 0.5)
                    .take(8)
                    .map(|(k, s)| format!("{} {:+.1}s", k, s))
                    .collect::<Vec<_>>()
                    .join(", ");
                println!("  {:<38} ({:+.1}s): {}", label, tot_saved / cnt, summary);
            }
        }
        println!("  (\"need less\" divides every unlock's cost in that item: what making that item {}% faster is worth,", p);
        println!("  counting only what goes into unlocks, not an item spent to make another, such as cactus for bones)");
        println!("  (a saving near 0 can also mean the cut is smaller than one round of farming, such as one snake's bones)");
    }
    ok
}

/// Many runs on every core compete with whatever else is running, often the game itself; above
/// normal priority (for as long as this process lasts) wins most of that time back.
fn raise_priority() {
    #[cfg(windows)]
    {
        #[link(name = "kernel32")]
        extern "system" {
            fn GetCurrentProcess() -> *mut std::ffi::c_void;
            fn SetPriorityClass(process: *mut std::ffi::c_void, class: u32) -> i32;
        }
        const ABOVE_NORMAL_PRIORITY_CLASS: u32 = 0x8000;
        unsafe {
            SetPriorityClass(GetCurrentProcess(), ABOVE_NORMAL_PRIORITY_CLASS);
        }
    }
}

const USAGE: &str = "usage: tfwr_sim <script.py>... [--seed N] [--seeds N] [--jobs N] [--item NAME]
                [--save save.json] [--size N] [--drones N] [--set unlock=level] [--give item=n]
                [--fps N] [--quiet] [--brief] [--leaderboard NAME]
                [--profile] [--audit] [--whatif] [--whatif-step F] [--tweak name=factor,...] [--until unlock[=level]]
                [--fork-at unlock[=level]] [--fork-from base.py]

Runs each script on a fresh farm with the unlocks and items from save.json and reports what it
produced. Every run simulates one game minute, or longer (up to ten) if the script needs it to
harvest the reported item three times. Several scripts and --seeds run in parallel, --jobs at a
time (default: one per CPU core), and every script sees the same seeds.
--brief prints one line per script, best first, instead of the per-run reports.
--size / --drones override the world size and drone limit that the save's expand and megafarm
levels give (16x16 and 32 for expand_7 and megafarm_5).

--leaderboard NAME (cactus, maze, hay_single, fastest_reset, ...) runs the script the way
leaderboard_run() does: the board's fixed unlocks and items instead of save.json's, each run lasting
until the script ends, repeated until the runs cover two hours of game time, and scored by their
mean time. A script that calls leaderboard_run(Leaderboards.X, \"file\", speedup) is run that way
without the option. --seeds N runs exactly N times instead of covering two hours.

--profile runs the script --seeds times (default 4) and reports where the time goes: the main
drone's time (which is the run's time) and every drone's, split into actions, compute, polling
and wait_for, by unlock bought, by function and by line. --whatif runs the same seeds again with one
thing made --whatif-step (default 0.2) better each time (ticks, interpreter work, growth, each
item's yield) and reports what each would save. --tweak applies such a change to any run:
speed=1.2 (every tick), compute=0.8 (everything but actions), grow=0.8 (growth times),
cost.gold=0.8 (every unlock's cost in that item), yield.hay=1.5 (every harvest of that item; a
script that infers state from exact counts, such as gold per treasure, can stall).
Per function: COMPUTE_FN=mixed_ham:0.5 scales interpreter work (not actions) only while that
function is the drone's innermost frame (name:0.5:any: anywhere on its call stack; several
entries comma-separated); with COMPUTE_FN_MODULE=run_reset_cf it applies only to a renamed copy
run_reset_cf.py given after the original, so the paired line is that function's compute ceiling.
COMPUTE_LINES=4500-4620:0,4700-4710:0.5 does the same for ops whose node starts on a line in those
ranges (node-less ops count toward the last node run; also limited by COMPUTE_FN_MODULE).

--until megafarm (or --until expand=4) ends a leaderboard run the moment that unlock reaches that
level and scores the run by that time, to compare changes to one part of a long run (a fastest
reset's early game) without the noise of everything after it.

--fork-at megafarm=2 runs --fork-from (default: the first script) until it has bought that level
and its spawned drones have ended, then stops it and starts each given script from its top on
that farm: same field, items, unlocks, time, drone position and random state. Every script then
shares the first part exactly, so a rewrite of the later game (new code anywhere, new farms) is
compared without the early game's noise. Combine with --until to score only the part between.

A script given as file.py@NAME=value@NAME2=value runs file.py with the value of every top-level
`NAME = ...` assignment replaced (a multi-line list included), without writing a file; a launcher
passes its defines on to the file it runs. --sweep NAME=v1,v2,... adds one such variant per value
after each script (repeat it to scan several names, one at a time), paired against the first.
--crn (common random numbers, not the game's draws) gives every plant's random draws a stream of
their own cell and kind, so versions of a script see the same luck for the same plants and their
paired differences are less noisy; confirm a winner without it.";

/// SAMPLE_PROF=out.txt: in-process CPU sampler (SIGPROF every 0.5 ms of process CPU time): each
/// sample is the instruction pointer plus up to 31 return addresses from the frame-pointer chain
/// (build with -C force-frame-pointers=yes), written as binary-relative hex offsets at exit.
/// For machines where perf_event_paranoid forbids perf/samply.
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
mod sampler {
    use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering};
    const DEPTH: usize = 32;
    const CAP: usize = 1 << 21;
    static BUF: [AtomicU64; CAP] = [const { AtomicU64::new(0) }; CAP];
    static NEXT: AtomicUsize = AtomicUsize::new(0);
    static mut OUT: Option<String> = None;
    #[repr(C)]
    struct SigAction {
        handler: usize,
        mask: [u64; 16],
        flags: i32,
        restorer: usize,
    }
    #[repr(C)]
    struct TimeVal {
        sec: i64,
        usec: i64,
    }
    #[repr(C)]
    struct ITimerVal {
        interval: TimeVal,
        value: TimeVal,
    }
    extern "C" {
        fn sigaction(sig: i32, act: *const SigAction, old: *mut SigAction) -> i32;
        fn setitimer(which: i32, new: *const ITimerVal, old: *mut ITimerVal) -> i32;
        fn atexit(cb: extern "C" fn()) -> i32;
    }
    extern "C" fn on_prof(_sig: i32, _info: *mut u8, ctx: *mut u8) {
        unsafe {
            let gregs = ctx.add(40) as *const u64;
            let rip = *gregs.add(16);
            let rsp = *gregs.add(15);
            let mut rbp = *gregs.add(10);
            let at = NEXT.fetch_add(DEPTH, Ordering::Relaxed);
            if at + DEPTH > CAP {
                return;
            }
            BUF[at].store(rip, Ordering::Relaxed);
            let mut k = 1;
            while k < DEPTH {
                if rbp & 7 != 0 || rbp < rsp || rbp > rsp + (64 << 20) {
                    break;
                }
                let ret = *((rbp + 8) as *const u64);
                let nb = *(rbp as *const u64);
                if ret == 0 {
                    break;
                }
                BUF[at + k].store(ret, Ordering::Relaxed);
                k += 1;
                if nb <= rbp {
                    break;
                }
                rbp = nb;
            }
        }
    }
    extern "C" fn dump() {
        unsafe {
            setitimer(2, &ITimerVal { interval: TimeVal { sec: 0, usec: 0 }, value: TimeVal { sec: 0, usec: 0 } }, std::ptr::null_mut());
        }
        let exe = std::fs::read_link("/proc/self/exe").unwrap_or_default();
        let maps = std::fs::read_to_string("/proc/self/maps").unwrap_or_default();
        let mut base = 0u64;
        for l in maps.lines() {
            if l.ends_with(exe.to_string_lossy().as_ref()) {
                let f: Vec<&str> = l.split_whitespace().collect();
                if f.len() > 2 && u64::from_str_radix(f[2], 16) == Ok(0) {
                    base = u64::from_str_radix(f[0].split('-').next().unwrap(), 16).unwrap_or(0);
                    break;
                }
            }
        }
        let n = NEXT.load(Ordering::Relaxed).min(CAP);
        let mut out = String::new();
        let mut i = 0;
        while i + DEPTH <= n {
            for k in 0..DEPTH {
                let v = BUF[i + k].load(Ordering::Relaxed);
                if v == 0 {
                    break;
                }
                out.push_str(&format!("{:x} ", v.wrapping_sub(base)));
            }
            out.push('\n');
            i += DEPTH;
        }
        #[allow(static_mut_refs)]
        if let Some(p) = unsafe { OUT.as_ref() } {
            let _ = std::fs::write(p, out);
            eprintln!("note: SAMPLE_PROF wrote {} samples to {}", n / DEPTH, p);
        }
    }
    pub fn start() {
        let p = match std::env::var("SAMPLE_PROF") {
            Ok(p) if !p.is_empty() => p,
            _ => return,
        };
        unsafe {
            OUT = Some(p);
            let act = SigAction { handler: on_prof as usize, mask: [0; 16], flags: 4 | 0x10000000, restorer: 0 };
            sigaction(27, &act, std::ptr::null_mut());
            atexit(dump);
            let t = ITimerVal { interval: TimeVal { sec: 0, usec: 500 }, value: TimeVal { sec: 0, usec: 500 } };
            setitimer(2, &t, std::ptr::null_mut());
        }
    }
}
#[cfg(not(all(target_os = "linux", target_arch = "x86_64")))]
mod sampler {
    pub fn start() {}
}

fn main() {
    sampler::start();
    cfn_init();
    cln_init();
    ac_init();
    if let Ok(p) = std::env::var("COVERAGE") {
        if !p.is_empty() {
            COV_ON.store(true, std::sync::atomic::Ordering::Relaxed);
            *COV_AGG.lock().unwrap() = Some(CovAgg { path: p, ..Default::default() });
        }
    }
    if let Ok(p) = std::env::var("TICK_TSV") {
        if !p.is_empty() {
            TICK_ON.store(true, std::sync::atomic::Ordering::Relaxed);
            set_charge_slow();
            *TICK_AGG.lock().unwrap() = Some(TickAgg { path: p, ..Default::default() });
        }
    }
    if let Ok(p) = std::env::var("CRIT_TICK_TSV") {
        if !p.is_empty() {
            CRIT_TICK_ON.store(true, std::sync::atomic::Ordering::Relaxed);
            set_charge_slow();
            *CRIT_TICK_AGG.lock().unwrap() = Some(CritTickAgg { path: p, ..Default::default() });
        }
    }
    if std::env::var("GOLD_DIAG").map_or(false, |v| !v.is_empty() && v != "0") {
        GOLD_DIAG_ON.store(true, std::sync::atomic::Ordering::Relaxed);
    }
    if std::env::var("TRANSIT").map_or(false, |v| !v.is_empty() && v != "0") {
        TR_ON.store(true, std::sync::atomic::Ordering::Relaxed);
        *TR_AGG.lock().unwrap() = Some(TrAgg::default());
    }
    if std::env::var("RES_FLOW").map_or(false, |v| !v.is_empty() && v != "0") {
        RF_ON.store(true, std::sync::atomic::Ordering::Relaxed);
        *RF_AGG.lock().unwrap() = Some(RfAgg::default());
    }
    if std::env::var("LAP_FLOW").map_or(false, |v| !v.is_empty() && v != "0") {
        LAP_ON.store(true, std::sync::atomic::Ordering::Relaxed);
    }
    if std::env::var("ACT_WASTE").map_or(false, |v| !v.is_empty() && v != "0") {
        ACT_WASTE_ON.store(true, std::sync::atomic::Ordering::Relaxed);
        *ACT_WASTE_AGG.lock().unwrap() = Some(ActWasteAgg::default());
    }
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut scripts: Vec<String> = Vec::new();
    let mut seed: Option<i32> = None;
    let mut seeds = 1;
    let mut seeds_given = false;
    let mut lb_opt: Option<&'static Lb> = None;
    let mut jobs: Option<usize> = None;
    let mut item: Option<String> = None;
    let mut save: Option<String> = None;
    let mut size: Option<i32> = None;
    let mut drones: Option<i32> = None;
    let mut sets: Vec<(String, i32)> = Vec::new();
    let mut gives: Vec<(String, f64)> = Vec::new();
    let mut fps = 60.0;
    let mut quiet = false;
    let mut brief = false;
    let mut tweak = Tweak::none();
    let mut profile = false;
    let mut audit = false;
    let mut whatif = false;
    let mut whatif_step = 0.2;
    let mut fork_at: Option<(&'static str, i32)> = None;
    let mut fork_from: Option<String> = None;
    let mut sweeps: Vec<(String, Vec<String>)> = Vec::new();
    let mut i = 0;
    let fail = |msg: &str| -> ! {
        eprintln!("{}\n\n{}", msg, USAGE);
        std::process::exit(2);
    };
    while i < args.len() {
        let a = args[i].as_str();
        let mut val = || -> String {
            i += 1;
            match args.get(i) {
                Some(v) => v.clone(),
                None => fail(&format!("{} needs a value", a)),
            }
        };
        match a {
            "--seed" => seed = Some(val().parse().unwrap_or_else(|_| fail("--seed needs an integer"))),
            "--seeds" => {
                seeds = val().parse().unwrap_or_else(|_| fail("--seeds needs an integer"));
                seeds_given = true;
            }
            "--leaderboard" => {
                let v = val();
                lb_opt = Some(leaderboard(&v).unwrap_or_else(|| {
                    fail(&format!("unknown leaderboard {}; one of: {}", v, LEADERBOARDS.iter().map(|l| l.name).collect::<Vec<_>>().join(", ")))
                }));
            }
            "--jobs" => jobs = Some(val().parse().unwrap_or_else(|_| fail("--jobs needs an integer"))),
            "--item" => item = Some(val()),
            "--save" => save = Some(val()),
            "--size" => size = Some(val().parse().unwrap_or_else(|_| fail("--size needs an integer"))),
            "--drones" => drones = Some(val().parse().unwrap_or_else(|_| fail("--drones needs an integer"))),
            "--fps" => fps = val().parse().unwrap_or_else(|_| fail("--fps needs a number")),
            "--set" | "--give" => {
                let v = val();
                let (k, n) = match v.split_once('=') {
                    Some(p) => p,
                    None => fail(&format!("{} needs name=value", a)),
                };
                let n: f64 = n.parse().unwrap_or_else(|_| fail(&format!("{} needs name=number", a)));
                if a == "--set" {
                    sets.push((k.to_string(), n as i32));
                } else {
                    gives.push((k.to_string(), n));
                }
            }
            "--quiet" => quiet = true,
            "--tweak" => {
                let v = val();
                if let Err(e) = tweak.parse(&v) {
                    fail(&e);
                }
            }
            "--until" => {
                let v = val();
                let (n, l) = match v.split_once('=') {
                    Some((n, l)) => (n.to_string(), l.parse::<i32>().unwrap_or_else(|_| fail("--until needs unlock or unlock=level"))),
                    None => (v.clone(), 1),
                };
                let n = n.trim().to_lowercase();
                let n = n.strip_prefix("unlocks.").unwrap_or(&n).to_string();
                match unlock_so(&n) {
                    Some(so) => tweak.until = Some((so.name, l)),
                    None => fail(&format!("--until: no unlock named {}", n)),
                }
            }
            "--fork-at" => {
                let v = val();
                let (n, l) = match v.split_once('=') {
                    Some((n, l)) => (n.to_string(), l.parse::<i32>().unwrap_or_else(|_| fail("--fork-at needs unlock or unlock=level"))),
                    None => (v.clone(), 1),
                };
                let n = n.trim().to_lowercase();
                let n = n.strip_prefix("unlocks.").unwrap_or(&n).to_string();
                match unlock_so(&n) {
                    Some(so) => fork_at = Some((so.name, l)),
                    None => fail(&format!("--fork-at: no unlock named {}", n)),
                }
            }
            "--fork-from" => fork_from = Some(val()),
            "--sweep" => {
                let v = val();
                match v.split_once('=') {
                    Some((k, vals)) if !k.trim().is_empty() && !vals.is_empty() => sweeps.push((k.trim().to_string(), vals.split(',').map(|x| x.trim().to_string()).collect())),
                    _ => fail("--sweep needs NAME=v1,v2,..."),
                }
            }
            "--crn" => tweak.crn = true,
            "--profile" => profile = true,
            "--audit" => audit = true,
            "--whatif" => whatif = true,
            "--whatif-step" => whatif_step = val().parse().unwrap_or_else(|_| fail("--whatif-step needs a number")),
            "--brief" => {
                brief = true;
                quiet = true;
            }
            "-h" | "--help" => {
                println!("{}", USAGE);
                return;
            }
            "--minutes" => fail("--minutes is gone: every run now simulates one game minute (see below)"),
            _ if a.starts_with("--") => fail(&format!("unknown option {}", a)),
            _ => scripts.push(a.to_string()),
        }
        i += 1;
    }
    if scripts.is_empty() {
        fail("no script given");
    }
    if !sweeps.is_empty() {
        // each script as it is, then one variant per value of each --sweep (one name at a time,
        // the others left as they are): a coordinate scan, paired against the first script
        let mut all = Vec::new();
        for s in scripts.iter() {
            all.push(s.clone());
            for (k, vals) in sweeps.iter() {
                for v in vals.iter() {
                    all.push(format!("{}@{}={}", s, k, v));
                }
            }
        }
        scripts = all;
    }
    let scripts: Vec<std::path::PathBuf> = scripts
        .iter()
        .map(|s| {
            let p = std::path::PathBuf::from(s);
            if split_variant(&p).0.exists() { p } else { std::path::PathBuf::from(".").join(&p) }
        })
        .collect();
    let dir = split_variant(&scripts[0]).0.parent().map(|p| p.to_path_buf()).unwrap_or_default();
    let save_path = match save {
        Some(s) => std::path::PathBuf::from(s),
        None => dir.join("save.json"),
    };

    let mut unlocks: Vec<String> = Vec::new();
    let mut items = empty_items();
    match std::fs::read_to_string(&save_path) {
        Ok(text) => match parse_json(&text) {
            Ok(json) => {
                for u in json.get("unlocks").map(|u| u.arr()).unwrap_or(&[]) {
                    if let Json::Str(s) = u {
                        unlocks.push(s.clone());
                    }
                }
                let list = json.get("items").and_then(|i| i.get("serializeList")).map(|l| l.arr()).unwrap_or(&[]);
                for e in list {
                    if let (Some(Json::Str(n)), Some(Json::Num(nr))) = (e.get("name"), e.get("nr")) {
                        if let Some(id) = ITEM_NAMES.iter().position(|x| x == n) {
                            items[id] = *nr;
                        }
                    }
                }
            }
            Err(e) => fail(&format!("cannot parse {}: {}", save_path.display(), e)),
        },
        Err(_) => eprintln!("note: {} not found, starting with nothing unlocked", save_path.display()),
    }
    let apply_overrides = |unlocks: &mut Vec<String>, items: &mut Items| {
        for (k, level) in sets.iter() {
            unlocks.retain(|u| u != k && !(u.starts_with(&format!("{}_", k)) && u[k.len() + 1..].parse::<i32>().is_ok()));
            unlocks.push(if *level > 1 { format!("{}_{}", k, level) } else { k.clone() });
        }
        for (k, n) in gives.iter() {
            match ITEM_NAMES.iter().position(|x| x == k) {
                Some(id) => items[id] = *n,
                None => fail(&format!("unknown item {}", k)),
            }
        }
    };
    apply_overrides(&mut unlocks, &mut items);
    if let Some(it) = &item {
        if !ITEM_NAMES.contains(&it.as_str()) {
            fail(&format!("unknown item {}", it));
        }
    }
    let seeds: i32 = seeds.max(1);
    let total_jobs = scripts.len() * seeds as usize;
    let echo = if quiet {
        Echo::Off
    } else if total_jobs == 1 {
        Echo::Live
    } else {
        Echo::Buffered
    };
    // --item applies to every script; otherwise each script's item is guessed from its file name,
    // and a script whose name says nothing (cactus_v2.py) reports the same item as the first one.
    let mut guessed: Option<String> = None;
    let cfgs: Vec<Config> = scripts
        .into_iter()
        .map(|script| {
            // A leaderboard run: from --leaderboard, or from a launcher script's leaderboard_run().
            let (script, lb) = match lb_opt {
                Some(lb) => (script, Some(lb)),
                None => match std::fs::read_to_string(split_variant(&script).0).ok().as_deref().and_then(leaderboard_call) {
                    Some((lb, file)) => {
                        // a launcher's @defines go to the file it runs
                        let s = script.to_string_lossy().to_string();
                        let suffix = s.find(".py@").map(|i| s[i + 3..].to_string()).unwrap_or_default();
                        (split_variant(&script).0.parent().map(|p| p.to_path_buf()).unwrap_or_default().join(format!("{}.py{}", file, suffix)), Some(lb))
                    }
                    None => (script, None),
                },
            };
            if let Some(lb) = lb {
                if lb.dlc {
                    fail(&format!("Leaderboards.{} needs the mining DLC, which this simulator does not port", lb.name));
                }
                let mut unlocks = leaderboard_unlocks(lb);
                let mut items = leaderboard_items(lb);
                apply_overrides(&mut unlocks, &mut items);
                let item = item.clone().or_else(|| lb.goal.first().map(|g| g.0.to_string()));
                let echo = if quiet { Echo::Off } else { Echo::Buffered };
                return Config { script, item, unlocks, items, world_size: size, max_drones: drones, fps, echo, leaderboard: Some(lb), tweak: tweak.clone(), profile: false, audit: false, fork: None };
            }
            let stem = script.file_stem().and_then(|s| s.to_str()).unwrap_or("").to_string();
            let by_name = item_from_stem(&stem);
            if guessed.is_none() {
                guessed = by_name.clone();
            }
            let item = item.clone().or(by_name).or_else(|| guessed.clone());
            Config { script, item, unlocks: unlocks.clone(), items: items.clone(), world_size: size, max_drones: drones, fps, echo, leaderboard: None, tweak: tweak.clone(), profile: false, audit: false, fork: None }
        })
        .collect();
    let mut cfgs = cfgs;
    if let Some((n, l)) = fork_at {
        // the base: --fork-from, or else the first script (after a launcher is resolved)
        let base = match &fork_from {
            Some(f) => {
                let p = std::path::PathBuf::from(f);
                if p.exists() { p } else { std::path::PathBuf::from(".").join(&p) }
            }
            None => cfgs[0].script.clone(),
        };
        for c in cfgs.iter_mut() {
            c.fork = Some((base.clone(), n, l));
        }
    } else if fork_from.is_some() {
        fail("--fork-from needs --fork-at");
    }

    let first_seed = seed.unwrap_or_else(|| {
        (std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map(|d| d.as_nanos()).unwrap_or(1) % 1_000_000_007) as i32
    });

    let cores = std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1);
    if jobs.unwrap_or(cores) > 1 {
        raise_priority();
    }
    if profile || audit || whatif {
        if cfgs.len() > 1 {
            fail("--profile, --audit and --whatif take one script");
        }
        if whatif && cfgs[0].leaderboard.is_none() {
            fail("--whatif measures a leaderboard run's time: give a launcher script or --leaderboard");
        }
        let runs = if seeds_given { seeds as usize } else { 4 };
        let ok = run_profile(&cfgs[0], first_seed, runs, jobs.unwrap_or(cores).max(1), profile, audit, whatif, whatif_step);
        act_waste_print();
        rf_print();
        tr_print();
        lap_print();
        if !ok {
            std::process::exit(1);
        }
        return;
    }
    if cfgs.iter().any(|c| c.leaderboard.is_some()) {
        if cfgs.iter().any(|c| c.leaderboard.is_none()) {
            fail("leaderboard runs and ordinary runs cannot be mixed in one command");
        }
        let fixed_runs = if seeds_given { Some(seeds) } else { None };
        let ok = run_leaderboards(&cfgs, first_seed, fixed_runs, jobs.unwrap_or(cores).max(1), brief);
        act_waste_print();
        rf_print();
        tr_print();
        lap_print();
        if !ok {
            std::process::exit(1);
        }
        return;
    }

    // One job per (script, seed). Each simulation is single-threaded and shares nothing, so the
    // jobs run on a pool of worker threads and are reported in order once all have finished.
    let workers = jobs.unwrap_or(cores).max(1).min(total_jobs);
    let next = std::sync::atomic::AtomicUsize::new(0);
    let results: Vec<std::sync::Mutex<Option<R<RunResult>>>> = (0..total_jobs).map(|_| std::sync::Mutex::new(None)).collect();
    std::thread::scope(|scope| {
        for _ in 0..workers {
            // The interpreter recurses with the script's call depth, so give it a deep stack.
            let spawned = std::thread::Builder::new().stack_size(256 << 20).spawn_scoped(scope, || loop {
                let job = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
                if job >= total_jobs {
                    break;
                }
                let cfg = &cfgs[job / seeds as usize];
                let seed = first_seed.wrapping_add((job % seeds as usize) as i32);
                let r = run_once(cfg, seed);
                *results[job].lock().unwrap() = Some(r);
            });
            if let Err(e) = spawned {
                eprintln!("error: cannot start a worker thread: {}", e);
                std::process::exit(1);
            }
        }
    });

    let mut failed = false;
    let mut summary: Vec<String> = Vec::new();
    if brief {
        // One line per script, best first, for comparing many variants at a glance.
        let mut rows: Vec<(f64, String)> = Vec::new();
        for (ci, cfg) in cfgs.iter().enumerate() {
            let (mut total, mut span, mut count, mut amount, mut gap_sum, mut gaps) = (0.0, 0.0, 0usize, 0.0, 0.0, 0usize);
            let (mut least, mut errors, mut warnings, mut runs) = (f64::INFINITY, 0usize, 0u64, 0usize);
            // harvests under half their run's biggest: left out of the figures, but counted, since
            // they can be failures (a snake that died short) rather than small extra cuts
            let (mut shorts, mut short_least) = (0usize, f64::INFINITY);
            let mut first_error = String::new();
            for s in 0..seeds as usize {
                let r = match results[ci * seeds as usize + s].lock().unwrap().take() {
                    Some(Ok(r)) => r,
                    Some(Err(e)) => {
                        errors += 1;
                        if first_error.is_empty() {
                            first_error = e;
                        }
                        continue;
                    }
                    None => continue,
                };
                runs += 1;
                if let Some(e) = &r.error {
                    errors += 1;
                    if first_error.is_empty() {
                        first_error = e.clone();
                    }
                }
                warnings += r.warnings.iter().map(|w| w.1).sum::<u64>();
                if let Some(h) = harvests(cfg, &r) {
                    if let Some((t, sp)) = h.steady {
                        total += t;
                        span += sp;
                    }
                    let biggest = h.events.iter().map(|e| e.1).fold(0.0, f64::max);
                    let full: Vec<&(f64, f64)> = h.events.iter().filter(|e| e.1 * 2.0 >= biggest).collect();
                    count += full.len();
                    amount += full.iter().map(|e| e.1).sum::<f64>();
                    least = full.iter().map(|e| e.1).fold(least, f64::min);
                    for e in h.events.iter().filter(|e| e.1 * 2.0 < biggest) {
                        shorts += 1;
                        short_least = short_least.min(e.1);
                    }
                    gap_sum += full.windows(2).map(|w| w[1].0 - w[0].0).sum::<f64>();
                    gaps += full.len().saturating_sub(1);
                }
            }
            if errors > 0 {
                failed = true;
            }
            let rate = if span > 0.0 { total / span * 60.0 } else { 0.0 };
            let mut line = format!(
                "{:>14} {}/min  {:>7.2}s cycle  {:>12} per harvest (min {:>12})  {}",
                group(rate),
                cfg.item.as_deref().unwrap_or("?"),
                if gaps > 0 { gap_sum / gaps as f64 } else { 0.0 },
                group(if count > 0 { amount / count as f64 } else { 0.0 }),
                group(if count > 0 { least } else { 0.0 }),
                cfg.script.display()
            );
            if shorts > 0 {
                line.push_str(&format!("  [{} short harvest{}, smallest {}]", shorts, if shorts == 1 { "" } else { "s" }, group(short_least)));
            }
            if warnings > 0 {
                line.push_str(&format!("  [{} warnings]", warnings));
            }
            if errors > 0 {
                line.push_str(&format!("  [ERROR in {} of {} runs: {}]", errors, runs.max(errors), first_error));
            }
            rows.push((rate, line));
        }
        rows.sort_by(|a, b| b.0.partial_cmp(&a.0).unwrap_or(std::cmp::Ordering::Equal));
        println!(
            "{} seed{} each, from seed {}; cycle and per-harvest figures leave out harvests under half the biggest",
            seeds,
            if seeds == 1 { "" } else { "s" },
            first_seed
        );
        for (_, line) in rows.iter() {
            println!("{}", line);
        }
        if failed {
            std::process::exit(1);
        }
        return;
    }
    for (ci, cfg) in cfgs.iter().enumerate() {
        if cfgs.len() > 1 {
            println!("{}== {} ==", if ci > 0 { "\n" } else { "" }, cfg.script.display());
        }
        let mut rates: Vec<f64> = Vec::new();
        let (mut all_total, mut all_span) = (0.0, 0.0);
        for s in 0..seeds as usize {
            let seed = first_seed.wrapping_add(s as i32);
            let r = match results[ci * seeds as usize + s].lock().unwrap().take() {
                Some(Ok(r)) => r,
                Some(Err(e)) => {
                    eprintln!("error: {}", e);
                    failed = true;
                    break;
                }
                None => {
                    eprintln!("error: the run for seed {} did not finish", seed);
                    failed = true;
                    break;
                }
            };
            if let Some((total, span)) = report(cfg, seed, &r) {
                rates.push(total / span * 60.0);
                all_total += total;
                all_span += span;
            }
            if r.error.is_some() {
                failed = true;
            }
        }
        if !rates.is_empty() && (seeds > 1 || cfgs.len() > 1) {
            // Pooled over the seeds (all harvests over all the time they took), not the mean of the
            // per-seed rates: with only a few harvests per run that mean reads a percent or two high.
            let mean = all_total / all_span * 60.0;
            let min = rates.iter().cloned().fold(f64::INFINITY, f64::min);
            let max = rates.iter().cloned().fold(0.0, f64::max);
            let label = if cfgs.len() > 1 {
                format!("{} {}", cfg.script.display(), cfg.item.as_deref().unwrap_or(""))
            } else {
                cfg.item.as_deref().unwrap_or("").to_string()
            };
            summary.push(format!(
                "{}: mean {} /min over {} seed{} (min {}, max {})",
                label,
                group(mean),
                rates.len(),
                if rates.len() == 1 { "" } else { "s" },
                group(min),
                group(max)
            ));
        }
    }
    if !summary.is_empty() {
        println!();
        for line in summary.iter() {
            println!("{}", line);
        }
    }
    if failed {
        std::process::exit(1);
    }
}

/// ROUTE_TRACE=1 (--jobs 1): every main-drone move / harvest (ripe, companion hit, water, yield) / plant on stderr
fn ho_diag_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("HANDOFF_DIAG").map_or(false, |v| !v.is_empty() && v != "0"))
}
fn waste_diag_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("WASTE_DIAG").map_or(false, |v| !v.is_empty() && v != "0"))
}

fn water_diag_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("WATER_DIAG").map_or(false, |v| !v.is_empty() && v != "0"))
}

/// DRONE_TL=1 (--jobs 1, one seed): merged per-drone segments `TL di t0 t1 cls fn` on stderr
/// (cls a=action, i=poll/wait, c=compute) and `TLU t unlock level`; off: byte-identical
fn drone_tl_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("DRONE_TL").is_ok())
}
thread_local! {
    static DRONE_TL_ST: std::cell::RefCell<(Vec<f64>, Vec<Option<(f64, f64, char, String)>>)> = std::cell::RefCell::new((Vec::new(), Vec::new()));
}
fn drone_tl_add(di: usize, t0: f64, t1: f64, cls: char, f: &str) {
    if t1 <= t0 { return; }
    DRONE_TL_ST.with(|c| {
        let mut c = c.borrow_mut();
        if c.1.len() <= di { c.1.resize(di + 1, None); }
        let mut flush = None;
        match c.1[di].as_mut() {
            Some(e) if e.2 == cls && e.3 == f && (t0 - e.1).abs() < 1e-6 => { e.1 = t1; }
            _ => { flush = c.1[di].take(); c.1[di] = Some((t0, t1, cls, f.to_string())); }
        }
        if let Some(e) = flush { eprintln!("TL {} {:.3} {:.3} {} {}", di, e.0, e.1, e.2, e.3); }
    });
}
fn drone_tl_t(di: usize, t: Option<f64>) -> f64 {
    DRONE_TL_ST.with(|c| {
        let mut c = c.borrow_mut();
        if c.0.len() <= di { c.0.resize(di + 1, 0.0); }
        if let Some(v) = t { c.0[di] = v; }
        c.0[di]
    })
}
fn evt_trace() -> Option<(f64, f64)> {
    static ON: std::sync::OnceLock<Option<(f64, f64)>> = std::sync::OnceLock::new();
    *ON.get_or_init(|| {
        let v = std::env::var("EVT_TRACE").ok()?;
        let mut it = v.split(':');
        let a = it.next()?.parse().ok()?;
        let b = it.next().and_then(|x| x.parse().ok()).unwrap_or(f64::INFINITY);
        Some((a, b))
    })
}
fn route_trace_on() -> bool {
    static ON: std::sync::OnceLock<bool> = std::sync::OnceLock::new();
    *ON.get_or_init(|| std::env::var("ROUTE_TRACE").is_ok())
}

/// PK_ORACLE=mode[:size] (not in the game): 1 dying pumpkins regrow at once, 2 pumpkins never die
fn pk_oracle(wx: i32) -> u8 {
    thread_local! { static PKO: (u8, i32) = {
        match std::env::var("PK_ORACLE") {
            Ok(v) => {
                let mut it = v.split(':');
                let m = it.next().and_then(|a| a.parse().ok()).unwrap_or(0u8);
                let sz = it.next().and_then(|a| a.parse().ok()).unwrap_or(0i32);
                (m, sz)
            }
            Err(_) => (0, 0),
        }
    }; }
    PKO.with(|&(m, sz)| if m != 0 && (sz == 0 || sz == wx) { m } else { 0 })
}
