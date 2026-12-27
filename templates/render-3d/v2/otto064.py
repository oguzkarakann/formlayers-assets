"""Soap film between four posts. blender -b -P otto064.py -- <rise|tip> <WxH> <spp> <frames> <outdir>
The film is relaxed to a uniform-tension net (discrete Laplace), so its shape comes from the edge alone."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
import numpy as np
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"rise": 126, "tip": 72}[SHOT]
N = 129; HI, LO = 3.3, 1.15; RP = 3.3
cor = [(RP*math.cos(math.pi/4+k*math.pi/2+.12), RP*math.sin(math.pi/4+k*math.pi/2+.12), (HI, LO)[k % 2]) for k in range(4)]
X = np.zeros((N, N, 3)); fix = np.zeros((N, N), bool); u = np.linspace(0, 1, N)
def edge(a, b):                                      # thread under tension: bowed towards the middle
    a, b = np.array(a), np.array(b); m = (a+b)/2; p = a+(b-a)*u[:, None]; s = 4*u*(1-u); p[:, :2] -= (m[:2]*.21)*s[:, None]; p[:, 2] -= .16*s; return p
E_ = [edge(cor[k], cor[(k+1) % 4]) for k in range(4)]
X[0, :] = E_[0]; X[:, -1] = E_[1]; X[-1, ::-1] = E_[2]; X[::-1, 0] = E_[3]; fix[0] = fix[-1] = True; fix[:, 0] = fix[:, -1] = True
U, V_ = np.meshgrid(u, u, indexing='ij'); q = lambda a, b, t: a*(1-t)+b*t      # Coons patch start, then relax
c0 = q(X[0][None], X[-1][None], U[..., None])+q(X[:, 0][:, None], X[:, -1][:, None], V_[..., None])-(q(q(X[0, 0], X[0, -1], V_[..., None]), q(X[-1, 0], X[-1, -1], V_[..., None]), U[..., None])); X = np.where(fix[..., None], X, c0)
for _ in range(6000): 
    Y = (X[:-2, 1:-1]+X[2:, 1:-1]+X[1:-1, :-2]+X[1:-1, 2:])/4; X[1:-1, 1:-1] += 1.0*(Y-X[1:-1, 1:-1])
P = X.reshape(-1, 3); Z1 = .62                       # low, flat start
idx = np.arange(N*N).reshape(N, N); F = [(int(idx[i, j]), int(idx[i+1, j]), int(idx[i+1, j+1]), int(idx[i, j+1])) for i in range(N-1) for j in range(N-1)]
m = bpy.data.materials.new("film"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; s = Mat("x", "#000000", 0., .015, IOR=2.3, Thin_Film_IOR=1.33); nt = s.nt
s.p.inputs["Specular IOR Level"].default_value = 1.
off = s.node("Value"); sep = s.node("SeparateXYZ", {0: s.co}); cmb = s.node("CombineXYZ", {0: sep.outputs[0], 1: sep.outputs[1], 2: s.math('ADD', sep.outputs[2], off.outputs[0])}).outputs[0]
sw = s.node("TexNoise", {"Vector": cmb, "Scale": .55, "Detail": 3., "Distortion": 1.8}).outputs[0]
s.nt.links.new(s.math('ADD', s.remap(sw, 60, 760, .16, .84), s.math('MULTIPLY', sep.outputs[2], -34.)), s.p.inputs["Thin Film Thickness"])
tr_ = s.node("BsdfTransparent"); add = s.node("AddShader"); s.nt.links.new(s.p.outputs[0], add.inputs[0]); s.nt.links.new(tr_.outputs[0], add.inputs[1]); s.nt.links.new(add.outputs[0], next(n for n in s.nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
def keyed(o, lo): o.shape_key_add(name="low"); k = o.shape_key_add(name="up"); [setattr(k.data[i], "co", v) for i, v in enumerate(lo)]; return k
def flat(v): return (v[0], v[1], Z1+(v[2]-Z1)*.0+.10*(v[2]-1.0)/3)
film = obj("film", [flat(v) for v in P.tolist()], F, s.m, 180, 0); film.visible_shadow = False; keys = []
def order(o, src):                                   # clean() can reorder nothing without welding, so vertices match the source list
    k = keyed(o, src); keys.append(k); return k
order(film, P.tolist())
cu = satin("cu", "#B8683A", (.12, .2), grain=0.); dk = satin("dk", "#2E211A", (.2, .32), 0., Coat_Weight=.4)
def wire(pts, r, m, n=12):
    pts = [Vector(p) for p in pts]; V = []
    for k, p in enumerate(pts):
        d = (pts[min(k+1, len(pts)-1)]-pts[max(k-1, 0)]).normalized(); a = d.cross(Vector((0, 0, 1))).normalized(); b = a.cross(d); V += [tuple(p+a*r*math.cos(TAU*j/n)+b*r*math.sin(TAU*j/n)) for j in range(n)]
    return V, [(k*n+j, k*n+(j+1) % n, (k+1)*n+(j+1) % n, (k+1)*n+j) for k in range(len(pts)-1) for j in range(n)]
for e in E_:
    V1, F1 = wire(e.tolist(), .022, cu); V0, _ = wire([flat(v) for v in e.tolist()], .022, cu); order(obj("wire", V0, F1, cu, 180, 0), V1)
posts = []
for x, y, z in cor:
    o = lathe("post", [(0, -5), (.085, -5), (.085, -.10), (.13, -.08), (.13, -.02)]+[(.12*math.cos(a), .02+.12*math.sin(a)) for a in [math.pi/2*k/12 for k in range(13)]], cu, 64); o.location = (x, y, 0); posts.append((o, z))
    c = lathe("collar", [(.09, 0), (.26, 0), (.28, .02), (.28, .10), (.25, .13), (.09, .13)], dk, 96); c.location = (x, y, 0)
lathe("disc", [(0, -.6), (4.4, -.6), (4.5, -.5), (4.5, -.08), (4.42, 0), (0, 0)], stone("pl", "#4B392D", "#38291F", .9, .004), 256)
sweep(satin("set", "#3A2A20", (.56, .62), 0., grain=.0003), 14, 9, 160, -40).location.z = -.6; world("#C9A882", .06); C = (0, 0, 2)
softbox("back", (0, 13, 9), C, 18, 10, 5, falloff=.8); softbox("low", (-9, 11, 3.2), C, 24, 9, 3.2, (1, .95, .9), .9).visible_diffuse = False; softbox("left", (-11, -2, 6), C, 6, 12, 5, (1, .97, .93), .6); softbox("right", (12, 0, 5), C, 5, 12, 5, (1, .95, .9), .6); softbox("tent", (0, -3, 15), C, 30, 30, 2.4, falloff=.95); softbox("front", (-6, -17, 5), C, 14, 10, 1.6, falloff=.95); wash((-3, -2, 16), (0, 0, 0), 5, 2600)
def state(i):
    t = i/(F0-1); e = .4*t+.6*ss(t); q = smoother((i-8)/70)+(.035*math.exp(-(i-70)/16)*math.sin((i-70)*.42) if i > 70 else 0) if SHOT == "rise" else 1.
    for k in keys: k.value = min(1.2, q); k.slider_max = 1.3; k.keyframe_insert("value", frame=i)
    off.outputs[0].default_value = .012*i; off.outputs[0].keyframe_insert("default_value", frame=i)
    for o, z in posts: lo = flat((0, 0, z))[2]; o.location.z = lo+(z-lo)*q
    if SHOT == "rise": th = math.radians(-66+34*e); D = 17.; camera((D*math.cos(th), D*math.sin(th), 10.4-1.2*e), (0, 0, 1.35), lerp(44, 48, e), 13, (0, -1.6, 1.8))
    else: x, y, z = cor[0]; camera(lerp((x-4.2, y-3.0, z+1.0), (x-2.0, y-4.6, z+.8), e), lerp((x-.42, y-.5, z-.62), (x-.32, y-.55, z-.62), e), 56, 7, (x-.1, y-.12, z-.15))
    return [o for o, _ in posts]
def anchors(i): return {"post": (cor[0][0], cor[0][1], posts[0][0].location.z), "film": (0, -.6, 1.6)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0"))); sc.cycles.transparent_max_bounces = 16
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
