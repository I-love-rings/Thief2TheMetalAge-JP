# 長い台詞（5 秒超）の、声が出ている区間を測る → asr/voiced.json {crc: [[始,終],…]}
import sys,json,os,zipfile,re
import numpy as np
src=open("tools/asr_voices.py",encoding="utf8").read()
ns={}; a=src.index("import os"); b=src.index("done=set()"); head=src[a:b].replace("import av,numpy as np,ctranslate2","import av,numpy as np").replace("from faster_whisper import WhisperModel\n","").replace("from faster_whisper.tokenizer import Tokenizer\n","")
exec(head,ns); O="asr/voiced.json"; R=json.load(open(O)) if os.path.exists(O) else {}
zs={g:zipfile.ZipFile(p) for g,p in ns["Z"].items()}
for l in open("asr/voices.jsonl",encoding="utf8"):
    v=json.loads(l)
    if v["s"]<=5 or v["crc"] in R: continue
    x=ns["dec"](zs[v["g"]].read(v["f"])); n=len(x)//320; e=np.sqrt((x[:n*320].reshape(n,320)**2).mean(1)); on=e>max(0.006,np.percentile(e,95)*0.09)
    S=[]
    for i in np.flatnonzero(on):
        t=i*0.02
        if S and t-S[-1][1]<0.35: S[-1][1]=round(t+0.02,2)
        else: S.append([round(t,2),round(t+0.02,2)])
    R[v["crc"]]=[s for s in S if s[1]-s[0]>0.12] or [[0,round(len(x)/16000,2)]]
json.dump(R,open(O,"w")); print(len(R))
