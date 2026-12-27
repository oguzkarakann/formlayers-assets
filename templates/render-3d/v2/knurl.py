"""Diamond-knurled knob still. blender -b -P knurl.py -- <WxH> <spp> <out.png>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
RES, SPP, OUT = args(); W, H = map(int, RES.split("x")); OUT = os.path.abspath(OUT)
R, NT, Z0, Z1 = 2.1, 84, .62, 1.86; PZ = TAU*R/NT*1.05; DP = .058
def tri(x): return 1-abs(2*(x % 1.)-1)
def mod(t, r, z):
    if abs(r-R) > 1e-6 or not Z0 < z < Z1: return r
    a = NT*t/TAU; k = min(1, (z-Z0)/.05, (Z1-z)/.05); h = min(tri(a+z/PZ/1.), tri(a-z/PZ/1.))
    return r-DP*(1-min(h*1.12, 1))*k-DP*(1-k)*.9
rows = [(R, Z0+(Z1-Z0)*i/200) for i in range(201)]
def turned(name, col, k=60., r=(.18, .3), d=.0007):
    s = Mat(name, col, 1.); x = s.node("SeparateXYZ", {0: s.co}).outputs
    q = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', x[0], x[0]), s.math('MULTIPLY', x[1], x[1])))
    n = s.node("TexNoise", {"W": s.math('MULTIPLY', s.math('ADD', q, s.math('MULTIPLY', x[2], 1.3)), k), "Detail": 4.}, noise_dimensions='1D').outputs[0]
    return s.rough(s.remap(n, *r)).bump(n, d).m
alu = turned("alu", "#D4D0CA"); kn = satin("kn", "#CFCBC5", (.2, .3), grain=0.); cu = turned("cu", "#B96F42", 50., (.12, .22), .0004)
lathe("knurl", [(R-DP-.02, Z0-.02)]+rows+[(R-DP-.02, Z1+.02)], kn, NT*16, mod, 24)
lathe("cap", [(R-DP-.03, Z1-.05), (R-DP-.03, Z1+.05), (R-DP-.01, Z1+.07), (R-DP-.01, Z1+.15), (R-.14, Z1+.24), (R-.17, Z1+.25), (.95, Z1+.25), (.90, Z1+.235), (.82, Z1+.17), (.4, Z1+.13), (0, Z1+.12)], alu, 512, None, 22)
lathe("ring", [(R-.12, .36), (R-.02, .36), (R+.0, .38), (R+.0, .54), (R-.02, .56), (R-.12, .56)], cu, 512)
lathe("neck", [(R-.13, .3), (R-.13, .64)], kn, 512)
lathe("foot", [(0, 0), (R+.16, 0), (R+.2, .035), (R+.2, .24), (R+.15, .30), (0, .30)], alu, 512)
bpy.context.view_layer.update()
sweep(stone(scale=1., bump=.003), 14, 8, 80, -40); world(power=.22); C = (0, 0, 1.1)
softbox("back", (-3, 14, 10), C, 14, 9, 4.6, falloff=.95); softbox("rake", (-12, -3.5, 3.6), C, 2.2, 7, 34, (1, .93, .85), .5); softbox("rim", (11, 3, 5), C, 2, 9, 13, (1, .9, .8), .4)
flag((4, -10, 4), C, 7, 7); wash((-2, 3, 18), (0, 8, 0), 14, 3000)
camera((3.0, -9.4, 5.6), (.25, -.1, 1.05), 80, 9, (-.1, -2.1, 1.4))
render_setup(W, H, int(SPP), 0, float(os.environ.get("EXPO", "0"))); sc.cycles.adaptive_threshold = .01
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
