# 地図と現在地の絵を描き直し、build/maps_<作品>/ に「原作との差分に使う」完成 PCX を作る。 python tools/maps_build.py [番号...]
import os,re,sys,io,struct,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import maps_list as ml, maps_draw as md
C=md.C
PRI={"tg":["patches","res",""],"tdp":["patches","res",""],"t2":["","res"]}
def split(s):
    g,p=s.split(":",1); m=re.match(r"(?:(\w+)/)?(\w+)\.crf/(.*)",p); return g,(m[1] or "").lower(),m[2].lower()+"/"+m[3].lower()
def pcx(im):
    b=io.BytesIO(); im.save(b,"PCX"); return b.getvalue()
def jobs(nums=None):
    best={}
    for i,v in enumerate(ml.L):
        for s in v:
            g,r,k=split(s)
            if (g,k) not in best or PRI[g].index(r)<PRI[g].index(best[g,k][0]): best[g,k]=(r,i,s)
    for (g,k),(r,i,s) in sorted(best.items()):
        if (md.labels(i) or md.labels(i,"r")) and (not nums or i in nums): yield g,k,i,s
def ci(p):
    """優先順に重ねた同じフォルダーの中身 {小文字名: 絶対パス}。p は P 画像の絶対パス"""
    q=p.replace("\\","/"); base,rest=q.split("/orig/crf/",1); base+="/orig/crf/"; parts=rest.split("/")
    k=next(i for i,x in enumerate(parts) if x.lower().endswith(".crf")); sub="/".join(parts[k:-1]); out={}
    for r in (["RES",""] if "Thief II" in base else ["res","patches"]):
        d=base+(r+"/" if r else "")+sub
        if os.path.isdir(d): out.update({f.lower():d+"/"+f for f in os.listdir(d)})
    return out
if __name__=="__main__":
    import maps_ocomp
    nums=set(map(int,sys.argv[1:])); cache={}; M={}; cnt={}
    for g,k,i,s in jobs(nums):
        p=ml.path(s); d=os.path.dirname(p); im=Image.open(p); src=open(p,"rb").read()
        if i not in cache: er,dr=md.masks(im,md.labels(i)); cache[i]=(er,dr,md.FULL,md.BAD,md.SRC,{}) 
        er,dr,md.FULL,md.BAD,md.SRC,memo=cache[i]; st=None
        if md.labels(i,"r"):  # 現在地の絵だけの字は、全部重ねた姿から探す
            if (i,"r") not in cache: e2,d2=md.masks(maps_ocomp.orig_comp(p),md.labels(i)+md.labels(i,"r")); cache[i,"r"]=(e2,d2,md.FULL,md.BAD,[],{})
            st=cache[i,"r"]; md.FULL,md.BAD,md.SRC=cache[i][2:5]
        ls=ci(p); no=re.search(r"page(\d{3})",k)[1]
        W=[(k,p,0,0)]
        if f"p{no}ra.bin" in ls:
            b=open(ls[f"p{no}ra.bin"],"rb").read(); n=len(b)//8
            for j in range(n):
                q=f"p{no}r{j:03d}.pcx"
                if q in ls: x,y,_,_=struct.unpack_from("<4h",b,j*8); W.append((os.path.dirname(k)+"/"+q,ls[q],x,y))
        for kk,pp,x,y in W:
            if st and kk!=k: er,dr,md.FULL,md.BAD,md.SRC,memo=st
            raw=open(pp,"rb").read(); key=(raw,x,y)
            if key not in memo:
                a=Image.open(pp); H,Wd=a.height,a.width
                touch=er[y:y+H,x:x+Wd].any() or any(c[y:y+H,x:x+Wd].any() for c,_,_ in dr)
                memo[key]=pcx(md.apply(a,er,dr,x,y,kk!=k)) if touch else None
            o=memo[key]
            if o is None: continue
            f=f"{C}build/maps_{g}/{kk}"; os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"wb").write(o); cnt[g]=cnt.get(g,0)+1
            M[f"{g}:{kk}"]=pp
    if not nums: json.dump(M,open(C+"build/maps.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    print(cnt)
