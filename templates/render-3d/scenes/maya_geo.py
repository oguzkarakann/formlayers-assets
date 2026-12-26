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

# original handheld radio, five design stages from familiar to radical, on a ledge with a copper slider
# args: S stage 0..4 (fractions = in-betweens, 3 = the MAYA point)
S=float(argv[4]) if len(argv)>4 else 3.
from skimage.measure import marching_cubes
K=[ # body cx,cz,hx,hy,hz,R2,e,pillow | ring cz,rx,rz,rr,tube,k | twist | speaker x,z,R | dial x,z,r | groove
 (0,.50,.85,.25,.50,.09,.06,.0,  1.00,.52,.25,.09,.040,.015, 0,  -.36,.50,.34,  .47,.66,.155, 1),
 (0,.50,.85,.26,.50,.24,.12,.05, 1.00,.56,.28,.20,.052,.07,  0,  -.36,.50,.34,  .45,.60,.165, 1),
 (0,.49,.84,.28,.49,.40,.20,.14, .98,.62,.36,.33,.070,.14,   0,  -.33,.48,.33,  .44,.53,.175, 1),
 (0,.46,.83,.31,.46,.45,.27,.26, .93,.63,.50,.48,.092,.22,   0,  -.27,.45,.30,  .43,.46,.185, 1),
 (-.16,.34,.40,.25,.28,.28,.24,.3, .90,.70,.76,.70,.125,.42, 1.15,-.27,.45,.0,  .52,.40,.13, 0)]
i0=min(3,int(S)); f_=S-i0; f_=ss(f_); q=[a+(b-a)*f_ for a,b in zip(K[i0],K[i0+1])]
(cx,cz,hx,hy,hz,R2,e,pil,rz0,rx,rz,rr,tb,kk,tw,spx,spz,spr,dx,dz,dr,gv)=q
ZB=.30; h_=.0055
def rrect(x,z,a,b,r): u=np.abs(x)-a+r; v=np.abs(z)-b+r; return np.minimum(np.maximum(u,v),0)+np.hypot(np.maximum(u,0),np.maximum(v,0))-r
def smin(a,b,k): t=np.clip(k-np.abs(a-b),0,None)/k; return np.minimum(a,b)-t*t*t*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def base(x,y,z):
    if tw:
        a=tw*(z-.45); c,s=np.cos(a),np.sin(a); x,y=c*x+s*y,-s*x+c*y
    d2=rrect(x-cx,z-cz,hx,hz,R2); rad=np.clip(((x-cx)/hx)**2+((z-cz)/hz)**2,0,2)
    he=hy*(1-pil*rad*.55); u=d2+e; v=np.abs(y)-he+e
    b=np.minimum(np.maximum(u,v),0)+np.hypot(np.maximum(u,0),np.maximum(v,0))-e
    r=np.hypot(rrect(x,z-rz0,rx,rz,rr),y*(.80 if S<3 else .72))-tb
    return smin(b,r,kk)
def front(x,z):   # y of the front surface
    ys=np.linspace(-.6,0,1200); d=base(np.full(1200,x),ys,np.full(1200,z)); i=np.argmax(d<0); return ys[i]
dy=front(dx,dz) if S<3.3 else -.2
xs=np.arange(-1.02,1.02,h_,np.float32); ys=np.arange(-.72 if tw else -.40,.72 if tw else .40,h_,np.float32); zs=np.arange(-.05,1.86,h_,np.float32)
D=np.empty((len(xs),len(ys),len(zs)),np.float32); Y,Z=np.meshgrid(ys,zs,indexing='ij')
HP=.064; holes=[]
for r_ in range(-7,8):
    for c_ in range(-7,8):
        X_=(c_+.5*(r_%2))*HP; Z_=r_*HP*.866; w_=ss((spr-math.hypot(X_,Z_))/.05)
        if w_>.45: holes.append((spx+X_,spz+Z_,.0195*w_))
for i,x in enumerate(xs):
    X=np.full_like(Y,x); d=base(X,Y,Z)
    if gv>0 and S<=3: d=smax(d,-(np.maximum(np.abs(Y)-.006,-d-.016*gv)),.004)     # parting line
    fr_=Y<0
    if S<3.3:
        c=np.hypot(x-dx,Z-dz)-(dr+.014); d=np.where(fr_,smax(d,-np.maximum(c,Y-(dy+.035)),.012),d)
    for a,b,r in holes:
        if abs(x-a)<.04: d=np.where(fr_,smax(d,-np.maximum(np.hypot(x-a,Z-b)-r,Y+.02),.007),d)
    D[i]=d
V,F_,N_,_=marching_cubes(D,0.)
V=V*h_+np.array([xs[0],ys[0],zs[0]]); bd=base(V[:,0],V[:,1],V[:,2]); V[:,2]-=V[:,2].min()-ZB; 
body=mat("body",hexc("#E9DFCF"),0.,.40,0.,("noise",240,.035)); dark=mat("dark",hexc("#2E211A"),0.,.7)
me=bpy.data.meshes.new("body"); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.astype(np.float32).ravel())
F_=F_[:,::-1]; me.loops.add(len(F_)*3); me.loops.foreach_set("vertex_index",F_.ravel().astype(np.int32)); me.polygons.add(len(F_)); me.polygons.foreach_set("loop_start",np.arange(0,len(F_)*3,3,dtype=np.int32))
me.materials.append(body); me.materials.append(dark)
deep=(bd[F_].mean(1)<-.020)&(np.hypot(V[F_].mean(1)[:,0]-dx,V[F_].mean(1)[:,2]-ZB-dz)>dr+.03); me.update(calc_edges=True)
me.polygons.foreach_set("use_smooth",np.ones(len(F_),bool)); me.update(); me.validate()
# speaker holes darken with depth (per-vertex, so the edge stays smooth)
dk_=np.clip((-bd-.012)/.016,0,1)*(np.hypot(V[:,0]-dx,V[:,2]-ZB-dz)>dr+.03)*(np.hypot(V[:,0]-spx,V[:,2]-ZB-spz)<spr+.06)
me.attributes.new("dk",'FLOAT','POINT').data.foreach_set("value",dk_.astype(np.float32))
_n=body.node_tree; _a=_n.nodes.new("ShaderNodeAttribute"); _a.attribute_name="dk"; _x=_n.nodes.new("ShaderNodeMixRGB"); _x.inputs[1].default_value=hexc("#E9DFCF"); _x.inputs[2].default_value=hexc("#2E211A"); _n.links.new(_a.outputs["Fac"],_x.inputs[0]); _n.links.new(_x.outputs[0],_n.nodes["Principled BSDF"].inputs["Base Color"])
bo=bpy.data.objects.new("body",me); sc.collection.objects.link(bo)
sm_=bo.modifiers.new("s","LAPLACIANSMOOTH"); bo.modifiers.remove(sm_)
if S<3.3:   # knurled copper dial facing the viewer
    n_=48
    kn=lambda t,r,z: r-(.006*(.5+.5*math.cos(n_*t)) if (r>dr-.004 and .012<z<.092) else 0)
    pr=[(dr-.012,-.03),(dr-.004,0),(dr,.010),(dr,.018)]+[(dr,.018+.068*i/8) for i in range(1,9)]+arc(dr-.02,.090,.018,0,90,8)+[(dr-.045,.108)]+[(dr-.055,.100),(dr-.07,.094),(0,.090)]
    dl=rev("dial",pr,copper,960,kn,False,30); dl.rotation_euler=(math.radians(90),0,0); dl.location=(dx,dy+.03,ZB+dz)
    ia=math.radians(130-40*S); rm=dr*.62; bpy.ops.mesh.primitive_cube_add(size=1,location=(dx+rm*.72*math.cos(ia),dy+.03-.091,ZB+dz+rm*.72*math.sin(ia)),rotation=(0,-ia,0)); mk=bpy.context.object; mk.scale=(dr*.48,.008,.014); add(mk,dark)
    if S<1.6:   # second small knob disappears into the big one
        s_=1-ss(S/1.6); fy=front(.47,.27); 
        if s_>.05:
            r=.072*s_; k2=rev("k2",[(r,-.05),(r,.045)]+arc(r-.012,.045,.012,0,90,6)+[(0,.057)],copper,480,lambda t,q,z:q-(.004*(.5+.5*math.cos(30*t)) if q>r-.002 else 0)); k2.rotation_euler=(math.radians(90),0,0); k2.location=(.47,fy,ZB+.27)
else:       # a loose copper ball resting in the loop: no visible control left
    bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96,radius=.15); b_=add(bpy.context.object,copper); bpy.ops.object.shade_smooth()
    dg=bpy.context.evaluated_depsgraph_get(); g_=2-1; bx=.10
    # drop the ball until it touches the body
    P=V; hz_=P[(np.hypot(P[:,0]-bx,P[:,1])<.15)&(P[:,2]<ZB+1.0)]; top_=max(p[2]+math.sqrt(max(0,.15**2-(p[0]-bx)**2-p[1]**2)) for p in hz_[::7]); b_.location=(bx,0,top_-.004)
# ledge with slider track
ledge=mat("ledge",hexc("#5A473A"),0.,.46,0.,("noise",90,.05)); inl=mat("inl",hexc("#DCCDB8"),0.,.5)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.17,ZB/2-1.5)); le=bpy.context.object; le.scale=(9,1.46,ZB+3); bpy.ops.object.transform_apply(scale=True,location=True); add(le,ledge)
TY=-.66; SP=.36
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,TY,ZB)); g=bpy.context.object; g.scale=(4*SP+.26,.055,.09); bpy.ops.object.transform_apply(scale=True)
bv=g.modifiers.new("b","BEVEL"); bv.width=.027; bv.segments=12; bv.affect='EDGES'; bv.limit_method='ANGLE'
cut(le,g); bake_mesh(le,.014,30)
for i in range(5):
    x=(i-2)*SP; m_=copper if i==3 else inl; l_=.20 if i==3 else .085
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,TY+.075+l_/2,ZB)); t=bpy.context.object; t.scale=(.026 if i==3 else .012,l_,.006); bpy.ops.object.transform_apply(scale=True); add(t,m_)
sx=(S-2)*SP
sl=rev("sl",[(.02,-.03),(.02,.012),(.088,.012),(.094,.018)]+[(.094,.018+.07*i/6) for i in range(1,7)]+arc(.078,.088,.016,0,90,6)+[(.055,.104),(.045,.098),(0,.092)],copper,720,lambda t,r,z:r-(.005*(.5+.5*math.cos(36*t)) if r>.0935 else 0)); sl.location=(sx,TY,ZB)
