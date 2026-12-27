# Light size vs shadow softness. args: SIZE (key area light size, same power)
SIZE=float(argv[4]) if len(argv)>4 else 1.0
copper = mat("copper", hexc("#A4643C"), 1., .3, 0.)
stone = mat("stone", hexc("#EFE6D9"), 0., .8, 0., ("stone",14,.35))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
cream = mat("cream", hexc("#E8DCCB"), 0., .55, 0., ("stone",30,.15))
def brushed(name,col,rough,scale,strength):
    m=mat(name,hexc(col),1.,rough); nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    tc=nt.nodes.new("ShaderNodeTexCoord"); mp=nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=scale
    t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=1; t.inputs["Detail"].default_value=6
    b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=strength; b.inputs["Distance"].default_value=.01
    nt.links.new(tc.outputs["Object"],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs["Vector"]); nt.links.new(t.outputs[0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"]); return m
alu=brushed("alu","#D2CFCA",.3,(160,160,2.5),.14)
def add(o,m): o.data.materials.append(m); return o
def bev(o,w=.012,s=4):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=s; md.limit_method='ANGLE'; md.angle_limit=math.radians(40); return o
def smooth(o,a=32):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a))
bpy.ops.mesh.primitive_plane_add(size=60); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,14,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
# tall brushed pin, cream block, copper sphere
bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=.11,depth=1.7,location=(-.55,.35,.85)); o=add(bpy.context.object,alu); bev(o,.03,6); smooth(o)
bpy.ops.mesh.primitive_cube_add(size=1,location=(.05,.55,.3)); o=bpy.context.object; o.scale=(.6,.6,.6); bpy.ops.object.transform_apply(scale=True); add(o,cream); bev(o,.03,5); smooth(o)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.26,location=(.25,-.35,.26)); o=add(bpy.context.object,copper); bpy.ops.object.shade_smooth()
