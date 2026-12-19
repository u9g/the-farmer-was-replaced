#![feature(portable_simd)]
#![allow(unused, non_camel_case_types, unused_unsafe, static_mut_refs)]
use core::arch::x86_64::*;
use std::mem::transmute;
mod shim {
    use std::simd::prelude::*;
    use std::simd::Mask;
    #[inline(always)] fn mi8x32(m: Mask<i8, 32>) -> Simd<i8, 32> { m.to_simd() }
    #[inline(always)] fn mi8x16(m: Mask<i8, 16>) -> Simd<i8, 16> { m.to_simd() }
    #[inline(always)] fn mi16x16(m: Mask<i16, 16>) -> Simd<i16, 16> { m.to_simd() }
    #[inline(always)] fn mi32x8(m: Mask<i32, 8>) -> Simd<i32, 8> { m.to_simd() }
    #[inline(always)] fn mi32x4(m: Mask<i32, 4>) -> Simd<i32, 4> { m.to_simd() }
    #[inline(always)] fn mi64x4(m: Mask<i64, 4>) -> Simd<i64, 4> { m.to_simd() }
    #[inline(always)] fn mi64x2(m: Mask<i64, 2>) -> Simd<i64, 2> { m.to_simd() }
    include!("../../x86_body.rs");
}
struct Rng(u64);
impl Rng {
    fn raw(&mut self) -> u64 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; self.0 }
    fn u64(&mut self) -> u64 {
        let v = self.raw();
        match v % 8 { 0 => v % 4, 1 => u64::MAX - v % 4, 2 => 0x8000_0000_0000_0000u64.wrapping_add(v % 3), 3 => (v & 0xffff_ffff) | 0x7fff_ffff_0000_0000, _ => self.raw() }
    }
    fn u32(&mut self) -> u32 { let v = self.u64(); if v & 1 == 0 { v as u32 } else { (v >> 32) as u32 } }
    fn i32(&mut self) -> i32 { self.u32() as i32 }
    fn i16(&mut self) -> i16 { self.u32() as i16 }
    fn i8(&mut self) -> i8 { self.u32() as i8 }
    fn i64(&mut self) -> i64 { self.u64() as i64 }
    fn lane32(&mut self) -> u32 {
        let v = self.raw();
        match v % 7 { 0 => (v >> 8) as u32 % 40, 1 => 0x8000_0000 | (v >> 8) as u32 % 4, 2 => 0x7fff_fff0 + (v >> 8) as u32 % 32,
            3 => ((v >> 8) as u32 % 70000).wrapping_sub(35000), 4 => (v >> 8) as u32 & 0x8080_8080, _ => (v >> 16) as u32 }
    }
    fn f64(&mut self) -> f64 { let v = self.raw(); match v % 8 { 0 => f64::NAN, 1 => -0.0, 2 => 0.0, 3 => f64::INFINITY, 4 => -1.5, _ => ((v >> 8) % 1000) as f64 * 0.25 - 100.0 } }
    fn m256i(&mut self) -> std::simd::Simd<i64, 4> { let mut a = [0u32; 8]; for x in a.iter_mut() { *x = self.lane32(); } unsafe { transmute(a) } }
    fn m128i(&mut self) -> std::simd::Simd<i64, 2> { let mut a = [0u32; 4]; for x in a.iter_mut() { *x = self.lane32(); } unsafe { transmute(a) } }
    fn m256d(&mut self) -> std::simd::Simd<f64, 4> { std::simd::Simd::from_array([self.f64(), self.f64(), self.f64(), self.f64()]) }
    fn m128d(&mut self) -> std::simd::Simd<f64, 2> { std::simd::Simd::from_array([self.f64(), self.f64()]) }
    fn m256(&mut self) -> std::simd::Simd<f32, 8> { unsafe { transmute(self.m256i()) } }
    fn m128(&mut self) -> std::simd::Simd<f32, 4> { unsafe { transmute(self.m128i()) } }
}
static mut FAILS: u32 = 0;
fn check<A, B>(s: &A, t: &B, name: &str, args: &str) {
    let n = std::mem::size_of::<A>();
    assert_eq!(n, std::mem::size_of::<B>(), "{name}: sizes");
    let sa = unsafe { std::slice::from_raw_parts(s as *const A as *const u8, n) };
    let ta = unsafe { std::slice::from_raw_parts(t as *const B as *const u8, n) };
    if sa != ta {
        unsafe { FAILS += 1; if FAILS < 40 { println!("MISMATCH {name} args {args}\n  shim {sa:?}\n  real {ta:?}"); } }
    }
}
const N: usize = 20000;
#[target_feature(enable = "avx2,bmi1,bmi2,sse4.1")]
unsafe fn run(r: &mut Rng) {
@TESTS@
}
fn main() {
    let mut r = Rng(0x9e3779b97f4a7c15);
    unsafe { run(&mut r); }
    let buf: Vec<u8> = (0..100u32).map(|i| (i * 37 + 11) as u8).collect();
    for off in 0..40 { unsafe {
        let p = buf.as_ptr().add(off);
        check(&shim::_mm256_loadu_si256(p as *const _), &_mm256_loadu_si256(p as *const _), "loadu256", "");
        check(&shim::_mm_loadu_si128(p as *const _), &_mm_loadu_si128(p as *const _), "loadu128", "");
        check(&shim::_mm_loadl_epi64(p as *const _), &_mm_loadl_epi64(p as *const _), "loadl", "");
        check(&shim::_mm256_loadu_pd(p as *const f64), &_mm256_loadu_pd(p as *const f64), "loadu_pd", "");
        check(&shim::_mm_loadu_pd(p as *const f64), &_mm_loadu_pd(p as *const f64), "loadu_pd128", "");
        let mut o1 = [0u8; 40]; let mut o2 = [0u8; 40];
        shim::_mm256_storeu_si256(o1.as_mut_ptr().add(3) as *mut _, shim::_mm256_loadu_si256(p as *const _));
        _mm256_storeu_si256(o2.as_mut_ptr().add(3) as *mut _, _mm256_loadu_si256(p as *const _));
        shim::_mm_storel_epi64(o1.as_mut_ptr().add(30) as *mut _, shim::_mm_loadu_si128(p as *const _));
        _mm_storel_epi64(o2.as_mut_ptr().add(30) as *mut _, _mm_loadu_si128(p as *const _));
        check(&o1, &o2, "stores", "");
    } }
    let e: [i8; 32] = core::array::from_fn(|i| (i as i8).wrapping_mul(37));
    unsafe { check(&shim::_mm256_setr_epi8(e[0],e[1],e[2],e[3],e[4],e[5],e[6],e[7],e[8],e[9],e[10],e[11],e[12],e[13],e[14],e[15],e[16],e[17],e[18],e[19],e[20],e[21],e[22],e[23],e[24],e[25],e[26],e[27],e[28],e[29],e[30],e[31]),
        &_mm256_setr_epi8(e[0],e[1],e[2],e[3],e[4],e[5],e[6],e[7],e[8],e[9],e[10],e[11],e[12],e[13],e[14],e[15],e[16],e[17],e[18],e[19],e[20],e[21],e[22],e[23],e[24],e[25],e[26],e[27],e[28],e[29],e[30],e[31]), "setr_epi8", ""); }
    let f = unsafe { FAILS };
    println!("@NFN@ functions checked, {} mismatches", f);
    std::process::exit(if f == 0 { 0 } else { 1 });
}
