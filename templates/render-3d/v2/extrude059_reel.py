import os; D = os.environ.get("FRAMES", "/tmp/w/r/059")
LAYER = "FORM"
END = ("One shape,", "any length.", "A heated billet is forced through a die.", "The profile keeps the section of its opening.", "SOURCE: ALUMINUM EXTRUDERS COUNCIL")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("push", title=("One shape,", "any length.", 1390, 1.7), labels=[("pin", .5, "die", (-60, -190), "DIE"), ("pin", 2.0, "end", (-120, -330), "PROFILE")]),
    S("cut", fig="FIG. 02 · CUT TO LENGTH", labels=[("tag", .9, (70, 1510), "SAME CROSS-SECTION", 9, 34)]),
]
ENDSEC = 1.7
COVER = (0, 108, "One shape,", "any length.", 1390)
