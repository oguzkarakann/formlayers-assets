"""Rule of thirds. blender -b -P thirds066.py -- <pan|cap> <WxH> <spp> <frames> <outdir>
Lens shift puts the bottle exactly on the drawn grid: centre, then left line, then the cap on an intersection."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"pan": 132, "cap": 66}[SHOT]
alu = brushed("alu", "#D0CCC6", (.2, .32), 'z'); s = Mat("cu", "#B8683A", 1.); cu = s.rough(s.remap(s.noise(4, 5.), .12, .2)).m; dk = satin("dk", "#2E211A", (.4, .55), 0.)
def arc(cx, cz, r, a0, a1, n=20): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*k/n)), cz+r*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
lathe("body", [(0, .0), (.9, 0)]+arc(.92, .10, .10, -90, 0, 10)+[(1.02, z/10) for z in range(2, 37)]+arc(.52, 3.7, .5, 0, 80, 24)+[(.55, 4.24), (.50, 4.30), (.48, 4.4), (.48, 4.52), (0, 4.52)], alu)
lathe("gasket", [(.3, 4.46), (.55, 4.46), (.56, 4.48), (.56, 4.54), (.55, 4.56), (.3, 4.56)], dk)
CZ = 4.57
def knurl(t, r, z): return r-.018*(abs(math.sin(t*30))**.7)*max(0, min(1, (z-CZ-.16)/.04, (CZ+.72-z)/.04)) if r > .6 else r
lathe("cap", [(0, CZ), (.62, CZ)]+arc(.62, CZ+.04, .04, -90, 0, 6)+[(.66, CZ+.06+.8*k/160) for k in range(161)]+arc(.60, CZ+.88, .06, 0, 90, 10)+[(.36, CZ+.94), (.33, CZ+.90), (0, CZ+.90)], cu, 1080, knurl, 40)
A = Vector((0, 0, CZ+.5)); sweep(stone(scale=.8, bump=.004), 16, 9, 160, -40); world(power=.3); C = (0, 0, 2.5)
softbox("back", (-3, 17, 13), C, 22, 12, 4.4, falloff=.95); softbox("key", (-11, -6, 11), C, 6, 8, 14, (1, .94, .86), .6); softbox("rim", (12, 3, 6), C, 2.4, 12, 13, (1, .9, .8), .5); wash((-2, 2, 22), (0, 8, 0), 16, 5200); flag((4, -14, 6), C, 11, 8)
def put(p, x, y):                                    # shift the lens until point p lands on screen position x, y (0..1, from top left)
    cam.shift_x = cam.shift_y = 0; bpy.context.view_layer.update(); q = world_to_camera_view(sc, camo, Vector(p)); cam.shift_x = (q.x-x)*W/H; cam.shift_y = q.y-(1-y)
    cam.keyframe_insert("shift_x", frame=cur); cam.keyframe_insert("shift_y", frame=cur)
def state(i):
    global cur; cur = i; t = i/(F0-1); e = .4*t+.6*ss(t)
    a, b = smoother((i-28)/26), smoother((i-66)/26)
    if SHOT == "pan": camera(lerp((-1.6, -17, 3.6), (1.8, -17, 4.2), e), (0, 0, 2.6), lerp(47, 50, e), 11, (0, -1, 3)); put(A, .5-a/6, .50-b/6)
    else: camera(lerp((-2.6, -7.6, 6.4), (.4, -7.8, 6.6), e), (0, 0, 4.5), lerp(52, 56, e), 6.3, (0, -.6, CZ+.5)); put(A, 2/3, 1/3)
    return []
def anchors(i): return {"cap": tuple(A)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
