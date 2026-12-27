"""Vitruvius still: strength, utility, beauty as three objects. blender -b -P vitruvius065.py -- <WxH> <spp> <out.png>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from mathutils import noise, Matrix
RES, SPP, OUT = args(); W, H = map(int, RES.split("x"))
# strength: split-faced stone block
n = 150; bx, by, bz = 3.1, 2.6, 3.0; V = []; F = []
def face(o, u, v):
    k = len(V); o, u, v = map(Vector, (o, u, v)); nm = u.cross(v).normalized()
    for i in range(n+1):
        for j in range(n+1):
            p = o+u*i/n+v*j/n; e = min(i, j, n-i, n-j)/n; V.append(p)
    for i in range(n):
        for j in range(n): a = k+i*(n+1)+j; F.append((a, a+n+1, a+n+2, a+1))
x, y = bx/2, by/2
face((-x, -y, 0), (bx, 0, 0), (0, 0, bz)); face((x, -y, 0), (0, by, 0), (0, 0, bz)); face((x, y, 0), (-bx, 0, 0), (0, 0, bz)); face((-x, y, 0), (0, -by, 0), (0, 0, bz)); face((-x, -y, bz), (bx, 0, 0), (0, by, 0)); face((-x, y, 0), (bx, 0, 0), (0, -by, 0))
def disp(p):
    c = Vector((0, 0, bz/2)); q = Vector((p.x/(bx/2), p.y/(by/2), (p.z-c.z)/(bz/2))); ed = sorted(abs(v) for v in q); d = p-c; top = q.z > .999
    f = noise.fractal(p*.9, 1., 2., 5); chip = max(0, noise.noise(p*2.2+Vector((7, 1, 3)))+.12)*max(0, (ed[1]-.90)/.10)*.30
    side = Vector((0, 0, 1)) if top else Vector((abs(q.x)**9*q.x, abs(q.y)**9*q.y, 0)).normalized()
    amp = .02 if top else .13*(1-max(0, (ed[1]-.86)/.14)**2*.7)
    r = p+side*(f*amp-(0 if top else .05))-d.normalized()*(chip+.05*max(0, (ed[1]-.96)/.04)); return r
blk = obj("block", [tuple(disp(p)) for p in V], F, stone("rock", "#DCCDB8", "#B9A68D", 1.5, .02), 60, 1e-3); blk.location = (-1.35, 1.7, 0); blk.rotation_euler.z = math.radians(24)
# utility: turned aluminium tool handle with grip grooves and a copper ferrule, lying in front
def rad(z):
    b = .50+.13*math.sin(math.pi*min(1, z/2.6)**.8)-.10*ss((z-2.4)/1.3); return b*math.sqrt(max(0., 1-max(0, (.34-z)/.34)**2))
zs = [3.9*k/900 for k in range(901)]; pr = [(max(0., rad(z)-(.035*max(0, math.cos(TAU*(z-1.0)/.26))**6 if .95 < z < 2.6 else 0)), z) for z in zs]
alu = brushed("alu", "#D2CEC8", (.2, .32)); cu = satin("cu", "#B8683A", (.10, .16), grain=0.); steel = satin("steel", "#8F8A84", (.2, .3), grain=.0004); hd = [lathe("handle", pr+[(0, 3.9)], alu, 256, ang=50), lathe("ferrule", [(0, 3.88), (.44, 3.88), (.47, 3.91), (.47, 4.45), (.44, 4.48), (0, 4.48)], cu, 192), lathe("shank", [(0, 4.4), (.17, 4.4), (.17, 5.5), (.14, 5.56), (0, 5.56)], steel, 6, ang=20)]
M = Matrix.Translation((-2.55, -1.55, .60)) @ Matrix.Rotation(math.radians(-13), 4, 'Z') @ Matrix.Rotation(math.radians(91.2), 4, 'Y')
for o in hd: o.matrix_world = M
# beauty: closed copper ribbon, elliptical section turning once and a half around a tilted loop
V = []; NU, NV = 720, 72; R0 = 1.28
for i in range(NU):
    u = TAU*i/NU; tw = 1.0*u+.6; c = Vector((R0*math.cos(u), 0, R0*math.sin(u)*1.12)); e1 = Vector((math.cos(u), 0, math.sin(u))); e2 = Vector((0, 1, 0)); k = 1+.22*math.sin(u-1.2)
    for j in range(NV):
        v = TAU*j/NV; a, b = .60*k*math.cos(v), .15*k*math.sin(v); V.append(tuple(c+e1*(a*math.cos(tw)-b*math.sin(tw))+e2*(a*math.sin(tw)+b*math.cos(tw))))
rib = obj("ribbon", V, [(i*NV+j, ((i+1) % NU)*NV+j, ((i+1) % NU)*NV+(j+1) % NV, i*NV+(j+1) % NV) for i in range(NU) for j in range(NV)], cu, 180); rib.rotation_euler = (0, math.radians(20), math.radians(-26)); rib.location = (1.95, .75, 0); bpy.context.view_layer.update(); rib.location.z = -min((rib.matrix_world @ v.co).z for v in rib.data.vertices)
sweep(stone(scale=.8, bump=.004), 15, 9, 160, -40); world(power=.28); C = (0, 0, 1.4)
softbox("back", (-3, 17, 13), C, 22, 12, 4.4, falloff=.95); softbox("key", (-11, -5, 9), C, 5, 6, 17, (1, .93, .85), .6); softbox("rim", (12, 4, 6), C, 3, 10, 11, (1, .9, .8), .5); wash((-2, 2, 22), (0, 8, 0), 14, 4600); flag((4, -13, 5), C, 12, 6)
camera((1.3, -14.6, 6.0), (.05, 0, 1.45), 60, 5.6, (.2, -1.2, 1.1)); render_setup(W, H, int(SPP), 0., float(os.environ.get("EXPO", "0"))); sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
