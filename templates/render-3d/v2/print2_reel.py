import os; D = os.environ.get("FRAMES", "/tmp/w/r/053")
LAYER = "FORM"
END = ("Mind", "the 45.", "Up to about 45°, each layer can rest on the last.", "Steeper usually needs supports.", "SOURCES: SNAPMAKER, ONSHAPE")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("print", title=("Mind", "the 45.", 1290, 1.6), light=True, head_light=False, labels=[("pin", 2.4, "a45", (60, 330), "45°"), ("pin", 2.7, "a70", (30, 330), "70°")]),
    S("under", fig="FIG. 02 · NO SUPPORTS", labels=[("pin", .15, "a45", (30, 380), "45° · HOLDS", .85), ("pin", 1.2, "a70", (-60, 380), "70° · SAGS")]),
]
ENDSEC = 1.7
COVER = (0, 106, "Mind", "the 45.", 1290)
