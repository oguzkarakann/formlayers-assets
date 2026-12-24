# covers for 041 (dark title above the knob) and 042 (dark title above the dial)
import sys
which=sys.argv[1]; sys.argv=["x","/dev/null","/dev/null"]
exec(open("/tmp/fl/reel2.py").read().split("shots=[l.split")[0])
def cover(img,out,w1,w2,label,y,size,c1,c2):
    im=Image.open(img).convert("RGB").resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(im); f=mono(26); yy=int(H*.125)
    d.text((70,yy),"FORM LAYERS",font=f,fill=ESP); d.text((W-70-d.textbbox((0,0),label,font=f)[2],yy),label,font=f,fill=ESP)
    f1=fr(size,False,380); d.text((70,y),w1,font=f1,fill=c1); w=d.textbbox((0,0),w1+" ",font=f1)[2]
    d.text((70+w,y),w2,font=fr(size,True,380),fill=c2); d.line([(70,y-15),(470,y-15)],fill=COP,width=3); im.save(out)
if which=="bak": cover("/tmp/fl/k/hero.png","/tmp/fl/bakc.png","Set once,","for good.","STORY · BAKELITE",325,104,ESP,(92,58,36))
else: cover("/tmp/fl/a/A5.png","/tmp/fl/anic.png","Same metal,","new direction.","MAKING · ANISOTROPIC",325,80,ESP,(92,58,36))
