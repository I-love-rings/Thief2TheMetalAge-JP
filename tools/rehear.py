# 長い台詞・確からしさの低い台詞を、別の設定で聞き直す → asr/rehear.jsonl   python tools/rehear.py t1|t2
import sys,json,zipfile,os,time
src=open("tools/asr_voices.py",encoding="utf8").read(); ns={}; exec(src[src.index("import os"):src.index("done=set()")],ns)
part=sys.argv[1]; J=json.load(open(f"text/vo/{part}.json",encoding="utf8")); need={c for j in J.values() for c in j["f"]}
O="asr/rehear.jsonl"; done={json.loads(l)["crc"] for l in open(O,encoding="utf8")} if os.path.exists(O) else set()
zs={g:zipfile.ZipFile(p) for g,p in ns["Z"].items()}; M=ns["WhisperModel"]("medium.en",device="cpu",compute_type="int8",cpu_threads=8,local_files_only=True)
L=[json.loads(l) for l in open("asr/voices.jsonl",encoding="utf8")]
L=[v for v in L if v["crc"] in need and v["crc"] not in done and (v["s"]>7 or v["s"]>2.5 and v["lp"]<-0.35)]; L.sort(key=lambda v:-v["s"]); print(len(L),flush=True)
t0=time.time()
with open(O,"a",encoding="utf8") as o:
    for n,v in enumerate(L,1):
        s,_=M.transcribe(ns["dec"](zs[v["g"]].read(v["f"])),language="en",beam_size=5,condition_on_previous_text=False); s=list(s)
        o.write(json.dumps(dict(crc=v["crc"],f=v["f"],s=v["s"],old=v["text"],new=" ".join(q.text.strip() for q in s),lp=round(min([q.avg_logprob for q in s] or [-9]),2)),ensure_ascii=False)+"\n"); o.flush()
        if n%25==0: print(n,round(time.time()-t0),flush=True)
print("終わり",len(L),round(time.time()-t0))
