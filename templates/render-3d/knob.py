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
import bmesh
rough=float(argv[4]) if len(argv)>4 else 0.3
metal=float(argv[5]) if len(argv)>5 else 0.0
body = mat("body", hexc("#A4643C") if metal>0.5 else hexc("#2E211A"), metal, rough)
copper = mat("cop", hexc("#A4643C"), 0., .4)
stone = mat("stone", hexc("#E8DCCB"), 0., .8, 0., ("stone",14,.5))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,0,0)); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def lathe(name,pts,m):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m)
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=256; sm.render_steps=256; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); o.select_set(False)
    return o
# knob: domed top, soft shoulder, base groove
pts=[(0,0),(0.92,0),(0.95,0.03),(0.95,0.12),(0.90,0.15),(0.90,0.19),(0.95,0.22),(0.95,0.75)]
for i in range(1,11):
    a_=math.radians(90*i/10); pts.append((0.75+0.2*math.cos(a_),0.75+0.2*math.sin(a_)))
for i in range(1,13):
    x=0.75*(1-i/12); pts.append((x,0.95+0.10*(1-(x/0.75)**2)))
lathe("knob",pts,body)
# copper index line on the side
ang=math.atan2(-0.884,0.467); bpy.ops.mesh.primitive_cube_add(size=1, location=(0.955*math.cos(ang),0.955*math.sin(ang),0.55), rotation=(0,0,ang+math.pi/2)); o=add(bpy.context.object,copper); o.scale=(0.03,0.02,0.32)
md=o.modifiers.new("b","BEVEL"); md.width=0.008; md.segments=3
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
 "hero":((2.6,-4.9,3.0),(0,0,0.5),85,0.0,6.0),
 "macro":((1.25,-2.4,1.7),(0.25,-0.3,0.85),100,0.0,4.0),
}
loc,tgt,fl,_,fs=shots[shot]
co.location=loc; d=Vector(tgt)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
cam.lens=fl; cam.dof.use_dof=True; cam.dof.focus_distance=d.length; cam.dof.aperture_fstop=fs
# render
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath=out; sc.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
