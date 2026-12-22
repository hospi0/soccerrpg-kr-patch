# -*- coding: utf-8 -*-
"""메뉴 번역 적재: items(f) → [(시작 단어, 끝 단어(FFFF), 번역)] · 번역 없는 글은 None"""
import re,json,sys,glob,os; sys.path[:0]=['tools']
from pools2 import *
from punct import squeeze
JJ=json.load(open('work/menu.json',encoding='utf-8'))
def tr():
    V={}
    for l in open('work/menu_v.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if ' ' in l: i,t=l.split(' ',1); V[int(i)]=t
    K={}
    for p in '12345':
        for l in open('trans/menu/%s.txt'%p,encoding='utf-8'):
            l=l.rstrip('\n')
            if not l.strip(): continue
            i,t=l.split(' ',1); i=int(i); s=V[i]; tail=None
            if '=>' in t: tail,t=t.split('=>')
            K[s]=(tail,t)
    A={}
    for l in open('trans/menu/add.txt',encoding='utf-8'):
        f,a,t=l.rstrip('\n').split(' ',2); A.setdefault('FBAPI%s.PAK'%f,{})[int(a,16)//2]=t
    return K,A
KT,AT=tr()
# 줄임(원래 길이에 맞추는 짧은 번역) : trans/menu/short.txt  «묶음 주소 번역»
SH={}
if os.path.exists('trans/menu/short.txt'):
    for l in open('trans/menu/short.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l and l[0]!='#':
            f,a,t=l.split(' ',2); SH[('FBAPI%s.PAK'%f,int(a,16)//2)]=t
# 같은 원문이면 어느 묶음에서나 같은 짧은 번역
SK={}
for (g,a),t in SH.items():
    hit=[x for x in JJ[g]['s'] if x[0]==a*2]
    if hit: SK[re.sub('[«»‹›]','',hit[0][2]).rstrip('|')]=t
    elif a not in AT.get(g,{}): sys.exit('short 자리 틀림 %s %x'%(g,a*2))
SW={}
if os.path.exists('trans/menu/swap.txt'):
    for l in open('trans/menu/swap.txt',encoding='utf-8'):
        l=l.rstrip('\n')
        if l and l[0]!='#': a,b=l.split('=>'); SW[a]=b
def norm(t): return squeeze(t) if t else t
def items(f):
    d,v=load(f); T=SPR if KIND[f]=='S' else RPG; out={}
    g=f.replace('05S','05')
    for a,q,t,p in JJ[f]['s']:
        a//=2;q//=2; key=t.rstrip('|')
        if key in KT:
            tail,k=KT[key]
            if tail:
                n=len(re.sub('[‹›«»]','',tail))+len(t)-len(key); a=q-n
                assert re.sub('[‹›«»]','',tx(v[a:q],T).rstrip('|'))==re.sub('[‹›«»]','',tail),(f,t)
            out[q]=(a,SK.get(re.sub('[«»‹›]','',key),SK.get(tail,k)))
        elif not re.fullmatch('[«»0-9A-Z％ー~～/]*',key): out[q]=(a,None)
    for a,t in AT.get(g,{}).items():
        e=a
        while v[e]!=0xffff: e+=1
        out[e]=(a,t.rstrip('|'))
    return d,v,T,[(a,q,norm(SW.get(SH.get((g,a),t),SH.get((g,a),t)))) for q,(a,t) in sorted(out.items())]
ln=lambda t:len(re.sub(r'\{\d\}','X',t))
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); seen=set(); tot=0
    for f in JJ:
        if f[5:7] in('01','03','20','24','27','31','36','37','39','40','42','43') or f=='FBAPI05S.PAK': continue
        d,v,T,I=items(f); n=o=0
        for a,q,t in I:
            if t is None: print('  번역 없음',f,'%x'%(a*2),tx(v[a:q],T)[:60]); continue
            n+=1
            if ln(t)>q-a:
                o+=1
                if f[5:7] not in('05','0F','0C','11','49') and (t not in seen): seen.add(t); print(f[5:7],'%x'%(a*2),q-a,ln(t),t); tot+=1
        print('##',f,n,'넘침',o)
    print(tot)
