sc.unit_settings.scale_length=0.06
sc.view_settings.exposure=-0.15
shots={
 "hero":((1.5,-3.6,2.7),(.10,-.12,.42),80,0.0,5.0),
 "seq":((0.0,-5.0,5.6),(0,0,.40),62,0.0,11.0),
 "macro":((.25,-2.5,2.9),(.42,.12,.57),84,0.0,4.0),
 "edge":((1.9,-2.9,1.45),(.42,-.66,.50),80,0.0,4.0),
}
# one small far softbox, half vector tilted ~10 deg off the face normal: a faint glow at anisotropic 0, a bow-tie streak at 0.8
for n_ in ("key","rim","fill"):
    bpy.data.objects[n_].data.energy*={"key":.55,"rim":.35,"fill":.6}[n_]
for o_ in bpy.data.objects:
    if o_.data and getattr(o_.data,"materials",None) and o_.data.materials[0].name.startswith("card"): o_.visible_shadow=False
aim={"hero":(0,0,.57),"seq":(0,0,.57),"macro":(.1,.1,.57),"edge":(0,0,.57)}[shot]
PH={"hero":60,"seq":60,"macro":110,"edge":75}[shot]
c_=Vector(shots[shot][0])-Vector(aim); c_.normalize(); h_=Vector((.17*math.cos(math.radians(PH)),.17*math.sin(math.radians(PH)),1)).normalized()
L_=2*h_.dot(c_)*h_-c_; P_=Vector(aim)+L_*9
l_=area("spec",tuple(P_),.9,{"hero":480,"seq":560,"macro":130,"edge":170}[shot],(1,.96,.92)); l_.rotation_euler=(Vector(aim)-P_).to_track_quat('-Z','Y').to_euler()
