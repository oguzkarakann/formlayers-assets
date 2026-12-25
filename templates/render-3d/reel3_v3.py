import sys, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
F="/tmp/gf/ofl/"
mono=lambda s: ImageFont.truetype(F+"ibmplexmono/IBMPlexMono-Medium.ttf",s)
def fr(s,italic=False,w=350):
    f=ImageFont.truetype(F+("fraunces/Fraunces-Italic[SOFT,WONK,opsz,wght].ttf" if italic else "fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf"),s)
    try: f.set_variation_by_axes([0,0,144,w])
    except Exception as e: pass
    return f
COP=(164,100,60); KREM=(246,241,233); ESP=(46,33,26); MOCHA=(139,99,71)
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def kb(img,z,cx=.5,cy=.5):
    iw,ih=img.size; cw,ch=iw/z*W/iw*iw/W, 0
    # crop region sized to keep aspect, scaled by zoom relative to fit
    base=min(iw/W,ih/H); cw=W*base/z; ch=H*base/z
    x0=cx*iw-cw/2; y0=cy*ih-ch/2
    x0=max(0,min(iw-cw,x0)); y0=max(0,min(ih-ch,y0))
    return img.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+cw,y0+ch))
def brackets(d,box,p,col=COP,w=4,L=46):
    x0,y0,x1,y1=box; L=int(L*ease(p))
    if L<2: return
    for (x,y,sx,sy) in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(x,y),(x+sx*L,y)],fill=col,width=w); d.line([(x,y),(x,y+sy*L)],fill=col,width=w)
def rect(d,box,p,col=COP,w=3):
    x0,y0,x1,y1=box; q=ease(p)
    if q<=0: return
    # draw perimeter progressively
    per=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
    total=2*((x1-x0)+(y1-y0)); rem=total*q
    for a,b in zip(per,per[1:]):
        seg=abs(b[0]-a[0])+abs(b[1]-a[1])
        if rem<=0: break
        t=min(1,rem/seg); d.line([a,(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)],fill=col,width=w); rem-=seg
def tag(d,xy,text,p,size=30):
    if p<=0: return
    n=int(len(text)*ease(p)+.999); t=text[:n]
    f=mono(size); x,y=xy; bb=d.textbbox((0,0),text,font=f)
    d.rectangle([x,y,x+bb[2]+28,y+bb[3]+18],fill=ESP)
    d.text((x+14,y+7),t,font=f,fill=KREM)
def header(d,idx):
    f=mono(26); y=int(H*.125)
    d.text((70,y),"FORM LAYERS",font=f,fill=ESP)
    s=f"{LAYER} · {idx}/{NSEG}"; bb=d.textbbox((0,0),s,font=f); d.text((W-70-bb[2],y),s,font=f,fill=ESP)
_lines=open(sys.argv[1]).read().strip().splitlines()
CFG=dict(l.split("=",1) for l in _lines if l.startswith("#") is False and "=" in l and "|" not in l)
shots=[l.split("|") for l in _lines if "|" in l]
LAYER=CFG.get("LAYER","FORM"); NSEG=len(shots)
END=[CFG.get("T1",""),CFG.get("T2",""),CFG.get("L1",""),CFG.get("L2",""),CFG.get("SRC","")]
out=sys.argv[2]; tmp="/tmp/fl/frames_"+os.path.basename(out)[:-4]; os.makedirs(tmp,exist_ok=True)
for f_ in os.listdir(tmp): os.remove(os.path.join(tmp,f_))
n=0; SH=int(float(CFG.get("SH","2.8"))*FPS); TR=8
for si,sh in enumerate(shots):
    if sh[0]=="FLEX":
        imgs=[Image.open(p).convert("RGB").resize((W,H),Image.LANCZOS) for p in sh[1].split(",")]
        labels=sh[4].split(";") if len(sh)>4 else None
        idx=list(range(len(imgs)))
        pp=int(sh[5]) if len(sh)>5 else 1
        order=idx+idx[-2:0:-1]+idx+idx[-2:0:-1]+idx if pp else idx
        seq=[imgs[o] for o in order]
        hold=int(sh[2]); anns=eval(sh[3])
        k=0
        for j,im in enumerate(seq):
            for _ in range(hold):
                fimg=im.copy()
                if k<TR: fimg=fimg.filter(ImageFilter.GaussianBlur(36*(1-k/TR)))
                d=ImageDraw.Draw(fimg); header(d,si+1)
                if labels and len(labels)>order[j]: tag(d,(70,1440),labels[order[j]],1.0,34)
                sec=k/FPS
                for a in anns:
                    kind,st=a[0],a[1]; p=(sec-st)/0.45
                    if kind=="tag": tag(d,a[2],a[3],p)
                    elif kind=="br": brackets(d,a[2],p)
                fimg.save(f"{tmp}/{n:04d}.png",compress_level=1); n+=1; k+=1
        continue
    img=Image.open(sh[0]).convert("RGB"); z0,z1,cx,cy=map(float,sh[1].split(","))
    anns=eval(sh[2])
    for i in range(SH):
        t=i/(SH-1); z=z0+(z1-z0)*ease(t)
        fimg=kb(img,z,cx,cy)
        blur=0
        if si>0 and i<TR: blur=36*(1-i/TR)
        if i>=SH-TR: blur=36*((i-(SH-TR))/TR)
        if blur>0.5: fimg=fimg.filter(ImageFilter.GaussianBlur(blur))
        d=ImageDraw.Draw(fimg)
        if blur<12:
            header(d,si+1)
            sec=i/FPS
            def T(pt): return ((pt[0]-W*cx)*z/z0+W*cx,(pt[1]-H*cy)*z/z0+H*cy)
            for a in anns:
                kind,st=a[0],a[1]; p=(sec-st)/0.45
                if kind in("rect","br"): a=(kind,st,T(a[2][:2])+T(a[2][2:]))
                elif kind=="tag": a=(kind,st,tuple(int(v) for v in T(a[2])),a[3])
                if kind=="rect": rect(d,a[2],p)
                elif kind=="br": brackets(d,a[2],p)
                elif kind=="tag": tag(d,a[2],a[3],p)
                elif kind=="hline":
                    q=ease(p); y=a[2]; d.line([(0,y),(W*q,y)],fill=COP,width=3)
        fimg.save(f"{tmp}/{n:04d}.png",compress_level=1); n+=1
# end card
for i in range(int(3.0*FPS)):
    t=i/FPS; im=Image.new("RGB",(W,H),KREM); d=ImageDraw.Draw(im); header(d,NSEG)
    a=ease(t/0.6)
    col=lambda c:tuple(int(KREM[k]+(c[k]-KREM[k])*a) for k in range(3))
    f1=fr(124,False,320); f2=fr(124,True,320)
    d.text((90,700),END[0],font=f1,fill=col(ESP))
    d.text((90,840),END[1],font=f2,fill=col(MOCHA))
    q=ease((t-0.4)/0.6); d.line([(90,1030),(90+700*q,1030)],fill=COP,width=3)
    f3=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf",36)
    if t>0.8:
        b=ease((t-0.8)/0.5); c=tuple(int(KREM[k]+(ESP[k]-KREM[k])*b) for k in range(3))
        d.text((90,1075),END[2],font=f3,fill=c)
        d.text((90,1125),END[3],font=f3,fill=c)
        d.text((90,1190),END[4],font=mono(24),fill=c)
    if t>1.2: tag(d,(90,1320),"@FORMLAYERS",(t-1.2)/0.5,28)
    if i<TR: im=im.filter(ImageFilter.GaussianBlur(36*(1-i/TR)))
    im.save(f"{tmp}/{n:04d}.png",compress_level=1); n+=1
subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(FPS),"-i",f"{tmp}/%04d.png","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",out],check=True)
print("frames",n)
