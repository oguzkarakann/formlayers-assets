from shapely.geometry import Point
INF=330; BEAM=.35
sc.unit_settings.scale_length=0.12
sc.view_settings.exposure=-0.5
shots={
 "hero":((2.3,-6.4,4.2),(-.05,.2,1.86),76,0.0,8.0),
 "seq":((1.5,-7.0,4.3),(0.0,.2,1.55),76,0.0,11.0),
 "floor":((.9,-3.6,2.3),(-.10,.45,.72),70,0.0,5.6),
 "edge":((-.9,-2.7,1.9),(.55,.60,.95),85,0.0,4.0),
 "ring":((1.4,-4.0,4.4),(0,.1,2.62),84,0.0,5.6),
}
# real sun path through the opening (viewer looks north, so east is on the right)
la,de,ha=math.radians(41.9),math.radians(23.),math.radians(15*(HR-12))
el=math.asin(math.sin(la)*math.sin(de)+math.cos(la)*math.cos(de)*math.cos(ha))
E_=-math.cos(de)*math.sin(ha); N__=math.sin(de)*math.cos(la)-math.cos(de)*math.sin(la)*math.cos(ha); U_=math.sin(el)
sd=Vector((E_,N__,U_)); l=bpy.data.lights.new("sun",'SUN'); l.energy=26; l.angle=math.radians(.6); l.color=(1,.90,.76)
so=bpy.data.objects.new("sun",l); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler(); sc.collection.objects.link(so)
def coll(n,obs):
    c=bpy.data.collections.new(n)
    for o in obs: c.objects.link(o)
    return c
allm=[o for o in sc.collection.all_objects if o.type=='MESH' and o.name!="ghost"]
so.light_linking.receiver_collection=coll("rx",[inn,ring,liner,ln]); so.light_linking.blocker_collection=coll("bl",[inn,blk,gh,ring,liner])
nb=coll("nb",allm); out_=coll("out",[o for o in allm if o is not inn])
cards=[o for o in allm if not o.visible_camera]
for o in [bpy.data.objects[n] for n in ("key","rim","fill")]+cards: o.light_linking.blocker_collection=nb; o.light_linking.receiver_collection=out_
inf=area("inf",(-1.5,-6,3.2),4,INF); inf.light_linking.blocker_collection=nb; inf.light_linking.receiver_collection=coll("ic",[inn,ln])
sc.world.cycles.sampling_method='NONE'; sc.world.node_tree.nodes["Background"].inputs[1].default_value=.25
bpy.data.objects["fill"].data.energy*=.25; bpy.data.objects["key"].data.energy*=.6
# faint visible shaft: emission volume in an oblique cylinder, cut at the section plane
me=bpy.data.meshes.new("beam"); bm=bmesh.new(); n=96; q=RO-.016; ln_=2.9; c0=Vector((0,0,ZF+TOP))
hsh=sd*((TOP-zt)/sd.z); top_=Point(0,0).buffer(q,quad_segs=48).intersection(Point(hsh.x,hsh.y).buffer(RO,quad_segs=48))   # what really gets through the thick rim
a_=[bm.verts.new(c0+Vector((x,y,0))) for x,y in list(top_.exterior.coords)[:-1]]; n=len(a_); b_=[bm.verts.new(v.co-sd*ln_) for v in a_]
for k in range(n): bm.faces.new((a_[k],a_[(k+1)%n],b_[(k+1)%n],b_[k]))
bm.faces.new(a_); bm.faces.new(b_)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,.004,0),plane_no=(0,1,0),clear_inner=True)
bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
be=bpy.data.objects.new("beam",me); sc.collection.objects.link(be); vm=bpy.data.materials.new("vm"); vm.use_nodes=True; nt=vm.node_tree; nt.nodes.clear()
ou=nt.nodes.new("ShaderNodeOutputMaterial"); em=nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value=(1,.86,.68,1); em.inputs[1].default_value=BEAM; nt.links.new(em.outputs[0],ou.inputs["Volume"]); me.materials.append(vm)
for a in ("visible_diffuse","visible_glossy","visible_shadow"): setattr(be,a,False)
_p=backm.node_tree.nodes["Principled BSDF"]; _p.inputs["Emission Color"].default_value=hexc("#EFE6D9"); _p.inputs["Emission Strength"].default_value=.55
