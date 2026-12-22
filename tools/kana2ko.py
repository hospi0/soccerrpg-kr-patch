# -*- coding: utf-8 -*-
"""가타카나 외국 이름 → 한글(거센소리 표기). 겹모음·받침 ㄹ/ㄴ/ㅇ/ㅁ 처리"""
CV=dict(zip('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴ',
 '아이우에오카키크케코사시스세소타치츠테트나니누네노하히프헤호마미무메모야유요라리루레로와오가기그게고자지즈제조다지즈데드바비브베보파피프페포브'))
CB={'チィ':'치','リィ':'리','ジィ':'지','キャン':'칸','ツォ':'초','ズィ':'지','ギュ':'구','フャ':'파','ファ':'파','フィ':'피','フェ':'페','フォ':'포','フュ':'퓨','ヴァ':'바','ヴィ':'비','ヴェ':'베','ヴォ':'보','ウィ':'위','ウェ':'웨','ウォ':'오','ティ':'티','ディ':'디','トゥ':'투','ドゥ':'두','テュ':'튜','デュ':'듀',
'チャ':'차','チュ':'추','チェ':'체','チョ':'초','ジャ':'자','ジュ':'주','ジェ':'제','ジョ':'조','シャ':'샤','シュ':'슈','シェ':'셰','ショ':'쇼','ツァ':'차','ツィ':'치','ツェ':'체',
'ニャ':'냐','ニュ':'뉴','ニョ':'뇨','キャ':'캬','キュ':'큐','キョ':'쿄','ギャ':'갸','リャ':'랴','リュ':'류','リョ':'료','ミャ':'먀','ミュ':'뮤','ミョ':'묘','ヒャ':'햐','ヒュ':'휴','ヒョ':'효','ビャ':'뱌','ビュ':'뷰','ピョ':'표','イェ':'예','ヒェ':'헤'}
def addj(o,j):
    c=ord(o[-1])-0xAC00
    if '가'<=o[-1]<='힣' and c%28==0: o[-1]=chr(0xAC00+c+j); return True
    return False
def conv(s,oo='우'):
    s=s.replace('―','ー').replace('ッ',''); o=[]; i=0
    while i<len(s):
        two=s[i:i+2]; c=s[i]; nx=s[i+1:i+2]
        if s[i:i+3]=='キャン': o.append('칸'); i+=3; continue
        if i==0 and c in 'トド' and nx not in 'ラリルレロゥ': o.append('토' if c=='ト' else '도'); i+=1; continue
        if i==0 and c=='ン': o.append('안'); i+=1; continue
        if two in CB: o.append(CB[two]); i+=2; continue
        if c=='ー': i+=1; continue
        if c=='ル' and nx!='ー' and o and addj(o,8): i+=1; continue
        if c=='ル' and nx=='ー' : o.append('루'); i+=1; continue
        if c=='ン' and o:
            if addj(o,21 if nx and nx in 'カキクケコガギグゲゴ' else 4): i+=1; continue
            i+=1; continue
        if c=='ム' and o and (not nx or nx in 'バビブベボパピプペポマミメモスズトドタダラリレロルナニネノ') and addj(o,16): i+=1; continue
        if c in 'クトドフブスズグプツムヌ' and nx=='ー': o.append({'ク':'쿠','ト':'토','ド':'도','フ':'푸','ブ':'부','ス':'수','ズ':'주','グ':'구','プ':'푸','ツ':'츠','ム':'무','ヌ':'누'}[c]); i+=1; continue
        if c in 'トド' and False: pass
        o.append(CV.get(c,c)); i+=1
    # ル 뒤 ラ행 → ㄹㄹ 은 그대로 두면 이미 받침 ㄹ + ㄹ
    return ''.join(o)

import sys; sys.path[:0]=['tools']
from sylset import BASE
M=dict(zip('듀뮤퓨캬먀갸큐류휴뷰예큰슨튼간핀딘렝샨잔숀얀킨판겐탄팅덴찬틴담논벤운곤온넨링망문웬롱앙힌븐윈텐젠셴폰닝잉긴츤본캉딩왕완항징멩융륜근찬심샴맘참참폼옴홈킴함렘암셈캄잠젬롬림움등스탕텡',
'두무푸카마가쿠루후부에쿠손톤칸빈디렌샤자쇼야키파게타티데차티다노베우콘오네린만무웨론안히브위테제셰포니이기츠보칸디와와하지메유루구차시샤마차차포오호키하레아세카자제로리우데스타테'))
SUB=dict(zip('추셰쇼톤투린종희석용황화단전승송','슈세소탄트리조히서요하하다저스소'))
def fit(s,n):
    r=_fit(s,n); return ''.join(c if c in BASE else SUB.get(c,c) for c in r)
def _fit(s,n):
    o=[]
    for c in s:
        if c in BASE or c in '・': o.append(c); continue
        k=ord(c)-0xAC00
        if not 0<=k<11172: o.append(c); continue
        j=k%28; op=chr(0xAC00+k-j)
        if c=='냐': o+=['니','아']; continue
        if c in '뇨료': o+=[{'뇨':'니','료':'리'}[c],'오']; continue
        if j==8 and op in BASE: o+=[op,'르']; continue
        if j==8 and op=='릴': pass
        if c in M: o.append(M[c]); continue
        o.append({'블':'브','플':'프','들':'드','틀':'트','클':'크','즐':'즈','츨':'츠','얄':'야','웰':'웨','윌':'위','뮬':'무'}.get(c, op))
        if j==8: o.append('르')
    r=''.join(o)
    return r
