"""Writes src/main.rs: every function of ../x86_body.rs against core::arch on random inputs."""
import re
body = open('../x86_body.rs').read()
sigs = re.findall(r'pub unsafe fn (_\w+)(<const (\w+): i32>)?\(([^)]*)\) (?:-> ([\w]+) )?\{', body)
imms = {'_mm256_alignr_epi8': [0, 4, 8, 12, 16, 20, 31, 32], '_mm_alignr_epi8': [0, 4, 15, 16, 31, 32], '_mm256_blend_epi32': [0xAA, 0x55, 0x0F, 0x81],
        '_mm256_extract_epi32': [0, 1, 5, 7], '_mm256_extracti128_si256': [0, 1], '_mm256_inserti128_si256': [0, 1],
        '_mm256_permute2x128_si256': [0x20, 0x21, 0x31, 0x02, 0x13, 0x08, 0x80, 0x88],
        '_mm256_permute4x64_epi64': [0x4E, 0x1B, 0xE4], '_mm256_shuffle_epi32': [0x4E, 0xB1, 0x1B], '_mm256_slli_epi32': [0, 1, 13, 31, 32],
        '_mm256_slli_epi64': [0, 32, 63, 64], '_mm256_slli_si256': [0, 4, 8, 15, 16],
        '_mm256_srai_epi32': [0, 1, 31, 32], '_mm256_srli_epi32': [0, 3, 5, 10, 29, 31, 32], '_mm256_srli_epi64': [0, 31, 32, 59, 63, 64],
        '_mm_extract_epi32': [0, 1, 2, 3], '_mm_shuffle_epi32': [0x4E, 0xB1],
        '_mm_shuffle_ps': [0x88, 0x1B], '_mm_slli_epi32': [0, 13, 14, 15, 25, 31, 32], '_mm_slli_si128': [0, 8, 15, 16],
        '_mm_srli_epi32': [0, 3, 7, 10, 17, 18, 19, 32], '_mm_srli_si128': [0, 4, 8, 16],
        '_mm256_extractf128_pd': [0, 1], '_mm256_cmp_pd': [0x1a], '_mm_prefetch': [3]}
skip = {'_mm256_loadu_si256', '_mm256_load_si256', '_mm256_storeu_si256', '_mm256_store_si256', '_mm_loadu_si128', '_mm_storeu_si128',
        '_mm_loadl_epi64', '_mm_storel_epi64', '_mm256_loadu_pd', '_mm256_storeu_pd', '_mm_loadu_pd', '_mm_prefetch', '_mm256_setr_epi8'}
gen = {'__m256i': 'r.m256i()', '__m128i': 'r.m128i()', '__m256d': 'r.m256d()', '__m128d': 'r.m128d()', '__m256': 'r.m256()', '__m128': 'r.m128()',
       'i32': 'r.i32()', 'i16': 'r.i16()', 'i8': 'r.i8()', 'i64': 'r.i64()', 'f64': 'r.f64()', 'u32': 'r.u32()', 'u64': 'r.u64()'}
tests = []
for name, _, cname, args, ret in sigs:
    if name in skip:
        continue
    argt = [a.split(':')[1].strip() for a in args.split(',') if a.strip()]
    if cname and name not in imms:
        raise SystemExit('no imms for ' + name)
    for imm in (imms[name] if cname else [None]):
        g = '::<%d>' % imm if imm is not None else ''
        vals = ', '.join('a%d' % i for i in range(len(argt)))
        lets = ' '.join('let a%d: %s = %s;' % (i, ('shim::'+t) if t.startswith('__') else t, gen[t]) for i, t in enumerate(argt))
        rargs = ', '.join(('transmute(a%d)' % i) if argt[i].startswith('__') else 'a%d' % i for i in range(len(argt)))
        tests.append('    for _ in 0..N { ' + lets + ' let s = unsafe { shim::' + name + g + '(' + vals + ') }; let t = unsafe { ' + name + g + '(' + rargs + ') }; check(&s, &t, "' + name + g + '", &format!("{:?}", (' + vals + (',' if vals else '') + '))); }')
main = open('main_template.rs').read().replace('@TESTS@', '\n'.join(tests)).replace('@NFN@', str(len(sigs)))
open('src/main.rs', 'w').write(main)
print(len(sigs), 'fns', len(tests), 'tests')
