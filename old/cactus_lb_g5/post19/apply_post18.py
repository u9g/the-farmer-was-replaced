#!/usr/bin/env python3
"""Apply post18's 5 orthogonal VM/non-None/own-hlp passes cleanly onto any SA14 candG_18_26 entry."""
import os, re, sys, ast

REPO = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3'
sys.path.insert(0, os.path.join(REPO, 'old/cactus_lb_g5/post8'))
sys.path.insert(0, os.path.join(REPO, 'old/cactus_lb_g5/post15'))
import retree
from build_step1 import step_pos

INLINED_FSA = """def fsaSW_NE():
\twhile True:
\t\tv = measure()
\t\ts = measure(South)
\t\tw = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif v == None or not (s != None != w and a != None != b):
\t\t\tcontinue
\t\tif not s <= v >= w:
\t\t\tif not a < v > b:
\t\t\t\twhile not s <= v >= w:
\t\t\t\t\tif w > s:
\t\t\t\t\t\tswap(West)
\t\t\t\t\telse:
\t\t\t\t\t\tswap(South)
\t\t\t\t\tv = measure()
\t\t\t\t\ts = measure(South)
\t\t\t\t\tw = measure(West)
\t\t\t\ta = measure(North)
\t\t\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)
\t\tbreak
\twhile True:
\t\tv = measure()
\t\ta = measure(South)
\t\tb = measure(West)
\t\twhile not a <= v >= b:
\t\t\tif b > a:
\t\t\t\tswap(West)
\t\t\telse:
\t\t\t\tswap(South)
\t\t\tv = measure()
\t\t\ta = measure(South)
\t\t\tb = measure(West)
\t\ta = measure(North)
\t\tb = measure(East)
\t\tif a >= v <= b:
\t\t\treturn
\t\tif b < a:
\t\t\tswap(East)
\t\telse:
\t\t\tswap(North)"""

EXTRA_FA = """
def faSW_NE():
\tv = measure()
\twhile v == None:
\t\tv = measure()
\ts = measure(South)
\twhile s == None:
\t\ts = measure(South)
\tw = measure(West)
\twhile w == None:
\t\tw = measure(West)
\ta = measure(North)
\twhile a == None:
\t\ta = measure(North)
\tb = measure(East)
\twhile b == None:
\t\tb = measure(East)
\tif not s <= v >= w:
\t\tif not a < v > b:
\t\t\tif w > s:
\t\t\t\tswap(West)
\t\t\t\tq = w
\t\t\t\tw = v
\t\t\t\tv = q
\t\t\telse:
\t\t\t\tswap(South)
\t\t\t\tq = s
\t\t\t\ts = v
\t\t\t\tv = q
\twhile not a >= v <= b:
\t\tif b < a:
\t\t\tswap(East)
\t\t\tq = b
\t\t\tb = v
\t\t\tv = q
\t\telse:
\t\t\tswap(North)
\t\t\tq = a
\t\t\ta = v
\t\t\tv = q
\t\tif not s <= v >= w:
\t\t\tif w > s:
\t\t\t\tswap(West)
\t\t\t\tq = w
\t\t\t\tw = v
\t\t\t\tv = q
\t\t\telse:
\t\t\t\tswap(South)
\t\t\t\tq = s
\t\t\t\ts = v
\t\t\t\tv = q
"""

EXTRA_XCAS_UD = """
def xcas_u(d):
\tv = measure()
\twhile v == None:
\t\tv = measure()
\tw = measure(d)
\twhile w == None:
\t\tw = measure(d)
\tif v > w:
\t\tswap(d)

def xcas_d(d):
\tv = measure()
\twhile v == None:
\t\tv = measure()
\tw = measure(d)
\twhile w == None:
\t\tw = measure(d)
\tif v < w:
\t\tswap(d)
"""

FAST_HLP_OWN = """SP = (0, 0, 0, 2, 3, 4, 4, 5, 6, 7, 7, 8, 9, 10, 10, 11, 12, 13, 13, 14, 15, 16, 16, 17, 18, 19, 20, 20, 21, 22)


def hlp(FS, d1, d2, j, lo, e):
\twhile j < lo:
\t\tmove(d1)
\t\tmove(d2)
\t\tj += 1
\twhile j < e:
\t\tFS[j]()
\t\tmove(d1)
\t\tmove(d2)
\t\tj += 1
\tFS[e]()


def own(FS, d1, d2, j, e, DL):
\tDL -= 0.09
\twhile j < e:
\t\tr = e - j
\t\tif r >= 2 and get_time() + 0.09 * r > DL:
\t\t\ta = SP[r + 1]
\t\t\th = spawn_drone(hlp, FS, d1, d2, j, j + a, e)
\t\t\tif h:
\t\t\t\te = j + a - 1
\t\tFS[j]()
\t\tmove(d1)
\t\tmove(d2)
\t\tj += 1
\tFS[e]()"""

def apply_post18(in_path, out_path, ref_path='/tmp/sa14/g1826_rb_c256.py',
                 margin_min=12, use_xcas_ud=True, use_fast_own=True,
                 clean_guards=True, strip_tail_hb0=True):
    in_txt = open(in_path).read()
    ref_txt = open(ref_path).read()
    h_in, f_in, t_in = retree.flatten(in_txt)
    h_rf, f_rf, t_rf = retree.flatten(ref_txt)

    ref_fsw_seq = {}
    for i in range(32):
        w = f'w{i}'
        bc = f_rf[w][1]
        rb_ic = next(idx for idx, l in enumerate(bc) if 'while num_items(Items.Cactus)' in l)
        tl_ic = next(idx for idx, l in enumerate(bc[:rb_ic]) if 'tl = get_time()' in l)
        ref_fsw_seq[w] = [l.strip() for l in bc[tl_ic:rb_ic] if l.strip() in ('fSW_NE()', 'fsSW_NE()')]

    sp_in = {}; dep_in = {}
    def walk_in(w, pos, t_act):
        cur = pos; ct = t_act
        for k, a in f_in[w][0]:
            if k == 'M': cur = step_pos(cur, a); ct += 1
            else: ct += 1; walk_in(a, cur, ct)
        sp_in[w] = cur; dep_in[w] = ct
    walk_in('w0', (0, 0), 0)

    plant_act = {}
    for i in range(32):
        w = f'w{i}'
        body = f_in[w][1]
        tl_i = next(idx for idx, l in enumerate(body) if l.strip().startswith('tl = get_time()'))
        cur = sp_in[w]; act = dep_in[w]
        for l in body[:tl_i]:
            s = l.strip()
            m = re.match(r'move\((\w+)\)$', s)
            if m: cur = step_pos(cur, m.group(1)); act += 1
            elif s == 'till()': act += 1
            elif s == 'plant(Entities.Cactus)':
                act += 1; plant_act[cur] = (act, w)
            elif 'use_item(' in s: act += 1
            elif 'swap(' in s: act += 0.5
            elif 'xcasw_s(' in s: act += 2.0

    h_txt = '\n'.join(h_in)
    pat = re.compile(r'^def fsaSW_NE\(\):.*?(?=\ndef |\Z)', re.M | re.S)
    h_txt = pat.sub(INLINED_FSA + '\n\n', h_txt, count=1)
    if 'def faSW_NE():' not in h_txt:
        h_txt += '\n' + EXTRA_FA
    if use_xcas_ud and 'def xcas_u(' not in h_txt:
        h_txt += '\n' + EXTRA_XCAS_UD
    if use_fast_own:
        pat_ho = re.compile(r'^def hlp\(.*?(?=\ndef fsS_NE\()', re.M | re.S)
        h_txt = pat_ho.sub(FAST_HLP_OWN + '\n\n\n', h_txt, count=1)
        h_txt = re.sub(r'(\t+)pass\b', r'\1q = 0', h_txt)
    head = h_txt.split('\n')

    funcs = {}
    stats = dict(f=0, fa=0, fs=0, xc=0, cg=0, hb0=0)

    for i in range(32):
        w = f'w{i}'
        lops, body = list(f_in[w][0]), list(f_in[w][1])
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        ra = list(body[:rb_i])
        rb = list(body[rb_i:])

        tl_i = next(idx for idx, l in enumerate(ra) if l.strip().startswith('tl = get_time()'))
        e_i = next(idx for idx, l in enumerate(ra) if l.strip().startswith(('e = tl +', 'wuT = tl +')))
        seq = ref_fsw_seq[w]
        seq_ok = (sum(1 for l in ra[tl_i+1:e_i] if l.strip() == 'fsaSW_NE()') == len(seq))

        cur = sp_in[w]; act = dep_in[w]
        new_ra = []; branched = False; seq_k = 0
        for idx, l in enumerate(ra):
            s = l.strip(); ind = l[:len(l) - len(l.lstrip('\t'))]
            if idx >= e_i:
                new_ra.append(ind + 'q = 0' if (use_fast_own and s == 'pass') else l)
                continue
            if s.startswith(('if cur ==', 'while True:', 'elif ')):
                branched = True
            if not branched:
                m = re.match(r'move\((\w+)\)$', s)
                if m: cur = step_pos(cur, m.group(1)); act += 1
                elif s == 'till()': act += 1
                elif s == 'plant(Entities.Cactus)': act += 1
                elif 'use_item(' in s: act += 1

            if s == 'fsaSW_NE()' and idx > tl_i:
                is_priv = (seq_ok and seq_k < len(seq) and seq[seq_k] == 'fSW_NE()')
                seq_k += 1
                if branched:
                    safe = True
                else:
                    stars = [cur, step_pos(cur,'North'), step_pos(cur,'South'), step_pos(cur,'East'), step_pos(cur,'West')]
                    safe = all(pw == w or act - pa >= margin_min for c in stars for pa, pw in [plant_act.get(c, (0, w))])
                if is_priv:
                    if safe: new_ra.append(ind + 'fSW_NE()'); stats['f'] += 1
                    else: new_ra.append(ind + 'faSW_NE()'); stats['fa'] += 1
                else:
                    if safe: new_ra.append(ind + 'fsSW_NE()'); stats['fs'] += 1
                    else: new_ra.append(l)
                continue

            if use_xcas_ud and s.startswith('xcas_s('):
                m_x = re.match(r'xcas_s\((\w+),\s*([01])\)', s)
                if m_x:
                    dd, up = m_x.group(1), m_x.group(2)
                    new_ra.append(ind + (f'xcas_u({dd})' if up == '1' else f'xcas_d({dd})'))
                    stats['xc'] += 1
                    continue

            if use_fast_own and s == 'pass':
                new_ra.append(ind + 'q = 0'); continue
            new_ra.append(l)

        if clean_guards:
            tl2 = next(idx for idx, l in enumerate(new_ra) if l.strip().startswith('tl = get_time()'))
            guarded = set(); nb = list(new_ra[:tl2+1]); idx = tl2 + 1
            while idx < len(new_ra):
                l = new_ra[idx]; s = l.strip(); ind_n = len(l) - len(l.lstrip('\t'))
                m = re.match(r'^while (\w+) == None:$', s)
                if m:
                    var = m.group(1)
                    if ind_n == 1:
                        guarded.add(var); nb.append(l); idx += 1
                    elif ind_n >= 2 and var in guarded:
                        stats['cg'] += 1; idx += 2
                    else:
                        nb.append(l); idx += 1
                else:
                    nb.append(l); idx += 1
            new_ra = nb

        if use_fast_own:
            new_rb = []; d1 = d2 = None; idx = 0
            while idx < len(rb):
                l = rb[idx]; s = l.strip()
                if s.startswith('TMS = '):
                    m = re.search(r'\((\w+),\s*(\w+)\)', s)
                    d1, d2 = m.group(1), m.group(2); idx += 1; continue
                if s.startswith('TRS = '):
                    idx += 1; continue
                if 'spawn_drone(hlp, TFS, TMS, TRS,' in l:
                    l = l.replace('spawn_drone(hlp, TFS, TMS, TRS,', f'spawn_drone(hlp, TFS, {d1}, {d2},')
                if 'own(TFS, TMS, TRS,' in l:
                    l = l.replace('own(TFS, TMS, TRS,', f'own(TFS, {d1}, {d2},')
                s2 = l.strip()
                if s2.startswith('h = get_time() + ') and idx + 1 < len(rb) and rb[idx + 1].strip() == 'if h:':
                    ind = l[:len(l) - len(l.lstrip('\t'))]
                    new_rb.append(f'{ind}if {s2[4:]}:'); idx += 2; continue
                if s2 == 'pass':
                    ind = l[:len(l) - len(l.lstrip('\t'))]
                    l = ind + 'q = 0'
                new_rb.append(l); idx += 1
            rb = new_rb

        is_rb_own = any('own(' in l for l in rb)
        if strip_tail_hb0 and not is_rb_own and any('if hb == 0:' in l for l in rb):
            rb = [l.replace('if hb == 0:', 'if get_time() > 5.92:') for l in rb]
            stats['hb0'] += 1

        funcs[w] = (lops, new_ra + rb)

    nl = {w: funcs[w][0] for w in funcs}
    out_txt = retree.build(head, funcs, t_in, nl)
    open(out_path, 'w').write(out_txt)
    nn = sum(1 for _ in ast.walk(ast.parse(out_txt)))
    print(f"Built {out_path} ({len(out_txt)} bytes, py_nodes={nn}): {stats}", flush=True)
    return out_path

if __name__ == '__main__':
    apply_post18(sys.argv[1], sys.argv[2])
