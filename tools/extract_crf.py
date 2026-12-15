# 元の crf から文字・図・フォント・スキーマだけを作業フォルダの orig\ に取り出す（音声は一覧だけ）
import zipfile,os,glob,sys
R="D:/日本語化パッチ"; G="D:/GOG Galaxy/Games"
GAMES={"tdp":("Thief The Dark Project 日本語化パッチ",G+"/Thief/Thief The Dark Project"),
 "tg":("Thief Gold 日本語化パッチ",G+"/Thief/Thief Gold"),
 "t2":("Thief II 日本語化パッチ",G+"/Thief 2 - The Metal Age")}
EXT={".str",".fon",".pcx",".bin",".sub",".gif",".tga",".dds",".png"}
for k,(w,g) in GAMES.items():
    for f in glob.glob(g+"/**/*.crf",recursive=True):
        rel=os.path.relpath(f,g).replace("\\","/"); z=zipfile.ZipFile(f)
        base=os.path.basename(f).lower()
        if base in("snd.crf","motions.crf","mesh.crf"):
            os.makedirs(f"{R}/{w}/work",exist_ok=True)
            open(f"{R}/{w}/work/{base}.list.txt","w",encoding="utf-8").write("\n".join(f"{i.filename}\t{i.file_size}" for i in z.infolist()))
            continue
        if base in("fam.crf","obj.crf","bitmap.crf"): continue
        for i in z.infolist():
            if i.is_dir(): continue
            if os.path.splitext(i.filename)[1].lower() in EXT:
                o=f"{R}/{w}/orig/crf/{rel}/{i.filename}"; assert ".." not in i.filename
                os.makedirs(os.path.dirname(o),exist_ok=True); open(o,"wb").write(z.read(i))
