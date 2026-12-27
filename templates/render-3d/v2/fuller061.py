"""Geodesic dome. blender -b -P fuller061.py -- <build|hub> <WxH> <spp> <frames> <outdir>
Class I, frequency 3 icosahedral grid, own model. Struts and hubs rise ring by ring."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from mathutils import Matrix, Quaternion
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"build": 132, "hub": 72}[SHOT]; R = 5.
# icosahedron with a vertex on top, each face split in 9
a = math.atan(.5); ico = [Vector((0, 0, 1))]+[Vector((math.cos(a)*math.cos(TAU*k/5), math.cos(a)*math.sin(TAU*k/5), math.sin(a))) for k in range(5)]+[Vector((math.cos(a)*math.cos(TAU*(k+.5)/5), math.cos(a)*math.sin(TAU*(k+.5)/5), -math.sin(a))) for k in range(5)]+[Vector((0, 0, -1))]
faces = [(0, 1+k, 1+(k+1) % 5) for k in range(5)]+[(1+k, 6+k, 1+(k+1) % 5) for k in range(5)]+[(6+k, 6+(k+1) % 5, 1+(k+1) % 5) for k in range(5)]
nodes = []; edges = set(); FQ = 3
def nid(v):
    v = v.normalized()
    for k, q in enumerate(nodes):
        if (q-v).length < 1e-4: return k
    nodes.append(v); return len(nodes)-1
for f in faces:
    A, B, C_ = (ico[k] for k in f); g = {(i, j): nid(A*(FQ-i-j)+B*i+C_*j) for i in range(FQ+1) for j in range(FQ+1-i)}
    for (i, j), k in g.items():
        for q in ((i+1, j), (i, j+1), (i+1, j-1)):
            if q in g: edges.add(tuple(sorted((k, g[q]))))
low = -.24; keep = [k for k, v in enumerate(nodes) if v.z > low]; edges = [e for e in edges if e[0] in keep and e[1] in keep]
base = min(nodes[k].z for k in keep)*R; pos = {k: nodes[k]*R-Vector((0, 0, base-.16)) for k in keep}
alu = brushed("alu", "#D0CCC6", (.2, .32), 'z'); cu = satin("cu", "#B8683A", (.14, .22), grain=0.); dk = satin("dk", "#5E5651", (.2, .3), grain=0.)
r0 = .075
hubm = lathe("hub", [(0, -.10), (.20, -.10), (.235, -.07), (.235, .07), (.20, .10), (.12, .10), (.10, .085), (0, .085)], cu, 96).data
capm = lathe("cap", [(0, .08), (.075, .08), (.075, .14), (.06, .155), (0, .155)], dk, 6, ang=20).data
strut = lathe("st", [(0, -.5), (r0, -.5), (r0, .5), (0, .5)], alu, 32).data
for n in ("hub", "cap", "st"): bpy.data.objects.remove(bpy.data.objects[n])
rings = sorted({round(pos[k].z, 2) for k in keep}); parts = []
def add(me, M, z): 
    o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); o.matrix_world = M; parts.append((o, o.location.copy(), z)); return o
for k in keep:
    q = nodes[k].to_track_quat('Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation(pos[k]) @ q; add(hubm, M, pos[k].z); add(capm, M, pos[k].z)
for a_, b_ in edges:
    p, q = pos[a_], pos[b_]; d = q-p; L = d.length-.36
    add(strut, Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, L, 1)), max(p.z, q.z)-.02)
print("hubs", len(keep), "struts", len(edges)); zmax = max(z for _, _, z in parts)
lathe("plinth", [(0, -.5), (5.9, -.5), (6., -.42), (6., -.08), (5.9, 0), (0, 0)], stone("pl", "#EFE5D7", "#DDCFBC", .8, .005), 256)
sweep(stone(scale=.5, bump=.004), 24, 12, 200, -60).location.z = -.5; world(power=.3); C = (0, 0, 2.5)
softbox("back", (-4, 22, 18), C, 28, 16, 4.4, falloff=.95); softbox("key", (-16, -10, 16), C, 9, 9, 15, (1, .94, .86), .6); softbox("rim", (18, 4, 8), C, 4, 14, 11, (1, .9, .8), .5); wash((-3, 0, 30), (0, 8, 0), 14, 9500); flag((4, -20, 8), C, 14, 6)
hubk = min(keep, key=lambda k: (nodes[k]-Vector((.25, -.8, .55)).normalized()).length+(9 if sum(k in e for e in edges) < 6 else 0)); P0 = pos[hubk]; N0 = nodes[hubk]
rnd = __import__("random").Random(4); jit = [rnd.random() for _ in parts]
def state(i):
    t = i/(F0-1); e = .4*t+.6*ss(t); mv = []
    if SHOT == "build":
        for (o, l, z), j in zip(parts, jit):
            q = smoother((i-2-58*max(0, z)/zmax-9*j)/24); o.location = l+Vector((l.x, l.y, 0))*.10*(1-q)+Vector((0, 0, 7.5*(1-q)**1.4)); o.hide_render = o.hide_viewport = q <= 0; o.keyframe_insert("hide_render", frame=i); mv.append(o)
        th = math.radians(-112+34*e); D = 25.5; camera((D*math.cos(th), D*math.sin(th), 9.2-1.5*e), (0, 0, 3.1), lerp(46, 49, e), 16, (0, -3, 3))
    else:
        s_ = N0.cross(Vector((0, 0, 1))).normalized(); u = s_.cross(N0); d = (N0*2.0+s_*(-1.5+2.3*e)+u*(.55+.35*e)).normalized(); camera(P0+d*lerp(5.2, 4.3, e), P0+u*.05, 58, 6, P0+N0*.1)
    return mv
def anchors(i): return {"hub": tuple(P0+N0*.12), "top": tuple(pos[max(keep, key=lambda k: pos[k].z)]), "tri": tuple(P0)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
