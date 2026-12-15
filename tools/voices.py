# 音声の聞き取り（asr/voices.jsonl）を、翻訳用に整理する。
#   python tools/voices.py chunk t1|t2   → text/vo/<組>_NN.txt と text/vo/<組>.json（番号→原文・ファイル）
import os,re,json,collections,sys
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")+"/"
DROP=re.compile(r"^(a0(co|cn|br|th|si|sn|tc|hu|wh|la|mo|so|dr|nz|\d|__)|hum|hlo_|hhi|die|atl_|gag|gas|pain)",re.I)
NW=re.compile(r"a+r*g*h*|u+h+|u+g+h+|o+h*|e+h*|o+u*f+|p+f+t*|g+r+|h+m+|m+h*m+|h[aeiu]h?|(?:ha|he)+h?|ahem|cough|coughing|sigh|snoring|whistl\w*|howling|laugh\w*|humming|d|oh|roar|gasp|crying|clapping|tapping|you|hey+|yeah+|ya+h+|hi+|hu+|hiya+h*|raah|gah+|bah|wow|whoa",re.I)
class NOISE:
    """うなり声や笑い声だけの行"""
    @staticmethod
    def match(t): w=re.findall(r"[a-z]+",t.lower()); return all(NW.fullmatch(x) for x in w)
EFF=re.compile(r"^gar(strn|grun|hack|oof|drop|drow|clim|coug|gag|swrd|fire|pick|die|hhi|hlo|sigh|brea|hmmm)|^gh(sword|hammr|arrow|magic|bugpk|mgear)",re.I)
def base(f): return f.split("/")[-1].rsplit(".",1)[0].lower()
def cls(b): return "その他" if not re.match(r"[a-z]{2}",b) else re.match(r"[a-z]{2,3}",b)[0][:2] if not b.startswith(("gar","kar","mur","rmz","cut","eye")) else b[:3]
def key(v):
    """(会話の鍵 or None, 行の順)"""
    b=base(v["f"]); g="t2" if v["g"]=="t2" else "t1"
    if g=="t1":
        m=re.match(r"^\w{3}c(\d\d)(\d\d)$",b)
        if m: return f"c{m[1]} {b[:2]}",int(m[2])
        m=re.match(r"^[a-z]{2}\d(\d\d)(\d)(\d\d)$",b)
        if m: return f"m{m[1]}-{m[2]}",int(m[3])
        m=re.match(r"^(?:garc|cutc|\w{3}c)(\d\d)(\d\d)$",b)
        if m: return f"c{m[1]} gar",int(m[2])
        m=re.match(r"^(\w{3})m(\d\d)(\d\d)$",b)
        if m: return f"{m[1]} 任務{m[2]}",int(m[3])
        m=re.match(r"^(mur|eye|gar|fac)",b)
        if m: return m[1],0
    else:
        m=re.match(r"^(?:[a-z]{2}\d|[a-z]{3})(\d\d)(\d\d)([a-z]+)$",b)
        if m: return f"m{m[1]}-{m[2]}",sum((ord(c)-96)*27**i for i,c in enumerate(m[3][::-1]))
        m=re.match(r"^(gar|kar\w*?)(\d\d)(\d\d)$",b)
        if m: return f"{m[1]} 任務{m[2]}",int(m[3])
        if b.startswith("karvic"): return "karvic",0
    return None,0
def load():
    V={}
    for l in open(C+"asr/voices.jsonl",encoding="utf8"):
        v=json.loads(l); V[v["crc"]]=v
    return V
EXTRA=set("mc1diec1 mc1hlo_1 mc3hlo_1 hm1hlo_1 hm2hlo_1 hmta0hu3 hmta0si2 hmta0si3 op1a0si5 op2a0si5 hh1a0wh1 hh1a0mo1 sg1a0mu2 ex2a0co3".split())  # 種類では除く方に入るが、言葉のある声
def keep(v):
    b=base(v["f"]); t=v["text"].strip(); code=b[3:]
    if not t or NOISE.match(t) or EFF.match(b): return False
    if b in EXTRA: return True
    if re.match(r"ms\da0wh|rb\d",b) and len(t.split())>=2 and v["lp"]>-0.65: return True  # 仮面のしもべのつぶやきと機械の声は意味がある
    if v["f"].lower().startswith("sfx/") and v["lp"]<-0.45: return False
    if v["lp"]<-0.8 and key(v)[0] is None: return False
    if DROP.match(code): return v["lp"]>-0.35 and len(t.split())>=2 and not re.match(r"a0(hu|wh|sn|co|cn|br|th|nz)|hum",code)
    if code.startswith(("a0mu","mutt")) and v["lp"]<-0.58: return False
    if re.fullmatch(r"(.)\1{6,}.*",t.split()[0]) : return False
    return True
def chunk(part,size=300):
    V=[v for v in load().values() if (v["g"]=="t2")==(part=="t2")]; K=[v for v in V if keep(v)]
    conv=collections.defaultdict(list); bark=collections.defaultdict(list)
    for v in K:
        k,n=key(v); (conv[k] if k else bark[cls(base(v["f"]))]).append((n,base(v["f"]),v))
    num=0; J={}; blocks=[]; seen={}
    for k,L in sorted(conv.items()):
        o=[f"### 会話 {k}"]
        for n,b,v in sorted(L,key=lambda x:(x[0],x[1])):
            q=(cls(b),v["text"],k) 
            if q in seen: J[seen[q]]["f"].append(v["crc"]); continue
            num+=1; seen[q]=num; J[num]=dict(en=v["text"],f=[v["crc"]],s=v["s"],who=b[:3],conv=k,id=b); o.append(f"{num}\t{b}\t{v['s']:.1f}\t{v['lp']:.2f}\t{v['text']}")
        blocks.append(o)
    for k,L in sorted(bark.items()):
        o=[f"### ひとこと {k}"]
        for n,b,v in sorted(L,key=lambda x:(x[1][3:],x[1])):
            q=(k,v["text"])
            if q in seen: J[seen[q]]["f"].append(v["crc"]); J[seen[q]]["s"]=min(J[seen[q]]["s"],v["s"]); continue
            num+=1; seen[q]=num; J[num]=dict(en=v["text"],f=[v["crc"]],s=v["s"],who=b[:3],conv=None,id=b); o.append(f"{num}\t{b}\t{v['s']:.1f}\t{v['lp']:.2f}\t{v['text']}")
        while len(o)>size+60: blocks.append(o[:size+1]); o=[o[0]]+o[size+1:]
        blocks.append(o)
    os.makedirs(C+"text/vo",exist_ok=True); json.dump(J,open(f"{C}text/vo/{part}.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    for f in os.listdir(C+"text/vo"):
        if re.match(part+r"_\d\d\.txt$",f): os.remove(C+"text/vo/"+f)
    i=0; cur=[]; n=0; out=[]
    for o in blocks:
        if n and n+len(o)>size+60: out.append(cur); cur=[]; n=0
        cur+=o+[""]; n+=len(o)
    if cur: out.append(cur)
    for i,c in enumerate(out,1): open(f"{C}text/vo/{part}_{i:02d}.txt","w",encoding="utf8",newline="\n").write("\n".join(c)+"\n")
    print(part,"聞き取り",len(V),"使う",len(K),"訳す行",num,"語",sum(len(j["en"].split()) for j in J.values()),"分割",len(out)); return V,K
def add(part,size=300):
    """前に分割した番号はそのままに、新しく聞き取った分だけを続きの番号・続きのファイルで足す"""
    P=f"{C}text/vo/{part}.json"; J=json.load(open(P,encoding="utf8")); have={c for j in J.values() for c in j["f"]}
    seen={(cls(j["id"]),j["en"],j["conv"]):n for n,j in J.items()}; num=max(map(int,J)); G=collections.defaultdict(list)
    for v in load().values():
        if (v["g"]=="t2")!=(part=="t2") or v["crc"] in have or not keep(v): continue
        b=base(v["f"]); k,n=key(v); q=(cls(b),v["text"],k)
        if q in seen:
            j=J[str(seen[q])]; j["f"].append(v["crc"]); j["s"]=min(j["s"],v["s"]); continue
        num+=1; seen[q]=num; J[str(num)]=dict(en=v["text"],f=[v["crc"]],s=v["s"],who=b[:3],conv=k,id=b); G[(0 if k else 1,k or cls(b))].append((n,b if k else b[3:]+b,num,v))
    out=[]; cur=[]; n=0
    for (z,k),L in sorted(G.items()):
        o=[(m,b,f"{i}\t{base(v['f'])}\t{v['s']:.1f}\t{v['lp']:.2f}\t{v['text']}") for m,b,i,v in L]
        if not z:
            new={i for _,_,i,_ in L}
            for i,j in J.items():
                if j["conv"]==k and int(i) not in new:
                    m=key(dict(f="x/"+j["id"]+".wav",g="t2" if part=="t2" else "tg"))[1]; o.append((m,j["id"],f"（訳済み・文脈用）{j['id']}：{j['en']}"))
        o=[("### 会話 " if not z else "### ひとこと ")+k]+[x[2] for x in sorted(o)]
        while o:
            if n and n+len(o)>size+60: out.append(cur); cur=[]; n=0
            cur+=o[:size+60]+[""]; n+=len(o[:size+60]); o=[o[0]]+o[size+60:] if len(o)>size+60 else []
    if cur: out.append(cur)
    b=max([int(f[3:5]) for f in os.listdir(C+"text/vo") if re.match(part+r"_\d\d\.txt$",f)] or [0])
    for i,c in enumerate(out,b+1): open(f"{C}text/vo/{part}_{i:02d}.txt","w",encoding="utf8",newline="\n").write("\n".join(c)+"\n")
    json.dump(J,open(P,"w",encoding="utf8"),ensure_ascii=False,indent=0); print(part,"足した行",sum(map(len,G.values())),"ファイル",[b+1+i for i in range(len(out))])
def check(part,nn):
    ids=[l.split("\t")[:3] for l in open(f"{C}text/vo/{part}_{nn}.txt",encoding="utf8") if re.match(r"\d+\t",l)]
    out={}; bad=0; order=[]
    def ng(*a):
        nonlocal bad; bad+=1; print(*a)
    for l in open(f"{C}text/vo_out/{part}_{nn}.txt",encoding="utf8"):
        l=l.rstrip("\n")
        if not l: continue
        if l.count("\t")!=1 or not l.split("\t")[0].isdigit(): ng("形が違う行:",l[:80]); continue
        a,b=l.split("\t")
        if a in out: ng(a,"番号が重複")
        out[a]=b; order.append(a)
    want=[i for i,_,_ in ids]
    for i in want:
        if i not in out: ng(i,"訳がない")
    for i in out:
        if i not in want: ng(i,"原文にない番号")
    if not bad and order!=want: ng("順番が違う")
    for i,f,s in ids:
        j=out.get(i)
        if j is None or j=="×": continue
        if not j.strip(): ng(i,f,"空"); continue
        for u in j.split("｜"):
            if len(u)>36: ng(i,f,f"区切りが長い（{len(u)} 字。36 字まで）:",u)
            if not u.strip(): ng(i,f,"空の区切り")
        n=len(j.replace("｜","")); lim=max(16,float(s)*10)
        if n>lim: ng(i,f,f"秒数に対して長い（{n} 字／{s} 秒、上限 {lim:.0f}）:",j)
        for c in j:
            try: e=c.encode("euc_jp")
            except UnicodeEncodeError: ng(i,f,"使えない字",c,hex(ord(c))); continue
            if len(e)==3 or (len(e)==2 and e[0]==0x8e): ng(i,f,"使えない字",c)
            if 0xad<=e[0]<=0xaf and len(e)==2: ng(i,f,"機種依存文字",c)
        if re.search(r'["\\!?,()…]',j.replace("……","")): ng(i,f,"記号の形（半角、または三点リーダー 1 つ）:",j)
        if re.search(r"[！？](?![！？」』）　｜……――、。]|$)",j): ng(i,f,"！？の後に全角空白がない:",j)
        if re.search(r"[a-zA-Z]{4,}",j): ng(i,f,"英語が残っている？:",j)
    print(f"{part}_{nn}: {len(ids)} 行、指摘 {bad} 件、字幕なし {sum(v=='×' for v in out.values())} 行"); return out
def split(u,s,iv):
    """区切り u を、声の出ている区間 iv に文字数の割合で割り振る → [(始,終,文)]"""
    if len(u)==1: return [(0,s,u[0])]
    iv=iv or [[0,s]]; tot=sum(b-a for a,b in iv); n=sum(map(len,u)); c=0; ts=[0.]
    for x in u[:-1]:
        c+=len(x); w=tot*c/n
        for k,(a,b) in enumerate(iv):
            if w<=b-a: break
            w-=b-a
        t=iv[k][0]+w
        # 区間の切れ目（息つぎ）が近ければ、次の声の始まりに合わせる
        e=min((iv[j][0] for j in range(1,len(iv))),key=lambda q:abs(q-t),default=None)
        if e is not None and abs(e-t)<0.9 and e>ts[-1]+0.7: t=e
        ts.append(max(t,ts[-1]+0.7))
    return [(a,b,x) for a,b,x in zip(ts,ts[1:]+[max(s,ts[-1]+0.7)],u)]
def entries(g):
    """作品 g で使う字幕 → [(種類, 音声名, [(始,終,文)])]"""
    part="t2" if g=="t2" else "t1"; tr={}
    if "--novoice" in sys.argv or not os.path.exists(f"{C}text/vo/{part}.json"): return []
    J=json.load(open(f"{C}text/vo/{part}.json",encoding="utf8")); iv=json.load(open(C+"asr/voiced.json"))
    for f in sorted(os.listdir(C+"text/vo_out")):
        if re.match(part+r"_\d\d\.txt$",f):
            for l in open(C+"text/vo_out/"+f,encoding="utf8"):
                if "\t" in l: a,b=l.rstrip("\n").split("\t"); tr[a]=b
    by={c:(n,j) for n,j in J.items() for c in j["f"]}; R={}
    for l in open(f"{C}work/snd_{g}.tsv",encoding="utf8"):
        a=l.rstrip("\n").split("\t")
        if len(a)<3 or a[2] not in by: continue
        n,j=by[a[2]]; x=tr.get(n,"×")
        if x=="×": continue
        b=base(a[0]); ty="player" if re.match("gar|gh",b) and not b.startswith("ghost") else "convo" if j["conv"] or float(a[1])>8 else "bark"
        v=(ty,b,split(x.split("｜"),float(a[1]),iv.get(a[2])))
        if b in R and R[b]!=v: print(g,"同じ名前の音声:",a[0],v[2][0][2],"／",R[b][2][0][2])
        R.setdefault(b,v)
    return sorted(R.values())
if __name__=="__main__":
    if sys.argv[1]=="check": check(sys.argv[2],sys.argv[3]); sys.exit()
    if sys.argv[1]=="add": add(sys.argv[2]); sys.exit()
    V,K=chunk(sys.argv[2]); ks={v["crc"] for v in K}
    if "-d" in sys.argv: print(" | ".join(f"{base(v['f'])} {v['lp']} {v['text'][:40]}" for v in V if v["crc"] not in ks and v["lp"]>-0.75))
