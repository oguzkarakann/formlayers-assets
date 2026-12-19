TZ=float(argv[4]) if len(argv)>4 else 0.0
SX=float(argv[5]) if len(argv)>5 else 0.0
PZ=float(argv[6]) if len(argv)>6 else 0.0
mould = mat("mould", hexc("#4A3324"), 0., .42, 0., ("noise",40,.05))
mould2 = mat("mould2", hexc("#3A281C"), 0., .45, 0., ("noise",40,.05))
part_m = mat("part", hexc("#A4643C"), 0., .3, 0., None, .35)
steel = mat("steel", hexc("#C9C6C1"), 1., .28, .0)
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
def cyl_x(x0,x1,z,r,m=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=x1-x0, location=((x0+x1)/2,0,z), rotation=(0,math.radians(90),0)); o=bpy.context.object
    if m: add(o,m); bpy.ops.object.shade_smooth()
    return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
# core half: plate + core block
bev(box(-1.4,1.9,-0.9,0.9,0,0.4,mould2,"plate"),0.02,3)
bev(box(-0.52,0.52,-0.32,0.32,0.39,0.82,mould2,"core"),0.01,3)
# part: copper cap with side hole (undercut)
p=box(-0.6,0.6,-0.4,0.4,0.4,0.9,part_m,"part")
cut(p,box(-0.525,0.525,-0.325,0.325,0.3,0.825))
cut(p,cyl_x(0.4,0.8,0.62,0.11))
bev(p,0.012,3); p.location.z+=PZ
# side-action slide with core pin
sl=bev(box(0.625,1.55,-0.4,0.4,0.405,0.895,steel,"slide"),0.015,3)
pin=cyl_x(0.53,0.63,0.62,0.104,steel)
# angled heel on slide (cam face)
me=bpy.data.meshes.new("heel"); bm=bmesh.new() if 'bmesh' in dir() else None
import bmesh
bm=bmesh.new(); pts=[(1.28,0.895),(1.55,0.895),(1.55,1.08)]
vs=[[bm.verts.new((x,yy,z)) for x,z in pts] for yy in (-0.4,0.4)]
bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
for k in range(3):
    a_,b_=k,(k+1)%3; bm.faces.new((vs[0][a_],vs[0][b_],vs[1][b_],vs[1][a_]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
heel=bpy.data.objects.new("heel",me); sc.collection.objects.link(heel); add(heel,steel); bev(heel,0.01,2)
for o in (sl,pin,heel): o.location.x+=SX
# cavity half (section: back half only, y>=0)
t=box(-1.4,1.25,-0.9,0.9,0.41,1.08,mould,"top")
cut(t,box(-0.605,0.605,-0.405,0.405,0.3,0.905))
cut(t,box(0.62,2.6,-0.405,0.405,0.3,0.9))
bev(t,0.012,3); t.location.z+=TZ
