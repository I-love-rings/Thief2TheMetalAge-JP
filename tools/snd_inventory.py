# snd.crf の全 wav の長さを調べ、フォルダーごとに本数と合計時間を出す。work\snd_<版>.tsv に一覧
import zipfile,os,struct,collections
G="D:/GOG Galaxy/Games"; O="D:/日本語化パッチ/Thief 共通（Dark Engine）/work"
GAMES={"tdp":G+"/Thief/Thief The Dark Project","tg":G+"/Thief/Thief Gold","t2":G+"/Thief 2 - The Metal Age"}
def dur(b):
    if b[:4]!=b"RIFF": return None
    p=12; bps=0; n=0; fmt=None; fact=None; rate=0
    while p+8<=len(b):
        i,s=b[p:p+4],struct.unpack_from("<I",b,p+4)[0]
        if i==b"fmt ": fmt,ch,rate,bps=struct.unpack_from("<HHII",b,p+8)
        if i==b"data": n=min(s,len(b)-p-8)
        if i==b"fact": fact=struct.unpack_from("<I",b,p+8)[0]
        p+=8+s+(s&1)
    return (n/bps if bps else 0),fmt,rate
res={}
for k,g in GAMES.items():
    z=zipfile.ZipFile(g+"/res/snd.crf"); rows=[]; D=collections.defaultdict(lambda:[0,0.0]); F=collections.Counter()
    for i in z.infolist():
        if i.is_dir(): continue
        if not i.filename.lower().endswith(".wav"): print("非wav",k,i.filename,i.file_size); continue
        r=dur(z.read(i)); 
        if not r: print("bad",i.filename); continue
        d=os.path.dirname(i.filename).lower(); D[d][0]+=1; D[d][1]+=r[0]; F[r[1:]]+=1
        rows.append((i.filename,f"{r[0]:.2f}",i.CRC,i.file_size))
    res[k]={(os.path.dirname(a).lower(),os.path.basename(a).lower()):c for a,b,c,s in rows}
    open(f"{O}/snd_{k}.tsv","w",encoding="utf-8").write("\n".join("\t".join(map(str,r)) for r in rows))
    print("==",k,F); 
    for d,(n,t) in sorted(D.items()): print(f"  {d:28s}{n:6d}{t/60:8.1f}分")
a,b=res["tdp"],res["tg"]
print("tdpのみ",len(set(a)-set(b)),"tgのみ",len(set(b)-set(a)),"同名で中身違い",sum(a[x]!=b[x] for x in a if x in b), [x for x in a if x in b and a[x]!=b[x]][:20])
crc=set(b.values()); print("t2 と tg で中身同じ",sum(v in crc for v in res["t2"].values()))
