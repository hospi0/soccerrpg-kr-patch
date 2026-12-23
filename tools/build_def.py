# -*- coding: utf-8 -*-
"""선수 이름(DEF.DAT): 구역(위치표 0xa100 의 시작 자리)마다 시작은 그대로, 안에서는 FFFF 를 세므로 차례대로 다시 채운다"""
import sys,struct; sys.path[:0]=['tools']
import disc; from names import P,N,ko; from glyph import HF,AN,KANA
from jptab import HALF
def enc(s): return [AN[c] if c in AN else 0xfffd if c==' ' else HF[c] for c in s]
def check(d,seq,names):
    """게임처럼 두 방식(맨 앞부터 FFFF 세기 · 위치표+구역 안 세기)으로 읽어 모두 같은 이름인지"""
    o0=disc.Disc().rd('DEF.DAT'); v=struct.unpack('>%dH'%((0xdd0a-0xa200)//2),bytes(d[0xa200:0xdd0a])); L=[];S={};c=[];b=0
    for i,x in enumerate(v):
        if x==0xffff: S[b*2]=len(L); L.append(c); c=[]; b=i+1
        else: c.append(x)
    assert [enc(k) for k in names]==L[:len(names)]
    at={s[0]-0xa200:i for i,s in enumerate(seq)}
    for o in range(0xa104,0xa1bc,4):
        a,b=struct.unpack_from('>I',o0,o)[0],struct.unpack_from('>I',d,o)[0]; assert at[a]==S[b],(hex(o),at[a],S[b])
    print('이름 번호 검사: 맨 앞부터 %d개·위치표 %d칸 모두 일치'%(len(names),(0xa1bc-0xa104)//4))
def build():
    d=bytearray(disc.Disc().rd('DEF.DAT')); v=struct.unpack('>%dH'%(len(d)//2),bytes(d)); END=0xdd0a
    st=sorted({0xa200+struct.unpack_from('>I',d,o)[0] for o in range(0xa104,0xa1bc,4)}); names=[ko(n) for n in N]; names[0]='알제라'
    # 원래 차례
    seq=[]; p=0xa200//2
    while p<END//2:
        q=p
        while v[q]!=0xffff: q+=1
        seq.append((p*2,q-p,''.join(str(HALF[x]) for x in v[p:q]))); p=q+1
    assert len(seq)==len(N),(len(seq),len(N)); assert all(s[2]==n for s,n in zip(seq[1:],N[1:]))
    S={s[0] for s in seq}; assert all(x in S for x in st if x<=END),[hex(x) for x in st if x not in S]
    # 구역 사이를 FFFF 로 채우면 빈 이름으로 세어져 번호(맨 앞부터 셈)가 밀린다 → 빈틈 없이 붙이고 위치표(0xa104~)를 새 시작으로 고친다
    w=[]; new={}
    for (o,n,_),k in zip(seq,names): new[o]=len(w)*2; w+=enc(k)+[0xffff]
    room=(END-0xa200)//2; assert len(w)<=room,(len(w),room)
    struct.pack_into('>%dH'%room,d,0xa200,*(w+[0xffff]*(room-len(w))))
    for o in range(0xa104,0xa1bc,4): struct.pack_into('>I',d,o,new[0xa200+struct.unpack_from('>I',d,o)[0]])
    check(d,seq,names)
    assert struct.unpack_from('>8H',d,0xe100)==(0x38,0x73,0x43,0x75,0x54,0x3c,0xfffd,0xfffd)
    struct.pack_into('>8H',d,0xe100,*(enc('선더패스')+[0xfffd]*4))
    return d
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); d=build(); open('work/new/DEF.DAT','wb').write(d); print('선수 이름',len(N))
