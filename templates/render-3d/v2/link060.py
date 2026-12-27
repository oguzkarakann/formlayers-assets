"""Light linking. blender -b -P link060.py -- <link|macro> <WxH> <spp> <frames> <outdir>
One strip light. "all" is unlinked, "ring" uses a receiver collection that holds only the ring; the two swap at frame SW."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"link": 126, "macro": 78}[SHOT]; SW = 58
cream = stone("block", "#EFE5D7", "#DDCFBC", 1.6, .003); alu = brushed("alu", "#D0CCC6", (.22, .34), 'z'); s = Mat("cu", "#B8683A", 1.); cu = s.rough(s.remap(s.noise(3, 5.), .13, .22)).m
def bevel(o, w):
    md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = 8; md.harden_normals = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
cyl = lathe("cyl", [(0, 0), (1.05, 0), (1.12, .07), (1.12, 4.13), (1.05, 4.2), (.8, 4.2), (.76, 4.16), (.76, 3.2), (0, 3.2)], alu); cyl.location = (-1.75, .9, 0)
bpy.ops.mesh.primitive_cube_add(size=1, location=(1.55, .9, 1.25)); blk = bpy.context.object; blk.scale = (2.5, 2.1, 2.5); bpy.ops.object.transform_apply(location=False, scale=True); blk.data.materials.append(cream); blk.rotation_euler.z = math.radians(-16); bevel(blk, .07)
bpy.ops.mesh.primitive_torus_add(major_radius=1.12, minor_radius=.3, major_segments=256, minor_segments=96); ring = bpy.context.object; ring.data.materials.append(cu); bpy.ops.object.shade_smooth()
ring.rotation_euler = (math.radians(78), 0, math.radians(14)); ring.location = (-.05, -1.05, 1.12*math.sin(math.radians(78))+.3)
sweep(stone("floor", scale=1., bump=.003), 24, 9, 120, -40); world(power=.34); C = (0, 0, 1.4)
softbox("back", (-2, 17, 13), C, 20, 12, 3.2, falloff=.95); softbox("key", (11, -7, 10), C, 8, 8, 3.4, (1, .96, .92), .7); wash((0, 2, 22), (0, 8, 0), 16, 3900); flag((2, -13, 4), C, 12, 5)
# the strip
LP = Vector((-1.1, -2.6, 5.5)); T = Vector((0, 0, 1.2)); SX, SY = 3.2, .4; lights = []
only = bpy.data.collections.new("ring only"); only.objects.link(ring)
for name in ("all", "ring"):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size = SX; l.size_y = SY; l.color = (1, .62, .34); o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); lights.append(o)
lights[1].light_linking.receiver_collection = only
e = bpy.data.materials.new("glow"); e.use_nodes = True; p = e.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Emission Color"].default_value = (1, .6, .32, 1); p.inputs["Emission Strength"].default_value = 5
def tube(name, r, parts, m):                         # lamp tube along the local x axis
    o = lathe(name, [q for x0, x1 in parts for q in ((0, x0), (r, x0), (r, x1), (0, x1))], m, 64); o.data.transform(__import__("mathutils").Matrix.Rotation(math.pi/2, 4, 'Y')); o.data.update(); return o
glow = tube("glow", .13, [(-SX/2, SX/2)], e); case = tube("case", .17, [(-SX/2-.22, -SX/2), (SX/2, SX/2+.22)], cu)
for o in (glow, case): o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
PW = 1300.
def place(q):                                        # strip position along its slow travel
    P = LP+Vector((2.2*q, 0, 0))
    for o in lights+[glow, case]: o.location = P; aim(o, T)
def state(i):
    t = i/(F0-1); e_ = .4*t+.6*ss(t)
    on = smoother((i-8)/12) if SHOT == "link" else 1.; k = smoother((i-SW)/10) if SHOT == "link" else 1.
    for o, v in zip(lights, (on*(1-k), on*k)): o.data.energy = PW*v; o.data.keyframe_insert("energy", frame=i)
    s_ = e.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]; s_.default_value = .15+5*on; s_.keyframe_insert("default_value", frame=i)
    if SHOT == "link": place(.12*t); camera(lerp((2.6, -14.6, 5.6), (-.9, -14.2, 5.0), e_), lerp((-.35, 0, 2.35), (-.2, 0, 2.2), e_), lerp(47, 50, e_), 11, (0, -1.2, 1.4))
    else: place(-.3+1.7*smoother(t)); camera(lerp((-2.6, -7.2, 3.3), (-.6, -7.4, 3.0), e_), lerp((.05, -.6, 1.5), (.35, -.6, 1.5), e_), 62, 7, (-.1, -1.35, 1.5))
    return lights+[glow, case]
def anchors(i): return {"strip": tuple(glow.location), "ring": (.75, -1.2, 2.1), "block": (2.3, -.3, 2.1), "cyl": (-2.3, 0, 3.9)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
