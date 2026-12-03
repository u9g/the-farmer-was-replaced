import sys,re
lines=open(sys.argv[1]).read().split('\n')
i=[k for k,l in enumerate(lines) if l.startswith('stretch ')][0]
hdr=lines[i].split()[1:]
labels={}
for l in lines:
    m=re.match(r'\s+(c\d+) = (.*)',l)
    if m: labels[m.group(1)]=m.group(2)
rows={}
order=[]
for l in lines[i+1:]:
    if not l.strip() or l.startswith('  +/-'): break
    name=l[:24].strip(); vals=[float(x) if x!='-' else None for x in l[24:].split()]
    rows[name]=vals; order.append(name)
cps=sys.argv[2].split(',') if len(sys.argv)>2 else ['Sunflowers','Speed 4','Megafarm 1','Megafarm 2','Polyculture 1','Cactus 1','Megafarm 4','Expand 7','Cactus 3','Mazes 5','Leaderboard']
print('%-26s'%'window'+''.join('%9s'%labels[h][:9] for h in hdr))
prev=None
for c in cps:
    v=rows[c]
    d=[ (a-(b if prev else 0)) if a is not None else float('nan') for a,b in zip(v, prev or [0]*len(v))]
    print('%-26s'%(('-> ' if prev else '0 -> ')+c)+''.join('%9.1f'%x for x in d))
    prev=v
print('%-26s'%'WHOLE'+''.join('%9.1f'%x for x in rows['WHOLE RUN']))
