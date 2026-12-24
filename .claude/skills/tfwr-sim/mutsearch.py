#!/usr/bin/env python3
"""Mutation search over a TFWR script: perturb every numeric literal, flip comparisons, delete
simple statements / if-blocks in a line range, and screen every mutant with tfwr_sim (paired by
seed against the untouched script).

  mutsearch.py gen  BASE.py OUT.jsonl --lines A-B[,C-D...] [--kinds num,cmp,del,ifdel,iftf]
  mutsearch.py run  BASE.py OUT.jsonl RESULTS.tsv [--sim "<sim command prefix>"] --args "<sim args>"
                    [--batch 16] [--work DIR] [--only-ids file]
  mutsearch.py top  RESULTS.tsv [N] [--decided]
With `--stop-early[=min=S,...]` in --args (see tfwr_sim --help) every mutant stops on its own once
it is credibly worse, credibly not S seconds better, credibly better, or identical to the base on
the first round's seeds; the base runs only the seeds some mutant of the batch still needs. Each
row then also gets the seeds that mutant used (n column) and `dec=<decision>` as its last column
(better, worse, futile, same, undecided, failed, basefailed), and `top` shows them; `top --decided`
leaves out mutants stopped as worse/futile/same.
With STOCK_PRICE='item=seconds,...' in the environment of `run` (see tfwr_sim's SKILL.md) the TSV
also gets the stock-adjusted delta, its se and the end-stock differences, and `top` ranks by it.
  mutsearch.py emit BASE.py OUT.jsonl ID[,ID...] DEST.py      (apply mutants -> one file)

A mutant is one text edit: {"id", "kind", "line", "desc", "l0", "l1", "new": [lines]} replacing
source lines l0..l1 (1-based, inclusive).
"""
import ast, io, json, os, re, subprocess, sys, tokenize, shutil


def parse_ranges(s):
    out = []
    for part in s.split(','):
        a, b = part.split('-')
        out.append((int(a), int(b)))
    return out


def in_ranges(ln, ranges):
    return any(a <= ln <= b for a, b in ranges)


def num_variants(tok):
    t = tok
    try:
        if re.fullmatch(r'\d+', t):
            n = int(t)
            vs = {n - 1, n + 1}
            if n >= 4:
                vs |= {int(round(n * 0.8)), int(round(n * 1.25))}
            if n >= 20:
                vs |= {int(round(n * 0.5)), int(round(n * 1.6))}
            vs.discard(n)
            return [str(v) if v >= 0 else '(%d)' % v for v in sorted(vs)]
        f = float(t)
        vs = {f * 0.8, f * 1.25, f * 0.6, f * 1.6}
        if abs(f) < 2:
            vs |= {f - 0.05, f + 0.05}
        vs.discard(f)
        out = []
        for v in sorted(vs):
            s = ('%.4f' % v).rstrip('0')
            if s.endswith('.'):
                s += '0'
            out.append(s if v >= 0 else '(%s)' % s)
        return out
    except ValueError:
        return []


def num_variants_wide(tok):
    """the bigger steps num_variants leaves out: +-2, +-3, x0.25 .. x4"""
    near = set(num_variants(tok))
    try:
        if re.fullmatch(r'\d+', tok):
            n = int(tok)
            vs = {n - 3, n - 2, n + 2, n + 3, int(round(n * 0.25)), int(round(n * 0.5)), n * 2, n * 4}
            vs = {v for v in vs if v >= 0 and v != n}
            return [str(v) for v in sorted(vs) if str(v) not in near]
        f = float(tok)
        out = []
        for v in sorted({f * 0.25, f * 0.4, f * 2.5, f * 4.0}):
            t = ('%.4f' % v).rstrip('0')
            if t.endswith('.'):
                t += '0'
            if t not in near and v != f:
                out.append(t)
        return out
    except ValueError:
        return []


CMP_FLIP = {'<': '<=', '<=': '<', '>': '>=', '>=': '>'}


def gen(base, out, ranges, kinds):
    src = open(base, encoding='utf-8').read()
    lines = src.split('\n')
    muts = []

    def add(kind, line, desc, l0, l1, new):
        muts.append({'id': len(muts), 'kind': kind, 'line': line, 'desc': desc, 'l0': l0, 'l1': l1, 'new': new})

    if 'num' in kinds or 'cmp' in kinds or 'numw' in kinds:
        toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
        for i, tk in enumerate(toks):
            (r, c0), (r1, c1) = tk.start, tk.end
            if r != r1 or not in_ranges(r, ranges):
                continue
            text = lines[r - 1]
            if tk.type == tokenize.NUMBER and 'numw' in kinds:
                for v in num_variants_wide(tk.string):
                    add('numw', r, '%s -> %s @col%d' % (tk.string, v, c0), r, r, [text[:c0] + v + text[c1:]])
            if tk.type == tokenize.NUMBER and 'num' in kinds:
                # a unary minus in front: perturb the magnitude only
                for v in num_variants(tk.string):
                    add('num', r, '%s -> %s @col%d' % (tk.string, v, c0), r, r, [text[:c0] + v + text[c1:]])
            elif tk.type == tokenize.OP and tk.string in CMP_FLIP and 'cmp' in kinds:
                v = CMP_FLIP[tk.string]
                add('cmp', r, '%s -> %s @col%d' % (tk.string, v, c0), r, r, [text[:c0] + v + text[c1:]])
    if kinds & {'del', 'ifdel', 'iftf'}:
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if not hasattr(node, 'lineno') or not in_ranges(node.lineno, ranges):
                continue
            l0, l1 = node.lineno, node.end_lineno
            indent = re.match(r'[ \t]*', lines[l0 - 1]).group(0)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and 'del' in kinds:
                add('del', l0, 'del ' + lines[l0 - 1].strip()[:60], l0, l1, [indent + 'pass'])
            elif isinstance(node, (ast.AugAssign,)) and 'del' in kinds:
                add('del', l0, 'del ' + lines[l0 - 1].strip()[:60], l0, l1, [indent + 'pass'])
            elif isinstance(node, ast.If):
                # skip elif arms (their `if` token is spelled elif): handled via the parent's orelse
                head = lines[l0 - 1].strip()
                if not head.startswith('if '):
                    continue
                if not node.orelse and 'ifdel' in kinds:
                    add('ifdel', l0, 'drop ' + head[:60], l0, l1, [indent + 'pass'])
                if 'iftf' in kinds:
                    t0 = node.test
                    if t0.lineno == t0.end_lineno == l0:
                        text = lines[l0 - 1]
                        for v in ('True', 'False'):
                            if v == 'False' and not node.orelse:
                                continue  # same as ifdel
                            add('iftf', l0, 'cond -> %s: %s' % (v, head[:50]), l0, l0,
                                [text[:t0.col_offset] + v + text[t0.end_col_offset:]])
            elif isinstance(node, ast.While) and 'ifdel' in kinds:
                head = lines[l0 - 1].strip()
                if not node.orelse:
                    add('whdel', l0, 'drop ' + head[:60], l0, l1, [indent + 'pass'])
    if kinds & {'swap', 'dup'}:
        tree = ast.parse(src)
        simple = (ast.Expr, ast.Assign, ast.AugAssign)
        for node in ast.walk(tree):
            body_lists = []
            for fld in ('body', 'orelse'):
                b = getattr(node, fld, None)
                if isinstance(b, list):
                    body_lists.append(b)
            for b in body_lists:
                for i, st in enumerate(b):
                    if not isinstance(st, ast.stmt) or not in_ranges(st.lineno, ranges):
                        continue
                    one = isinstance(st, simple) and st.lineno == st.end_lineno
                    if one and 'dup' in kinds and isinstance(st, ast.Expr) and isinstance(st.value, ast.Call):
                        t = lines[st.lineno - 1]
                        add('dup', st.lineno, 'dup ' + t.strip()[:60], st.lineno, st.lineno, [t, t])
                    if one and 'swap' in kinds and i + 1 < len(b):
                        nx = b[i + 1]
                        if isinstance(nx, simple) and nx.lineno == nx.end_lineno == st.lineno + 1:
                            t0, t1 = lines[st.lineno - 1], lines[nx.lineno - 1]
                            if t0.strip() != t1.strip():
                                add('swap', st.lineno, 'swap %s <> %s' % (t0.strip()[:30], t1.strip()[:30]), st.lineno, nx.lineno, [t1, t0])
    if 'tuple' in kinds:
        # swap adjacent single-line entries of a multi-line tuple/list literal (e.g. UNLOCK_PLAN)
        for r in range(1, len(lines)):
            if in_ranges(r, ranges) and in_ranges(r + 1, ranges):
                t0, t1 = lines[r - 1], lines[r]
                if t0.strip().startswith('(') and t0.rstrip().endswith('),') and t1.strip().startswith('(') and t1.rstrip().endswith('),') and t0 != t1:
                    add('tswap', r, 'swap %s <> %s' % (t0.strip(), t1.strip()), r, r + 1, [t1, t0])
                    if in_ranges(r + 2, ranges):
                        t2 = lines[r + 1]
                        if t2.strip().startswith('(') and t2.rstrip().endswith('),'):
                            add('tmove', r, 'move %s down 2' % t0.strip(), r, r + 2, [t1, t2, t0])
                            add('tmove', r, 'move %s up 2' % t2.strip(), r, r + 2, [t2, t0, t1])
    if 'tfar' in kinds or 'tdel' in kinds:
        # runs of consecutive single-line tuple entries: move one entry up to 8 places, or delete it
        def is_ent(t):
            return t.strip().startswith('(') and t.rstrip().endswith('),')
        r = 1
        while r <= len(lines):
            if in_ranges(r, ranges) and is_ent(lines[r - 1]):
                e = r
                while e + 1 <= len(lines) and in_ranges(e + 1, ranges) and is_ent(lines[e]):
                    e += 1
                ent = lines[r - 1:e]
                for i in range(len(ent)):
                    if 'tdel' in kinds:
                        add('tdel', r + i, 'drop %s' % ent[i].strip(), r, e, ent[:i] + ent[i + 1:])
                    if 'tfar' in kinds:
                        for j in range(max(0, i - 8), min(len(ent), i + 9)):
                            if abs(j - i) < 3:
                                continue
                            rest = ent[:i] + ent[i + 1:]
                            add('tfar', r + i, 'move %s %+d' % (ent[i].strip(), j - i), r, e, rest[:j] + [ent[i]] + rest[j:])
                r = e + 1
            else:
                r += 1
    with open(out, 'w') as f:
        for m in muts:
            f.write(json.dumps(m) + '\n')
    by = {}
    for m in muts:
        by[m['kind']] = by.get(m['kind'], 0) + 1
    print('%d mutants' % len(muts), by)


def apply(lines, muts):
    out = list(lines)
    # apply bottom-up so line numbers stay valid; mutants must not overlap
    for m in sorted(muts, key=lambda m: -m['l0']):
        out[m['l0'] - 1:m['l1']] = m['new']
    return out


def load(path):
    return [json.loads(l) for l in open(path)]


PAIR_RE = re.compile(r'^\s*([+-]\d+\.\d+)s ± (\d+\.\d+)s\s+\(faster on (\d+) of (\d+) seeds.*\)\s+(\S+)\s*$')
SCORE_RE = re.compile(r'^\S+\s+score \S+ \((\d+\.\d+)s\) = mean of (\d+) runs.*\s(\S+)\s*$')
FAIL_RE = re.compile(r'FAILED')
# with STOCK_PRICE set the sim adds a line under each paired line (see tfwr_sim.rs)
ADJ_RE = re.compile(r'^\s*stock-adjusted ([+-]\d+\.\d+)s ± (\d+\.\d+)s\s+\(end stock vs base: (.*)\)\s*$')
# with --stop-early the sim adds a decision line under each paired line, and a summary of runs used
DEC_RE = re.compile(r'^\s*stop-early: (\w+) after (\d+) of (\d+) seeds')
RUNS_RE = re.compile(r'^\s*stop-early: (\d+) runs of the (\d+) a fixed')


def run(base, mutfile, results, sim, args, batch, work, only):
    src_lines = open(base, encoding='utf-8').read().split('\n')
    muts = load(mutfile)
    done = set()
    if os.path.exists(results):
        for l in open(results):
            p = l.split('\t')
            if p and p[0].isdigit():
                done.add(int(p[0]))
    todo = [m for m in muts if m['id'] not in done and (only is None or m['id'] in only)]
    os.makedirs(work, exist_ok=True)
    basecopy = os.path.join(work, 'base0.py')
    open(basecopy, 'w', encoding='utf-8').write('\n'.join(src_lines))
    env = dict(os.environ, TFWR_RUN_CACHE='0')
    early = '--stop-early' in args
    used = [0, 0]  # sim runs started, mutants scored

    def sim_run(chunk):
        """-> {id: (d, se, fa, n)} for scored mutants, or None when the sim process itself died
        (one mutant can take the whole process down: OOM kill, stack overflow, abort)"""
        paths = {}
        for m in chunk:
            p = os.path.join(work, 'm%06d.py' % m['id'])
            open(p, 'w', encoding='utf-8').write('\n'.join(apply(src_lines, [m])))
            paths[p] = m
        cmd = '%s %s %s %s' % (sim, basecopy, ' '.join(paths), args)
        pr = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env)
        got = {}
        nruns = {}
        dec = {}
        last = None
        runs = None
        for line in (pr.stdout + '\n' + pr.stderr).split('\n'):
            mm = PAIR_RE.match(line)
            if mm:
                last = mm.group(5)
                got[last] = (float(mm.group(1)), float(mm.group(2)), int(mm.group(3)), int(mm.group(4)), None)
            ma = ADJ_RE.match(line)
            if ma and last in got:
                got[last] = got[last][:4] + ((float(ma.group(1)), float(ma.group(2)), ma.group(3)),)
            if line.endswith(': fewer than 2 seeds in common'):
                last = None  # its decision line (failed early) belongs to no paired line
            md = DEC_RE.match(line)
            if md and last in got:
                dec[last] = (md.group(1), int(md.group(2)))
            mr = RUNS_RE.match(line)
            if mr:
                runs = int(mr.group(1))
            ms = SCORE_RE.match(line)
            if ms:
                nruns[ms.group(3)] = (float(ms.group(1)), int(ms.group(2)))
        for p in paths:
            os.remove(p)
        if basecopy not in nruns:
            return None
        base_n = nruns[basecopy][1]
        used[0] += runs if runs is not None else sum(n for _, n in nruns.values())
        if early:
            # each mutant ran its own prefix of the seeds; a FAILED one has no score line
            out = {m['id']: got[p] + (dec[p][0],) for p, m in paths.items() if p in got and p in nruns and p in dec and nruns[p][1] == got[p][3]}
        else:
            out = {m['id']: got[p] + (None,) for p, m in paths.items() if p in got and p in nruns and nruns[p][1] == base_n}
        used[1] += len(out)
        return out

    def solve(chunk):
        r = sim_run(chunk)
        if r is not None:
            return r
        if len(chunk) == 1:
            return {}
        h = len(chunk) // 2
        out = solve(chunk[:h])
        out.update(solve(chunk[h:]))
        return out

    with open(results, 'a') as rf:
        for b in range(0, len(todo), batch):
            chunk = todo[b:b + batch]
            got = solve(chunk)
            for m in chunk:
                if m['id'] in got:
                    d, se, fa, n, adj, verdict = got[m['id']]
                    extra = '\t%.4f\t%.4f\t%s' % adj if adj else ''
                    if verdict:
                        extra += '\tdec=' + verdict
                    rf.write('%d\t%s\t%d\t%.4f\t%.4f\t%d\t%d\t%s%s\n' % (m['id'], m['kind'], m['line'], d, se, fa, n, m['desc'], extra))
                else:
                    rf.write('%d\t%s\t%d\tFAIL\t-\t0\t0\t%s\n' % (m['id'], m['kind'], m['line'], m['desc']))
            rf.flush()
            print('batch %d/%d done (%d mutants; %d sim runs so far)' % (b // batch + 1, (len(todo) + batch - 1) // batch, len(chunk), used[0]), flush=True)


def top(results, n, decided=False):
    rows = []
    fails = 0
    zero = 0
    verdicts = {}
    for l in open(results):
        p = l.rstrip('\n').split('\t')
        # --stop-early rows end in dec=<decision>
        v = p.pop()[4:] if p and p[-1].startswith('dec=') else None
        if p[3] == 'FAIL':
            fails += 1
            continue
        if v:
            verdicts[v] = verdicts.get(v, 0) + 1
            if decided and v in ('worse', 'futile', 'same'):
                continue
        d = float(p[3])
        if d == 0.0:
            zero += 1
        if v:
            p = p[:7] + [p[7] + '   [n=%s %s]' % (p[6], v)] + p[8:]
        if len(p) >= 11:
            # stock-adjusted columns (STOCK_PRICE): rank by them, show the raw delta after
            rows.append((float(p[8]), float(p[9]), p[:7] + [p[7] + '   [raw %+.3f; %s]' % (d, p[10])]))
            continue
        rows.append((d, float(p[4]), p))
    rows.sort(key=lambda r: r[0])
    print('%d scored, %d failed, %d exactly 0' % (len(rows), fails, zero))
    if verdicts:
        print('stop-early decisions: ' + ', '.join('%s %d' % kv for kv in sorted(verdicts.items())))
    for d, se, p in rows[:n]:
        print('%+.3f ±%.3f  z=%+.1f  fa=%s/%s  id=%s %s L%s  %s' % (d, se, d / se if se else 0, p[5], p[6], p[0], p[1], p[2], p[7]))


def main():
    a = sys.argv
    if a[1] == 'gen':
        ranges = parse_ranges(a[a.index('--lines') + 1])
        kinds = set((a[a.index('--kinds') + 1] if '--kinds' in a else 'num,cmp,del,ifdel,iftf').split(','))
        gen(a[2], a[3], ranges, kinds)
    elif a[1] == 'run':
        default_sim = 'cargo +nightly -Zscript ' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tfwr_sim.rs')
        sim = a[a.index('--sim') + 1] if '--sim' in a else default_sim
        args = a[a.index('--args') + 1]
        batch = int(a[a.index('--batch') + 1]) if '--batch' in a else 16
        work = a[a.index('--work') + 1] if '--work' in a else '/tmp/mutwork'
        only = None
        if '--only-ids' in a:
            only = set(int(x) for x in open(a[a.index('--only-ids') + 1]).read().split())
        run(a[2], a[3], a[4], sim, args, batch, work, only)
    elif a[1] == 'top':
        rest = [x for x in a[3:] if x != '--decided']
        top(a[2], int(rest[0]) if rest else 40, '--decided' in a)
    elif a[1] == 'emit':
        muts = {m['id']: m for m in load(a[3])}
        ids = [int(x) for x in a[4].split(',')]
        lines = open(a[2], encoding='utf-8').read().split('\n')
        open(a[5], 'w', encoding='utf-8').write('\n'.join(apply(lines, [muts[i] for i in ids])))
        for i in ids:
            print(muts[i])


if __name__ == '__main__':
    main()
