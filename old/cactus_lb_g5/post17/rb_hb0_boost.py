#!/usr/bin/env python3
"""rb_hb0_boost.py: Zero-downside `if hb == 0:` Round-B prev-harvester acceleration!
- Adds `if hb == 0: wat1 (-0.0950)` to ALL unwatered Round-B worker chunks (zero cost when hb != 0, -61ms when prev-harvester!)
- Adds `if hb == 0: wat2 (-0.1940)` to Fertilized chunks w4 and w13 (zero cost when hb != 0, -62ms extra when prev-harvester!)
- Also supports testing `tl + 0.9676 > hb + X` threshold tuning!
"""
import re, sys
sys.path.insert(0, '/tmp/g7_dev')
import passes_trace as pt

def add_hb0_boost(src, add_wat1_hb0=True, add_fert_wat2_hb0=True, add_uncond_2927=False):
    L = src.splitlines()
    defs, _ = pt.parse_entry_defs(L)
    edits = []

    for ti in range(1, 32):  # skip w0 (no hb)
        w = f'w{ti}'
        if w not in defs: continue
        ow = pt.own_lines_of(L, defs, w)
        rb = next((x for x in ow if 'while num_items(Items.Cactus) <= 0:' in L[x]), None)
        if rb is None: continue
        tl_i = next((x for x in ow if x > rb and L[x].strip() == 'tl = get_time()'), None)
        if tl_i is None: continue
        idx = ow.index(tl_i)
        win_pre = [L[x].strip() for x in ow[max(0, idx - 8):idx + 4]]
        has_w = any('Items.Water' in s for s in win_pre)
        has_f = any('Items.Fertilizer' in s for s in win_pre)

        # Case 1: Unwatered & unfertilized ending with plant(Entities.Cactus) right before tl = get_time()
        # Note: make sure there's no `if measure()` between plant and tl (like w3)!
        if add_wat1_hb0 and not has_w and not has_f:
            if L[tl_i - 1].strip() == 'plant(Entities.Cactus)' and L[tl_i - 2].strip().startswith('move('):
                ind = L[tl_i - 1][:len(L[tl_i - 1]) - len(L[tl_i - 1].lstrip('\t'))]
                # Check if this is the (29,27) chunk if add_uncond_2927
                is_2927 = (L[tl_i + 1].strip() == 'if measure() < measure(West):' and
                           L[tl_i + 3].strip() == 'xcas(South, 0)')
                if add_uncond_2927 and is_2927:
                    edits.append((tl_i - 1, tl_i + 1, [
                        f'{ind}if use_item(Items.Water, 4):',
                        f'{ind}\tplant(Entities.Cactus)',
                        f'{ind}\ttl = get_time() - 0.0950',
                        f'{ind}else:',
                        f'{ind}\tplant(Entities.Cactus)',
                        f'{ind}\ttl = get_time()',
                    ]))
                else:
                    edits.append((tl_i - 1, tl_i + 1, [
                        f'{ind}tw = 0',
                        f'{ind}if hb == 0:',
                        f'{ind}\tif use_item(Items.Water, 4):',
                        f'{ind}\t\ttw = 1',
                        f'{ind}plant(Entities.Cactus)',
                        f'{ind}tl = get_time()',
                        f'{ind}if tw:',
                        f'{ind}\ttl = tl - 0.0950',
                    ]))

        # Case 2: Fertilized chunk with `plant(L-2) / move(...) / plant(L-1) / tl = get_time() / if use_item(Fertilizer):`
        if add_fert_wat2_hb0 and has_f:
            if (L[tl_i - 3].strip() == 'plant(Entities.Cactus)' and
                L[tl_i - 2].strip().startswith('move(') and
                L[tl_i - 1].strip() == 'plant(Entities.Cactus)' and
                L[tl_i + 1].strip() == 'if use_item(Items.Fertilizer):'):
                ind = L[tl_i][:len(L[tl_i]) - len(L[tl_i].lstrip('\t'))]
                mv_line = L[tl_i - 2].strip()
                edits.append((tl_i - 3, tl_i + 3, [
                    f'{ind}tw = 0',
                    f'{ind}if hb == 0:',
                    f'{ind}\ttw = use_item(Items.Water, 4)',
                    f'{ind}plant(Entities.Cactus)',
                    f'{ind}{mv_line}',
                    f'{ind}plant(Entities.Cactus)',
                    f'{ind}tl = get_time()',
                    f'{ind}if use_item(Items.Fertilizer):',
                    f'{ind}\tif tw:',
                    f'{ind}\t\ttl = get_time() - 0.1940',
                    f'{ind}\telse:',
                    f'{ind}\t\ttl = get_time() - 0.0988',
                ]))

    edits.sort(key=lambda e: e[0], reverse=True)
    for s, e, nl in edits:
        L[s:e] = nl
    return '\n'.join(L) + '\n', len(edits)

if __name__ == '__main__':
    in_p = sys.argv[1]
    base = open(in_p).read()
    for suf, kw in [
        ('hb0_a', dict(add_wat1_hb0=True, add_fert_wat2_hb0=False, add_uncond_2927=False)),
        ('hb0_b', dict(add_wat1_hb0=True, add_fert_wat2_hb0=True, add_uncond_2927=False)),
        ('hb0_c', dict(add_wat1_hb0=True, add_fert_wat2_hb0=True, add_uncond_2927=True)),
    ]:
        out_txt, n = add_hb0_boost(base, **kw)
        out_p = f'/tmp/sa12/{suf}.py'
        open(out_p, 'w').write(out_txt)
        print(f'Wrote {out_p} ({n} chunks upgraded)')
