# args: B (bend 0..1), GAP (ply separation), UP (punch lift), MODE press|shell
B=float(argv[4]) if len(argv)>4 else 1.0
GAP=float(argv[5]) if len(argv)>5 else 0.0
UP=float(argv[6]) if len(argv)>6 else 0.0
MODE=argv[7] if len(argv)>7 else "shell"
import numpy as np
copper = mat("copper", hexc("#A4643C"), 1., .3, 0.)
alu = mat("alu", hexc("#C9C6C1"), 1., .34, 0., ("noise",60,.03))
mould = mat("mould", hexc("#4F3B2F"), 0., .5, 0., ("noise",120,.05))
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
def wood(name,axis,c0,c1,seed):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    at=nt.nodes.new("ShaderNodeAttribute"); at.attribute_name="wc"
    def tex(sl,sc_,det,dist):
        mp=nt.nodes.new("ShaderNodeMapping"); s=[sc_]*3; s[axis]=sl; mp.inputs["Scale"].default_value=s; mp.inputs["Location"].default_value=(seed*3.1,seed*1.7,seed*5.3)
        t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=det; t.inputs["Distortion"].default_value=dist
        nt.links.new(at.outputs["Vector"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); return t
    a_=tex(.7,7,5,.6); b_=tex(2.5,90,4,0)
    mx=nt.nodes.new("ShaderNodeMix"); mx.data_type='FLOAT'; mx.inputs[0].default_value=.4
    nt.links.new(a_.outputs[0],mx.inputs[2]); nt.links.new(b_.outputs[0],mx.inputs[3])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.36; cr.color_ramp.elements[1].position=.62
    cr.color_ramp.elements[0].color=hexc(c1); cr.color_ramp.elements[1].color=hexc(c0)
    nt.links.new(mx.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs["Base Color"])
    bp=nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=.12; bp.inputs["Distance"].default_value=.01
    nt.links.new(b_.outputs[0],bp.inputs["Height"]); nt.links.new(bp.outputs[0],p.inputs["Normal"])
    p.inputs["Roughness"].default_value=.5; p.inputs["Coat Weight"].default_value=.08; return m
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
S=1.25; N=161; YW=0.62; NP=7; TP=0.032
ss=np.linspace(-S,S,N)
sm_=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1))
def curve(b):
    th=np.where(ss>0, 64*sm_((ss-.12)/.75), -34*sm_((-ss-.12)/.7))*b
    th=np.radians(th); ds=ss[1]-ss[0]
    x=np.concatenate([[0],np.cumsum((np.cos(th[1:])+np.cos(th[:-1]))/2*ds)]); z=np.concatenate([[0],np.cumsum((np.sin(th[1:])+np.sin(th[:-1]))/2*ds)])
    k=N//2; return x-x[k],z-z[k],-np.sin(th),np.cos(th)
def mesh(name,verts,faces,m,wc=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in verts],[],faces); me.validate(); me.update()
    if wc is not None:
        a=me.attributes.new("wc",'FLOAT_VECTOR','POINT'); a.data.foreach_set("vector",np.array(wc,dtype=np.float32).ravel())
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30)); return o
def slab(name,b,d0,d1,z0,m,seed):
    x,z,nx,nz=curve(b); c=.004; V=[];W_=[];F=[]
    rings=[(-YW,c),(-YW+c,0),(YW-c,0),(YW,c)]
    for y,i in rings:
        for d in (d0+i,d1-i):
            for k in range(N):
                e=i*(1 if k==0 else -1 if k==N-1 else 0)
                V.append((x[k]+nx[k]*d+e,y,z0+z[k]+nz[k]*d)); W_.append((ss[k],y,d+seed))
    n=2*N
    for j in range(3):
        for k in range(N-1):
            for q in (0,N): F.append((j*n+q+k,j*n+q+k+1,(j+1)*n+q+k+1,(j+1)*n+q+k))
        for k in (0,N-1): F.append((j*n+k,(j+1)*n+k,(j+1)*n+N+k,j*n+N+k))
    for j in (0,3):
        for k in range(N-1): F.append((j*n+k,j*n+k+1,j*n+N+k+1,j*n+N+k))
    return mesh(name,V,F,m,W_)
Z0=.55 if MODE=="press" else .012
LIFT=0
if MODE=="press":
    # smallest lift that keeps the part-bent stack above the die, and the punch above the stack
    gx_=np.linspace(-1.1,1.0,400)
    def ext(b,d):
        x,z,nx,nz=curve(b); return x+nx*d,z+nz*d
    dx,dz=ext(1.0,0); ddx=np.concatenate([[dx[0]-(dx[1]-dx[0])*40],dx,[dx[-1]+(dx[-1]-dx[-2])*40]]); ddz=np.concatenate([[dz[0]-(dz[1]-dz[0])*40],dz,[dz[-1]+(dz[-1]-dz[-2])*40]])
    sx,sz=ext(B,0); LIFT=max(0,float(np.max(np.interp(sx,ddx,ddz)-sz))) if B<1 else 0
    if B==0: LIFT+=.04
    px_,pz_=ext(1.0,NP*TP); tx_,tz_=ext(B,NP*TP); tz_=tz_+LIFT+(NP-1)*GAP
    g_=np.linspace(max(px_[0],tx_[0]),min(px_[-1],tx_[-1]),400)
    UP=max(UP,float(np.max(np.interp(g_,tx_,tz_)-np.interp(g_,px_,pz_)))+.004 if B<1 else 0)
    print("LIFT",LIFT,"UP",UP)
for i in range(NP):
    ax=i%2
    m=wood(f"w{i}",ax,"#DDC094" if ax==0 else "#B98A56","#B58A56" if ax==0 else "#84552F",i+1)
    d=i*TP; slab(f"ply{i}",B,d+.0006,d+TP-.0006,Z0+i*GAP+LIFT,m,i*1.7)
def cyl(loc,r,h,m,rot=(0,0,0),v=96,b=.01):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=h,location=loc,rotation=rot); o=add(bpy.context.object,m); bev(o,b,3)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); return o
def box(loc,dim,m,b=.015):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=dim; bpy.ops.object.transform_apply(scale=True,location=False); add(o,m); bev(o,b,4); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); return o
if MODE=="press":
    x,z,nx,nz=curve(1.0); YM=YW+.1; XE=1.42
    def block(name,d,zoff,flat,m):
        px=x+nx*d; pz=z+nz*d+zoff
        # extend past the sheet along the wing tangents, then resample as a height field
        t0=(px[0]-px[1],pz[0]-pz[1]); t1=(px[-1]-px[-2],pz[-1]-pz[-2])
        px=np.concatenate([[px[0]+t0[0]*40],px,[px[-1]+t1[0]*40]]); pz=np.concatenate([[pz[0]+t0[1]*40],pz,[pz[-1]+t1[1]*40]])
        gx=np.linspace(-XE,1.18,220); gz=np.interp(gx,px,pz); V=[];F=[];n=len(gx)
        for y in (-YM,YM):
            V+=[(a,y,c) for a,c in zip(gx,gz)]; V+=[(a,y,flat) for a in gx]
        for k in range(n-1):
            F+=[(k,k+1,n+k+1,n+k),(2*n+k,2*n+k+1,3*n+k+1,3*n+k),(k,k+1,2*n+k+1,2*n+k),(n+k,n+k+1,3*n+k+1,3*n+k)]
        F+=[(0,n,3*n,2*n),(n-1,2*n-1,4*n-1,3*n-1)]
        o=mesh(name,V,F,m); bev(o,.012,3); return o
    block("die",-.002,Z0,.10,mould)
    TOPZ=Z0+1.42+UP
    block("punch",NP*TP+.004,Z0+UP,TOPZ,mould)
    box((-.12,0,.05),(3.3,1.75,.1),alu)
    box((-.12,0,TOPZ+.07),(3.3,.34,.14),copper,.02)
    for X in (-1.63,1.39):
        cyl((X,0,2.3),.055,4.6,alu)
        cyl((X,0,TOPZ+.20),.12,.12,copper,v=6)
else:
    # small original copper G-clamp gripping the tall wing's edge
    x,z,nx,nz=curve(B); k=int(N*.93); T_=NP*TP
    e=bpy.data.objects.new("clamp",None); sc.collection.objects.link(e)
    base=Vector((x[k]+nx[k]*T_/2,0,Z0+z[k]+nz[k]*T_/2))
    # local frame: X = along sheet (outwards), Z = sheet normal
    tx=Vector((nz[k],0,-nx[k])); nn=Vector((nx[k],0,nz[k]))
    from mathutils import Matrix
    M=Matrix((tx,Vector((0,1,0)),nn)).transposed().to_4x4()
    if M.determinant()<0: M=Matrix((tx,Vector((0,-1,0)),nn)).transposed().to_4x4()
    e.matrix_world=Matrix.Translation(base+Vector((0,-.28,0)))@M
    parts=[box((.24,0,0),(.09,.17,.76),copper,.02),box((.07,0,-.325),(.42,.15,.09),copper,.02),box((.07,0,.325),(.42,.15,.09),copper,.02),
      cyl((-.06,0,-.195),.075,.17,copper),cyl((-.06,0,.36),.04,.5,alu),cyl((-.06,0,.14),.085,.05,alu),cyl((-.06,0,.63),.10,.07,copper),cyl((-.06,0,.63),.022,.42,alu,(math.radians(90),0,0))]
    bpy.context.view_layer.update()
    for q in parts: q.parent=e
    for w_ in range(14):
        bpy.ops.mesh.primitive_torus_add(major_radius=.04,minor_radius=.007,major_segments=48,minor_segments=8,location=(-.06,0,.38+w_*.015)); q=add(bpy.context.object,alu); q.parent=e
