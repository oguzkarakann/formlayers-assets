import bmesh
WM=argv[4] if len(argv)>4 else "studio"
ROT=float(argv[5]) if len(argv)>5 else 0.0
alu_p = mat("alup", hexc("#C9C6C1"), 1., .12, .5)
cop_p = mat("copp", hexc("#A4643C"), 1., .1, 0.)
stone = mat("stone", hexc("#E8DCCB"), 0., .8, 0., ("stone",14,.4))
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=600); add(bpy.context.object, stone)
def lathe(name,pts,m,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=256; sm.render_steps=256; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
    return o
def arc(cx,cz,r,a0,a1,n=14):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
# aluminium body: foot chamfer, straight wall, small fillet to shoulder
R=0.72
body=[(0,0),(R-0.04,0),(R,0.04),(R,0.86)]+arc(R-0.06,0.86,0.06,0,90,8)[1:]+[(0.62,0.92),(0.62,0.95),(0,0.95)]
lathe("body",body,alu_p)
# copper dome
dome=[(0,0.95),(0.62,0.95)]+arc(0,0.95,0.62,0,90,48)[1:]
lathe("dome",dome,cop_p)
# aluminium knob on top
knob=[(0,1.56),(0.09,1.56),(0.11,1.58),(0.11,1.70)]+arc(0.08,1.70,0.03,0,90,6)[1:]+[(0,1.73)]
lathe("knob",knob,alu_p)
# thin copper ring groove on body
bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.012, major_segments=192, minor_segments=24, location=(0,0,0.32)); add(bpy.context.object, cop_p); bpy.ops.object.shade_smooth()
