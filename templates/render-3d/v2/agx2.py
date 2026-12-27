"""Standard vs AgX. One render per frame, saved through both view transforms. blender -b -P agx2.py -- <ramp|macro> <WxH> <spp> <frames> <outdir>
Writes <outdir>_std and <outdir>_agx."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"ramp": 114, "macro": 60}[SHOT]
def ev(i): return 7.*smoother((i-8)/88) if SHOT == "ramp" else 6.     # same curve as in agx2_reel.py
def st(name, c, r):
    s = Mat(name, c, 0., r); g = s.noise(20, 6.); return s.rough(s.remap(g, r-.08, r+.08)).bump(g, .003).m
cream = st("cream", "#E8DCCB", .55); alu = brushed("alu", "#CFCBC5", (.2, .32)); cu = satin("cu", "#B06A40", (.14, .24), grain=0.)
# lamp: brushed foot, copper collar, ribbed frosted glass, glowing core
lathe("foot", [(0, 0), (1.15, 0), (1.2, .04), (1.2, .5), (1.16, .54), (0, .54)], alu, 256)
lathe("ring", [(0, .54), (1.05, .54), (1.08, .57), (1.08, .70), (1.05, .73), (0, .73)], cu, 256)
g = Mat("glass", "#FFF6EC", 0., .22, Transmission_Weight=1., IOR=1.45); NR = 36
rib = lambda t, r, z: r+(.028*abs(math.cos(t*NR/2)) if r > .93 else 0)
lathe("glass", [(.86, .73), (.95, .73), (.96, .76)]+[(.96, .76+3.3*i/8) for i in range(9)]+[(.955, 4.10), (.93, 4.14), (.89, 4.14), (.865, 4.10), (.86, .73)], g.m, NR*12, rib, 40)
e = bpy.data.materials.new("core"); e.use_nodes = True; p = e.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.05, .02, .01, 1); p.inputs["Emission Color"].default_value = (1., .30, .075, 1)
glow = p.inputs["Emission Strength"]
lathe("core", [(0, .75), (.28, .75), (.30, .8)]+[(.30, .8+2.7*i/8) for i in range(9)]+[(.28, 3.56), (.2, 3.6), (0, 3.61)], e, 128)
lathe("lid", [(0, 4.14), (.95, 4.14), (.98, 4.17), (.98, 4.28), (.95, 4.31), (0, 4.31)], alu, 256)
# neighbours that catch the light
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=.62, location=(1.75, -1.0, .62)); o = bpy.context.object; o.data.materials.append(cream); bpy.ops.object.shade_smooth()
slab("block", 1.5, 1.5, 0, 2.5, .12, cream, .04).location = (-2.1, .7, 0)
sweep(stone(c0="#CDBBA5", c1="#B9A58D", scale=1., bump=.003), 14, 7, 160, -30); world("#C9A882", .10); C = (0, 0, 2)
softbox("back", (-6, 12, 9), C, 9, 9, .5, falloff=.9).visible_diffuse = False; softbox("rim", (9, 4, 6), C, 1.6, 9, 2., (1, .93, .85), .4); wash((-4, -4, 13), C, 7, 220)
def state(i):
    t = i/(F0-1); en = .5*t+.5*ss(t); glow.default_value = .55*2**ev(i); glow.keyframe_insert("default_value", frame=i)
    if SHOT == "ramp": camera(lerp((-1.6, -14.5, 3.4), (1.2, -13.4, 3.0), en), (0, 0, 2.05), 62, 7, (0, -.9, 2.2))
    else: camera(lerp((2.3, -6.6, 3.9), (.9, -6.6, 3.6), en), (.15, 0, 2.7), 70, 6, (0, -.95, 2.8))
    return []
def anchors(i): return {"core": (0, -.95, 2.4), "ball": (1.75, -1.6, .7)}
render_setup(W, H, int(SPP), .5, 0.); sc.cycles.transmission_bounces = 8; sc.cycles.sample_clamp_indirect = 0
tr = bake(F0, state, anchors); A, S = OUT+"_agx", OUT+"_std"; [os.makedirs(d, exist_ok=True) for d in (A, S)]; json.dump(tr, open(f"{A}/track.json", "w"))
for i in range(F0) if FR == "all" else [int(v) for v in FR.split(",")]:
    if os.path.exists(f"{A}/{i:04d}.png"): continue
    sc.frame_set(i); bpy.ops.render.render(); im = bpy.data.images["Render Result"]
    for d, v in ((S, 'Standard'), (A, 'AgX')):
        sc.view_settings.look = 'None'; sc.view_settings.view_transform = v; im.save_render(os.path.abspath(f"{d}/{i:04d}.part.png"), scene=sc); os.replace(f"{d}/{i:04d}.part.png", f"{d}/{i:04d}.png")
    print("FRAME", i, flush=True)
