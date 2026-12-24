# -*- coding: utf-8 -*-
"""메뉴 글 삽입: work/un/FBAPIxx.PAK → work/new/FBAPIxx.PAK(풀린 것)"""
import sys,re,struct,os,json; sys.path[:0]=['tools']
from mtr import *; from menu import analyze
import glyph; from glyph import code,HF,AN,SP,KANA
DELTA=__import__('struct').unpack('>I',open('work/un/FBAPI05S.PAK','rb').read()[0x40:0x44])[0]-__import__('struct').unpack('>I',open('work/un/FBAPI05.PAK','rb').read()[0x40:0x44])[0]
D5,D5S=[open('work/un/FBAPI05%s.PAK'%x,'rb').read() for x in('','S')]; U=lambda d,o:struct.unpack_from('>I',d,o)[0]
SKIP=('01','03','20','24','27','31','36','37','39','40','42','43')
HALFW=re.compile('아시아오세아니아|아시아|오세아니아|아메리카|아메리칸|아프리카')
def spc(g): return 0x8ffd if g[0]=='B' else 0x6ffd if g=='0F' else SP
def words(f,t,src,T):
    """번역문 → u16 목록. src=원래 u16"""
    S=KIND[f]=='S'; g=f[5:-4]; k='S' if S else 'B'; hb=0x7000 if S else 0x8000
    st=tx(src,T); out=[]
    # § 인자: 글자 → 원래 값
    P={}
    for i,x in enumerate(src[:-1]):
        if S and x==0xfffc: P[tx([src[i+1]],T)]=src[i+1]
    H=set()
    halfsrc=('‹' in st or '«' in st)
    kana=[x&0xfff for x in src if (0x7000<=x<0x8000 or 0x8000<=x<0x9000) and x not in(0x8000,0x8ffd)]
    if halfsrc and kana and all(x<202 for x in kana) and any(x>=36 for x in kana) and '|' not in t and '§' not in t:
        allh=all(0x7000<=x<0x9000 for x in src if x<0xf000)
        if t.replace(' ','') and all(c in HF or c in AN or c==' ' for c in t) and (allh or t=='남아프리카'): H=set(range(len(t)))
        else:
            for m in HALFW.finditer(t): H|=set(range(*m.span()))
    if halfsrc:
        for m in re.finditer('«([0-9A-Z％]+)»|‹([0-9A-Z％]+)›',st):
            w=m[1] or m[2]
            for n in re.finditer(re.escape(w),t): H|=set(range(*n.span()))
    i=0
    while i<len(t):
        c=t[i]
        if c=='{': out.append(0x4000+int(t[i+1])); i+=3; continue
        if c=='§': out+=[0xfffc,P[t[i+1]]]; i+=2; continue
        if c=='|': out.append(0xfffe)
        elif c=='¤': out.append(0xfffd)
        elif c==' ': out.append(0x8ffd if not S else 0x6ffd if g=='0F' else SP)
        elif i in H: out.append(hb|(AN[c] if c in AN else 210 if c=='％' else HF[c]))
        else: out.append(code(k,c,f))
        i+=1
    return out
def anal(f0):
    """analyze 결과에서 가짜 표(글 구역 안에 걸치는 것)를 뺀다"""
    _,_,_,res,P,tabs=analyze(f0); In=set()
    for a,q,t in items(f0)[3]: In.update(range(a,q+1))
    good=[]
    for A,m,k in sorted(tabs,key=lambda x:-x[1]):
        if any(x in In for x in range(A,A+m)):
            m2=0
            while A+m2 not in In: m2+=1
            if m2<3: continue
            m=m2
        good.append((A,m,k)); In.update(range(A,A+m))
    P={x:[o for o in L if o//2 not in In and o//2+1 not in In] for x,L in P.items()}
    return res,{x:L for x,L in P.items() if L},good
def build(f):
    d,v,T,I=items(f); d=bytearray(d); S=KIND[f]=='S'; g=f[5:-4]; rep=[]
    E={a:(q,words(f,t,v[a:q],T)) for a,q,t in I if t}
    put=lambda a,w: struct.pack_into('>%dH'%len(w),d,a*2,*w)
    if not S:
        for a,(q,w) in E.items():
            n=q-a
            if len(w)>n: rep.append((f,hex(a*2),n,len(w))); continue
            src=v[a:q]; tail=0
            while src and src[-1-tail]==0xfffe: tail+=1
            sent=0xfffe in src or w[-1] in(0x77,0xcf,0xd1)
            w=w+[0xfffe]*0
            if sent: w=w+[0x8ffd]*(n-len(w)-tail)+[0xfffe]*tail if n-len(w)>=tail else w+[0xfffe]*(n-len(w))
            put(a,w+[0xffff]*(n+1-len(w)))
        return d,rep
    f0='FBAPI05.PAK' if g=='05S' else f; AD=0x06060000
    if g=='05S':
        d0=open('work/un/FBAPI05.PAK','rb').read(); _,_,T,I=items(f0)
        for a,q,t in I: assert d0[a*2:q*2]==bytes(d[a*2:q*2]),hex(a*2)
        E={a:(q,words(f0,t,v[a:q],T)) for a,q,t in I if t}; AD+=DELTA
    res,P,tabs=anal(f0); R=[a for a,q,t in res]
    ref={}      # 시작 → [(종류, 자리, 밑)]
    for A,m,k in tabs:
        b=R[k]-v[A]
        for i in range(m): ref.setdefault(b+v[A+i],[]).append(('t',A+i,b))
    base={R[k]-v[A] for A,m,k in tabs}; pin=set()
    for x,os_ in P.items():
        if x in base: pin.add(x)
        for o in os_:
            if g[:2]=='05' and U(D5,o)+DELTA!=U(D5S,o): continue   # 우연히 주소처럼 보이는 값
            assert U(d,o)==AD+x*2; ref.setdefault(x,[]).append(('p',o,0))
    runs=[]
    for a,q,t in I:
        if runs and a==runs[-1][-1][1]+1: runs[-1].append((a,q,t))
        else: runs.append([(a,q,t)])
    def setref(a,new):
        for k,o,b in ref[a]:
            if k=='t':
                assert 0<=new-b<0x8000,(f,hex(a*2)); struct.pack_into('>H',d,o*2,new-b)
            else: struct.pack_into('>I',d,o,AD+new*2)
    def full(a,q):          # 원래 뒤쪽 빈 줄 수 지킴
        w=list(E[a][1]) if a in E else list(v[a:q]); src=v[a:q]; tl=0
        while tl<len(src) and src[-1-tl]==0xfffe: tl+=1
        hv=0
        while hv<len(w) and w[-1-hv]==0xfffe: hv+=1
        return w+[0xfffe]*max(0,tl-hv)
    free=[]; units=[]
    for r in runs:
        ok=[a in ref for a,_,_ in r]
        if g=='0F':
            # 참조 없는 글은 앞 글에 딸려 간다(FFFF 세기)
            if not ok[0] or any(t is None for _,_,t in r):
                for a,q,t in r:
                    if a in E:
                        w=full(a,q)
                        if len(w)>q-a: rep.append((f,hex(a*2),q-a,len(w)))
                        else: put(a,w+[0xffff]*(q+1-a-len(w)))
                continue
            us=[]
            for x,k in zip(r,ok):
                if k: us.append([x])
                else: us[-1].append(x)
        else:
            us=[[x] for x,k in zip(r,ok) if k and x[2]]
            for (a,q,t),k in zip(r,ok):
                if k or t is None: continue
                w=full(a,q)
                if len(w)>q-a: rep.append((f,hex(a*2),q-a,len(w)))
                else: put(a,w+[0xffff]*(q+1-a-len(w)))
        for u in us:
            lo,hi=u[0][0],u[-1][1]+1
            w=[]
            for a,q,t in u: w+=full(a,q)+[0xffff]
            units.append((max([b for k,_,b in ref[lo] if k=='t'] or [0]),lo,w))
            if free and free[-1][1]==lo: free[-1][1]=hi
            else: free.append([lo,hi])
    old=sum(b-a for a,b in free); done={}
    for a,b in free: put(a,[0xffff]*(b-a))
    # 표 밑자리(=첫 글 자리)와, 참조 없는 글이 뒤따르는 글은 원래 자리에 못박는다
    for r in runs:
        for x,y in zip(r,r[1:]):
            if g!='0F' and x[0] in ref and y[0] not in ref and y[2] is not None: pin.add(x[0])
    PN=[u for u in units if u[1] in pin]; units=[u for u in units if u[1] not in pin]; ps=sorted(u[1] for u in PN)
    for mn,lo,w in sorted(PN,key=lambda u:u[1]):
        s=next(s for s in free if s[0]<=lo<s[1]); lim=min([p for p in ps if p>lo]+[s[1]])
        if lo+len(w)>lim: rep.append((f,'못박은 글 넘침 %x'%(lo*2),lim-lo,len(w))); continue
        put(lo,list(w)); i=free.index(s); free[i:i+1]=[x for x in([s[0],lo],[lo+len(w),s[1]]) if x[1]>x[0]]
    # 같은 글은 한 벌만, 나머지는 큰 것부터 가장 알맞은 틈에
    need={}
    for mn,lo,w in units: need.setdefault(tuple(w),[]).append((mn,lo))
    tot=sum(map(len,need))
    first=[]                      # 자리가 없던 글은 맨 앞 차례로 올려 다시 배치
    for attempt in range(40):
        fr=[list(x) for x in free]; plan=[]; left=[]
        for w,L in sorted(need.items(),key=lambda x:(x[0] not in first,-max(m for m,_ in x[1]),-len(x[0]))):
            mn=max(m for m,_ in L); c=[s for s in fr if s[1]-max(s[0],mn)>=len(w)]
            if not c: left.append((L[0][1],w)); continue
            s=min(c,key=lambda s:s[1]-s[0])
            if s[0]<mn: fr.append([s[0],mn]); s[0]=mn
            plan.append((w,L,s[0])); s[0]+=len(w)
        if not left: break
        first+=[w for _,w in left if w not in first]
    free=fr
    for w,L,at in plan:
        for _,lo in L: setref(lo,at)
        put(at,list(w))
    print(f,'자리',old,'필요',tot,'남음',sum(b-a for a,b in free))
    for lo,w in left: rep.append((f,'갈 곳 없음 %x'%(lo*2),0,len(w)))
    if g[:2]=='05':
        L=[l.strip() for l in open('trans/link.txt',encoding='utf-8') if l.strip()]
        o=0x22424
        while struct.unpack_from('>H',d,o)[0]!=0x38: o+=2   # サ
        for i,n in enumerate(L):
            assert len(n)<=8; struct.pack_into('>8H',d,o+i*16,*([AN[c] if c in AN else KANA[c] for c in n]+[0xfffd]*(8-len(n))))
        # 공백: SP 는 글자 없이, 폭은 반
        assert d[0x1c448:0x1c44c]==bytes.fromhex('2fe66ef3')
        c=[0x644d,0x900b,0x3400,0x8d08,0xe000,0x9308,0x633d,0x3430,0x8d03,0xd303,0x3430,0x8b01,0x000b,0x0009,0,0]
        body=struct.pack('>21H',*asm_isvis()); d[0x1c448:0x1c448+42]=body
        assert d[0x1c8ea:0x1c8ee]==bytes.fromhex('31cc6c1f'); d[0x1c8ea:0x1c8ee]=bytes.fromhex('41213c1c')
        # 초록 설명 창(0x06081380)도 빈칸은 반 칸만 나아감: 0x214f0~0x21513 18명령 자리에 다시 씀
        assert d[0x214f0:0x214f4]==bytes.fromhex('62e3319c') and d[0x2150e:0x21514]==bytes.fromhex('319c22111ec6')
        d[0x214f0:0x21514]=struct.pack('>18H',*asm_help())
    return d,rep
def asm_isvis():
    """R4=코드 → R0: 0=안 그림(SP·FFFD·8000), -1=그림. 자리 0x0607C448(4 배수), 42바이트"""
    return [0x644d,        # 0 extu.w r4,r4
            0x930f,        # 2 mov.w @(0x24),r3  = SP    (pc=2+4 → +15*2=0x24)
            0x3430,        # 4 cmp/eq r3,r4
            0x8d08,        # 6 bt/s 0x1a
            0xe000,        # 8 mov #0,r0
            0x930c,        # a mov.w @(0x26),r3  = 8000  (a+4+24=0x26)
            0x633d,        # c extu.w r3,r3
            0x3430,        # e cmp/eq r3,r4
            0x8903,        # 10 bt 0x1a
            0xd306,        # 12 mov.l @(0x2c),r3 = 0000FFFD(원래 상수)  ((12+4)&~3=14 → +6*4=0x2c)
            0x3430,        # 14 cmp/eq r3,r4
            0x8900,        # 16 bt 0x1a
            0xe0ff,        # 18 mov #-1,r0
            0x000b,        # 1a rts
            0x0009,0x0009,0x0009,0x0009,   # 1c 1e 20 22
            SP,            # 24
            0x8000,        # 26
            0x0000]        # 28 (2a = 8000, 2c = 0000FFFD 원래 상수)
def asm_help():
    """R8=글 자리, R14+0/4/8/12=왼·오·오·왼 x, R12=글자 수. SP=1000=125*8 이면 8, 아니면 16 나아감"""
    assert SP==1000
    return [0x6285,0xe17d,0x4108,0x4100,   # mov.w @r8+,r2 · mov #125,r1 · shll2 r1 · shll r1
            0x3210,0xe310,0x8b00,0xe308,   # cmp/eq r1,r2 · mov #16,r3 · bf +1 · mov #8,r3
            0x85e0,0x303c,0x81e0,0x81e6,   # x왼 → @0,@12
            0x85e2,0x303c,0x81e2,0x81e4,   # x오 → @4,@8
            0x7c01,0x1ec6]                 # 글자 수+1
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); os.makedirs('work/new',exist_ok=True); n=0
    for f in JJ:
        if f[5:7] in SKIP: continue
        d,rep=build(f); n+=len(rep)
        for r in rep[:12]: print(r)
        if f[5:7] in('05','38'):
            import panel; panel.put(d,f)
        open('work/new/'+f,'wb').write(d)
    print('문제',n)
