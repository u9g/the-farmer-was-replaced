import sys
from collections import defaultdict, OrderedDict
n=int(sys.argv[2]); onlydi0='--d0' in sys.argv
A=OrderedDict()
for l in open(sys.argv[1]):
    if not l.startswith('LD '): continue
    p=l.split()
    st,_,wx,nd,poly,crop,di,tot,own,val,nc,emp,hit=p[1:]
    if onlydi0 and di!='0': continue
    k=(st,wx,nd,poly)
    if k not in A: A[k]=defaultdict(lambda:[0]*6)
    a=A[k][crop]; a[0]+=1; a[1]+=int(hit); a[2]+=int(val)/int(tot)/3; a[3]+=int(own)/int(tot); a[4]+=int(nc)/int(tot); a[5]+=int(emp)/int(tot)
print("stretch(after)     wx nd poly  crop     h/run  hit%  model%  own%  nonc%  empty%")
for k,d in A.items():
    for c,a in sorted(d.items()):
        if a[0]/n<3: continue
        print(f"{k[0]:18s} {k[1]:>2s} {k[2]:>2s} {k[3]:>2s}  {c:7s} {a[0]/n:6.1f} {100*a[1]/a[0]:5.1f} {100*a[2]/a[0]:6.1f} {100*a[3]/a[0]:5.1f} {100*a[4]/a[0]:5.1f} {100*a[5]/a[0]:6.1f}")
