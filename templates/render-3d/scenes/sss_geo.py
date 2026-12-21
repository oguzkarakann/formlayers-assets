SW=float(argv[4]) if len(argv)>4 else 0.0
SR=float(argv[5]) if len(argv)>5 else 0.1
copper = mat("copper", hexc("#A4643C"), 1., .3, 0.)
stone = mat("stone", hexc("#F2EADD"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
wax = mat("wax", hexc("#E9D6B8"), 0., .38, 0., ("noise",90,.03))
p=wax.node_tree.nodes["Principled BSDF"]
p.inputs["Subsurface Weight"].default_value=SW
p.inputs["Subsurface Radius"].default_value=(1.0,0.7,0.5)
p.inputs["Subsurface Scale"].default_value=SR
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=3):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=0.8, depth=0.07, location=(0,0,0.035)); d=add(bpy.context.object,copper)
bev(d,0.015,4); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.07+0.3)); b=bpy.context.object; b.scale=(0.78,0.62,0.6)
bpy.ops.object.transform_apply(scale=True); add(b,wax); bev(b,0.07,8); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
# tapered fin: thick at root, razor-thin at the top edge
import bmesh
me=bpy.data.meshes.new("fin"); bm=bmesh.new()
z0,z1=0.62,1.32; hw=0.36; t0,t1=0.07,0.006
vs=[bm.verts.new(v) for v in [(-hw,-t0,z0),(hw,-t0,z0),(hw,t0,z0),(-hw,t0,z0),(-hw*0.86,-t1,z1),(hw*0.86,-t1,z1),(hw*0.86,t1,z1),(-hw*0.86,t1,z1)]]
for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]: bm.faces.new([vs[i] for i in f])
bm.to_mesh(me); bm.free()
fin=bpy.data.objects.new("fin",me); sc.collection.objects.link(fin); add(fin,wax); fin.rotation_euler.z=math.radians(40)
md=fin.modifiers.new("s","SUBSURF"); md.levels=2; md.render_levels=3
bev(fin,0.004,2); fin.modifiers.move(1,0)
for pp in me.polygons: pp.use_smooth=True
u=b.modifiers.new('u','BOOLEAN'); u.object=fin; u.operation='UNION'; u.solver='EXACT'; fin.hide_render=True
