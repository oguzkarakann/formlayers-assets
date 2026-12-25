import bmesh, random
import numpy as np
stone=mat("stone",hexc("#EFE6D9"),0.,.8,0.,("stone",14,.4))
backm=mat("back",hexc("#EFE6D9"),0.,.9)
copper=mat("copper",hexc("#A4643C"),1.,.26)
def add(o,m): o.data.materials.append(m); return o
def smooth(o,w_=0,s=3,ang=32):
    if w_: md=o.modifiers.new("b","BEVEL"); md.width=w_; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); return o
def arc(cx,cz,r,a0,a1,n=10): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def ss(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def tri(x): x=x%1.; return 1-abs(2*x-1)
def link(name,V,Fc,m,ang=32):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); return smooth(o,ang=ang)
def rev(name,prof,m,N=720,mod=None,half=False,ang=32):
    # surface of revolution, mod(theta,r,z)->r ; half=True keeps y>0 and caps the cut plane (closed profile)
    V=[];Fc=[]; n=len(prof); M=N//2+1 if half else N
    for i in range(M):
        t=2*math.pi*i/N
        for r,z in prof:
            q=mod(t,r,z) if mod else r; V.append((q*math.cos(t),q*math.sin(t),z))
    for i in range(M-1 if half else N):
        j=(i+1)%M
        for k in range(n if half else n-1): kk=(k+1)%n; Fc.append((i*n+k,i*n+kk,j*n+kk,j*n+k))
    if half: Fc.append(tuple(range(n))); Fc.append(tuple((M-1)*n+k for k in range(n)))
    return link(name,V,Fc,m,ang)
def cut(o,c,first=True,op='DIFFERENCE'):
    c.hide_render=True; md=o.modifiers.new("c","BOOLEAN"); md.object=c; md.operation=op; md.solver='EXACT'
    if first: o.modifiers.move(len(o.modifiers)-1,0)
def bake_mesh(o,w_=.005,ang=25):   # apply booleans, then shade the new faces flat
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    if me.attributes.get("custom_normal"): me.attributes.remove(me.attributes["custom_normal"])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(me); bm.free()
    smooth(o,w_,2,ang)
    if w_: o.modifiers["b"].harden_normals=True
def cyl(x,y,z0,z1,r,m,w_=.012,v=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2)); o=add(bpy.context.object,m); return smooth(o,w_,4) if w_ else o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object,stone)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,12,14),rotation=(math.radians(90),0,0)); add(bpy.context.object,backm)
# original scraper handle: rigid cream core, copper soft-touch overmold. A window in the overmold shows the interlock holes it flowed into
core=mat("core",hexc("#E2D1B6"),0.,.36,0.,("noise",160,.03),.15)
tpe=mat("tpe",hexc("#8E5530"),0.,.5,0.,("noise",420,.10))
steel=mat("steel",hexc("#C9C4BD"),1.,.26,0.,("noise",220,.04))
dark=mat("dark",hexc("#3A2A20"),0.,.5)
X0,X1=-2.6,2.0       # butt, ferrule
G0,G1=-1.95,1.45     # overmold range
TH=.085              # overmold wall
def lerp(xs,ys,x): return float(np.interp(x,xs,ys))
def S(x):            # half width, half height of the finished outside
    k=[X0,-1.9,-1.0,0,1.0,1.6,X1]; f=np.interp
    def sp(ys):      # smooth cubic through the key sections
        c=np.polyfit(k,ys,5); return float(np.polyval(c,x))
    w=sp([.47,.53,.50,.43,.42,.44,.36]); h=sp([.34,.40,.39,.34,.33,.34,.30])
    e=min(1,(x-X0)/.42); q=math.sqrt(max(0,1-(1-e)**2)); return w*max(q,.02),h*max(q,.02)
def ribs(x):         # shallow grip grooves towards the blade
    return .030*max(0,math.sin(2*math.pi*(x-.42)/.15))**.8*ss((x-.42)/.05)*ss((1.32-x)/.05)
def loft(name,xs,inset,m,caps=True,nt_=256,ang=35):
    V=[];Fc=[]
    for x in xs:
        w,h=S(x); d=inset(x)
        for i in range(nt_):
            t=2*math.pi*i/nt_; c,s=math.cos(t),math.sin(t); e=2/2.5
            y=(w-d)*math.copysign(abs(c)**e,c); z=(h-d)*math.copysign(abs(s)**e,s); V.append((x,y,z))
    n=nt_
    for j in range(len(xs)-1):
        for i in range(n): Fc.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    if caps: Fc+= [tuple(range(n)),tuple((len(xs)-1)*n+i for i in range(n))]
    return link(name,V,Fc,m,ang)
def lin(a,b,n): return [a+(b-a)*i/n for i in range(n+1)]
butt=[X0+.42*(1-math.cos(math.radians(90*i/24))) for i in range(25)]
# core: full size at both ends, recessed under the overmold with a small shut-off groove
g=.014
def ci(x): return TH if G0<x<G1 else 0.
cx=[x for x in butt if x<G0-.03]+lin(G0-.03,G0-.001,2)+[G0+.0005]+lin(G0+.02,G1-.02,120)+[G1-.0005]+lin(G1+.001,X1,24)
co=loft("core",cx,ci,core)
gx=[G0+g,G0+g+.004,G0+g+.012]+lin(G0+.04,G1-.04,420)+[G1-g-.012,G1-g-.004,G1-g]
def gi(x):
    e=min(x-(G0+g),(G1-g)-x); return ribs(x)+.012*(1-math.sqrt(max(0,1-(1-min(1,e/.012))**2)))
ov=loft("over",gx,gi,tpe)
# interlock holes through the core and the copper plugs inside them
HX=[-1.36,-.98,-.60,-.22]; R=.115
def rod(x,r):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=3,location=(x,0,0)); return bpy.context.object
for x in HX:
    pl=loft("plug",lin(x-.2,x+.2,40),lambda q:TH+.006,tpe); cut(pl,rod(x,R-.003),op='INTERSECT'); bake_mesh(pl,.008)
for x in HX: cut(co,rod(x,R),False)
bake_mesh(co,.008)
# window: overmold removed around the upper front, rounded corners
from shapely.geometry import box as sb
p=list(sb(-1.62+.14,-.60+.14,.04-.14,.30-.14).buffer(.14,quad_segs=16).exterior.coords)[:-1]; n=len(p)
wv=[(u,v,.0) for u,v in p]+[(u,v,1.) for u,v in p]
wn=link("win",wv,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]+[tuple(range(n)),tuple(range(n,2*n))],tpe)
inn=loft("inn",lin(G0-.1,G1+.1,120),lambda q:TH-.0005,tpe)
cut(ov,inn,False); cut(ov,wn,False); bake_mesh(ov,.010)
# hang hole, ferrule and blade shank
fer=[]
fw,fh=S(X1)
fl_=loft("fer",[X1-.001,X1+.0],lambda q:.0,steel); bpy.data.objects.remove(fl_)
def ell(name,xs,sc_,m):
    V=[];Fc=[];n=192
    for x,k in zip(xs,sc_):
        for i in range(n):
            t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); e=2/2.5; V.append((x,(fw+k)*math.copysign(abs(c)**e,c),(fh+k)*math.copysign(abs(s)**e,s)))
    for j in range(len(xs)-1):
        for i in range(n): Fc.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    Fc+=[tuple(range(n)),tuple((len(xs)-1)*n+i for i in range(n))]
    return link(name,V,Fc,m)
ell("f0",[X1-.01,X1+.03],[-.03,-.03],dark)
ell("f1",[X1+.025,X1+.035,X1+.045,X1+.40,X1+.42,X1+.43],[-.012,-.003,0,0,-.004,-.016],steel)
bpy.ops.mesh.primitive_cube_add(size=1,location=(X1+2.2,0,0)); bl=bpy.context.object; bl.scale=(3.6,.44,.09); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); add(bl,steel); smooth(bl,.012,3)
# rest the handle on the ground, turned and rolled towards the camera
em=bpy.data.objects.new("rig",None); sc.collection.objects.link(em)
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.name not in("Plane","Plane.001") : o.parent=em
em.rotation_euler=(math.radians(26),math.radians(-0.8),math.radians(50)); em.location=(0,0,.49)
