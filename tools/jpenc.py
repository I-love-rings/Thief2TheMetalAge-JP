# 訳文（UTF-8）→ ゲーム用の EUC-JP。日本語の字の間の、改行してよい所に 0x20 を入れる。
import re,unicodedata
NG_HEAD=set("、。，．・：；？！゛゜ヽヾゝゞ々ー’”）〕］｝〉》」』】ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ…―～〜)]}!?,.:;'\"%")
NG_TAIL=set("‘“（〔［｛〈《「『【([{")
PAIR=set("…―")            # 同じ字が続くとき離さない
SUB={"—":"―","–":"―","〜":"～","−":"－","‥":"…","\u00a0":" ","♪":"♪"}
class BadChar(Exception): pass
def jp(c): return ord(c)>0x7f
def norm(s): return "".join(SUB.get(c,c) for c in s)
def to_bytes(c):
    if ord(c)<0x80: return c.encode()
    c2={"～":"〜","－":"−","―":"―"}.get(c,c)
    for x in (c,c2):
        for cd in ("euc_jp","euc_jis_2004"):
            try: b=x.encode(cd)
            except UnicodeEncodeError: continue
            if len(b)==2 and all(0xa1<=v<=0xfe for v in b): return b
    raise BadChar(c)
def enc(s,marks=True):
    """%d や %s、英単語の途中では切らない。半角空白は、日本語に接するとき 0x04 にする"""
    s=norm(s); out=bytearray(); n=len(s)
    if not any(map(jp,s)): return s.encode("ascii")
    for i,c in enumerate(s):
        if i and marks:
            p=s[i-1]
            if (jp(p) or jp(c)) and p not in "\n " and c not in "\n " and c not in NG_HEAD and p not in NG_TAIL \
               and not(p==c and c in PAIR): out+=b" "
        if c==" " and ((i and jp(s[i-1])) or (i+1<n and jp(s[i+1]))):
            out+=b"\x04"
            if i+1<n and marks and s[i+1] not in NG_HEAD and s[i+1] not in "\n ": out+=b" "
        else: out+=to_bytes(c)
    return bytes(out)
