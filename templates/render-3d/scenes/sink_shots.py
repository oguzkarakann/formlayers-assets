if FLIP:
    for o in sc.objects:
        if o.type=='LIGHT' and o.name!='rake': o.data.energy*=0.2
        if o.name.startswith('Plane') and not o.visible_camera: o.hide_render=True
    for o in sc.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith(('strip','dark')): o.hide_render=True
    r=sc.objects['rake']; r.data.energy=2500; r.data.size=0.8; r.location=(4.6,0.6,0.62)
    d=Vector((BX,0,PH))-r.location; r.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
shots={
 "hero":((3.3,-3.0,3.7),(0.25,0.0,0.22),46,0.0,6.0),
 "seq":((3.6,-3.2,4.9),(0.2,0.0,0.2),40,0.0,9.0),
 "macro":((-0.7,-2.5,1.7),(0.45,0.1,0.55),50,0.0,5.6),
}
