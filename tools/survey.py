import sys;sys.path[:0]=['tools']
from disc import *
import collections
D=Disc(); print(D.nsec,len(D.L)); c=collections.defaultdict(lambda:[0,0])
for a,s,p in D.L: k=(os.path.dirname(p),p.rsplit('.',1)[-1]); c[k][0]+=1; c[k][1]+=s
for k,v in sorted(c.items()): print(k,v)
os.makedirs('work/disc',exist_ok=True)
for a,s,p in D.L:
    if s<8000000: q='work/disc/'+p; os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(D.rd(p))
print(' · '.join('%s %d'%(p,s) for a,s,p in D.L)[:9000])
