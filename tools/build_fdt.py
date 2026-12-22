# -*- coding: utf-8 -*-
"""대사 *.FDT 다시 만들기 → work/out/*.FDT (쪽 자리·파일 크기 원본 그대로)"""
import sys,os,struct,re,json,functools
sys.path[:0]=['tools','work']
import fdt,laydlg,kfont
from laydlg import HALF
R={(r[0],r[1]):r for r in json.load(open('work/fdt.json',encoding='utf-8'))}
def pack(rows,x0,y0):
    return b''.join(bytes((rows[y0+y][x0+x]<<4)|rows[y0+y][x0+x+1] for x in range(0,8,2)) for y in range(8))
ORG={}
def orig():
    """괄호·하트는 원본 글자 그대로"""
    need=set('「」『』【】♥…')
    for (n,sec),r in R.items():
        hit=need&set(r[6])
        if not hit or '{' in r[6] or '<' in r[6]: continue
        _,h,c,g=next(fdt.blocks(open(f'work/disc/{n}.FDT','rb').read()[sec*0x800:][:0x3000]))
        cs=[v for v in c if v<0x100]; tx=[x for x in r[6] if x!='\n']
        if len(cs)!=len(tx): continue
        for ch in hit: ORG[ch]=g[cs[tx.index(ch)]]; need.discard(ch)
        if not need: break
    assert not need,need
@functools.lru_cache(None)
def glyph(c):
    if not ORG: orig()
    if c in ORG: return ORG[c]
    if c==' ': return bytes(128)
    if c in HALF:
        g=kfont.half(c); return pack(g,0,0)+pack(g,0,8)+bytes(64)
    g=kfont.cell(c); return pack(g,0,0)+pack(g,8,0)+pack(g,0,8)+pack(g,8,8)
def page(lines,w,h,nxt,nxo):
    use=[' ']; codes=[]
    def idx(c):
        if c=='　': c=' '
        if c not in use: use.append(c)
        return use.index(c)
    for i,l in enumerate(lines):
        if i: codes.append(0x8000)
        for part in re.split(r'(\{\w\})',l):
            if part=='{n}': codes.append(0x4087)
            elif part=='{m}': codes.append(0x4187)
            else:
                for c in part: codes.append(0 if c=='　' else (0x100 if c in HALF else 0)|idx(c))
    codes.append(0xC000 if nxt else 0xFFFF)
    go=(0x30+len(codes)*2+15)&~15; gs=len(use)*128
    b=struct.pack('>12I',go+gs,w,h,nxt,nxo,0,0,len(codes),2,0x30,gs,go)+struct.pack('>%dH'%len(codes),*codes)
    return b.ljust(go,b'\0')+b''.join(glyph(c) for c in use),len(use)
def build(f,I,T,S):
    n=os.path.basename(f)[:-4]; d=bytearray(open(f,'rb').read()); src=bytes(d); cnt=0
    B=[(o,h) for o,h,c,g in fdt.blocks(src)]
    for (o,h),e in zip(B,[x[0] for x in B[1:]]+[len(src)]):
        r=R[n,o//0x800]; L,w=laydlg.layout(r[6],h[2],I,T,S,ow=h[1])
        if L is None: assert w==0,r; continue
        w=max(8,(w+1)&~1); hh=max(h[2],len(L)*2)
        b,k=page(L,w,hh,h[3],h[4]); assert len(b)<=e-o and k<=57,(r,len(b),e-o)
        d[o:e]=b.ljust(e-o,b'\0'); cnt+=1
    os.makedirs('work/out',exist_ok=True); open(f'work/out/{n}.FDT','wb').write(d); return n,len(B),cnt
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); A=laydlg.load()
    for f in fdt.FILES: print(*build(f,*A),end=' / ')
