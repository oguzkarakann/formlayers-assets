import numpy as np
S=float(argv[4]) if len(argv)>4 else 9.0
NG=int(float(argv[5])) if len(argv)>5 else 1
RAKE=int(float(argv[6])) if len(argv)>6 else 0
mould = mat("mould", hexc("#4A3324"), 0., .42, 0., ("noise",40,.05))
melt = mat("melt", hexc("#A4643C"), 0., .34, 0., ("noise",300,.04))
steel = mat("steel", hexc("#C9C6C1"), 1., .32, .0)
stone = mat("stone", hexc("#F2EADD"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=3):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
def box(x0,x1,y0,y1,z0,z1,m=None,name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); o=bpy.context.object
    o.scale=(x1-x0,y1-y0,z1-z0); o.name=name
    bpy.ops.object.transform_apply(scale=True)
    if m: add(o,m)
    return o
def cut(o,c):
    c.hide_render=True; c.hide_viewport=True
    md=o.modifiers.new("c","BOOLEAN"); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'; return o
def cylz(x,y,z0,z1,r,m=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=r, depth=z1-z0, location=(x,y,(z0+z1)/2)); o=bpy.context.object
    if m: add(o,m); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    return o
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,0,-0.3)); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,14,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
PW,PL=0.6,1.2; PC=(0.0,-0.35); PR=0.16; DEP=0.11
mo=box(-0.95,0.95,-1.62,1.62,-0.3,0.12,mould); bev(mo,0.015,3)
cut(mo,box(-PW,PW,-PL,PL,0.0,0.4))
gates=[(0.0,-PL)]+([(0.0,PL)] if NG==2 else [])
for gx,gy in gates:
    sgn=-1 if gy<0 else 1
    cut(mo,box(-0.05,0.05,min(gy,gy+sgn*0.45),max(gy,gy+sgn*0.45),0.03,0.4))
    box(-0.05,0.05,min(gy,gy+sgn*0.42),max(gy,gy+sgn*0.42),0.025,0.03+0.075,melt)
cylz(PC[0],PC[1],-0.05,DEP+0.035,PR,steel)
# arrival-time field (geodesic around the pin)
nx,ny=361,721
X,Y=np.meshgrid(np.linspace(-PW,PW,nx),np.linspace(-PL,PL,ny))
C=np.array(PC)
def arrivals(g):
    gx,gy=g; dx,dy=X-gx,Y-gy; L=np.hypot(dx,dy)+1e-9
    # segment-circle visibility
    t=np.clip(((C[0]-gx)*dx+(C[1]-gy)*dy)/L**2,0,1)
    px,py=gx+t*dx,gy+t*dy; vis=np.hypot(px-C[0],py-C[1])>PR
    a=np.hypot(gx-C[0],gy-C[1]); b=np.hypot(X-C[0],Y-C[1]).clip(PR+1e-6)
    ta=np.sqrt(max(a*a-PR*PR,0)); tb=np.sqrt(b*b-PR*PR)
    pa=math.atan2(gy-C[1],gx-C[0]); pb=np.arctan2(Y-C[1],X-C[0])
    s1=np.mod(pa-pb,2*np.pi); s2=np.mod(pb-pa,2*np.pi)
    ca=math.acos(PR/a); cb=np.arccos(PR/b)
    L1=ta+tb+PR*np.clip(s1-ca-cb,0,None); L2=ta+tb+PR*np.clip(s2-ca-cb,0,None)
    big=1e3
    return [np.where(vis,L,big),np.where(vis,big,L1),np.where(vis,big,L2)]
A=[]
for g in gates: A+=arrivals(g)
A=np.sort(np.stack(A),axis=0); T1,T2=A[0],A[1]
f=np.clip((S-T1)/0.07,0,1)
Z=-0.012+(DEP+0.012)*np.sqrt(f)
both=(S>T2)
knit=np.exp(-((T2-T1)/0.010)**2)*both
Z=Z-0.007*knit
inside=np.hypot(X-C[0],Y-C[1])<PR*0.98
Z[inside]=-0.03
import bmesh
verts=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1).tolist()
faces=[]
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i; faces.append((a,a+1,a+1+nx,a+nx))
me=bpy.data.meshes.new("melt"); me.from_pydata(verts,[],faces); me.update()
mo2=bpy.data.objects.new("melt",me); sc.collection.objects.link(mo2); add(mo2,melt)
for p in me.polygons: p.use_smooth=True
if RAKE:
    l=bpy.data.lights.new("rake",'AREA'); l.size=1.2; l.energy=900; l.color=(1,.93,.85)
    o=bpy.data.objects.new("rake",l); o.location=(-3.2,0.6,0.55); sc.collection.objects.link(o)
    d=Vector((0,0.4,0.05))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
