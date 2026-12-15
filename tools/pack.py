# 配布フォルダと zip を作る → <作品> 日本語化パッチ/dist/   python tools/pack.py [--nozip]
import os,sys,json,shutil,zipfile
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")+"/"; R=os.path.dirname(C[:-1])+"/"
CFG=["enable_subtitles","subtitles_bg_textwidth","subtitles_bg_color 0 0 0 160","subtitles_extra_time 800","subtitles_max_count 4","subtitles_max_dist_bark 60","subtitles_color_player 255 236 170","movsubtitles_bg_textwidth","movsubtitles_bg_color 0 0 0 160"]
G={"tdp":dict(title="Thief: The Dark Project",dir="Thief The Dark Project",zip="Thief_The_Dark_Project_JP",exe="THIEF.EXE",need=["THIEF.EXE","cam_mod.ini","cam_ext.cfg","miss1.mis"],deny=["miss15.mis"],sub=["Thief The Dark Project"],gamepad=True),
"tg":dict(title="Thief Gold",dir="Thief Gold",zip="Thief_Gold_JP",exe="THIEF.EXE",need=["THIEF.EXE","cam_mod.ini","cam_ext.cfg","miss15.mis"],deny=[],sub=["Thief Gold"],gamepad=True),
"t2":dict(title="Thief II: The Metal Age",dir="Thief II",zip="Thief_II_JP",exe="Thief2.exe",need=["Thief2.exe","cam_mod.ini","cam_ext.cfg","RES/intrface.crf"],deny=[],sub=[],gamepad=False)}
def bat(mode): return ('@echo off\r\nsetlocal\r\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0data\\install.ps1" -Mode '+mode+' %*\r\necho.\r\nif not defined JP_NOPAUSE pause\r\n').encode("ascii")
TRIAL="--trial" in sys.argv  # 表示の確かめ用の試し版（音声の字幕なし）
for g,m in G.items():
    if TRIAL: m["zip"]+="_trial"
    D=f"{R}{m['dir']} 日本語化パッチ/dist/"; T=D+m["zip"]+"/"
    if os.path.isdir(T): shutil.rmtree(T)
    os.makedirs(T+"data"); info={k:m[k] for k in("title","exe","need","deny","sub","gamepad")}; info["cfg"]=CFG+(["d3d_disp_scaled_2d_overlay 64"] if g=="t2" else [])  # T2 だけ画面の文字の拡大が無効なので、TDP/TG の GOG 版と同じ設定にそろえる
    json.dump(info,open(T+"data/info.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
    open(T+"data/install.ps1","wb").write(b"\xef\xbb\xbf"+open(C+"dist_src/install.ps1",encoding="utf-8-sig").read().replace("\r\n","\n").replace("\n","\r\n").encode("utf8"))
    open(T+"install.bat","wb").write(bat("install")); open(T+"uninstall.bat","wb").write(bat("uninstall"))
    shutil.copytree(f"{C}build/mod_{g}",T+"data/jp"); shutil.copy(C+"build/jpfont.dat",T+"data/jp/"); shutil.copy(f"{C}build/maps_{g}.dat",T+"data/maps.dat"); shutil.copy(C+"build/winmm.dll",T+"data/")
    if m["gamepad"]: shutil.copy(C+"gamepad/japanese.ini",T+"data/")
    shutil.copy(C+"fonts/OFL.txt",T+"OFL.txt")
    r=f"{C}dist_src/README_{g}.txt"
    if os.path.exists(r): open(T+"README.txt","wb").write(b"\xef\xbb\xbf"+("【試し版】日本語がゲームで正しく出るかを確かめるための版です。プレイ中の台詞の字幕は、まだ入っていません。\r\n\r\n" if TRIAL else "").encode("utf8")+open(r,encoding="utf8").read().replace("\n","\r\n").encode("utf8"))
    else: print("README なし",g)
    if "--nozip" not in sys.argv:
        z=D+m["zip"]+("" if TRIAL else "_v1.0.0")+".zip"
        with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as f:
            for a,_,b in os.walk(T):
                for x in sorted(b): p=os.path.join(a,x); f.write(p,m["zip"]+"/"+os.path.relpath(p,T).replace("\\","/"))
        print(g,os.path.getsize(z))
