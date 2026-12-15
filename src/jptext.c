/* Thief シリーズ（NewDark）日本語表示
 * 描画・幅・幅高・折り返しの 4 関数を入口で差し替え、EUC-JP の字を
 * 「1 区 1 枚の LG フォント」に変換して、元の描画関数に描かせる。
 *
 * 訳文の決まり
 *   日本語の字   EUC-JP（2 バイトとも A1〜FE）
 *   0x20         日本語の字に隣り合うものは「改行してよい印」（幅 0、描かない）。
 *                英数字どうしの間なら普通の空白
 *   0x04         日本語の文の中の、見える半角空白
 *   0x0A / 0x01  改行 / 折り返しで入った改行（0x01 はゲームが 0x20 に戻す）
 *   0x02         描かない（元のゲームの決まり）
 */
#include <windows.h>
#include "jptext.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;

#define F_TYPE(f)  (*(u16*)(f))
#define F_H(f)     (*(short*)((u8*)(f)+0x52))
#define F_RB(f)    (*(u16*)((u8*)(f)+0x50))
#define F_BITS(f)  ((u8*)(f)+*(u32*)((u8*)(f)+0x4c))
#define HI(c)      ((u8)((c)-0xA1)<=0x5D)

void *o_width,*o_wh,*o_draw,*o_wrap;
static u8 *D; static u32 nset,nramp; static u8 *sets,*ramps;
#define MAXSET 24
#define MAXRAMP 24
static void *pages[MAXSET][MAXRAMP+2][95];
static CRITICAL_SECTION cs;

static void *zalloc(u32 n){ return VirtualAlloc(0,n,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE); }

int jp_load(const WCHAR *path){
    HANDLE h=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,0,OPEN_EXISTING,0,0); DWORD n,r=0;
    if(h==INVALID_HANDLE_VALUE) return 0;
    n=GetFileSize(h,0); D=zalloc(n+16);
    if(!D||!ReadFile(h,D,n,&r,0)||r!=n||n<32||*(u32*)D!=0x31464A44){ CloseHandle(h); D=0; return 0; }
    CloseHandle(h);
    nset=((u32*)D)[1]; nramp=((u32*)D)[2]; sets=D+16; ramps=D+((u32*)D)[3];
    if(nset>MAXSET||nramp>MAXRAMP){ D=0; return 0; }
    InitializeCriticalSection(&cs); return 1;
}

/* 行の高さに合う字の組（同じ高さ、なければそれ以下で最大） */
static int set_for(int h){
    int i,b=0; for(i=0;i<(int)nset;i++) if(*(u16*)(sets+8*i)<=h) b=i; return b;
}
static u8 *page_data(int s,int p){
    u8 *q=D+*(u32*)(sets+8*s+4); u32 o=((u32*)q)[p]; return o?q+o:0;
}
/* 本の画面のフォントを、点を拾って見分ける。-1=空の字 -2=知らないフォント */
static int ramp_for(void *f){
    u32 n=F_RB(f)*(u32)F_H(f),st,i,h=2166136261u,any=0; u8 *b=F_BITS(f);
    if(F_H(f)<=0||n<512) return -2;
    st=n/512; for(i=0;i<512;i++){ any|=b[i*st]; h=(h^b[i*st])*16777619u; }
    if(!any) return -1;
    for(i=0;i<nramp;i++) if(*(u32*)(ramps+36*i)==h) return i;
    return -2;
}
static int cwidth(int s,int p,int c){ u8 *q=page_data(s,p); return q?q[c]:0; }

/* 元の LG フォントと同じ形の入れ物を作る（作ったら捨てない：ゲームが番地で覚えるため） */
static void *page_font(int s,int p,int k,int H){
    void **slot=&pages[s][k][p]; u8 *q,*f,*src,*bits; int i,x,y,W=0,n,h,first,srb,top; short *t;
    if(*slot) return *slot;
    q=page_data(s,p); if(!q) return 0;
    n=p?94:95; first=p?0xA1:0x20; h=*(u16*)(sets+8*s);
    for(i=0;i<n;i++) W+=q[i];
    top=0x54+2*(n+1); top=(top+15)&~15;
    EnterCriticalSection(&cs);
    if(!*slot&&(f=zalloc(top+W*h+16))){
        *(u16*)f=k>=2?0xCCCC:1; *(short*)(f+0x24)=first; *(short*)(f+0x26)=first+n-1;
        *(u32*)(f+0x48)=0x54; *(u32*)(f+0x4c)=top; *(short*)(f+0x50)=W; *(short*)(f+0x52)=h;
        t=(short*)(f+0x54); for(x=i=0;i<n;i++){ t[i]=x; x+=q[i]; } t[n]=x;
        src=q+96; srb=(W+1)/2; bits=f+top;
        for(y=0;y<h;y++) for(x=0;x<W;x++){
            int a=src[y*srb+x/2]; a=x&1?a>>4:a&15;
            if(k>=2){ u8 *r=ramps+36*(k-2)+4;
                if(r[16]&&a<8){ /* 彫り文字：右下に明るい縁 */
                    int e=0; if(x&&y){ e=src[(y-1)*srb+(x-1)/2]; e=(x-1)&1?e>>4:e&15; }
                    a=e>a+3?r[16+e]:r[a];
                } else a=r[a];
            }
            bits[y*W+x]=a;
        }
        *slot=f;
    }
    LeaveCriticalSection(&cs); return *slot;
}

int __cdecl jp_is(const u8 *s){
    if(!D||!s) return 0;
    for(;*s;s++) if(HI(*s)&&HI(s[1])) return 1;
    return 0;
}
static int is_mark(const u8 *base,const u8 *p){ /* 0x20 が幅 0 の印か */
    return (p>base&&(p[-1]>=0xA1||p[-1]==4))||p[1]>=0xA1||p[1]==4;
}
/* 1 字読む。戻り: 次の位置、*w 幅、*pg 区（-1=描かない）、*c 字 */
static const u8 *next(const u8 *base,const u8 *p,int s,int *w,int *pg,int *c){
    u8 a=*p; *w=0; *pg=-1; *c=0;
    if(HI(a)&&HI(p[1])){ *pg=a-0xA0; *c=p[1]; *w=cwidth(s,*pg,*c-0xA1); return p+2; }
    if(a==0x04||(a==0x20&&!is_mark(base,p))){ *w=cwidth(s,0,0); return p+1; }
    if(a>0x20&&a<0x7F){ *pg=0; *c=a; *w=cwidth(s,0,a-0x20); }
    return p+1;
}
void __cdecl jp_wh(const u8 *str,void *f,short *pw,short *ph){
    int s=set_for(F_H(f)),w=0,m=0,n=1,cw,pg,c; const u8 *p=str;
    while(*p){
        if(*p==10||*p==1){ if(w>m)m=w; w=0; n++; p++; continue; }
        p=next(str,p,s,&cw,&pg,&c); w+=cw;
    }
    if(w>m)m=w;
    if(pw)*pw=m; if(ph)*ph=n*F_H(f);
}
int __cdecl jp_width(const u8 *str,void *f){ short w; jp_wh(str,f,&w,0); return w; }

int __cdecl jp_wrap(u8 *str,void *f,int width){
    int s=set_for(F_H(f)),n=0,w,cw,pg,c; u8 *p=str,*last,*b; width=(short)width;
    for(b=str;*b;b++) if(*b==1) *b=0x20;
    while(*p){
        w=0; last=b=0;
        for(;;){
            if(!*p||*p==10||*p==0x20){
                if(w>width&&last){ b=last; break; }
                if(!*p) break;
                if(*p==10){ p++; break; }
                if(w>width){ b=p; break; }
                last=p;
            }
            p=(u8*)next(str,p,s,&cw,&pg,&c); w+=cw;
        }
        n++;
        if(b){ *b=1; p=b+1; }
    }
    return n;
}
int __cdecl jp_draw(void *f,const u8 *str,int x,int y){
    int H=F_H(f),s=set_for(H),k=0,X=x,cw,pg,c,cur,rx,n,dy; const u8 *p=str; u8 run[128]; void *pf;
    if(F_TYPE(f)==0xCCCC){ k=ramp_for(f); if(k==-1) return 0; if(k==-2) k=0; else k+=2; }
    dy=(H-*(u16*)(sets+8*s))/2;
    cur=-1; n=0; rx=x;
    for(;;){
        const u8 *q=p; int end=!*p||*p==10||*p==1;
        if(!end){ q=next(str,p,s,&cw,&pg,&c); } else { pg=-1; cw=0; }
        if(n&&(end||pg!=cur||n>=126)&&!(pg<0&&!cw&&!end)){
            run[n]=0; if((pf=page_font(s,cur,k,H))) call_draw(pf,run,rx,y+dy);
            n=0;
        }
        if(!*p) break;
        if(end){ p++; x=X; y+=H; cur=-1; continue; }
        if(pg>=0){ if(!n){ rx=x; cur=pg; } run[n++]=c; }
        x+=cw; p=q;
    }
    return 0;
}
