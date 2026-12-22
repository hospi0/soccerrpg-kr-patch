# -*- coding: utf-8 -*-
import json,sys; sys.path[:0]=['tools']
from kana2ko import conv,fit; from sylset import BASE
P,N=json.load(open('work/names.json',encoding='utf-8'))
A=dict(l.rstrip('\n').split(' ',1) for l in open('trans/names/asia.txt',encoding='utf-8') if l.strip())
def ko(n):
    if n in A: return A[n].replace('・','')
    if n[:1]=='0': return n.rstrip('アルジェラ')+'알제라'
    if n[:1].isdigit(): return n
    r=fit(conv(n),len(n))
    if len(r)>len(n): r=fit(''.join(c if (ord(c)-0xAC00)%28!=8 else chr(ord(c)-8)+'르' for c in conv(n)),len(n))
    return r
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); bad=0; o=[]
    for i,n in enumerate(N):
        k=ko(n); m=[c for c in k if c not in BASE and c not in ' 0123456789']
        if m or len(k)>len(n): print('!!',i,n,k,m,len(n),len(k))
        o.append('%s=%s'%(n,k))
    open('work/names_ko.txt','w',encoding='utf-8').write('\n'.join(o))
    u=set(''.join(ko(n) for n in N)); print('안 쓰는',[c for c in BASE if c not in u], len(set(BASE)))
