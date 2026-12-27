# Countersink vs counterbore. args: DROP (0 = screws lifted, 1 = seated), SEC (1 = half-section)
DROP=float(argv[4]) if len(argv)>4 else 1.0
SEC=int(argv[5]) if len(argv)>5 else 0
import bmesh
copper = mat("copper", hexc("#A4643C"), 1., .28, 0.)
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def brushed(name,col,rough,scale,strength):
    m=mat(name,hexc(col),1.,rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale
    t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=6
    b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=strength; b.inputs["Distance"].default_value=.01
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
alu=brushed("alu","#D2CFCA",.32,(2.5,160,160),.16)
cutm=mat("cutface",hexc("#BDB9B3"),1.,.45)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=.012,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40); return o
def smooth(o,a=32):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a))
def lathe(name,pts,loc,m,steps=192):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    s=o.modifiers.new("lathe","SCREW"); s.angle=math.radians(360); s.steps=steps; s.render_steps=steps; s.axis='Z'; s.use_merge_vertices=True; s.use_normal_calculate=True
    smooth(o); return o
def boolean(o,c,op='DIFFERENCE'):
    m=o.modifiers.new("x","BOOLEAN"); m.object=c; m.operation=op; m.solver='EXACT'
    try: m.material_mode='TRANSFER'
    except Exception: pass
    return m
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,12,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
T=.5; RT=.11; XL,XR=-.62,.62
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,T/2)); pl=bpy.context.object; pl.scale=(2.6,1.5,T); bpy.ops.object.transform_apply(scale=True,location=True); add(pl,alu); add(pl,cutm)
# cutters (revolved): countersink cone 90 deg + clearance hole; counterbore step + clearance hole
RC=.23; DC=RC-RT
def cyl(r1,r2,z0,z1,x):
    bpy.ops.mesh.primitive_cone_add(vertices=192,radius1=r1,radius2=r2,depth=z1-z0,location=(x,0,(z0+z1)/2)); o=bpy.context.object; o.hide_render=True; return o
RB=.2; DB=.21
for c in (cyl(RT,RT,-.3,T+.3,XL),cyl(RT,RC+.2,T-DC,T+.2,XL),cyl(RT,RT,-.3,T+.3,XR),cyl(RB,RB,T-DB,T+.3,XR)): boolean(pl,c)
bev(pl,.008,3); smooth(pl,30)
z=(1-DROP)*1.05
# flat-head screw: 90 deg cone head, hex socket, shank with fine thread rings
RS=.104; L=.85
thr=[]
for i in range(60):
    zz=T-DC-.02-i*.013; thr+=[(RS-.012 if i%2 else RS,zz)]
fh=lathe("fh",[(0,T-.002),(RC-.006,T-.002),(RC-.004,T-.008),(RS+.002,T-DC-.004)]+thr+[(RS-.03,T-L),(0,T-L)],(XL,0,z),copper)
cap=lathe("cap",[(0,T-.012),(.175,T-.012),(.18,T-.02),(.18,T-DB+.012),(.176,T-DB+.002),(RS,T-DB)]+[(r,zz-DB+DC) for r,zz in thr]+[(RS-.03,T-L),(0,T-L)],(XR,0,z),copper)
for o,x in ((fh,XL),(cap,XR)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.075,depth=.2,location=(x,0,T+z)); hx=bpy.context.object; hx.hide_render=True
    m=boolean(o,hx); o.modifiers.move(len(o.modifiers)-1,1) if False else None
    bev(o,.006,2)
if SEC:
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-1.5,0)); s_=bpy.context.object; s_.scale=(8,3,8); s_.hide_render=True
    for o in (pl,fh,cap): boolean(o,s_)
