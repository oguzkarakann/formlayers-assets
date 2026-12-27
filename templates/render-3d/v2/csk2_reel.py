import os; D = os.environ.get("FRAMES", "/tmp/w/r/049")
LAYER = "FORM"
END = ("Cone", "or step?", "Countersink: a cone, so the screw head sits flush.", "Counterbore: a flat step that hides a cap screw.", "SOURCE: XOMETRY")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("cone", range=(0, 68), title=("Cone", "or step?", 1290, 1.45), labels=[("pin", 1.7, "Al", (110, 300), "COUNTERSINK")]),
    S("step", range=(3, 60), fig="FIG. 02 · COUNTERBORE", labels=[("pin", 1.1, "Bl", (60, 330), "FLAT STEP")]),
    S("sec", range=(8, 116), fig="FIG. 03 · SECTION", labels=[("pin", .5, "cone", (-60, -330), "CONE"), ("pin", .8, "stepc", (-40, -430), "STEP"), ("dim", 2.5, "Al", "Ar", -70, "82° / 90°")]),
]
ENDSEC = 1.7
COVER = (0, 66, "Cone", "or step?", 1290)
