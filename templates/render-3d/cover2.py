import sys
img,out,w1,w2,layer,y,size=sys.argv[1:8]; y=int(y); size=int(size)
sys.argv=["x","/dev/null","/dev/null"]
exec(open("/tmp/fl/reel2.py").read().split("shots=[l.split")[0])
im=Image.open(img).convert("RGB").resize((W,H),Image.LANCZOS)
d=ImageDraw.Draw(im); f=mono(26); yy=int(H*.125)
d.text((70,yy),"FORM LAYERS",font=f,fill=ESP); bb=d.textbbox((0,0),layer,font=f); d.text((W-70-bb[2],yy),layer,font=f,fill=ESP)
f1=fr(size,False,320); d.text((70,y),w1,font=f1,fill=ESP); w=d.textbbox((0,0),w1+" ",font=f1)[2]
d.text((70+w,y),w2,font=fr(size,True,320),fill=MOCHA)
d.line([(70,y-15),(470,y-15)],fill=COP,width=3)
im.save(out)
