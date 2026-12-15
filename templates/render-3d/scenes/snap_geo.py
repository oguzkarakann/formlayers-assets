import bmesh
DZ=float(argv[4]) if len(argv)>4 else 0.0
TH=float(argv[5]) if len(argv)>5 else 0.0
base_m = mat("base", hexc("#5A3E2B"), 0., .45)
lid_m = mat("lid", hexc("#A4643C"), 0., .38)
stone = mat("stone", hexc("#F6F1E9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.015,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
bpy.ops.mesh.primitive_plane_add(size=40); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def box(loc,dim,m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.scale=dim; bev(add(o,m)); return o
# base block as one extruded profile with recess on +x face
prof=[(-1,0),(1,0),(1,0.15),(0.88,0.15),(0.88,0.40),(1,0.40),(1,0.8),(-1,0.8)]
me=bpy.data.meshes.new("base"); bm=bmesh.new()
f0=[bm.verts.new((x,-0.7,z)) for x,z in prof]; f1=[bm.verts.new((x,0.7,z)) for x,z in prof]
bm.faces.new(f0); bm.faces.new(f1[::-1])
n=len(prof)
for k in range(n): bm.faces.new((f0[k],f0[(k+1)%n],f1[(k+1)%n],f1[k]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
bo=bpy.data.objects.new("base",me); sc.collection.objects.link(bo); add(bo,base_m); bev(bo,0.02,4)
# lid group
piv=bpy.data.objects.new("lid",None); sc.collection.objects.link(piv); piv.location=(0,0,0.8+DZ)
l=box((0,0,0.06),(2.0,1.4,0.12),lid_m); l.parent=piv; l.location=(0,0,0.06)
# hook: pivot at root (x=1.04, z=0)
hp=bpy.data.objects.new("hookpiv",None); sc.collection.objects.link(hp); hp.parent=piv; hp.location=(1.045,0,0.0)
hp.rotation_euler=(0,math.radians(TH),0)
beam=box((0,0,-0.33),(0.09,0.5,0.70),lid_m); beam.parent=hp; beam.location=(0,0,-0.33)
# barb wedge pointing -x at bottom
me=bpy.data.meshes.new("barb"); bm=bmesh.new()
pts=[(-0.045,-0.66),(-0.045,-0.48),(-0.16,-0.60),(-0.16,-0.66)]  # x,z relative to hp ; sloped lower? flip: ramp on bottom
pts=[(-0.045,-0.68),(-0.045,-0.46),(-0.16,-0.50),(-0.16,-0.52)]
vs=[]
for yy in (-0.25,0.25): vs.append([bm.verts.new((x,yy,z)) for x,z in pts])
bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
for k in range(4):
    a_,b_=k,(k+1)%4; bm.faces.new((vs[0][a_],vs[0][b_],vs[1][b_],vs[1][a_]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
o=bpy.data.objects.new("barb",me); sc.collection.objects.link(o); add(o,lid_m); o.parent=hp; bev(o,0.01,3)
