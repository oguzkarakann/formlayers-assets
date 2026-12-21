sc.unit_settings.scale_length=0.06
for n in ("key","rim","fill"):
    bpy.data.objects[n].data.energy*=0.25
rl=bpy.data.lights.new("rake",'AREA'); rl.size=2.5; rl.energy=1400; rl.color=(1,.9,.78)
ro=bpy.data.objects.new("rake",rl); ro.location=(-5.2,-1.6,1.4); sc.collection.objects.link(ro)
dd=Vector((0,-0.6,0.9))-ro.location; ro.rotation_euler=dd.to_track_quat('-Z','Y').to_euler()
shots={
 "hero":((-2.8,-3.1,1.8),(-0.95,-0.45,0.98),75,0.0,1.8),
}
sc.view_settings.exposure=-0.85
for m in bpy.data.materials:
    if m.name.startswith("card"):
        q=m.node_tree.nodes["Principled BSDF"]
        if q.inputs["Emission Strength"].default_value>0: q.inputs["Emission Strength"].default_value=6
