import bmesh
FS=float(argv[4]) if len(argv)>4 else 2.8
alu = mat("alu", hexc("#C9C6C1"), 1., .28, .8, ("rings",300,.05))
cop = mat("cop", hexc("#A4643C"), 0., .36, 0., None, .25)
stone = mat("stone", hexc("#F2EADD"), 0., .78, 0., ("stone",14,.45))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,16,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def lathe(name,pts,m,loc):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=192; sm.render_steps=192; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
    return o
R=0.42
body=[(0,0.07),(R-0.02,0.07),(R,0.09),(R,0.50)]
for i in range(1,9):
    a=math.radians(90*i/8); body.append((R-0.05+0.05*math.cos(a), 0.50+0.05*math.sin(a)))
body+=[(0.02,0.555),(0,0.556)]
ring=[(0,0.0),(R+0.01,0.0),(R+0.02,0.01),(R+0.02,0.06),(R+0.01,0.072),(0,0.072)]
POS=[(-1.5+0.75*i, -1.8+1.05*i) for i in range(5)]
for i,(x,y) in enumerate(POS):
    lathe("k%d"%i,body,alu,(x,y,0)); lathe("r%d"%i,ring,cop,(x,y,0))
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y-0.2,0.553)); o=bpy.context.object; o.scale=(0.035,0.28,0.012); add(o,cop)
FOC=Vector((POS[2][0],POS[2][1],0.3))
