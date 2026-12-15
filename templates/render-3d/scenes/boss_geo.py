import bmesh
NG=int(argv[4]) if len(argv)>4 else 4
SZ=float(argv[5]) if len(argv)>5 else 1.0   # screw position 1=up, 0=seated
abs_ = mat("abs", hexc("#C9A882"), 0., .45)
cop = mat("cop", hexc("#A4643C"), 1., .28)
stone = mat("stone", hexc("#F6F1E9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.015,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; return o
bpy.ops.mesh.primitive_plane_add(size=40); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def box(loc,dim,m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.scale=dim; bev(add(o,m)); return o
T=0.12
box((0,0,T/2),(3.0,2.2,T),abs_)            # floor
box((0,1.1-T/2,0.55),(3.0,T,1.1),abs_)      # back wall
box((-1.5+T/2,0,0.55),(T,2.2,1.1),abs_)     # side wall
def lathe(name,pts,m,loc):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=128; sm.render_steps=128; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False); return o
BX,BY=0.2,0.1; BH=0.8; RO=0.24; RI=0.11
lathe("boss",[(RI,T+0.2),(RI,BH-0.02),(RI+0.02,BH),(RO-0.03,BH),(RO-0.01,BH-0.01),(RO,BH-0.03),(RO+0.015,T)],abs_,(BX,BY,0))
for i in range(NG):
    ang=2*math.pi*i/max(NG,1)+math.pi/4
    L=0.42; h=BH*0.7
    me=bpy.data.meshes.new("g"); bm=bmesh.new()
    p=[(RO-0.02,0,T),(RO+L,0,T),(RO-0.02,0,T+h)]
    vs=[]
    for yy in (-0.03,0.03):
        vs.append([bm.verts.new((x,yy,z)) for x,_,z in p])
    bm.faces.new(vs[0][::-1]); bm.faces.new(vs[1])
    for k in range(3):
        a_,b_=k,(k+1)%3; bm.faces.new((vs[0][a_],vs[0][b_],vs[1][b_],vs[1][a_]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new("g",me); sc.collection.objects.link(o); add(o,abs_); o.location=(BX,BY,0); o.rotation_euler=(0,0,ang); bev(o,0.008,2)
# copper screw
z0=BH+0.02+SZ*0.9
lathe("shank",[(0,z0-0.55),(0.085,z0-0.52),(0.085,z0)],cop,(BX,BY,0))
lathe("head",[(0,z0),(0.17,z0),(0.18,z0+0.02),(0.18,z0+0.10),(0.16,z0+0.13),(0,z0+0.13)],cop,(BX,BY,0))
# thread hint: rings
for k in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.086, minor_radius=0.012, location=(BX,BY,z0-0.06-k*0.052)); add(bpy.context.object,cop)
