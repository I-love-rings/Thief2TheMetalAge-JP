# 本・巻物の文章が紙面の枠に入るかを、ゲームの折り返し処理そのもの（test/t.exe）で確かめる
import sys,os,glob,struct,json,subprocess,collections,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from xdis import P
from jpenc import enc
R="D:/日本語化パッチ/"; C=R+"Thief 共通（Dark Engine）/"
D={"tg":"Thief Gold","tdp":"Thief The Dark Project","t2":"Thief II"}
def arts(g):
    o={}
    for d in glob.glob(R+D[g]+" 日本語化パッチ/orig/crf/**/books.crf/*/",recursive=True):
        n=os.path.basename(d.rstrip("/\\")).lower(); f={x.lower():d+x for x in os.listdir(d)}
        if "textr.bin" not in f or "textfont.fon" not in f: continue
        b=open(f["textr.bin"],"rb").read(); o.setdefault(n,([struct.unpack_from("<4h",b,i) for i in range(0,len(b)//8*8,8)],f["textfont.fon"]))
    return o
def measure(g,items,hook=1):
    """items: [(フォント,幅,bytes)] → [(行数,幅,高さ)]"""
    k="t2" if g=="t2" else "t1"; d=b""; fc={}
    for f,w,t in items:
        fb=fc.setdefault(f,open(f,"rb").read()+b"\0"*16); d+=b"M"+struct.pack("<3i",len(fb),w,len(t))+fb+t
    cmd=C+"test/m.bin"; open(cmd,"wb").write(d)
    r=subprocess.run([C+"test/t.exe",P[k],k,"m.bin","m.raw","../build/jpfont.dat",str(hook)],capture_output=True,cwd=C+"test")
    o=[tuple(map(int,x.split()[1:])) for x in r.stdout.decode("cp932","replace").split("\n") if x.startswith("M ")]
    assert len(o)==len(items),(r.returncode,len(o),len(items),r.stdout[-300:])
    return o
def use(g):
    b=json.load(open(C+"work/bookart.json",encoding="utf8"))[g]; o=collections.defaultdict(set)
    for k,v in b.items():
        for a,_ in v: o[re.sub(r"\.str$","",k)].add(a.replace("gam:",""))
    return o
if __name__=="__main__":
    lang=sys.argv[1]; src=json.load(open(C+"text/src.json",encoding="utf8")); ja=json.load(open(C+"text/ja.json",encoding="utf8"))
    for g in D:
        A=arts(g); U=use(g); 
        if lang=="arts": [print(g,k,v[0]) for k,v in A.items()]; continue
        it=[];meta=[]
        for f,es in src[g].items():
            if "books" not in f.lower(): continue
            n=os.path.basename(f)[:-4].lower()
            for a in U.get(n,()):
                if a not in A: continue
                rc,fn=A[a]
                for k,v in es:
                    m=re.match(r"page_(\d+)$",k,re.I)
                    if not m: continue
                    r=rc[int(m.group(1))%len(rc)]; t=v if lang=="en" else ja[g].get(f,{}).get(k,v)
                    if not t: continue
                    it.append((fn,r[2]-r[0],t.encode("cp1252","replace") if lang=="en" else enc(t))); meta.append((f,k,a,r[3]-r[1]))
        ov=0
        for (f,k,a,h),(l,w,hh) in zip(meta,measure(g,it,1)):
            if hh>h: ov+=1; print(g,f.split("/")[-1],k,a,f"高さ{hh}/{h} 行{l}") if ov<400 and(lang!="en" or ov<15) else 0
        print(g,"ページ",len(it),"あふれ",ov)
