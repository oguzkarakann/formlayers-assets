import os; D = os.environ.get("FRAMES", "/tmp/w/r/052")
LAYER = "STORY"
END = ("Form ever", "follows function.", "“…and this is the law.” Louis Sullivan, 1896.", "Base, shaft, capital: the office tower as a column.", "SOURCE: LIPPINCOTT'S MAGAZINE, MARCH 1896")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("build", title=("Form ever", "follows function.", 1420, 1.5), labels=[("pin", 1.85, "base", (120, 260), "BASE"), ("pin", 2.1, "shaft", (110, -60), "SHAFT · OFFICE TIERS"), ("pin", 3.0, "cap", (110, -75), "CAPITAL · ATTIC")]),
    S("top", head=False, fig="FIG. 02 · IDENTICAL TIERS", labels=[("pin", .35, "tier", (-120, 300), "THE SAME FLOOR × 11")]),
]
ENDSEC = 1.8
COVER = (0, 118, "Form ever", "follows function.", 1430)
