# -*- coding: utf-8 -*-
"""선수 이름(DEF.DAT): 구역(위치표 0xa100 의 시작 자리)마다 시작은 그대로, 안에서는 FFFF 를 세므로 차례대로 다시 채운다"""
import sys,struct; sys.path[:0]=['tools']
import disc; from names import P,N,ko; from glyph import HF,AN,KANA
from jptab import HALF
def enc(s): return [AN[c] if c in AN else 0xfffd if c==' ' else HF[c] for c in s]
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
    S={s[0] for s in seq}; assert all(x in S for x in st if x<END),[hex(x) for x in st if x not in S]
    b=[x for x in st if x<END]+[END]
    for s,e in zip(b,b[1:]):
        w=[]
        for (o,n,_),k in zip(seq,names):
            if s<=o<e: w+=enc(k)+[0xffff]
        assert len(w)*2<=e-s,(hex(s),len(w),e-s)
        struct.pack_into('>%dH'%((e-s)//2),d,s,*(w+[0xffff]*((e-s)//2-len(w))))
    assert struct.unpack_from('>8H',d,0xe100)==(0x38,0x73,0x43,0x75,0x54,0x3c,0xfffd,0xfffd)
    struct.pack_into('>8H',d,0xe100,*(enc('선더패스')+[0xfffd]*4))
    return d
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); d=build(); open('work/new/DEF.DAT','wb').write(d); print('선수 이름',len(N))
