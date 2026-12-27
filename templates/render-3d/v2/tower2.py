"""Sullivan: base, shaft, capital. blender -b -P tower2.py -- <build|top> <WxH> <spp> <frames> <outdir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"build": 126, "top": 66}[SHOT]
def cream(name, c="#EADFCD", r=.6):
    s = Mat(name, c, 0., r); g = s.noise(24, 6.); return s.rough(s.remap(g, r-.08, r+.08)).bump(g, .0025).m
stone_m = cream("body"); glass = satin("glass", "#241913", (.08, .16), 0., Coat_Weight=.4); cu = satin("cu", "#B06A40", (.16, .26), grain=0.); alu = brushed("alu", "#CFCBC5", (.24, .36))
LX, LY, NX, NY = 2.6, 1.9, 6, 4                    # plan and number of bays
class Boxes:
    """Many boxes in one mesh, one material each, softened with a small bevel."""
    def __init__(s): s.V, s.F, s.M = [], [], []
    def add(s, x0, x1, y0, y1, z0, z1, m):
        b = len(s.V); s.V += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        s.F += [tuple(b+i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; s.M += [m]*6
    def make(s, name, mats, bev=.012):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); [me.materials.append(m) for m in mats]
        for p, m in zip(me.polygons, s.M): p.material_index = m
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
        md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 3; md.harden_normals = True
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False); return o
def ring(B, h0, h1, w, out, m, nx=NX, ny=NY, corner=1.7):
    """Vertical piers around the plan; corners are heavier."""
    for ax, L, D, n in ((0, LX, LY, nx), (1, LY, LX, ny)):
        for k in range(n+1):
            c = -L/2+L*k/n; ww = w*(corner if k in (0, n) else 1); a, b = c-ww/2, c+ww/2
            if k == 0: a, b = -L/2-out, -L/2+ww
            if k == n: a, b = L/2-ww, L/2+out
            if ax and k in (0, n): continue            # the long side already carries the corner pier
            for sgn in (-1, 1):
                d0, d1 = sorted((sgn*(D/2-(ww if k in (0, n) else .16)), sgn*(D/2+out)))
                B.add(*((a, b, d0, d1) if ax == 0 else (d0, d1, a, b)), h0, h1, m)
mats = [stone_m, glass, alu, cu]; X, Y = LX/2, LY/2
parts = []                                           # (object, resting z)
b = Boxes(); b.add(-X-.22, X+.22, -Y-.22, Y+.22, 0, .12, 0); b.add(-X+.12, X-.12, -Y+.12, Y-.12, .1, 1.3, 1); ring(b, .12, 1.16, .2, .06, 0, 3, 2, 1.5); b.add(-X-.1, X+.1, -Y-.1, Y+.1, 1.14, 1.3, 0)
parts.append((b.make("base", mats, .016), 0))
TH, NT = .40, 11
t = Boxes(); t.add(-X+.12, X-.12, -Y+.12, Y-.12, 0, TH, 1); t.add(-X+.05, X-.05, -Y+.05, Y-.05, TH-.13, TH, 2); ring(t, 0, TH-.003, .13, .04, 0)
for k in range(NX):                                  # slim mullion in every bay
    x = -X+LX*(k+.5)/NX; [t.add(x-.018, x+.018, s*Y-(.12 if s > 0 else -.06), s*Y-(.06 if s > 0 else -.12), 0, TH-.13, 2) for s in (-1, 1)]
tier = t.make("tier", mats, .009)
for k in range(NT):
    o = tier if k == 0 else tier.copy()
    if k: sc.collection.objects.link(o)
    parts.append((o, 1.3+k*TH))
ZA = 1.3+NT*TH
a = Boxes(); a.add(-X-.05, X+.05, -Y-.05, Y+.05, 0, .10, 0); a.add(-X-.03, X+.03, -Y-.03, Y+.03, .10, .20, 3); a.add(-X+.06, X-.06, -Y+.06, Y-.06, .2, .8, 1); ring(a, .2, .74, .24, .05, 0, NX, NY, 1.2); a.add(-X-.05, X+.05, -Y-.05, Y+.05, .70, .84, 0)
a.add(-X-.30, X+.30, -Y-.30, Y+.30, .84, .94, 0); a.add(-X-.36, X+.36, -Y-.36, Y+.36, .94, 1.03, 3); a.add(-X-.1, X+.1, -Y-.1, Y+.1, 1.03, 1.1, 0)
parts.append((a.make("attic", mats, .012), ZA))
sweep(stone(scale=1., bump=.003), 14, 9, 220, -40); world(power=.3); C = (0, 0, 3.2)
softbox("back", (-6, 17, 12), C, 16, 14, 3.2, falloff=.9); key = softbox("key", (-13, -7, 11), C, 5.5, 5.5, 30, (1, .92, .83), .5); key.visible_shadow = False
softbox("rim", (13, 6, 6), C, 2, 14, 10, (1, .9, .8), .4); wash((2, 2, 26), (0, 8, 0), 18, 6500)
def land(k): return 4 if k == 0 else (12+k*5 if k <= NT else 12+NT*5+12)
def state(i):
    t = i/(F0-1); mv = []
    if SHOT == "build":
        for k, (o, z) in enumerate(parts):
            q = (i-land(k)+9)/9; o.location = (0, 0, z+(7.5*(1-min(1, q))**2 if q > 0 else 20) if k else z); mv.append(o)
        e = smoother(t); r = math.radians(lerp(-62, -40, e)); d = lerp(13.5, 17.5, smoother(t*1.15))
        camera((d*math.cos(r), d*math.sin(r), lerp(1.5, 2.6, e)), (0, 0, lerp(1.75, 3.95, smoother(t*1.2))), 56, 16, (.8, -.9, lerp(1., 4., e)))
    else:
        for o, z in parts: o.location = (0, 0, z)
        e = .4*t+.6*ss(t); camera(lerp((4.6, -7.4, 2.6), (6.0, -6.6, 5.0), e), lerp((.45, -.4, 3.5), (.2, -.2, 5.75), e), 78, 12, (1.0, -1.0, lerp(3.6, 5.8, e)))
    return mv
def anchors(i): return {"base": (X+.06, -Y-.06, .7), "shaft": (X+.04, -Y-.04, 3.6), "cap": (X+.36, -Y-.36, ZA+.98), "tier": (X*.6, -Y-.04, 4.5)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
