import os; D = os.environ.get("FRAMES", "/tmp/w/r/060")
LAYER = "MAKING"
END = ("Light only", "what matters.", "Light linking: a light affects only chosen objects.", "In Cycles since Blender 4.0.", "SOURCE: BLENDER 4.0 RELEASE NOTES")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("link", title=("Light only", "what matters.", 1450, 1.8), labels=[("tag", 2.0, (70, 1500), lambda i: "LIGHT LINKED: RING ONLY" if i >= 62 else "LIGHT LINKED: EVERYTHING", 9, 34)]),
    S("macro", fig="FIG. 02 · RING ONLY", labels=[("tag", .5, (70, 1440), "THE BLOCK IGNORES IT", 9, 34)]),
]
ENDSEC = 1.7
COVER = (0, 118, "Light only", "what matters.", 1450)
