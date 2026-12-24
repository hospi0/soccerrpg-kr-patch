# -*- coding: utf-8 -*-
"""한 장씩 따로 그리는 그림 글자. items() → [(컨테이너, 위치, 원본, 새 바이트)]"""
import sys; sys.path[:0]=['tools','work','trans']
import numpy as np, struct, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import draw; from draw import mask,lum
from gfx import Bank,A
RAMP=[(v*17,)*3 for v in range(16)]
def near(P,c,zero=False):
    C=np.array(P,float); d=(((C-np.array(c,float))*(.55,.75,.35))**2).sum(1)
    if not zero: d[0]=1e18
    return int(d.argmin())
class Cv:
    def __init__(s,a,P): s.a=np.array(a); s.P=P; s.C=np.array(P,float)
    def fill(s,b,v): x0,y0,x1,y1=b; s.a[y0:y1,x0:x1]=v
    def plane(s,b,ring=3,lo=0,hi=255,seed=1,only=None):
        """둘레 바탕색을 평면으로 맞춰 상자를 메움"""
        x0,y0,x1,y1=b; h,w=s.a.shape; X,Y=np.meshgrid(range(w),range(h)); R=(X>=x0-ring)&(X<x1+ring)&(Y>=y0-ring)&(Y<y1+ring)&~((X>=x0)&(X<x1)&(Y>=y0)&(Y<y1))&(s.a>0)
        L=lum(s.C[s.a]); R&=(L>=lo)&(L<=hi)
        if only: R&=(X>=only[0])&(X<only[2])&(Y>=only[1])&(Y<only[3])
        M=np.c_[np.ones(R.sum()),X[R],Y[R]]; k,*_=np.linalg.lstsq(M,s.C[s.a[R]],rcond=None); r=np.random.RandomState(seed)
        for y in range(y0,y1):
            for x in range(x0,x1): s.a[y,x]=near(s.P,k[0]+k[1]*x+k[2]*y+r.uniform(-4,4))
    def text(s,b,t,size,fill,out=None,sh=(),shc=None,fn='sansb',sl=0,al='c',amp=1.25,track=0,gap=.32,cy=None,vert=False,o4=False):
        x0,y0,x1,y1=b; h,w=s.a.shape
        if vert:
            n=len(t); H=(y1-y0)/n
            for i,c in enumerate(t):
                if c!=' ': s.text((x0,round(y0+H*i),x1,round(y0+H*(i+1))),c,min(size,H*1.05),fill,out,sh,shc,fn,0,'c',amp,o4=o4)
            return
        a=np.clip(mask(t,fn,size,x1-x0,sl,track,gap)*amp,0,1); H,W=a.shape; y=int(round((cy if cy is not None else (y0+y1)/2)-H/2)); x=x0 if al=='l' else x1-W if al=='r' else int(round((x0+x1-W)/2))
        T=np.zeros((h,w)); ya,yb=max(0,y),min(h,y+H); xa,xb=max(0,x),min(w,x+W); T[ya:yb,xa:xb]=a[ya-y:yb-y,xa-x:xb-x]
        S=np.zeros((h,w))
        def sh_(dx,dy):
            Q=np.zeros((h,w)); Q[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=T[max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]; return Q
        off=list(sh)+([(i,j) for i in(-1,0,1) for j in(-1,0,1) if (i or j) and not(o4 and i and j)] if out is not None else [])
        for d in off: S=np.maximum(S,sh_(*d))
        sc=np.array(out if out is not None else shc if shc is not None else (0,0,0),float); F=np.array(fill,float)
        for yy in range(h):
            f=F if F.ndim==1 else F[0]+(F[1]-F[0])*min(1,max(0,(yy-ya)/max(1,yb-ya-1)))
            for xx in range(w):
                t_,q=T[yy,xx],S[yy,xx]
                if t_<.12 and q<.15: continue
                o=s.a[yy,xx]
                if o==0:
                    if max(t_,q)<.4: continue
                    c=sc*(1-t_)+f*t_ if off else f
                else: c=s.C[o]*(1-q)+sc*q; c=c*(1-t_)+f*t_
                s.a[yy,xx]=near(s.P,c)
R=[]; V=[]
def add(b,i,c,lab=None): R.append((b.file,b.o[i],b.x[b.o[i]:b.o[i]+b.T[i][3]],draw.pack(b,i,c.a))); V.append((lab or '%s%d'%(b.name,i),Image.fromarray(np.array(b.idx(i)),'L') if 0 else pic(np.array(b.idx(i)),c.P),pic(c.a,c.P)))
def pic(a,P):
    im=Image.new('RGB',(a.shape[1],a.shape[0])); im.putdata([tuple(int(q) for q in P[v]) if v else (255,0,255) for v in a.ravel()]); return im
def cv(b,i,p=None): return Cv(b.idx(i),RAMP if p=='g' else b.pals[b.guess(i) if p is None else p])
def small():
    b=Bank('top'); c=cv(b,1); q=(1,1,154,16)
    for bx,t in(((25,1,56,16),'년째'),((72,1,87,16),'월'),((104,1,137,16),'주째')):
        c.plane(bx,5,only=q); c.text(bx,t,13,(205,222,238),sh=((1,1),),shc=(10,20,45),fn='serif',al='l')
    add(b,1,c)
    b=Bank('sk')
    for i in range(40,52):
        c=cv(b,i); bx=(31 if i>=49 else 30,18,46,35); c.plane(bx,4,lo=95); c.text((bx[0]-1,18,47,35),'월',15,(66,54,10),fn='serifb'); add(b,i,c)
    b=Bank('kekb')
    for i,bx in((47,(26,3,84,14)),(48,(21,3,53,14)),(49,(35,3,90,14)),(51,(34,3,65,14)),(52,(30,3,60,14))):
        c=cv(b,i); x=c.a[bx[1]:bx[3],bx[0]:bx[2]]; c.fill(bx,np.bincount(x.ravel()).argmax()); c.text(bx,'그 룹' if bx[2]-bx[0]>40 else '그룹',12,(235,235,235),fn='serifb',track=1); add(b,i,c)
    c=cv(b,50)
    for bx,t in(((24,2,68,14),'예 선'),((106,2,152,14),'결 승')): 
        S=c.a.copy(); rr=np.random.RandomState(5)
        for y in range(1,15):
            for x in range(bx[0]-3,bx[2]+4): c.a[y,x]=S[y,(12 if bx[0]<80 else 102)+rr.randint(9 if bx[0]<80 else 7)]
        c.text(bx,t,13,(245,245,245),sh=((1,1),),shc=(20,20,20),fn='serifb')
    add(b,50,c)
    b=Bank('nw3'); c=cv(b,20,0)
    for bx,t,f in(((3,3,43,20),'계속',((250,235,160),(200,150,60))),((54,3,94,20),'해임',((75,72,72),(60,56,56)))):
        c.fill(bx,np.bincount(c.a[bx[1]:bx[3],bx[0]:bx[2]].ravel()).argmax()); c.text(bx,t,17,f,fn='serifb')
    add(b,20,c)
    b=Bank('res')
    for i,xs in((100,((33,70),(97,136))),(103,((24,62),(88,128)))):
        c=cv(b,i,'g')
        for (x0,x1),t in zip(xs,('연 계','슛')): bx=(x0,24,x1,36); c.fill(bx,15); c.text(bx,t,12,(17,17,17),fn='sansb',al='l' if t=='슛' else 'c')
        add(b,i,c)
    b=Bank('rank'); c=cv(b,141,'g')
    for (x0,x1),t in(((1,23),'순위'),((25,118),'국 가 명'),((121,199),'감 독 명'),((233,262),'변동')):
        for x in range(x0,x1):
            c.a[1:14,x]=c.a[14,x]
        c.text((x0,1,x1,15),t,12,(255,255,255),out=(17,17,17),fn='sansb',gap=1.2 if len(t)>3 else .3)
    add(b,141,c)
def paper():
    b=Bank('nw1'); W=(213,213,213); K=(32,32,32); G=(74,74,74); LG=(180,180,180)
    def solid(c,bx,v,dither=None):
        c.fill(bx,near(c.P,v))
        if dither:
            for y in range(bx[1],bx[3]):
                for x in range(bx[0],bx[2]):
                    if (x+y)&1: c.a[y,x]=near(c.P,dither)
    def ext(i): 
        a=np.array(b.idx(i)); ys,xs=np.where(a>0); return xs.min(),ys.min(),xs.max()+1,ys.max()+1
    c=cv(b,10); solid(c,(21,2,93,7),(98,98,98)); solid(c,(20,1,108,8),(98,98,98)); c.text((22,1,106,8),'내일로 이어지는 한 걸음',7.6,LG,fn='sansb'); add(b,10,c)
    c=cv(b,11); solid(c,(4,2,84,9),K); c.text((5,2,83,9),'90분의 사투! 이겼다!!',7.6,W,fn='sansb')
    solid(c,(5,82,46,87),(74,74,74)); solid(c,(76,87,106,93),(74,74,74)); c.text((76,86,106,94),'SS스페셜',7,(148,148,148),fn='sansb'); add(b,11,c)
    c=cv(b,12); solid(c,(100,1,109,66),(98,98,98)); c.text((100,1,110,66),'예선3위에서역전',8.5,W,fn='sansb',vert=True); solid(c,(81,2,96,17),K); c.text((81,2,96,10),'1면',7.5,LG); c.text((81,9,96,17),'계속',7.5,LG); add(b,12,c)
    c=cv(b,13); solid(c,(4,2,29,17),K); c.text((4,2,29,10),'3면에서',7.5,LG); c.text((4,9,29,17),'계속',7.5,LG); solid(c,(7,20,11,70),K); solid(c,(6,20,12,70),K); add(b,13,c)
    def head(i,parts,bg,dith=None):
        c=cv(b,i); x0,y0,x1,y1=ext(i); solid(c,(x0,y0,x1,y1),bg,dith)
        for bx,t,sz,f,o,k in parts: c.text(bx,t,sz,f,out=o,**k)
        add(b,i,c)
    head(14,[((1,1,29,16),'충격의',11.5,W,K,{}),((31,0,74,17),'연 패',16,W,K,dict(fn='sansx'))],G,(82,82,82))
    head(15,[((1,1,29,16),'설마!',11.5,W,K,{}),((31,0,75,17),'대 패',16,K,LG,dict(fn='sansx'))],(98,98,98),G)
    head(16,[((1,0,41,17),'승리의',14.5,W,K,dict(fn='sansx')),((42,0,73,17),'골!',15.5,K,LG,dict(fn='sansx'))],(98,98,98))
    head(17,[((1,0,75,17),'당당한 우승!!',14.5,W,K,dict(fn='sansx'))],G,(98,98,98))
    head(18,[((1,0,14,8),'속',7.5,W,None,{}),((1,8,14,16),'보',7.5,W,None,{}),((15,0,74,17),'월드 랭킹',13.5,W,None,{})],(57,57,57))
    head(19,[((1,1,21,54),'추첨회속보',11.5,W,None,dict(vert=True))],K)
    head(20,[((6,1,21,54),'우승국발표',11,W,None,dict(vert=True))],(57,57,57))
    head(21,[((0,1,20,54),'충격패배',13,K,None,dict(vert=True,fn='sansx'))],W)
    head(22,[((1,2,20,53),'대승리',16.5,W,K,dict(vert=True,fn='sansx'))],G)
    head(23,[((2,0,73,17),'패배···',14.5,LG,None,dict(sh=((1,1),),shc=K,sl=.15))],(57,57,57))
    head(24,[((1,1,26,16),'아쉽게',10.5,LG,None,{}),((28,0,74,17),'무승부',14.5,LG,None,dict(sh=((1,1),),shc=K,sl=.15))],G)
    head(25,[((1,1,20,54),'무승부',16.5,W,K,dict(vert=True,fn='sansx'))],G)
class FB:   # 비압축 타일 묶음을 Bank 처럼
    def __init__(s,ims): s.ims=ims; s.pals=[RAMP]; s.T=[(a.shape[1],a.shape[0]) for a in ims]
    def idx(s,i): return [list(map(int,r)) for r in s.ims[i]]
def console():
    x=A['SCONSOLE.DAT']
    def rd(i,cw,ch):
        a=np.zeros((ch*8,cw*8),int)
        for k in range(cw*ch):
            f=np.frombuffer(x[0x20+(i+k)*32:][:32],np.uint8); a[k//cw*8:k//cw*8+8,k%cw*8:k%cw*8+8]=np.stack([f>>4,f&15],1).reshape(8,8)
        return a
    def wr(i,cw,ch,a):
        d=b''
        for k in range(cw*ch):
            f=a[k//cw*8:k//cw*8+8,k%cw*8:k%cw*8+8].astype(np.uint8).ravel(); d+=(f[0::2]<<4|f[1::2]).tobytes()
        R.append(('SCONSOLE.DAT',0x20+i*32,x[0x20+i*32:0x20+i*32+len(d)],d))
    J=[(999,'시 합 재 개'),(1023,'선 수 교 체'),(1047,'전 술 변 경'),(1071,'게임 메이커 변경'),(1095,'마크 선수 변경'),(1119,'설 정'),(1143,'노 멀'),(1167,'공 격 중 시'),(1191,'수 비 중 시')]
    I=[rd(i,12,2) for i,_ in J]; pl=draw.clean(FB(I),list(range(9)),0,('lim',45,140))[0]
    def go(i,cw,t,a,P):
        c=Cv(P,RAMP); c.text((4,1,cw*8-4,15),t,12.5,(238,238,238),sh=((1,1),(1,0)),shc=(17,17,17),fn='serifb'); wr(i,cw,2,c.a); V.append(('sc%d'%i,pic(a,RAMP),pic(c.a,RAMP)))
    for (i,t),a in zip(J,I): go(i,12,t,a,pl)
    def wide(w):
        m=[4+int((k+.5)*88/(w-8)) for k in range(w-8)]; return np.concatenate([pl[:,:4],pl[:,m],pl[:,-4:]],1)
    for i,t in((1215,'실 황'),(1229,'레이더'),(1243,'선수명')): go(i,7,t,rd(i,7,2),wide(56))
    go(1339,14,'PK전 선수 선출',rd(1339,14,2),wide(112))
def titles():
    N=[]
    for g in 'ABC': N+=['예선 %s조 제%d시합'%(g,i) for i in range(1,11)]+['예선 %s조 재시합'%g]
    N+=['예선 제%d시합'%i for i in range(1,11)]+['예선 재시합']+['결승 토너먼트 1회전','결승 토너먼트 2회전','결승 토너먼트 준결승','결승 토너먼트 결승']+['결승 리그 제%d시합'%i for i in range(1,6)]+['우 승 결 정 전']
    assert len(N)==54
    for i,t in enumerate(N):
        k='TITLE00.DAT#%x'%(i<<12); x=A[k]; o=np.frombuffer(x,np.uint8); o=np.stack([o>>4,o&15],1).reshape(40,240).astype(int)
        a=np.clip(mask(t,'sansx',29,226,0,.5,.25)*1.2,0,1); H,W=a.shape; X=(240-W)//2-2; Y=(34-H)//2+1; out=np.zeros((40,240)); D=6
        for k_ in range(D,0,-1):
            v=[3,3,3,2,2,1][k_-1]; dx=k_
            Z=np.zeros((40,240)); y1=min(40,Y+k_+H); Z[Y+k_:y1,X+dx:X+dx+W]=a[:y1-Y-k_]
            out=np.where(Z>.45,v,out)
        for y in range(H):
            q=y/(H-1); f=10+5*min(1,q/.55) if q<.55 else 15-8*(q-.55)/.45
            for xx in range(W):
                if a[y,xx]>.15 and Y+y<40:
                    fx=f*(1-.38*(xx/W)); d=((xx*2+y)%4)/4-.4; e=a[y,xx]; out[Y+y,X+xx]=max(0,min(15,round(out[Y+y,X+xx]*(1-e)+(fx+d)*e)))
        out=out.astype(np.uint8); f=out.ravel(); R.append((k,0,x[:4800],(f[0::2]<<4|f[1::2]).tobytes())); V.append(('t%d'%i,pic(o,RAMP),pic(out.astype(int),RAMP)))
def bgtile(cont,off,fn,lab):
    import bgs; x=A[cont][off:]; n=(len(x)-512)//256; im=bgs.bg(x); a=np.array(im); P=[tuple(im.getpalette()[i*3:i*3+3]) for i in range(256)]; c=Cv(a,P); fn(c); o=bytearray()
    for k in range(n*4):
        cx,t=k//4,k%4; X=(cx%22)*16+(t%2)*8; Y=(cx//22)*16+(t//2)*8; o+=c.a[Y:Y+8,X:X+8].astype(np.uint8).tobytes()
    R.append((cont,off,x[:len(o)],bytes(o))); V.append((lab,im.convert('RGB'),pic(c.a+0,P) if 0 else Image.fromarray(np.array(P,np.uint8)[c.a])))
WARN=['본 게임 소프트에 등장하는 일본대표 선수의','명칭 및 대표 유니폼 디자인은 실재하는 것으로','정식 허가를 받은 것입니다만, 그 밖의 개인,','단체, 명칭 및 게임 진행상 발생하는 내용,','시나리오, 설정 그리고 수치로 표시되는 랭킹과','능력치는 모두 가공의 것이며, 실제 내용과는','다릅니다. 이 게임은 픽션입니다.']
def bgs_():
    def op(c):
        k=int(c.a[0,0]); c.a[:]=k; W=(248,248,248)
        c.text((140,24,212,42),'경 고',15,W,fn='sans',gap=1); 
        for i,t in enumerate(WARN): c.text((20,57+i*17,340,57+i*17+16),t,13.6,W,fn='sans',al='l',gap=.36)
    bgtile('OPENING.BIN#0',0x3e400,op,'op')
    def nw(c): bx=(229,126,286,137); c.plane(bx,5,lo=90,only=(212,126,300,137)); c.text(bx,'매일읽는신문',10.5,(60,40,40),fn='serifb')
    bgtile('NEWS.CMB@0',0,nw,'news')
# ---- 타이틀 로고
LF={'big':'C:/claude/utils/font/blackhansans/BlackHanSans-Regular.ttf'}
def glyphs(parts,size,Z=4,W=400,H=120):
    """parts=[(글자,x,y,기울기도,크기)] → 큰 L 마스크들"""
    o=[]
    for t,x,y,rot,sz in parts:
        F=ImageFont.truetype(LF['big'],int(sz*Z)); m=Image.new('L',(W*Z,H*Z),0); q=Image.new('L',(int(sz*Z*2),)*2,0); ImageDraw.Draw(q).text((sz*Z,sz*Z),t,font=F,fill=255,anchor='mm'); q=q.rotate(rot,Image.BICUBIC); m.paste(q,(int((x-sz)*Z),int((y-sz)*Z)),q); o.append(m)
    return o
def grow(m,r): 
    # 원형 팽창
    a=np.asarray(m,float)/255; im=Image.fromarray((a*255).astype(np.uint8)); r=int(r)
    n=im
    while r>0: k=min(r,3); n=n.filter(ImageFilter.MaxFilter(2*k+1)) if k*2+1<=7 else n; r-=k
    return n
def comp(base,layers,Z=4):
    for m,c in layers: base.paste(c+(255,),(0,0),m)
    return base
BLU,RED,WHT,BLK=(8,74,197),(238,0,0),(255,255,255),(0,0,0)
def top_logo(Z=4,W=272,H=72):
    im=Image.new('RGBA',(W*Z,H*Z),(0,0,0,0)); D=[('일',34,37,-4,46),('본',72,33,4,46),('대',111,37,-3,46),('표',149,37,3,46),('팀',191,37,-4,48),('의',234,36,4,46)]
    G=glyphs(D,46,Z,W,H); u=lambda L:__import__('functools').reduce(ImageChops.lighter,L)
    pan=Image.new('L',(W*Z,H*Z),0); p1=Image.new('L',pan.size,0); p3=Image.new('L',pan.size,0)
    ImageDraw.Draw(p1).polygon([(q[0]*Z,q[1]*Z) for q in((9,14),(52,11),(56,7),(95,9),(91,58),(52,57),(48,62),(13,64))],fill=255)
    ImageDraw.Draw(p3).polygon([(q[0]*Z,q[1]*Z) for q in((168,13),(210,9),(215,13),(256,8),(262,58),(214,60),(209,65),(170,61))],fill=255)
    al=u([p1,p3]+[grow(g,2*Z) for g in G[2:4]]); comp(im,[(grow(al,int(3.6*Z)),WHT),(grow(al,int(2.1*Z)),BLK),(p1,BLU),(p3,RED)])
    for g in G[2:4]: comp(im,[(grow(g,2.2*Z),WHT)])
    for g in G[2:4]: comp(im,[(g,BLK)])
    for g in G[:2]+G[4:]: comp(im,[(g,WHT)])
    return im
def quant(im,P,W,H,thr=128):
    m=im.resize((W,H),Image.BOX); a=np.asarray(m,float); out=np.zeros((H,W),int)
    big=np.asarray(im,float)
    pre=big.copy(); pre[...,:3]*=pre[...,3:]/255; s=pre.reshape(H,big.shape[0]//H,W,big.shape[1]//W,4).mean((1,3))
    for y in range(H):
        for x in range(W):
            A_=s[y,x,3]
            if A_>=thr: out[y,x]=near(P,s[y,x,:3]*255/max(1,A_))
    return out
def logo():
    b=Bank('mode'); Z=4
    im0=top_logo(); P0=b.pals[b.guess(0)]; c=cv(b,0); c.a=quant(im0,P0,272,72); add(b,0,c)
    # 1: 절반 크기 번쩍임. 원본 짝에서 색 대응을 배움
    o0=np.array(b.idx(0)); o1=np.array(b.idx(1)); P1=b.pals[b.guess(1)]
    def half(a): 
        q=pic(a,P0); m=Image.fromarray(((a>0)*255).astype(np.uint8)); r=Image.new('RGBA',q.size,(0,0,0,0)); r.paste(q,(0,0),m); r=r.resize((136,36),Image.BOX); f=np.asarray(r,float)[2:34]; f=f.copy(); return f
    fo,fn=half(o0),half(c.a); ys,xs=np.where(o1>=0); 
    def feat(f): 
        Lm=lum(f[...,:3])*(f[...,3]/255); g=np.zeros(f.shape[:2]+(13,)); Q=np.pad(np.dstack([Lm,f[...,3]*.7]),((1,1),(1,1),(0,0)))
        g[...,0:4]=f*(.8,.8,.8,1.2); k=4
        for dy,dx in((0,1),(1,0),(1,2),(2,1)): g[...,k]=Q[dy:dy+32,dx:dx+136,0]*.5; g[...,k+1]=Q[dy:dy+32,dx:dx+136,1]*.5; k+=2
        return g
    X=feat(fo).reshape(-1,13); Y=feat(fn).reshape(-1,13); d=((Y[:,None]-X[None])**2).sum(2); c1=cv(b,1); c1.a=o1.ravel()[d.argmin(1)].reshape(32,136); add(b,1,c1)
    # 2: 감독이 되자! 흑백
    def words(W,H,dx,dy,S=1):
        G=glyphs([('감',33*S+dx,33*S+dy,0,64*S),('독',88*S+dx,33*S+dy,0,64*S),('이',126*S+dx,42*S+dy,4,40*S),('되',162*S+dx,40*S+dy,-4,40*S),('자',196*S+dx,42*S+dy,4,40*S),('!',222*S+dx,38*S+dy,-10,46*S)],0,Z,W,H); return G
    G=words(240,64,4,0); im=Image.new('RGBA',(240*Z,64*Z),(0,0,0,0)); al=__import__('functools').reduce(ImageChops.lighter,G)
    comp(im,[(grow(al,2.6*Z),BLK),(grow(al,1.6*Z),WHT),(al,BLK)]); c=cv(b,2); c.a=quant(im,b.pals[b.guess(2)],240,64); add(b,2,c)
    # 17~28: 공
    P=b.pals[b.guess(17)]; balls=[]
    S=96*Z
    def ball(ang,i):
        o=pic(np.array(b.idx(i)),P).resize((96*Z,88*Z),0).convert('RGBA'); a0=np.array(b.idx(i))>0; o.putalpha(Image.fromarray((a0*255).astype(np.uint8)).resize((96*Z,88*Z),0))
        ys,xs=np.where(a0); cx,cy=(xs.min()+xs.max()+1)/2,(ys.min()+ys.max()+1)/2; rx,ry=(xs.max()+1-xs.min())/2,(ys.max()+1-ys.min())/2
        L=Image.new('RGBA',(S,S),(0,0,0,0)); er=Image.new('L',(S,S),0); ImageDraw.Draw(er).rounded_rectangle((17*Z,13*Z,79*Z,72*Z),8*Z,fill=255); el=Image.new('L',(S,S),0); ImageDraw.Draw(el).ellipse((10*Z,10*Z,86*Z,86*Z),fill=255); er=ImageChops.darker(er,el)
        L.paste(WHT+(255,),(0,0),er); G1=glyphs([('세',30,21.5,0,13.5),('계',42,21.5,0,13.5),('최',54,21.5,0,13.5),('초',66,21.5,0,13.5)],0,Z,96,96); G2=glyphs([('축',34.5,38,0,21),('구',61.5,38,0,21)],0,Z,96,96); G3=glyphs([('R',28.5,59,0,25),('P',48,59,0,25),('G',68,59,0,25)],0,Z,96,96)
        for g,cc in zip(G1,(BLU,WHT,WHT,RED)): comp(L,[(grow(g,1.1*Z),BLK),(g,cc)])
        for g in G2+G3: comp(L,[(grow(g,1.25*Z),BLK)])
        for g in G2+G3: comp(L,[(g,RED)])
        r=L.rotate(-ang,Image.BICUBIC); f=2*rx/88; w_,h_=int(S*f),int(S*f*ry/rx); r=r.resize((w_,h_),Image.BICUBIC); o.alpha_composite(r,(int(cx*Z-w_/2),int(cy*Z-h_/2))) if cx*Z>=w_/2 and cy*Z>=h_/2 else o.alpha_composite(r,(max(0,int(cx*Z-w_/2)),max(0,int(cy*Z-h_/2))),(max(0,-int(cx*Z-w_/2)),max(0,-int(cy*Z-h_/2))))
        return o
    for k in range(12):
        c=cv(b,17+k); o=ball(15*k,17+k); balls.append(o); q=quant(o,c.P,96,88); c.a=np.where(np.array(b.idx(17+k))==0,0,q); add(b,17+k,c)
    # 7~16: 조립 로고 320x88
    a=np.concatenate([np.array(b.idx(i)) for i in range(7,17)],1); PP=b.pals[b.guess(12)]; W=a.shape[1]; im=pic(a,PP).convert('RGBA'); im.putalpha(Image.fromarray(((a>0)*255).astype(np.uint8))); 
    e=np.array(im); bx=np.arange(W)[None]; bm=np.zeros((88,W),bool); bm[:,W-98:W-2]=np.array(b.idx(17))>0; e[:63,:,3]=np.where(bm[:63],e[:63,:,3],0); e[63:67,:,3]=np.where(bm[63:67]|(bx>W-104),e[63:67,:,3],0); im=Image.fromarray(e).resize((W*Z,88*Z),0)
    n=Image.new('RGBA',(W*Z,88*Z),(0,0,0,0))
    G=glyphs([('감',33,40,0,62),('독',86,40,0,62),('이',124,51,4,34),('되',155,50,-4,34),('자',184,51,4,34),('!',207,48,-10,38)],0,Z,W,88); u=__import__('functools').reduce(ImageChops.lighter,G); big=__import__('functools').reduce(ImageChops.lighter,G[:2]); sm=__import__('functools').reduce(ImageChops.lighter,G[2:])
    bar=Image.new('L',n.size,0); ImageDraw.Draw(bar).rectangle((3*Z,60*Z,214*Z,68*Z),fill=255)
    comp(n,[(grow(u,3.4*Z),WHT),(bar,WHT),(grow(u,2*Z),BLK),(big,RED),(sm,WHT)])
    t=im0.resize((int(272*Z*.46),int(72*Z*.46)),Image.LANCZOS); n.alpha_composite(t,(int(107*Z),0)); n.alpha_composite(im); im=n
    q=quant(im,PP,W,88); q[:,W-96:]=np.where(np.array(b.idx(17))>0,0,q[:,W-96:]) if 0 else q[:,W-96:]
    # 공 부분은 새 공으로 (원본 배치 맞춤)
    o17=np.array(b.idx(17)); best=max(((o17[:,8:88]==a[:,x+8:x+88]).mean(),x) for x in range(W-100,W-95) if x+96<=W); X=best[1]; print('공 자리',best)
    n17=quant(balls[0],PP,96,88); q[:,X:X+96]=np.where(o17>0,n17,q[:,X:X+96])
    x=0
    for i in range(7,17):
        w=b.T[i][0]; c=cv(b,i,b.guess(12)); c.a=q[:,x:x+w]; x+=w; add(b,i,c)
    V.append(('로고 조립',pic(a,PP),pic(q,PP)))
def five():
    """일정 화면 제5시합: 80x16 한 장이 위아래 두 조각(250·251)"""
    b=Bank('sk'); I=list(range(239,243)); pl=draw.clean(b,I,56,('lim',0,52,1))
    assert b.T[239][:2]==(80,16),b.T[239]
    grp=draw.group(b,[(i,pl[i]) for i in I],56); a=draw.put(b,239,'제5시합',56,pl[239],fn='serif',size=13,al='o',grp=grp)
    for i,r in((250,a[:8]),(251,a[8:])): c=cv(b,i,56); c.a=r; add(b,i,c)
def items():
    if not R: five(); small(); paper(); console(); titles(); bgs_(); logo()
    return R
if __name__=='__main__':
    from gfx import montage; items()
    def st(sel): 
        L=[]
        for l,a,b in V:
            if not sel(l): continue
            im=Image.new('RGB',(a.width,a.height*2+2),(255,255,0)); im.paste(a,(0,0)); im.paste(b,(0,a.height+2)); L.append((l,im))
        return L
    montage(st(lambda l:not l.startswith(('t','op','news','mode','로고')) or l=='top1'),'work/a1.png',1560,3)
    montage(st(lambda l:l[0]=='t' and l[1:].isdigit() and int(l[1:]) in(0,9,10,33,42,43,44,46,47,48,53)),'work/a2.png',1560,2)
    montage(st(lambda l:l in('op','news') or l.startswith(('mode','로고'))),'work/a3.png',1560,2)
