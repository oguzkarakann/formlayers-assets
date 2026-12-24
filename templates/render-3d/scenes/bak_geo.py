# original phenolic knob + switch plate. args: MODE plate|mould|heat ; A,B,C
import bmesh, random
MODE=argv[4] if len(argv)>4 else "plate"
A=float(argv[5]) if len(argv)>5 else 0.; B=float(argv[6]) if len(argv)>6 else 0.; ST=argv[7] if len(argv)>7 else "part"
def phen(name,c1,c2,rough):
    m=mat(name,hexc(c1),0.,rough,0.,None,.6); nt=m.node_tree; p=nt.nodes["Principled BSDF"]; p.inputs["Coat Roughness"].default_value=.04
    tc=nt.nodes.new("ShaderNodeTexCoord"); n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=2.6; n.inputs["Detail"].default_value=7; n.inputs["Distortion"].default_value=1.6
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.40; cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[0].color=hexc(c1); cr.color_ramp.elements[1].color=hexc(c2)
    nt.links.new(tc.outputs["Object"],n.inputs["Vector"]); nt.links.new(n.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs["Base Color"]); return m
bake=phen("bake","#2B120A","#54240F",.22)
powder=mat("powder",hexc("#5C3620"),0.,.95,0.,("noise",70,1.))
grain=mat("grain",hexc("#6E4429"),0.,.9)
steel=mat("steel",hexc("#8C847B"),1.,.34,0.,("noise",220,.05))
steel_l=mat("steel_l",hexc("#C9C4BD"),1.,.28,0.,("noise",220,.04))
copper=mat("copper",hexc("#A4643C"),1.,.26)
stone=mat("stone",hexc("#EFE6D9"),0.,.8,0.,("stone",14,.4))
backm=mat("back",hexc("#EFE6D9"),0.,.9)
def add(o,m): o.data.materials.append(m); return o
def smooth(o,w_=0,s=3,ang=32):
    if w_: md=o.modifiers.new("b","BEVEL"); md.width=w_; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40)
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); return o
def arc(cx,cz,r,a0,a1,n=10): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def rev(name,prof,m,N=720,mod=None):
    me=bpy.data.meshes.new(name); V=[];Fc=[]; n=len(prof)
    for i in range(N):
        t=2*math.pi*i/N
        for r,z in prof:
            q=mod(t,r,z) if mod else r; V.append((q*math.cos(t),q*math.sin(t),z))
    for i in range(N):
        j=(i+1)%N
        for k in range(n-1): Fc.append((i*n+k,i*n+k+1,j*n+k+1,j*n+k))
    me.from_pydata(V,[],Fc); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); return smooth(o)
def rbox(x,y,z0,z1,r,m,w_=.02,c=(0,0)):   # rounded-corner slab
    from shapely.geometry import box as sb
    p=list(sb(-x+r,-y+r,x-r,y-r).buffer(r,quad_segs=16).exterior.coords)[:-1]; me=bpy.data.meshes.new("rb"); bm=bmesh.new()
    a=[bm.verts.new((u+c[0],v+c[1],z0)) for u,v in p]; b=[bm.verts.new((u+c[0],v+c[1],z1)) for u,v in p]
    for k in range(len(p)): bm.faces.new((a[k],a[(k+1)%len(p)],b[(k+1)%len(p)],b[k]))
    bm.faces.new(a); bm.faces.new(b); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("rb",me); sc.collection.objects.link(o); add(o,m); return smooth(o,w_,5)
def cyl(x,y,z0,z1,r,m,w_=.012,v=128):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=z1-z0,location=(x,y,(z0+z1)/2)); o=add(bpy.context.object,m); return smooth(o,w_,4) if w_ else o
def cut(o,c,first=True):
    c.hide_render=True; md=o.modifiers.new("c","BOOLEAN"); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'
    if first: o.modifiers.move(len(o.modifiers)-1,0)
def bake_mesh(o):   # apply booleans, then shade the new faces flat
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    if me.attributes.get("custom_normal"): me.attributes.remove(me.attributes["custom_normal"])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.dissolve_limit(bm,angle_limit=.002,verts=bm.verts,edges=bm.edges); bm.to_mesh(me); bm.free()
    smooth(o,.005,2,25); o.modifiers["b"].harden_normals=True
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object,stone)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,12,14),rotation=(math.radians(90),0,0)); add(bpy.context.object,backm)
# knob: skirt, tapered fluted grip, shallow dome (radius only shrinks upwards, so it leaves the mould)
KH=.66; NF=16
prof=[(0,0),(.645,0)]+arc(.63,.03,.03,-30,80,8)+[(.60,.075)]
prof+= [(.535-.055*i/30,.10+.46*i/30) for i in range(31)]
prof+= [(.48-.05*(1-math.cos(math.radians(90*i/12))),.56+.06*math.sin(math.radians(90*i/12))) for i in range(1,13)]
prof+= [(.43*(1-i/40),.62+.04*(1-(1-i/40)**2)) for i in range(1,41)]
def flute(t,r,z):   # flutes run out over the dome, so the part has no undercut
    if z<.10 or r<.20: return r
    e=min(1,(z-.10)/.06); e=e*e*(3-2*e)
    if z>.56: q=min(1,max(0,(r-.20)/.25)); e=q*q*(3-2*q)
    return r-.050*e*max(0,math.cos(NF*t))**1.4
def knob(z=0,scale=1.,mark=True,flip=False,m=None):
    o=rev("knob",prof,m or bake,NF*48,flute); o.scale=(scale,)*3
    o.location=(0,0,z)
    if flip: o.rotation_euler=(math.pi,0,0)
    return o
if MODE=="plate":
    rbox(1.35,1.35,0,.20,.22,bake,.05)
    rev("collar",[(.70,.18),(.80,.18)]+arc(.795,.21,.03,0,90,6)+[(.72,.24),(.70,.23)],copper)
    k=knob(.215); k.rotation_euler=(0,0,math.radians(38))
    a_=math.radians(-90+38)   # copper pointer inlaid on the dome
    ptr=rbox(.018,.15,0,.02,.016,copper,.004); ptr.location=(.24*math.cos(a_),.24*math.sin(a_),.215+.640); ptr.rotation_euler=(0,0,a_+math.pi/2)
    ptr.rotation_euler=(-.103,0,a_-math.pi/2)
    for x in (-1,1):
        for y in (-1,1):
            X,Y=x*1.02,y*1.02
            cyl(X,Y,.19,.235,.17,copper,.01); s=cyl(X,Y,.225,.33,.125,copper,.018)
            bpy.ops.mesh.primitive_cube_add(size=1,location=(X,Y,.325),rotation=(0,0,math.radians(20+47*x+31*y))); c=bpy.context.object; c.scale=(.4,.03,.07); cut(s,c)
elif MODE=="mould":
    # A = punch lift, B = part lift, ST = powder | press | part ; mould shown in half section (y<0 removed)
    Z0=.98   # parting line
    bl=rbox(1.05,1.0,.12,Z0,.06,steel,.016)
    kc=knob(Z0,1.006,flip=True); kc.hide_render=True
    half=rbox(4,2,-.5,9,.01,steel,0,(0,-2)); half.hide_render=True
    cut(bl,kc,False); cut(bl,half,False); bl.modifiers.move(2,0); bl.modifiers.move(2,0)
    bake_mesh(bl)
    ft=rbox(1.3,1.15,0,.12,.06,steel_l,.014); cut(ft,half); bake_mesh(ft)
    up=rbox(.98,.94,Z0+.30,Z0+.62,.05,steel_l,.016); up.location.z=A; pu=cyl(0,0,Z0+.002,Z0+.32,.60,copper,.012,256); pu.location.z+=A
    rm=cyl(0,0,Z0+.6,Z0+6,.34,steel,.0,192); rm.location.z+=A; smooth(rm)
    if ST=="part": knob(Z0+B,1.,flip=True)
    else:
        lvl=B   # powder heap height above the parting line at the centre
        # cavity-shaped body with a mounded top
        pr=[(max(0.,r*1.012),-z*1.012) for r,z in prof[1:]][::-1]      # axis(dome) -> rim
        R0=pr[-1][0]; top=[(R0*(1-i/24)*.985,lvl*(1-(1-i/24)**2)+.002) for i in range(1,25)]
        po=rev("pow",pr+top,powder,360,lambda t,r,z: flute(t,r,-z) if z<0 else r); po.location.z=Z0; cut(po,half)
        random.seed(3); ico=[]
        for j in range(3):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(0,0,-9)); g=bpy.context.object; add(g,[powder,grain,grain][j]); ico.append(g.data)
        def rad(z):   # cavity radius at depth z<0
            zz=-z; c=[(r,h_) for r,h_ in prof[2:]]; return max([r for r,h_ in c if h_>=zz] or [0])
        for i in range(45000):
            if i%2:   # cut face
                z=random.uniform(-.65,lvl); r=rad(z)-(.05 if z<-.1 else 0) if z<0 else R0*math.sqrt(max(0,1-z/max(lvl,1e-3)))
                if r<.03: continue
                x=random.uniform(-r,r)*.99; y=random.uniform(-.006,.008)
            else:     # mound
                rr=R0*.97*math.sqrt(random.random()); t=random.uniform(0,math.pi); x,y=rr*math.cos(t),rr*math.sin(t); z=lvl*(1-(rr/R0)**2)
            s=random.choice([.003,.004,.0055,.007]); o=bpy.data.objects.new("g",random.choice(ico)); o.scale=(s,s*random.uniform(.6,1),s*random.uniform(.6,1)); o.rotation_euler=[random.uniform(0,6) for _ in range(3)]; o.location=(x,y,Z0+z); sc.collection.objects.link(o)
else:   # heat: A = coil heat 0..1, knob above it on a slim steel ring
    glow=mat("glow",hexc("#A4643C"),1.,.35); pg=glow.node_tree.nodes["Principled BSDF"]
    pg.inputs["Emission Color"].default_value=(1.,.10,.012,1); pg.inputs["Emission Strength"].default_value=2.2*A**1.5
    rev("dish",[(0,.03),(1.18,.03),(1.22,.05),(1.22,.16)]+arc(1.25,.16,.03,180,0,8)+[(1.28,0)],steel_l)
    cu=bpy.data.curves.new("coil","CURVE"); cu.dimensions='3D'; cu.bevel_depth=.042; cu.bevel_resolution=8; sp=cu.splines.new('POLY'); n=900; sp.points.add(n-1)
    for i in range(n):
        t=2*math.pi*5.5*i/(n-1); r=.16+.90*i/(n-1); sp.points[i].co=(r*math.cos(t),r*math.sin(t),.115,1)
    co_=bpy.data.objects.new("coil",cu); sc.collection.objects.link(co_); add(co_,glow)
    for q in sp.points: pass
    sp.use_smooth=True
    bpy.ops.mesh.primitive_torus_add(major_radius=.56,minor_radius=.022,major_segments=160,minor_segments=20,location=(0,0,.26)); add(bpy.context.object,steel_l); bpy.ops.object.shade_smooth()
    for j in range(3):
        t=math.radians(30+120*j)
        c2=bpy.data.curves.new("leg","CURVE"); c2.dimensions='3D'; c2.bevel_depth=.02; c2.bevel_resolution=6; c2.use_fill_caps=True; s2=c2.splines.new('POLY'); s2.points.add(1)
        for q,(r,z) in zip(s2.points,((.56,.26),(1.24,.19))): q.co=(r*math.cos(t),r*math.sin(t),z,1)
        o=bpy.data.objects.new("leg",c2); sc.collection.objects.link(o); add(o,steel_l)
    k=knob(.283); k.rotation_euler=(0,0,.3)
