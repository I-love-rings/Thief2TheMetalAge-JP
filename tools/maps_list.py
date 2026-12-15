# 地図 PAGE*.PCX を絵の中身でまとめ、maps/list.json と 2x2 の見本 maps/sheet_*.png を作る
import glob,hashlib,os,json
from PIL import Image,ImageDraw
R="D:/日本語化パッチ/"; C=R+"Thief 共通（Dark Engine）/maps/"; os.makedirs(C,exist_ok=True); H={}
for g,d in (("tg","Thief Gold"),("tdp","Thief The Dark Project"),("t2","Thief II")):
    for f in sorted(glob.glob(R+d+" 日本語化パッチ/orig/crf/**/*",recursive=True),key=str.lower):
        f=f.replace("\\","/"); n=os.path.basename(f).lower()
        if n.startswith("page") and n.endswith(".pcx") and not any(x in f.lower() for x in("french","german","/rcs/")):
            im=Image.open(f); h=hashlib.md5(im.convert("RGB").tobytes()).hexdigest(); H.setdefault(h,[]).append(g+":"+f.split("orig/crf/")[1])
L=[v for v in H.values()]; json.dump(L,open(C+"list.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
def path(s): g,p=s.split(":",1); return R+{"tg":"Thief Gold","tdp":"Thief The Dark Project","t2":"Thief II"}[g]+" 日本語化パッチ/orig/crf/"+p
if __name__=="__main__":
    for k in range(0,len(L),4):
        S=Image.new("RGB",(1290,990))
        for i,v in enumerate(L[k:k+4]):
            im=Image.open(path(v[0])).convert("RGB"); x,y=(i%2)*645,(i//2)*495; S.paste(im,(x,y+14)); ImageDraw.Draw(S).text((x+2,y+1),f"#{k+i} {v[0]} {im.size}",fill=(255,255,0))
        S.save(f"{C}sheet_{k//4:02d}.png")
    for i,v in enumerate(L): print(i,v)
