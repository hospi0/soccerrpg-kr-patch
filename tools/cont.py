# -*- coding: utf-8 -*-
"""디스크의 그림 담긴 파일을 풀어 조각 목록으로: {이름: bytes}. 이름 = 파일@위치(CMB) · 파일(그냥) · 파일#n(LZ 조각)"""
import sys,os,struct; sys.path[:0]=['tools']
from cmb import blocks,dec1
import disc,functools
@functools.lru_cache(None)
def D(): return disc.Disc()
def lzs(b):
    """머리부터 이어지는 LZ 조각들(4 정렬)"""
    p=0; r=[]
    while p<len(b)-6:
        h=struct.unpack_from('>I',b,p)[0]
        if h>>31==0 or (h&0x7fffffff)>0x100000 or (h&0x7fffffff)<8: break
        try: x,e=dec1(b,p)
        except Exception: break
        r.append((p,e,x)); p=e
        z=p
        while z<len(b)-4 and z<p+4096 and not(b[z]==0x80 and b[z+1]<0x10): z+=2
        if z>=len(b)-4 or z>=p+4096: break
        p=z
    return r
def all_():
    o={}
    for l,n,f in D().L:
        if n>9e6 or f.endswith(('.SND','.FDT','.CPK','.TXT')) or f in('MAP002.DAT','MAPINFO.BIN','IVTSTR.BIN','JKPCM.CPC'): continue
        b=D().rd(f)
        if f.endswith('.CMB') or f=='OPT.DAT':
            for p,a,x,e in blocks(b):
                if e!=-1 and x: o['%s@%x'%(f,p)]=x
            continue
        r=lzs(b)
        if r:
            for i,(p,e,x) in enumerate(r): o['%s#%x'%(f,p)]=x
        else: o[f]=b
    return o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); A=all_(); print(len(A))
    S=D().rd('SPRFONT.DAT'); B=D().rd('RENSH_CG.BIN')[0x1f490:]; F=D().rd('SFONT.BC4')
    K={'S':(S[300*128:304*128],300*128),'B':(B[300*128:304*128],300*128),'가나':(S[60*128:64*128],60*128),'반각':(S[1006*128+60*64:1006*128+66*64],60*64),'타일가나':(F[60*128:64*128],60*128)}
    for n,x in A.items():
        h=[]
        for t,(k,o) in K.items():
            q=x.find(k)
            while q>=0: h.append('%s:%x'%(t,q-o)); q=x.find(k,q+1)
        if h: print(n,hex(len(x)),h)
