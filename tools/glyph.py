# -*- coding: utf-8 -*-
"""한글 칸 배정. S=SPRFONT(1006칸) B=RPG 메뉴 글꼴(635칸) HALF=8점 폭(211칸). 한 번 정한 배정은 work/glyph.json → trans/glyph.json 에 얼려 둔다"""
import sys,json,os,re; sys.path[:0]=['tools']
from sylset import BASE,EXTRA,CODES
SP=1000   # S 글꼴의 빈 글자(전각 공백)
KANA=dict(zip(BASE,CODES)); HF=dict(KANA); HF.update(zip(EXTRA,range(117,122)))
AN={c:i for i,c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')}
SYM={'S':{' ':SP,'(':0xd9,')':0xda,',':0x76,'、':0x76,'.':0x77,'·':0x78,'…':0xcf,'「':0xd1,'」':0xd2,'！':0xd8,'％':0xca,'？':0xdc,'～':0xcb,'/':0xdb,'―':0xcc,'♥':0xce,'e':0x3ec,'k':0x3ed},
     'B':{'(':0xcd,')':0xce,',':0x76,'.':0x77,'·':0x78,'…':0xd0,'「':0x1f2,'」':0x1f3,'！':0xd1,'％':0xd2,'？':0xcf,'―':0xca}}
P='trans/glyph.json'
G=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {'S':{},'B':{}}
def code(k,c,f=''):
    if c in KANA: return KANA[c]
    if c in AN: return AN[c]
    if c in SYM[k]: return SYM[k][c]
    return G[k][c] if k=='S' else G['B'][f][c]
BTN=('받','침')   # 이름 입력판 단추
def assign():
    from mtr import JJ,KIND,items
    from extra import MORE
    need={}
    for f in JJ:
        k='S' if KIND[f]=='S' else f
        for a,q,t in items(f)[3]:
            if t: need.setdefault(k,set(BTN)).update(c for c in t if '가'<=c<='힣')
    for k,m in MORE.items(): need.setdefault(k,set(BTN)).update(c for c in m if '가'<=c<='힣')
    for k,n in need.items():
        S=k=='S'; T=G['S'] if S else G['B'].setdefault(k,{}); lim=(0xdd,1006) if S else (0xd3,635)
        used=set(T.values())|set(SYM['S' if S else 'B'].values()); free=[i for i in range(*lim) if i not in used]
        for c in sorted(n-set(KANA)-set(T)): T[c]=free.pop(0)
        print(k,'배정',len(T),'남은 칸',len(free))
    json.dump(G,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
if __name__=='__main__': assign()
