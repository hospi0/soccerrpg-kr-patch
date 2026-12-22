# -*- coding: utf-8 -*-
"""축구 RPG 원본 디스크 읽기(D: 읽기 전용). files() = [(LBA,크기,이름)] , rd(이름)"""
import os,struct,iso9660
G="Nihon Daihyou Team no Kantoku ni Naruu%s Sekaihatsu Soccer RPG - Become the Coach for the National Team%s (Japan)"
DIR='\\\\?\\D:\\hospi\\My Documents\\한글패치\\SS\\ss\\'+G%('','')+'\\'; T1=G%('!','!')+' (Track 1).bin'
class Disc(iso9660.Iso):
    def __init__(s,p=DIR+T1):
        super().__init__(p); l,z=s.root(); s.L=[]; s._go(l,z,''); s.L.sort(); s.F={p:(a,z) for a,z,p in s.L}
    def _go(s,l,z,p):
        d=b''.join(s.sector(l+i) for i in range(z//2048)); q=0
        while q<len(d):
            n=d[q]
            if not n: q=(q//2048+1)*2048; continue
            a,z2=struct.unpack_from('<I',d,q+2)[0],struct.unpack_from('<I',d,q+10)[0]; m=d[q+33:q+33+d[q+32]]
            if m not in(b'\0',b'\1'):
                if d[q+25]&2: s._go(a,z2,p+m.decode()+'/')
                else: s.L.append((a,z2,p+m.decode().split(';')[0]))
            q+=n
    def rd(s,n): a,z=s.F[n]; return s.read(a,z)
