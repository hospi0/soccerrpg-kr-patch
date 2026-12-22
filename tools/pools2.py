# -*- coding: utf-8 -*-
"""메뉴 글 구조 분석 v2: 이어진 문자열 구역 → 위치표(차이 무늬로 검색)·u32 포인터·FFFF 세기"""
import struct,sys,re,collections; sys.path[:0]=['tools']
from pools import MODS,KIND,load,SPR,RPG,HALF
def ok(x,n): return x<n or x in(0xfffe,0xfffc,0xfffd,0x6ffd,0x6ffc) or 0x7000<=x<0x70d3 or 0x8000<=x<0x80d3 or 0x4000<=x<0x4100
def ch(x,T):
    if x<len(T): return T[x]
    if 0x7000<=x<0x70d3: return '‹'+HALF[x-0x7000]+'›'
    if 0x8000<=x<0x80d3: return '«'+HALF[x-0x8000]+'»'
    return {0xfffe:'|',0xfffc:'§',0xfffd:'¤',0x6ffd:'¢'}.get(x,'<%x>'%x)
def tx(w,T):
    t=''.join(ch(x,T) for x in w).replace('›‹','').replace('»«','')
    return t
JP=re.compile('[ァ-ヶぁ-ん一-龥々〇]')
def good(t,w,n):
    """글다운 문자열?"""
    if any(0x7000<=x<0x9000 for x in w): return True
    k=len(JP.findall(t))
    if len(t)>=3 and k>=len(t)*.55 and not re.search('0{3}',t): return True
    return False
def regions(f):
    d,v=load(f); T=SPR if KIND[f]=='S' else RPG; n=len(T); N=len(v)
    st=[];i=0
    # 유효 문자열 [i,e) (v[e]=FFFF)
    e=N
    ends=[k for k in range(N) if v[k]==0xffff]
    S={}
    p=-1
    for q in ends:
        a=q
        while a>p+1 and ok(v[a-1],n): a-=1
        S[q]=(a,p+1); p=q
    return d,v,T,ends,S
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    only=sys.argv[1:]
    for f in MODS:
        if f=='FBAPI05S.PAK' or only and f[5:7] not in only: continue
        d,v,T,ends,S=regions(f); n=len(T); N=len(v)
        # 이어진 구역: 앞 문자열이 통째로 유효(a==p+1) 인 것이 이어지는 동안
        R=[];cur=None
        for q in ends:
            a,b=S[q]; t=tx(v[a:q],T); g=good(t,v[a:q],n)
            if a==b and cur and (g or q-a<=14):          # 앞 FFFF 바로 뒤부터 전부 유효
                cur.append((a,q,g)); continue
            if cur: R.append(cur)
            cur=[(a,q,g)] if g else None
        if cur: R.append(cur)
        for r in R:
            while r and not r[-1][2]: r.pop()
        R=[r for r in R if sum(x[2] for x in r)>=1]
        P=collections.defaultdict(list)
        for o in range(0,len(d)-3,4):
            x=struct.unpack_from('>I',d,o)[0]
            if 0x06060000<=x<0x06060000+len(d): P[(x-0x06060000)//2].append(o)
        # 위치표
        diff=collections.defaultdict(list)
        for i in range(N-2):
            a_,b_=v[i+1]-v[i],v[i+2]-v[i+1]
            if a_>0 and b_>0: diff[a_,b_].append(i)
        print('###',f,KIND[f])
        for r in R:
            s=[x[0] for x in r]; k=0; info=[]
            while k<len(s)-2:
                best=(0,)
                for i in diff.get((s[k+1]-s[k],s[k+2]-s[k+1]),[]):
                    m=3
                    while k+m<len(s) and i+m<N and v[i+m]-v[i]==s[k+m]-s[k]: m+=1
                    if m>best[0]: best=(m,i)
                if best[0]>=3: info.append((k,best[0],best[1])); k+=best[0]
                else: k+=1
            ref=[j for j,x in enumerate(s) if x in P]
            print('%x~%x 글%d 표%s 참조%s'%(s[0]*2,r[-1][1]*2+2,len(s),' '.join('[%d+%d @%x 첫값%d]'%(k,m,i*2,v[i]) for k,m,i in info),ref[:60]))
