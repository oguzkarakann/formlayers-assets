BV=int(argv[4]) if len(argv)>4 else 1
alu = mat("alu", hexc("#C9C6C1"), 1., .24, 0., ("stone",60,.03))
cop = mat("cop", hexc("#A4643C"), 1., .3, 0.)
stone = mat("stone", hexc("#E8DCCB"), 0., .75, 0., ("stone",14,.6))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=40); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,8,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def bevel(o,w,seg):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=seg; md.limit_method='ANGLE'; md.harden_normals=True
    bpy.context.view_layer.objects.active=o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
for x,bv in ((-0.78,0),(0.78,1)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,0,0.33)); b=bpy.context.object; b.scale=(1.05,1.05,0.66)
    bpy.ops.object.transform_apply(scale=True); add(b,alu)
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.2, depth=0.12, location=(x,0,0.72)); c=bpy.context.object; add(c,cop)
    if bv: bevel(b,0.035,3); bevel(c,0.02,3)
    else:
        bpy.context.view_layer.objects.active=c; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
