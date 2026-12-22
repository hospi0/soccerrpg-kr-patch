# -*- coding: utf-8 -*-
"""대사 묶음 *.FDT: 0x800 마다 쪽 하나. 머리 >12I = 전체,폭(8점 칸),높이(8점 칸),다음 있음,다음 위치,0,0,부호 수,2,0x30,글꼴 크기,글꼴 위치 / 부호 u16… / 글자 16x16 4bpp(8x8 네 장)"""
import struct,os,glob
def tiles(b): return b''.join(b[(ty*8+y)*8+tx*4:(ty*8+y)*8+tx*4+4] for ty in(0,1) for tx in(0,1) for y in range(8))
def blocks(d):
    for o in range(0,len(d),0x800):
        h=struct.unpack_from('>12I',d,o)
        if h[9]==0x30 and h[8]==2 and h[10]+h[11]==h[0] and h[0]<0x10000:
            yield o,h,struct.unpack_from('>%dH'%h[7],d,o+0x30),[d[q:q+128] for q in range(o+h[11],o+h[0],128)]
FILES=sorted(glob.glob('work/disc/*.FDT'))
