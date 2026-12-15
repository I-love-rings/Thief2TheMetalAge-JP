/* 4 関数を探して入口を書き換える。番地は決め打ちせず、命令の並びで探す。
 * どれか 1 つでも「ちょうど 1 か所」に決まらなければ何もしない（英語のまま動く）。 */
#include <windows.h>
#include "jptext.h"
typedef unsigned char u8;
#define X(n) __attribute__((naked)) void n(void)

/* 元の関数は呼び出し側が eax 以外のレジスタの保持をあてにしているため、全部退避する */
X(hk_width){ __asm__("pushal\n push %eax\n call _jp_is\n add $4,%esp\n test %eax,%eax\n popal\n jz 1f\n"
  "pushal\n push %edx\n push %eax\n call _jp_width\n add $8,%esp\n mov %eax,28(%esp)\n popal\n ret\n1: jmp *_o_width"); }
X(hk_wh){ __asm__("pushal\n push 36(%esp)\n call _jp_is\n add $4,%esp\n test %eax,%eax\n popal\n jz 1f\n"
  "pushal\n push 44(%esp)\n push 44(%esp)\n push %edx\n push 48(%esp)\n call _jp_wh\n add $16,%esp\n popal\n ret\n1: jmp *_o_wh"); }
X(hk_draw){ __asm__("pushal\n push 40(%esp)\n call _jp_is\n add $4,%esp\n test %eax,%eax\n popal\n jz 1f\n"
  "pushal\n push %eax\n push 48(%esp)\n push 48(%esp)\n push 48(%esp)\n call _jp_draw\n add $16,%esp\n mov %eax,28(%esp)\n popal\n ret\n1: jmp *_o_draw"); }
X(hk_wrap){ __asm__("pushal\n push %ecx\n call _jp_is\n add $4,%esp\n test %eax,%eax\n popal\n jz 1f\n"
  "pushal\n push 36(%esp)\n push %eax\n push %ecx\n call _jp_wrap\n add $12,%esp\n mov %eax,28(%esp)\n popal\n ret\n1: jmp *_o_wrap"); }
/* int call_draw(font,str,x,y): 元の描画 eax=y, (font,str,x) */
__attribute__((naked)) int call_draw(void *f,const u8 *s,int x,int y){ __asm__(
  "push %ebx\n push %esi\n push %edi\n push %ebp\n mov 32(%esp),%eax\n push 28(%esp)\n push 28(%esp)\n push 28(%esp)\n call *_o_draw\n add $12,%esp\n pop %ebp\n pop %edi\n pop %esi\n pop %ebx\n ret"); }

/* 命令の並び。?? は再配置される番地 */
static const struct { const char *pat; int steal; void *hook; void **orig; } T[4]={
 {"51555657 8bf8 8a07 33ed c744240c00000000 84c0 7466 668b74240c eb03 8d4900 47 3c02 7449",6,hk_width,&o_width},
 {"5153 0fb75a52 55 8b6c2410 8a4500 33c9 56 57 894c2418 894c2410 0fb7fb 84c0 746a",6,hk_wh,&o_wh},
 {"83ec34 55 8b6c2444 56 8bf0 a1???????? 0fbf4846 3be9 0f8f???????? 0fbf504a 3bf2",8,hk_draw,&o_draw},
 {"83ec08 0fbf5024 56 be2a000000 2bf2 8d3470 8a01 33d2 8935???????? 89542404 84c0",7,hk_wrap,&o_wrap}};
static int hx(char c){ return c<='9'?c-'0':c-'a'+10; }
static int parse(const char *s,short *o){
    int n=0; while(*s){ if(*s==' '){s++;continue;} o[n++]=*s=='?'?-1:hx(s[0])*16+hx(s[1]); s+=2; } return n;
}
int jp_hook(u8 *im){
    IMAGE_NT_HEADERS32 *nt=(void*)(im+((IMAGE_DOS_HEADER*)im)->e_lfanew); IMAGE_SECTION_HEADER *sh=IMAGE_FIRST_SECTION(nt);
    u8 *t=im+sh->VirtualAddress; DWORD len=sh->Misc.VirtualSize,i; u8 *at[4],*tr; short p[80]; int k,n,j,c; DWORD old;
    for(k=0;k<4;k++){
        n=parse(T[k].pat,p); c=0;
        for(i=0;i+n<len;i++){ if(t[i]!=(u8)p[0]) continue; for(j=1;j<n&&(p[j]<0||t[i+j]==(u8)p[j]);j++); if(j==n){ at[k]=t+i; c++; } }
        if(c!=1) return -(k*10+(c>9?9:c))-1;
    }
    tr=VirtualAlloc(0,4096,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE); if(!tr) return 0;
    for(k=0;k<4;k++){ u8 *q=tr+32*k; n=T[k].steal;
        for(j=0;j<n;j++) q[j]=at[k][j];
        q[n]=0xE9; *(int*)(q+n+1)=(int)(at[k]+n)-(int)(q+n+5); *T[k].orig=q; }
    if(!VirtualProtect(tr,4096,PAGE_EXECUTE_READ,&old)) return 0;
    for(k=0;k<4;k++) if(!VirtualProtect(at[k],16,PAGE_EXECUTE_READWRITE,&old)) return 0; else {
        at[k][0]=0xE9; *(int*)(at[k]+1)=(int)T[k].hook-(int)(at[k]+5); for(j=5;j<T[k].steal;j++) at[k][j]=0x90;
        VirtualProtect(at[k],16,old,&old); }
    FlushInstructionCache(GetCurrentProcess(),0,0);
    return 1;
}
