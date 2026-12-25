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
# original printed enclosure corner with a boss, knurled brass insert, soldering-iron tip
# args: MODE full|half|cutall|loose ; DEPTH insert depth 0..1 ; TIP tip gap above the insert (<0 = no tip)
MODE=argv[4] if len(argv)>4 else "full"
DEPTH=float(argv[5]) if len(argv)>5 else 1.
TIP=float(argv[6]) if len(argv)>6 else -1.
LH=.021          # printed layer height
def plastic(name,c="#DCC9AD"):
    m=mat(name,hexc(c),0.,.48,0.,("noise",120,.05)); p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value=.12; p.inputs["Subsurface Radius"].default_value=(.03,.02,.012); return m
pla=plastic("pla"); sect=plastic("sect","#CDB593")
_nt=sect.node_tree; _tc=_nt.nodes.new("ShaderNodeTexCoord"); _w=_nt.nodes.new("ShaderNodeTexWave"); _w.bands_direction='Z'; _w.inputs["Scale"].default_value=.314159/LH
_b=_nt.nodes.new("ShaderNodeBump"); _b.inputs["Strength"].default_value=.3; _b.inputs["Distance"].default_value=.004
_nt.links.new(_tc.outputs["Object"],_w.inputs["Vector"]); _nt.links.new(_w.outputs[1],_b.inputs["Height"]); _nt.links.new(_b.outputs[0],_nt.nodes["Principled BSDF"].inputs["Normal"])
def topm():      # top skin: diagonal extrusion lines
    m=plastic("top"); nt=m.node_tree; p=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord"); w=nt.nodes.new("ShaderNodeTexWave"); w.bands_direction='DIAGONAL'; w.inputs["Scale"].default_value=11.; w.inputs["Distortion"].default_value=.15
    mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(1,1,0); b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.7; b.inputs["Distance"].default_value=.008
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],w.inputs["Vector"]); nt.links.new(w.outputs[1],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
top=topm()
brass=mat("brass",hexc("#C08A4C"),1.,.29,0.,("noise",260,.03))
steel=mat("steel",hexc("#A9A29A"),1.,.27,0.,("noise",220,.04))
tipm=mat("tipm",hexc("#5E554D"),1.,.36,0.,("noise",160,.08))
def rip(z): return -.0045*(1-abs(math.sin(math.pi*z/LH)))**1.5     # rounded bead, sharp groove between layers
def layers(r,z0,z1,step=6): n=round((z1-z0)/LH)*step; return [(r+rip(z0+(z1-z0)*i/n),z0+(z1-z0)*i/n) for i in range(n+1)]
BASE=round(.30/LH)*LH; ZT=BASE+round(1.05/LH)*LH; RB=.62     # boss top, boss radius
L=.62; RI=.30; RH=.262; RT=.165; PIT=.062                    # insert length, radius, hole radius, thread radius, pitch
# base plate: rounded outline swept through the printed layers
def plate(x0,x1,y0,y1,r,z0,z1,m,mt):
    P=[]
    for cx,cy,a0 in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
        for k in range(17): a=math.radians(a0+90*k/16); P.append((cx,cy,math.cos(a),math.sin(a)))
    Zs=layers(0,z0,z1); V=[(cx+(r+o)*c,cy+(r+o)*s,z) for o,z in Zs for cx,cy,c,s in P]; n=len(P)
    Fc=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(Zs)-1) for k in range(n)]
    link("plate",V,Fc,m,60)
    j=(len(Zs)-1)*n; link("ptop",[V[j+k] for k in range(n)],[tuple(range(n))],mt)
half=MODE in("half","cutall")
def boss(x,y,filled):
    # profile runs up the outside, across the top and down the hole
    out=[(RB,BASE-.002)]+layers(RB,BASE,ZT-LH)+[(RB-.004,ZT-.004),(RB-.012,ZT)]
    zi=ZT-L
    hole=[(RH+.02,ZT),(RH,ZT-.05),(RH,ZT-.86),(RH-.03,ZT-.89),(0,ZT-.89)]
    if filled: hole=[((q-.045 if MODE=='cutall' and .24<q else q+.0015),z) for q,z in INS_OUT(ZT-L)][::-1]+[(RH,ZT-L-.004),(RH,ZT-.86),(RH-.03,ZT-.89),(0,ZT-.89)]
    if half: o=rev("boss",out+hole+[(0,BASE-.002)],pla,512,None,True,40)
    else:
        rev("boss",out,pla,512,None,False,60); o=rev("btop",[(RB-.012,ZT)]+hole,top,512,None,False,40)
    o.location=(x,y+(.0015 if half else 0),0)
    if not half: bpy.data.objects["boss"].location=(x,y,0); bpy.data.objects["boss"].name="b_"
    if half:
        o.data.materials.append(sect)
        for f in o.data.polygons:
            if len(f.vertices)>8: f.material_index=1
# insert, z=0 at its lower end: pilot, two opposed helical knurl bands with a groove between, top flange band
GA=(.10,.31); GB=(.37,.58)
def INS_OUT(z0=0.):   # outer envelope of the knurls (r,z) from bottom to top
    p=[(.225,0),(.245,.015),(.245,GA[0]-.012),(RI,GA[0]+.012),(RI,GA[1]-.012),(.252,GA[1]+.008),(.252,GB[0]-.008),(RI,GB[0]+.012),(RI,GB[1]-.004),(RI-.012,GB[1]+.010),(RI-.012,L)]
    return [(r,z+z0) for r,z in p]
NKN=34
def insert(x,y,z,m,hf=False,rot=None):
    # knurl teeth and thread crests both run along mesh lines, so the ridges stay crisp
    P=INS_OUT(); o_=[]
    for (r0,z0),(r1,z1) in zip(P,P[1:]):
        n=max(1,int((z1-z0)/.006)); o_+=[(r0+(r1-r0)*i/n,z0+(z1-z0)*i/n) for i in range(n)]
    o_+=[(RI-.012,L-.006),(RI-.018,L)]
    def tw(z):
        k=2*math.pi/NKN/.14; a=min(max(z-GA[0],0),GA[1]-GA[0]); b=min(max(z-GB[0],0),GB[1]-GB[0]); return k*(b-a)
    SUB=16; N=NKN*SUB; V=[];Fc=[]; K=12
    zb=[L+PIT-(L+2*PIT)*i/round((L+2*PIT)/PIT*K) for i in range(round((L+2*PIT)/PIT*K)+1)]
    n=len(o_)+len(zb)
    for i in range(N+1):
        t=2*math.pi*i/N
        for r,q in o_:
            d=.026*tri(i/SUB)*min(1,max(0,(r-.255)/.03)) if (GA[0]<q<GA[1] or GB[0]<q<GB[1]) else 0
            a=t+tw(q); V.append(((r-d)*math.cos(a),(r-d)*math.sin(a),q))
        for k,q in enumerate(zb):
            zz=min(L,max(0,q+PIT*(i/N))); d=.034*ss((L-zz)/.06)*ss(zz/.05)*tri(k/K)
            r=RT+.034*max(0,1-(L-zz)/.034)-d+.012; V.append((r*math.cos(t),r*math.sin(t),zz))
    for i in range(N):
        for k in range(n): kk=(k+1)%n; Fc.append((i*n+k,i*n+kk,(i+1)*n+kk,(i+1)*n+k))
    me=bpy.data.meshes.new("ins"); me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    if hf:
        q=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,1e-4,0),plane_no=(0,1,0),clear_inner=True,dist=1e-7)
        ed=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=ed,sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("ins",me); sc.collection.objects.link(o); add(o,m); smooth(o,ang=24)
    o.location=(x,y,z)
    if rot: o.rotation_euler=rot
    return o
def tip(x,y,z):        # iron tip: pilot, shoulder that sits on the insert, taper, shank, copper-tone collar
    pr=[(0,-.20),(.10,-.20),(.118,-.18),(.118,-.002),(.122,0),(.262,0),(.275,.013),(.275,.10),(.262,.115),(.25,.14),(.17,.52),(.165,.56)]
    pr+=[(.165,1.25)]; o=rev("tip",pr,tipm,256); o.location=(x,y,z)
    q=rev("shank",[(.165,1.2),(.27,1.2)]+arc(.285,1.215,.015,-90,0,5)+[(.30,1.6),(.30,6.5)],steel,256); q.location=(x,y,z)
if MODE in("full","half","cutall"):
    y1=0 if half else 0
    if half:
        plate(-1.5,1.5,0,2.2,.02,0,BASE,pla,top)
    else: plate(-1.15,3.8,-1.45,3.4,.42,0,BASE,pla,top)
    boss(0,0,MODE!="half" or DEPTH>=1)
    ztop=ZT+L*(1-DEPTH)*.96
    insert(0,0,ztop-L,brass,MODE=="cutall")
    if TIP>=0: tip(0,0,ztop+TIP)
    if MODE=="full":
        # second insert waiting beside the boss, and a rib tying boss to plate
        insert(.50,-1.02,BASE,brass)
        boss(.98,1.72,False)
else:
    insert(0,0,.0,brass); insert(.86,.30,RI,brass,False,(math.radians(90),0,math.radians(-35)))
