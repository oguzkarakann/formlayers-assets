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
# original knurled grip, the same height texture used two ways: Bump node (normals only) and real vertex displacement
# args: MODE pair|cut ; TURN rotation in knurl pitches
MODE=argv[4] if len(argv)>4 else "pair"
TURN=float(argv[5]) if len(argv)>5 else 0.
NK=32; RG=.44; AMP=.034; Z0,Z1=.34,1.74; PZ=2*math.pi*RG/NK   # diamonds: square pitch
NZ=round((Z1-Z0)/PZ); PZ=(Z1-Z0)/NZ
def hgt(u,v):   # one tile = one diamond pitch, height 0..1 (pyramids with a small flat crest)
    a=1-np.abs(2*((u+v)%1.)-1); b=1-np.abs(2*((u-v)%1.)-1); return np.minimum(np.minimum(a,b),11/12)*12/11
S=256; g=(np.arange(S)+.5)/S; uu,vv=np.meshgrid(g,g); hh=hgt(uu,vv)
img=bpy.data.images.new("knurl",S,S,float_buffer=True,is_data=True); px=np.ones((S,S,4),dtype=np.float32); px[...,:3]=hh[...,None]; img.pixels.foreach_set(px.ravel()); img.update()
def fade(z): return ss((z-Z0)/(PZ*.6))*ss((Z1-z)/(PZ*.6))
def metal(name,bump):
    m=mat(name,hexc("#8F877E"),1.,.30); nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    if bump:
        uv=nt.nodes.new("ShaderNodeUVMap"); uv.uv_map="uv"; t=nt.nodes.new("ShaderNodeTexImage"); t.image=img; t.interpolation='Cubic'
        b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=1.; b.inputs["Distance"].default_value=AMP
        nt.links.new(uv.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"])
    return m
body=mat("body",hexc("#CFCAC3"),1.,.30,0.,("noise",240,.03))
dark=mat("dark",hexc("#3A2A20"),0.,.45,0.,("noise",300,.05))
cutm=mat("cutm",hexc("#8A5230"),.6,.5,0.,("noise",180,.05))
def sleeve(name,disp,ztop=Z1):
    nu=NK*(24 if disp else 8); nz=int(NZ*(24 if disp else 4)*(ztop-Z0)/(Z1-Z0))
    zz=np.linspace(Z0,ztop,nz+1); th=np.arange(nu+1)/nu
    T,Z=np.meshgrid(th,zz); h=hgt(T*NK,(Z-Z0)/PZ) if disp else np.zeros_like(T)
    # valley radius RG, crests rise by AMP; the smooth sleeve sits at the mean height
    fd=np.array([fade(z) if ztop==Z1 else ss((z-Z0)/(PZ*.6)) for z in zz])[:,None]
    r=RG+AMP*h*fd if disp else np.full_like(T,RG+AMP*.36)
    X=r*np.cos(T*2*np.pi); Y=r*np.sin(T*2*np.pi)
    V=np.stack([X,Y,Z],-1).reshape(-1,3); n=nu+1
    i,j=np.meshgrid(np.arange(nz),np.arange(nu),indexing='ij'); q=(i*n+j).ravel()
    # split every quad along the knurl creases so ridges stay clean
    i=i.ravel(); j=j.ravel(); m=np.isin((i+j+1)%12,(0,1,11)) if disp else np.zeros(len(q),bool)
    F=np.concatenate([np.stack([q,q+1,q+n],-1)[m],np.stack([q+1,q+n+1,q+n],-1)[m],np.stack([q,q+1,q+n+1],-1)[~m],np.stack([q,q+n+1,q+n],-1)[~m]])
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F.tolist())
    ul=me.uv_layers.new(name="uv"); vi=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get("vertex_index",vi)
    U=np.stack([T*NK,(Z-Z0)/PZ],-1).reshape(-1,2)[vi]; ul.data.foreach_set("uv",U.astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,metal(name,not disp))
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    if disp: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(14))
    else: bpy.ops.object.shade_smooth()
    if ztop<Z1:   # section face
        k=nz*n; ring=[tuple(V[k+a]) for a in range(nu)]; c=link(name+"c",ring,[tuple(range(nu))],cutm)
        c.location.z=.0004; parts=[o,c]
    else: parts=[o]
    return parts
def grip(x,disp,rot):
    R=RG+AMP*.9
    P=[rev("foot",[(0,0),(R-.03,0)]+arc(R-.02,.02,.02,-90,0,6)+arc(R-.02,.27,.02,0,90,6)+[(RG-.03,.29)],body),
       rev("neck1",[(RG-.02,.285),(RG-.02,Z0+.004),(RG+(0 if disp else AMP*.36),Z0+.002)],dark)]
    P+=sleeve("sl%d"%disp,disp,Z1 if MODE=="pair" else 1.16)
    if MODE=="pair":
        P+=[rev("neck2",[(RG+(0 if disp else AMP*.36),Z1-.002),(RG-.02,Z1-.004),(RG-.02,Z1+.055)],dark),
            rev("cap",[(RG-.03,Z1+.05)]+arc(R-.02,Z1+.07,.02,-90,0,6)+arc(R-.07,Z1+.25,.07,0,90,14)+[(.20,Z1+.32),(.185,Z1+.315),(.17,Z1+.30),(0,Z1+.30)],copper)]
    for o in P: o.location.x=x; o.rotation_euler=(0,0,rot)
r_=2*math.pi*(TURN)/NK
grip(-.56,False,r_); grip(.56,True,r_)
