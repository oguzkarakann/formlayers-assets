import os; D = os.environ.get("FRAMES", "/tmp/w/r/054")
LAYER = "MAKING"
END = ("Bright goes", "to white.", "Blender 4.0 made AgX the default view transform.", "Over-exposed colour rolls off to white.", "SOURCE: BLENDER 4.0 RELEASE NOTES")
def ss(t): t = max(0., min(1., t)); return t*t*t*(t*(6*t-15)+10)
def ev(i): return "+%.1f EV" % (7.*ss((i-8)/88))         # same curve as in agx2.py
def S(n, **k): return dict(src=f"{D}/{n}_std.mp4", src2=f"{D}/{n}_agx.mp4", cover_src=f"{D}/{n}_agx.mp4", track=f"{D}/{n}_agx/track.json", light=True, **k)
SHOTS = [
    S("ramp", wipe=lambda i: .5, title=("Bright goes", "to white.", 330, 1.6), labels=[("tag", .2, (70, 1360), "STANDARD"), ("tag", .3, (880, 1360), "AGX"), ("tag", .1, (70, 1440), ev, 9, 34)]),
    S("macro", wipe=lambda i: 1.02-1.04*ss((i-12)/36), labels=[("tag", .1, (70, 1440), "STANDARD", 1.0, 34), ("tag", 1.05, (70, 1440), "AGX", 9, 34)]),
]
ENDSEC = 1.7
COVER = (0, 60, "Bright goes", "to white.", 330)
