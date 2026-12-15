import bpy, math, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
out = argv[0] if argv else "/tmp/fl/hero.png"
shot = argv[1] if len(argv)>1 else "hero"
W,H = (1080,1350) if len(argv)<3 else map(int,argv[2].split("x"))
samples = int(argv[3]) if len(argv)>3 else 192
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def hexc(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)+(1,)
def mat(name, base, metal=0., rough=.4, aniso=0., bump=None, coat=0.):
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=base; p.inputs["Metallic"].default_value=metal
    p.inputs["Roughness"].default_value=rough
    p.inputs["Anisotropic"].default_value=aniso
    p.inputs["Coat Weight"].default_value=coat
    if aniso>0:
        tg=nt.nodes.new("ShaderNodeTangent"); tg.direction_type='RADIAL'; tg.axis='Z'
        nt.links.new(tg.outputs[0],p.inputs["Tangent"])
    if bump:
        kind,scale,strength=bump
        tc=nt.nodes.new("ShaderNodeTexCoord")
        if kind=="rings":
            t=nt.nodes.new("ShaderNodeTexWave"); t.wave_type='RINGS'; t.inputs["Scale"].default_value=scale
            t.inputs["Distortion"].default_value=3; t.inputs["Detail"].default_value=6
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"])
        else:
            t=nt.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=scale; t.inputs["Detail"].default_value=12
            nt.links.new(tc.outputs["Object"],t.inputs["Vector"])
        b=nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value=strength; b.inputs["Distance"].default_value=0.02
        nt.links.new(t.outputs[1 if kind=="rings" else 0],b.inputs["Height"]); nt.links.new(b.outputs[0],p.inputs["Normal"])
        if kind=="stone":
            # subtle tonal variation + pores
            cr=nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=base
            c2=list(base); c2=[x*0.8 for x in c2[:3]]+[1]; cr.color_ramp.elements[1].color=c2
            nt.links.new(t.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs["Base Color"])
    return m
alu = mat("alu", hexc("#C9C6C1"), 1., .3, .85, ("rings",260,.06))
alu_screw = mat("alu2", hexc("#B9B6B2"), 1., .22, .3)
copper = mat("copper", hexc("#A4643C"), 0., .38, 0., None, .3)  # anodized/silicone copper tone
stone = mat("stone", hexc("#E8DCCB"), 0., .75, 0., ("stone",14,.6))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
def bevel(o,w,seg):
    md=o.modifiers.new("b","BEVEL"); md.width=w; md.segments=seg; md.limit_method='ANGLE'; md.harden_normals=False
    return md
# backdrop sweep
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,0,0)); ground=add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,8,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
# puck as lathe profile (fillet top, chamfer bottom, counterbore)
import bmesh
pts=[(0.0,0.30),(0.34,0.30),(0.34,0.43),(0.343,0.442),(0.352,0.45)]
R,T,F=1.2,0.45,0.16
pts.append((R-F,T))
for i in range(1,15):
    a_=math.radians(90-90*i/14); pts.append((R-F+F*math.cos(a_), T-F+F*math.sin(a_)))
pts+= [(R,0.06),(R-0.06,0.0),(0.0,0.0)]
me=bpy.data.meshes.new("prof"); bm=bmesh.new()
vs=[bm.verts.new((x,0,z)) for x,z in pts]
for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
bm.to_mesh(me); bm.free()
puck=bpy.data.objects.new("puck",me); sc.collection.objects.link(puck); add(puck,alu)
sm=puck.modifiers.new("lathe","SCREW"); sm.angle=math.radians(360); sm.steps=256; sm.render_steps=256; sm.axis='Z'; sm.use_merge_vertices=True; sm.use_normal_calculate=True
bpy.context.view_layer.objects.active=puck; puck.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
# o-ring copper
bpy.ops.mesh.primitive_torus_add(major_radius=0.37, minor_radius=0.03, major_segments=128, minor_segments=32, location=(0,0,0.475)); add(bpy.context.object, copper); bpy.ops.object.shade_smooth()
# screw head
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.42, depth=0.16, location=(0,0,0.585)); head=add(bpy.context.object, alu_screw); bpy.ops.object.shade_smooth()
bevel(head,0.03,6); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.16, depth=0.2, location=(0,0,0.68)); hx=bpy.context.object; hx.hide_render=True; hx.display_type='WIRE'
bh=head.modifiers.new("hex","BOOLEAN"); bh.object=hx; bh.operation='DIFFERENCE'; head.modifiers.move(1,0)
# small copper accent dot on side (index mark)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.04, depth=0.04, location=(1.2,0,0.2), rotation=(0,math.radians(90),0)); add(bpy.context.object, copper)
# lights
def area(name,loc,size,power,color=(1,0.95,0.9)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=color
    o=bpy.data.objects.new(name,l); o.location=loc; sc.collection.objects.link(o)
    d=Vector((0,0,0.3))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
area("key",(-4,-3,6),5,1400)
area("rim",(3,5,3),3,700,(1,0.9,0.8))
area("fill",(4,-5,2),6,250)
def card(loc,size,col,emit=0):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc); o=bpy.context.object; o.scale=(size[0],size[1],1)
    d=Vector((0,0,0.3))-o.location; o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    m=bpy.data.materials.new("card"); m.use_nodes=True; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=col; p.inputs["Roughness"].default_value=1
    if emit: p.inputs["Emission Color"].default_value=(1,.96,.9,1); p.inputs["Emission Strength"].default_value=emit
    o.data.materials.append(m); o.visible_camera=False; return o
card((-2.5,3.5,4.5),(7,3,1),hexc("#2E211A"))
card((3.5,1.5,5),(5,2,1),hexc("#5A3E2B"))
card((-1,-2.5,5.5),(6,0.35,1),(1,1,1,1),emit=25)
card((-3,-6,1.2),(5,1.2,1),hexc("#3a2b22"))
# world
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=hexc("#F6F1E9"); w.node_tree.nodes["Background"].inputs[1].default_value=0.35
# camera
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
shots={
 "hero":((3.6,-4.6,3.2),(0.0,0,0.25),85,0.0,5.6),
 "macro":((1.5,-1.9,1.6),(0,0,0.38),100,0.0,4.0),
 "edge":((3.2,-2.2,0.75),(0.95,-0.55,0.22),100,0.0,4.0),
 "top":((0.01,-0.01,4.6),(0,0,0),70,0.0,5.6),
}
if shot=="dolly":
    f_=float(argv[4]); h=Vector((3.6,-4.6,3.2)); t_=Vector((0.0,0,0.25)); dv=(h-t_).normalized()
    shots["dolly"]=(tuple(t_+dv*6.5*f_/85),tuple(t_),f_,0.0,11.0)
loc,tgt,fl,_,fs=shots[shot]
co.location=loc; d=Vector(tgt)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
cam.lens=fl; cam.dof.use_dof=True; cam.dof.focus_distance=d.length; cam.dof.aperture_fstop=fs
# render
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath=out; sc.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
