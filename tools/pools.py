# -*- coding: utf-8 -*-
"""메뉴 글 묶음(FBAPIxx.PAK) 구조: u16 위치표(단어 단위) + 문자열 줄. 표가 앞/뒤 둘 다 있다."""
import struct,os,sys,json; sys.path[:0]=['tools']
from jptab import *
MODS=[f for f in sorted(os.listdir('work/un')) if f.endswith('.PAK')]
KIND={f:x[0] for f,x in json.load(open('work/strs2.json',encoding='utf-8')).items()}
def load(f):
    d=open('work/un/'+f,'rb').read(); n=len(d)//2; return d,struct.unpack('>%dH'%n,d[:n*2])
def ch(x,T):
    if x<len(T): return T[x]
    if 0x7000<=x<0x70d3: return '‹'+HALF[x-0x7000]+'›'
    if 0x8000<=x<0x80d3: return '«'+HALF[x-0x8000]+'»'
    return '|' if x==0xfffe else '<%x>'%x
def okc(x,n): return x<n or x>=0xfffe or 0x7000<=x<0x70d3 or 0x8000<=x<0x80d3 or 0x4000<=x<0x4800
def txt(v,j,T):
    e=j
    while v[e]!=0xffff: e+=1
    return ''.join(ch(x,T) for x in v[j:e]).replace('›‹','').replace('»«','')
def find(v,nT):
    N=len(v); out=[]; A=1
    def chk(B,m,A):
        t=v[A:A+m]
        for i in range(m-1):
            if B+t[i+1]>=N or v[B+t[i+1]-1]!=0xffff: return 0
            if any(x==0xffff for x in v[B+t[i]:B+t[i+1]-1]): return 0
        e=B+t[m-1]
        while e<N and v[e]!=0xffff and e-B-t[m-1]<200: e+=1
        if e>=N or v[e]!=0xffff: return 0
        return e+1 if all(okc(x,nT) for x in v[B:e]) and sum(x<nT and x>=1 or x>=0x7000 and x<0x9000 for x in v[B:e]) else 0
    while A<N-2:
        if v[A]==0 and 0<v[A+1]<200:
            n=1
            while A+n<N and v[A+n]>v[A+n-1] and v[A+n]<0x4000: n+=1
            best=None
            for m in range(n,1,-1):
                e=chk(A+m,m,A)
                if e and e<=N: best=(m,A+m,e,'앞'); break
            for m in range(n,1,-1):
                if best and best[0]>=m: break
                for z in range(1,130):
                    B=A-(v[A+m-1]+z)
                    if B<0: break
                    e=chk(B,m,A)
                    if e and A-1<=e<=A or e and e<A and e>=A-2: best=(m,B,A,'뒤'); break
                if best: break
            if best and (best[0]>2 or v[A+1]>1): out.append((A,)+best); A+=best[0] if best[3]=='뒤' else 1; continue
        A+=1
    return out
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for f in MODS:
        if f=='FBAPI05S.PAK': continue
        d,v=load(f); T=SPR if KIND[f]=='S' else RPG; P=find(v,len(T))
        if not P: continue
        print('###',f,KIND[f],len(d))
        for A,m,B,e,w in P: print('표%x n%d %s %x~%x %s'%(A*2,m,w,B*2,e*2,' / '.join(txt(v,B+v[A+i],T) for i in range(m))[:110]))
