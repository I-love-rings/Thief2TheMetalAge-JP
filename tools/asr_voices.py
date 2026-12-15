# プレイ中の音声を全部聞き取る（CRC で重複を除く。途中から再開できる）→ asr/voices.jsonl
import os,io,sys,time,zipfile,json
os.environ["HF_HUB_OFFLINE"]="1"
import av,numpy as np,ctranslate2
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
Z={"tg":"D:/GOG Galaxy/Games/Thief/Thief Gold/res/snd.crf","tdp":"D:/GOG Galaxy/Games/Thief/Thief The Dark Project/res/snd.crf","t2":None}
import glob
Z["t2"]=[p for p in glob.glob("D:/GOG Galaxy/Games/Thief 2 - The Metal Age/**/*.crf",recursive=True) if os.path.basename(p).lower()=="snd.crf"][0]
SKIP={"feet","doors","spider","frog","burrick","bugbeast","testvoic"}
OUT="asr/voices.jsonl"
def dec(b,sr=16000):
    c=av.open(io.BytesIO(b)); rs=av.AudioResampler(format="s16",layout="mono",rate=sr); o=[]
    for pk in c.demux(audio=0):
        try: fr=pk.decode()
        except av.error.InvalidDataError: continue
        for f in fr: o+=[x.to_ndarray().reshape(-1) for x in rs.resample(f)]
    o+=[x.to_ndarray().reshape(-1) for x in rs.resample(None)]
    return np.concatenate(o).astype(np.float32)/32768
done=set()
if os.path.exists(OUT): done={json.loads(l)["crc"] for l in open(OUT,encoding="utf8") if l.strip()}
J=[]
for g in ("tg","tdp","t2"):
    for l in open(f"work/snd_{g}.tsv",encoding="utf8").read().split("\n"):
        a=l.split("\t")
        if len(a)<4: continue
        top=a[0].split("/")[0].lower()
        if top in SKIP: continue
        J.append((1 if top=="sfx" else 0,g,a[0],float(a[1]),a[2]))
J.sort(key=lambda x:x[0])
zs={g:zipfile.ZipFile(p) for g,p in Z.items()}
M=WhisperModel("medium.en",device="cpu",compute_type="int8",cpu_threads=14,local_files_only=True)
tk=Tokenizer(M.hf_tokenizer,False)
HP={"t2":tk.encode(" Garrett, taffer, Karras, Mechanists, the Builder, Hammerites, Pagans, Viktoria, Sheriff Truart, Angelwatch.")}
HP["tg"]=HP["tdp"]=tk.encode(" Garrett, taffer, Hammerites, the Builder, Keepers, the Trickster, Constantine, Lord Bafford, Ramirez.")
out=open(OUT,"a",encoding="utf8"); t0=time.time(); n=0
for k,g,name,sec,crc in J:
    if crc in done: continue
    if k and (sec<1.5 or sec>30): continue
    done.add(crc)
    try:
        x=dec(zs[g].read(name)); d=len(x)/16000
        if d>24:
            s,_=M.transcribe(x,language="en",beam_size=5,condition_on_previous_text=True,vad_filter=True)
            s=[(round(q.start,2),round(q.end,2),q.text.strip(),round(q.avg_logprob,2)) for q in s]
            r=dict(text=" ".join(q[2] for q in s),seg=s,lp=min([q[3] for q in s] or [0]),ns=0)
        else:
            L=int(max(12,min(30,d+6)))*100
            p=np.concatenate([np.zeros(3200,np.float32),x]); p=np.pad(p,(0,max(0,L*160-len(p))))[:L*160]
            f=M.feature_extractor(p)[:,:L]
            F=ctranslate2.StorageView.from_array(np.ascontiguousarray(f[None]).astype("float32"))
            ts=d>6
            pr=[tk.sot_prev]+HP[g]+[tk.sot]+([] if ts else [tk.no_timestamps])
            q=M.model.generate(F,[pr],beam_size=5,max_length=200,return_scores=True,return_no_speech_prob=True)[0]
            ids=q.sequences_ids[0]
            if ts:
                s=[];cur=[];st=0.
                for i in ids:
                    if i>=tk.timestamp_begin:
                        v=(i-tk.timestamp_begin)*0.02-0.2
                        if cur: s.append((round(st,2),round(v,2),tk.decode(cur).strip())); cur=[]
                        st=max(0,v)
                    elif i<tk.eot: cur.append(i)
                if cur: s.append((round(st,2),round(d,2),tk.decode(cur).strip()))
                r=dict(text=" ".join(a[2] for a in s),seg=s)
            else: r=dict(text=tk.decode([i for i in ids if i<tk.eot]).strip())
            r["lp"]=round(q.scores[0],2); r["ns"]=round(q.no_speech_prob,2)
    except Exception as e: r=dict(text="",err=repr(e)[:80])
    r.update(g=g,f=name,s=sec,crc=crc); out.write(json.dumps(r,ensure_ascii=False)+"\n"); out.flush(); n+=1
    if n%200==0: print(n,round(time.time()-t0),name,flush=True)
print("終わり",n,round(time.time()-t0))
