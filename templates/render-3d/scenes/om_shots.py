sc.unit_settings.scale_length=0.06
sc.view_settings.exposure=-0.35
shots={
 "post":((.5,-5.6,5.4),(-.22,-.40,.44),84,0.0,5.6),
 "wide":((.5,-5.6,5.4),(0,0,.42),45,0.0,16.0),
}
bpy.data.objects["fill"].data.energy*=.3; sc.world.node_tree.nodes["Background"].inputs[1].default_value=.22
bpy.data.objects["key"].data.size=2.6; bpy.data.objects["key"].location=(-5,1.5,5.2); bpy.data.objects["key"].rotation_euler=(Vector((0,0,.3))-Vector((-5,1.5,5.2))).to_track_quat('-Z','Y').to_euler()
bpy.data.objects["key"].data.energy*=1.25
