# BIZ UDPGothic から高さ別の字形データ jpfont.dat を作る。 python make_font.py [追加の字を含むUTF-8ファイル...]
import struct,sys,os,json,glob,numpy as np
from PIL import Image,ImageDraw,ImageFont
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
# 行の高さ: (字の大きさ, 太字か, 濃さの補正)
SETS={12:(12,0,.75),15:(14,0,.75),16:(15,0,.75),19:(17,0,.8),20:(17,0,.8),23:(20,0,.85),24:(19,0,.8),27:(24,0,.9),36:(31,0,1),43:(33,1,1)}
def pages(extra):
    pg={0:[chr(c) for c in range(0x20,0x7f)]}
    for r in range(1,95):
        row=[]
        for c in range(1,95):
            try: ch=bytes([0xa0+r,0xa0+c]).decode("euc_jp")
            except UnicodeDecodeError: ch=""
            row.append(ch if ch and (r<=8 or 16<=r<=47 or ch in extra) else "")
        if any(row): pg[r]=row
    return pg
def ramps():
    import hashlib
    raw=json.load(open(C+"work/ramps_raw.json",encoding="utf8")); want={"fb01ad":0,"a6e43d":1,"a56beb":1}
    eng={"d520bc":([0,0,167,167,167,168,168,168,169,169,170,170,171,171,171,171],[1,0,165,165,164,164,164,163,163,162,162,162,161,161,160,160]),
         "3468ac":([0,0,101,102,102,103,104,104,105,106,106,107,107,10,11,115],[1,0,99,99,99,99,98,98,98,98,98,97,97,97,97,97])}
    res={}
    for f in glob.glob(C+"../*/orig/**/books.crf/*/*.[Ff][Oo][Nn]",recursive=True):
        b=open(f,"rb").read(); bo,=struct.unpack_from("<I",b,0x4c); rb,h=struct.unpack_from("<hh",b,0x50); bits=b[bo:bo+rb*h]
        k=hashlib.md5(bits).hexdigest()
        if k not in raw: continue
        n=rb*h; st=n//512; v=2166136261
        for i in range(512): v=((v^bits[i*st])*16777619)&0xffffffff
        s=k[:6]; r,e=eng[s] if s in eng else (json.loads(list(raw[k]["ramps"])[want.get(s,0)]),[0]*16)
        res[v]=bytes(r)+bytes(e)
    return res
def build(extra,out):
    pg=pages(extra); body=b""; heads=[]; base=16+8*len(SETS)
    for h,(em,bold,gm) in SETS.items():
        ft=ImageFont.truetype(C+"fonts/BIZUDPGothic-%s.ttf"%("Bold" if bold else "Regular"),em)
        asc,desc=ft.getmetrics(); y0=round((h-em)/2+em*0.88)   # 基準線
        lut=np.array([round(15*(i/255)**gm) for i in range(256)],np.uint8)
        dirs=[0]*95; blob=b""
        for p,row in pg.items():
            ws=[min(255,max(0,round(ft.getlength(c)))) if c else 0 for c in row]; W=sum(ws)
            im=Image.new("L",(W+1,h)); d=ImageDraw.Draw(im); x=0
            for c,w in zip(row,ws):
                if c and w:
                    g=Image.new("L",(w,h)); ImageDraw.Draw(g).text((0,y0),c,font=ft,fill=255,anchor="ls"); im.paste(g,(x,0))
                x+=w
            a=lut[np.array(im)]; a=a[:,:(W+1)//2*2] if W%2==0 else a
            a[:,W:]=0; pk=(a[:,0::2]|(a[:,1::2]<<4)).astype(np.uint8); assert pk.shape[1]==(W+1)//2
            dirs[p]=380+len(blob); blob+=bytes(ws).ljust(96,b"\0")+pk.tobytes()
        heads.append((h,em,base+len(body))); body+=struct.pack("<95I",*dirs)+blob
        while len(body)%4: body+=b"\0"
    r=ramps()
    data=struct.pack("<4I",0x31464A44,len(SETS),len(r),base+len(body))+b"".join(struct.pack("<HHI",*x) for x in heads)+body+b"".join(struct.pack("<I",k)+v for k,v in r.items())
    open(out,"wb").write(data); print(out,len(data),"字",sum(1 for v in pg.values() for c in v if c),"色表",len(r))
if __name__=="__main__":
    extra=set("".join(open(f,encoding="utf8").read() for f in sys.argv[1:])); build(extra,C+"build/jpfont.dat")
