sc.unit_settings.scale_length=0.06
for n in ("key","rim","fill"):
    bpy.data.objects[n].data.energy*=0.04
bl=bpy.data.lights.new("back",'AREA'); bl.size=1.4; bl.energy=600; bl.color=(1,.72,.45)
bo=bpy.data.objects.new("back",bl); bo.location=(-1.25,2.3,1.6); sc.collection.objects.link(bo)
dd=Vector((0,0,0.9))-bo.location; bo.rotation_euler=dd.to_track_quat('-Z','Y').to_euler()
shots={
 "hero":((2.6,-4.6,1.9),(0.0,0.0,0.68),62,0.0,5.6),
 "macro":((1.7,0.75,1.42),(0.05,0.0,1.12),85,0.0,2.8),
}
sc.view_settings.exposure=-0.2
sc.world.node_tree.nodes["Background"].inputs[1].default_value=0.12
pb=bpy.data.materials["back"].node_tree.nodes["Principled BSDF"]
pb.inputs["Emission Color"].default_value=hexc("#EFE6D9"); pb.inputs["Emission Strength"].default_value=0.4
for m in bpy.data.materials:
    if m.name.startswith("card"):
        q=m.node_tree.nodes["Principled BSDF"]
        if q.inputs["Emission Strength"].default_value>0: q.inputs["Emission Strength"].default_value=2.5
bpy.ops.mesh.primitive_plane_add(size=40, location=(-9,0,10), rotation=(0,math.radians(90),0)); bpy.context.object.data.materials.append(bpy.data.materials["back"])
