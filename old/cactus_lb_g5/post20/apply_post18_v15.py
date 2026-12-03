#!/usr/bin/env python3
"""apply_post18_v15.py: Correct post19-compatible post18 pass using g1826_rb_c256.py as ref_fsw_seq,
supporting exact Round-A tlfix, k=1..3 watering, pure-star rev_flags, barlag_fix, and safe xcas_u/d."""
import os, re, sys, ast

REPO = '/data/t3/worktrees/the-farmer-was-replaced/t3-523cff11-3569d191424c0bd3'
sys.path.insert(0, os.path.join(REPO, 'old/cactus_lb_g5/post8'))
sys.path.insert(0, os.path.join(REPO, 'old/cactus_lb_g5/post15'))
sys.path.insert(0, '/tmp/sa15')
import retree
from build_step1 import step_pos
import apply_post18 as p18_base

_REF_FSW_SEQ = None

def get_ref_fsw_seq(ref_path='/tmp/sa14/g1826_rb_c256.py'):
    global _REF_FSW_SEQ
    if _REF_FSW_SEQ is None:
        ref_txt = open(ref_path).read()
        _, f_rf, _ = retree.flatten(ref_txt)
        seq = {}
        for i in range(32):
            w = f'w{i}'
            bc = f_rf[w][1]
            rb_ic = next(idx for idx, l in enumerate(bc) if 'while num_items(Items.Cactus)' in l)
            tl_ic = next(idx for idx, l in enumerate(bc[:rb_ic]) if 'tl = get_time()' in l)
            seq[w] = [l.strip() for l in bc[tl_ic:rb_ic] if l.strip() in ('fSW_NE()', 'fsSW_NE()')]
        _REF_FSW_SEQ = seq
    return _REF_FSW_SEQ

SAFE_XCAS_UD = """
def xcas_u(d):
\twhile measure() == None:
\t\tq = 0
\twhile measure(d) == None:
\t\tq = 0
\tif measure() > measure(d):
\t\tswap(d)

def xcas_d(d):
\twhile measure() == None:
\t\tq = 0
\twhile measure(d) == None:
\t\tq = 0
\tif measure() < measure(d):
\t\tswap(d)
"""

def apply_post18(in_path, out_path, rev_flags=None, ref_path='/tmp/sa14/g1826_rb_c256.py',
                 margin_min=12, use_xcas_ud=True, use_fast_own=True,
                 strip_tail_hb0=False, clean_guards=True, verbose=True):
    in_txt = open(in_path).read()
    h_in, f_in, t_in = retree.flatten(in_txt)
    ref_fsw_seq = get_ref_fsw_seq(ref_path)
    if rev_flags is None:
        rev_flags = [0] * 32

    sp_in = {}; dep_in = {}
    def walk_in(w, pos, t_act):
        cur = pos; ct = t_act
        for k, a in f_in[w][0]:
            if k == 'M': cur = step_pos(cur, a); ct += 1
            else: ct += 1; walk_in(a, cur, ct)
        sp_in[w] = cur; dep_in[w] = ct
    walk_in('w0', (0, 0), 0)

    # Scan ALL Round-A plants up to e_i (works with tl before watered L-1/L-2/L-3!)
    plant_act = {}
    for i in range(32):
        w = f'w{i}'
        body = f_in[w][1]
        rb_i = next(idx for idx, l in enumerate(body) if 'while num_items(Items.Cactus)' in l)
        e_i = next(idx for idx, l in enumerate(body[:rb_i]) if l.strip().startswith(('e = tl +', 'wuT = tl +')))
        cur = sp_in[w]; act = dep_in[w]
        for l in body[:e_i]:
            s = l.strip()
            if s.startswith(('if cur ==', 'while True:', 'elif ')):
                break
            m = re.match(r'move\((\w+)\)$', s)
            if m: cur = step_pos(cur, m.group(1)); act += 1
            elif s == 'till()': act += 1
            elif s == 'plant(Entities.Cactus)':
                act += 1; plant_act[cur] = (act, w)
            elif 'use_item(' in s: act += 1
            elif 'swap(' in s: act += 0.5
            elif 'xcasw_s(' in s: act += 2.0

    h_txt = '\n'.join(h_in)
    if 'def faSW_NE():' not in h_txt:
        pat = re.compile(r'^def fsaSW_NE\(\):.*?(?=\ndef |\Z)', re.M | re.S)
        h_txt = pat.sub(p18_base.INLINED_FSA + '\n\n', h_txt, count=1)
        h_txt += '\n' + p18_base.EXTRA_FA
    if use_xcas_ud and 'def xcas_u(' not in h_txt:
        h_txt += '\n' + SAFE_XCAS_UD
    if use_fast_own and 'def hlp(FS, MS, RS,' in h_txt:
        pat_ho = re.compile(r'^def hlp\(.*?(?=\ndef fsS_NE\()', re.M | re.S)
        h_txt = pat_ho.sub(p18_base.FAST_HLP_OWN + '\n\n\n', h_txt, count=1)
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

        e_i = next(idx for idx, l in enumerate(ra) if l.strip().startswith(('e = tl +', 'wuT = tl +')))
        last_plt_i = max(idx for idx, l in enumerate(ra[:e_i]) if l.strip() == 'plant(Entities.Cactus)')
        seq = list(reversed(ref_fsw_seq[w])) if rev_flags[i] else list(ref_fsw_seq[w])
        seq_ok = (sum(1 for l in ra[last_plt_i+1:e_i] if l.strip() == 'fsaSW_NE()') == len(seq))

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
                elif 'swap(' in s: act += 0.5
                elif 'xcasw_s(' in s: act += 2.0

            if s == 'fsaSW_NE()' and idx > last_plt_i:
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
            lp2 = max(idx for idx, l in enumerate(new_ra) if l.strip() == 'plant(Entities.Cactus)')
            guarded = set(); nb = list(new_ra[:lp2+1]); idx = lp2 + 1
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
    if verbose:
        print(f"Built {out_path} ({len(out_txt)} bytes): {stats}", flush=True)
    return out_path

if __name__ == '__main__':
    apply_post18(sys.argv[1], sys.argv[2])
