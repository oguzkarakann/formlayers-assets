for n in ("key","rim","fill"): bpy.data.objects[n].data.energy*=.07
for m in bpy.data.materials:
    if m.name.startswith("card"):
        q=m.node_tree.nodes["Principled BSDF"]
        if q.inputs["Emission Strength"].default_value>0: q.inputs["Emission Strength"].default_value=3
w.node_tree.nodes["Background"].inputs[1].default_value=.20
hl=bpy.data.lights.new("hard",'SPOT'); hl.energy=5200; hl.color=(1,.90,.76); hl.shadow_soft_size=.05; hl.spot_size=math.radians(50); hl.spot_blend=.6
ho=bpy.data.objects.new("hard",hl); ho.location=(-2.6,5.4,4.0); sc.collection.objects.link(ho)
ho.rotation_euler=(Vector((0,-.3,.3))-ho.location).to_track_quat('-Z','Y').to_euler()
CA=(argv[4] if len(argv)>4 else "on")=="on"
hl.cycles.is_caustics_light=CA; lens.cycles.is_caustics_caster=CA; ground.cycles.is_caustics_receiver=CA
sc.cycles.caustics_refractive=CA; sc.cycles.caustics_reflective=False
sc.cycles.transmission_bounces=16; sc.cycles.max_bounces=20
sc.unit_settings.scale_length=0.12
sc.view_settings.exposure=-0.35
shots={"post":((.9,-6.0,3.5),(0.16,-.62,.24),76,0.0,6.3)}
for o in bpy.data.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith("card"): o.visible_shadow=False
