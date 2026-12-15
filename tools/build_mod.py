# 訳文から mods\jp の中身（.str と .sub）を作る → build/mod_<作品>/
import json,os,re,sys,shutil,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout,paginate,voices
from jpenc import enc,BadChar
C=layout.C; PAT=re.compile(r"(?:(patches|res)/)?(\w+)\.crf/(.*)",re.I)
PRI={"tg":["patches","res"],"tdp":["patches","res"],"t2":[None,"res"]}
def esc(b): return b.replace(b"\\",b"\\\\").replace(b'"',b'\\"').replace(b"\n",b"\\n")
def q(t,marks=True):
    try: b=enc(t,marks)
    except UnicodeEncodeError: b=t.encode("cp1252")
    return b
def main(only=None):
    src=json.load(open(C+"text/src.json",encoding="utf8")); ja=json.load(open(C+"text/ja.json",encoding="utf8")); rep=[]
    for g in src:
        O=f"{C}build/mod_{g}/"; U=layout.use(g); F={}
        for f in src[g]:
            m=PAT.match(f); k=f"{m.group(2)}/{m.group(3)}".lower(); r=m.group(1).lower() if m.group(1) else None
            if k not in F or PRI[g].index(r)<PRI[g].index(PAT.match(F[k]).group(1).lower() if PAT.match(F[k]).group(1) else None): F[k]=f
        B={};E={}
        for k,f in F.items():
            if f not in ja[g]: continue
            es=[(a,ja[g][f].get(a,v)) for a,v in src[g][f]]; E[k]=es
            if k.startswith("books/"):
                ps=sorted([(int(a[5:]),v) for a,v in es if re.match(r"page_\d+$",a,re.I)])
                n=os.path.basename(k)[:-4]
                if ps and U.get(n) and U[n]!={""}: B[k]=(U[n],[v for _,v in ps])
        P,log=paginate.paginate(g,B); rep+=log; W={}
        for k,es in E.items():
            if k in P: es=[(a,v) for a,v in es if not re.match(r"page_\d+$",a,re.I)]+[(f"page_{i}",v) for i,v in enumerate(P[k])]
            L=[]
            for a,v in es:
                b=q(v,not k.endswith("/objnames.str"))  # 品名は Gamepad MOD も自前で描くので、改行位置の印を入れない
                L.append(a.encode()+b': "'+esc(b)+b'"')
            W[k]=b"\r\n\r\n".join(L)+b"\r\n"
        W.update(subs(g)); S=O+"subtitles/english/"
        if os.path.isdir(S): shutil.rmtree(S)
        for k,b in W.items():
            p=O+k; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(b)
        print(g,"ファイル",len(W),"うち本",sum(k.startswith("books/") for k in W))
    return rep
def subs(g):
    W={}; b=[]; cur=None
    for fn in ("movies_t1.txt","movies_t2.txt"):
        for l in open(C+"text/"+fn,encoding="utf8").read().split("\n"):
            if l.startswith("## "): cur=[x[len(g)+1:].lower() for x in l[3:].split() if x.startswith(g+"_")]; [b.append((c,[])) for c in cur]; tgt=b[-len(cur):] if cur else []
            elif l and l[0]!="#" and cur:
                t,v=l.split("\t"); s,e=map(float,t.split("-")); [x[1].append((s,e,v.replace("/","\n").replace("　　　　――","　　――"))) for x in tgt]
    o=b'SUB1\r\n\r\n{\r\n\tType "movie"\r\n'
    for n,L in b:
        o+=b'\tMultiSub "movie/'+n.encode()+b'"\r\n\t{\r\n'
        for i,(s,e,v) in enumerate(L):
            e+=0.8
            if i+1<len(L): e=min(e,L[i+1][0]-0.02)
            o+=b'\t\t{ Time %d Length %d Text "'%(round(s*1000),round((e-s)*1000))+esc(enc(v))+b'" }\r\n'
        o+=b"\t}\r\n"
    if b: W["subtitles/english/jp_movies.sub"]=o+b"}\r\n"
    T=collections.defaultdict(list)
    for ty,n,L in voices.entries(g): T[ty].append((n,L))
    for ty,X in T.items():
        o=b'SUB1\r\n\r\n{\r\n\tType "%s"\r\n'%ty.encode()
        for n,L in X:
            if len(L)==1: o+=b'\tSub "%s" { Length %d Text "%s" }\r\n'%(n.encode(),max(1200,round(L[0][1]*1000)),esc(enc(L[0][2]))); continue
            o+=b'\tMultiSub "%s"\r\n\t{\r\n'%n.encode()
            for s,e,v in L: o+=b'\t\t{ Time %d Length %d Text "%s" }\r\n'%(round(s*1000),round((e-s)*1000)-20,esc(enc(v)))
            o+=b"\t}\r\n"
        W[f"subtitles/english/jp_{ty}.sub"]=o+b"}\r\n"
    return W
if __name__=="__main__":
    for r in main(): print(*r)
