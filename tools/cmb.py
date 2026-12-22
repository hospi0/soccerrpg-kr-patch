# -*- coding: utf-8 -*-
"""CMB 묶음: 2048 경계마다 [u32 목적지 주소][LZ(머리 0x80000000|워드 수-1)]"""
import struct
def dec1(d,p):
    n=struct.unpack_from('>I',d,p)[0]; assert n>>31; n=(n&0x7fffffff)+1; assert n<0x80000; p+=4; out=[]; f=k=0
    while len(out)<n:
        if k==0: f=struct.unpack_from('>H',d,p)[0]; p+=2; k=16
        k-=1; w=struct.unpack_from('>H',d,p)[0]; p+=2
        if f>>k&1: out.append(w)
        else:
            o=w>>4; assert 0<o<=len(out)
            for _ in range((w&15)+3): out.append(out[-o])
    return struct.pack('>%dH'%len(out),*out),p
def blocks(b):
    p=0; r=[]
    while p<len(b)-8:
        a,h=struct.unpack_from('>II',b,p)
        if h>>31 and a>>28 in(0,2):
            try: x,e=dec1(b,p+4)
            except Exception as ex: r.append((p,a,None,str(ex))); p+=2048; continue
            r.append((p,a,x,e)); p=(e+2047)//2048*2048
        else: r.append((p,a,b[p:p+2048],-1)); p+=2048
    return r
if __name__=='__main__':
    import os,sys
    for f in sys.argv[1:] or [x for x in sorted(os.listdir('work/disc')) if x.endswith('.CMB')]:
        b=open('work/disc/'+f,'rb').read(); r=blocks(b); s=[]; raw=0
        for p,a,x,e in r:
            if e==-1 or x is None: raw+=1; s.append('%x:원시%08x'%(p,a) if raw<4 else '')
            else: s.append('%x:%08x+%x'%(p,a,len(x)))
        print(f,len(b),' '.join(x for x in s if x)[:900],'원시',raw)
