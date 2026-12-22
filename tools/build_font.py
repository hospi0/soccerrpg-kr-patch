# -*- coding: utf-8 -*-
"""글꼴 다시 그리기: SPRFONT·SFONT·HSFONT·B 글꼴(CG 파일 안)·지도 가나 글꼴"""
import sys,os,struct; sys.path[:0]=['tools']
import glyph; from glyph import KANA,HF,SYM,SP,G
from kfont import cell,half
BPAK={'23':('KEKKA.BIN',0x23384),'25':('KUJI.BIN',0x3cba0),'26':('SAVELOAD.BIN',0x30f2c),'28':('KEIYAKU.BIN',0x24430),'29':('ITEM.BIN',0x1cc30),'30':('KOUSYOU.BIN',0x4a3f8),'32':('ITUZAI.BIN',0x49c78),'33':('SKEJYUR.BIN',0x53244),'34':('KEIKOKU.BIN',0x20bd0),'35':('SINKOH.BIN',0x39f3c),'38':('KANMAKE.BIN',0x2bf44),'41':('RENSH_CG.BIN',0x1f490)}
def pk(rows): return bytes((r[x]<<4)|r[x+1] for r in rows for x in range(0,len(r),2))
def punct(c):
    r=cell(c); return r
def left(c):
    """쉼표·마침표: 칸 왼쪽 아래"""
    from PIL import Image
    r=cell(c); xs=[x for y in r for x,v in enumerate(y) if v]; a=min(xs); return [(row[a:]+[0]*16)[:0]+[0]+(row[a:]+[0]*16)[:15] for row in r]
def table(k,f=''):
    """코드 → 128바이트 (바꿀 칸만)"""
    o={i:pk(cell(c)) for c,i in KANA.items()}
    T=G['S'] if k=='S' else G['B'].get(f,{})
    for c,i in T.items(): o[i]=pk(cell(c))
    o[0x76]=pk(left(',')); o[0x77]=pk(left('.'))
    if k=='S': o[SP]=bytes(128)
    else: o[0xcb]=pk(cell('받')); o[0xcc]=pk(cell('침'))
    return o
def halves(): return {i:pk(half(c)) for c,i in HF.items()}
def tile(b): # 16x16 선형 → 8x8 네 칸(왼위·오위·왼아래·오아래)
    o=b''
    for y0 in(0,8):
        for x0 in(0,4): o+=b''.join(b[(y0+y)*8+x0:(y0+y)*8+x0+4] for y in range(8))
    return o
def apply(b,base,T,n,H=None,tl=False):
    for i,g in T.items():
        if i<n: b[base+i*128:base+i*128+128]=tile(g) if tl else g
    if H:
        for i,g in H.items(): b[base+n*128+i*64:base+n*128+i*64+64]=g
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    import disc; from lzw import dec; D=disc.Disc(); os.makedirs('work/new',exist_ok=True); H=halves(); S=table('S')
    def src(n):
        p='work/un/'+n; return bytearray(open(p,'rb').read()) if os.path.exists(p) else bytearray(D.rd(n))
    b=src('SPRFONT.DAT'); apply(b,0,S,1006,H); open('work/new/SPRFONT.DAT','wb').write(b)
    b=src('SFONT.BC4'); apply(b,0,S,202,H,True); open('work/new/SFONT.BC4','wb').write(b)
    b=src('HSFONT.BC4'); apply(b,0,{},0,H); open('work/new/HSFONT.BC4','wb').write(b)
    for f,(n,o) in BPAK.items():
        b=src(n); R=D.rd('RENSH_CG.BIN'); assert b[o+128*40:o+128*60]==R[0x1f490+128*40:0x1f490+128*60],n
        hs=D.rd('HSFONT.BC4')[60*64:70*64]; q=b.find(hs,o); assert q>0 and b.find(hs,q+1)<0,n; nf=(q-60*64-o)/128; assert nf==int(nf),(n,nf); nf=int(nf)   # 전각 칸 수는 파일마다 다름(625·630·635)
        T=table('B','FBAPI%s.PAK'%f); print(n,'전각',nf,'가장 큰 번호',max(T)); assert max(T)<nf,n; z=len(b); apply(b,o,T,nf,H); assert len(b)==z; open('work/new/'+n,'wb').write(b)
    b=src('RPG01_AL.BIN'); o=0x13650-0x1700; Sf=D.rd('SPRFONT.DAT'); 
    k=b.find(Sf[40*128:60*128]); print('지도 가나',hex(k-40*128),hex(o),len(b)); o=k-40*128
    apply(b,o,S,202); open('work/new/RPG01_AL.BIN','wb').write(b)
    print('글꼴 끝')
