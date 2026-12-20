TZ=float(argv[4]) if len(argv)>4 else 0.0
PZ=float(argv[5]) if len(argv)>5 else 0.0
MODE=int(float(argv[6])) if len(argv)>6 else 0
mould = mat("mould", hexc("#4A3324"), 0., .42, 0., ("noise",40,.05))
mould2 = mat("mould2", hexc("#3A281C"), 0., .45, 0., ("noise",40,.05))
part_m = mat("part", hexc("#A4643C"), 0., .55, 0., ("noise",520,.35))
pad_m = mat("pad", hexc("#A4643C"), 0., .16, 0.)
steel = mat("steel", hexc("#C9C6C1"), 1., .22, .0)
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
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=r, depth=z1-z0, location=(x,y,(z0+z1)/2)); o=bpy.context.object
    if m: add(o,m); bpy.ops.object.shade_smooth()
    return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
PX=(-0.3,0.3)
if MODE==0:
    Z=0.5
    secs=[]
    for x0 in (-1.3,1.0): secs.append(bev(box(x0,x0+0.3,-0.9,0.9,0,Z,mould2),0.015,3))
    ep=bev(box(-0.85,0.85,-0.6,0.6,0.05+PZ,0.17+PZ,steel),0.01,3); secs.append(ep)
    plate=bev(box(-1.3,1.3,-0.9,0.9,Z,Z+0.4,mould2),0.02,3)
    core=bev(box(-0.52,0.52,-0.32,0.32,Z+0.39,Z+0.82,mould2),0.01,3)
    for x in PX:
        cut(plate,cylz(x,0,0,2,0.047)); cut(core,cylz(x,0,0,2,0.047))
    part=box(-0.6,0.6,-0.4,0.4,Z+0.4,Z+0.9,part_m); cut(part,box(-0.525,0.525,-0.325,0.325,Z+0.3,Z+0.825)); bev(part,0.012,3)
    part.location.z+=PZ
    pins=[]
    for x in PX:
        p=cylz(x,0,0.17,Z+0.825,0.045,steel); p.location.z+=PZ; pins.append(p)
        h=cylz(x,0,0.12,0.2,0.08,steel); h.location.z+=PZ; pins.append(h)
    top=box(-1.3,1.3,-0.9,0.9,Z+0.41,Z+1.15,mould); cut(top,box(-0.605,0.605,-0.405,0.405,Z+0.3,Z+0.905)); bev(top,0.012,3)
    top.location.z+=TZ
    for o in secs+[plate,core,part,top]+pins:
        cut(o,box(-4,4,-4,0.0,-2,4))
else:
    part=box(-0.6,0.6,-0.4,0.4,0,0.5,part_m); cut(part,box(-0.525,0.525,-0.325,0.325,0.075,0.7)); bev(part,0.012,3)
    for x in PX: cylz(x,0,0.072,0.0765,0.045,pad_m)
    p2=box(-0.6,0.6,-0.4,0.4,0,0.5,part_m); bev(p2,0.012,3); p2.location=(1.7,1.6,0); p2.rotation_euler.z=math.radians(18)
