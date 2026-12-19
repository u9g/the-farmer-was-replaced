#!/usr/bin/env python3
"""Derives a Rattle port of tfwr_sim.rs.

usage: mkrattle.py SRC OUT [--stage port|rs]

  port  the std-only portable Rust source, as mkport.py makes it: no x86 intrinsics, JIT, libc FFI,
        pool allocator or gzip (rustc builds it; its output matches the sim's TFWR_JIT=0)
  rs    port, then what Rattle's Rust dialect lacks, worked around: a crate root that
        `rattle build --unproved` takes as `sim=OUT,core,std`
  rt    (default) rs, then rewritten to plain Rattle by rtgen (see rtgen/src/main.rs) with the
        helpers of rt_helpers.py: OUT is a .rt crate root

Each rewrite asserts how many sites it hits, so a sim edit that moves one fails loudly here
instead of compiling to something else."""
import sys, re, hashlib


class Src:
    def __init__(self, s):
        self.s = s

    def sub(self, old, new, count=1):
        n = self.s.count(old)
        assert n == count, (old[:160], n, count)
        self.s = self.s.replace(old, new)

    def resub(self, pat, new, count=None, flags=0):
        self.s, n = re.subn(pat, new, self.s, flags=flags)
        assert n > 0 and (count is None or n == count), (pat, n, count)
        return n


def port(src, simd=False, jit=False):
    """mkport.py's steps 1-8 (with simd: the x86 SIMD kernels on, over crate::x86)"""
    S = Src(open(src).read())
    s = S.s
    # 1. cargo frontmatter
    assert s.startswith('#!/usr/bin/env')
    i = s.index('---\n', s.index('---cargo\n') + 9) + 4
    S.s = s[i:]
    # 2. x86 and linux-only code off: every such site has a portable fallback
    # the SAMPLE_PROF sampler is a signal handler, which may not call Rattle: the no-op one
    S.sub('#[cfg(all(target_os = "linux", target_arch = "x86_64"))]\nmod sampler {', '#[cfg(any())]\nmod sampler {')
    S.sub('#[cfg(not(all(target_os = "linux", target_arch = "x86_64")))]\nmod sampler {', '#[cfg(all())]\nmod sampler {')
    S.s = S.s.replace('target_arch = "x86_64"', 'all()' if simd else 'any()')
    S.s = S.s.replace('target_os = "linux"', 'all()' if jit else 'any()')
    if simd:
        simd_kernels(S)
    if jit:
        split_t2_header(S)
    # 3. JIT context stub for the VM
    anchor = '    // ---- Native x86-64 JIT Compiler (Step 6) ------------------------------------------------\n'
    if not jit:
        S.sub(anchor, JIT_STUB + anchor)
    # 4. no GlobalAlloc: the system allocator serves everything. pool::grown() only paces
    #    fast_exec's memory sweeps, which change no output.
    s = S.s
    a = s.index('mod pool {\n')
    b = s.index('    #[global_allocator]\n    static GLOBAL: Pool = Pool;\n}\n', a)
    b = s.index('}\n', b + 40) + 2
    S.s = s[:a] + 'mod pool {\n    pub fn grown() -> isize {\n        0\n    }\n}\n' + s[b:]
    # 5. no libc: the run cache's exit note goes (it only counts cache hits on stderr)
    S.sub('''                extern "C" {
                    fn atexit(cb: extern "C" fn()) -> i32;
                }
                extern "C" fn summary() {''', '''                fn summary() {''')
    S.sub('''                unsafe {
                    atexit(summary);
                }
''', '')
    # 6. no process spawn: a .gz trace is written uncompressed
    S.sub('''        let res = if self.path.ends_with(".gz") {''', '''        let res = if false {''')
    # 7. no repr on enums; only the JIT reads these layouts
    #    (the JIT probes their layouts, and needs only a tag byte first: repr(u8) gives that)
    rep = '    #[repr(u8)]\n' if jit else ''
    S.sub('    #[repr(C, u8)]\n    pub enum FOtherKind {', rep + '    pub enum FOtherKind {')
    S.sub('    #[repr(C, u8)]\n    pub enum FIter {', rep + '    pub enum FIter {')
    # 8. no include_bytes!: the run cache keys on a digest of the source, taken here
    # (the port's caches are its own: JIT code and t2 objects call its helpers by address)
    digest = hashlib.sha256(b'rattle-port\0' + open(src, 'rb').read()).hexdigest()
    S.sub('hash_const_128(include_bytes!(file!()))', 'hash_const_128(b"%s")' % digest)
    return S


def split_t2_header(S):
    """Tier 2's C header is one write! of 150 named arguments, whose type is too large for Rattle:
    it becomes one write! per 25 lines of the template, each with the arguments it names"""
    import re
    head = '                let _ = write!(\n                    out,\n                    r#"#pragma once\n'
    a = S.s.index(head)
    assert S.s.count(head) == 1
    b = S.s.index('\n"#,\n', a)
    end = S.s.index('\n                );\n', b)
    tmpl = S.s[a + len(head) - len('#pragma once\n'):b + 1]
    args = {}
    for line in S.s[b + len('\n"#,\n'):end].split('\n'):
        m = re.fullmatch(r'\s*(\w+) = (.*),', line)
        assert m, line
        args[m.group(1)] = m.group(2)
    lines = tmpl.split('\n')
    out = []
    for i in range(0, len(lines), 25):
        chunk = '\n'.join(lines[i:i + 25]) + ('\n' if i + 25 < len(lines) else '')
        used = []
        for m in re.finditer(r'\{\{|\}\}|\{(\w+)(?::[^}]*)?\}', chunk):
            if m.group(1) and m.group(1) in args and m.group(1) not in used:
                used.append(m.group(1))
        assert '"#' not in chunk
        named = ''.join(',\n                    %s = %s' % (u, args[u]) for u in used)
        out.append('                let _ = write!(\n                    out,\n                    r#"%s"#%s\n                );\n' % (chunk, named))
    S.s = S.s[:a] + ''.join(out) + S.s[end + len('\n                );\n'):]


def simd_kernels(S):
    """The x86 kernels (all(x86_64) but not linux) run on x86_body.rs's portable intrinsics"""
    # the one call in the two-argument (legacy const generic) form
    S.sub('''            core::arch::x86_64::_mm_prefetch(
                self.ents.as_ptr().add(idx as usize) as *const i8,
                core::arch::x86_64::_MM_HINT_T0,
            );''', '''            crate::x86::_mm_prefetch::<3>(self.ents.as_ptr().add(idx as usize) as *const i8);''')
    S.resub(r'\b(?:std|core)::arch::x86_64::', 'crate::x86::')
    # the other legacy-form call, and a compile-time check a generic constant can't make here
    S.sub('let hi = _mm256_extractf128_pd(m, 1);', 'let hi = _mm256_extractf128_pd::<1>(m);')
    S.sub('        const { assert!(T < 55); }\n', '        debug_assert!(T < 55);\n')
    S.resub(r'std::arch::is_x86_feature_detected!\("[\w.]+"\)', 'true')
    # a compiler barrier only (it changes no value)
    S.resub(r'(?m)^\s*core::arch::asm!\("/\* \{0\} \*/", inout\(reg\) elem_raw, options\(pure, nomem, nostack, preserves_flags\)\);\n', '', count=1)
    S.resub(r'(?m)^\s*#\[target_feature\(enable = "[\w.,]+"\)\]\n', '')
    S.resub(r'(?m)^\s*#\[cfg_attr\(all\(\), target_feature\(enable = "[\w.,]+"\)\)\]\n', '')
    assert 'arch::' not in S.s and 'target_feature' not in S.s, 'x86 leftovers'


X86_MOD = """
/// x86 intrinsics on portable vectors (x86/x86_body.rs, checked against core::arch by x86/test)
mod x86 {
    use core::simd::prelude::*;
    use core::simd::Mask;
    #[inline(always)] fn mi8x32(m: Mask<i8, 32>) -> Simd<i8, 32> { m.to_simd() }
    #[inline(always)] fn mi8x16(m: Mask<i8, 16>) -> Simd<i8, 16> { m.to_simd() }
    #[inline(always)] fn mi16x16(m: Mask<i16, 16>) -> Simd<i16, 16> { m.to_simd() }
    #[inline(always)] fn mi32x8(m: Mask<i32, 8>) -> Simd<i32, 8> { m.to_simd() }
    #[inline(always)] fn mi32x4(m: Mask<i32, 4>) -> Simd<i32, 4> { m.to_simd() }
    #[inline(always)] fn mi64x4(m: Mask<i64, 4>) -> Simd<i64, 4> { m.to_simd() }
    #[inline(always)] fn mi64x2(m: Mask<i64, 2>) -> Simd<i64, 2> { m.to_simd() }
@BODY@
}
"""


def x86_mod(rt):
    import os, re
    body = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'x86/x86_body.rs')).read()
    if rt:
        body = re.sub(r'(?m)^(\s*)((?:#\[inline\(always\)\] )?(?:pub )?(?:unsafe )?fn )', r'\1#[unconfined] \2', body)
    return X86_MOD.replace('@BODY@', body)


JIT_STUB = '''    /// No JIT in this build: the context the VM threads through is empty.
    #[cfg(not(all(any(), any())))]
    pub mod jit {
        pub struct JitCtx {
            pub has_sleepers: u8,
        }
        impl JitCtx {
            pub fn new_empty() -> JitCtx {
                JitCtx { has_sleepers: 0 }
            }
            pub fn regs_base(&self) -> *mut u64 {
                std::ptr::null_mut()
            }
            pub fn save_bounds(&self) -> i64 {
                0
            }
            pub fn restore_bounds(&mut self, _b: i64) {}
        }
    }
'''


def balanced(s, i):
    """index just past the bracket that closes the one at s[i]"""
    o = s[i]
    c = {'(': ')', '[': ']', '{': '}'}[o]
    d = 0
    j = i
    while True:
        ch = s[j]
        if ch == o:
            d += 1
        elif ch == c:
            d -= 1
            if d == 0:
                return j + 1
        j += 1


def close_paren(s, i):
    """index just past the parenthesis that closes the one at s[i], past strings and char literals"""
    import re
    d = 0
    j = i
    n = len(s)
    while j < n:
        ch = s[j]
        if ch == '"' or (ch == 'r' and re.match(r'r#*"', s[j:j + 8]) and not (s[j - 1].isalnum() or s[j - 1] == '_')):
            if ch == 'r':
                h = re.match(r'r(#*)"', s[j:]).group(1)
                j = s.index('"' + h, j + 2 + len(h)) + 1 + len(h)
            else:
                j += 1
                while s[j] != '"':
                    j += 2 if s[j] == '\\' else 1
                j += 1
            continue
        if ch == "'":
            m = re.match(r"'(\\.[^']*|[^'\\])'", s[j:])
            if m:
                j += m.end()
                continue
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
            if d == 0:
                return j + 1
        j += 1
    raise ValueError('unbalanced at %d' % i)


def no_debug_asserts(S):
    """debug_assert!s are checked in plain Rattle, which has no switch for a .rt file: as in Rust's
    release build, they are type checked and never run"""
    import re
    out = []
    k = 0
    n = 0
    for m in re.finditer(r'\bdebug_assert(_eq|_ne)?!\(', S.s):
        if m.start() < k:
            continue
        e = close_paren(S.s, m.end() - 1)
        out.append(S.s[k:m.start()])
        out.append('if false { assert%s!%s }' % (m.group(1) or '', S.s[m.end() - 1:e]))
        k = e
        n += 1
    out.append(S.s[k:])
    S.s = ''.join(out)
    return n


def index_to_get(S, field):
    """`X.field[i]` -> `X.field.get(i)`, and `&X.field[i]` -> `X.field.get(i)` (a StrList has no Index)"""
    s = S.s
    out = []
    pos = 0
    n = 0
    pat = re.compile(r'(&?)((?:[A-Za-z_][A-Za-z_0-9]*\.)*' + field + r')\[')
    for m in pat.finditer(s):
        if m.start() < pos:
            continue
        b = m.end() - 1
        e = balanced(s, b)
        out.append(s[pos:m.start()])
        out.append('%s.get(%s)' % (m.group(2), s[b + 1:e - 1]))
        pos = e
        n += 1
    out.append(s[pos:])
    S.s = ''.join(out)
    return n


HELPERS = '''
// ---- Rattle port helpers ----------------------------------------------------------------------
/// RefCell::as_ptr, which Rattle's RefCell lacks: the address of the value inside.
#[inline(always)]
fn rc_cell_ptr<T>(c: &std::rc::Rc<std::cell::RefCell<T>>) -> *mut T {
    cell_ptr(&**c)
}
#[inline(always)]
fn cell_ptr<T>(c: &std::cell::RefCell<T>) -> *mut T {
    let off = refcell_value_offset(std::mem::align_of::<T>());
    unsafe { (c as *const std::cell::RefCell<T> as *const u8).add(off) as *mut T }
}
/// RefCell<T> is { borrow: u32, value: T }: the value is at the u32 rounded up to T's alignment.
/// main checks this once against a borrow.
#[inline(always)]
const fn refcell_value_offset(align: usize) -> usize {
    if align > 4 { align } else { 4 }
}
fn check_refcell_layout() {
    let a = std::cell::RefCell::new(0u64);
    let b = std::cell::RefCell::new(0u8);
    let c = std::cell::RefCell::new([0u32; 3]);
    assert!(cell_ptr(&a) as *const u64 == &*a.borrow() as *const u64);
    assert!(cell_ptr(&b) as *const u8 == &*b.borrow() as *const u8);
    assert!(cell_ptr(&c) as *const [u32; 3] == &*c.borrow() as *const [u32; 3]);
}
/// std::ptr::eq on two texts: same start and length.
#[inline(always)]
fn str_ptr_eq(a: &str, b: &str) -> bool {
    a.as_ptr() == b.as_ptr() && a.len() == b.len()
}
/// `&*(x as *const str)` with a longer lifetime (Rattle has no raw pointer to text or a slice)
#[inline(always)]
unsafe fn extend_str<'a, 'b>(x: &'a str) -> &'b str {
    unsafe { std::mem::transmute::<&'a str, &'b str>(x) }
}
#[inline(always)]
unsafe fn extend_slice<'a, 'b, T>(x: &'a [T]) -> &'b [T] {
    unsafe { std::mem::transmute::<&'a [T], &'b [T]>(x) }
}
'''


def rattle_rs(S):
    """Stage B: Rattle's Rust dialect"""
    # B1. Index<Output = str> needs `str` as a type: StrList's index becomes .get(i)
    S.sub('''    impl std::ops::Index<usize> for StrList {
        type Output = str;
        #[inline(always)]
        fn index(&self, i: usize) -> &str { self.get(i) }
    }
''', '')
    n = sum(index_to_get(S, f) for f in ('local_names_arena', 'attr_strs', r'(?<=prog\.)global_names'))
    assert n > 0

    # B2. RefCell::as_ptr is missing
    S.resub(r'(?<![.\w])(cur_rc|copy|ns|scope|p|st)\.as_ptr\(\)', r'rc_cell_ptr(&\1)', count=20)

    # B3. no raw pointer to text or a slice: lifetime extensions become transmutes
    S.sub('unsafe { &*(&*text as *const str) }', 'unsafe { extend_str(&*text) }')
    S.sub('unsafe { &*(keep.toks.as_slice() as *const [Token]) }', 'unsafe { extend_slice(keep.toks.as_slice()) }')
    S.sub('unsafe { &*(code as *const str) }', 'unsafe { extend_str(code) }')
    # std::ptr::eq on &str
    S.sub('std::ptr::eq(*n, name) || *n == name', 'str_ptr_eq(*n, name) || *n == name')
    S.sub('n == m && std::ptr::eq(*x, *y)', 'n == m && str_ptr_eq(*x, *y)')

    # B4. no process spawn: the gzip branch goes entirely (mkport made it `if false`)
    s = S.s
    a = s.index('        let res = if false {')
    e = s.index('        } else {\n            std::fs::write(&self.path, &out)\n        };\n', a)
    S.s = s[:a] + '        let res = std::fs::write(&self.path, &out);\n' + s[e + len('        } else {\n            std::fs::write(&self.path, &out)\n        };\n'):]

    # B5. Box::leak of a Box<str>: String::leak
    S.sub('Box::leak(raw_text.to_ascii_lowercase().into_boxed_str())', 'raw_text.to_ascii_lowercase().leak()')

    # B6. an array of a const block that names a generic parameter
    S.sub('cache_ptr: std::cell::UnsafeCell::new([const { std::mem::MaybeUninit::uninit() }; 32]),',
          'cache_ptr: std::cell::UnsafeCell::new([std::mem::MaybeUninit::new(std::ptr::null()); 32]),')

    # B7. the borrow checker borrows a whole Box for one field: reach the fields through a plain &mut
    S.resub(r'= &mut self\.audit\b', '= self.audit.as_deref_mut()')
    S.resub(r'self\.prof\.as_mut\(\)', 'self.prof.as_deref_mut()')
    S.resub(r'\.(sync_replay|pure_replay)\.as_mut\(\)', r'.\1.as_deref_mut()')
    S.sub('''            for slot in fe.drones.iter_mut() {
                if let Some(d) = slot.as_mut() {
                    if let Some(rec) = d.pure_rec.take() {
                        if rec.l2_claimed {
                            pure_l2_release(&fe.prog, rec.fid, rec.args_hash);''', '''            let fer: &mut FastExec = &mut *fe;
            for slot in fer.drones.iter_mut() {
                if let Some(d) = slot.as_mut() {
                    if let Some(rec) = d.pure_rec.take() {
                        if rec.l2_claimed {
                            pure_l2_release(&fer.prog, rec.fid, rec.args_hash);''')
    S.sub('''                if let Some(Some(d)) = self.drones.get_mut(si) {
                    if d.sleep_flag && p > 0 {''', '''                if let Some(Some(d)) = self.drones.get_mut(si) {
                    let d = &mut **d;
                    if d.sleep_flag && p > 0 {''')

    # helpers, and main checks the RefCell layout they assume
    S.s = S.s + HELPERS
    S.resub(r'\nfn main\(\) \{\n', '\nfn main() {\n    check_refcell_layout();\n', count=1)
    return S


def plain_rattle(S, tmpdir):
    """Stage C: plain Rattle, by rtgen, whose rewrites call the helpers"""
    import os, subprocess
    here = os.path.dirname(os.path.abspath(__file__))
    rtgen = os.path.join(here, 'rtgen/target/release/rtgen')
    if not os.path.exists(rtgen):
        subprocess.run(['cargo', 'build', '--release', '--offline'], cwd=os.path.join(here, 'rtgen'), check=True)
    a, b = os.path.join(tmpdir, 'rs_stage.rs'), os.path.join(tmpdir, 'rt_stage.rt')
    open(a, 'w').write(S.s)
    subprocess.run([rtgen, a, b], check=True)
    sys.path.insert(0, here)
    import rt_helpers
    S = Src(open(b).read())
    # the helpers' macros have to come before their uses
    S.s = RT_PRELUDE + rt_helpers.helpers() + S.s
    return rattle_rt(S)


RT_PRELUDE = """use core::lang::rust::LoosePartialEq;
"""


def rattle_rt(S):
    """Stage C fixes that rtgen's general rewrites don't cover"""
    # C1. collections, locks and threads as the dialect has them: maps and sets whose keys need no
    #     laws (the same tables, so the same iteration order as the dialect build), locks that give
    #     a Result and threads with no levels
    S.sub('use std::collections::{HashMap, HashSet, VecDeque};',
          'use std::lang::rust::collections::{HashMap, HashSet};\nuse std::collections::VecDeque;')
    S.resub(r'std::collections::hash_map::Entry\b', 'std::lang::rust::collections::Entry')
    S.resub(r'std::collections::(HashMap|HashSet|BTreeMap|BTreeSet|BinaryHeap)\b', r'std::lang::rust::collections::\1')
    S.resub(r'\bstd::sync::', 'std::lang::rust::sync::')
    S.resub(r'\bstd::thread::', 'std::lang::rust::thread::')
    # C2. a type alias states its type's bounds
    S.sub('type FxMap<K: Drop, V: Drop> = HashMap<K, V, FxBuild>;', 'type FxMap<K: std::hash::Hash + Drop, V: Drop> = HashMap<K, V, FxBuild>;')
    # C3. every type has a size
    S.resub(r'\btrait (\w+): Sized \{', r'trait \1 {')
    # C4. Deref to a slice is DerefSlice
    S.sub("""    impl<T: Drop> std::ops::Deref for ArenaSlice<T> {
        type Target = [T];""", """    impl<T: Drop> core::ops::DerefSlice for ArenaSlice<T> {
        type Elem = T;""")
    S.sub("""    impl std::ops::Deref for SharedGlobals {
        type Target = [u64];""", """    impl core::ops::DerefSlice for SharedGlobals {
        type Elem = u64;""")
    # C5. casts in constants, which can't call RtAs: what fits, or a const fn
    S.sub('t[i] = ((i as u8 as i8) as f64).to_bits();', 't[i] = (i8::from_le_bytes([i as u8]) as f64).to_bits();')
    S.resub(r'(?m)^(\s*)(\(\(20\.0 / [0-9.]+\) \* 1000000000\.0\)) as i64,$',
            r'\1core::num::casts::FloatCast::<i64>::cast(\2),', count=16)
    # C6. a reference pattern under a reference: the binding is already by reference
    S.sub('if let Some(Ok(Some(ref p))) = c.get() {', 'if let Some(Ok(Some(p))) = c.get() {')
    # C7. an integer whose type only its use as an index gives
    S.sub('let b = if r < 1.0 { 0 } else if r < 2.0 { 1 }', 'let b: usize = if r < 1.0 { 0 } else if r < 2.0 { 1 }')
    # C8. an impl IntoIterator's iterator has to be droppable
    S.sub("pub fn from_iter<'a>(it: impl IntoIterator<Item = &'a str> + Drop)",
          "pub fn from_iter<'a>(it: impl IntoIterator<Item = &'a str, IntoIter: Drop> + Drop)")
    # C9. the receiver is borrowed before the arguments are evaluated: evaluate them first
    S.resub(r'(?m)^(\s*)rec\.note_resume_at\((crate::RtSub::w_sub\(.*, rec\.start_op\))\);$',
            r'\1{ let resume_at = \2; rec.note_resume_at(resume_at); }', count=5)
    # C10. loose maps compare loosely
    S.sub('if warn_totals[ci] != warn_totals[0] {', 'if !LoosePartialEq::eq(&warn_totals[ci], &warn_totals[0]) {')
    # C12. a public field's type is as visible as the field
    S.resub(r'(?m)^    struct TlsPools \{', '    pub struct TlsPools {', count=None)
    # C14. no debug assertions
    no_debug_asserts(S)
    return S


def rattle_rt_jit(S):
    """Stage C fixes for the JIT and the rest of the linux code"""
    # J1. integers whose type only a later sum gives
    for v, n in (('se_free_nest_bonus', 'if n_se == 0 && n_nested >= 1 { 4000 }'), ('whole_fn_bonus', 'if is_whole_fn { 15000 }'),
                 ('md_bonus', 'if allow_multi_drone { 12000 }'), ('se_heavy_penalty', 'if n_se > 12 && n_nested < 4 { 3500 }')):
        S.sub('let %s = %s' % (v, n), 'let %s: usize = %s' % (v, n))
    # J4. a function's address: its name is already a pointer (an extern "C" one's: see J2)
    S.resub(r'(\$?\b[A-Za-z_][\w:]*) as \*const \(\)', r'crate::fn_addr(\1)')
    S.s += """
/// The address of a function: a function's name is a pointer already, so its bits
#[unconfined]
pub fn fn_addr<F: Copy>(f: F) -> *const () {
    unsafe { core::mem::transmute::<F, *const ()>(f) }
}
"""
    # J5. what an import block declares is assumed
    S.resub(r'(?m)^(\s*)extern "C" \{', r'\1unsafe extern "C" {')
    # J2. only an extern "C" function's name is a pointer (a plain fn's is a zero-sized item). The
    #     arena goes near the helpers, so near one of them; and the text's huge-page hint, which
    #     finds the text by main's address, goes (it changes no output)
    S.sub('crate::fn_addr(jit_arena_map)', 'crate::fn_addr(jit_cmp_chain)')
    S.sub('    let target = crate::RtAs::<usize>::rt_as(crate::fn_addr(main));\n', '    let target = 0usize;\n')
    S.sub('\n    enable_text_hugepages();\n', '\n')
    # J3. tier 2 runs gcc through cshim/spawn.c
    S.resub(r'\bstd::process::Command::new\(', 'crate::rt_process::Command::new(', count=2)
    S.s += RT_PROCESS


RT_PROCESS = """
/// What tier 2 uses of std::process::Command, over posix_spawn (cshim/spawn.c): stdin and stdout
/// go to /dev/null, and the first 64 KiB of stderr are kept.
pub mod rt_process {
    unsafe extern "C" {
        fn tfwr_spawn(args: &[u8], err: &mut [u8], err_len: &mut usize) -> i32;
    }
    #[derive(Drop)]
    pub struct ExitStatus(i32);
    impl ExitStatus {
        #[unconfined]
        pub fn success(&self) -> bool {
            self.0 == 0
        }
    }
    #[derive(Drop)]
    pub struct Output {
        pub status: ExitStatus,
        pub stderr: Vec<u8>,
    }
    #[derive(Drop)]
    pub struct Command {
        args: Vec<u8>,
    }
    impl Command {
        #[unconfined]
        pub fn new(program: &str) -> Command {
            let mut c = Command { args: Vec::new() };
            c.push(program.as_bytes());
            c
        }
        #[unconfined]
        fn push(&mut self, b: &[u8]) {
            self.args.extend_from_slice(b);
            self.args.push(0);
        }
        #[unconfined]
        pub fn arg<S: AsRef<std::ffi::OsStr> + Drop>(&mut self, a: S) -> &mut Command {
            self.push(a.as_ref().as_encoded_bytes());
            self
        }
        #[unconfined]
        pub fn args<const N: usize>(&mut self, a: [&str; N]) -> &mut Command {
            for s in a {
                self.push(s.as_bytes());
            }
            self
        }
        #[unconfined]
        pub fn output(&mut self) -> std::io::Result<Output> {
            let mut err = vec![0u8; 65536];
            let mut n = 0usize;
            let st = unsafe { tfwr_spawn(&self.args, &mut err, &mut n) };
            if st == -1 {
                return Err(std::io::Error::from(std::io::ErrorKind::Other));
            }
            err.truncate(n);
            Ok(Output { status: ExitStatus(st), stderr: err })
        }
    }
}
"""


def main():
    args = sys.argv[1:]
    stage = 'rt'
    if '--stage' in args:
        k = args.index('--stage')
        stage = args[k + 1]
        del args[k:k + 2]
    simd = '--simd' in args or '--jit' in args
    jit = '--jit' in args
    args = [a for a in args if a not in ('--simd', '--jit')]
    src, out = args
    S = port(src, simd, jit)
    if stage != 'port':
        S = rattle_rs(S)
    if stage == 'rt':
        import os
        S = plain_rattle(S, os.path.dirname(os.path.abspath(out)))
        if jit:
            rattle_rt_jit(S)
    if simd:
        S.s += x86_mod(stage == 'rt')
    open(out, 'w').write(S.s)


if __name__ == '__main__':
    main()
