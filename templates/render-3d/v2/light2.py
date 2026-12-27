"""Light size vs shadow softness, v2. blender -b -P light2.py -- <shot> <WxH> <spp> <frames> <outdir>
One area light at constant power; only its size changes. 1 unit = 10 cm."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x"))
sc.unit_settings.scale_length = .1
F0 = {"grow": 96, "wide": 96, "edge": 78, "hero": 78}[SHOT]
def size(i):      # same curve as in light2_reel.py
    a, b, x, y = {"grow": (10, 80, .05, 4.), "wide": (12, 80, .05, 4.), "edge": (12, 64, .05, 2.), "hero": (0, 1, 4., 4.)}[SHOT]
    return x*(y/x)**smoother((i-a)/(b-a))
def st(name, col, r):
    s = Mat(name, col, 0., r); g = s.noise(26, 6.); a = s.noise(3, 5.)
    return s.rough(s.remap(g, r-.08, r+.08)).bump(g, .004).bump(a, .004).m
cream = st("cream", "#EADFCF", .6); dark = st("dark", "#6B4A35", .5)
s = Mat("cu", "#B06A40", 1.); cu = s.rough(s.remap(s.noise(5, 6.), .10, .19)).m
s = Mat("alu", "#D3CFC9", 1.); alu = s.rough(s.remap(s.noise(1., 4., (30, 30, 1.2)), .2, .34)).m
# fluted column
def flute(t, r, z):
    if not .05 < z < 1.79 or r < .15: return r
    k = min(1, (z-.05)/.05, (1.79-z)/.05); return r-.022*k*abs(math.sin(t*10))**.8
col = lathe("col", [(0, 0), (.185, 0), (.2, .015), (.2, .05)]+[(.2, .05+1.74*i/60) for i in range(61)]+[(.2, 1.825), (.185, 1.84), (0, 1.84)], alu, 480, flute, 40); col.location = (-.62, .42, 0)
# arch block: rounded box minus arched opening
bx, by, bz = .92, .46, 1.12
def box(name, sx, sy, sz, m, r=.03):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; o.scale = (sx, sy, sz); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    for v in o.data.vertices: v.co.z += sz/2
    return o
def rounded(o, w, seg=6):
    md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(40); md.harden_normals = True
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30)); return o
arch = box("arch", bx, by, bz, cream); n = 64; R0 = .27; zc = .46
pts = [(-R0, -.2)]+[(R0*math.cos(math.pi-math.pi*i/n), zc+R0*math.sin(math.pi*i/n)) for i in range(n+1)]+[(R0, -.2)]; m = len(pts)
V = [(x, y, z) for y in (-1, 1) for x, z in pts]
cut(arch, obj("k", V, [tuple(range(m)), tuple(range(m, 2*m))[::-1]]+[(k, m+k, m+(k+1) % m, (k+1) % m) for k in range(m)], cream))
rounded(arch, .018, 5); arch.location = (.22, .5, 0); arch.rotation_euler.z = math.radians(-14)
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=.27, location=(.02, -.42, .27)); ball = bpy.context.object; ball.data.materials.append(cu); bpy.ops.object.shade_smooth()
floor = stone(scale=2.4, bump=.0012); sw = sweep(floor, 9, 6, 70, -30)
if SHOT == "wide": sw.rotation_euler.z = math.radians(138.6)
# the only light that matters + faint fill so shadows keep colour
LP = Vector((-4.2, -2.2, 3.6)); T = Vector((0, .1, .4))
l = bpy.data.lights.new("key", 'AREA'); l.shape = 'SQUARE'; l.energy = 1250; l.color = (1, .95, .88); lo = bpy.data.objects.new("key", l); sc.collection.objects.link(lo); lo.location = LP; aim(lo, T)
world("#F3E9DC", .42)
# lamp seen in the wide shot: a glowing panel the size of the light, in a thin dark frame
lamp = []
if SHOT == "wide":
    def quad(name, w, y, mt): o = obj(name, [(-w, -w, y), (w, -w, y), (w, w, y), (-w, w, y)], [(3, 2, 1, 0)], mt); return o
    e = bpy.data.materials.new("glow"); e.use_nodes = True; p = e.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Emission Color"].default_value = (1, .9, .76, 1); p.inputs["Emission Strength"].default_value = 7
    g = quad("glow", .5, 0, e); f = obj("frame", [(x, y, z) for z in (.02, .10) for x, y in ((-.53, -.53), (.53, -.53), (.53, .53), (-.53, .53))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], Mat("frame", "#2E211A", 0., .5).m)
    for o in (g, f):
        o.location = LP; aim(o, T); lamp.append(o)
        for a in ("visible_diffuse", "visible_glossy", "visible_shadow"): setattr(o, a, False)
def state(i):
    t = i/(F0-1); e = .5*t+.5*ss(t); z = size(i); l.size = z; l.keyframe_insert("size", frame=i)
    for o in lamp: o.scale = (z, z, 1); o.keyframe_insert("scale", frame=i)
    if SHOT == "grow": camera(lerp((1.5, -7.6, 5.6), (.5, -7.9, 5.2), e), (.42, .22, .42), 72, 9, (0, -.1, .4))
    elif SHOT == "wide": camera(lerp((5.9, 7.6, 2.9), (6.9, 6.7, 2.7), e), (-.75, -.35, 1.42), 47, 11, (0, 0, .5))
    elif SHOT == "edge": camera(lerp((1.1, -3.2, 2.3), (1.7, -3.0, 2.2), e), lerp((.62, .02, .06), (.85, .12, .04), e), 78, 9, (.75, .05, 0))
    else: camera(lerp((2.6, -4.9, 1.35), (.9, -5.6, 1.2), e), (.02, .1, .84), lerp(62., 66., e), 5.6, (.02, -.62, .3))
    return []
def anchors(i): return {"ball": (.02, -.42, .27), "lamp": tuple(LP), "col": (-.62, .42, 1.84), "shade": (.95, .75, 0), "arch": (.22, .4, 1.12)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
