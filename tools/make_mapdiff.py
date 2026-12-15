# build/maps_<作品>/ と元の PCX の違う画素だけを集めて build/maps_<作品>.dat を作る（原作の絵は入れない）
import json,gzip,struct,zlib,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")+"/"
M=json.load(open(C+"build/maps.json",encoding="utf8")); M.update(json.load(open(C+"build/art.json",encoding="utf8")))  # art.json は art_build.py が作る
import zipfile
GD={"tg":"D:/GOG Galaxy/Games/Thief/Thief Gold/","tdp":"D:/GOG Galaxy/Games/Thief/Thief The Dark Project/","t2":"D:/GOG Galaxy/Games/Thief 2 - The Metal Age/"}; ZN={}
def real(g,c,e,crc):
    """crf の中での本当の名前（大文字・小文字も）。中身も確かめる"""
    if (g,c) not in ZN: ZN[g,c]={(i.filename.lower(),i.CRC):i.filename for i in zipfile.ZipFile(GD[g]+c).infolist()}
    return ZN[g,c][e.lower(),crc]
def s(t): b=t.encode(); assert len(b)<128; return bytes([len(b)])+b
for g in ("tg","tdp","t2"):
    E=[]
    for k,p in sorted(M.items()):
        if not k.startswith(g+":"): continue
        p=p.replace("\\","/"); rel=p.split("/orig/crf/")[1]; i=rel.lower().index(".crf/")+4; raw=open(p,"rb").read()
        a=Image.open(p); b=Image.open(f"{C}build/maps_{g}/{k.split(':')[1]}"); assert a.mode==b.mode=="P" and a.size==b.size and a.getpalette()==b.getpalette(),k
        assert raw[3]==8 and raw[65]==1 and raw[-769]==12,k
        x=np.asarray(a).ravel(); y=np.asarray(b).ravel(); d=np.flatnonzero(x!=y)
        if not len(d): print("変化なし",k); continue
        c=np.flatnonzero(np.diff(d)>1); st=np.r_[d[0],d[c+1]]; en=np.r_[d[c],d[-1]]+1; R=[]
        for q,e in zip(st,en):
            while e-q>60000: R.append((q,q+60000)); q+=60000
            R.append((q,e))
        E.append(s(rel[:i])+s(real(g,rel[:i],rel[i+1:],zlib.crc32(raw)))+s(k.split(":")[1])+struct.pack("<Ii",zlib.crc32(raw),len(R))+b"".join(struct.pack("<iH",q,e-q)+y[q:e].tobytes() for q,e in R))
    o=gzip.compress(b"JPM1"+struct.pack("<i",len(E))+b"".join(E),9,mtime=0); open(f"{C}build/maps_{g}.dat","wb").write(o); print(g,len(E),"枚",len(o),"バイト")
