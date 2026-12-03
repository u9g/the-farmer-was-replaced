import sys, collections
n=float(sys.argv[2]); full=len(sys.argv)>3
rows=collections.defaultdict(lambda:[0,0.0])
for l in open(sys.argv[1]):
    if not l.startswith('HO\t'): continue
    _,t,di,ws,fr,xy,to,crop,ripe,w,seq=l.rstrip('\n').split('\t')
    fr_r=fr.split('@')[0]; to_r=to.split('@')[0]
    if not full and fr_r==to_r and not seq.startswith('H>P') : pass
    # normalize seq: role kept if replant same crop
    toks=seq.split('>'); pl=[x[1:] for x in toks if x.startswith('P')]
    role = 'kept' if pl and pl[0]==crop else ('replant:'+pl[0] if pl else 'noplant')
    key=(fr if fr_r==to_r else fr_r, to, ws, crop, ripe, seq if len(seq)<30 else seq[:30], role)
    r=rows[key]; r[0]+=1; r[1]+=float(w)
out=sorted(rows.items(), key=lambda kv:(kv[0][1],-kv[1][0]))
for k,(c,w) in out:
    if k[3] in ('none','grass','wild') and float(w)/c<0.2 and not full: continue
    if k[6]=='kept' and not full: continue
    print(f"{c/n:6.2f} w{w/c:4.2f} {k[0]:>26} > {k[1]:<26} {k[2]:>2} {k[3]:<10} r{k[4]} {k[5]:<30} {k[6]}")
