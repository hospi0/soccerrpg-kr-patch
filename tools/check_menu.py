# -*- coding: utf-8 -*-
"""되읽기 검산: 새 묶음에서 표·포인터를 따라가 읽은 글 == 번역"""
import sys,struct; sys.path[:0]=['tools']; sys.stdout.reconfigure(encoding='utf-8')
from build_menu import *
bad=n=0
for f in JJ:
    if f[5:7] in SKIP: continue
    f0='FBAPI05.PAK' if f=='FBAPI05S.PAK' else f
    d0,v,T,I=items(f0); old=open('work/un/'+f,'rb').read(); d=open('work/new/'+f,'rb').read(); assert len(d)==len(old)
    w=struct.unpack('>%dH'%(len(d)//2),d[:len(d)//2*2]); res,P,tabs=anal(f0); R=[x[0] for x in res]
    pos={}; S=KIND[f]=='S'; AD=0x06060000+(DELTA if '05S' in f else 0)
    if S:
        for A,m,k in tabs:
            b=R[k]-v[A]
            for o in P.get(b,[]):
                if U(d,o)!=U(old,o): bad+=1; print(f,'표 밑자리 주소가 움직임',hex(o))
            for i in range(m): pos.setdefault(b+v[A+i],set()).add(b+w[A+i])
        for x,os_ in P.items():
            for o in os_:
                if f0[5:7]=='05' and U(D5,o)+DELTA!=U(D5S,o): continue
                pos.setdefault(x,set()).add((U(d,o)-AD)//2)
    cur=None; pq=None; inp=False
    for a,q,t in I:
        if pq is None or a!=pq+1: inp=a not in pos and f[5:7]=='0F'
        pq=q
        if inp: ps={a}
        elif a in pos: ps=pos[a]
        elif S and f[5:7]=='0F' and cur is not None: ps={cur}
        else: ps={a}
        for p in ps:
            e=p
            while w[e]!=0xffff: e+=1
            got=list(w[p:e]); cur=e+1
            if t is None: continue
            exp=words(f0,t,v[a:q],T); g2=list(got)
            while g2 and g2[-1] in(0xfffe,0x8ffd) and g2!=exp: g2.pop()
            while exp and exp[-1]==0xfffe: exp.pop()
            while g2 and g2[-1]==0xfffe: g2.pop()
            n+=1
            if g2!=exp: bad+=1; print(f,hex(a*2),t[:30],'읽음',[hex(x) for x in got[:8]]) if bad<12 else 0
print('검산',n,'다름',bad)
