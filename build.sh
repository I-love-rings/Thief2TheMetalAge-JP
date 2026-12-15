#!/bin/sh
# 表示用 DLL を作る（Python の ziglang を使う）
cd "$(dirname "$0")/src" || exit 1
# zig のキャッシュは作業フォルダの中に置く（AppData に書かせない）
T="$(cd .. && { pwd -W 2>/dev/null || pwd; })/work/tmp/zig"; mkdir -p "$T"; export ZIG_GLOBAL_CACHE_DIR="$T/global" ZIG_LOCAL_CACHE_DIR="$T/local"
python -m ziglang rc -fo ../build/winmm.res winmm.rc || exit 1
python -m ziglang cc -target x86-windows-gnu -shared -O2 -s -mno-sse -fno-sanitize=all -Wall -o ../build/winmm.dll winmm.c proxy_gen.c hook.c jptext.c winmm.def ../build/winmm.res -luser32
