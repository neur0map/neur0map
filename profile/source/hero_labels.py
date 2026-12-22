import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from concurrent.futures import ProcessPoolExecutor
src,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); os.makedirs(out,exist_ok=True)
# layer, side, title, text
LB=[(5,'L','Desktop','The colours come from\nyour wallpaper'),(4,'R','Shell','Bar, dock, launcher and\nwidgets, in Quickshell'),(3,'L','Compositor','Hyprland or niri,\nyour choice'),
    (2,'R','Packages','Signed repositories,\none update command'),(1,'L','Distribution','Arch, CachyOS, Void,\nFedora and NixOS'),(0,'R','Ryoku','Free software,\nGPL-3.0')]
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def one(i):
    p=f'{src}/{i:04d}.png'
    if not os.path.exists(p): return
    im=Image.open(p).convert('RGB'); w,h=im.size; k=w/1400; z=np.load(p[:-4]+'.npz'); a=z['a']; u=i/N; S=3
    T=Image.new('L',(w*S,h*S)); d=ImageDraw.Draw(T); K=k*S
    f1=ImageFont.truetype('fonts/ArchivoX.ttf',int(27*K)); f1.set_variation_by_axes if 0 else None
    f2=ImageFont.truetype('fonts/Geo.ttf',int(20.5*K))
    lay=[]
    for n,(l,side,t1,t2) in enumerate(LB):
        al=ss(.17+.018*n,.23+.018*n,u)*(1-ss(.745+.006*(5-n),.785+.006*(5-n),u))
        if al<=0: continue
        P=a[l]; X=P[:,0]*w*S; Y=(1-P[:,1])*h*S; j=X.argmax() if side=='R' else X.argmin(); x,y=X[j],Y[j]
        ex=(w-262*k)*S if side=='R' else 262*K; sg=1 if side=='R' else -1; x+=sg*8*K; ly=max(y,.205*h*S) if side=='L' else max(y,.225*h*S); e2=x+(ex-sg*14*K-x)*al
        d.line([(x,y),(e2,y+(ly-y)*al)],fill=int(210*al),width=max(1,int(1.6*K))); d.ellipse([x-4*K,y-4*K,x+4*K,y+4*K],fill=int(255*al))
        an='ls' if side=='R' else 'rs'; d.text((ex,ly+9*K),t1,font=f1,fill=int(255*al),anchor=an)
        for q,line in enumerate(t2.split('\n')): d.text((ex,ly+(36+25*q)*K),line,font=f2,fill=int(225*al),anchor=an)
    f3=ImageFont.truetype('fonts/ArchivoX.ttf',int(29*K)); m=46*K
    d.text((m,h*S-m-30*K),'Lead developer of Ryoku',font=f3,fill=255,anchor='ls'); d.text((m,h*S-m),'A Linux distribution, built in the open',font=f2,fill=225,anchor='ls')
    M=np.asarray(T.resize((w,h),Image.LANCZOS)).astype(np.float32)[...,None]/255
    c=np.asarray(im).astype(np.float32)/255
    H=Image.fromarray((np.clip(c-.72,0,1)*255).astype(np.uint8))
    for r,g in((10,.35),(40,.3)): c=c+np.asarray(H.filter(ImageFilter.GaussianBlur(r*k))).astype(np.float32)/255*g
    c=c*(1-M)+M*np.array([1,.985,.95]); Image.fromarray((np.clip(c,0,1)*255+.5).astype(np.uint8)).save(f'{out}/{i:04d}.png')
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex: list(ex.map(one,range(N)))
