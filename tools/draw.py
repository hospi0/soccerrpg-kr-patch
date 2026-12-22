# -*- coding: utf-8 -*-
"""그림 글자 다시 쓰기: 판 비우기(같은 판끼리 최빈값 / 글자만 메우기 / 투명) → 한글을 8배로 그려 줄임 → 원본 팔레트 번호로"""
import sys; sys.path[:0]=['tools']
import numpy as np, functools
from PIL import Image,ImageDraw,ImageFont
from gfx import Bank,A
FD='C:/Windows/Fonts/'
@functools.lru_cache(None)
def font(name,size):
    f,w={'serif':('NotoSerifKR-VF.ttf',800),'serifb':('NotoSerifKR-VF.ttf',900),'serifm':('NotoSerifKR-VF.ttf',600),'sans':('NotoSansKR-VF.ttf',600),'sansb':('NotoSansKR-VF.ttf',800),'sansx':('NotoSansKR-VF.ttf',900)}[name]
    F=ImageFont.truetype(FD+f,size); F.set_variation_by_axes([w]); return F
Z=8
def mask(text,fn,size,maxw,slant=0,track=0,gap=.32,spread=0):
    """알파(0~1) 배열과 폭. size = 글자 높이 화소"""
    F=font(fn,int(size*Z)); im=Image.new('L',(int(len(text)*size*Z*1.6)+400,int(size*Z*1.7)),0); D=ImageDraw.Draw(im); x=100
    for c in text:
        if c==' ': x+=size*Z*gap; continue
        D.text((x,0),c,font=F,fill=255); x+=F.getlength(c)+track*Z
    bb=im.getbbox(); im=im.crop((bb[0],0,bb[2],im.height))
    if slant:
        H=im.height; W=im.width+int(H*slant); im=im.transform((W,H),Image.AFFINE,(1,slant,-H*slant,0,1,0),Image.BILINEAR); bb=im.getbbox(); im=im.crop((bb[0],0,bb[2],H))
    w=im.width/Z; tw=min(w,maxw); 
    if spread and w<spread: tw=spread
    b=F.getbbox('한국'); im=im.crop((0,b[1],im.width,b[3])); h=(b[3]-b[1])/Z
    W=max(1,round(tw)); H=max(1,round(h)); return np.asarray(im.resize((W,H),Image.BOX if tw<=w else Image.BILINEAR),float)/255
def lum(c): return c[...,0]*.3+c[...,1]*.59+c[...,2]*.11
def clean(b,ids,p,how,rows=None,thr=40):
    S=np.array([b.idx(i) for i in ids]); n=len(ids); P=np.array(b.pals[p],float)
    if how=='mode':
        out=np.zeros(S.shape[1:],int)
        for y in range(S.shape[1]):
            for x in range(S.shape[2]): out[y,x]=np.bincount(S[:,y,x]).argmax()
        return {i:out for i in ids}
    if isinstance(how,tuple):   # ('lim',어두움,밝음): 글자 색을 뺀 값들만의 최빈값, 하나도 없으면 가까운 칸
        L=lum(P); good=np.array([how[1]<=L[v]<=how[2] for v in range(16)]); good[0]=False; good&=np.array([len(how)<4 or v==0 or P[v][0]<=P[v][2]+4 for v in range(16)]); good[0]=False; out=np.full(S.shape[1:],-1); h,w=S.shape[1:]
        bad=~good[S]&(S!=0); B1=bad.copy()
        for dy in(-1,0,1):
            for dx in(-1,0,1): B1[:,max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]|=bad[:,max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]
        for y in range(h):
            for x in range(w):
                v=S[:,y,x]; c=np.bincount(v,minlength=16); e=y<2 or y>=h-2 or x<2 or x>=w-2
                if c[0]>.6*n: out[y,x]=0; continue
                if n>3 and (e and c.max()>=.5*n or c.max()>=.93*n and good[c.argmax()]): out[y,x]=c.argmax(); continue
                if n<=3 and e: out[y,x]=c.argmax(); continue
                for m in (~B1[:,y,x],~bad[:,y,x]):
                    if m.any(): out[y,x]=np.bincount(v[m&(v>0)] if (m&(v>0)).any() else [0]).argmax(); break
                if out[y,x]==0: out[y,x]=-1
        ys,xs=np.where(out>0)
        for y,x in zip(*np.where(out<0)):
            d=(ys-y)**2*3+(xs-x)**2; q=np.argsort(d,kind='stable')[:5]; j=q[(x*7+y*3)%len(q)]; out[y,x]=out[ys[j],xs[j]]
        if rows: return {i:np.vstack([S[k][:rows[0]],out[rows[0]:rows[1]],S[k][rows[1]:]]) for k,i in enumerate(ids)}
        return {i:out for i in ids}
    if how=='col':     # 세로로 같은 무늬(가로 그라데이션) 판
        out=S[0].copy(); L=lum(P); V=S[:,4:-4,:].transpose(2,0,1).reshape(S.shape[2],-1)
        c=[np.bincount(v).argmax() for v in V]
        c=[c[int(np.argsort([L[c[k]] for k in range(max(3,x-3),min(len(c)-3,x+4))])[min(3,(min(len(c)-3,x+4)-max(3,x-3))//2)])+max(3,x-3)] if 3<=x<len(c)-3 else c[x] for x in range(len(c))]
        for y in range(2,S.shape[1]-2): out[y,3:-3]=c[3:-3]
        return {i:out for i in ids}
    if how=='row':
        out=S[0].copy()
        for y in range(S.shape[1]): out[y,3:-3]=np.bincount(S[:,y,3:-3].ravel()).argmax()
        return {i:out for i in ids}
    R={}
    for k,i in enumerate(ids):
        a=S[k].copy()
        if how=='empty': R[i]=np.zeros_like(a); continue
        # 글자 화소 = 줄 중앙값과 밝기가 다른 것(둘레 1칸 포함) → 같은 줄 가까운 바탕으로
        L=lum(P[a]); y0,y1=rows or (2,a.shape[0]-2); M=np.zeros(a.shape,bool)
        for y in range(y0,y1): M[y]=np.abs(L[y]-np.median(L[y]))>thr
        M2=M.copy(); M2[:,1:]|=M[:,:-1]; M2[:,:-1]|=M[:,1:]; M2[:,:2]=0; M2[:,-2:]=0; M2[a==0]=0
        for y in range(y0,y1):
            g=np.where(~M2[y]&(a[y]!=0))[0]
            if not len(g): continue
            g=g[(g>=2)&(g<a.shape[1]-2)] if len(g)>8 else g
            for x in np.where(M2[y])[0]:
                q=g[np.argsort(np.abs(g-x))[:4]]; a[y,x]=S[k][y,q[(x*7+y*3)%len(q)]]
        R[i]=a
    return R
def group(b,L,p):
    """묶음 전체에서 줄마다 채움 색 [(번호,판)]"""
    P=np.array(b.pals[p],float); a=np.concatenate([np.array(b.idx(i)) for i,_ in L],1); q=np.concatenate([x for _,x in L],1); d=(a!=q)&(a!=0); c=P[a]; L_=lum(c)
    if d.sum()<8: return None
    hi=np.quantile(L_[d],.8); f=np.zeros((a.shape[0],3)); ok=[]
    for y in range(len(f)):
        m=d[y]&(L_[y]>=hi*.93)
        if m.sum()>=max(2,.004*a.shape[1]): f[y]=c[y][m].mean(0); ok.append(y)
    for y in range(len(f)):
        if ok and y not in ok: f[y]=f[min(ok,key=lambda t:abs(t-y))]
    return f,c[d&(L_<=np.quantile(L_[d],.2))].mean(0)
def style(b,i,p,pl):
    """원본 글자의 줄마다 채움 색과 그림자 색"""
    P=np.array(b.pals[p],float); a=np.array(b.idx(i)); d=(a!=pl)&(a!=0); c=P[a]; L=lum(c)
    if not d.any(): return None
    ys,xs=np.where(d); hi=np.quantile(L[d],.72); lo=np.quantile(L[d],.2); f=np.zeros((a.shape[0],3)); ok=[]
    for y in range(a.shape[0]):
        m=d[y]&(L[y]>=hi*.92)
        if m.sum()>=2: f[y]=c[y][m].mean(0); ok.append(y)
    for y in range(a.shape[0]):
        if ok and y not in ok: f[y]=f[min(ok,key=lambda q:abs(q-y))]
    g=f.copy()
    for y in range(1,len(f)-1): g[y]=(f[y-1]+2*f[y]+f[y+1])/4
    return g,c[d&(L<=lo)].mean(0),(xs.min(),xs.max()+1,ys.min(),ys.max()+1)
def put(b,i,text,p,pl,fn='serif',size=13,sl=0,sh=((1,1),),fill=None,shc=None,box=None,cy=None,al='c',x=None,track=0,gap=.32,rows=None,used=None,amp=1.25,gradual=True,spread=0,xoff=0,grp=None):
    P=np.array(b.pals[p],float); h,w=pl.shape; st=style(b,i,p,pl); out=pl.copy()
    if not text.strip(): return out
    f,s,bb=st if st else (np.full((h,3),255.),np.zeros(3),(2,w-2,1,h-1))
    if grp: f,s=grp
    if fill is not None: f=np.linspace(fill[0],fill[1],h) if len(fill)==2 else np.tile(np.array(fill,float),(h,1))
    if shc is not None: s=np.array(shc,float)
    x0,x1=box or (2,w-2); ex=max([0]+[q[0] for q in sh]); ey=max([0]+[q[1] for q in sh])
    parts=text if isinstance(text,(list,tuple)) else [(text,None)]
    a=mask(text,fn,size,x1-x0-ex,sl,track,gap,spread); a=np.clip(a*amp,0,1); H,W=a.shape
    c=(bb[2]+bb[3])/2 if cy is None else cy
    y=int(round(c-(H+ey)/2)); mid=(bb[0]+bb[1])/2 if al=='o' else (x0+x1)/2
    X=x if x is not None else x0 if al=='l' else x1-W-ex if al=='r' else int(round(mid-(W+ex)/2)); X=max(x0,min(X,x1-W-ex))+xoff
    T=np.zeros((h,w)); S=np.zeros((h,w))
    def stamp(D,dx,dy):
        for yy in range(H):
            Y=y+dy+yy
            if not 0<=Y<h: continue
            for xx in range(W):
                q=X+dx+xx
                if 0<=q<w and a[yy,xx]>D[Y,q]: D[Y,q]=a[yy,xx]
    stamp(T,0,0)
    for dx,dy in sh: stamp(S,dx,dy)
    U=sorted(used or range(1,16)); C=P[U]
    for yy in range(h):
        if rows and not rows[0]<=yy<rows[1]: continue
        for xx in range(w):
            t,sv=T[yy,xx],S[yy,xx]
            if t<.12 and sv<.12: continue
            o=pl[yy,xx]
            if o==0:
                if max(t,sv)<.38: continue
                col=s*(1-t)+f[yy]*t if sh else f[yy]
            else: col=P[o]*(1-sv)+s*sv; col=col*(1-t)+f[yy]*t
            out[yy,xx]=U[int((((C-col)*(.55,.75,.35))**2).sum(1).argmin())]
    return out
def pack(b,i,a):
    w,h,bp,l=b.T[i]; f=np.asarray(a,np.uint8).ravel(); r=(f[0::2]<<4|f[1::2]).tobytes() if bp==4 else f.tobytes(); return r.ljust(l,b'\0')
