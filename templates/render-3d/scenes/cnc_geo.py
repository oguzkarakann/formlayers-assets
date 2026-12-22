# args: PROG (0..1 along the tool path), RC (path corner radius), TOOLMODE (path|up|corner|none), SECTION 0/1
PROG=float(argv[4]) if len(argv)>4 else 1.0
RC=float(argv[5]) if len(argv)>5 else 0.0
TM=argv[6] if len(argv)>6 else "path"
SEC=int(argv[7]) if len(argv)>7 else 0
import numpy as np
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import substring
copper = mat("copper", hexc("#A4643C"), 1., .25, 0.)
steel = mat("steel", hexc("#B9B6B2"), 1., .2, 0.)
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def brushed(name,col,rough,scale,strength):
    m=mat(name,hexc(col),1.,rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale
    t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=6
    b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=strength; b.inputs["Distance"].default_value=.01
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
alu=brushed("alu","#D2CFCA",.34,(2.5,160,160),.16)
wall=brushed("wall","#CBC7C1",.3,(6,6,120),.12)
floor_=mat("floor",hexc("#C4BFB8"),1.,.36,0.,("rings",45,.05))
for n_ in floor_.node_tree.nodes:
    if n_.type=="TEX_WAVE": n_.inputs["Distortion"].default_value=.4; n_.inputs["Detail"].default_value=1
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=.012,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40); return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
R=.17; BX,BY,BH=1.0,1.3,.85; DEP=.5; PX,PY=.62,.92   # pocket half sizes
def rrect(hx,hy,r):
    p=sbox(-hx,-hy,hx,hy)
    return p.buffer(-r).buffer(r,quad_segs=24) if r>0 else p
# concentric passes from the centre out, last one is the wall contour
pts=[(0,-.30),(0,.30)]
for g in (.47,.235,0.):
    hx,hy=PX-R-g,PY-R-g
    ring=rrect(max(hx,.02),hy,RC if g==0. else 0)
    c=list(ring.exterior.coords)[:-1]
    i=min(range(len(c)),key=lambda q:(c[q][0]+hx)**2+(c[q][1]-hy)**2 ); c=c[i:]+c[:i]; pts+=c+[c[0]]
path=LineString(pts); prog=substring(path,0,max(PROG,.001),normalized=True)
cut=prog.buffer(R,quad_segs=48)
if PROG>=1: cut=Polygon(cut.exterior)
cut=cut.simplify(.0004)
def prism(name,poly,z0,z1,mats):
    bmv=[]; me=bpy.data.meshes.new(name); bm=bmesh.new()
    loops=[list(poly.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in poly.interiors]
    lo=[];hi=[]
    for L in loops:
        a=[bm.verts.new((x,y,z0)) for x,y in L]; b=[bm.verts.new((x,y,z1)) for x,y in L]; lo.append(a);hi.append(b)
        for k in range(len(a)): f=bm.faces.new((a[k],a[(k+1)%len(a)],b[(k+1)%len(a)],b[k])); f.material_index=0
    for g,ix in ((lo,1),(hi,1)):
        ed=[bm.edges.get((l[k],l[(k+1)%len(l)])) for l in g for k in range(len(l))]
        r=bmesh.ops.triangle_fill(bm,use_beauty=True,edges=ed)
        for f in r["geom"]:
            if isinstance(f,bmesh.types.BMFace): f.material_index=ix
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    for m in mats: add(o,m)
    return o
import bmesh
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,BH/2)); blk=bpy.context.object; blk.scale=(2*BX,2*BY,BH); bpy.ops.object.transform_apply(scale=True,location=True); add(blk,alu)
cutter=prism("cut",cut,BH-DEP,BH+.3,[wall,floor_]); cutter.hide_render=True
def boolean(o,c):
    m=o.modifiers.new("x","BOOLEAN"); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'
    try: m.material_mode='TRANSFER'
    except Exception as e: print(e)
boolean(blk,cutter)
if SEC:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-2,0)); s_=bpy.context.object; s_.scale=(6,3.96,6); add(s_,alu); s_.hide_render=True; bpy.context.view_layer.update(); boolean(blk,s_)
bev(blk,.009,3)
bpy.context.view_layer.objects.active=blk; bpy.ops.object.select_all(action='DESELECT'); blk.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
# 4-flute end mill, helical
def endmill(loc):
    nt_=4; na=240; nz=120; hf=.95; Rr=R*.995; V=[];F=[]
    prof=[]
    for a in range(na):
        u=(a/na*nt_)%1
        if u<.10: r=1.0
        elif u<.62: t=(u-.10)/.52; r=1-.42*math.sin(min(1,t*1.15)*math.pi/2)**1.0
        else: t=(u-.62)/.38; r=.58+.42*t**1.6
        prof.append(r*Rr)
    for j in range(nz+1):
        z=hf*j/nz; tw=z*math.tan(math.radians(33))/R; fade=max(0,(z-.82*hf)/(.18*hf)); fade=fade*fade*(3-2*fade)
        for a in range(na):
            an=2*math.pi*a/na+tw; r=prof[a]*(1-fade)+Rr*fade; V.append((r*math.cos(an),r*math.sin(an),z))
    for j in range(nz):
        for a in range(na): b=(a+1)%na; F.append((j*na+a,j*na+b,(j+1)*na+b,(j+1)*na+a))
    V.append((0,0,.012)); c=len(V)-1
    for a in range(na): F.append((c,(a+1)%na,a))
    me=bpy.data.meshes.new("mill"); me.from_pydata(V,[],F); me.update(); o=bpy.data.objects.new("mill",me); sc.collection.objects.link(o); add(o,copper); o.location=loc
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    o.rotation_euler.z=PROG*9
    bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=Rr,depth=SHK,location=(loc[0],loc[1],loc[2]+hf+SHK/2-.001)); q=add(bpy.context.object,steel); bev(q,.02,4); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
SHK=.35 if shot in("top","corner") else 1.6
ex,ey=prog.coords[-1]
if TM=="path": endmill((ex,ey,BH-DEP+.004))
elif TM=="up": endmill((.12,.05,BH+.16))
elif TM=="corner": endmill((PX-R-.002-RC*.2929,PY-R-.002-RC*.2929,BH-DEP+.004))
elif TM=="beside": endmill((PX-R-.42,PY-R-.06,BH-DEP+.004))
elif TM=="sec": endmill((-.42,.27,BH-DEP+.004))
elif TM=="plug":   # copper disc of the tool diameter nested in the corner, flush with the top face
    copper=mat("gauge",hexc("#B8714A"),.6,.5)
    bpy.ops.mesh.primitive_cylinder_add(vertices=192,radius=R*.99,depth=DEP,location=(PX-R-RC*.2929,PY-R-RC*.2929,BH-DEP/2-.004)); q=add(bpy.context.object,copper); bev(q,.012,4); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
