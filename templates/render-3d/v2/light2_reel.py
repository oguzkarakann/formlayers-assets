import os; D = os.environ.get("FRAMES", "/tmp/w/r/050")
LAYER = "MAKING"
END = ("Bigger light,", "softer shadow.", "Same power. Only the light's size changes.", "Small source: hard edges. Large source: soft edges.", "SOURCE: WIKIPEDIA, HARD AND SOFT LIGHT")
def ss(t): t = max(0., min(1., t)); return t*t*t*(t*(6*t-15)+10)
def size(a, b, y): return lambda i: "SIZE %.2f" % (.05*(y/.05)**ss((i-a)/(b-a)))     # same curve as in light2.py
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("wide", title=("Bigger light,", "softer shadow.", 330, 1.3), light=True, labels=[("tag", .15, (70, 1440), size(12, 80, 4.), 9, 34)]),
    S("edge", fig="FIG. 02 · SHADOW EDGE", labels=[("tag", .1, (70, 1440), size(12, 64, 2.), 9, 34), ("pin", 1.75, "shade", (-150, 330), "PENUMBRA")]),
    S("grow", fig="FIG. 03 · SAME POWER", labels=[("tag", .1, (70, 1440), size(10, 80, 4.), 9, 34)]),
    S("hero", fig="FIG. 04 · LARGE SOURCE", labels=[("pin", .6, "ball", (90, 330), "SOFT ROLL-OFF")]),
]
COVER = (0, 50, "Bigger light,", "softer shadow.", 330)
