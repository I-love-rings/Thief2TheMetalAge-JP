# 地図の文字を日本語に描き直す。  python tools/maps_draw.py 番号...   → maps/view/NN.png（左=元、右=描き直し後、2 倍）
# maps/labels/NN.txt の 1 行: x0 y0 x1 y1<TAB>訳（/ で改行。空なら消すだけ）<TAB>指定
#   指定: a=角度(反時計回り) s=字の大きさ at=中心x,中心y f=箱の中の濃い画素を線ごと全部消す t=濃さのしきい(既定16) c=r,g,b w=太字 keep=消さない
import sys,os,json,re,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
def gauss(a,s):
    r=int(s*3); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum()
    for ax in (0,1): a=np.apply_along_axis(lambda v: np.convolve(np.pad(v,r,mode="edge"),k,"valid"),ax,a)
    return a
def dilate(m,n):
    for _ in range(n):
        q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]; m=q
    return m
def comps(D):
    H,W=D.shape; seen=np.zeros_like(D)
    for y,x in zip(*np.nonzero(D)):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=True; P=[]
        while st:
            a,b=st.pop(); P.append((a,b))
            for i in range(max(0,a-1),min(H,a+2)):
                for j in range(max(0,b-1),min(W,b+2)):
                    if D[i,j] and not seen[i,j]: seen[i,j]=True; st.append((i,j))
        yield np.array(P)
import maps_list
C=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"
def labels(n,s=""):
    """s="r" は、現在地の絵にだけある字"""
    o=[]; p=f"{C}maps/labels/{n:02d}{s}.txt"
    if not os.path.exists(p): return o
    for l in open(p,encoding="utf8").read().split("\n"):
        if not l.strip() or l[0]=="#": continue
        a=l.split("\t"); b=list(map(int,a[0].split())); d={}
        for x in (a[2].split() if len(a)>2 else []): k,_,v=x.partition("="); d[k]=v or "1"
        o.append((b,a[1].strip() if len(a)>1 else "",d))
    return o
def masks(im,L):
    """消す画素（全体）と、文字ごとの濃さの面"""
    global FULL; FULL=np.asarray(im).copy(); A=np.asarray(im.convert("RGB")).astype(float); Y=A@[.35,.5,.15]; H,W=Y.shape
    global BAD,SRC; SRC=[]; bg=np.asarray(Image.fromarray(Y[::2,::2].clip(0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(15))).astype(float).repeat(2,0).repeat(2,1)[:H,:W]; er=np.zeros((H,W),bool); dr=[]; BAD=bg-Y>22
    for (x0,y0,x1,y1),t,d in L:
        x0,y0=max(0,x0),max(0,y0); x1,y1=min(W,x1),min(H,y1); th=float(d.get("t",16)); m=np.zeros((H,W),bool)
        if "keep" not in d:
            loc=np.percentile(Y[y0:y1,x0:x1],75); B=np.maximum(bg,loc) if "f" in d else np.maximum(bg,min(loc,bg[y0:y1,x0:x1].max()))
            sat=(A[...,0]-A[...,1]>45)&(A[...,0]>90)
            D=(B-Y>th)|sat
            if "f" in d: m[y0:y1,x0:x1]=D[y0:y1,x0:x1]
            else:
                # 濃い芯の連なりごとに、大半が箱の中にあるものだけ消す。芯の周りのにじみも消す
                e=30; X0,Y0,X1,Y1=max(0,x0-e),max(0,y0-e),min(W,x1+e),min(H,y1+e); core=(B-Y>float(d.get("k",th*2)))|sat; fr=float(d.get("r",.65))
                for P in comps(core[Y0:Y1,X0:X1]):
                    yy=P[:,0]+Y0; xx=P[:,1]+X0; ins=((yy>=y0)&(yy<y1)&(xx>=x0)&(xx<x1)).mean()
                    if ins>=fr: q=(yy>=y0-4)&(yy<y1+4)&(xx>=x0-4)&(xx<x1+4); m[yy[q],xx[q]]=True
                    elif ins>0: pass
                lim=np.zeros((H,W),bool); lim[max(0,y0-4):y1+4,max(0,x0-4):x1+4]=True; oth=dilate(core&~m,1)
                m|=dilate(m,3)&D&lim&~oth
        er|=m
        if t:
            T=t.split("/"); ang=float(d.get("a",0)); w,h=x1-x0,y1-y0
            if abs(ang)>60: w,h=h,w
            s=float(d["s"]) if "s" in d else max(10,min(18,h/(len(T)*1.12),w/max(1,max(sum(1 if ord(c)>255 else .55 for c in q) for q in T))))
            F=ImageFont.truetype(C+"fonts/BIZUDPGothic-%s.ttf"%("Regular" if "n" in d else "Bold"),int(s*4)); P=Image.new("L",(W*4,H*4),0)
            cx,cy=map(float,d["at"].split(",")) if "at" in d else ((x0+x1)/2,(y0+y1)/2)
            q=ImageDraw.Draw(P); lh=s*1.12*4
            for i,u in enumerate(T): q.text((cx*4,cy*4+(i-(len(T)-1)/2)*lh),u,font=F,fill=255,anchor="mm")
            if ang: P=P.rotate(ang,Image.BICUBIC,center=(cx*4,cy*4))
            cov=np.asarray(P.resize((W,H),Image.BOX)).astype(float)/255
            if "c" in d: col=np.array(list(map(float,d["c"].split(","))))
            else: col=None
            dr.append((cov,m,col))
        if "src" in d: SRC.append((m,list(map(int,d["src"].split(",")))))
    return er,dr
def apply(im,er,dr,ox=0,oy=0,piece=False):
    """im（P 画像）に反映。ox,oy は地図の中での位置（現在地の画像用）"""
    I=np.asarray(im).copy(); H,W=I.shape; pal=np.array(im.getpalette()[:768]).reshape(-1,3).astype(float); A=pal[I]; R=A.copy()
    cut=lambda M: M[oy:oy+H,ox:ox+W]
    e0=cut(er); e=dilate(e0,1); hole=I==0
    if e.any():
        ok=(~e)&(~hole)&~cut(BAD); sm=np.zeros_like(A); don=np.zeros((H,W),bool)
        for sg in (3,8,20,45):
            w=gauss(ok.astype(float),sg); u=~don&(w>0.02); sm[u]=np.stack([gauss(A[...,k]*ok,sg)/(w+1e-9) for k in range(3)],-1)[u]; don|=u
        # 質感: 近くの無傷な画素のざらつきを写す
        # 近くの無傷な画素のうち、明るさがなめらかな面に近いものをそのまま写す（紙の質感を保つ）
        rng=np.random.RandomState(1); Yg,Xg=np.mgrid[:H,:W]; g=np.zeros((H,W),bool); ls=sm.sum(-1)/3; la=A.sum(-1)/3; R[e]=sm[e]; J=I.copy()
        cr=A[...,0]-A[...,2]; sr=sm[...,0]-sm[...,2]; cg=2*A[...,1]-A[...,0]-A[...,2]; sg2=2*sm[...,1]-sm[...,0]-sm[...,2]
        for tol,tc in ((14,8),(20,14),(28,24),(60,50)):
            for r in (4,5,6,8,10,13,16,20,25,30):
                y2=np.clip(Yg+rng.randint(-r,r+1,(H,W)),0,H-1); x2=np.clip(Xg+rng.randint(-r,r+1,(H,W)),0,W-1); u=e&~g&ok[y2,x2]&(np.abs(la[y2,x2]-ls)<tol)&(np.abs(cr[y2,x2]-sr)<tc)&(np.abs(cg[y2,x2]-sg2)<tc); J[u]=I[y2,x2][u]; g|=u
        for m,(a0,b0,a1,b1) in SRC:
            mm=dilate(m,1); yy,xx=np.nonzero(cut(mm)); full=FULL; J[yy,xx]=full[np.random.RandomState(2).randint(b0,b1,len(yy)),np.random.RandomState(3).randint(a0,a1,len(yy))]; g[yy,xx]=True
        J[e&~g]=1+np.argmin(((sm[e&~g][:,None,:]-pal[None,1:])**2).sum(-1),1) if (e&~g).any() else 0
        if piece: J[hole]=0  # 現在地の絵の透明な所は透明のまま
        R=pal[J]; I=J
    paint=np.zeros((H,W),bool)
    for cov,m,col in dr:
        c=cut(cov); 
        own=piece and m.any() and (cut(m)&~hole).sum()>0.3*m.sum()  # この絵の中に元の字がある
        if c.max()<=0.1: continue
        if col is None:
            mm=cut(m)
            mm=mm&~hole if piece else mm
            if mm.any(): px=A[mm]; y=px.sum(1); col=px[y<=np.percentile(y,35)].mean(0)
            else:
                z=c>0.1; col=R[z].mean(0)*0.25
        if own and e.any(): z=hole&(c>0.12); R[z]=sm[z]; paint|=z
        R=R*(1-c[...,None])+col*c[...,None]
    ch=(np.abs(R-pal[I]).sum(-1)>6)&(~hole|paint); out=I.copy(); q=R[ch]
    if len(q): out[ch]=1+np.argmin(((q[:,None,:]-pal[None,1:])**2).sum(-1),1) if len(q)<60000 else [1+np.argmin(((v-pal[1:])**2).sum(1)) for v in q]
    o=Image.fromarray(out); o.putpalette(im.getpalette()); return o
if __name__=="__main__":
    for n in map(int,sys.argv[1:]):
        im=Image.open(maps_list.path(maps_list.L[n][0])); L=labels(n); er,dr=masks(im,L); o=apply(im,er,dr)
        V=Image.new("RGB",(im.width*2,im.height*2)); V=o.convert("RGB").resize((im.width*2,im.height*2),Image.LANCZOS); V.save(f"{C}maps/view/{n:02d}.png"); o.save(f"{C}maps/out/{n:02d}.png"); print(n,len(L))
