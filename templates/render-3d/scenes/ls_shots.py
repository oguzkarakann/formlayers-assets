sc.unit_settings.scale_length=0.12
sc.view_settings.exposure=-0.2
for n in ("rim","fill"): bpy.data.objects[n].data.energy*=.18
k=bpy.data.objects["key"]; k.location=(-4.2,-2.2,3.6); k.data.size=SIZE; k.data.energy=1500
d=Vector((0,0,.4))-k.location; k.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.world.node_tree.nodes["Background"].inputs[1].default_value=.12
for o in sc.objects:
    if o.type=='MESH' and not o.visible_camera: o.hide_render=True
shots={
 "hero":((2.4,-5.4,3.0),(0.15,0.25,0.55),58,0.0,8.0),
 "seq":((0.7,-6.0,5.2),(0.25,0.4,0.35),64,0.0,11.0),
 "pen":((1.0,-2.2,1.5),(0.75,0.35,0.05),85,0.0,4.0),
 "low":((3.2,-3.4,0.55),(0.6,0.4,0.3),80,0.0,5.6),
}
