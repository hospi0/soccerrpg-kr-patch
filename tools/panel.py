# -*- coding: utf-8 -*-
"""이름 입력판: 판 두 장(한글1·한글2)에 114자, 나머지 47자는 «받침» 단추로 돌려 가며 바꾼다. 38(감독·아들 이름)과 05·05S(연계 이름)가 같은 구조"""
import sys,struct,collections; sys.path[:0]=['tools']
from sylset import BASE; import glyph
from glyph import KANA
NOIN='덜룬블불벨렌글'   # 나라·연계 이름에만 쓰는 글자(입력 불가)
def plan():
    S=set(BASE); op=lambda c:chr(ord(c)-(ord(c)-0xAC00)%28)
    G=collections.defaultdict(list)
    for c in sorted(BASE):
        if op(c)!=c and op(c) in S: G[op(c)].append(c)
    out=[]; use=[]
    for b,L in sorted(G.items(),key=lambda x:(-len(x[1]),x[0])):
        if len(out)>=47: break
        L=L[:47-len(out)]; out+=L; use.append((b,L))
    pairs=[]; use=[(b,L) for b,L in use if L[0] not in NOIN]
    for b,L in use:
        ch=[b]+L
        for x,y in zip(ch,L+[b]): pairs.append((KANA[x],KANA[y]))
    pan=sorted(S-set(out)); return pan,pairs,use
def put(d,f):
    k='S' if '05' in f else 'B'; base=0x22708 if k=='S' else 0x17752   # 첫 줄 머리 0x8000
    pan,pairs,use=plan(); assert len(pan)==114 and len(pairs)<=71,(len(pan),len(pairs))
    g=lambda o:struct.unpack_from('>H',d,o)[0]
    assert g(base)==0x8000 and g(base+2)==0x7b,(f,hex(g(base)),hex(g(base+2)))
    b1,b2=(glyph.code(k,'받',f),glyph.code(k,'침',f)) if k=='S' else (0xcb,0xcc)
    it=iter(pan)
    for p in (0,1):
        for r in range(6):
            for c in range(1,11):
                o=base+(p*66+r*11+c)*2; x=g(o)
                if (r,c) in((4,9),(4,10)): assert x==0xcb+c-9,hex(x); v=[b1,b2][c-9]
                elif (r,c)==(5,10): v=0x8000; assert x==0x75
                else: v=KANA[next(it)]
                struct.pack_into('>H',d,o,v)
    assert next(it,None) is None
    t1,t2=(0x22894,0x22960) if k=='S' else (0x178de,0x179aa)
    assert g(t1)==0x84 and g(t2-4)==0xffff,(hex(g(t1)),hex(g(t2-4)))
    e=t2
    while g(e)!=0xffff: e+=2
    w=[x for p in pairs for x in p]+[0xffff]; assert len(w)*2<=e+2-t1,(len(w)*2,e+2-t1)
    struct.pack_into('>%dH'%len(w),d,t1,*w)
    # «침» 단추도 같은 표를 읽게 · S 는 단추 글자 번호가 다르다
    n=0
    AD=0x06060000+(__import__('build_menu').DELTA if '05S' in f else 0)
    for o in range(0,len(d)-3,2):
        if struct.unpack_from('>I',d,o)[0]==AD+t2: struct.pack_into('>I',d,o,AD+t1); n+=1
    assert n==1,(f,n)
    if k=='S':
        for o,old,new in((0x13b4c,0xcb,b1),(0x13c10,0xcc,b2)): assert g(o)==old; struct.pack_into('>H',d,o,new)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); p,q,u=plan(); print(''.join(p)); print(len(q),u)
    for f in('FBAPI05.PAK','FBAPI05S.PAK','FBAPI38.PAK'): put(bytearray(open('work/un/'+f,'rb').read()),f); print(f,'ok')
