"""Parting line. blender -b -P part2.py -- <open|seam> <WxH> <spp> <frames> <outdir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"open": 114, "seam": 78}[SHOT]
A, B, NE = 1.85, 1.2, 3.2; ZS = .55
def ringpts(d, n=256):
    a, b = A-d, B-d; P = []
    for i in range(n):
        t = TAU*i/n; c, s_ = math.cos(t), math.sin(t); P.append((a*math.copysign(abs(c)**(2/NE), c), b*math.copysign(abs(s_)**(2/NE), s_)))
    return P
def loft(name, prof, m, ang=28):                     # prof: (inset, z) from bottom to top
    V = []; n = 256
    for d, z in prof: V += [(x, y, z) for x, y in ringpts(d, n)]
    F = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(len(prof)-1) for k in range(n)]
    return obj(name, V, F+[tuple(range(n))[::-1], tuple((len(prof)-1)*n+k for k in range(n))], m, ang)
def arc(d0, z0, d1, z1, n, convex=True):             # quarter ellipse between two profile points
    return [(d0+(d1-d0)*(1-math.cos(math.pi/2*i/n)), z0+(z1-z0)*math.sin(math.pi/2*i/n)) for i in range(n+1)]
# part A: pillow, seam across the curved side. Part B: same size, seam on a crisp edge
bot = [(d, ZS*2-z) for d, z in arc(0, ZS, .62, ZS*2, 20)][::-1]
pillow = bot[:-1]+[(0.004, ZS-.013), (-.020, ZS-.011), (-.024, ZS), (-.020, ZS+.011), (.012, ZS+.013)]+[(d+.012, z) for d, z in arc(0, ZS+.02, .62, ZS*2, 20)]
crisp = [(.30, 0), (.23, .02), (.17, .08), (.075, ZS-.02), (.07, ZS), (0, ZS), (0, ZS+.006)]+[(d, z) for d, z in arc(.012, ZS+.20, .42, ZS*2, 16)]
def plast(n, c): 
    s = Mat(n, c, 0., .4, Coat_Weight=.15, Subsurface_Weight=.12); s.p.inputs["Subsurface Radius"].default_value = (.06, .04, .025); return s.rough(s.remap(s.noise(6, 4.), .3, .42)).bump(s.noise(90, 2.), .0007).m
cream = plast("part", "#95593A"); cu = satin("pin", "#D8D4CE", (.12, .2), grain=0.); alu = brushed("alu", "#CDC9C3", (.24, .36)); pol = satin("pol", "#D8D4CE", (.07, .15), grain=0.)
moving = []
if SHOT == "open":
    k1 = loft("k1", crisp, pol); k2 = loft("k2", crisp, pol); part = loft("part", [(d+.004, z) for d, z in crisp], cream)
    T = 1.25; lo = slab("lo", 5.6, 4.2, ZS-T, ZS, .3, alu, .05); hi = slab("hi", 5.6, 4.2, ZS+.002, ZS+T, .3, alu, .05); cut(lo, k1); 
    holes = []
    for x in (-2.3, 2.3):
        for y in (-1.6, 1.6):
            pin = lathe("pin", [(0, ZS-.4), (.2, ZS-.4), (.2, ZS+.86), (.17, ZS+.95), (.12, ZS+1.0), (0, ZS+1.0)], cu, 128); pin.location = (x, y, 0)
            h = lathe("h", [(0, ZS-.2), (.215, ZS-.2), (.215, ZS+1.06), (0, ZS+1.06)], pol, 128); h.location = (x, y, 0); holes.append(h)
    bpy.context.view_layer.update(); cut(hi, k2, *holes); Z0 = ZS-T; moving = [hi, part]
else:
    a = loft("a", pillow, cream); b = loft("b", crisp, cream); a.location = (-2.15, .1, 0); b.location = (2.15, -.1, 0); a.rotation_euler.z = math.radians(8); b.rotation_euler.z = math.radians(-8); Z0 = 0
sweep(stone(scale=1., bump=.003), 14, 9, 80, -40).location.z = Z0; world(power=.3); C = (0, 0, .6)
softbox("back", (-3, 17, 13), C, 20, 12, 4.6, falloff=.95); softbox("key", (-12, -4, 10), C, 6, 6, 15, (1, .93, .85), .6); softbox("rim", (12, 5, 4), C, 2, 10, 13, (1, .9, .8), .4); wash((-2, 2, 22), (0, 8, 0), 16, 5200)
flag((3, -11, 7), C, 12, 5)
def state(i):
    t = i/(F0-1); e = .4*t+.6*ss(t)
    if SHOT == "open":
        hi.location = (0, 0, 8.5*smoother((i-10)/62)**1.25); q = smoother((i-62)/34); part.location = (0, 0, 1.15*q); part.rotation_euler = (math.radians(-7*q), math.radians(5*q), 0)
        camera(lerp((-6.4, -12.6, 5.4), (-3.4, -12.2, 7.6), e), lerp((0, 0, .75), (0, 0, .85), e), lerp(57, 62, e), 14, (-.3, -1.2, .9))
    else:
        q = smoother((i-20)/38); camera(lerp((-5.2, -7.4, 3.0), (-1.9, -7.6, 2.5), q*.86+t*.14), lerp((-1.7, 0, .55), (1.35, 0, .5), q*.94+t*.06), 62, 8, lerp((-2.4, -1.05, .6), (1.0, -1.2, .6), q))
    return moving
def anchors(i):
    if SHOT == "open": h_ = hi.location.z; return {"line": (1.0, -2.1, ZS), "hi": (2.6, -2.1, ZS+.6+h_), "part": (.5, -B, 1.0+part.location.z), "seam": (-.6, -B, ZS+part.location.z), "pin": (-2.3, -1.6, ZS+.8)}
    return {"a": (-2.0, -1.08, ZS), "b": (1.1, -1.2, ZS)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
