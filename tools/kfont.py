# -*- coding: utf-8 -*-
"""대사·메뉴 글꼴 그리기: 16x16 / 8x16 칸, 0~15 단계 AA"""
from PIL import Image,ImageDraw,ImageFont
import functools
F='C:/claude/utils/font/'
@functools.lru_cache(None)
def ft(name,size): return ImageFont.truetype(F+name,size)
FULL='「」『』【】…~♥─·'
def cell(ch,w=16,h=16,font='nanum-gothic/NanumGothic.ttf',size=15,base=13,gain=1.25,maxv=15,dx=0):
    """돌려줌: h 행 × w 열 값 목록(0~maxv). 가로는 칸 가운데 정렬(따옴표류는 쏠림 유지)"""
    f=ft(font,size); im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
    l,t,r,b=f.getbbox(ch,anchor='ls'); x=(w-(r-l))/2-l
    d.text((round(x)+dx,base),ch,fill=255,font=f,anchor='ls')
    return [[min(maxv,round(im.getpixel((x,y))*maxv*gain/255)) for x in range(w)] for y in range(h)]
def half(ch):
    """8x16 반각"""
    f=ft('nanum-gothic/NanumGothic.ttf',15); l,t,r,b=f.getbbox(ch,anchor='ls'); W=max(8,r-l)
    im=Image.new('L',(W,16)); ImageDraw.Draw(im).text(((W-(r-l))//2-l if ch not in ',.' else 1-l,13),ch,fill=255,font=f,anchor='ls')
    if W>8: im=im.resize((8,16),Image.LANCZOS)
    return [[min(15,round(im.getpixel((x,y))*18.75/255)) for x in range(8)] for y in range(16)]
