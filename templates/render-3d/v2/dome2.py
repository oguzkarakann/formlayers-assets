"""Masonry dome without centring. blender -b -P dome2.py -- <rise|under> <WxH> <spp> <frames> <outdir>"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"rise": 120, "under": 72}[SHOT]
NB, NC, HB, R, OFF, TH = 72, 24, .27, 6.0, .8, .52; STEP = 9; rnd = random.Random(2)
def prof(u): a = u*HB/R; return R*math.cos(a)-OFF, R*math.sin(a), a      # radius, height, lean of course u
def brick_mat(name, a, b, r, metal=0.):
    s = Mat(name, a, metal, r); g = s.noise(9, 6.); rn = s.node("ObjectInfo").outputs["Random"]
    s.tint(s.math('ADD', s.math('MULTIPLY', rn, .7), s.math('MULTIPLY', g, .3)), a, b, .1, .9); s.rough(s.remap(g, r-.1, r+.1)); return s.bump(g, .02 if not metal else .002).m
clay = brick_mat("clay", "#EDE2D0", "#D3BEA0", .7); cu = brick_mat("cu", "#B8744A", "#A4643C", .3, 1.)
def brick(name, m):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; md = o.modifiers.new("b", "BEVEL"); md.width = .035; md.segments = 3
    bpy.ops.object.modifier_apply(modifier="b"); o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40)); me = o.data; bpy.data.objects.remove(o); return me
M0, M1 = brick("b0", clay), brick("b1", cu); order = 0; BR = []
from mathutils import Matrix, Euler
for j in range(NC):
    for k in range(NB):
        s = (k-j) % STEP; order = j*NB+k
        if s == STEP-1 and j: continue                                    # covered by the upright brick below
        up = s == 0; u = j+(1. if up else .5)
        if up and j == NC-1: u = j+.5; up = False
        r, z, a = prof(u); t = TAU*(k+.5)/NB; w = TAU*(r)/NB
        o = bpy.data.objects.new("b", M1 if up else M0); sc.collection.objects.link(o)
        o.scale = (TH+(.10 if up else 0)+rnd.uniform(-.015, .015), w*.955, (2 if up else 1)*HB*.93)
        o.rotation_euler = (Matrix.Rotation(t, 4, 'Z') @ Matrix.Rotation(-a, 4, 'Y')).to_euler()
        o.location = (r*math.cos(t), r*math.sin(t), z); BR.append((o, order))
core = lathe("mortar", [(prof(u)[0]-.17, prof(u)[1]) for u in [i/2 for i in range(0, 2*NC)]]+[(prof(u)[0]+.17, prof(u)[1]) for u in [i/2 for i in range(2*NC-1, -1, -1)]], Mat("mortar", "#CDBDA5", 0., .9).m, 144) if SHOT == "under" else None
START = 5*NB
def placed(i): return START+(NC*NB-START)*(max(0, i-4)/104)**1.15          # bricks laid by frame i
if SHOT == "rise":
    from bisect import bisect_left
    tl = [placed(i) for i in range(F0+1)]
    for o, n in BR:
        if n < START: continue
        f = bisect_left(tl, n); p = o.location.copy(); q = p*1.0; r = math.hypot(p.x, p.y); q.x += p.x/r*.5; q.y += p.y/r*.5; q.z += 1.1
        for fr_, l, h in ((f-7, q, True), (f-6, q, False), (f, p, False)):
            o.location = l; o.keyframe_insert("location", frame=fr_); o.hide_render = h; o.keyframe_insert("hide_render", frame=fr_)
lathe("drum", [(0, -.55), (6.0, -.55), (6.05, -.5), (6.05, -.06), (6.0, -.01), (4.4, -.01), (4.35, -.06), (4.35, -.5), (0, -.5)], stone("drum", scale=1., bump=.004), 144)
sw = sweep(stone(scale=.5, bump=.004), 26, 14, 160, -70); sw.location.z = -.55; world(power=.3); C = (0, 0, 2.5)
if SHOT == "under":                                 # bright sky behind the oculus, seen by the camera only
    m = bpy.data.materials.new("sky"); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0, 0, 0, 1); p.inputs["Emission Color"].default_value = hexc("#F3E9DC"); p.inputs["Emission Strength"].default_value = 1.6
    sky = obj("sky", [(-90, -90, 45), (90, -90, 45), (90, 90, 45), (-90, 90, 45)], [(3, 2, 1, 0)], m); sky.visible_diffuse = sky.visible_glossy = sky.visible_shadow = False
if SHOT == "rise":
    softbox("back", (-8, 26, 18), C, 24, 18, 2.6, falloff=.9); k = softbox("key", (-20, -9, 15), C, 6, 6, 62, (1, .92, .83), .5); k.visible_shadow = False
    softbox("rim", (20, 8, 8), C, 3, 18, 12, (1, .9, .8), .4); wash((0, 4, 34), (0, 8, 0), 24, 12000)
else:
    wash((-3, 2, 22), (0, 0, 4), 9, 30000, (1, .95, .88)); l = wash((-1.5, -2.5, .2), (0, .5, 5), 5, 420, (1, .88, .76))
def state(i):
    t = i/(F0-1); e = .5*t+.5*ss(t)
    if SHOT == "rise":
        a = math.radians(lerp(-112, -66, e)); camera((21*math.cos(a), 21*math.sin(a), lerp(6.5, 11.5, e)), (0, 0, lerp(1.2, 2.3, e)), lerp(35.5, 35, e), 9, (4.6*math.cos(a), 4.6*math.sin(a), 2))
    else:
        a = math.radians(lerp(-20, 28, e)); camera((3.2*math.cos(a+math.pi), 3.2*math.sin(a+math.pi), .35), (.9*math.cos(a), .9*math.sin(a), 5.2), 19, 5.6, (2.5*math.cos(a), 2.5*math.sin(a), 5))
    return []
def anchors(i): a = math.radians(-75); r, z, _ = prof(10); return {"cu": (r*math.cos(a), r*math.sin(a), z), "top": (prof(NC)[0]*.7, -prof(NC)[0]*.7, prof(NC)[1])}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
