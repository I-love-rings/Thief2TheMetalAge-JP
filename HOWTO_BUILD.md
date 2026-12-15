# 作り直しの手順

Windows と Python 3（Pillow、numpy、ziglang）を使います。手元の作業をそのまま載せたもので、道具の中のゲームや作業フォルダの場所は直に書かれています。`tools/*.py` の `D:/…` の行を、お使いの環境に合わせて書き換えてください。

道具は Thief: The Dark Project、Thief Gold、Thief II: The Metal Age の 3 作で共通です。作品の略号は `tdp`、`tg`、`t2` で、このリポジトリに入っている訳文は `t2` の分だけです。ほかの作品を処理しようとして止まる所は、作品の一覧から外してください。

## 用意するもの
- [BIZ UDPGothic](https://github.com/googlefonts/morisawa-biz-ud-gothic) の ttf 2 つ（Regular、Bold）を `fonts/` に置く
- GOG 版のゲーム（データの取り出しと、地図の差分作りに使う）

## 手順
1. `extract_crf.py`、`extract_str.py`：ゲームから英語の文章を取り出す（`text/src.json`。公開しない）
2. `snd_inventory.py`：音声の一覧（`work/snd_t2.tsv`）を作る
3. `build.sh`：文字を表示する `winmm.dll` を作る
4. `book_ramps.py`、`make_font.py`：日本語の字形 `build/jpfont.dat` を作る。引数に、使う字を集める訳文のファイルを並べる
5. `build_mod.py`：訳文から `.STR` と字幕を作る（`build/mod_t2/`）
6. `maps_list.py`、`maps_build.py`、`art_build.py`、`make_mapdiff.py`：地図を描き直して差分を作る（`build/maps_t2.dat`）
7. `pack.py`：配布フォルダと zip を作る

## 訳文のファイル
| ファイル | 内容 |
|---|---|
| `text/ja.json` | 画面の文字、本、目標の訳（ファイル名と鍵名 → 日本語。原文は含まない） |
| `text/movies_*.txt` | ムービー字幕（秒数と訳） |
| `text/vo/t2.json` | 音声の番号と、音声ファイルの CRC32 の対応 |
| `text/vo_out/t2_01.txt` | 音声の訳（番号と訳。`｜` は字幕の区切り） |
| `asr/voiced.json` | 長い台詞の、声が出ている区間 |
| `maps/labels/` | 地図の文字の位置と訳 |
| `text/glossary.md` | 用語集 |

音声の聞き取りには faster-whisper（medium.en）を使いました（`asr_voices.py`、`rehear.py`、`voiced.py`）。
