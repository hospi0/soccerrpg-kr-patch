# -*- coding: utf-8 -*-
"""글 표: [u16 위치(워드, 글 시작 기준) n개][FFFF 로 끝나는 글들]. find → [(표, n, 글 시작)] : 글 시작 바로 앞에 표가 붙어 있고 모든 위치가 글 머리(앞 워드 FFFF)와 맞는 가장 긴 것"""
import struct
def find(d,ok=lambda x:True):
    N=len(d)//2; v=struct.unpack('>%dH'%N,d[:N*2]); R=[]; s=2
    while s<N:
        # 글 시작 후보 s: 바로 앞 워드들이 유효한 위치
        n=0; best=0
        while n<400 and s-n-1>=0:
            x=v[s-n-1]
            if x==0:
                n+=1
                if n>=2: best=n
                break
            if x<2 or s+x>=N or v[s+x-1]!=0xffff: break
            n+=1
        if best>=2 and v[s-best]==0 and len(set(v[s-best:s]))>=2 and ok(v[s]):
            R.append((2*(s-best),best,2*s)); s+=max(v[s-best:s])
        s+=1
    return R
def split(d,t):
    a,n,s=t; o=struct.unpack_from('>%dH'%n,d,a); r=[]
    for x in o:
        q=s+x*2; w=[]
        while True:
            y=struct.unpack_from('>H',d,q)[0]; q+=2
            if y==0xffff: break
            w.append(y)
        r.append(w)
    return r
