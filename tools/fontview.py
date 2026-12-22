import sys; from PIL import Image,ImageDraw
def sheet(d,w,h,cols,out,off=0,n=None,sc=2,lab=True):
    b=w*h//2; n=n or (len(d)-off)//b; rows=(n+cols-1)//cols; L=28 if lab else 0; im=Image.new('L',(cols*(w+2)*sc+L,rows*(h+2)*sc),60); D=ImageDraw.Draw(im)
    for i in range(n):
        g=Image.new('L',(w,h)); g.putdata([ (v>>s&15)*17 for v in d[off+i*b:off+i*b+b] for s in(4,0)]); im.paste(g.resize((w*sc,h*sc),0),(L+i%cols*(w+2)*sc,i//cols*(h+2)*sc))
        if lab and i%cols==0: D.text((0,i//cols*(h+2)*sc+8),'%d'%i,fill=255)
    im.save(out); print(out,n,im.size)
if __name__=='__main__':
    a=sys.argv; d=open(a[1],'rb').read(); sheet(d,int(a[2]),int(a[3]),int(a[4]),a[5],int(a[6],0) if len(a)>6 else 0,int(a[7]) if len(a)>7 else None)
