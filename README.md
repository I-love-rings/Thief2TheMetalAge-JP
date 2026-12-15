# Thief II: The Metal Age 日本語化パッチ（非公式）

PC 版「Thief II: The Metal Age」（GOG 版）を日本語で遊べるようにする非公式パッチと、その翻訳・ビルド用のツールです。
メニュー・任務の目標・品物・本や手紙（1,657 項目）、ムービーの字幕、プレイ中の台詞の字幕（音声 3,292 本分）、地図の文字を日本語で表示します。音声は英語のままです。

- 配布物: [Releases](https://github.com/I-love-rings/Thief2TheMetalAge-JP/releases) の `Thief_II_JP_v*.zip`
- 利用者向けの説明: [dist_src/README_t2.txt](dist_src/README_t2.txt)（配布 zip の README.txt の元）

## 使い方（要約）

1. ゲームを終了し、zip を好きな場所に展開する
2. `install.bat` を実行する（ゲームの場所は自動で探す。見つからないときは `Thief2.exe` があるフォルダーの場所を貼り付ける）
3. いつもどおりゲームを起動する

元に戻すときは `uninstall.bat`。ゲームのプログラムやデータ本体（.exe、.crf）は書き換えません。

## 英語のまま残している所

- 音声、題名のロゴ
- 看板や手配書など、背景の絵に描かれた英字（任務に関わる一部の標識は日本語にしています）
- ファンが作った任務（FM）

## 台詞の字幕について

このゲームには英語の台本も字幕も入っていないため、プレイ中の台詞は音声認識（Whisper）で聞き取り、Claude で翻訳しました。聞き違いによる誤りが残っていることがあります。
字幕の量や大きさは `cam_ext.cfg` の `; >>> jp-patch` から `; <<< jp-patch` までの設定で変えられます（README.txt の「字幕の設定」）。

## しくみ

| 項目 | 内容 |
|---|---|
| ゲーム | Dark Engine（GOG 版は NewDark）。文章は `.crf`（zip）の中の `.STR` |
| 上書き | NewDark の `mod_path` に `mods\jp` を足し、日本語の `.STR` と字幕をそこから読ませる。書き足すのは cam_mod.ini、cam_ext.cfg で、`uninstall.bat` が足した分だけを取り除く |
| 文字の表示 | `winmm.dll`（[src/](src)）が文字の幅・描画・折り返しの関数を入口で差し替え、日本語（EUC-JP の 2 バイト文字）を描く。関数は番地ではなく命令の並びで探し、見つからなければ何もしない。日本語を含まない文字列は元の処理のまま |
| フォント | BIZ UDPGothic から作った `jpfont.dat`（[tools/make_font.py](tools/make_font.py)）。行の高さごとに字形を持ち、画面ごとの元のフォントの高さに合わせて選ぶ |
| 改行 | 日本語の字の間の改行してよい所に、幅 0 の印を入れる（[tools/jpenc.py](tools/jpenc.py)）。行頭の句読点などを避ける |
| 本のページ | 訳文を紙の枠の大きさに合わせて計算し、あふれる文はページを分ける（[tools/paginate.py](tools/paginate.py)） |
| 字幕 | NewDark 標準の字幕機能（`subtitles\english\jp_*.sub`）。長い台詞は、声の出ている区間に合わせて区切る |
| 地図 | 文字を日本語に描き直した絵を、元の絵との差分（425 枚）で配る。`install.bat` が、お使いのゲームの絵から日本語版を組み立てる |

**ゲームのデータ（英語の原文・画像・音声・プログラム）は、このリポジトリにも配布物にも入っていません。**

作り直しの手順は [HOWTO_BUILD.md](HOWTO_BUILD.md) にあります。

## ライセンス

- プログラムと訳文: MIT License（[LICENSE](LICENSE)）
- BIZ UDPGothic: Copyright 2022 The BIZ UDGothic Project Authors（https://github.com/googlefonts/morisawa-biz-ud-gothic ）、SIL Open Font License 1.1（[fonts/OFL.txt](fonts/OFL.txt)）。配布 zip の `jpfont.dat` と地図の差分には、このフォントから作った文字の画像が入っていて、同じライセンスに従います

非公式のパッチです。ゲームの開発元・販売元とは関係ありません。
