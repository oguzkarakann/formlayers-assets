"""Typography and edit for Form Layers Reels v2. python film.py <reel.py config> <out.mp4> [cover.png]
Config is a Python file defining LAYER, END=(w1, w2, line1, line2, source), COVER=(shot, frame, w1, w2, y) and
SHOTS=[dict(src=<mp4 or frame dir>, track=<track.json>, range=(a,b), fig="...", labels=[...], title=(w1, w2, y))].
Labels: ("pin", t0, anchor, (dx,dy), text[, t1])  leader line from a tracked 3D point to a tag (offset in px)
        ("tag", t0, (x,y), text[, t1])            fixed tag;  text may be a function of the shot frame
        ("dim", t0, anchorA, anchorB, dy, text)   dimension line between two tracked points
        ("line", t0, ((x0,y0),(x1,y1)))           thin copper line, 0..1 screen units"""
import sys, os, json, glob, subprocess, runpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS, S = 1080, 1920, 30, 2
GF = os.environ.get("GF", "/tmp/gf/ofl/"); INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
COP, KREM, ESP, MOCHA = (164, 100, 60), (246, 241, 233), (46, 33, 26), (122, 82, 54)
_f = {}
def mono(s): return _f.setdefault(("m", s), ImageFont.truetype(GF+"ibmplexmono/IBMPlexMono-Medium.ttf", s*S))
def inter(s): return _f.setdefault(("i", s), ImageFont.truetype(INTER, s*S))
def fr(s, it=False, w=340):
    if ("f", s, it, w) not in _f:
        f = ImageFont.truetype(GF+("fraunces/Fraunces-Italic[SOFT,WONK,opsz,wght].ttf" if it else "fraunces/Fraunces[SOFT,WONK,opsz,wght].ttf"), s*S)
        f.set_variation_by_axes([0, 0, 144, w]); _f["f", s, it, w] = f
    return _f["f", s, it, w]
def ease(t): t = max(0., min(1., t)); return 1-(1-t)**3
def a_(c, a): return (*c, int(255*max(0, min(1, a))))
class Layer:
    """2x RGBA overlay, so hairlines and type move smoothly at sub-pixel steps."""
    def __init__(s): s.im = Image.new("RGBA", (W*S, H*S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def line(s, p, q, c, a=1., w=1.5): s.d.line([tuple(v*S for v in p), tuple(v*S for v in q)], fill=a_(c, a), width=round(w*S))
    def dot(s, p, r, c, a=1.): s.d.ellipse([(p[0]-r)*S, (p[1]-r)*S, (p[0]+r)*S, (p[1]+r)*S], fill=a_(c, a))
    def text(s, p, t, f, c, a=1., anchor="la"): s.d.text((p[0]*S, p[1]*S), t, font=f, fill=a_(c, a), anchor=anchor)
    def width(s, t, f): return s.d.textlength(t, font=f)/S
    def tag(s, p, t, k, size=25, full=None):
        """Espresso label that wipes open; p = left middle."""
        if k <= 0: return 0
        f = mono(size); w = s.width(full or t, f)+26; h = size+21; q = ease(k); x, y = p
        s.d.rectangle([x*S, (y-h/2)*S, (x+w*q)*S, (y+h/2)*S], fill=a_(ESP, .96))
        if q > .55: s.text((x+13, y), t, f, KREM, (q-.55)/.45, "lm")
        return w
    def over(s, base):
        o = s.im.resize((W, H), Image.BOX); base.paste(o, (0, 0), o); return base
def header(L, right, light=False):
    c = KREM if light else ESP; L.text((70, 240), "FORM LAYERS", mono(25), c); L.text((W-70, 240), right, mono(25), c, 1., "ra")
def title(L, w1, w2, y, a, size=112, dy=0, light=False):
    L.text((68, y+dy), w1, fr(size), KREM if light else ESP, a); L.text((68, y+dy+size*1.08), w2, fr(size, True), KREM if light else MOCHA, a)
class Src:
    def __init__(s, path):
        if os.path.isdir(path): s.fs = sorted(glob.glob(path+"/[0-9]*.png")); s.n = len(s.fs); s.v = None
        else:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
            s.v = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); s.n = len(s.v)
    def __getitem__(s, i):
        i = min(max(i, 0), s.n-1)
        if s.v is not None: return Image.fromarray(s.v[i])
        im = Image.open(s.fs[i]).convert("RGB"); return im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
def draw(L, sh, i, n, tr):
    t = (i-sh["range"][0])/FPS
    P = lambda k: (tr[min(i, len(tr)-1)][k][0]*W, tr[min(i, len(tr)-1)][k][1]*H) if isinstance(k, str) else (k[0], k[1])
    if sh.get("fig"): L.tag((70, 318), sh["fig"], (t-.1)/.4)
    for l in sh.get("labels", ()):
        k, t0 = l[0], l[1]; p = (t-t0)/.45
        if p <= 0: continue
        if k == "pin":
            if len(l) > 5 and t > l[5]: continue
            x, y = P(l[2]); dx, dy = l[3]; q = ease(p); L.dot((x, y), 6*q, COP); L.dot((x, y), 2.4*q, KREM)
            L.line((x, y), (x+dx*q, y+dy*q), COP, 1., 2)
            f = mono(25); w = L.width(l[4], f)+26
            L.tag((x+dx-(w if dx < 0 else 0), y+dy), l[4], (t-t0-.25)/.4)
        elif k == "tag":
            if len(l) > 4 and t > l[4]: continue
            s = l[3](i) if callable(l[3]) else l[3]; L.tag(l[2], s, p, l[5] if len(l) > 5 else 25)
        elif k == "dim":
            a, b = P(l[2]), P(l[3]); y = min(a[1], b[1])+l[4]; q = ease(p); m = (a[0]+b[0])/2; r = (b[0]-a[0])/2*q
            L.line((m-r, y), (m+r, y), COP, 1., 2)
            for x, e in ((m-r, a), (m+r, b)): L.line((x, y-11), (x, y+11), COP, 1., 2)
            f = mono(25); L.tag((m-(L.width(l[5], f)+26)/2, y+(-38 if l[4] < 0 else 38)), l[5], (t-t0-.2)/.4)
        elif k == "line": (x0, y0), (x1, y1) = l[2]; q = ease(p); L.line((x0*W, y0*H), ((x0+(x1-x0)*q)*W, (y0+(y1-y0)*q)*H), COP, 1., 2.5)
def main():
    C = runpy.run_path(sys.argv[1]); out = sys.argv[2]; rng = np.random.default_rng(3)
    grain = [np.repeat(rng.normal(0, 1.5, (H, W, 1)).round().astype(np.int16), 3, 2) for _ in range(6)]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0
    def put(im):
        nonlocal n
        ff.stdin.write(np.clip(np.asarray(im).astype(np.int16)+grain[n % 6], 0, 255).astype(np.uint8).tobytes()); n += 1
    TR = 5; N = len(C["SHOTS"]); cache = {}
    get = lambda p: cache.setdefault(p, Src(p))
    for si, sh in enumerate(C["SHOTS"]):
        src = get(sh["src"]); sh.setdefault("range", (0, src.n)); a, b = sh["range"]
        tr = json.load(open(sh["track"])) if sh.get("track") else None
        for i in range(a, b):
            im = src[i]; k = i-a
            if sh.get("src2"):                       # wipe: src on the left, src2 on the right
                x = round(W*max(0., min(1., sh["wipe"](i)))); two = get(sh["src2"])[i]; im = im.copy(); im.paste(two.crop((x, 0, W, H)), (x, 0)); ImageDraw.Draw(im).line([(x, 0), (x, H)], fill=KREM, width=3)
            blur = 26*(1-k/TR)**2 if si and k < TR and not sh.get("hard") else (26*(1-(b-1-i)/TR)**2 if b-1-i < TR and not (si+1 < N and C["SHOTS"][si+1].get("hard")) else 0)
            if blur > .4: im = im.filter(ImageFilter.GaussianBlur(blur))
            L = Layer(); sh.get('head', True) and header(L, f"{C['LAYER']} · {si+1}/{N}", sh.get('head_light', sh.get('light'))); draw(L, sh, i, b, tr)
            if sh.get("title"):
                w1, w2, y = sh["title"][:3]; hold = sh["title"][3] if len(sh["title"]) > 3 else 1.7
                title(L, w1, w2, y, 1-ease((k/FPS-hold)/.35), light=sh.get("light"))      # visible from the very first frame
            put(L.over(im))
        if not any(s["src"] == sh["src"] for s in C["SHOTS"][si+1:]) and C.get("COVER", (None,))[0] != si: cache.pop(sh["src"], None)
    e = C["END"]
    ed = C.get("ENDSEC", 1.6); sp = 2.4/ed
    for i in range(int(ed*FPS)):
        t = i/FPS*min(sp, 1.6); im = Image.new("RGB", (W, H), KREM); L = Layer(); header(L, f"{C['LAYER']} · {N}/{N}")
        q = ease(t/.5); title(L, e[0], e[1], 690, q, 124, 26*(1-q)); L.line((70, 1010), (70+760*ease((t-.2)/.6), 1010), COP, 1, 2.5)
        q = ease((t-.4)/.5)
        for j, s in enumerate(e[2:4]): L.text((70, 1050+j*52+14*(1-q)), s, inter(36), ESP, q)
        L.text((70, 1178), e[4], mono(23), MOCHA, ease((t-.55)/.5)); L.tag((70, 1300), "@FORMLAYERS", (t-.8)/.4, 27)
        put(L.over(im))
    ff.stdin.close(); assert ff.wait() == 0; print("frames", n, round(n/FPS, 2), "s")
    if len(sys.argv) > 3:
        s, i, w1, w2, y = C["COVER"][:5]; im = get(C["SHOTS"][s].get("cover_src", C["SHOTS"][s]["src"]))[i]; L = Layer(); header(L, C["LAYER"], C["SHOTS"][s].get("head_light", C["SHOTS"][s].get("light"))); L.line((70, y-26), (420, y-26), COP, 1, 2.5); title(L, w1, w2, y, 1., light=C["SHOTS"][s].get("light")); L.over(im).save(sys.argv[3])
if __name__ == "__main__": main()
