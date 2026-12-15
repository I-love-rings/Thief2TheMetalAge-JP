# 本の挿絵・標識など、地図以外の絵の文字を描き直す → build/maps_<作品>/ と build/art.json（make_mapdiff が使う）
import os,sys,json,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageFilter
import maps_draw as md, maps_list as ml, maps_build as mb
KT="keep c=34,22,10"  # 金属板は plate() で字だけ消してから書く
KEEP=f"""217 48 426 74	護符のありか	{KT} s=15
141 156 189 182	ハイ/タウン	{KT} s=10
355 125 421 156	旧市街	{KT} s=13
209 252 289 285	ニュー/マーケット	{KT} s=12
409 283 467 311	ダウン/タウン	{KT} s=11"""
S="f t=10 c=12,10,12"
def cell(ys): return "\n".join(f"9 {y} 58 {y+27}	監房棟	{S} s=14" for y in ys)
JOBS=[(("tg","tdp"),"books.crf/keepmap/english/Book.pcx",KEEP),
(("tg","t2"),"books.crf/mapscrap/english/Book.pcx","""312 122 402 180	ニュー/マーケット	f t=12 s=20 a=4
452 134 482 190	川	f t=18 s=18 a=-8"""),
(("tg","tdp"),"fam.crf/MINE/ENGLISH/MSIGN01.PCX",f"""12 13 76 24	工場	{S} s=13
12 55 76 66	工場	{S} s=13
89 12 122 30	第1層	{S} s=11
89 54 122 71	第2層	{S} s=11
9 93 55 104	鉱山	{S} s=13
66 93 120 104	監獄	{S} s=13"""),
(("tg","tdp"),"fam.crf/MINE/ENGLISH/MSIGN02.PCX",cell((6,40,74))),
(("tg","tdp"),"fam.crf/MINE/ENGLISH/MSIGN03.PCX",cell((6,))),
(("tg","tdp"),"fam.crf/MINE/ENGLISH/MSIGN04.PCX",f"""9 13 78 24	兵舎	{S} s=13
89 12 122 30	第1層	{S} s=11
89 53 122 71	第2層	{S} s=11
9 92 55 104	鉱山	{S} s=13
66 92 120 104	監獄	{S} s=13""")]
def parse(t):
    o=[]
    for l in t.split("\n"):
        a=l.split("\t"); o.append((list(map(int,a[0].split())),a[1],dict((x.partition("=")[0],x.partition("=")[2] or "1") for x in a[2].split())))
    return o
def plate(im,L):
    """金属板の字を消す: 板の中の、周りより暗い画素を、近くの板の色でうめる"""
    I=np.asarray(im).copy(); pal=np.array(im.getpalette()[:768]).reshape(-1,3).astype(float)
    for (x0,y0,x1,y1),_,_ in L:
        x0+=3;y0+=3;x1-=3;y1-=3; A=pal[I[y0:y1,x0:x1]]; Y=A.sum(-1)/3
        loc=np.stack([np.asarray(Image.fromarray(Y.astype(np.uint8)).filter(ImageFilter.RankFilter(9,60)))]).astype(float)[0]
        bad=md.dilate(Y<loc-3,1); ok=~bad; w=md.gauss(ok.astype(float),2.5); w2=md.gauss(ok.astype(float),9)
        S1=np.stack([md.gauss(A[...,k]*ok,2.5) for k in range(3)],-1); S2=np.stack([md.gauss(A[...,k]*ok,9) for k in range(3)],-1)/(w2[...,None]+1e-6)
        S=(S1+S2*0.08)/(w[...,None]+0.08); S+=np.random.RandomState(1).normal(0,2,S.shape[:2])[...,None]
        q=S[bad]; B=I[y0:y1,x0:x1]; B[bad]=1+np.argmin(((q[:,None,:]-pal[None,1:])**2).sum(-1),1); I[y0:y1,x0:x1]=B
    o=Image.fromarray(I); o.putpalette(im.getpalette()); return o
def find(g,k):
    base=ml.path(g+":")
    for r in ("res/","RES/","books.crf"):
        pass
    import zipfile
    root={"tg":"D:/GOG Galaxy/Games/Thief/Thief Gold/res/","tdp":"D:/GOG Galaxy/Games/Thief/Thief The Dark Project/res/","t2":"D:/GOG Galaxy/Games/Thief 2 - The Metal Age/RES/"}[g]
    c,n=k.split("/",1); z=zipfile.ZipFile(root+c); m=[x for x in z.namelist() if x.lower()==n.lower()][0]
    p=f"{base}{'RES' if g=='t2' else 'res'}/{c}/{m}"
    if not os.path.exists(p): os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(z.read(m))
    return p
if __name__=="__main__":
    M={}; V=[]
    for gs,k,t in JOBS:
        for g in gs:
            p=find(g,k); im=Image.open(p); im=plate(im,parse(t)) if 'keepmap' in k else im; er,dr=md.masks(im,parse(t)); o=md.apply(im,er,dr); q=k.lower().replace(".crf/","/")
            f=f"{md.C}build/maps_{g}/{q}"; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"wb").write(mb.pcx(o)); M[f"{g}:{q}"]=p; V.append(o.convert("RGB"))
    json.dump(M,open(md.C+"build/art.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    W=Image.new("RGB",(1500,1500)); W.paste(V[0].crop((50,0,590,480)),(0,0)); W.paste(V[1].crop((130,40,500,330)).resize((740,580)),(0,490)); W.paste(V[2].crop((290,100,500,200)).resize((630,300)),(0,1080)); y=0
    for m in V[4::2]: W.paste(m.resize((m.width*3,m.height*3)),(1000,y)); y+=m.height*3+6
    W.save(md.C+"maps/view/art2.png")
