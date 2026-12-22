# -*- coding: utf-8 -*-
"""그림 묶음 등록부: 이름 → (그림 파일, 자료 시작, 크기표, 팔레트 자리들)"""
import sys,struct,pickle,os; sys.path[:0]=['tools','work']
from sprtab import bank,px
from PIL import Image
A=pickle.load(open('work/cont.pkl','rb'))
REG={ # 이름:(표 파일,표 자리,그림 파일,자료 시작,팔레트 파일,팔레트 시작,팔레트 수)
 'al':('RPG01_AL.BIN#0',0x3c,None,0xe0),'btn':('RPG01_AL.BIN#0',0x938c,None,0x9524),'top':('RPG01_AL.BIN#0',0x1e20,None,0x22dc),
 'kan':('KANMAKE.BIN#0',0x1d4,None,0x424),'mode':('MODESEL.BIN#0',0x1b88,None,0x1ca0),
 'sinkoh':('SINKOH.BIN#0',0x304,None,0x53c),'item':('ITEM.BIN#0',0x358,None,0x890),'save':('SAVELOAD.BIN#0',0x224,None,0x48c),
 'wmap':('WMAP.BIN',0x36c,None,0x7e0),'kekb':('KEKKA.BIN#0',0x40c,None,0x6c4),'kei':('KEIYAKU.BIN#0',0x484,None,0xa50),
 'rensh':('RENSH_CG.BIN',0x818,None,0xcd0),'kuji':('KUJI.BIN#0',0xa2c,None,0x15e70),'tment':('TMENT0.BIN#0',0x6cc,None,0xfac),
 'lg':('LEAGUE0.BIN#0',0xcc8,None,0x1a18),'lg2':('LEAGUE0.BIN#0',0x11afc,None,0x11b6c),'sk':('SKEJYUR.BIN#0',0x18b4,None,0x2ce0),
 'kou':('KOUSYOU.BIN#0',0x1078,None,0x159c,'KOUSYOU.BIN#0',0x159c+0x197c0,97),
 'kc1':('KEKKA.CMB@800',0,None,0x200,None,0x3ca0,12),'kc2':('KEKKA.CMB@800',0x3e20,None,0x4020,None,0xcea0,26),'kc3':('KEKKA.CMB@800',0xd1e0,None,0xd400,None,0xf140,10),
 'nw1':('NEWS.CMB@2a000',0x20b80,None,0x20c80,None,0x20c80+0xbc40,1),'nw2':('NEWS.CMB@63000',0,None,0x300,None,0x188c0,8),'nw3':('NEWS.CMB@89000',0,None,0x200,None,0xe060,33),
 'opt':('OPT.CMB@13000',0,None,0x200,None,0x5600,12),'res':('RESULT.CMB@0',0,None,0x340,None,0x340+0xc600,56),
 'leag':('LEAG.CMB@20000',0,'LEAG.CMB@13800',0,'LEAG.CMB@21000',0,65),'rank':('RANKING.CMB@1f000',0xda0,'RANKING.CMB@17000',0,'RANKING.CMB@17000',0x11c00,20),
 'sak':('FBAPI05.PAK#0',0x25162,'SAKUSEN.CMB@16000',0,'FBAPI05.PAK#0',0x25102,3),
 'rb1':('FBAPI05.PAK#0',0x248f4,'RITUAN.CMB@29800',0x22dc0,'FBAPI05.PAK#0',0x248b4,2),'rb2':('FBAPI05.PAK#0',0x248f4,'RITUAN.CMB@29800',0x287c0,'FBAPI05.PAK#0',0x24a10,2),
 'ton':('FBAPI04.PAK#0',0x3588,'TONAMENT.CMB@2000',0,'FBAPI04.PAK#0',0x38b2,46),
}
class Bank:
    def __init__(s,name):
        r=REG[name]; k=bank(A[r[0]],r[1]); s.name=name; s.file=r[2] or r[0]; s.x=A[s.file]; s.T=k['T']; s.o=[]; o=r[3]
        for t in s.T: s.o.append(o); o+=t[3]
        s.end=o
        if len(r)>4: pf=A[r[4] or r[0]]; P=[r[5]+32*i for i in range(r[6])]
        else: pf=A[r[0]]; P=k['P']
        s.pals=[[((c&31)*255//31,(c>>5&31)*255//31,(c>>10&31)*255//31) for c in struct.unpack_from('>16H',pf,p)] for p in P if p+32<=len(pf)]
        F={}; x=A[r[0]]; v=struct.unpack('>%dH'%(r[1]//2),x[:r[1]//2*2])
        for i in range(len(v)-2):
            if v[i]==0x6400 and v[i+2]<k['n'] and v[i+1]<len(s.pals): F.setdefault(v[i+2],v[i+1])
        s.F=F
    def idx(s,i):
        w,h,b,l=s.T[i]; return [list(r) for r in px(s.x,s.o[i],w,h,b)]
    def guess(s,i):
        """팔레트 고르기: 표시 목록 → 없으면 이웃 색 차이가 가장 작은 것"""
        if i in s.F: return s.F[i]
        import numpy as np
        a=np.array(s.idx(i)); best=None
        for j,p in enumerate(s.pals):
            c=np.array(p,float)[a]; e=np.abs(c[:,1:]-c[:,:-1]).sum()+np.abs(c[1:]-c[:-1]).sum(); z=(c.max()-c.min())+1
            if len(set(map(tuple,p)))<3: continue
            if best is None or e/z<best[0]: best=(e/z,j)
        return best[1] if best else 0
    def img(s,i,p=None,z=1,bg=(255,0,255)):
        w,h,b,l=s.T[i]; P=s.pals[s.guess(i) if p is None else p] if s.pals else [(v*17,)*3 for v in range(16)]; im=Image.new('RGB',(w,h)); im.putdata([P[v] if v else bg for r in s.idx(i) for v in r]); return im.resize((w*z,h*z),0)
def montage(L,out,W=1500,z=3):
    from PIL import ImageDraw
    im=Image.new('RGB',(W,3000),(90,90,90)); D=ImageDraw.Draw(im); X=Y=H=0
    for lab,m in L:
        m=m.resize((m.width*z,m.height*z),0) if z>1 else m
        if X+m.width>W: X=0; Y+=H+14; H=0
        im.paste(m,(X,Y+11)); D.text((X,Y-1),lab,fill=(255,255,0)); X+=m.width+6; H=max(H,m.height)
    im.crop((0,0,W,Y+H+14)).save(out); print(out,W,Y+H+14)
