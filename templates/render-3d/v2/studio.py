"""Form Layers studio v2: shared materials, meshes, light rig and per-frame animation for Blender (bpy) + Cycles CPU.
Units: 1 Blender unit = 1 cm (sc.unit_settings.scale_length = 0.01), so lens and f-stop behave like a real macro shot."""
import bpy, bmesh, math, json, os, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.scale_length = .01
TAU = 2*math.pi

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+.055)/1.055)**2.4 if x > .04045 else x/12.92 for x in c)+(1,)

# ---------- materials ----------
class Mat:
    """Principled material with a tiny node helper."""
    def __init__(s, name, base, metal=0., rough=.4, **kw):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.nt = s.m.node_tree; s.p = s.nt.nodes["Principled BSDF"]
        s.p.inputs["Base Color"].default_value = hexc(base) if isinstance(base, str) else base
        s.p.inputs["Metallic"].default_value = metal; s.p.inputs["Roughness"].default_value = rough
        for k, v in kw.items(): s.p.inputs[k.replace("_", " ")].default_value = v
        s.co = s.nt.nodes.new("ShaderNodeTexCoord").outputs["Object"]; s.h = None
    def node(s, t, ins=None, **props):
        n = s.nt.nodes.new("ShaderNode"+t)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (ins or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, n.inputs[k])
            else: n.inputs[k].default_value = v
        return n
    def math(s, op, a, b=0.): return s.node("Math", {0: a, 1: b}, operation=op).outputs[0]
    def noise(s, scale, detail=4., stretch=None, vec=None):
        v = vec or s.co
        if stretch: v = s.node("Mapping", {"Vector": v, "Scale": stretch}).outputs[0]
        return s.node("TexNoise", {"Vector": v, "Scale": scale, "Detail": detail}).outputs[0]
    def remap(s, x, lo, hi, a=.3, b=.7):
        return s.node("MapRange", {"Value": x, "From Min": a, "From Max": b, "To Min": lo, "To Max": hi}).outputs[0]
    def rough(s, x): s.nt.links.new(x, s.p.inputs["Roughness"]); return s
    def bump(s, x, dist, strength=1.):
        d = {"Height": x, "Distance": dist, "Strength": strength}
        if s.h: d["Normal"] = s.h
        s.h = s.node("Bump", d).outputs[0]; s.nt.links.new(s.h, s.p.inputs["Normal"]); return s
    def tint(s, x, c0, c1, a=.3, b=.7):
        f = s.remap(x, 0, 1, a, b)
        n = s.node("Mix", data_type='RGBA'); s.nt.links.new(f, n.inputs[0])
        n.inputs[6].default_value = hexc(c0); n.inputs[7].default_value = hexc(c1)
        s.nt.links.new(n.outputs[2], s.p.inputs["Base Color"]); return s

def brushed(name, col, rough=(.24, .38), along='x', depth=.0006):
    """Linear brushed metal: long streaks in height and gloss, plus faint handling marks."""
    s = Mat(name, col, 1.); st = (1.2, 60, 60) if along == 'x' else (60, 1.2, 60)
    streak = s.noise(1., 5., st); smudge = s.noise(1.1, 3.)
    r = s.math('ADD', s.remap(streak, rough[0], rough[1]), s.remap(smudge, -.03, .05))
    return s.rough(r).bump(streak, depth).m
def satin(name, col, rough=(.2, .3), metal=1., grain=.0004, **kw):
    """Plated or polymer surface with uneven gloss."""
    s = Mat(name, col, metal, **kw)
    r = s.math('ADD', s.remap(s.noise(2.3, 5.), rough[0], rough[1]), s.remap(s.noise(38, 2.), -.02, .03))
    return s.rough(r).bump(s.noise(70, 2.), grain).m
def stone(name="stone", c0="#F3EBDF", c1="#E4D8C7", scale=1., bump=.005):
    s = Mat(name, c0, 0., .7); a = s.noise(.9*scale, 6.); g = s.noise(22*scale, 6.)
    s.tint(s.math('ADD', s.math('MULTIPLY', a, .35), s.math('MULTIPLY', g, .65)), c0, c1, .3, .75)
    return s.rough(s.remap(g, .5, .75)).bump(g, bump).m

# ---------- meshes ----------
def obj(name, V, F, m, ang=30, weld=1e-5):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if m: me.materials.append(m)
    return clean(o, ang, weld)
def clean(o, ang=30, weld=1e-5):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=weld)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for ob in bpy.context.selected_objects: ob.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); return o
def lathe(name, prof, m, N=256, mod=None, ang=30):
    """Revolve (r,z) points about Z. mod(theta,r,z)->r adds flutes or knurls."""
    n = len(prof); V = []; F = []
    for i in range(N):
        t = TAU*i/N
        for r, z in prof:
            q = mod(t, r, z) if mod else r; V.append((q*math.cos(t), q*math.sin(t), z))
    for i in range(N):
        j = (i+1) % N
        F += [(i*n+k, j*n+k, j*n+k+1, i*n+k+1) for k in range(n-1)]
    return obj(name, V, F, m, ang)
def thread(name, R, pitch, z0, z1, m, grow=0., N=128, K=12, depth=.61, solid=True):
    """Right-handed 60 degree thread from z0 to z1 with chamfered ends. Mesh rows follow the helix, so crests stay sharp."""
    d = depth*pitch; rows = int((z1-z0)/pitch+2)*K; V = []; F = []
    def prof(u):
        u = abs(2*(u % 1.)-1)                       # 1 at root, 0 at crest
        return R+grow-d*min(1., max(0., (u-.10)/.72))
    for i in range(N+1):
        a = i/N
        for k in range(rows+1):
            zz = z0+(k/K-1+a)*pitch; z = min(z1, max(z0, zz))
            r = min(prof(k/K+.5), R+grow-d*1.05+(z-z0)*1.0+1e-4)
            V.append((r*math.cos(TAU*a), r*math.sin(TAU*a), z))
    n = rows+1
    F = [(i*n+k, (i+1)*n+k, (i+1)*n+k+1, i*n+k+1) for i in range(N) for k in range(rows)]
    o = obj(name, V, F, m, 35, 2e-5)
    if solid:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); clean(o, 35)
    return o
def slab(name, sx, sy, z0, z1, rad, m, ch=.035, seg=24):
    """Rounded-rectangle plate with chamfered top and bottom edges."""
    ring = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(seg+1):
            a = math.radians(a0+90*k/seg); ring.append((cx*(sx/2-rad), cy*(sy/2-rad), math.cos(a), math.sin(a)))
    lv = [(rad-ch, z0), (rad, z0+ch), (rad, z1-ch), (rad-ch, z1)]; n = len(ring)
    V = [(x+c*r, y+s*r, z) for r, z in lv for x, y, c, s in ring]
    F = [(j*n+k, j*n+(k+1) % n, (j+1)*n+(k+1) % n, (j+1)*n+k) for j in range(3) for k in range(n)]
    F += [tuple(range(n))[::-1], tuple(3*n+k for k in range(n))]
    return obj(name, V, F, m, 25)
def prism(name, r, z0, z1, n=6, m=None, rot=0.):
    V = [(r*math.cos(TAU*k/n+rot), r*math.sin(TAU*k/n+rot), z) for z in (z0, z1) for k in range(n)]
    F = [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]
    return obj(name, V, F, m)
def cut(o, *cutters, ang=25):
    """Boolean away the cutters (their material shows on the new faces), then bake to a clean mesh."""
    for c in cutters:
        md = o.modifiers.new("x", "BOOLEAN"); md.object = c; md.solver = 'EXACT'; md.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me
    if me.attributes.get("custom_normal"): me.attributes.remove(me.attributes["custom_normal"])
    for c in cutters: bpy.data.objects.remove(c)
    return clean(o, ang)

# ---------- set and light ----------
def sweep(m, y=16, r=9, w=90, front=-40):
    """Seamless studio sweep: no horizon line."""
    p = [(front, 0)]+[(y+r*math.sin(a), r-r*math.cos(a)) for a in [math.pi/2*i/48 for i in range(49)]]+[(y+r, 60)]
    V = [(x, yy, z) for x in (-w/2, w/2) for yy, z in p]; n = len(p)
    return obj("sweep", V, [(k, k+1, n+k+1, n+k) for k in range(n-1)], m, 60)
def aim(o, at): o.rotation_euler = (Vector(at)-Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
def softbox(name, loc, at, w, h, power, col=(1, .96, .91), falloff=.35):
    """Softbox with a bright core and soft edge, so metal reflects a gradient and not a flat white card. falloff 0..1."""
    o = obj(name, [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(3, 2, 1, 0)], None)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    N = lambda t: nt.nodes.new("ShaderNode"+t); L = nt.links.new
    tc = N("TexCoord"); mp = N("Mapping"); mp.inputs["Scale"].default_value = (2/w, 2/h, 1); L(tc.outputs["Object"], mp.inputs[0])
    sx = N("SeparateXYZ"); L(mp.outputs[0], sx.inputs[0]); fac = None
    for ax in (0, 1):
        ab = N("Math"); ab.operation = 'ABSOLUTE'; L(sx.outputs[ax], ab.inputs[0])
        mr = N("MapRange"); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs["From Min"].default_value = 1; mr.inputs["From Max"].default_value = 1-max(.01, falloff); L(ab.outputs[0], mr.inputs["Value"])
        if fac is None: fac = mr.outputs[0]
        else: mu = N("Math"); mu.operation = 'MULTIPLY'; L(fac, mu.inputs[0]); L(mr.outputs[0], mu.inputs[1]); fac = mu.outputs[0]
    st = N("Math"); st.operation = 'MULTIPLY'; st.inputs[1].default_value = power; L(fac, st.inputs[0])
    em = N("Emission"); em.inputs[0].default_value = (*col, 1); L(st.outputs[0], em.inputs[1])
    ou = N("OutputMaterial"); L(em.outputs[0], ou.inputs[0]); o.data.materials.append(m)
    o.location = loc; aim(o, at); o.visible_camera = False; o.visible_shadow = False; return o
def flag(loc, at, w, h, col="#1E140F"):
    """Dark card: gives metal edges something dark to reflect."""
    o = obj("flag", [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], Mat("flag", col, 0., 1.).m)
    o.location = loc; aim(o, at); o.visible_camera = False; o.visible_shadow = False; o.visible_diffuse = False; return o
def wash(loc, at, size, energy, col=(1, .95, .89)):
    """Large area light for the set only: hidden from reflections, so it never flattens the metal."""
    l = bpy.data.lights.new("wash", 'AREA'); l.size = size; l.energy = energy; l.color = col
    o = bpy.data.objects.new("wash", l); sc.collection.objects.link(o); o.location = loc; aim(o, at); o.visible_glossy = False; return o
def world(col="#F3E9DC", power=.25):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value = hexc(col); b.inputs[1].default_value = power

# ---------- animation ----------
def ss(t): t = max(0., min(1., t)); return t*t*(3-2*t)
def smoother(t): t = max(0., min(1., t)); return t*t*t*(t*(6*t-15)+10)
def lerp(a, b, t): return tuple(x+(y-x)*t for x, y in zip(a, b)) if hasattr(a, '__len__') else a+(b-a)*t
cam = bpy.data.cameras.new("cam"); camo = bpy.data.objects.new("cam", cam); sc.collection.objects.link(camo); sc.camera = camo
cam.dof.use_dof = True; cam.clip_start = .05
def camera(loc, at, lens, fstop, focus=None):
    camo.location = loc; aim(camo, at); cam.lens = lens; cam.dof.aperture_fstop = fstop
    fw = camo.rotation_euler.to_matrix() @ Vector((0, 0, -1)); cam.dof.focus_distance = (Vector(focus or at)-Vector(loc)).dot(fw)
def bake(frames, state, anchors=None):
    """state(i) poses everything for frame i; keyed on every frame -1..n so motion blur has real data.
    anchors(i) -> {name: (x,y,z)} are projected to 0..1 screen space for tracked labels."""
    track = []; prev = {}
    for i in range(-1, frames+1):
        moved = [camo]+list(state(i) or [])
        for o in moved:
            e = o.rotation_euler
            if o in prev and o is camo: e.make_compatible(prev[o]); o.rotation_euler = e
            prev[o] = e.copy()
            o.keyframe_insert("location", frame=i); o.keyframe_insert("rotation_euler", frame=i)
        cam.keyframe_insert("lens", frame=i); cam.dof.keyframe_insert("focus_distance", frame=i); cam.dof.keyframe_insert("aperture_fstop", frame=i)
        if anchors and 0 <= i < frames:
            bpy.context.view_layer.update()
            track.append({k: [round(v, 5) for v in (lambda q: (q.x, 1-q.y))(world_to_camera_view(sc, camo, Vector(p)))] for k, p in anchors(i).items()})
    return track
def gpu(c):
    """OptiX, then CUDA, then CPU."""
    c.device = 'CPU'; pr = bpy.context.preferences.addons.get("cycles")
    for kind in ("OPTIX", "CUDA") if pr else ():
        try: pr.preferences.compute_device_type = kind
        except TypeError: continue
        pr.preferences.get_devices(); hit = [d for d in pr.preferences.devices if d.type == kind]
        if hit:
            for d in pr.preferences.devices: d.use = d.type == kind
            c.device = 'GPU'; print("DEVICE", kind, [d.name for d in hit]); return
    print("DEVICE CPU")
def args(): return sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:]
def render_setup(W, H, spp, blur=.5, exposure=0., bounces=6):
    r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.samples = spp; gpu(c)
    c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_use_gpu = c.device == 'GPU'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = bounces; c.transmission_bounces = bounces
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = 1.
    r.use_persistent_data = True; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100
    r.use_motion_blur = blur > 0; r.motion_blur_shutter = blur
    r.image_settings.file_format = 'PNG'; r.image_settings.compression = 15
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposure
def render(frames, outdir, step=1):
    os.makedirs(outdir, exist_ok=True)
    for i in frames:
        p = f"{outdir}/{i:04d}.png"
        if os.path.exists(p): continue                  # restartable
        sc.frame_set(i); sc.render.filepath = p[:-4]+".part.png"; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+".part.png", p)
