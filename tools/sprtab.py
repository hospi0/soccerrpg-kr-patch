# -*- coding: utf-8 -*-
"""그림 파일 안의 크기 표: [폭/8<<8|높이, 0, 길이/32] 연속"""
import struct,pickle,sys
def ok(a,z,u):
    w,h=a>>8,a&255
    return 0 if not(1<=w<=63 and 4<=h<=255 and z in(0,32)) else 4 if z==0 and u==(w*h+7)//8 else 8 if z==32 and u==(w*h+3)//4 else 0
def runs(x,least=1):
    n=len(x)//2; v=struct.unpack('>%dH'%n,x[:n*2]); r=[]; i=0
    while i<n-2:
        if ok(*v[i:i+3]):
            j=i; L=[]
            while j<n-2:
                b=ok(*v[j:j+3])
                if not b: break
                L.append(((v[j]>>8)*8,v[j]&255,b,v[j+2]*32)); j+=3
            if len(L)>=least: r.append((i*2,j*2,L,v[i-1] if i else None,v[i-2] if i>1 else None)); i=j; continue
        i+=1
    return r
def bank(x,p):
    """p = 개수 워드 자리. {spr:[(위치,w,h,bpp)], pal:[위치], ptype, end}"""
    v=lambda o: struct.unpack_from('>H',x,o)[0]
    n=v(p); q=p+2; T=[]
    if not 1<=n<=300 or q+n*6+2>len(x): return None
    for i in range(n):
        a,z,u=struct.unpack_from('>3H',x,q+i*6)
        if a==0 and u==0: T.append((0,0,4,0)); continue
        b=ok(a,z,u)
        if not b: return None
        T.append(((a>>8)*8,a&255,b,u*32))
    q+=n*6; m=v(q); q+=2
    if m>140: return None
    ty=[v(q+2*i) for i in range(m)]; q+=2*m; q=(q+3)&~3; P=[]
    for t in ty: P.append(q); q+=32 if t==0 else 512
    return dict(n=n,T=T,ty=ty,P=P,data=q,size=sum(t[3] for t in T))
def px(x,o,w,h,b):
    if b==8: return [x[o+r*w:o+r*w+w] for r in range(h)]
    return [bytes(v for c in x[o+r*w//2:o+r*w//2+w//2] for v in(c>>4,c&15)) for r in range(h)]
def score(x,k,d):
    """윗줄·아랫줄이 같은 화소 비율 - 자료 시작이 맞으면 크다"""
    o=d; a=n=0
    for w,h,b,l in k['T']:
        if w>=32 and h>=16 and n<60000 and o+l<=len(x):
            R=px(x,o,w,h,b)
            for r,q in zip(R,R[1:]):
                n+=w; a+=sum(map(int.__eq__,r,q))
            # 좌우 끝이 이어지지 않아야: 첫 열과 끝 열 차이는 셈 안 함
        o+=l
    return a/n if n else 0
def banks(x):
    r=[]; done=0
    for a,b,L,p,q in runs(x,3):
        if a<done: continue
        k=bank(x,a-2)
        if not k: r.append((a-2,None)); continue
        done=k['data']; r.append((a-2,k))
    return r
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); A=pickle.load(open('work/cont.pkl','rb')); R=pickle.load(open('work/R.pkl','rb'))
    for n,x in A.items():
        if n.startswith(('MDLSTR','ARGMAP','FCOUNTRY','SIAIMAE','STADIUM','GM_','MEN','FORM','MOTION')): continue
        if n[:5]in('TMENT','LEAGU') and n[5:7] not in('0.','UE') or n.startswith('LEAGUE') and n[6]!='0': continue
        for s,k in banks(x):
            if not k: print(n,hex(s),'못 읽음'); continue
            kn=[]; o=k['data']
            for w,h,b,l in k['T']: kn.append(o); o+=l
            hit=[z[1] for z in R if z[0]==n and z[1]>=k['data']-64 and z[1]<o+64]
            d={min((h-q for q in kn),key=abs) for h in hit}
            print(n,hex(s),k['n'],'팔레트',k['ty'],'자료',hex(k['data']),'~',hex(o),'어긋남',d)
