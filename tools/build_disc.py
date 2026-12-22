# -*- coding: utf-8 -*-
"""work/fin + work/out + DEF.DAT 등 → work/T1_kr.bin (제자리, 크기 같음) 후 되읽기 검산"""
import sys,os,shutil,struct,hashlib; sys.path[:0]=['tools']
import disc,cdmode1; import multiprocessing as mp
OUT='work/T1_kr.bin'
def fx(t): return t[0],bytes(cdmode1.fix(bytearray(t[1])))
def main():
    src=disc.DIR+disc.T1; D=disc.Disc(); new={}
    for d in('work/new','work/out','work/fin'):
        for f in os.listdir(d):
            b=open(d+'/'+f,'rb').read()
            if d=='work/new' and f in('DEF.DAT','SPRFONT.DAT','SFONT.BC4','HSFONT.BC4','RENSH_CG.BIN') or d!='work/new': new[f]=b
    shutil.copyfile(src,OUT); W={}
    raw=open(src,'rb')
    def sec(l):
        if l not in W: raw.seek(l*2352); W[l]=bytearray(raw.read(2352)); 
        return W[l]
    exp={}
    root,z=D.root()
    for f,b in sorted(new.items()):
        l,n=D.F[f]; o=D.rd(f)
        if b==o: print('같음',f); continue
        slot=(n+2047)//2048*2048; assert len(b)<=slot,(f,len(b),slot); exp[f]=b
        pad=b.ljust(slot,b'\0')
        for i in range(slot//2048):
            s=sec(l+i); s[16:2064]=pad[i*2048:i*2048+2048]
        if len(b)!=n:   # 목차 크기
            hit=0
            for k in range(z//2048):
                s=sec(root+k); p=bytes(s[16:2064]).find(bytes([len(f)+2])+f.encode()+b';1')
                if p>=0: p=16+p-32; assert struct.unpack_from('<I',s,p+10)[0]==n; s[p+10:p+18]=struct.pack('<I',len(b))+struct.pack('>I',len(b)); hit+=1
            assert hit==1,(f,hit); print('목차 크기',f,n,len(b))
    J=[]
    for l,s in W.items():
        raw.seek(l*2352)
        if raw.read(2352)!=bytes(s): J.append((l,bytes(s)))
    print('바뀐 섹터',len(J),'파일',len(exp))
    with mp.Pool(14) as pool, open(OUT,'r+b') as f:
        for l,s in pool.imap_unordered(fx,J,64): f.seek(l*2352); f.write(s)
    N=disc.Disc(OUT); bad=0
    for l,n,f in D.L:
        e=exp.get(f); x=N.F[f]; assert x[0]==l
        if n>9e6 and e is None: continue
        if N.rd(f)!=(e if e is not None else D.rd(f)): print('다름',f); bad+=1
    ch={l for l,_ in J}; a=open(src,'rb'); b=open(OUT,'rb'); i=0; w=0
    while 1:
        x=a.read(2352*512); y=b.read(2352*512)
        if not x: break
        if x!=y:
            for k in range(len(x)//2352):
                if x[k*2352:k*2352+2352]!=y[k*2352:k*2352+2352] and i+k not in ch: w+=1
        i+=512
    print('되읽기 다름',bad,'범위 밖 바뀐 섹터',w,'크기 같음',os.path.getsize(src)==os.path.getsize(OUT)); assert not bad and not w
    h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest().upper(); print('원본',h(src),'패치',h(OUT))
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); main()
