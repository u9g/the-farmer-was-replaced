// The x86 SIMD intrinsics that tfwr_sim uses, on portable vectors (Simd<T, N>), bit for bit.
//
// This body compiles in plain Rattle (inside the port, as `mod x86`) and in Rust nightly with
// portable_simd (x86/test, which checks it against core::arch). So it keeps to what both have:
// Simd's operators (integers wrap), simd_eq/simd_gt/..., Mask::select, simd_swizzle!, from_array
// and to_array, core::mem::transmute, wrapping_* on scalars, and only `as` casts that fit. Each
// environment defines `mi8x32` .. `mi64x2` (a mask as its lanes of all ones or zeros).
//
// Immediates are const generics, as in core::arch. An x86 shift by an immediate past the width
// gives 0 (or the sign, for an arithmetic one), unlike Simd's `<<`, so those are written out.

pub type __m256i = Simd<i64, 4>;
pub type __m128i = Simd<i64, 2>;
pub type __m256 = Simd<f32, 8>;
pub type __m256d = Simd<f64, 4>;
pub type __m128 = Simd<f32, 4>;
pub type __m128d = Simd<f64, 2>;

pub const _CMP_NGT_UQ: i32 = 0x1a;
pub const _MM_HINT_T0: i32 = 3;

// ---- views
#[inline(always)] fn i8x32(a: __m256i) -> Simd<i8, 32> { unsafe { core::mem::transmute::<__m256i, Simd<i8, 32>>(a) } }
#[inline(always)] fn u8x32(a: __m256i) -> Simd<u8, 32> { unsafe { core::mem::transmute::<__m256i, Simd<u8, 32>>(a) } }
#[inline(always)] fn i16x16(a: __m256i) -> Simd<i16, 16> { unsafe { core::mem::transmute::<__m256i, Simd<i16, 16>>(a) } }
#[inline(always)] fn u16x16(a: __m256i) -> Simd<u16, 16> { unsafe { core::mem::transmute::<__m256i, Simd<u16, 16>>(a) } }
#[inline(always)] fn i32x8(a: __m256i) -> Simd<i32, 8> { unsafe { core::mem::transmute::<__m256i, Simd<i32, 8>>(a) } }
#[inline(always)] fn u32x8(a: __m256i) -> Simd<u32, 8> { unsafe { core::mem::transmute::<__m256i, Simd<u32, 8>>(a) } }
#[inline(always)] fn u64x4(a: __m256i) -> Simd<u64, 4> { unsafe { core::mem::transmute::<__m256i, Simd<u64, 4>>(a) } }
#[inline(always)] fn i8x16(a: __m128i) -> Simd<i8, 16> { unsafe { core::mem::transmute::<__m128i, Simd<i8, 16>>(a) } }
#[inline(always)] fn u8x16(a: __m128i) -> Simd<u8, 16> { unsafe { core::mem::transmute::<__m128i, Simd<u8, 16>>(a) } }
#[inline(always)] fn i16x8(a: __m128i) -> Simd<i16, 8> { unsafe { core::mem::transmute::<__m128i, Simd<i16, 8>>(a) } }
#[inline(always)] fn u16x8(a: __m128i) -> Simd<u16, 8> { unsafe { core::mem::transmute::<__m128i, Simd<u16, 8>>(a) } }
#[inline(always)] fn i32x4(a: __m128i) -> Simd<i32, 4> { unsafe { core::mem::transmute::<__m128i, Simd<i32, 4>>(a) } }
#[inline(always)] fn u32x4(a: __m128i) -> Simd<u32, 4> { unsafe { core::mem::transmute::<__m128i, Simd<u32, 4>>(a) } }
#[inline(always)] fn u64x2(a: __m128i) -> Simd<u64, 2> { unsafe { core::mem::transmute::<__m128i, Simd<u64, 2>>(a) } }
#[inline(always)] fn w8(a: Simd<i8, 32>) -> __m256i { unsafe { core::mem::transmute::<Simd<i8, 32>, __m256i>(a) } }
#[inline(always)] fn wu8(a: Simd<u8, 32>) -> __m256i { unsafe { core::mem::transmute::<Simd<u8, 32>, __m256i>(a) } }
#[inline(always)] fn w16(a: Simd<i16, 16>) -> __m256i { unsafe { core::mem::transmute::<Simd<i16, 16>, __m256i>(a) } }
#[inline(always)] fn w32(a: Simd<i32, 8>) -> __m256i { unsafe { core::mem::transmute::<Simd<i32, 8>, __m256i>(a) } }
#[inline(always)] fn wu32(a: Simd<u32, 8>) -> __m256i { unsafe { core::mem::transmute::<Simd<u32, 8>, __m256i>(a) } }
#[inline(always)] fn wu64(a: Simd<u64, 4>) -> __m256i { unsafe { core::mem::transmute::<Simd<u64, 4>, __m256i>(a) } }
#[inline(always)] fn v8(a: Simd<i8, 16>) -> __m128i { unsafe { core::mem::transmute::<Simd<i8, 16>, __m128i>(a) } }
#[inline(always)] fn vu8(a: Simd<u8, 16>) -> __m128i { unsafe { core::mem::transmute::<Simd<u8, 16>, __m128i>(a) } }
#[inline(always)] fn vu16(a: Simd<u16, 8>) -> __m128i { unsafe { core::mem::transmute::<Simd<u16, 8>, __m128i>(a) } }
#[inline(always)] fn v32(a: Simd<i32, 4>) -> __m128i { unsafe { core::mem::transmute::<Simd<i32, 4>, __m128i>(a) } }
#[inline(always)] fn vu32(a: Simd<u32, 4>) -> __m128i { unsafe { core::mem::transmute::<Simd<u32, 4>, __m128i>(a) } }
#[inline(always)] fn vu64(a: Simd<u64, 2>) -> __m128i { unsafe { core::mem::transmute::<Simd<u64, 2>, __m128i>(a) } }
#[inline(always)] fn bits_pd(a: __m256d) -> Simd<u64, 4> { unsafe { core::mem::transmute::<__m256d, Simd<u64, 4>>(a) } }
#[inline(always)] fn bits_pd2(a: __m128d) -> Simd<u64, 2> { unsafe { core::mem::transmute::<__m128d, Simd<u64, 2>>(a) } }
#[inline(always)] fn pd_bits(a: Simd<u64, 4>) -> __m256d { unsafe { core::mem::transmute::<Simd<u64, 4>, __m256d>(a) } }
#[inline(always)] fn pd2_bits(a: Simd<u64, 2>) -> __m128d { unsafe { core::mem::transmute::<Simd<u64, 2>, __m128d>(a) } }

/// The two 128-bit halves of a 256-bit vector, and back.
#[inline(always)] fn halves(a: __m256i) -> (__m128i, __m128i) { let x = a.to_array(); (Simd::from_array([x[0], x[1]]), Simd::from_array([x[2], x[3]])) }
#[inline(always)] fn join(lo: __m128i, hi: __m128i) -> __m256i { let l = lo.to_array(); let h = hi.to_array(); Simd::from_array([l[0], l[1], h[0], h[1]]) }

// ---- integer arithmetic, comparisons, logic
#[inline(always)] pub unsafe fn _mm256_add_epi32(a: __m256i, b: __m256i) -> __m256i { w32(i32x8(a) + i32x8(b)) }
#[inline(always)] pub unsafe fn _mm256_sub_epi32(a: __m256i, b: __m256i) -> __m256i { w32(i32x8(a) - i32x8(b)) }
#[inline(always)] pub unsafe fn _mm256_add_epi64(a: __m256i, b: __m256i) -> __m256i { a + b }
#[inline(always)] pub unsafe fn _mm256_sub_epi64(a: __m256i, b: __m256i) -> __m256i { a - b }
#[inline(always)] pub unsafe fn _mm256_mullo_epi32(a: __m256i, b: __m256i) -> __m256i { w32(i32x8(a) * i32x8(b)) }
#[inline(always)] pub unsafe fn _mm256_mul_epu32(a: __m256i, b: __m256i) -> __m256i {
    let m = Simd::<u64, 4>::splat(0xffff_ffff);
    wu64((u64x4(a) & m) * (u64x4(b) & m))
}
#[inline(always)] pub unsafe fn _mm256_abs_epi32(a: __m256i) -> __m256i {
    let x = i32x8(a);
    let neg = x.simd_lt(Simd::splat(0));
    w32(neg.select(Simd::splat(0) - x, x))
}
#[inline(always)] pub unsafe fn _mm_add_epi32(a: __m128i, b: __m128i) -> __m128i { v32(i32x4(a) + i32x4(b)) }
#[inline(always)] pub unsafe fn _mm_sub_epi32(a: __m128i, b: __m128i) -> __m128i { v32(i32x4(a) - i32x4(b)) }

#[inline(always)] pub unsafe fn _mm256_cmpgt_epi32(a: __m256i, b: __m256i) -> __m256i { w32(mi32x8(i32x8(a).simd_gt(i32x8(b)))) }
#[inline(always)] pub unsafe fn _mm256_cmpgt_epi64(a: __m256i, b: __m256i) -> __m256i { mi64x4(a.simd_gt(b)) }
#[inline(always)] pub unsafe fn _mm256_cmpeq_epi8(a: __m256i, b: __m256i) -> __m256i { w8(mi8x32(i8x32(a).simd_eq(i8x32(b)))) }
#[inline(always)] pub unsafe fn _mm256_cmpeq_epi16(a: __m256i, b: __m256i) -> __m256i { w16(mi16x16(i16x16(a).simd_eq(i16x16(b)))) }
#[inline(always)] pub unsafe fn _mm256_cmpeq_epi32(a: __m256i, b: __m256i) -> __m256i { w32(mi32x8(i32x8(a).simd_eq(i32x8(b)))) }
#[inline(always)] pub unsafe fn _mm256_cmpeq_epi64(a: __m256i, b: __m256i) -> __m256i { mi64x4(a.simd_eq(b)) }
#[inline(always)] pub unsafe fn _mm_cmpgt_epi32(a: __m128i, b: __m128i) -> __m128i { v32(mi32x4(i32x4(a).simd_gt(i32x4(b)))) }
#[inline(always)] pub unsafe fn _mm_cmpeq_epi32(a: __m128i, b: __m128i) -> __m128i { v32(mi32x4(i32x4(a).simd_eq(i32x4(b)))) }
#[inline(always)] pub unsafe fn _mm_cmpeq_epi8(a: __m128i, b: __m128i) -> __m128i { v8(mi8x16(i8x16(a).simd_eq(i8x16(b)))) }
#[inline(always)] pub unsafe fn _mm_cmplt_epi8(a: __m128i, b: __m128i) -> __m128i { v8(mi8x16(i8x16(a).simd_lt(i8x16(b)))) }

#[inline(always)] pub unsafe fn _mm256_min_epi32(a: __m256i, b: __m256i) -> __m256i { let (x, y) = (i32x8(a), i32x8(b)); w32(x.simd_lt(y).select(x, y)) }
#[inline(always)] pub unsafe fn _mm256_max_epi32(a: __m256i, b: __m256i) -> __m256i { let (x, y) = (i32x8(a), i32x8(b)); w32(x.simd_gt(y).select(x, y)) }
#[inline(always)] pub unsafe fn _mm256_min_epu32(a: __m256i, b: __m256i) -> __m256i { let (x, y) = (u32x8(a), u32x8(b)); wu32(x.simd_lt(y).select(x, y)) }
#[inline(always)] pub unsafe fn _mm256_max_epu8(a: __m256i, b: __m256i) -> __m256i { let (x, y) = (u8x32(a), u8x32(b)); wu8(x.simd_gt(y).select(x, y)) }
#[inline(always)] pub unsafe fn _mm_min_epi32(a: __m128i, b: __m128i) -> __m128i { let (x, y) = (i32x4(a), i32x4(b)); v32(x.simd_lt(y).select(x, y)) }
#[inline(always)] pub unsafe fn _mm_min_epu32(a: __m128i, b: __m128i) -> __m128i { let (x, y) = (u32x4(a), u32x4(b)); vu32(x.simd_lt(y).select(x, y)) }

#[inline(always)] pub unsafe fn _mm256_and_si256(a: __m256i, b: __m256i) -> __m256i { a & b }
#[inline(always)] pub unsafe fn _mm256_or_si256(a: __m256i, b: __m256i) -> __m256i { a | b }
#[inline(always)] pub unsafe fn _mm256_xor_si256(a: __m256i, b: __m256i) -> __m256i { a ^ b }
#[inline(always)] pub unsafe fn _mm256_andnot_si256(a: __m256i, b: __m256i) -> __m256i { !a & b }
#[inline(always)] pub unsafe fn _mm_or_si128(a: __m128i, b: __m128i) -> __m128i { a | b }
#[inline(always)] pub unsafe fn _mm_xor_si128(a: __m128i, b: __m128i) -> __m128i { a ^ b }
#[inline(always)] pub unsafe fn _mm256_testz_si256(a: __m256i, b: __m256i) -> i32 {
    let x = (a & b).to_array();
    if (x[0] | x[1] | x[2] | x[3]) == 0 { 1 } else { 0 }
}

// ---- blends and masks
#[inline(always)] pub unsafe fn _mm256_blendv_epi8(a: __m256i, b: __m256i, mask: __m256i) -> __m256i {
    let m = i8x32(mask).simd_lt(Simd::splat(0));
    w8(m.select(i8x32(b), i8x32(a)))
}
#[inline(always)] pub unsafe fn _mm256_blend_epi32<const IMM8: i32>(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (i32x8(a).to_array(), i32x8(b).to_array());
    let mut r = x;
    let mut i = 0usize;
    while i < 8 {
        if (IMM8 >> i) & 1 != 0 { r[i] = y[i]; }
        i += 1;
    }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_blendv_pd(a: __m256d, b: __m256d, mask: __m256d) -> __m256d {
    let m = bits_pd(mask) >> Simd::splat(63);
    pd_bits(m.simd_eq(Simd::splat(1)).select(bits_pd(b), bits_pd(a)))
}
#[inline(always)] pub unsafe fn _mm256_movemask_epi8(a: __m256i) -> i32 {
    let x = u8x32(a).to_array();
    let mut r = 0i32;
    let mut i = 0usize;
    while i < 32 { r |= ((x[i] >> 7) as i32) << i; i += 1; }
    r
}
#[inline(always)] pub unsafe fn _mm_movemask_epi8(a: __m128i) -> i32 {
    let x = u8x16(a).to_array();
    let mut r = 0i32;
    let mut i = 0usize;
    while i < 16 { r |= ((x[i] >> 7) as i32) << i; i += 1; }
    r
}
#[inline(always)] pub unsafe fn _mm256_movemask_ps(a: __m256) -> i32 {
    let x = unsafe { core::mem::transmute::<__m256, Simd<u32, 8>>(a) }.to_array();
    let mut r = 0i32;
    let mut i = 0usize;
    while i < 8 { r |= ((x[i] >> 31) as i32) << i; i += 1; }
    r
}
#[inline(always)] pub unsafe fn _mm_movemask_ps(a: __m128) -> i32 {
    let x = unsafe { core::mem::transmute::<__m128, Simd<u32, 4>>(a) }.to_array();
    let mut r = 0i32;
    let mut i = 0usize;
    while i < 4 { r |= ((x[i] >> 31) as i32) << i; i += 1; }
    r
}
#[inline(always)] pub unsafe fn _mm256_movemask_pd(a: __m256d) -> i32 {
    let x = bits_pd(a).to_array();
    let mut r = 0i32;
    let mut i = 0usize;
    while i < 4 { r |= ((x[i] >> 63) as i32) << i; i += 1; }
    r
}
#[inline(always)] pub unsafe fn _mm_movemask_pd(a: __m128d) -> i32 {
    let x = bits_pd2(a).to_array();
    (((x[0] >> 63) as i32)) | (((x[1] >> 63) as i32) << 1)
}

// ---- casts between views (no change to the bits)
#[inline(always)] pub unsafe fn _mm256_castsi256_ps(a: __m256i) -> __m256 { unsafe { core::mem::transmute::<__m256i, __m256>(a) } }
#[inline(always)] pub unsafe fn _mm256_castsi256_pd(a: __m256i) -> __m256d { unsafe { core::mem::transmute::<__m256i, __m256d>(a) } }
#[inline(always)] pub unsafe fn _mm256_castpd_si256(a: __m256d) -> __m256i { unsafe { core::mem::transmute::<__m256d, __m256i>(a) } }
#[inline(always)] pub unsafe fn _mm256_castsi256_si128(a: __m256i) -> __m128i { halves(a).0 }
#[inline(always)] pub unsafe fn _mm256_castsi128_si256(a: __m128i) -> __m256i { join(a, Simd::splat(0)) }
#[inline(always)] pub unsafe fn _mm256_castpd256_pd128(a: __m256d) -> __m128d { let x = a.to_array(); Simd::from_array([x[0], x[1]]) }
#[inline(always)] pub unsafe fn _mm_castsi128_ps(a: __m128i) -> __m128 { unsafe { core::mem::transmute::<__m128i, __m128>(a) } }
#[inline(always)] pub unsafe fn _mm_castsi128_pd(a: __m128i) -> __m128d { unsafe { core::mem::transmute::<__m128i, __m128d>(a) } }
#[inline(always)] pub unsafe fn _mm_castps_si128(a: __m128) -> __m128i { unsafe { core::mem::transmute::<__m128, __m128i>(a) } }

// ---- lanes moved across the vector
/// Each 128-bit half picks a half of `a` or `b` (or zero) by its 4 bits of the immediate.
#[inline(always)] pub unsafe fn _mm256_permute2x128_si256<const IMM8: i32>(a: __m256i, b: __m256i) -> __m256i {
    let (al, ah) = halves(a);
    let (bl, bh) = halves(b);
    let pick = |c: i32| -> __m128i {
        if c & 8 != 0 { return Simd::splat(0); }
        match c & 3 { 0 => al, 1 => ah, 2 => bl, _ => bh }
    };
    join(pick(IMM8 & 15), pick((IMM8 >> 4) & 15))
}
/// In each 128-bit lane, the 32 bytes `a:b` (b low) shifted right by the immediate.
#[inline(always)] pub unsafe fn _mm256_alignr_epi8<const IMM8: i32>(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (u8x32(a).to_array(), u8x32(b).to_array());
    let mut r = [0u8; 32];
    let s = (IMM8 & 255) as usize;
    let mut lane = 0usize;
    while lane < 32 {
        let mut i = 0usize;
        while i < 16 {
            let k = i + s;
            r[lane + i] = if k < 16 { y[lane + k] } else if k < 32 { x[lane + k - 16] } else { 0 };
            i += 1;
        }
        lane += 16;
    }
    wu8(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm_alignr_epi8<const IMM8: i32>(a: __m128i, b: __m128i) -> __m128i {
    let (x, y) = (u8x16(a).to_array(), u8x16(b).to_array());
    let mut r = [0u8; 16];
    let s = (IMM8 & 255) as usize;
    let mut i = 0usize;
    while i < 16 {
        let k = i + s;
        r[i] = if k < 16 { y[k] } else if k < 32 { x[k - 16] } else { 0 };
        i += 1;
    }
    vu8(Simd::from_array(r))
}
/// Each 128-bit lane shifted left by whole bytes.
#[inline(always)] pub unsafe fn _mm256_slli_si256<const IMM8: i32>(a: __m256i) -> __m256i {
    let x = u8x32(a).to_array();
    let mut r = [0u8; 32];
    let s = (IMM8 & 255) as usize;
    let mut lane = 0usize;
    while lane < 32 {
        let mut i = s;
        while i < 16 { r[lane + i] = x[lane + i - s]; i += 1; }
        lane += 16;
    }
    wu8(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm_slli_si128<const IMM8: i32>(a: __m128i) -> __m128i {
    let x = u8x16(a).to_array();
    let mut r = [0u8; 16];
    let s = (IMM8 & 255) as usize;
    let mut i = s;
    while i < 16 { r[i] = x[i - s]; i += 1; }
    vu8(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm_srli_si128<const IMM8: i32>(a: __m128i) -> __m128i {
    let x = u8x16(a).to_array();
    let mut r = [0u8; 16];
    let s = (IMM8 & 255) as usize;
    let mut i = 0usize;
    while i + s < 16 { r[i] = x[i + s]; i += 1; }
    vu8(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_shuffle_epi8(a: __m256i, b: __m256i) -> __m256i {
    let (x, c) = (u8x32(a).to_array(), u8x32(b).to_array());
    let mut r = [0u8; 32];
    let mut i = 0usize;
    while i < 32 {
        let lane = i & 16;
        r[i] = if c[i] & 0x80 != 0 { 0 } else { x[lane + (c[i] & 15) as usize] };
        i += 1;
    }
    wu8(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_shuffle_epi32<const IMM8: i32>(a: __m256i) -> __m256i {
    let x = i32x8(a).to_array();
    let mut r = [0i32; 8];
    let mut i = 0usize;
    while i < 8 {
        let lane = i & 4;
        r[i] = x[lane + ((IMM8 >> (2 * (i & 3))) & 3) as usize];
        i += 1;
    }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm_shuffle_epi32<const IMM8: i32>(a: __m128i) -> __m128i {
    let x = i32x4(a).to_array();
    let mut r = [0i32; 4];
    let mut i = 0usize;
    while i < 4 { r[i] = x[((IMM8 >> (2 * i)) & 3) as usize]; i += 1; }
    v32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm_shuffle_ps<const IMM8: i32>(a: __m128, b: __m128) -> __m128 {
    let (x, y) = (a.to_array(), b.to_array());
    Simd::from_array([x[(IMM8 & 3) as usize], x[((IMM8 >> 2) & 3) as usize], y[((IMM8 >> 4) & 3) as usize], y[((IMM8 >> 6) & 3) as usize]])
}
#[inline(always)] pub unsafe fn _mm256_permutevar8x32_epi32(a: __m256i, idx: __m256i) -> __m256i {
    let (x, c) = (i32x8(a).to_array(), i32x8(idx).to_array());
    let mut r = [0i32; 8];
    let mut i = 0usize;
    while i < 8 { r[i] = x[(c[i] & 7) as usize]; i += 1; }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_permute4x64_epi64<const IMM8: i32>(a: __m256i) -> __m256i {
    let x = a.to_array();
    Simd::from_array([x[(IMM8 & 3) as usize], x[((IMM8 >> 2) & 3) as usize], x[((IMM8 >> 4) & 3) as usize], x[((IMM8 >> 6) & 3) as usize]])
}
#[inline(always)] pub unsafe fn _mm256_unpacklo_epi32(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (i32x8(a).to_array(), i32x8(b).to_array());
    w32(Simd::from_array([x[0], y[0], x[1], y[1], x[4], y[4], x[5], y[5]]))
}
#[inline(always)] pub unsafe fn _mm256_unpackhi_epi32(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (i32x8(a).to_array(), i32x8(b).to_array());
    w32(Simd::from_array([x[2], y[2], x[3], y[3], x[6], y[6], x[7], y[7]]))
}
#[inline(always)] pub unsafe fn _mm256_unpacklo_epi64(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (a.to_array(), b.to_array());
    Simd::from_array([x[0], y[0], x[2], y[2]])
}
#[inline(always)] pub unsafe fn _mm256_unpackhi_epi64(a: __m256i, b: __m256i) -> __m256i {
    let (x, y) = (a.to_array(), b.to_array());
    Simd::from_array([x[1], y[1], x[3], y[3]])
}
#[inline(always)] pub unsafe fn _mm_unpackhi_pd(a: __m128d, b: __m128d) -> __m128d {
    let (x, y) = (a.to_array(), b.to_array());
    Simd::from_array([x[1], y[1]])
}
#[inline(always)] pub unsafe fn _mm256_extracti128_si256<const IMM1: i32>(a: __m256i) -> __m128i {
    let (l, h) = halves(a);
    if IMM1 & 1 == 0 { l } else { h }
}
#[inline(always)] pub unsafe fn _mm256_inserti128_si256<const IMM1: i32>(a: __m256i, b: __m128i) -> __m256i {
    let (l, h) = halves(a);
    if IMM1 & 1 == 0 { join(b, h) } else { join(l, b) }
}
#[inline(always)] pub unsafe fn _mm256_extractf128_pd<const IMM1: i32>(a: __m256d) -> __m128d {
    let x = a.to_array();
    if IMM1 & 1 == 0 { Simd::from_array([x[0], x[1]]) } else { Simd::from_array([x[2], x[3]]) }
}
#[inline(always)] pub unsafe fn _mm256_extract_epi32<const INDEX: i32>(a: __m256i) -> i32 { i32x8(a).to_array()[(INDEX & 7) as usize] }
#[inline(always)] pub unsafe fn _mm_extract_epi32<const IMM8: i32>(a: __m128i) -> i32 { i32x4(a).to_array()[(IMM8 & 3) as usize] }
#[inline(always)] pub unsafe fn _mm_cvtsi128_si32(a: __m128i) -> i32 { i32x4(a).to_array()[0] }
#[inline(always)] pub unsafe fn _mm_cvtsi128_si64(a: __m128i) -> i64 { a.to_array()[0] }
#[inline(always)] pub unsafe fn _mm256_cvtsi256_si32(a: __m256i) -> i32 { i32x8(a).to_array()[0] }
#[inline(always)] pub unsafe fn _mm_cvtsd_f64(a: __m128d) -> f64 { a.to_array()[0] }

// ---- widening and narrowing
#[inline(always)] pub unsafe fn _mm256_cvtepu16_epi32(a: __m128i) -> __m256i {
    let x = u16x8(a).to_array();
    let mut r = [0i32; 8];
    let mut i = 0usize;
    while i < 8 { r[i] = x[i] as i32; i += 1; }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_cvtepi16_epi32(a: __m128i) -> __m256i {
    let x = i16x8(a).to_array();
    let mut r = [0i32; 8];
    let mut i = 0usize;
    while i < 8 { r[i] = x[i] as i32; i += 1; }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_cvtepu8_epi32(a: __m128i) -> __m256i {
    let x = u8x16(a).to_array();
    let mut r = [0i32; 8];
    let mut i = 0usize;
    while i < 8 { r[i] = x[i] as i32; i += 1; }
    w32(Simd::from_array(r))
}
#[inline(always)] pub unsafe fn _mm256_cvtepu32_epi64(a: __m128i) -> __m256i {
    let x = u32x4(a).to_array();
    Simd::from_array([x[0] as i64, x[1] as i64, x[2] as i64, x[3] as i64])
}
/// Per 128-bit lane: a's lanes then b's, each saturated (clamped, then cast, which then fits).
#[inline(always)] pub unsafe fn _mm256_packs_epi32(a: __m256i, b: __m256i) -> __m256i {
    let x = i32x8(a).simd_clamp(Simd::splat(-32768), Simd::splat(32767)).cast::<i16>();
    let y = i32x8(b).simd_clamp(Simd::splat(-32768), Simd::splat(32767)).cast::<i16>();
    w16(simd_swizzle!(x, y, [0, 1, 2, 3, 8, 9, 10, 11, 4, 5, 6, 7, 12, 13, 14, 15]))
}
#[inline(always)] pub unsafe fn _mm256_packs_epi16(a: __m256i, b: __m256i) -> __m256i {
    let x = i16x16(a).simd_clamp(Simd::splat(-128), Simd::splat(127)).cast::<i8>();
    let y = i16x16(b).simd_clamp(Simd::splat(-128), Simd::splat(127)).cast::<i8>();
    w8(simd_swizzle!(x, y, [0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 18, 19, 20, 21, 22, 23,
                            8, 9, 10, 11, 12, 13, 14, 15, 24, 25, 26, 27, 28, 29, 30, 31]))
}
#[inline(always)] pub unsafe fn _mm_packus_epi32(a: __m128i, b: __m128i) -> __m128i {
    let x = i32x4(a).simd_clamp(Simd::splat(0), Simd::splat(65535)).cast::<u16>();
    let y = i32x4(b).simd_clamp(Simd::splat(0), Simd::splat(65535)).cast::<u16>();
    vu16(simd_swizzle!(x, y, [0, 1, 2, 3, 4, 5, 6, 7]))
}
#[inline(always)] pub unsafe fn _mm_packus_epi16(a: __m128i, b: __m128i) -> __m128i {
    let x = i16x8(a).simd_clamp(Simd::splat(0), Simd::splat(255)).cast::<u8>();
    let y = i16x8(b).simd_clamp(Simd::splat(0), Simd::splat(255)).cast::<u8>();
    vu8(simd_swizzle!(x, y, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]))
}

// ---- shifts by an immediate or by lanes (past the width: 0, or the sign)
#[inline(always)] pub unsafe fn _mm256_srli_epi64<const IMM8: i32>(a: __m256i) -> __m256i {
    if IMM8 < 0 || IMM8 > 63 { return Simd::splat(0); }
    wu64(u64x4(a) >> Simd::splat(IMM8 as u64))
}
#[inline(always)] pub unsafe fn _mm256_slli_epi64<const IMM8: i32>(a: __m256i) -> __m256i {
    if IMM8 < 0 || IMM8 > 63 { return Simd::splat(0); }
    wu64(u64x4(a) << Simd::splat(IMM8 as u64))
}
#[inline(always)] pub unsafe fn _mm256_srli_epi32<const IMM8: i32>(a: __m256i) -> __m256i {
    if IMM8 < 0 || IMM8 > 31 { return Simd::splat(0); }
    wu32(u32x8(a) >> Simd::splat(IMM8 as u32))
}
#[inline(always)] pub unsafe fn _mm256_slli_epi32<const IMM8: i32>(a: __m256i) -> __m256i {
    if IMM8 < 0 || IMM8 > 31 { return Simd::splat(0); }
    wu32(u32x8(a) << Simd::splat(IMM8 as u32))
}
#[inline(always)] pub unsafe fn _mm256_srai_epi32<const IMM8: i32>(a: __m256i) -> __m256i {
    let s = if IMM8 < 0 || IMM8 > 31 { 31 } else { IMM8 };
    w32(i32x8(a) >> Simd::splat(s))
}
#[inline(always)] pub unsafe fn _mm_srli_epi32<const IMM8: i32>(a: __m128i) -> __m128i {
    if IMM8 < 0 || IMM8 > 31 { return Simd::splat(0); }
    vu32(u32x4(a) >> Simd::splat(IMM8 as u32))
}
#[inline(always)] pub unsafe fn _mm_slli_epi32<const IMM8: i32>(a: __m128i) -> __m128i {
    if IMM8 < 0 || IMM8 > 31 { return Simd::splat(0); }
    vu32(u32x4(a) << Simd::splat(IMM8 as u32))
}
#[inline(always)] pub unsafe fn _mm256_sllv_epi32(a: __m256i, count: __m256i) -> __m256i {
    let (x, c) = (u32x8(a), u32x8(count));
    let big = c.simd_gt(Simd::splat(31));
    wu32(big.select(Simd::splat(0), x << (c & Simd::splat(31))))
}

// ---- making vectors
#[inline(always)] pub unsafe fn _mm256_setzero_si256() -> __m256i { Simd::splat(0) }
#[inline(always)] pub unsafe fn _mm_setzero_si128() -> __m128i { Simd::splat(0) }
#[inline(always)] pub unsafe fn _mm256_setzero_pd() -> __m256d { Simd::splat(0.0) }
#[inline(always)] pub unsafe fn _mm256_set1_epi32(a: i32) -> __m256i { w32(Simd::splat(a)) }
#[inline(always)] pub unsafe fn _mm256_set1_epi16(a: i16) -> __m256i { w16(Simd::splat(a)) }
#[inline(always)] pub unsafe fn _mm256_set1_epi8(a: i8) -> __m256i { w8(Simd::splat(a)) }
#[inline(always)] pub unsafe fn _mm256_set1_epi64x(a: i64) -> __m256i { Simd::splat(a) }
#[inline(always)] pub unsafe fn _mm256_set1_pd(a: f64) -> __m256d { Simd::splat(a) }
#[inline(always)] pub unsafe fn _mm_set1_epi32(a: i32) -> __m128i { v32(Simd::splat(a)) }
#[inline(always)] pub unsafe fn _mm_set1_epi8(a: i8) -> __m128i { v8(Simd::splat(a)) }
#[inline(always)] pub unsafe fn _mm_set1_pd(a: f64) -> __m128d { Simd::splat(a) }
#[inline(always)] pub unsafe fn _mm256_setr_epi32(e0: i32, e1: i32, e2: i32, e3: i32, e4: i32, e5: i32, e6: i32, e7: i32) -> __m256i {
    w32(Simd::from_array([e0, e1, e2, e3, e4, e5, e6, e7]))
}
#[inline(always)] pub unsafe fn _mm_setr_epi32(e0: i32, e1: i32, e2: i32, e3: i32) -> __m128i { v32(Simd::from_array([e0, e1, e2, e3])) }
#[inline(always)] pub unsafe fn _mm256_set_epi64x(e3: i64, e2: i64, e1: i64, e0: i64) -> __m256i { Simd::from_array([e0, e1, e2, e3]) }
#[inline(always)] pub unsafe fn _mm_set_epi64x(e1: i64, e0: i64) -> __m128i { Simd::from_array([e0, e1]) }
#[inline(always)] pub unsafe fn _mm256_setr_epi8(
    e00: i8, e01: i8, e02: i8, e03: i8, e04: i8, e05: i8, e06: i8, e07: i8,
    e08: i8, e09: i8, e10: i8, e11: i8, e12: i8, e13: i8, e14: i8, e15: i8,
    e16: i8, e17: i8, e18: i8, e19: i8, e20: i8, e21: i8, e22: i8, e23: i8,
    e24: i8, e25: i8, e26: i8, e27: i8, e28: i8, e29: i8, e30: i8, e31: i8,
) -> __m256i {
    w8(Simd::from_array([
        e00, e01, e02, e03, e04, e05, e06, e07, e08, e09, e10, e11, e12, e13, e14, e15,
        e16, e17, e18, e19, e20, e21, e22, e23, e24, e25, e26, e27, e28, e29, e30, e31,
    ]))
}

// ---- memory
#[inline(always)] pub unsafe fn _mm256_loadu_si256(p: *const __m256i) -> __m256i { unsafe { core::ptr::read_unaligned(p) } }
#[inline(always)] pub unsafe fn _mm256_load_si256(p: *const __m256i) -> __m256i { unsafe { core::ptr::read_unaligned(p) } }
#[inline(always)] pub unsafe fn _mm256_storeu_si256(p: *mut __m256i, a: __m256i) { unsafe { core::ptr::write_unaligned(p, a) } }
#[inline(always)] pub unsafe fn _mm256_store_si256(p: *mut __m256i, a: __m256i) { unsafe { core::ptr::write_unaligned(p, a) } }
#[inline(always)] pub unsafe fn _mm_loadu_si128(p: *const __m128i) -> __m128i { unsafe { core::ptr::read_unaligned(p) } }
#[inline(always)] pub unsafe fn _mm_storeu_si128(p: *mut __m128i, a: __m128i) { unsafe { core::ptr::write_unaligned(p, a) } }
#[inline(always)] pub unsafe fn _mm_loadl_epi64(p: *const __m128i) -> __m128i {
    let lo = unsafe { core::ptr::read_unaligned(p as *const i64) };
    Simd::from_array([lo, 0])
}
#[inline(always)] pub unsafe fn _mm_storel_epi64(p: *mut __m128i, a: __m128i) {
    unsafe { core::ptr::write_unaligned(p as *mut i64, a.to_array()[0]) }
}
#[inline(always)] pub unsafe fn _mm256_loadu_pd(p: *const f64) -> __m256d { unsafe { core::ptr::read_unaligned(p as *const __m256d) } }
#[inline(always)] pub unsafe fn _mm256_storeu_pd(p: *mut f64, a: __m256d) { unsafe { core::ptr::write_unaligned(p as *mut __m256d, a) } }
#[inline(always)] pub unsafe fn _mm_loadu_pd(p: *const f64) -> __m128d { unsafe { core::ptr::read_unaligned(p as *const __m128d) } }
#[inline(always)] pub unsafe fn _mm_prefetch<const STRATEGY: i32>(_p: *const i8) {}

// ---- floats (x86's min takes the second operand unless the first is less)
#[inline(always)] pub unsafe fn _mm256_min_pd(a: __m256d, b: __m256d) -> __m256d { a.simd_lt(b).select(a, b) }
#[inline(always)] pub unsafe fn _mm_min_pd(a: __m128d, b: __m128d) -> __m128d { a.simd_lt(b).select(a, b) }
#[inline(always)] pub unsafe fn _mm256_add_pd(a: __m256d, b: __m256d) -> __m256d { a + b }
#[inline(always)] pub unsafe fn _mm256_sub_pd(a: __m256d, b: __m256d) -> __m256d { a - b }
/// Only the predicate that the sim uses: not greater than, unordered (true for a NaN).
#[inline(always)] pub unsafe fn _mm256_cmp_pd<const IMM5: i32>(a: __m256d, b: __m256d) -> __m256d {
    let gt = a.simd_gt(b);
    pd_bits(gt.select(Simd::splat(0), Simd::splat(u64::MAX)))
}
#[inline(always)] pub unsafe fn _mm_cmpngt_pd(a: __m128d, b: __m128d) -> __m128d {
    let gt = a.simd_gt(b);
    pd2_bits(gt.select(Simd::splat(0), Simd::splat(u64::MAX)))
}
#[inline(always)] pub unsafe fn _mm_and_pd(a: __m128d, b: __m128d) -> __m128d { pd2_bits(bits_pd2(a) & bits_pd2(b)) }
#[inline(always)] pub unsafe fn _mm_or_pd(a: __m128d, b: __m128d) -> __m128d { pd2_bits(bits_pd2(a) | bits_pd2(b)) }
#[inline(always)] pub unsafe fn _mm_andnot_pd(a: __m128d, b: __m128d) -> __m128d { pd2_bits(!bits_pd2(a) & bits_pd2(b)) }

// ---- BMI2
#[inline(always)] pub unsafe fn _pext_u32(a: u32, mask: u32) -> u32 {
    let mut r = 0u32;
    let mut m = mask;
    let mut k = 0u32;
    while m != 0 {
        let low = m & m.wrapping_neg();
        if a & low != 0 { r |= 1u32 << k; }
        k += 1;
        m &= m.wrapping_sub(1);
    }
    r
}
#[inline(always)] pub unsafe fn _pdep_u64(a: u64, mask: u64) -> u64 {
    let mut r = 0u64;
    let mut m = mask;
    let mut k = 0u32;
    while m != 0 {
        let low = m & m.wrapping_neg();
        if (a >> k) & 1 != 0 { r |= low; }
        k += 1;
        m &= m.wrapping_sub(1);
    }
    r
}
