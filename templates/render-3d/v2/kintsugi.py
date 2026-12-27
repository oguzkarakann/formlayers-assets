"""Kintsugi bowl still. blender -b -P kintsugi.py -- <WxH> <spp> <out.png>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
RES, SPP, OUT = args(); W, H = map(int, RES.split("x")); OUT = os.path.abspath(OUT)
def warp(s, amt, sc_):      # push the coordinates around so fracture lines wander
    n = s.node("TexNoise", {"Vector": s.co, "Scale": sc_, "Detail": 5.}).outputs[1]
    v = s.node("VectorMath", {0: n, 1: (.5, .5, .5)}, operation='SUBTRACT').outputs[0]
    v = s.node("VectorMath", {0: v}, operation='SCALE'); v.inputs["Scale"].default_value = amt
    return s.node("VectorMath", {0: s.co, 1: v.outputs[0]}, operation='ADD').outputs[0]
s = Mat("glaze", "#EADFCB", 0., .3, Coat_Weight=.55, Coat_Roughness=.07)
p, nt = s.p, s.nt
def seam(w0, w1):           # 1 on the seam, 0 away from it
    vo = s.node("TexVoronoi", {"Vector": warp(s, .75, .55), "Scale": .185, "Randomness": 1.}, feature='DISTANCE_TO_EDGE').outputs[0]
    return s.remap(vo, 1, 0, w0, w1)
wob = s.remap(s.noise(1.6, 4.), .0065, .0125, .3, .7)
vo = s.node("TexVoronoi", {"Vector": warp(s, .75, .55), "Scale": .185, "Randomness": 1.}, feature='DISTANCE_TO_EDGE').outputs[0]
q = s.math('DIVIDE', vo, wob); mask = s.remap(q, 1, 0, .92, 1.06)
dome = s.math('SQRT', s.math('MAXIMUM', s.math('SUBTRACT', 1., s.math('MULTIPLY', q, q)), 0.))
spots = s.remap(s.noise(7., 2.), 0, 1, .70, .74); tone = s.remap(s.noise(.5, 6.), 0, 1)
def mix(f, a, b):
    n = s.node("Mix", data_type='RGBA')
    nt.links.new(f, n.inputs[0]) if isinstance(f, bpy.types.NodeSocket) else None
    for i, c in ((6, a), (7, b)):
        if isinstance(c, str): n.inputs[i].default_value = hexc(c)
        else: nt.links.new(c, n.inputs[i])
    return n.outputs[2]
col = mix(tone, "#EFE6D6", "#DCCDB4"); col = mix(spots, col, "#8A6242"); col = mix(mask, col, "#D79C60")
nt.links.new(col, p.inputs["Base Color"]); nt.links.new(mask, p.inputs["Metallic"])
g = s.remap(s.noise(40, 3.), .16, .28); base = s.remap(tone, .26, .42, 0, 1)
r = s.node("Mix", data_type='FLOAT'); nt.links.new(mask, r.inputs[0]); nt.links.new(base, r.inputs[2]); nt.links.new(g, r.inputs[3]); s.rough(r.outputs[0])
inv = s.math('SUBTRACT', 1., mask); nt.links.new(s.math('MULTIPLY', inv, .55), p.inputs["Coat Weight"])
s.bump(s.noise(1.4, 3.), .06); s.bump(s.noise(12, 3.), .006); s.bump(dome, .055); s.bump(s.math('MULTIPLY', mask, s.noise(30, 3.)), .008)
glaze = s.m
# profile: footed tea bowl, wall 0.45 cm, soft uneven rim
out = [(2.35, 0), (2.5, .06), (2.55, .2), (2.5, .75), (2.62, .95), (3.4, 1.25), (4.5, 1.95), (5.35, 3.0), (5.8, 4.3), (5.98, 5.6), (6.05, 6.7), (6.03, 6.95), (5.9, 7.08), (5.74, 7.02), (5.62, 6.8), (5.5, 5.6), (5.3, 4.35), (4.85, 3.25), (4.0, 2.3), (2.6, 1.72), (1.2, 1.5), (0, 1.46)]
def smoothp(P, n=10):       # Catmull-Rom through the profile
    R = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
        for k in range(n):
            t = k/n; R.append(tuple(max(0, .5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3)) for j in (0, 1)))
    return R+[P[-1]]
prof = smoothp(out)
bowl = lathe("bowl", [(0, .5), (2.0, .5), (2.15, .1)]+prof, glaze, 384, lambda t, r, z: r*(1+.012*math.sin(2*t+.7)*min(1, z/4)+.006*math.sin(5*t+z)), 60)
for v in bowl.data.vertices:
    a = math.atan2(v.co.y, v.co.x); v.co.z += (.10*math.sin(2*a+1.1)+.05*math.sin(3*a))*max(0, (v.co.z-4)/3)
bowl.rotation_euler.z = math.radians(float(os.environ.get("ROT", "0")))
sweep(stone(scale=.6, bump=.004), 34, 16, 160, -60); world(power=.3)
C = (0, 0, 4)
softbox("back", (-14, 26, 24), C, 26, 18, 5, falloff=.9); softbox("key", (-26, -8, 20), C, 14, 14, 13, (1, .93, .85), .6); softbox("rim", (24, 10, 9), C, 4, 22, 9, (1, .9, .8), .4)
flag((20, -16, 10), C, 14, 22); wash((-6, 6, 44), (0, 14, 0), 30, 22000)
camera((2.5, -23.5, 11.2), (.7, 0, 3.9), 80, 3.6, (.6, -5.6, 4.6))
render_setup(W, H, int(SPP), 0, float(os.environ.get("EXPO", "0"))); sc.cycles.adaptive_threshold = .01
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
