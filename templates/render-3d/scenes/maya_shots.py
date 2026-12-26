sc.unit_settings.scale_length=0.10
sc.view_settings.exposure=-0.75
shots={
 "hero":((1.5,-6.4,2.5),(0.0,-.15,1.10),82,0.0,6.3),
 "seq":((.75,-7.2,3.0),(0,-.15,.90),80,0.0,11.0),
 "fam":((1.55,-3.1,1.75),(.33,-.18,1.02),92,0.0,5.0),
 "dial":((-1.5,-3.0,1.35),(.18,-.25,.80),84,0.0,4.5),
 "far":((1.6,-3.4,2.1),(.05,-.05,1.05),70,0.0,5.6),
 "slide":((-.55,-3.0,1.75),(.36,-.60,.60),80,0.0,4.5),
}
bpy.data.objects["fill"].data.energy*=.3; bpy.data.objects["key"].data.energy*=.9
_p=backm.node_tree.nodes["Principled BSDF"]; _p.inputs["Emission Color"].default_value=hexc("#EFE6D9"); _p.inputs["Emission Strength"].default_value=.75
