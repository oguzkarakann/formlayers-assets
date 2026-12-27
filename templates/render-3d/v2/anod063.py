"""Anodizing. blender -b -P anod063.py -- <layer|cap> <WxH> <spp> <frames> <outdir>
layer: schematic half-section of the oxide with open pores that fill with dye, then get sealed. cap: bare part turns copper."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"layer": 132, "cap": 78}[SHOT]
sweep(stone(scale=1., bump=.003), 18, 9, 160, -40); world(power=.3); C = (0, 0, 1.4); moving = []
softbox("back", (-3, 17, 13), C, 22, 12, 4.4, falloff=.95); softbox("key", (-11, -6, 11), C, 7, 7, 13, (1, .94, .86), .6); softbox("rim", (13, 3, 5), C, 3, 11, 10, (1, .9, .8), .5); wash((-2, 2, 22), (0, 8, 0), 16, 5200); flag((4, -13, 6), C, 11, 5)
if SHOT == "layer":
    BX, BY, HA, HO = 4.4, 2.6, 1.7, 2.1; PR = .235; DX = .80; DY = DX*math.sqrt(3)/2
    s = Mat("alu", "#A39E97", 1.); g = s.noise(1., 5., (1.2, 1.2, 40)); alu = s.rough(s.remap(g, .26, .4)).bump(g, .002).m
    def poly(o, w, ang=30):
        md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = 4; md.limit_method = 'ANGLE'; md.angle_limit = math.radians(50); md.harden_normals = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); return o
    def box(n, x0, x1, y0, y1, z0, z1, m): return obj(n, [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
    poly(box("base", -BX/2, BX/2, -BY/2, BY/2, 0, HA, alu), .03)
    s = Mat("ox", "#EDE4D8", 0., .3, Subsurface_Weight=.35, Coat_Weight=.25); s.p.inputs["Subsurface Radius"].default_value = (.25, .16, .1); s.rough(s.remap(s.noise(9, 4.), .26, .4)); ox = s.m
    cen = [((k-(5-1)/2+(.5 if r % 2 else 0)-.25)*DX, -BY/2+r*DY) for r in range(4) for k in range(5)]
    def cyl(x, y, r, z0, z1, m, N=64): o = lathe("c", [(0, z0), (r, z0), (r, z1), (0, z1)], m, N); o.data.transform(__import__("mathutils").Matrix.Translation((x, y, 0))); return o
    oxide = box("oxide", -BX/2, BX/2, -BY/2, BY/2, 0, HO, ox); cut(oxide, *[cyl(x, y, PR, .16, HO+1, ox) for x, y in cen]); poly(oxide, .018); oxide.location.z = HA+.002
    dye = Mat("dye", "#A85826", 0., .16, Coat_Weight=.6, Subsurface_Weight=.1); cols = []
    def half(x, y, r, h, m):                         # dye column, cut flush with the front face
        fr = abs(y+BY/2) < 1e-6; V = []; N = 48; A = [math.pi*k/N for k in range(N+1)] if fr else [TAU*k/N for k in range(N)]
        V = [(x+r*math.cos(t), y+r*math.sin(t)+(.012 if fr else 0), z) for z in (0, h) for t in A]; n = len(A)
        return obj("dye", V, [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[tuple(range(n))[::-1], tuple(range(n, 2*n))], m, 40)
    for x, y in cen: o = half(x, y, PR-.006, 1., dye.m); o.location.z = HA+.165; cols.append(o)
    seal = box("seal", -BX/2, BX/2, -BY/2, BY/2, 0, .13, ox); poly(seal, .018)
    def state(i):
        t = i/(F0-1); e = .4*t+.6*ss(t); g_ = .06+.94*smoother((i-4)/40); oxide.scale = (1, 1, g_); oxide.keyframe_insert("scale", frame=i); mv = []
        for k, (o, (x, y)) in enumerate(zip(cols, cen)):
            q = smoother((i-50-5*((k*7) % 5))/30); o.scale = (1, 1, max(.001, q*(HO-.175))); o.hide_render = q <= 0; o.keyframe_insert("scale", frame=i); o.keyframe_insert("hide_render", frame=i)
        q = smoother((i-100)/18); seal.location.z = HA+HO+.004+1.5*(1-q); seal.hide_render = i < 98; seal.keyframe_insert("hide_render", frame=i)
        camera(lerp((-5.4, -10.4, 7.6), (-2.6, -11.2, 6.2), e), lerp((0, -.3, 2.05), (0, -.3, 2.35), e), lerp(47, 50, e), 13, (0, -BY/2, 2.6)); return [seal]
    def anchors(i): 
        g_ = .06+.94*smoother((i-4)/40); return {"alu": (1.7, -BY/2, .8), "ox": (BX/2-.12, -BY/2, HA+.5*HO*g_), "pore": (cen[1][0], -BY/2, HA+1.2), "seal": (1.6, -BY/2, HA+HO+.06)}
else:
    def knurl(t, r, z): return r-.028*(abs(math.sin(t*36))**.7)*max(0, min(1, (z-.32)/.05, (1.42-z)/.05)) if r > 1.4 else r
    prof = [(0, .0), (1.44, .0), (1.5, .06), (1.5, .3)]+[(1.5, .3+1.14*k/160) for k in range(1, 161)]+[(1.5, 1.68), (1.42, 1.76), (1.12, 1.76), (1.08, 1.72), (1.05, 1.62), (0, 1.62)]
    s = Mat("ano", "#CFCBC5", 1.); r_ = s.node("SeparateXYZ", {0: s.co}); g = s.noise(75, 3.); s.rough(s.remap(g, .19, .28)).bump(g, .0006)
    front = s.node("Value"); f = s.node("MapRange", {"Value": s.math('ADD', r_.outputs[2], s.math('MULTIPLY', s.noise(3, 3.), .12)), "From Max": .0, "From Min": .1}); 
    s.nt.links.new(front.outputs[0], f.inputs["From Min"]); s.nt.links.new(s.math('ADD', front.outputs[0], .10), f.inputs["From Max"])
    mx = s.node("Mix", data_type='RGBA'); s.nt.links.new(f.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = hexc("#B4602F"); mx.inputs[7].default_value = hexc("#CFCBC5"); s.nt.links.new(mx.outputs[2], s.p.inputs["Base Color"])
    a_ = lathe("cap", prof, s.m, 1440, knurl, 40); a_.location = (.55, -.5, 0); s2 = Mat("bare", "#CFCBC5", 1.); g = s2.noise(75, 3.); s2.rough(s2.remap(g, .24, .34)).bump(g, .0006); b_ = lathe("bare", prof, s2.m, 1440, knurl, 40); b_.location = (-1.75, 1.9, 0)
    def state(i):
        t = i/(F0-1); e = .4*t+.6*ss(t); v = front.outputs[0]; v.default_value = -.2+2.2*smoother((i-6)/46); v.keyframe_insert("default_value", frame=i)
        camera(lerp((3.4, -9.2, 5.4), (.6, -9.4, 4.4), e), lerp((.0, 0, 1.0), (.05, 0, 1.05), e), lerp(49, 53, e), 9, (.4, -1.9, 1.2)); return []
    def anchors(i): return {"dyed": (1.7, -1.4, 1.5), "bare": (-2.2, .8, 1.76)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
