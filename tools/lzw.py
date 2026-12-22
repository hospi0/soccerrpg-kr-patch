# -*- coding: utf-8 -*-
"""워드 LZSS: 머리 u32 = 0x80000000|풀린 워드 수, 표시 u16(윗비트부터, 1=그대로 0=복사), 복사 = 거리12<<4|(길이-3)4 (워드 단위, 거리≥1)"""
import struct
def dec(d,p=0):
    n=struct.unpack_from('>I',d,p)[0]; assert n>>31; n&=0x7fffffff; p+=4; out=[]; f=k=0
    while len(out)<n:
        if k==0: f=struct.unpack_from('>H',d,p)[0]; p+=2; k=16
        k-=1; w=struct.unpack_from('>H',d,p)[0]; p+=2
        if f>>k&1: out.append(w)
        else:
            o=w>>4; assert 0<o<=len(out),(o,len(out),hex(p))
            for _ in range((w&15)+3): out.append(out[-o])
    return struct.pack('>%dH'%len(out),*out),p
def enc(b,effort=64):
    assert len(b)%2==0; w=struct.unpack('>%dH'%(len(b)//2),b); n=len(w); H={}; best=[(0,0)]*n
    for i in range(n-2):
        k=w[i:i+3]; L=H.setdefault(k,[]); m=0;mo=0
        for j in reversed(L[-effort:]):
            if i-j>4095: break
            l=3
            while l<18 and i+l<n and w[j+l]==w[i+l]: l+=1
            if l>m: m=l;mo=i-j
            if l==18: break
        best[i]=(m,mo); L.append(i)
    cost=[0]*(n+1); ch=[1]*n
    for i in range(n-1,-1,-1):
        c=cost[i+1]+17; b1=1
        for l in range(3,best[i][0]+1):
            if cost[i+l]+17<c: c=cost[i+l]+17; b1=l
        cost[i]=c; ch[i]=b1
    out=bytearray(struct.pack('>I',0x80000000|n)); i=0; T=[]
    while i<n:
        if ch[i]==1: T.append((1,w[i]))
        else: T.append((0,best[i][1]<<4|ch[i]-3))
        i+=ch[i]
    for q in range(0,len(T),16):
        g=T[q:q+16]; f=0
        for j,(a,_) in enumerate(g): f|=a<<15-j
        out+=struct.pack('>%dH'%(len(g)+1),f,*[x for _,x in g])
    return bytes(out)
