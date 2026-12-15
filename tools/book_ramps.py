# 本の画面のフォント（8bit 色、種別 0xCCCC）ごとに、濃さ 0〜15 → パレット番号の表を作る
# 出力: work/ramps.json  {fonの md5: {"h":高さ,"ramp":[16個],"where":[フォルダ]}}
import glob,struct,os,hashlib,json,numpy as np
from PIL import Image
R="D:/日本語化パッチ/"; C=R+"Thief 共通（Dark Engine）/"
def load(f):
    b=open(f,"rb").read()
    bo,=struct.unpack_from("<I",b,0x4c); rb,h=struct.unpack_from("<hh",b,0x50); ot,=struct.unpack_from("<I",b,0x48)
    return b,np.frombuffer(b,np.uint8,offset=bo,count=rb*h).reshape(h,rb),h
out={}
for d in ("Thief Gold 日本語化パッチ","Thief The Dark Project 日本語化パッチ","Thief II 日本語化パッチ"):
    for f in sorted(glob.glob(R+d+"/orig/**/books.crf/*/*.[Ff][Oo][Nn]",recursive=True)):
        dr=os.path.dirname(f); b,bits,h=load(f)
        if not bits.any(): continue
        key=hashlib.md5(bits.tobytes()).hexdigest()
        bk=[x for x in os.listdir(dr) if x.lower()=="book.pcx"][0]
        im=Image.open(dr+"/"+bk); pal=np.array(im.getpalette()).reshape(-1,3).astype(float)
        px=np.array(im)[100:380,120:520]; bg=pal[px].reshape(-1,3); bg=np.median(bg,0)
        u,c=np.unique(bits,return_counts=True); u,c=u[u>0],c[u>0]
        col=pal[u]; dist=np.linalg.norm(col-bg,axis=1)
        # 芯の色: 背景から最も離れた側の上位 1 割の画素の平均
        o=np.argsort(-dist); cum=np.cumsum(c[o])/c.sum(); ink=u[o[0]]
        big=[i for i,q in zip(o,cum) if c[i]/c.sum()>0.02]; ink=u[big[0]] if big else ink
        v=pal[ink]-bg; a=((col-bg)@v)/(v@v)
        ramp=[0]
        for k in range(1,16):
            t=k/15
            i=int(np.argmin(np.abs(a-t))); 
            ramp.append(0 if t<abs(a[i]-t) else int(u[i]))
        e=out.setdefault(key,{"h":h,"ramps":{}})
        e["ramps"].setdefault(str(ramp),[]).append(d[:8]+os.path.basename(dr))
        e.setdefault("info",[]).append((os.path.basename(dr),bg.round().tolist(),pal[ink].tolist(),sorted(zip(a.round(2).tolist(),u.tolist()))))
for k,e in out.items():
    print(k[:6],e["h"]); [print("  ",r,w) for r,w in e["ramps"].items()]
    print("   ",e["info"][0])
json.dump(out,open(C+"work/ramps_raw.json","w"),ensure_ascii=False)
