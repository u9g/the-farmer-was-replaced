"""The plain-Rattle helpers that rtgen's rewrites call: Rust's `as` and its wrapping operators,
built only from casts that fit and from library methods with no precondition."""

INTS = ['u8', 'u16', 'u32', 'u64', 'u128', 'usize', 'i8', 'i16', 'i32', 'i64', 'i128', 'isize']
BITS = {'u8': 8, 'u16': 16, 'u32': 32, 'u64': 64, 'u128': 128, 'usize': 64,
        'i8': 8, 'i16': 16, 'i32': 32, 'i64': 64, 'i128': 128, 'isize': 64}
FLOATS = ['f32', 'f64']


def signed(t):
    return t.startswith('i')


def uns(bits):
    return {8: 'u8', 16: 'u16', 32: 'u32', 64: 'u64', 128: 'u128'}[bits]


def sig(bits):
    return {8: 'i8', 16: 'i16', 32: 'i32', 64: 'i64', 128: 'i128'}[bits]


def to_signed_same(expr, u, s):
    """an unsigned value of type u as the signed type s of its width, by its bits"""
    b = BITS[u]
    return '((({e} & {m:#x}) as {s}) | ((({e} >> {h}) as {s}) << {h}))'.format(e=expr, m=(1 << (b - 1)) - 1, s=s, h=b - 1)


def trunc(S, D, x='self'):
    """Rust's `x as D` for x of integer type S, with only casts that fit"""
    if S == D:
        return x
    bs, bd = BITS[S], BITS[D]
    if bd >= bs:
        if signed(S) == signed(D) or (not signed(S) and bd > bs):
            return '(%s as %s)' % (x, D)                       # the value fits
        if signed(S):                                          # sign-extend, then the bits
            if bd > bs:
                x = '(%s as %s)' % (x, sig(bd))
            return '(%s.cast_unsigned() as %s)' % (x, D)       # cast_unsigned gives uN of the same width
        # unsigned to signed of the same width
        return to_signed_same('(%s as %s)' % (x, uns(bd)), uns(bd), D)
    # narrowing: the low bits
    xu = x if not signed(S) else '%s.cast_unsigned()' % x
    ud = '((%s & %#x) as %s)' % (xu, (1 << bd) - 1, uns(bd))
    if signed(D):
        return to_signed_same(ud, uns(bd), D)
    return '(%s as %s)' % (ud, D) if uns(bd) != D else ud


def helpers():
    out = [HEAD]
    for T in INTS:
        for (Tr, m, w, TrA, ma) in [('RtAdd', 'w_add', 'wrapping_add', 'RtAddAssign', 'w_add_assign'),
                                     ('RtSub', 'w_sub', 'wrapping_sub', 'RtSubAssign', 'w_sub_assign'),
                                     ('RtMul', 'w_mul', 'wrapping_mul', 'RtMulAssign', 'w_mul_assign')]:
            out.append('impl {Tr}<{T}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {T}) -> {T} {{ self.{w}(r) }} #[inline(always)] fn w_rev(self, l: {T}) -> {T} {{ l.{w}(self) }} }}'.format(**locals()))
            out.append('impl {Tr}<&{T}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: &{T}) -> {T} {{ self.{w}(*r) }} #[inline(always)] fn w_rev(self, l: &{T}) -> {T} {{ (*l).{w}(self) }} }}'.format(**locals()))
            out.append('impl {Tr}<{T}> for &{T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {T}) -> {T} {{ (*self).{w}(r) }} #[inline(always)] fn w_rev(self, l: {T}) -> {T} {{ l.{w}(*self) }} }}'.format(**locals()))
            out.append('impl {Tr}<&{T}> for &{T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: &{T}) -> {T} {{ (*self).{w}(*r) }} #[inline(always)] fn w_rev(self, l: &{T}) -> {T} {{ (*l).{w}(*self) }} }}'.format(**locals()))
            out.append('impl {TrA}<{T}> for {T} {{ #[inline(always)] fn {ma}(&mut self, r: {T}) {{ *self = (*self).{w}(r); }} }}'.format(**locals()))
            out.append('impl {TrA}<&{T}> for {T} {{ #[inline(always)] fn {ma}(&mut self, r: &{T}) {{ *self = (*self).{w}(*r); }} }}'.format(**locals()))
        for R in INTS:
            amt = trunc(R, 'u32', 'r')
            for (Tr, m, w, TrA, ma) in [('RtShl', 'w_shl', 'wrapping_shl', 'RtShlAssign', 'w_shl_assign'),
                                         ('RtShr', 'w_shr', 'wrapping_shr', 'RtShrAssign', 'w_shr_assign')]:
                out.append('impl {Tr}<{R}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {R}) -> {T} {{ self.{w}({amt}) }} }}'.format(**locals()))
                out.append('impl {Tr}<{R}> for &{T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {R}) -> {T} {{ (*self).{w}({amt}) }} }}'.format(**locals()))
                out.append('impl {TrA}<{R}> for {T} {{ #[inline(always)] fn {ma}(&mut self, r: {R}) {{ *self = (*self).{w}({amt}); }} }}'.format(**locals()))
                amt2 = trunc(R, 'u32', '(*r)')
                out.append('impl {Tr}<&{R}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: &{R}) -> {T} {{ self.{w}({amt2}) }} }}'.format(**locals()))
        out.append('impl RtNeg for {T} {{ type O = {T}; #[inline(always)] fn w_neg(self) -> {T} {{ self.wrapping_neg() }} }}'.format(T=T))
        out.append('impl RtNeg for &{T} {{ type O = {T}; #[inline(always)] fn w_neg(self) -> {T} {{ (*self).wrapping_neg() }} }}'.format(T=T))
        for D in INTS:
            out.append('impl RtAs<{D}> for {T} {{ #[inline(always)] fn rt_as(self) -> {D} {{ {e} }} }}'.format(D=D, T=T, e=trunc(T, D)))
        for D in FLOATS:
            out.append('impl RtAs<{D}> for {T} {{ #[inline(always)] fn rt_as(self) -> {D} {{ self as {D} }} }}'.format(D=D, T=T))
    for T in FLOATS:
        for (Tr, m, Op, om, TrA, ma) in [('RtAdd', 'w_add', 'Add', 'add', 'RtAddAssign', 'w_add_assign'),
                                          ('RtSub', 'w_sub', 'Sub', 'sub', 'RtSubAssign', 'w_sub_assign'),
                                          ('RtMul', 'w_mul', 'Mul', 'mul', 'RtMulAssign', 'w_mul_assign')]:
            op = 'core::ops::%s::%s' % (Op, om)
            out.append('impl {Tr}<{T}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {T}) -> {T} {{ {op}(self, r) }} #[inline(always)] fn w_rev(self, l: {T}) -> {T} {{ {op}(l, self) }} }}'.format(**locals()))
            out.append('impl {Tr}<&{T}> for {T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: &{T}) -> {T} {{ {op}(self, *r) }} #[inline(always)] fn w_rev(self, l: &{T}) -> {T} {{ {op}(*l, self) }} }}'.format(**locals()))
            out.append('impl {Tr}<{T}> for &{T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: {T}) -> {T} {{ {op}(*self, r) }} #[inline(always)] fn w_rev(self, l: {T}) -> {T} {{ {op}(l, *self) }} }}'.format(**locals()))
            out.append('impl {Tr}<&{T}> for &{T} {{ type O = {T}; #[inline(always)] fn {m}(self, r: &{T}) -> {T} {{ {op}(*self, *r) }} #[inline(always)] fn w_rev(self, l: &{T}) -> {T} {{ {op}(*l, *self) }} }}'.format(**locals()))
            out.append('impl {TrA}<{T}> for {T} {{ #[inline(always)] fn {ma}(&mut self, r: {T}) {{ *self = {op}(*self, r); }} }}'.format(**locals()))
            out.append('impl {TrA}<&{T}> for {T} {{ #[inline(always)] fn {ma}(&mut self, r: &{T}) {{ *self = {op}(*self, *r); }} }}'.format(**locals()))
        out.append('impl RtNeg for {T} {{ type O = {T}; #[inline(always)] fn w_neg(self) -> {T} {{ core::ops::Neg::neg(self) }} }}'.format(T=T))
        out.append('impl RtNeg for &{T} {{ type O = {T}; #[inline(always)] fn w_neg(self) -> {T} {{ core::ops::Neg::neg(*self) }} }}'.format(T=T))
        for D in INTS + FLOATS:
            out.append('impl RtAs<{D}> for {T} {{ #[inline(always)] fn rt_as(self) -> {D} {{ core::num::casts::FloatCast::<{D}>::cast(self) }} }}'.format(D=D, T=T))
    for D in INTS:
        out.append('impl RtAs<{D}> for bool {{ #[inline(always)] fn rt_as(self) -> {D} {{ self as {D} }} }}'.format(D=D))
        out.append('impl RtAs<{D}> for char {{ #[inline(always)] fn rt_as(self) -> {D} {{ {e} }} }}'.format(D=D, e=trunc('u32', D, '(self as u32)')))
    # the library types that the sim adds and subtracts
    for (Tr, m, Op, om, L, R, O) in [
            ('RtAdd', 'w_add', 'Add', 'add', 'String', '&str', 'String'),
            ('RtAdd', 'w_add', 'Add', 'add', 'String', '&String', 'String'),
            ('RtAdd', 'w_add', 'Add', 'add', 'std::time::Duration', 'std::time::Duration', 'std::time::Duration'),
            ('RtSub', 'w_sub', 'Sub', 'sub', 'std::time::Duration', 'std::time::Duration', 'std::time::Duration'),
            ('RtMul', 'w_mul', 'Mul', 'mul', 'std::time::Duration', 'u32', 'std::time::Duration'),
            ('RtAdd', 'w_add', 'Add', 'add', 'std::time::Instant', 'std::time::Duration', 'std::time::Instant'),
            ('RtSub', 'w_sub', 'Sub', 'sub', 'std::time::Instant', 'std::time::Duration', 'std::time::Instant'),
            ('RtSub', 'w_sub', 'Sub', 'sub', 'std::time::Instant', 'std::time::Instant', 'std::time::Duration'),
            ('RtAdd', 'w_add', 'Add', 'add', 'std::time::SystemTime', 'std::time::Duration', 'std::time::SystemTime'),
            ('RtSub', 'w_sub', 'Sub', 'sub', 'std::time::SystemTime', 'std::time::Duration', 'std::time::SystemTime')]:
        rv = '' if L == 'String' else ' #[inline(always)] fn w_rev(self, l: {R}) -> {O} {{ unreachable!() }}'.format(R=R, O=O)
        rv = ' #[inline(always)] fn w_rev(self, _l: {R}) -> {O} {{ unreachable!() }}'.format(R=R, O=O)
        if R == '&String':
            body = 'self + r.as_str()'
        else:
            body = 'core::ops::{Op}::{om}(self, r)'.format(Op=Op, om=om)
        out.append('impl {Tr}<{R}> for {L} {{ type O = {O}; #[inline(always)] fn {m}(self, r: {R}) -> {O} {{ {body} }}{rv} }}'.format(**locals()))
        if O == L:
            out.append('impl {Tr}Assign<{R}> for {L} {{ #[inline(always)] fn {m}_assign(&mut self, r: {R}) {{ core::ops::{Op}Assign::{om}_assign(self, r{deref}) }} }}'.format(Tr=Tr, R=R, L=L, m=m, Op=Op, om=om, deref='.as_str()' if R == '&String' else ''))
    out.append(TAIL)
    return '\n'.join(out) + '\n'


HEAD = '''
// ---- Rattle port helpers: Rust's operators and `as`, for plain Rattle (generated by rt_helpers.py) ----
// Integers wrap, as the sim's `overflow-checks = false` profile has them, and a shift takes its amount
// modulo the width. Floats use the library's `Add for f64` and so on, which go through MaybeNan, so a
// NaN is a value and not a fault. `as` between integers keeps the low bits (built from casts that
// fit), from a float it saturates and maps NaN to 0 (FloatCast), and to a float it rounds.
pub trait RtAdd<R> { type O; fn w_add(self, r: R) -> Self::O; fn w_rev(self, l: R) -> Self::O; }
pub trait RtSub<R> { type O; fn w_sub(self, r: R) -> Self::O; fn w_rev(self, l: R) -> Self::O; }
pub trait RtMul<R> { type O; fn w_mul(self, r: R) -> Self::O; fn w_rev(self, l: R) -> Self::O; }
pub trait RtShl<R> { type O; fn w_shl(self, r: R) -> Self::O; }
pub trait RtShr<R> { type O; fn w_shr(self, r: R) -> Self::O; }
pub trait RtNeg { type O; fn w_neg(self) -> Self::O; }
pub trait RtAddAssign<R> { fn w_add_assign(&mut self, r: R); }
pub trait RtSubAssign<R> { fn w_sub_assign(&mut self, r: R); }
pub trait RtMulAssign<R> { fn w_mul_assign(&mut self, r: R); }
pub trait RtShlAssign<R> { fn w_shl_assign(&mut self, r: R); }
pub trait RtShrAssign<R> { fn w_shr_assign(&mut self, r: R); }
pub trait RtAs<T> { fn rt_as(self) -> T; }
'''

TAIL = '''
impl<T> RtAs<usize> for *const T { #[inline(always)] fn rt_as(self) -> usize { self as usize } }
impl<T> RtAs<usize> for *mut T { #[inline(always)] fn rt_as(self) -> usize { self as usize } }
impl<T> RtAs<u64> for *const T { #[inline(always)] fn rt_as(self) -> u64 { self as usize as u64 } }
impl<T> RtAs<u64> for *mut T { #[inline(always)] fn rt_as(self) -> u64 { self as usize as u64 } }
impl<T> RtAs<isize> for *const T { #[inline(always)] fn rt_as(self) -> isize { (self as usize).cast_signed() } }
impl<T> RtAs<isize> for *mut T { #[inline(always)] fn rt_as(self) -> isize { (self as usize).cast_signed() } }
/// A fieldless enum's `as`: its discriminant, which fits (rtgen lists the crate's such enums).
macro_rules! rt_as_enum {
    ($E:ty) => {
        impl crate::RtAs<u8> for $E { #[inline(always)] fn rt_as(self) -> u8 { self as u8 } }
        impl crate::RtAs<u16> for $E { #[inline(always)] fn rt_as(self) -> u16 { self as u16 } }
        impl crate::RtAs<u32> for $E { #[inline(always)] fn rt_as(self) -> u32 { self as u32 } }
        impl crate::RtAs<u64> for $E { #[inline(always)] fn rt_as(self) -> u64 { self as u64 } }
        impl crate::RtAs<usize> for $E { #[inline(always)] fn rt_as(self) -> usize { self as usize } }
        impl crate::RtAs<i32> for $E { #[inline(always)] fn rt_as(self) -> i32 { self as i32 } }
        impl crate::RtAs<i64> for $E { #[inline(always)] fn rt_as(self) -> i64 { self as i64 } }
    };
}
'''

if __name__ == '__main__':
    import sys
    sys.stdout.write(helpers())
