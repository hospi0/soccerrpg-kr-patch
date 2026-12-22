# -*- coding: utf-8 -*-
"""그림·메뉴·글꼴을 디스크 파일에 합침 → work/fin/<파일>. 사본은 원본 바이트로 찾아 전부 바꿈"""
import sys,os,struct,pickle,hashlib; sys.path[:0]=['tools','work','trans']
import multiprocessing as mp
A=pickle.load(open('work/cont.pkl','rb'))
def collect():
    import t1,special,draw
    P={}; bad=[]
    def add(src,off,o,n):
        if o==n: return
        P.setdefault(o,[]).append((src,off,n))
    for b,i,q,a in t1.render():
        o=b.o[i]; w,h,bp,l=b.T[i]; add(b.file,o,b.x[o:o+l],draw.pack(b,i,a))
    for s in special.items(): add(*s)
    return P
def enc1(b,F,effort):
    import lzw; r=lzw.enc(b,effort); return struct.pack('>I',0x80000000|F)+r[4:]
def job(t):
    k,raw,F,room=t; h=hashlib.md5(raw).hexdigest(); c='work/cache/%s_%x'%(h,F)
    if os.path.exists(c): return k,open(c,'rb').read()
    r=enc1(raw,F,48)
    if len(r)>room: r=enc1(raw,F,5000)
    open(c,'wb').write(r); return k,r
def main():
    os.makedirs('work/fin',exist_ok=True); os.makedirs('work/cache',exist_ok=True)
    cur={k:bytearray(v) for k,v in A.items()}
    for f in os.listdir('work/new'):
        n=open('work/new/'+f,'rb').read(); k=f if f in A else f+'#0'; o=A[k]
        if len(n)<len(o): n+=o[len(n):]
        cur[k]=bytearray(n); print(f,'커짐',len(n)-len(o)) if len(n)!=len(o) else None
    P=collect(); print('그림 바꿀 것',len(P)); used=0; conflict=[]
    for o,L in P.items():
        S={n for _,_,n in L}; own={(s,f):n for s,f,n in L}
        plain=len(set(o))<4 or len(o)<64
        for k,x in A.items():
            p=x.find(o)
            while p>=0:
                n=own.get((k,p)) or (None if plain else L[0][2])
                if n and p%2==0:
                    if len(S)>1 and (k,p) not in own: conflict.append((k,p,len(S)))
                    if cur[k][p:p+len(o)]==o: cur[k][p:p+len(o)]=n; used+=1
                    elif cur[k][p:p+len(o)]!=n:
                        q=cur[k].find(o)
                        if q>=0: cur[k][q:q+len(o)]=n; used+=1; print('옮겨진 자리',k,hex(p),hex(q))
                        else: print('겹침',k,hex(p),len(o))
                p=x.find(o,p+2)
    print('바꾼 자리',used,'여러 뜻',conflict[:10],len(conflict))
    # 글꼴 사본
    for f,gs in (('SPRFONT.DAT',128),('SFONT.BC4',128),('HSFONT.BC4',64)):
        o,n=A[f],bytes(cur[f])[:]; hit={}
        G=[(i,o[i*gs:i*gs+gs],n[i*gs:i*gs+gs]) for i in range(len(o)//gs) if o[i*gs:i*gs+gs]!=n[i*gs:i*gs+gs]]
        for k,x in A.items():
            if k==f: continue
            for i in (G[20][0],G[60][0],G[100][0]):
                g=o[i*gs:i*gs+gs]; p=x.find(g)
                while p>=0:
                    if len(set(g))>3: hit.setdefault((k,p-i*gs),0); hit[k,p-i*gs]+=1
                    p=x.find(g,p+1)
        for (k,b),c in hit.items():
            if c<2 or b<0 or k=='FONTOPT.DAT' or (k[:6]=='ENDING' and f[0]=='S'): continue   # 엔딩은 이름용 반각만
            m=0
            for i,g,nn in G:
                q=b+i*gs
                if cur[k][q:q+gs]==g: cur[k][q:q+gs]=nn; m+=1
            print('글꼴 사본',f,k,hex(b),c,'바꾼 글자',m)
    pickle.dump({k:bytes(v) for k,v in cur.items()},open('work/cur.pkl','wb'))
    # 되묶기
    import disc; D=disc.Disc(); T=[]; info={}
    ch=[k for k in A if bytes(cur[k])!=A[k]]; print('바뀐 조각',len(ch))
    from cmb import dec1
    for k in ch:
        if '#' in k or '@' in k:
            s='#' if '#' in k else '@'; f,p=k.split(s); p=int(p,16); b=D.rd(f); h=p+(4 if s=='@' else 0); F=struct.unpack_from('>I',b,h)[0]&0x7fffffff; x,e=dec1(b,h)
            sib=sorted(int(q.split(s)[1],16) for q in A if q.startswith(f+s)); nx=[q for q in sib if q>p]
            end=nx[0] if nx else (len(b)+2047)//2048*2048
            info[k]=(f,h,e,end,len(b)); T.append((k,bytes(cur[k]),F+(len(cur[k])-len(A[k]))//2,min(e,end)-h))
    out={}
    with mp.Pool(14) as pool:
        for k,r in pool.imap_unordered(job,sorted(T,key=lambda t:-len(t[1]))): out[k]=r
    files={}
    for k in ch:
        if k in A and k not in info: files[k]=bytearray(cur[k]); continue
        f,h,e,end,n=info[k]; r=out[k]; b=files.setdefault(f,bytearray(D.rd(f)))
        x,_=dec1(r,0); assert x[:len(cur[k])]==bytes(cur[k]),k
        if len(r)>e-h: print('커짐',k,e-h,'→',len(r),'여유',end-h, '★넘침' if len(r)>end-h else '')
        if h+len(r)<=end:
            if h+len(r)>len(b): b+=bytes(h+len(r)-len(b))
            b[h:max(e,h+len(r))]=r+bytes(max(0,e-h-len(r)))
    for f,b in files.items(): open('work/fin/'+f,'wb').write(b)
    print('파일',len(files),[(f,len(b)-len(D.rd(f))) for f,b in files.items() if len(b)!=len(D.rd(f))])
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
