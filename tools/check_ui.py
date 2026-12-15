# 画面のボタンの文字が、枠の横幅に収まるかを確かめる（ゲームの幅の計算＝test/t.exe を使う）
#   python tools/check_ui.py [all]   英語がちょうど入る大きさのフォントを、その画面のフォントとみなす
import sys,json,struct,zipfile,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import layout; from jpenc import enc
C=layout.C; Z={"t2":["D:/GOG Galaxy/Games/Thief 2 - The Metal Age/RES/intrface.crf"],"tg":["D:/GOG Galaxy/Games/Thief/Thief Gold/patches/intrface.crf","D:/GOG Galaxy/Games/Thief/Thief Gold/res/intrface.crf"],"tdp":["D:/GOG Galaxy/Games/Thief/Thief The Dark Project/patches/intrface.crf","D:/GOG Galaxy/Games/Thief/Thief The Dark Project/res/intrface.crf"]}
# 枠のファイル, 文のファイル, [文の名前（枠の順。None は文なし）]
S=[("mainr","main",["new_game","load_game","options","credits","intro","quit"]),
("newgamer","newgame",["difficulty","diff_0","diff_1","diff_2",None,None,"options","cancel"]),
("simr","simmenu",["load_game","save_game","map","objectives","options","restart","continue","quit"]),
("objctivr","objctiv",["map","done",None]),("mapr","map",[None,None,None,"goals","done"]),
("gamelodr","gamelod",[None,None,"load","done"]),("gamesavr","gamesav",[None,None,"save","done"]),("bndloadr","bndload",[None,None,"load","done"]),("bndsaver","bndsave",[None,None,"save","done"]),
("loadingr","loading",[None,None,None,"difficulty","continue"]),("debriefr","debrief",[None,"menu","continue","restart"]),
("optiontr","options",["tab_0","tab_1","tab_2","tab_3"]),("optionsr","options",["done"]),("optionbr","options",["bind_0","bind_1","bind_2"]),
("loadoutr","loadout",["title_0","title_1","title_2",None,None,None,None,None,None,"clear",None,None,"play","briefing"])]
# 選ばれる値も含めて、いちばん長くなる組み合わせ
def opt(L):
    o=[]
    for k in L:
        if re.match("control_[1-5]|videob_[2-4]|audio_[1-4]|gameopt",k): o+=[(k,x) for x in (("misc_5","misc_6") if k=="control_5" else ("misc_7","misc_8") if k=="gameopt_0" else ("misc_1","misc_4"))]
        elif re.match("control_0|videob|audio_0|gamma|volume|ambient|mouse_sens",k): o.append((k,None))
    return o
def main():
    src=json.load(open(C+"text/src.json",encoding="utf8")); ja=json.load(open(C+"text/ja.json",encoding="utf8")); al="all" in sys.argv; bad=0
    for g in ("tdp","tg","t2"):
        zs=[zipfile.ZipFile(p) for p in Z[g]]; R={}; F={}; os.makedirs(C+"work/tmp/fon",exist_ok=True)
        for z in zs:
            for i in z.infolist():
                n=i.filename.lower()
                if n.endswith("r.bin") and "/" not in n: R.setdefault(n[:-4],[(a,b,c-a,d-b) for a,b,c,d in struct.iter_unpack("<4h",z.read(i))])
                if n.startswith("fontaa"): p=f"{C}work/tmp/fon/{g}_{n}"; F.setdefault(int(n[6:8]),p); open(p,"wb").write(z.read(i))
        def strs(n):
            A={}
            for f,L in src[g].items():
                if f.lower().endswith(f"intrface.crf/english/{n}.str"):
                    for k,e in L: A.setdefault(k,(e,ja[g].get(f,{}).get(k,e)))
            return A
        Q=[]
        for rb,sf,keys in S:
            if rb not in R: print(g,rb,"なし"); continue
            T=strs(sf)
            for k,r in zip(keys,R[rb]):
                if k and k in T: Q.append((rb,k,r[2],r[3],*T[k]))
        T=strs("options")
        for k,v in opt(T): 
            w={"audio_1":218,"audio_2":218,"audio_3":218,"audio_4":218,"videob_2":239 if len(R["optionar"])>8 else 481,"videob_3":227 if len(R["optionar"])>8 else 481}.get(k,298 if re.match("gamma|volume|ambient|mouse",k) else 481)
            Q.append(("options",k+("+"+v if v else ""),w,27 if w!=298 else 22,*(T[k][i]+(T[v][i] if v else "") for i in(0,1))))
        fs=sorted(F); W={}
        for x in fs:
            m=layout.measure(g,[(F[x],2000,t) for q in Q for t in (q[4].encode("cp1252","replace"),enc(q[5]))]); W[x]=[a[1] for a in m]
        for i,(rb,k,w,h,e,j) in enumerate(Q):
            en={x:W[x][2*i] for x in fs}; jp={x:W[x][2*i+1] for x in fs}; f=max([x for x in fs if x<=h+2] or [fs[0]]); o=jp[f]>w; bad+=o
            if o or al: print(g,rb,k,f"枠 {w}x{h} 字 {f}：英 {en[f]} 日 {jp[f]}","はみ出し" if o else "","|",e,"|",j)
    print("はみ出し",bad)
if __name__=="__main__": main()
