sc.unit_settings.scale_length=0.06
sc.view_settings.exposure=-1.05
shots={
 "post":((-2.45,-4.2,2.75),(.22,-.70,.50),96,0.0,5.6),
 "wide":((-2.6,-4.6,3.0),(.6,0,.4),45,0.0,16.0),
 "in":((3.0,-4.2,3.0),(.12,-.72,.45),88,0.0,5.6),
}
bpy.data.objects["fill"].data.energy*=.3; sc.world.node_tree.nodes["Background"].inputs[1].default_value=.22; bpy.data.objects["key"].data.size=2.6
