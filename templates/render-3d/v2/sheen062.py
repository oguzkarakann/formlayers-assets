"""Felt pad still: microfiber sheen in grazing back light. blender -b -P sheen062.py -- <WxH> <spp> <out.png>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
RES, SPP, OUT = args(); W, H = map(int, RES.split("x")); A, B, NE = 3.0, 2.2, 3.6; N = 720
def se(t, d=0.):
    c, s_ = math.cos(t), math.sin(t); return (A-d)*math.copysign(abs(c)**(2/NE), c), (B-d)*math.copysign(abs(s_)**(2/NE), s_)
def loft(name, prof, m, ang=40):
    V = [(*se(TAU*k/N, d), z) for d, z in prof for k in range(N)]; F = [(j*N+k, j*N+(k+1) % N, (j+1)*N+(k+1) % N, (j+1)*N+k) for j in range(len(prof)-1) for k in range(N)]
    return obj(name, V, F+[tuple(range(N))[::-1], tuple((len(prof)-1)*N+k for k in range(N))], m, ang)
s = Mat("felt", "#5A3323", 0., .95, Specular_IOR_Level=.1, Sheen_Weight=1., Sheen_Roughness=.32, Sheen_Tint=hexc("#FFE3CC")); f1 = s.noise(3, 5.); f2 = s.noise(42, 6.)
s.tint(s.math('ADD', s.math('MULTIPLY', f1, .4), s.math('MULTIPLY', f2, .6)), "#7A4630", "#96593E", .35, .65); s.bump(f2, .01); felt = s.m
alu = brushed("alu", "#D0CCC6", (.2, .32)); cu = satin("cu", "#BC6C3E", (.14, .24), grain=0.)
def g(d): return .10*math.exp(-((d-.42)/.075)**2)      # stitched groove
top = [(.0+.62*(1-math.cos(a)), 1.02+.52*math.sin(a)) for a in [math.pi/2*k/40 for k in range(41)]]; prof = [(.10, .46), (.02, .56), (0, .7), (0, .9)]
for d, z in top: prof.append((d, z))
prof += [(.62+k*.06, 1.54+.10*math.sin(min(1, k/18)*math.pi/2)) for k in range(1, 27)]
prof = [(d, z-(g(d) if z > 1.1 else 0)) for d, z in prof]
pad = loft("pad", prof, felt, 60); loft("base", [(-.16, 0), (-.20, .04), (-.20, .40), (-.16, .44), (.3, .44)], alu, 30)
loft("line", [(-.05, .44), (-.05, .50), (.2, .50)], cu, 30)
# stitches: short copper capsules lying in the groove
P = [Vector((*se(TAU*k/2880, .42), 0)) for k in range(2881)]; L = [0]
for a, b in zip(P, P[1:]): L.append(L[-1]+(b-a).length)
n = 66; import bisect
def at(s_): k = min(2879, bisect.bisect(L, s_ % L[-1])-1); return P[k].lerp(P[k+1], ((s_ % L[-1])-L[k])/max(1e-9, L[k+1]-L[k]))
zg = 1.02+.52*math.sin(math.acos(1-.42/.62))-.10+.062
r = .036; hl = .062; me = lathe("st", [(r*math.sin(a), -hl-r*math.cos(a)) for a in [math.pi/2*k/10 for k in range(11)]]+[(r*math.cos(a), hl+r*math.sin(a)) for a in [math.pi/2*k/10 for k in range(11)]], cu, 24, ang=60).data; bpy.data.objects.remove(bpy.data.objects["st"])
for k in range(n):
    c = at(L[-1]*k/n); d = at(L[-1]*k/n+.03)-at(L[-1]*k/n-.03); o = bpy.data.objects.new("s", me); sc.collection.objects.link(o); o.location = (c.x, c.y, zg); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
# short loose fibres of the felt
md = pad.modifiers.new("fuzz", "PARTICLE_SYSTEM"); ps = md.particle_system.settings; ps.type = 'HAIR'; ps.count = int(os.environ.get("HAIR", "160000")); ps.hair_length = 1.; ps.hair_step = 3; ps.render_step = 3; ps.use_advanced_hair = True
ps.normal_factor = .004; ps.factor_random = .010; ps.tangent_factor = .008; ps.tangent_phase = .3; ps.root_radius = .0028; ps.tip_radius = .001; ps.radius_scale = 1.; ps.use_even_distribution = True; ps.emit_from = 'FACE'; ps.distribution = 'RAND'
sweep(stone(scale=1., bump=.003), 14, 9, 120, -40); world(power=.22); C = (0, 0, 1)
softbox("back", (-1, 13, 7.5), C, 18, 7, 24, falloff=.8); softbox("key", (-10, -3, 6), C, 5, 6, 8, (1, .93, .85), .6); softbox("rim", (11, 5, 4.5), C, 3, 8, 14, (1, .92, .84), .5); wash((-2, 6, 22), (0, 12, 0), 14, 3600); flag((3, -11, 5), C, 12, 5)
camera((-4.6, -7.6, 4.3), (-.12, -.2, .75), 41, 5.6, (-1.0, -1.75, 1.35)); render_setup(W, H, int(SPP), 0., float(os.environ.get("EXPO", "0"))); sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
