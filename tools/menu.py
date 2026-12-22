# -*- coding: utf-8 -*-
"""메뉴 글 추출: 묶음별 문자열(위치·표·포인터)을 모아 work/menu.json, 서로 다른 글은 work/menu_jp.txt"""
import sys,json,re,struct,collections; sys.path[:0]=['tools']
from pools2 import *
from pools import find
def analyze(f):
    d,v=load(f); T=SPR if KIND[f]=='S' else RPG; n=len(T); N=len(v)
    P=collections.defaultdict(list)
    for o in range(0,len(d)-3,4):
        x=struct.unpack_from('>I',d,o)[0]
        if 0x06060000<=x<0x06060000+len(d) and x%2==0: P[(x-0x06060000)//2].append(o)
    base={}   # 표 밑자리
    diff=collections.defaultdict(list)
    for i in range(N-2):
        a_,b_=v[i+1]-v[i],v[i+2]-v[i+1]
        if a_>0 and b_>0: diff[a_,b_].append(i)
    small={B:(A,m) for A,m,B,e,w in find(v,n)}
    out=[]; p=-1; prevgood=False
    for q in [k for k in range(N) if v[k]==0xffff]:
        a=q
        while a>p+1 and ok(v[a-1],n): a-=1
        full=a==p+1
        # 시작점: 포인터 > 표 밑자리
        if not(full and prevgood):
            c=[k for k in range(a,q) if k in P] or [k for k in range(a,q) if k in small]
            if c: a=c[0]
            else:
                z=a
                while z<q and v[z]==0: z+=1
                if z>a+1: a=z
        t=tx(v[a:q],T); g=good(t,v[a:q],n) or (prevgood and full and q-a<=14 and all(x<n for x in v[a:q])) or (a in P and q-a>=1 and all(x<n or 0x7000<=x<0x9000 or x>0xfff0 for x in v[a:q]) and len(JP.findall(t))>=max(1,len(t)*.6))
        out.append([a,q,g,full]); p=q; prevgood=g
    # 앞뒤가 모두 가짜인 짧은 것 제거
    res=[]
    for i,(a,q,g,full) in enumerate(out):
        if not g: continue
        nb=(i and out[i-1][2]) or (i+1<len(out) and out[i+1][2])
        w=v[a:q]; t=tx(w,T)
        if not nb and a not in P and a not in small and len(JP.findall(t))<8: continue
        res.append((a,q,t))
    s=[x[0] for x in res]; tabs=[]; k=0
    while k<len(s)-1:
        best=(0,)
        if k<len(s)-2:
            for i in diff.get((s[k+1]-s[k],s[k+2]-s[k+1]),[]):
                m=3
                while k+m<len(s) and i+m<N and v[i+m]-v[i]==s[k+m]-s[k]: m+=1
                b=s[k]-v[i]
                if m>best[0] and abs(b-s[k])<3000 and (abs(i-s[k])<2500): best=(m,i)
        if best[0]>=3:
            m,i=best; b=s[k]-v[i]
            i0,k0=i,k
            while i0>0 and k0>0 and v[i0-1]+b==s[k0-1]: i0-=1;k0-=1
            tabs.append((i0,m+i-i0,k0)); k+=m
        else: k+=1
    for B,(A,m) in small.items():
        if B in s and not any(i<=A<i+c for i,c,_ in tabs): tabs.append((A,m,s.index(B)))
    return d,v,T,res,P,tabs
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); J={}; U=collections.OrderedDict()
    for f in MODS:
        d,v,T,res,P,tabs=analyze(f)
        if not res: continue
        J[f]={'s':[[a*2,q*2,t,int(a in P)] for a,q,t in res],'t':[[i*2,m,k] for i,m,k in tabs]}
        if f=='FBAPI05S.PAK': continue
        for a,q,t in res: U.setdefault(t.rstrip('|'),[]).append(f[5:7]+KIND[f])
        print(f,len(res),'표',[(hex(i*2),m,k,hex((res[k][0]-v[i])*2)) for i,m,k in tabs][:40])
    json.dump(J,open('work/menu.json','w',encoding='utf-8'),ensure_ascii=False)
    print(len(U),sum(map(len,U)))
    with open('work/menu_jp.txt','w',encoding='utf-8') as o:
        for i,(t,m) in enumerate(U.items(),1): o.write('%d\t%s\t%s\n'%(i,','.join(sorted(set(m))),t))
