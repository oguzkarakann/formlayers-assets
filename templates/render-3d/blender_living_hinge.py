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
th=float(argv[4]) if len(argv)>4 else 0.0
pp = mat("pp", hexc("#A4643C"), 0., .36, 0., ("noise",900,.02))
p=pp.node_tree.nodes["Principled BSDF"]; p.inputs["Subsurface Weight"].default_value=0.0; p.inputs["Subsurface Radius"].default_value=(0.08,0.06,0.04)
stone = mat("stone", hexc("#E8DCCB"), 0., .8, 0., ("stone",14,.6))
backm = mat("back", hexc("#EFE6D9"), 0., .9)
def add(o,m): o.data.materials.append(m); return o
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,0,0)); add(bpy.context.object, stone)
bpy.ops.mesh.primitive_plane_add(size=40, location=(0,9,10), rotation=(math.radians(90),0,0)); add(bpy.context.object, backm)
def lathe(name,pts,m,loc=(0,0,0)):
    me=bpy.data.meshes.new(name); bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in pts]
    for i in range(len(vs)-1): bm.edges.new((vs[i],vs[i+1]))
    bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); add(o,m); o.location=loc
    sm=o.modifiers.new("l","SCREW"); sm.angle=math.radians(360); sm.steps=192; sm.render_steps=192; sm.use_merge_vertices=True; sm.use_normal_calculate=True
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30)); o.select_set(False)
    return o
def arc(r0,r1,z0,z1,n=6,rad=0.04):
    return [(r1-rad+rad*math.cos(math.radians(90*i/n)), z1-rad+rad*math.sin(math.radians(90*i/n))) for i in range(n+1)]
R=1.0; HB=0.62; HL=0.34; A=(-R,0,HB)
# base: wall with slight draft, top deck, spout
base_pts=[(0,0),(R-0.03,0),(R,0.03),(R,HB-0.05)]+[(R-0.05+0.05*math.cos(math.radians(a)),HB-0.05+0.05*math.sin(math.radians(a))) for a in range(0,91,15)]+[(0.30,HB),(0.22,HB),(0.22,HB+0.10),(0.20,HB+0.12),(0.12,HB+0.12),(0.12,HB-0.05),(0,HB-0.05)]
base=lathe("base",base_pts,pp)
# grip ribs on base wall
for i in range(72):
    ang=2*math.pi*i/72
    if abs(math.cos(ang)+1)<0.08: continue
    bpy.ops.mesh.primitive_cube_add(size=1, location=((R+0.004)*math.cos(ang),(R+0.004)*math.sin(ang),HB*0.47), rotation=(0,0,ang))
    o=bpy.context.object; o.scale=(0.02,0.022,HB*0.62); add(o,pp)
    md=o.modifiers.new("b","BEVEL"); md.width=0.009; md.segments=3
# lid: closed shape relative to hinge axis
lid_pts=[(0,HB+0.01),(R-0.03,HB+0.01),(R,HB+0.04)]+[(R-0.08+0.08*math.cos(math.radians(a)),HB+HL-0.08+0.08*math.sin(math.radians(a))) for a in range(0,91,10)]+[(0,HB+HL)]
lid=lathe("lid",lid_pts,pp)
# thumb tab on +x
bpy.ops.mesh.primitive_cube_add(size=1, location=(R+0.07,0,HB+0.06)); tab=add(bpy.context.object,pp); tab.scale=(0.16,0.34,0.05)
md=tab.modifiers.new("b","BEVEL"); md.width=0.02; md.segments=4
tab.parent=lid
# pivot for lid
piv=bpy.data.objects.new("piv",None); sc.collection.objects.link(piv); piv.location=A
lid.parent=piv; lid.location=(R,0,-HB)
tab.location=(R+0.07+R,0,HB+0.06-HB) if False else tab.location
tab.parent=piv; tab.location=(2*R+0.07,0,0.06)
piv.rotation_euler=(0,-math.radians(th),0)
# hinge web: arc strip around A, radius rho, from -90deg (down on base wall) to 90+th
rho=0.075; t=0.014; wy=0.56; n=48
me=bpy.data.meshes.new("web"); bm=bmesh.new()
a0=math.radians(-90); a1=math.radians(90+th)
rings=[]
for i in range(n+1):
    a=a0+(a1-a0)*i/n
    # arc on -x side: mirror angle so it bulges outward (-x)
    cx,cz=A[0]-rho*math.cos(a)*0+0,A[2]
    dirx,dirz=-math.cos(a+math.pi/2-math.pi/2), 0
    px=A[0]+rho*math.cos(math.pi-a) if False else None
    ang=math.pi - a  # start at angle pi+pi/2 (down), sweep through pi (outward -x)
    ux,uz=math.cos(ang),math.sin(ang)
    rings.append([bm.verts.new((A[0]+rho*ux,yy,A[2]+rho*uz)) for yy in (-wy/2,wy/2)])
for i in range(n):
    r0,r1=rings[i],rings[i+1]; bm.faces.new((r0[0],r0[1],r1[1],r1[0]))
bm.to_mesh(me); bm.free(); web=bpy.data.objects.new("web",me); sc.collection.objects.link(web); add(web,pp)
for pl in me.polygons: pl.use_smooth=False
so=web.modifiers.new('s','SOLIDIFY'); so.thickness=t; so.offset=0; so.use_even_offset=True
# web shoulders (thick lands) on base and lid
for z0,par in ((HB-0.07,None),):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-R-0.02,0,HB-0.075)); o=add(bpy.context.object,pp); o.scale=(0.05,0.5,0.08)
    md=o.modifiers.new("b","BEVEL"); md.width=0.02; md.segments=4
bpy.ops.mesh.primitive_cube_add(size=1); o=add(bpy.context.object,pp); o.scale=(0.05,0.5,0.08)
md=o.modifiers.new("b","BEVEL"); md.width=0.02; md.segments=4
o.parent=piv; o.location=(-0.02,0,0.075)
# lights
def area(name,loc,size,power,color=(1,0.95,0.9)):
    l=bpy.data.lights.new(name,'AREA'); l.size=size; l.energy=power; l.color=color
    o=bpy.data.objects.new(name,l); o.location=loc; sc.collection.objects.link(o)
    d=Vector((-0.5,0,0.5))-o.location; o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
area("key",(-4,-3,6),5,650)
area("rim",(-2,5,3),3,450,(1,0.9,0.8))
area("fill",(4,-5,2),6,120)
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
 "hero":((-4.6,-4.2,2.6),(-0.25,0,0.40),70,0.0,6.0),
 "web":((-1.42,-2.1,0.86),(-1.06,0,0.66),100,0.0,4.0),
 "open":((-1.2,-5.6,3.6),(-0.9,0,0.4),70,0.0,6.0),
 "side":((-0.6,-8,0.7),(-0.6,0,0.6),70,0.0,22.0),
 "post":((-3.0,-3.9,2.4),(-0.4,0,0.5),80,0.0,5.6),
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
