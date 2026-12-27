"""45 degree overhang rule, FDM print. blender -b -P print2.py -- <print|under> <WxH> <spp> <frames> <outdir>"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
SHOT, RES, SPP, FR, OUT = args(); W, H = map(int, RES.split("x")); F0 = {"print": 114, "under": 72}[SHOT]
LH = .062; NS, NO = 20, 13; N = NS+NO+6             # layers: stem, overhang, straight top
A1, A2 = math.radians(45), math.radians(70); SW, D = .62, .72; R = .10
rnd = random.Random(4); T1, T2 = math.tan(A1)*LH, math.tan(A2)*LH
s = Mat("pla", "#E6D7BE", 0., .42, Subsurface_Weight=.15); s.p.inputs["Subsurface Radius"].default_value = (.05, .035, .02)
pla = s.rough(s.remap(s.noise(9, 3.), .34, .5)).bump(s.noise(30, 3., (1, 1, .2)), .0015).m
def ext(k):                                          # left and right reach of layer k
    n = min(max(k-NS+1, 0), NO); return -SW-n*T1, SW+n*T2
def droop(x, k):                                     # steep side curls down where nothing holds it
    u = max(0, x-SW-.10)/(NO*T2); n = min(max(k-NS+1, 0), NO)/NO
    tipness = max(0, 1-(ext(k)[1]-x)/.55) if k >= NS else 0
    fade = 1-.55*max(0, k-NS-6)/(N-NS-6)
    return (.34*u**1.4*(.55+.45*math.sin(k*2.3+x*1.7)**2)*tipness+.10*u)*fade
def layer(k):
    x0, x1 = ext(k); z = k*LH; P = []
    def seg(a, b, n): return [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n)]
    for (cx, cy, a0), (nx, ny, _) in zip(q := ((x1-R, D-R, 0), (x0+R, D-R, 90), (x0+R, -D+R, 180), (x1-R, -D+R, 270)), q[1:]+q[:1]):
        arc = [(cx+R*math.cos(math.radians(a0+90*i/8)), cy+R*math.sin(math.radians(a0+90*i/8)), math.cos(math.radians(a0+90*i/8)), math.sin(math.radians(a0+90*i/8))) for i in range(9)]
        P += arc; a = math.radians(a0+90); e = arc[-1]; st = (nx+R*math.cos(a), ny+R*math.sin(a)); m = max(2, int(math.dist(e[:2], st)/.05))
        P += [(e[0]+(st[0]-e[0])*i/m, e[1]+(st[1]-e[1])*i/m, math.cos(a), math.sin(a)) for i in range(1, m)]
    j = [rnd.uniform(-.004, .004) for _ in range(4)]; V = []; n = len(P); rad = LH*.53; steps = 8
    for i in range(steps+1):                         # rounded bead edge
        a = -math.pi/2+math.pi*i/steps; o, zz = rad*math.cos(a), LH/2+rad*math.sin(a)
        for x, y, c, s_ in P:
            w = .012*math.sin(y*9+k*1.9)*max(0, c)*(1 if k >= NS and k < NS+NO else .15)
            V.append((x+c*(o-rad+j[0]*.5+w), y+s_*(o-rad+j[1]*.5), z+zz-droop(x, k)*(1+.25*math.sin(y*6+k))))
    F = [(i*n+q_, i*n+(q_+1) % n, (i+1)*n+(q_+1) % n, (i+1)*n+q_) for i in range(steps) for q_ in range(n)]
    # caps as strips between front and back edges so drooping layers bend smoothly
    ob = obj(f"L{k}", V, F+[tuple(range(n))[::-1], tuple(steps*n+q_ for q_ in range(n))], pla, 50); return ob
L = [layer(k) for k in range(N)]
# loose loops hanging under the steep side
def strand(x, y0, y1, z, sag):
    cu = bpy.data.curves.new("s", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .017; cu.bevel_resolution = 4; sp = cu.splines.new('POLY'); n = 40; sp.points.add(n)
    for i in range(n+1): t = i/n; sp.points[i].co = (x+.05*math.sin(t*5+x*9), y0+(y1-y0)*t, z-sag*4*t*(1-t), 1)
    o = bpy.data.objects.new("s", cu); sc.collection.objects.link(o); cu.materials.append(pla); return o
ST = []
for k in range(NS+3, NS+NO, 2):
    x = ext(k)[1]-.10; y = rnd.uniform(-.6, -.2); ST.append((k, strand(x, y, y+rnd.uniform(.5, .9), k*LH-droop(x, k)+.02, rnd.uniform(.07, .2))))
bed = satin("bed", "#33251C", (.35, .5), 0.); slab("bed", 9, 10.4, -.25, 0, .3, bed, .04)
# hot end
br = satin("brass", "#B9743F", (.14, .24)); al = brushed("al", "#C9C5BF"); so = satin("sock", "#5A3E2B", (.45, .55), 0.)
noz = [lathe("n1", [(0, 0), (.05, 0), (.06, .008), (.21, .20), (.23, .225), (.23, .26)], br, 128), prism("n2", .30, .25, .50, 6, br), lathe("n3", [(0, .49), (.19, .49), (.19, .66), (0, .66)], br, 96)]
blk = slab("blk", 1.5, 1.05, .60, 1.15, .1, so, .03); noz += [blk, lathe("hb", [(0, 1.1), (.16, 1.1), (.16, 1.45), (0, 1.45)], al, 96), lathe("fin", [(0, 1.45)]+[p for i in range(14) for p in ((.55, 1.45+i*.16), (.55, 1.51+i*.16), (.3, 1.515+i*.16), (.3, 1.605+i*.16))]+[(0, 3.7)], al, 128)]
sweep(stone(scale=1., bump=.003), 13, 8, 80, -40).location.z = -.25; world(power=.3); C = (.4, 0, 1.4)
softbox("back", (-4, 16, 10), C, 16, 10, 3.6, falloff=.9); softbox("key", (-10, -7, 9), C, 6, 6, 15, (1, .93, .85), .6); softbox("rim", (11, 4, 5), C, 2, 9, 12, (1, .9, .8), .4); wash((0, 2, 20), (0, 6, 0), 14, 3800)
if SHOT == "under": softbox("low", (6, -9, .6), (1.2, 0, 1.4), 5, 2.5, 4, falloff=.8)
def lay(i): return min(N, 6+(N-6)*max(0, i-2)/92)     # printed layers at frame i
def state(i):
    t = i/(F0-1); e = .4*t+.6*ss(t); n = lay(i) if SHOT == "print" else N
    for k, o in enumerate(L): o.hide_render = k >= int(n); o.keyframe_insert("hide_render", frame=i)
    for k, o in ST: o.hide_render = k+1 >= int(n); o.keyframe_insert("hide_render", frame=i)
    k = min(N-1, int(n)); x0, x1 = ext(k); ph = i*.30; z = min(n, N)*LH+.012
    up = ss((i-96)/16)*3.2 if SHOT == "print" else 20
    px = lerp(x0+.1, x1-.1, .5+.5*math.sin(ph)); p = (px, (.55*math.sin(ph*.37)), z-droop(px, max(0, k-1))+up)      # follow the sagging layer
    for o in noz: o.location = p
    if SHOT == "print": camera(lerp((-2.6, -10.8, 3.3), (1.6, -11.2, 2.5), e), lerp((.3, 0, 1.3), (.78, 0, 1.3), e), 47, 11, (.4, -.7, lerp(.6, 1.8, e)))
    else: camera(lerp((-2.3, -5.6, .75), (3.6, -5.3, .7), smoother(t)), lerp((-.95, 0, 1.55), (1.55, 0, 1.45), smoother(t)), 72, 9, lerp((-1.0, -.72, 1.6), (2.0, -.72, 1.6), smoother(t)))
    return noz
zt = (NS+NO/2)*LH
def anchors(i): return {"a45": (-SW-NO/2*T1, -D, zt), "a70": (SW+NO*.62*T2, -D, (NS+NO*.62)*LH-.12), "c1": (-SW, -D, NS*LH), "c2": (SW, -D, NS*LH)}
render_setup(W, H, int(SPP), .5, float(os.environ.get("EXPO", "0")))
tr = bake(F0, state, anchors); os.makedirs(OUT, exist_ok=True); json.dump(tr, open(f"{OUT}/track.json", "w"))
render(range(F0) if FR == "all" else [int(v) for v in FR.split(",")], OUT)
