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

# original bracket: a flange that is narrower than its plate, with a relief slot at each end of the bend
# flat pattern -> sliced across the bend zone -> rolled up; grain follows the flat pattern
from shapely.geometry import box as sbox, Point
T=.11; RI=.13; FY=.62; SW=.135; SD=.20; HF=1.15; LP=2.6; WY=1.65     # sheet, inside radius, flange half width, slot width, slot depth past the bend, flange height, plate
BA=math.pi/2*(RI+.44*T); EX=RI+T                       # ears end flush with the flange's outer face
C=0.
rr=lambda p,r: p.buffer(-r).buffer(r,quad_segs=16)
plate=rr(sbox(-EX,-WY,LP,WY),.14)
def slot(y0,y1):
    r=(y1-y0)/2; return sbox(-9,y0,SD-r,y1).union(Point(SD-r,(y0+y1)/2).buffer(r,quad_segs=24))
fl=rr(sbox(-BA-HF,-FY,1.,FY),.16)
P=plate.difference(sbox(-9,-FY,0,FY)).union(fl.intersection(sbox(-9,-FY,.3,FY)))
P=P.difference(slot(FY,FY+SW)).difference(slot(-FY-SW,-FY))
SCR=[(.62,-1.12),(.62,1.12)]
for x,y in SCR: P=P.difference(Point(x,y).buffer(.10,quad_segs=32))
P=P.difference(Point(1.15,0).buffer(.30,quad_segs=48)).difference(Point(-BA-.66,0).buffer(.17,quad_segs=48))
from shapely.geometry.polygon import orient
P=orient(P)
me=bpy.data.meshes.new("br"); bm=bmesh.new(); loops=[list(P.exterior.coords)[:-1]]+[list(q.coords)[:-1] for q in P.interiors]; lay=[]
for w_ in (0,-T): lay.append([[bm.verts.new((x,y,w_)) for x,y in lp] for lp in loops])
for j,lp in enumerate(loops):
    for k in range(len(lp)): k2=(k+1)%len(lp); f=bm.faces.new((lay[0][j][k],lay[0][j][k2],lay[1][j][k2],lay[1][j][k])); f.material_index=1
for g in lay:
    ed=[bm.edges.get((l[k],l[(k+1)%len(l)])) for l in g for k in range(len(l))]; bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed)
NB=36
for i in range(NB+1): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(-BA*i/NB,0,0),plane_no=(1,0,0),dist=1e-6)
bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=bm.verts,edges=[e for e in bm.edges if not (-BA-1e-4<(e.verts[0].co.x+e.verts[1].co.x)/2<1e-4)],delimit={'MATERIAL'})
at=bm.verts.layers.float_vector.new("flat")
for v in bm.verts:
    u,y,w_=v.co; v[at]=(u,y,w_)
    if u<0 and abs(y)<FY+SW*.5:      # flange side only
        d=-u; r=RI-w_
        if d<=BA: a=d/BA*math.pi/2; v.co=(-r*math.sin(a),y,RI-r*math.cos(a))
        else: v.co=(-r,y,RI+(d-BA))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); print("open",sum(1 for e in bm.edges if not e.is_manifold)); bm.to_mesh(me); bm.free()
def brushed(name,col,rough,scale,st,attr):
    m=mat(name,hexc(col),1.,rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]; a=nt.nodes.new("ShaderNodeAttribute"); a.attribute_name="flat"; mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale
    t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=6; b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=st; b.inputs["Distance"].default_value=.01
    nt.links.new(a.outputs["Vector"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
alu=brushed("alu","#D4D0CA",.34,(150,2.2,40),.15,1); edge=brushed("edge","#C9C4BD",.40,(60,60,60),.07,1)
o=bpy.data.objects.new("br",me); sc.collection.objects.link(o); add(o,alu); add(o,edge); ZP=.30; o.location=(0,0,ZP+T); 
md=o.modifiers.new("b","BEVEL"); md.width=.011; md.segments=3; md.limit_method='ANGLE'; md.angle_limit=math.radians(50); smooth(o,ang=32)
# concrete-coloured mounting block under the plate, copper socket screws
blk=mat("blk",hexc("#CDBEA9"),0.,.75,0.,("stone",22,.35))
bpy.ops.mesh.primitive_cube_add(size=1,location=(1.62,0,ZP/2-.001)); bb=bpy.context.object; bb.scale=(2.7,2.9,ZP-.002); bpy.ops.object.transform_apply(scale=True); add(bb,blk); smooth(bb,.03,4)
for n_,(x,y) in enumerate(SCR):
    z=ZP+T; ws=rev("w",[(.09,.001),(.215,.001),(.222,.008),(.222,.028),(.215,.035),(.09,.035)],alu if 0 else mat("ws",hexc("#B9B3AA"),1.,.3),256); ws.location=(x,y,z)
    hd=rev("h",[(0,.036),(.150,.036),(.156,.044)]+[(.156,.044+.10*i/6) for i in range(1,7)]+arc(.138,.150,.018,0,90,8)+[(.092,.168),(.086,.162),(0,.162)],copper,960,lambda t,r,zz:r-(.005*(.5+.5*math.cos(44*t)) if r>.1555 else 0)); hd.location=(x,y,z)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.080,depth=.2,location=(x,y,z+.165),rotation=(0,0,.35+n_)); cut(hd,bpy.context.object); bake_mesh(hd,.004,28)
