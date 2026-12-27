import os; D = os.environ.get("FRAMES", "/tmp/w/r/066")
LAYER = "MAKING"
END = ("Off centre,", "on purpose.", "Two lines down, two across, nine equal parts.", "The term was first written down in 1797.", "SOURCE: WIKIPEDIA, RULE OF THIRDS")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("pan", title=("Off centre,", "on purpose.", 1440, 1.55), labels=[("line", .55, ((1/3, 0), (1/3, 1))), ("line", .55, ((2/3, 0), (2/3, 1))), ("line", .55, ((0, 1/3), (1, 1/3))), ("line", .55, ((0, 2/3), (1, 2/3))), ("tag", 1.95, (70, 1500), lambda i: "CENTRED" if i < 40 else "ON THE LINE" if i < 80 else "ON THE INTERSECTION", 9, 34)]),
    S("cap", fig="FIG. 02 · INTERSECTION", labels=[("line", .1, ((1/3, 0), (1/3, 1))), ("line", .1, ((2/3, 0), (2/3, 1))), ("line", .1, ((0, 1/3), (1, 1/3))), ("line", .1, ((0, 2/3), (1, 2/3)))]),
]
ENDSEC = 1.7
COVER = (0, 124, "Off centre,", "on purpose.", 1440)
