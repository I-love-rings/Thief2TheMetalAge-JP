#include <windows.h>
#include "jptext.h"
extern const char *const px_name[]; extern void *px_slot[];
static HMODULE real;
/* proxy_gen.c から呼ばれる */
void *__cdecl px_resolve(int i){
    if(!real){ WCHAR p[MAX_PATH+16]; UINT n=GetSystemDirectoryW(p,MAX_PATH); const WCHAR *t=L"\\winmm.dll"; while((p[n++]=*t++)); real=LoadLibraryW(p); }
    FARPROC f=real?GetProcAddress(real,px_name[i]):0;
    if(!f){ MessageBoxW(0,L"winmm.dll の関数が見つかりません。",L"日本語化パッチ",MB_ICONERROR); ExitProcess(1); }
    px_slot[i]=(void*)f; return (void*)f;
}
static void note(const WCHAR *dir,int r){ /* うまく入らなかったときだけ記録を残す */
    WCHAR p[MAX_PATH+40]; char b[80]; DWORD w; wsprintfW(p,L"%s\\mods\\jp\\jp_error.txt",dir);
    HANDLE h=CreateFileW(p,GENERIC_WRITE,0,0,CREATE_ALWAYS,0,0); if(h==INVALID_HANDLE_VALUE) return;
    wsprintfA(b,"code %d\r\n",r); WriteFile(h,b,lstrlenA(b),&w,0); CloseHandle(h);
}
BOOL WINAPI DllMain(HINSTANCE h,DWORD why,LPVOID x){
    if(why==DLL_PROCESS_ATTACH){
        WCHAR d[MAX_PATH],p[MAX_PATH+40]; int n,r; DisableThreadLibraryCalls(h);
        n=GetModuleFileNameW(0,d,MAX_PATH); if(n<=0||n>=MAX_PATH) return TRUE;
        while(n&&d[n]!='\\') n--; d[n]=0; wsprintfW(p,L"%s\\mods\\jp\\jpfont.dat",d);
        if(!jp_load(p)) return TRUE;
        if((r=jp_hook((unsigned char*)GetModuleHandleW(0)))!=1) note(d,r);
    }
    return TRUE;
}
