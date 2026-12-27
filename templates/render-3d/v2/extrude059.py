"""Aluminium extrusion. blender -b -P extrude059.py -- <push|cut> <WxH> <spp> <frames> <outdir>
Billet and profile keep the same volume: the profile travels faster by the ratio of the two cross-section areas."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"push": 114, "cut": 84}[SHOT]
def fillet(P, seg=5):                                # P: (y, z, radius) corners, counter-clockwise
    Q = []; n = len(P)
    for k, (y, z, r) in enumerate(P):
        p = Vector((y, z)); a = (Vector(P[k-1][:2])-p).normalized(); b = (Vector(P[(k+1) % n][:2])-p).normalized()
        if r <= 0: Q.append(tuple(p)); continue
        h = math.acos(max(-1, min(1, a.dot(b))))/2; d = r/math.tan(h); c = p+(a+b).normalized()*(r/math.sin(h))
        s, e = p+a*d-c, p+b*d-c; t0 = math.atan2(s.y, s.x); dt = (math.atan2(e.y, e.x)-t0+math.pi) % TAU-math.pi
        Q += [(c.x+r*math.cos(t0+dt*j/seg), c.y+r*math.sin(t0+dt*j/seg)) for j in range(seg+1)]
    return Q
# section: five fins on a base with two feet
hw, zb, zf, zt, ft = 1.2, -.72, -.36, .84, .17
P = [(-hw, zb-.16, .05), (-hw+.34, zb-.16, .05), (-hw+.34, zb, .05), (hw-.34, zb, .05), (hw-.34, zb-.16, .05), (hw, zb-.16, .05)]
for k in range(5):
    y = hw-ft/2-k*(2*hw-ft)/4; z1 = zt-.13*abs(k-2)**1.3
    P += ([(y+ft/2, zf, .07)] if k else [])+[(y+ft/2, z1, .07), (y-ft/2, z1, .07)]+([(y-ft/2, zf, .07)] if k < 4 else [])
SEC = fillet(P); n = len(SEC)
AREA = abs(sum(SEC[k-1][0]*SEC[k][1]-SEC[k][0]*SEC[k-1][1] for k in range(n)))/2
def bar(name, x0, x1, m, end=None, ch=.012, grow=1.):
    st = [(x0, 1-ch), (x0+ch, 1.), (x1-ch, 1.), (x1, 1-ch)]
    V = [(x, y*s*grow, z*s*grow) for x, s in st for y, z in SEC]
    o = obj(name, V, [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(3) for k in range(n)]+[tuple(range(n))[::-1], tuple(3*n+k for k in range(n))], m, 32)
    if end:
        o.data.materials.append(end)
        for f in o.data.polygons:
            if abs(f.normal.x) > .99: f.material_index = 1
    return o
def xlathe(name, prof, m, N=192):
    o = lathe(name, prof, m, N); o.data.transform(__import__("mathutils").Matrix.Rotation(math.pi/2, 4, 'Y')); o.data.update(); return o
def alum(name, hot=False):
    s = Mat(name, "#D2CEC8", 1.); g = s.noise(1., 5., (.35, 55, 55)); s.rough(s.remap(g, .2, .34)).bump(g, .0009)
    if hot:                                          # copper tint at the die, fading as the metal cools
        x = s.node("SeparateXYZ", {0: s.node("NewGeometry").outputs["Position"]}).outputs[0]
        s.tint(s.math('ADD', x, s.math('MULTIPLY', s.noise(1.5, 3.), .5)), "#C06A38", "#D2CEC8", .7, 5.2)
    return s.m
s = Mat("sawn", "#DAD6D0", 1.); g = s.noise(1., 4., (1, 3, 85)); endm = s.rough(s.remap(g, .24, .4)).bump(g, .0015).m
steel = brushed("steel", "#8F8A84", (.26, .4)); dark = satin("dark", "#5E5651", (.24, .36)); cu = satin("cu", "#BC6C3E", (.26, .4), grain=.002)
R = 1.75; RATIO = math.pi*R*R/AREA; print("extrusion ratio", round(RATIO, 2))
moving = []
if SHOT == "push":
    die = slab("die", 5.6, 5.6, -.55, .55, .45, steel, .06); die.data.transform(__import__("mathutils").Matrix.Rotation(math.pi/2, 4, 'Y')); die.data.update()
    cut(die, bar("k", -2, 2, dark, grow=1.012))
    tube = xlathe("tube", [(R+.02, -7.4), (2.42, -7.4), (2.5, -7.32), (2.5, -.58), (R+.02, -.58), (R+.02, -7.4)], steel)
    b = obj("b", [(x, y, z) for z in (-.25, 4) for x, y in ((-9, -4), (1, -4), (1, .35), (-9, .35))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], dark); cut(tube, b)
    billet = xlathe("billet", [(0, -1), (R-.05, -1), (R, -.95), (R, -.0), (0, 0)], cu); billet.location.x = -.56
    ram = xlathe("ram", [(0, -9), (R-.12, -9), (R-.12, -.5), (R-.02, -.46), (R-.02, -.05), (R-.06, 0), (0, 0)], dark)
    prof = bar("prof", -9, 0, alum("alum", True), endm); moving = [prof, ram, billet]; Z0 = -2.8
else:
    CUTS = [0, 1.1, 2.9, 5.7, 10.2]; am = alum("alum"); moving = [bar(f"p{k}", -b_, -a, am, endm) for k, (a, b_) in enumerate(zip(CUTS, CUTS[1:]))]; Z0 = zb-.16
sweep(stone(scale=1., bump=.003), 16, 9, 220, -40).location.z = Z0; world(power=.3); C = (0, 0, 0)
softbox("back", (-3, 17, 12), C, 22, 12, 4.4, falloff=.95); softbox("key", (-9, -8, 11), C, 7, 7, 13, (1, .94, .86), .6); softbox("side", (14, -3, 6), C, 5, 9, 7, (1, .93, .85), .6); wash((-2, 2, 22), (0, 8, 0), 16, 5200); flag((5, -13, 5), C, 10, 4)
def state(i):
    t = i/(F0-1); e = .35*t+.65*ss(t)
    if SHOT == "push":
        q = .12*t+.88*smoother((i+6)/(F0+4)); d = 1.2*q; L = 4.6-d
        prof.location.x = .62+d*RATIO; ram.location.x = -.56-L; billet.scale = (L, 1, 1); billet.keyframe_insert("scale", frame=i)
        camera(lerp((11.5, -13.5, 6.8), (16.6, -10.6, 7.2), e), lerp((-1.2, 0, .1), (2.2, 0, -.1), e), lerp(52, 50, e), 14, lerp((.6, -1, 0), (4.2, -.8, 0), e))
    else:
        for k, o in enumerate(moving): o.location = (1.2-.62*sum(smoother((i-8-9*j)/34) for j in range(k)), 0, 0)
        for o in moving: o.location.x += .3*smoother(i/70)
        camera(lerp((8.6, -4.6, 3.2), (9.2, -8.4, 8.6), e), lerp((.5, 0, -.1), (-2.1, 0, -.5), e), lerp(66, 45, e), lerp(9, 13, e), lerp((1.2, -.2, .1), (-.4, -.4, .3), e))
    return moving
def anchors(i):
    if SHOT == "push": return {"billet": (-2.2, -1.2, 1.1), "die": (.55, -2.2, 2.4), "end": (prof.location.x, -hw, .3)}
    return {"sec": (moving[0].location.x, 0, zt), **{f"p{k}": (moving[k].location.x-(CUTS[k]+CUTS[k+1])/2, 0, zt) for k in range(4)}}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
