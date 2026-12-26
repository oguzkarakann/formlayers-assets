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

# original abstract light study: a plain concrete block with a domed void, cut in section, one round opening on top
# args: HR solar hour (sun path computed for latitude 41.9 N, declination 23 deg) ; the removed front half still blocks the sun, but is not drawn
HR=float(argv[4]) if len(argv)>4 else 11.
R=1.; RO=.21; TOP=2.17; BW=1.30; BB=-.24; ZF=.60; DB=1.28
# void profile: floor centre -> wall -> dome -> oculus rim -> top
a1=math.degrees(math.acos(RO/R)); prof=[(0,0)]+[(r,0) for r in (.25,.5,.75)]+[(R,0)]+[(R,z) for z in (.2,.4,.6,.8)]+arc(0,R,R,0,a1,72)
zt=prof[-1][1]; prof+=[(RO,zt+(TOP-zt)*i/3) for i in (1,2,3)]
def half(sg,name,m,bev_):
    N=192; V=[];Fc=[]; n=len(prof)
    for i in range(N+1):
        t=math.pi*i/N
        for r,z in prof: V.append((r*math.cos(t),sg*r*math.sin(t),z))
    for i in range(N):
        for k in range(n-1): Fc.append((i*n+k,i*n+k+1,(i+1)*n+k+1,(i+1)*n+k))
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new(v) for v in V]
    for f in Fc: 
        try: bm.faces.new([vs[k] for k in f])
        except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.verts.ensure_lookup_table()
    def near(p): return min(bm.verts,key=lambda v:(v.co-Vector(p)).length_squared)
    c={k:bm.verts.new(p) for k,p in dict(lb=(-BW,0,BB),rb=(BW,0,BB),lt=(-BW,0,TOP),rt=(BW,0,TOP),LB=(-BW,sg*DB,BB),RB=(BW,sg*DB,BB),LT=(-BW,sg*DB,TOP),RT=(BW,sg*DB,TOP)).items()}
    def fill(ring):
        ed=[bm.edges.get((a,b)) or bm.edges.new((a,b)) for a,b in zip(ring,ring[1:]+ring[:1])]; r=bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed); return [g for g in r["geom"] if isinstance(g,bmesh.types.BMFace)]
    right=[near((r,0,z)) for r,z in prof[1:]]; left=[near((-r,0,z)) for r,z in prof[1:]]
    ff=fill([c['lb'],c['rb'],c['rt']]+right[::-1]+[near((0,0,0))]+left+[c['lt']])
    for f in ff: f.material_index=1
    rim=[near((RO*math.cos(math.pi*i/N),sg*RO*math.sin(math.pi*i/N),TOP)) for i in range(N+1)]
    fill([c['rt'],c['RT'],c['LT'],c['lt']]+rim[::-1])
    for q in (('lb','LB','LT','lt'),('rb','RB','RT','rt'),('LB','RB','RT','LT'),('lb','rb','RB','LB')): bm.faces.new([c[k] for k in q])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print("open",sum(1 for e in bm.edges if not e.is_manifold)); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); add(o,sectm); o.location.z=ZF
    if bev_: md=o.modifiers.new("b","BEVEL"); md.width=.010; md.segments=3; md.limit_method='ANGLE'; md.angle_limit=math.radians(50)
    return smooth(o,ang=30)
def conc(name,c1,c2,bs,agg=False):
    m=mat(name,hexc(c1),0.,.82); nt=m.node_tree; p=nt.nodes["Principled BSDF"]; tc=nt.nodes.new("ShaderNodeTexCoord"); L_=nt.links.new
    n1=nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=3.2; n1.inputs["Detail"].default_value=9; n1.inputs["Roughness"].default_value=.62
    n2=nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=95; n2.inputs["Detail"].default_value=6
    vo=nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=26
    for t in (n1,n2,vo): L_(tc.outputs["Object"],t.inputs["Vector"])
    cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position=.32; cr.color_ramp.elements[1].position=.70; cr.color_ramp.elements[0].color=hexc(c2); cr.color_ramp.elements[1].color=hexc(c1); L_(n1.outputs[0],cr.inputs[0])
    col=cr.outputs[0]
    po=nt.nodes.new("ShaderNodeMapRange"); po.inputs[1].default_value=.055; po.inputs[2].default_value=.085; L_(vo.outputs["Distance"],po.inputs[0])   # small air pores
    if agg:
        v2=nt.nodes.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value=15; L_(tc.outputs["Object"],v2.inputs["Vector"]); g=nt.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value=.26; g.inputs[2].default_value=.30; g.inputs[3].default_value=.5; g.inputs[4].default_value=0; L_(v2.outputs["Distance"],g.inputs[0])
        bw=nt.nodes.new("ShaderNodeRGBToBW"); L_(v2.outputs["Color"],bw.inputs[0]); c3=nt.nodes.new("ShaderNodeValToRGB"); c3.color_ramp.elements[0].color=hexc("#8F7A66"); c3.color_ramp.elements[1].color=hexc("#EDE3D3"); L_(bw.outputs[0],c3.inputs[0])
        mx=nt.nodes.new("ShaderNodeMixRGB"); L_(g.outputs[0],mx.inputs[0]); L_(col,mx.inputs[1]); L_(c3.outputs[0],mx.inputs[2]); col=mx.outputs[0]
    L_(col,p.inputs["Base Color"])
    b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=bs; b.inputs["Distance"].default_value=.006; L_(n2.outputs[0],b.inputs["Height"])
    b2=nt.nodes.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=.5; b2.inputs["Distance"].default_value=.006; L_(po.outputs[0],b2.inputs["Height"]); L_(b.outputs[0],b2.inputs["Normal"]); L_(b2.outputs[0],p.inputs["Normal"]); return m
cm=conc("conc","#E4D8C6","#CFC0AB",.22); sectm=conc("sect","#CDBDA7","#BBA992",.25,True)
blk=half(1,"cutf",cm,True)
_d=bpy.context.evaluated_depsgraph_get(); _m=bpy.data.meshes.new_from_object(blk.evaluated_get(_d)); blk.modifiers.clear(); blk.data=_m
inn=blk.copy(); inn.data=_m.copy(); inn.name="inner"; sc.collection.objects.link(inn)
def keep(o,fn):
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if not fn(f)],context='FACES'); b.to_mesh(o.data); b.free()
isin=lambda f:(lambda c:math.hypot(c.x,c.y)<R+.002 and -.002<c.z<TOP-.02 and c.y>.0101)(f.calc_center_median())
keep(blk,lambda f:not isin(f)); keep(inn,isin)
gh=half(-1,"ghost",cm,False)
for a in ("visible_camera","visible_diffuse","visible_glossy","visible_transmission","visible_volume_scatter"): setattr(gh,a,False)
# copper ring lining the opening, and one inlaid line on the floor
ring=rev("ring",[(RO-.014,-.012),(RO-.014,.008),(RO-.010,.012),(RO+.036,.012),(RO+.040,.008),(RO+.040,-.012)],copper,384,None,True); ring.location=(0,.0,ZF+TOP+.0)
liner=rev("liner",[(RO-.014,TOP-.07),(RO-.002,TOP-.07),(RO-.002,TOP-.012),(RO-.014,TOP-.012)],copper,384,None,True); liner.location=(0,0,ZF)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.495,ZF+.0005)); ln=bpy.context.object; ln.scale=(.012,.985,.003); bpy.ops.object.transform_apply(scale=True); add(ln,copper)
# plinth
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.6,(ZF+BB)/2)); pl=bpy.context.object; pl.scale=(3.3,2.2,ZF+BB-.001); bpy.ops.object.transform_apply(scale=True); add(pl,mat("pl",hexc("#5A473A"),0.,.5,0.,("noise",80,.06))); smooth(pl,.02,4)
