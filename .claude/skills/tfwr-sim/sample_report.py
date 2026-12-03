"""Report for a SAMPLE_PROF profile of tfwr_sim (see SKILL.md, "Profiling the simulator").

    python3 sample_report.py <sim binary> <samples.txt>

Prints self time by innermost (inlined) function and by source line, inclusive time by function
(any frame of the sample's stack, inlined ones included), and self time by the innermost
tfwr_sim.rs line. Needs addr2line (binutils) and a binary with line tables.
"""
import sys, subprocess, collections, re
exe, samples = sys.argv[1], sys.argv[2]
rows=[l.split() for l in open(samples) if l.strip()]
addrs=set()
for r in rows:
    for i,a in enumerate(r):
        v=int(a,16)
        if v>0x10000000: continue
        addrs.add(v if i==0 else v-1)
addrs=sorted(addrs)
out=subprocess.run(['addr2line','-a','-f','-i','-C','-e',exe]+[hex(a) for a in addrs],capture_output=True,text=True).stdout.splitlines()
sym={}; cur=None
i=0
while i<len(out):
    l=out[i]
    if l.startswith('0x') and re.fullmatch(r'0x[0-9a-f]+',l):
        cur=int(l,16); sym[cur]=[]; i+=1; continue
    fn=l; loc=out[i+1] if i+1<len(out) else ''
    loc=re.sub(r'.*/','',loc).split(' ')[0]
    fn=re.sub(r'::h[0-9a-f]{16}$','',fn)
    sym[cur].append((fn,loc)); i+=2
def short(fn):
    fn=re.sub(r'<.*?>','',fn) if len(fn)>90 else fn
    return fn[:90]
N=len(rows)
selfc=collections.Counter(); selfline=collections.Counter(); incl=collections.Counter()
for r in rows:
    a=int(r[0],16)
    fr=sym.get(a,[('?','?')])
    selfc[short(fr[0][0])]+=1
    selfline[short(fr[0][0])+' @'+fr[0][1]]+=1
    seen=set()
    for i,x in enumerate(r):
        v=int(x,16)
        if v>0x10000000: continue
        for fn,loc in sym.get(v if i==0 else v-1,[]):
            k=short(fn)
            if k not in seen: seen.add(k); incl[k]+=1
print("N",N)
print("== self (innermost inlined fn)")
for k,c in selfc.most_common(45): print(f"{100*c/N:5.1f}% {k}")
print("== self lines")
for k,c in selfline.most_common(40): print(f"{100*c/N:5.1f}% {k}")
print("== inclusive")
for k,c in incl.most_common(70): print(f"{100*c/N:5.1f}% {k}")
print("== self by innermost tfwr_sim.rs line (with fn)")
c2=collections.Counter()
for r in rows:
    fr=sym.get(int(r[0],16),[])
    k='?'
    for fn,loc in fr:
        if loc.startswith('tfwr_sim.rs:') and not loc.endswith('?'):
            k=loc+' '+short(fn)[:50]; break
    c2[k]+=1
for k,c in c2.most_common(70): print(f"{100*c/N:5.1f}% {k}")
