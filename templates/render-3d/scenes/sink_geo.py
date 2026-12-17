import bmesh
STAGE=int(argv[4]) if len(argv)>4 else 0
FLIP=int(argv[5]) if len(argv)>5 else 0
absm = mat("abs", hexc("#D6C2A0"), 0., .16 if FLIP else .46)
cop = mat("cop", hexc("#A4643C"), 0., .36, 0., None, .25)
stone = mat("stone", hexc("#F6F1E9"), 0., .8, 0., ("stone",14,.4))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=0.012,s=3):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40); return o
bpy.ops.mesh.primitive_plane_add(size=40); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
LX,LY,T,PH=2.6,1.8,0.1,0.55
BX,BS,BT=0.45,1.0,0.50
parts=[]
# outer box, dense for the cosmetic face dimple
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,PH/2)); box=bpy.context.object; box.scale=(LX,LY,PH)
bpy.ops.object.transform_apply(scale=True)
me=box.data; bm=bmesh.new(); bm.from_mesh(me)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=90, use_grid_fill=True)
D=[0.045,0.03,0.015,0.0][STAGE]
for v in bm.verts:
    if v.co.z<1e-4:
        r2=(v.co.x-BX)**2+v.co.y**2
        v.co.z+=D*math.exp(-r2/(2*0.28**2))
bm.to_mesh(me); bm.free()
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,T+PH)); cut=bpy.context.object; cut.scale=(LX-2*T,LY-2*T,2*PH)
b=box.modifiers.new("cut","BOOLEAN"); b.object=cut; b.operation='DIFFERENCE'
bpy.context.view_layer.objects.active=box; bpy.ops.object.modifier_apply(modifier="cut"); bpy.data.objects.remove(cut)
box.data.materials.clear(); add(box,absm); bev(box,0.016,4); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30)); parts.append(box)
# thick section (copper = the problem area)
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX,0,(T-0.01+BT)/2)); blk=bpy.context.object; blk.scale=(BS,BS,BT-(T-0.01))
bpy.ops.object.transform_apply(scale=True)
PD=[0,0.14,0.28,BT-T-0.002][STAGE]
if PD>0:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BX,0,BT-PD+0.5)); pc=bpy.context.object; pc.scale=(BS-2*T,BS-2*T,1.0)
    b=blk.modifiers.new("p","BOOLEAN"); b.object=pc; b.operation='DIFFERENCE'
    bpy.context.view_layer.objects.active=blk; bpy.ops.object.modifier_apply(modifier="p"); bpy.data.objects.remove(pc)
blk.data.materials.clear(); add(blk,cop); bev(blk,0.012,3); parts.append(blk)
# corner bosses + a side wall rib for context
IX,IY=LX/2-T,LY/2-T
for sx,sy in ((-1,-1),(-1,1)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.11, depth=BT-T+0.01, location=(sx*(IX-0.17),sy*(IY-0.17),(T-0.01+BT)/2))
    o=bpy.context.object; add(o,absm); bev(o,0.01,3); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); parts.append(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.05, depth=0.4, location=(sx*(IX-0.17),sy*(IY-0.17),BT)); h=bpy.context.object; h.hide_render=True
    bb=o.modifiers.new("h","BOOLEAN"); bb.object=h; bb.operation='DIFFERENCE'; o.modifiers.move(1,0); parts.append(h)
if FLIP:
    piv=bpy.data.objects.new("piv",None); sc.collection.objects.link(piv)
    for o in parts: o.parent=piv
    piv.rotation_euler=(math.pi,0,0); piv.location=(0,0,PH)
    for i,y in enumerate((1.6,2.2,2.8,3.4,4.0,4.6,5.2)):
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0.45,y,2.6)); o=bpy.context.object; o.scale=(7,0.22,1)
        m=bpy.data.materials.new("strip"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value=(1,.97,.92,1); p.inputs["Emission Strength"].default_value=14; p.inputs["Base Color"].default_value=(0,0,0,1)
        o.data.materials.append(m); o.visible_camera=False
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0.45,3.4,2.75)); o=bpy.context.object; o.scale=(9,6,1)
    m=bpy.data.materials.new("dark"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=hexc("#2E211A"); p.inputs["Roughness"].default_value=1
    o.data.materials.append(m); o.visible_camera=False
    l=bpy.data.lights.new("rake",'AREA'); l.size=1.5; l.energy=250; lo=bpy.data.objects.new("rake",l); lo.location=(4.5,0,0.9); sc.collection.objects.link(lo)
    d=Vector((BX,0,PH))-lo.location; lo.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
