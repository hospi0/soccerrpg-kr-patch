# -*- coding: utf-8 -*-
"""대사 쪽 조판(폭 단위 = 8점). 한글 2 · 공백·숫자·영문·쉼표류 1."""
import sys,json,re,os
sys.path[:0]=['tools','work']
from units import flat
from mkq import q
NW=16
HALF=set(' ,.!?:;0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz%+-*/()\'"&=')
SQ=re.compile('([…~♥♪」』】)])[ ](?! )')   # 반각 , . ! ? 는 뒤 반각 공백까지 합쳐 전각 부호 한 칸과 같다
def squeeze(t,mark=''):
    t=''.join(x if x.startswith('{') else SQ.sub(lambda m:m[1]+mark,x) for x in re.split(r'(\{\w+\})',t))
    return t
def load():
    I=json.load(open('work/jpid.json',encoding='utf-8')); T={}
    for i in range(1,16):
        for l in open(f'trans/fdt/{i:02}.txt',encoding='utf-8'):
            a,_,b=l.rstrip('\n').partition(' '); T[int(a)]=b.strip()
    S=dict(l.rstrip('\n').split('\t') for l in open('trans/speaker.tsv',encoding='utf-8'))
    return I,T,S
def wd(s): return sum(NW if x.startswith('{') else sum(1 if c in HALF else 2 for c in x) for x in re.split(r'(\{\w\})',s))
def wrap(t,W):
    out=[]; cur=''
    for tok in re.findall(r'\x02|[^ \x01\x02]+[ \x01]?|[ \x01]',t):
        if tok=='\x02': out.append(cur.rstrip()); cur=''; continue
        w=tok.rstrip(' \x01'); sp=' ' if tok.endswith(' ') else ''
        if wd(cur+w)>W and cur: out.append(cur.rstrip()); cur=''
        while wd(w)>W:
            if set(w)-set('♥」'): return None
            k=W//2; out.append(w[:k]); w=w[k:]
        cur+=w+sp
    if cur.strip(): out.append(cur.rstrip())
    return out
def compose(src,I,T,S):
    if src.startswith('<?100>'): return ([],T[I[q(src.replace('\n\u3000','').replace('\n',''))]]),False   # 앞줄은 개발용 파일 이름 찌꺼기
    x=flat(src); s,_,b=x.rpartition('/') if '/' in x else (None,'',x)
    t=T[I[q(b)]]
    lines=[]
    if s is not None: lines.append('　'+S[s] if s else '')
    if '|' in t:
        p=[squeeze(a) for a in t.split('|')]; n=len(p)-2
        return lines+p[:n]+['　'+a for a in p[n:]],True
    op=b.startswith('「'); cl=b.endswith('」')
    if op and not t.startswith('「'): t='「'+t
    if cl and not t.endswith('」'): t+='」'
    return (lines,t),False
def layout(src,h,I,T,S,maxw=36,ow=30,wide=False):
    """h=원본 머리 높이(8점). 돌려줌 (줄 목록, 폭(8점))"""
    if not src.strip('　\n'): return None,0
    r,ch=compose(src,I,T,S)
    if ch: return r,max(map(wd,r))
    head,t=r; t=squeeze(t,'\x01'); t=re.sub('」[\x01 ]?(?=「)','」\x02',t)
    q0=t[0] in '「『' ; body=t[1:] if q0 else t
    nl=min(h//2,len(src.rstrip('\u3000\n').split('\n')))
    if wide: nl=1; body=body.replace('\n',' ')
    for L,mw in [(h//2,ow)] if wide else [(k,ow) for k in range(nl,h//2+1)]+[(k,maxw) for k in range(nl,h//2+1)]+[(max(3,h//2),maxw),(4,maxw),(4,38)]:
        for W in ([mw] if wide else range(6,mw+1,2)):
            z=wrap(body,W-2)
            if z and len(z)+len(head)<=L:
                out=head[:]
                for i,l in enumerate(z): out.append((t[0] if q0 and i==0 else '' if l[0]=='「' else '　')+l)
                if max(map(wd,out))<=mw: return out,max(map(wd,out))
    return None,-1
