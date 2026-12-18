import bmesh
EL=float(argv[4]) if len(argv)>4 else 30.0
IORV=float(argv[5]) if len(argv)>5 else 1.5
def glaze():
    m=bpy.data.materials.new("glaze"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=hexc("#1C1816"); p.inputs["Roughness"].default_value=0.05
    p.inputs["IOR"].default_value=IORV; return m
gl=glaze()
cop = mat("cop", hexc("#A4643C"), 1., .32, 0.)
stone = mat("stone", hexc("#F2EADD"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def lathe(name,pts,m,loc):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=256; sm.render_steps=256; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
    return o
RR,HT,FR=1.0,0.5,0.12
prof=[(0,0.075),(RR-0.03,0.075),(RR,0.10)]
prof+=[(RR,HT-FR)]
for i in range(1,13):
    a=math.radians(90*i/12); prof.append((RR-FR+FR*math.cos(a), HT-FR+FR*math.sin(a)))
prof+=[(0,HT)]
lathe("puck",prof,gl,(0,0,0))
foot=[(0,0.0),(RR-0.05,0.0),(RR-0.035,0.005),(RR-0.035,0.07),(RR-0.05,0.08),(0,0.08)]
lathe("foot",foot,cop,(0,0,0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, segments=128, ring_count=64, location=(0.75,1.75,0.42)); add(bpy.context.object, gl); bpy.ops.object.shade_smooth()
sc.unit_settings.scale_length=0.06
