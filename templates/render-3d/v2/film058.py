"""Thin film interference. blender -b -P film058.py -- <sweep|bands> <WxH> <spp> <frames> <outdir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"sweep": 126, "bands": 66}[SHOT]
def nm(i): return 560*smoother((i-6)/112) if SHOT == "sweep" else lerp(230, 430, i/(F0-1))     # same curve as in film058_reel.py
g = Mat("glass", "#FFFFFF", 0., .015, Transmission_Weight=1., IOR=1.5, Thin_Film_IOR=1.9); film = g.p.inputs["Thin Film Thickness"]
d = Mat("dark", "#0B0706", 0., .035, IOR=1.6, Thin_Film_IOR=2.3); film2 = d.p.inputs["Thin Film Thickness"]
cu = satin("cu", "#B96F42", (.12, .2), grain=0.); esp = satin("esp", "#2E211A", (.16, .26), 0., Coat_Weight=.5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=1.3, location=(0, 0, 1.62)); o = bpy.context.object; o.data.materials.append(d.m); bpy.ops.object.shade_smooth()
lathe("ring", [(.80, .34), (.98, .34), (1.0, .36), (1.0, .56), (.98, .58), (.90, .58), (.80, .50), (.80, .34)], cu, 256)
lathe("base", [(0, 0), (1.5, 0), (1.55, .05), (1.55, .29), (1.5, .34), (0, .34)], esp, 256)
bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=.52, location=(1.22, -1.78, .52)); o = bpy.context.object; o.data.materials.append(g.m); bpy.ops.object.shade_smooth()
sweep(satin("set", "#3A2A20", (.56, .62), 0., grain=.0003), 9, 6, 60, -30); world("#C9A882", .05); C = (0, 0, 1.6)
softbox("back", (0, 9, 9), C, 9, 6, 7, falloff=.7); softbox("left", (-8, -2.5, 4), C, 4, 8, 7, (1, .97, .93), .5); softbox("right", (8, -1, 3), C, 2.4, 8, 7, (1, .95, .9), .5); 
softbox("tent", (0, -4, 13), C, 26, 26, 2.8, falloff=.95); softbox("front", (-7, -15, 3), C, 14, 12, 1.8, falloff=.95)
wash((-3, 2, 12), (0, 3, 1), 7, 900)
def state(i):
    t = i/(F0-1); e = .5*t+.5*ss(t); [(f.__setattr__("default_value", nm(i)), f.keyframe_insert("default_value", frame=i)) for f in (film, film2)]
    if SHOT == "sweep": camera(lerp((-2.6, -11, 3.1), (2.0, -11, 2.7), e), (.2, 0, 1.55), 64, 9, (0, -1.1, 1.7))
    else: camera(lerp((-2.0, -5.6, 3.6), (-.6, -5.7, 3.3), e), (-.15, 0, 1.95), 72, 8, (0, -1.1, 2.1))
    return []
def anchors(i): return {"ball": (0, -1.3, 1.62)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0"))); sc.cycles.transmission_bounces = 10; sc.cycles.max_bounces = 10
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
