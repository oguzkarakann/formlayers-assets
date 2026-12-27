import os; D = os.environ.get("FRAMES", "/tmp/w/r/055")
LAYER = "FORM"
END = ("Hide it", "on an edge.", "Two mould halves meet, and leave a seam.", "On a sharp edge it is camouflaged.", "SOURCE: PROTOLABS")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("open", title=("Hide it", "on an edge.", 1290, 1.3), labels=[("pin", 1.55, "pin", (60, -300), "GUIDE PIN", 2.9), ("pin", 3.0, "seam", (-50, 420), "PARTING LINE")]),
    S("seam", fig="FIG. 02 · SAME SEAM, TWO PLACES", labels=[("pin", .15, "a", (60, 360), "ON A CURVE: VISIBLE", 1.0), ("pin", 1.6, "b", (-60, 360), "ON AN EDGE: HIDDEN")]),
]
ENDSEC = 1.6
COVER = (0, 108, "Hide it", "on an edge.", 1330)
