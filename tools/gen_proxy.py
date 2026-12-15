# 本物の winmm.dll（32bit）の全 export を転送する proxy のソースと .def を作る
import pefile,os
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
e=pefile.PE(r"C:\Windows\SysWOW64\winmm.dll").DIRECTORY_ENTRY_EXPORT.symbols
names=sorted({x.name.decode() for x in e if x.name}); n=len(names)
s="/* gen_proxy.py が作ったファイル（手で直さない） */\n#include <windows.h>\nconst char *const px_name[%d]={%s};\nconst int px_n=%d;\n"%(n+1,",".join('"%s"'%x for x in names)+",(char*)2",n+1)
s+="extern void "+",".join("px_t%d(void)"%i for i in range(n+1))+";\nvoid *px_slot[%d]={%s};\n"%(n+1,",".join("px_t%d"%i for i in range(n+1)))
s+='__asm__(".text\\n"\n'
for i in range(n+1): s+='"_px_f%d: .globl _px_f%d\\n jmp *_px_slot+%d\\n_px_t%d: .globl _px_t%d\\n push $%d\\n jmp _px_go\\n"\n'%(i,i,4*i,i,i,i)
# 最初の呼び出しで本物の番地を引いて書き換える
s+='"_px_go: pushal\\n push 32(%esp)\\n call _px_resolve\\n add $4,%esp\\n mov %eax,32(%esp)\\n popal\\n ret\\n");\n'
open(C+"src/proxy_gen.c","w",encoding="utf8").write(s)
open(C+"src/winmm.def","w").write("LIBRARY winmm.dll\nEXPORTS\n"+"".join(" %s=px_f%d\n"%(x,i) for i,x in enumerate(names))+" px_ord2=px_f%d @2 NONAME\n"%n)
print(n)
