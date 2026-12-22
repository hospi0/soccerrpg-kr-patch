import os,re,sys
sys.stdout.reconfigure(encoding='utf-8')
pat=re.compile(rb'(?:\x81[\x40-\x5b\x69-\x7a]|\x82[\x4f-\xf1]|\x83[\x40-\x96]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){4,}')
R=[]
for f in sorted(os.listdir('work/disc')):
    d=open('work/disc/'+f,'rb').read(); n=c=0; ex=[]
    for m in pat.finditer(d):
        try:t=m[0].decode('cp932')
        except: continue
        k=sum('\u3041'<=x<='\u30fe' for x in t)
        if k*3<len(t): continue
        n+=1;c+=len(t)
        if len(ex)<3 and len(t)>5: ex.append((hex(m.start()),t[:30]))
    if n>2: R.append((c,n,f,ex))
for r in sorted(R,reverse=True): print(*r)
