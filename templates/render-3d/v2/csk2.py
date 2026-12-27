"""Countersink vs counterbore, v2. blender -b -P csk2.py -- <shot> <WxH> <spp> <frames: all | a,b,c | still> <outdir>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x"))
SEC = SHOT == "sec"
# M6-like, in cm
P = .12; R = .30; X = .98; TP = 1.1; TB = 1.3; Z0 = 0.; ZM = TB; ZT = TB+TP     # base plate, joint, top
RC = .62; HC = .34; RK = .5; HK = .56; DB = .60
alu = brushed("alu", "#CFCBC5"); alu_cut = brushed("alu_cut", "#D8D4CE", (.3, .42), 'x', .0004)
base = satin("base", "#3A281E", (.34, .46), 0., Coat_Weight=.15); base_cut = satin("base_cut", "#5B4030", (.4, .5), 0.)
cu = satin("cu", "#B06A40", (.17, .27)); cu_hex = satin("cu_hex", "#A4643C", (.28, .36))
def turned():
    s = Mat("turned", "#D9D5CF", 1.); xyz = s.node("SeparateXYZ", {0: s.co}).outputs
    dx = s.math('SUBTRACT', s.math('ABSOLUTE', xyz[0]), X); rr = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', dx, dx), s.math('MULTIPLY', xyz[1], xyz[1])))
    q = s.math('ADD', rr, s.math('MULTIPLY', xyz[2], 1.37)); n = s.node("TexNoise", {"W": s.math('MULTIPLY', q, 42.), "Detail": 3.}, noise_dimensions='1D').outputs[0]
    return s.rough(s.remap(n, .2, .34)).bump(n, .0012).m
tm = turned()
# plates
top = slab("top", 4.5, 2.9, ZM, ZT, .45, alu); bot = slab("bot", 4.5, 2.9, Z0, ZM-.004, .45, base)
RH = .335
c1 = lathe("c1", [(0, ZM-.2), (RH, ZM-.2), (RH, ZT-(RC-RH)-.012), (RC, ZT-.012), (RC+.03, ZT+.018), (RC+.03, ZT+.3), (0, ZT+.3)], tm); c1.location.x = -X
c2 = lathe("c2", [(0, ZM-.2), (RH, ZM-.2), (RH, ZT-DB-.02), (RH+.02, ZT-DB), (RK+.045, ZT-DB), (RK+.045, ZT-.03), (RK+.095, ZT+.02), (RK+.095, ZT+.3), (0, ZT+.3)], tm); c2.location.x = X
cut(top, c1, c2)
# tapped holes: same helix as the seated screws, 0.05 mm clearance. LEN = screw tip depth below the joint
Tip1 = ZM-.86; Tip2 = ZM-.86
t1 = thread("t1", R, P, Tip1-.14, ZM+.2, base_cut, grow=.006); t1.location.x = -X
t2 = thread("t2", R, P, Tip2-.14, ZM+.2, base_cut, grow=.006); t2.location.x = X
# match the helix phase of the screw above it
for o, tip in ((t1, Tip1), (t2, Tip2)):
    o.rotation_euler.z = -TAU*.14/P
bpy.context.view_layer.update(); cut(bot, t1, t2)
if SEC:
    for o, m in ((top, alu_cut), (bot, base_cut)):
        cut(o, obj("k", [(x, y, z) for x in (-9, 9) for y in (-9, 0) for z in (-1, 9)], [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m))
# screws, origin at the plate surface when seated
def socket(o, af, depth, zt):
    r = af/2/math.cos(math.pi/6)
    cut(o, prism("hx", r, zt-depth, zt+.2, 6, cu_hex, math.pi/6), lathe("hc", [(0, zt-.05-.0), (af/2-.01, zt-.05), (r+.06, zt+.03), (r+.06, zt+.2), (0, zt+.2)], cu, 192))
def screw(head, tip, x, name):
    th = thread(name+"t", R, P, tip-ZT, -HC+.02 if name == "a" else -DB+.05, cu)
    for o in (head, th): o.location = (x, 0, ZT)
    return [head, th]
h1 = lathe("h1", [(0, -.004), (RC-.035, -.004), (RC-.022, -.009), (RC-.012, -.022), (RC-.014, -.034), (R-.0, -HC), (0, -HC)], cu, 384)
socket(h1, .40, .22, -.004)
NK = 60
def kn(t, r, z):
    if r < RK-.004: return r
    u = (t*NK/TAU) % 1.; return r-.026*(1-abs(2*u-1))
zt = -DB+HK
h2 = lathe("h2", [(0, zt), (RK-.075, zt), (RK-.045, zt-.010), (RK-.026, zt-.032), (RK-.0245, zt-.05), (RK, zt-.075), (RK, zt-.2), (RK, -DB+.09), (RK-.025, -DB+.06), (RK-.03, -DB+.012), (RK-.045, -DB+.002), (0, -DB+.002)], cu, NK*8, kn, 28)
socket(h2, .5, .30, zt)
A = screw(h1, Tip1, -X, "a"); B = screw(h2, Tip2, X, "b")
def pose(S, x, turns, lift=0.):      # right-handed: 'turns' above seated, 'lift' = extra straight pull
    for o in S: o.location = (x, 0, ZT+turns*P+lift); o.rotation_euler = (0, 0, turns*TAU)
# set
sweep(stone())
world(power=.22)
C = (0, 0, ZT)
back = softbox("back", (-3, 21, 17), C, 26, 15, 5.2, falloff=.95)
key = softbox("key", (-15, -5, 14), C, 9, 9, 13, (1, .93, .85), .6)
rim = softbox("rim", (15, 7, 6), C, 2.2, 14, 16, (1, .9, .8), .4)
wash((-2, 2, 26), (0, 9, 0), 20, 9000)
if SEC: softbox("front", (-7, -20, 7), (0, 0, 1.4), 12, 10, 1.7, falloff=.8); wash((6, -16, 9), (0, 0, 1.2), 6, 1300)
if not SEC: flag((3, -12, 9), C, 16, 7)
flag((12, -6, 4), C, 5, 10)
F0 = {"cone": 78, "step": 66, "sec": 126, "hero": 72, "still": 1}[SHOT]
def drive(i, plunge, spin, start, turns):     # frames: straight drop, then screwing home
    if i < plunge: return turns, start*(1-smoother(i/plunge))
    t = (i-plunge)/spin; t = max(0, min(1, t)); return turns*(1-(t*1.25 if t < .6 else 1-(1-t)**2*(.25/.16))), 0.
def state(i):
    t = i/(F0-1); e = .5*t+.5*ss(t); mv = A+B
    if SHOT == "cone":
        a = drive(i, 14, 46, 2.2, 3.); pose(A, -X, *a); pose(B, X, 3.2, 3.)
        camera(lerp((-3.63, -7.4, 6.9), (-2.33, -6.6, 7.3), e), lerp((-1.03, .05, ZT+.12), (-.95, .0, ZT-.02), e), 100, 20, (-X, -.15, ZT))
    elif SHOT == "step":
        a = drive(i, 13, 40, 2.2, 3.); pose(B, X, *a); pose(A, -X, 0)
        camera(lerp((3.33, -7.0, 7.3), (2.23, -6.3, 7.8), e), lerp((1.03, .02, ZT+.1), (.95, .0, ZT-.05), e), 100, 20, (X, -.15, ZT))
    elif SHOT == "sec":
        a = drive(i-4, 0.001, 88, 0, 4.6); pose(A, -X, max(0, a[0])); pose(B, X, max(0, a[0]))
        camera(lerp((3.4, -16.5, 6.2), (-.9, -16.8, 4.0), smoother(t)*.8+.2*t), lerp((0, 0, 1.75), (0, 0, 1.45), e), lerp(68., 74., e), 22, (0, -.1, 1.8))
    else:
        pose(A, -X, 0); pose(B, X, 0)
        camera(lerp((5.6, -11.5, 9.4), (3.9, -12.2, 9.0), e), (.0, .0, ZT-.55), lerp(66., 70., e), 18, (.1, -.3, ZT))
        back.location.x = lerp(-13, 6, ss(t)) if SHOT == "hero" else 0; aim(back, C); mv = mv+[back]
    return mv
def anchors(i):
    return {"A": (-X, 0, ZT), "B": (X, 0, ZT), "Al": (-X-RC, 0, ZT), "Ar": (-X+RC, 0, ZT), "Bl": (X-RK, 0, ZT), "Br": (X+RK, 0, ZT),
            "cone": (-X-.5, 0, ZT-.2), "stepc": (X+RK+.04, 0, ZT-DB), "thr": (X+R, 0, ZM-.4), "joint": (2.25, 0, ZM), "ta": (-X-R, 0, ZM-.45)}
render_setup(W, H, SPP and int(SPP), .5 if SHOT != "still" else 0, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
if os.environ.get("BLEND"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["BLEND"])
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
