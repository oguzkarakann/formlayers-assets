import os; D = os.environ.get("FRAMES", "/tmp/w/r/057")
LAYER = "STORY"
END = ("No frame,", "just bricks.", "Florence, c. 1420 to 1436: no fixed centring.", "Herringbone brickwork carried each fresh course.", "SOURCES: WORLD HISTORY ENCYCLOPEDIA, WIKIPEDIA")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("rise", title=("No frame,", "just bricks.", 330, 1.6), labels=[("pin", 2.3, "cu", (90, 420), "HERRINGBONE BRICKS")]),
    S("under", head=False, labels=[("tag", .15, (70, 318), "FIG. 02 · SEEN FROM BELOW"), ("tag", .7, (70, 1440), "NO CENTRING", 9, 34)]),
]
ENDSEC = 1.8
COVER = (0, 117, "No frame,", "just bricks.", 330)
