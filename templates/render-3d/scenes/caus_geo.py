# glass lens paperweight leaning on a copper pin; MNEE shadow caustics (caster/receiver/light flags in caus_shots.py)
copper = mat("copper", hexc("#A4643C"), 1., .24, 0.)
stone = mat("stone", hexc("#EFE3D3"), 0., .78, 0., ("stone",14,.07))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
glass = mat("glass", (1,1,1,1), 0., 0.0)
gp=glass.node_tree.nodes["Principled BSDF"]; gp.inputs["Transmission Weight"].default_value=1; gp.inputs["IOR"].default_value=1.5
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=60); ground=add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,14,14), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
RL,CL=.66,.27; LEAN=math.radians(14)
# lowest point of the leaned ellipsoid touches the ground
zc=math.sqrt((RL*math.cos(LEAN))**2+(CL*math.sin(LEAN))**2)
bpy.ops.mesh.primitive_uv_sphere_add(segments=768,ring_count=384,radius=1,location=(0,0,0)); lens=add(bpy.context.object,glass)
lens.scale=(RL,CL,RL); bpy.ops.object.transform_apply(scale=True); bpy.ops.object.shade_smooth()
lens.rotation_euler=(-LEAN,0,0); lens.location=(0,0,zc+.001); lens.name="lens"
# copper pin behind it (lens leans back on its rounded tip)
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.055,depth=.92,location=(.30,.47,.46)); pin=add(bpy.context.object,copper)
md=pin.modifiers.new("b","BEVEL"); md.width=.05; md.segments=10; md.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
bpy.ops.mesh.primitive_cylinder_add(vertices=160,radius=.17,depth=.06,location=(.30,.47,.03)); q=add(bpy.context.object,copper)
md=q.modifiers.new("b","BEVEL"); md.width=.012; md.segments=5; md.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
# front stop: short copper pin with a domed top, touching the lens near its foot
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=.06,depth=.30,location=(-.36,-.27,.15)); q=add(bpy.context.object,copper)
md=q.modifiers.new("b","BEVEL"); md.width=.045; md.segments=10; md.limit_method='ANGLE'; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
