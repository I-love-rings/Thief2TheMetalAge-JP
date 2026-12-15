# 全 .str を読み、text/src.json に {作品: {相対パス: [[鍵, 英文], ...]}} を、text/units.json に重複を除いた訳す単位を書く
import glob,os,re,json,collections
R="D:/日本語化パッチ/"; C=R+"Thief 共通（Dark Engine）/"
G={"tg":"Thief Gold","tdp":"Thief The Dark Project","t2":"Thief II"}
def parse(s):
    out=[]; i=0; n=len(s); line=1
    while i<n:
        c=s[i]
        if c in " \t\r\n": i+=1; continue
        if s.startswith("//",i): i=s.find("\n",i); i=n if i<0 else i; continue
        m=re.compile(r"([^\s:\"]+)[ \t]*:\s*").match(s,i)
        if not m: 
            j=s.find("\n",i); out.append((None,s[i:j if j>0 else n])); i=j if j>0 else n; continue
        k=m.group(1); i=m.end()
        if i>=n or s[i]!='"': out.append((None,"値なし "+k)); j=s.find("\n",i); i=j if j>0 else n; continue
        i+=1; v=""
        while i<n and s[i]!='"':
            if s[i]=="\\" and i+1<n:
                v+={"n":"\n","t":"\t"}.get(s[i+1],s[i+1]); i+=2
            else: v+=s[i]; i+=1
        i+=1; out.append((k,v))
        j=s.find("\n",i); i=j if j>=0 else n
    return out
def main():
    src={}; bad=[]
    for g,d in G.items():
        src[g]={}
        for f in sorted(glob.glob(R+d+" 日本語化パッチ/orig/crf/**/*",recursive=True)):
            if not f.lower().endswith(".str"): continue
            rel=os.path.relpath(f,R+d+" 日本語化パッチ/orig/crf").replace("\\","/"); lo=rel.lower()
            if any(x in lo for x in("/french/","/german/","/rcs/","editor.crf")): continue
            raw=open(f,"rb").read(); t=raw.decode("cp1252").replace("\r\n","\n").replace("\r","\n").replace("\x1a","")
            es=parse(t)
            for k,v in es:
                if k is None and v.strip(): bad.append((g,rel,v[:80]))
            src[g][rel]=[[k,v] for k,v in es if k]
    json.dump(src,open(C+"text/src.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
    return src,bad
if __name__=="__main__":
    src,bad=main(); print("読めない行",len(bad)); [print(b) for b in bad[:40]]
    for g,x in src.items(): print(g,len(x),"ファイル",sum(map(len,x.values())),"項目",sum(len(v.split()) for f in x.values() for k,v in f),"語")
    al=collections.OrderedDict()
    for g,x in src.items():
        for f,es in x.items():
            for k,v in es: al.setdefault(v,[]).append((g,f,k))
    print("重複なし",len(al),sum(len(v.split()) for v in al))
    print(collections.Counter(c for v in al for c in v if ord(c)>126 or ord(c)<32))
    d=collections.Counter(); 
    for g,x in src.items():
        for f,es in x.items(): d[g,re.sub(r"[^/]*$","",f)]+=sum(len(v.split()) for k,v in es)
    [print(k,v) for k,v in d.items()]
