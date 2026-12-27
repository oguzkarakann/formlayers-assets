import os; D = os.environ.get("FRAMES", "/tmp/w/r/049")
LAYER = "FORM"
END = ("Cone", "or step?", "Countersink: a cone, so the screw head sits flush.", "Counterbore: a flat step that hides a cap screw.", "SOURCE: XOMETRY")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("cone", title=("Cone", "or step?", 1290, 1.6), labels=[("pin", 1.95, "Al", (110, 300), "COUNTERSINK · CONE")]),
    S("step", fig="FIG. 02 · COUNTERBORE", labels=[("pin", 1.3, "Bl", (60, 330), "FLAT-BOTTOMED STEP")]),
    S("sec", fig="FIG. 03 · SECTION", labels=[("pin", .7, "cone", (-60, -330), "CONE"), ("pin", 1.1, "stepc", (-40, -430), "STEP"), ("dim", 3.05, "Al", "Ar", -70, "82° / 90°")]),
    S("hero", fig="FIG. 04 · BOTH HIDDEN", labels=[("pin", .5, "A", (-40, -250), "FLUSH"), ("pin", .8, "B", (60, -330), "BELOW")]),
]
COVER = (0, 70, "Cone", "or step?", 1290)
