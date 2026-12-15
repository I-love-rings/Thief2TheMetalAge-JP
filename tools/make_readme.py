# README と確認メモを 3 作分作る → dist_src/README_<作品>.txt（作品名以外は共通）
import os
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\","/")+"/"
T="""PC 版「{t}」（GOG 版）日本語化パッチ
{line}

PC 版「{t}」（GOG 版）を日本語にする、非公式のパッチです。
ゲーム本体は入っていません。{need}

■ 日本語になるもの
・メニュー、設定、任務の目標、品物の名前と説明
・本、手紙、書き置き、読める看板の文章
・ムービーの台詞（字幕）
・プレイ中の台詞と独り言（字幕）
・地図に書かれた文字
{extra}
題名のロゴと、街の看板など背景の絵に描かれた英字は、英語のままです。
音声は英語のままです。

■ 入れ方
1. ゲームを終了します。
2. zip を好きな場所に展開します。
3. install.bat をダブルクリックします。
   ゲームの場所は自動で探します。見つからないときは、ゲームの入っている
   フォルダー（{exe} がある所）の場所を貼り付けてください。
4. いつもどおりゲームを起動します。

ゲームのフォルダーに書き込めないと表示されたときは、install.bat を右クリックして
「管理者として実行」を選んでください。

■ 外し方
uninstall.bat をダブルクリックすると、英語に戻ります。

■ このパッチが変えるもの
ゲームのプログラムやデータ本体（.exe、.crf）は書き換えません。
・足すもの：winmm.dll、mods\\jp フォルダー{addg}
・書き足すもの：cam_mod.ini、cam_ext.cfg{inig}
  （書き足した分は、uninstall.bat が取り除きます）
すでに別の MOD の winmm.dll があるときは、何も変えずに止まります。

■ 字幕の設定
cam_ext.cfg の「; >>> jp-patch」から「; <<< jp-patch」までが字幕の設定です。
メモ帳で書き換えられます。
・字幕を全部消す：enable_subtitles の行頭に ; を付ける
・見張りなどのひとことを消す：subtitles_hide_types bark の行を足す
・遠くの声の字幕を減らす：subtitles_max_dist_bark の数を小さくする
{zoom}install.bat をもう一度実行すると、はじめの設定に戻ります。

■ 困ったとき
・文字化けする、日本語にならない：winmm.dll と mods\\jp フォルダーがゲームの
  フォルダーにあるかを確かめ、install.bat をもう一度実行してください。
・ウイルス対策ソフトが winmm.dll を止めることがあります。日本語の文字を描くために
  ゲームが読み込むファイルです。
・ファンミッション（FM）の文章は、英語のままです。

■ フォント
BIZ UDPGothic（Copyright 2022 The BIZ UDGothic Project Authors）を使っています。
SIL Open Font License 1.1 に従います。ライセンス文は OFL.txt にあります。

■ 台詞の字幕について
ゲームに英語の台本がないため、音声認識で聞き取った英語から訳しています。聞き違いに
よる誤りが残っていることがあります。おかしな所は、下の配布元でお知らせください。

■ その他
配布元：https://github.com/I-love-rings/{repo}
このパッチは非公式のもので、開発元・発売元・販売元とは関係ありません。
使ったことで起きた問題には責任を負えません。
"""
G={"tdp":("Thief: The Dark Project","THIEF.EXE",True),"tg":("Thief Gold","THIEF.EXE",True),"t2":("Thief II: The Metal Age","Thief2.exe",False)}
for g,(t,exe,gp) in G.items():
    h=f"PC 版「{t}」（GOG 版）日本語化パッチ"
    s=T.format(repo={"tdp":"ThiefTheDarkProject-JP","tg":"ThiefGold-JP","t2":"Thief2TheMetalAge-JP"}[g],t=t,exe=exe,line="="*sum(2 if ord(c)>255 else 1 for c in h),need="" if g=="t2" else {"tdp":"\n同じ GOG 版に入っている「Thief Gold」には、別のパッチが必要です。","tg":"\n同じ GOG 版に入っている「Thief: The Dark Project」には、別のパッチが必要です。"}[g],
      extra="・GOG 版に入っているゲームパッド用 MOD の設定画面など\n" if gp else "",addg="、\n  mods\\gamepad\\locale\\japanese.ini" if gp else "",inig="、gamepad.ini" if gp else "",zoom="" if gp else "・プレイ中の文字の大きさ：d3d_disp_scaled_2d_overlay の数を変える（2 で 2 倍まで。\n  行頭に ; を付けると、拡大しない元の大きさに戻る）\n")
    open(f"{C}dist_src/README_{g}.txt","w",encoding="utf8",newline="\n").write(s)
