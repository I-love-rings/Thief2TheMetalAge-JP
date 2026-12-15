# 紙面からあふれるページを、段落か文の切れ目で次のページに分ける（ゲームは 1 ページを全部の枠に流し、あふれた分は捨てる）
import re,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout
from jpenc import enc
def cuts(t):
    o=[]
    for m in re.finditer(r"\n+|(?<=[。！？…])(?![。！？…」』）\n])|(?<=[。！？…][」』）])(?![。\n])",t):
        if 0<m.start() and m.end()<len(t): o.append((m.end(),"\n" in m.group() or t[m.start()-1]=="\n"))
    return o
def paginate(g,books):
    """books: {ファイル: (画面の種類の集合, [ページの文,...])} → {ファイル: [ページの文,...]}"""
    A=layout.arts(g); out={f:[] for f in books}; todo=[(f,0,list(p)) for f,(a,p) in books.items()]
    log=[]
    for f,(arts,pages) in books.items():
        a=[x for x in arts if x in A] or ["parch"]
        # 種類が複数ある時は、入る行数がいちばん少ないもの
        def cap(x): r,fn=A[x]; h=open(fn,"rb").read()[0x52]; return sum((q[3]-q[1])//h for q in r),r[0][2]-r[0][0],fn
        n,w,fn=min(map(cap,a),key=lambda c:c[0]*c[1])
        L=layout.measure(g,[(fn,w,enc(p)) for p in pages])
        for p,(l,_,_) in zip(pages,L):
            if l<=n: out[f].append(p); continue
            rest=p; parts=0
            while True:
                C=cuts(rest); M=layout.measure(g,[(fn,w,enc(rest))]+[(fn,w,enc(rest[:c].rstrip("\n"))) for c,_ in C])
                tot=M[0][0]
                if tot<=n: out[f].append(rest); parts+=1; break
                ok=[(c,pa,m[0]) for (c,pa),m in zip(C,M[1:]) if m[0]<=n]
                if not ok: log.append((g,f,"切れない",tot,n)); out[f].append(rest); break
                # 段落の切れ目が 6 割より後ろにあればそれを、なければ最後の文の切れ目を使う。残りが短すぎる時は手前で分ける
                need=-(-tot//n); tgt=min(n,max(n*0.6,tot/need)) if need==2 else n
                P=[x for x in ok if x[1] and x[2]>=n*0.55]; S=[x for x in ok if x[2]<=tgt+1] or ok
                c=(min(P,key=lambda x:abs(x[2]-tgt)) if P and need==2 else P[-1] if P else S[-1])[0]
                out[f].append(rest[:c].rstrip("\n")); rest=rest[c:].lstrip("\n"); parts+=1
            log.append((g,f,"分けた",parts,f"{l}/{n}"))
    return out,log
