import os; D = os.environ.get("FRAMES", "/tmp/w/r/058")
LAYER = "MAKING"
END = ("One thin layer,", "a whole spectrum.", "Only the film thickness changes.", "Principled BSDF, Cycles, Blender 4.2 and later.", "SOURCE: BLENDER 4.2 LTS RELEASE NOTES")
def ss(t): t = max(0., min(1., t)); return t*t*t*(t*(6*t-15)+10)
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", light=True, **k)
SHOTS = [
    S("sweep", title=("One thin layer,", "a whole spectrum.", 330, 1.5), labels=[("tag", .1, (70, 1440), lambda i: "FILM %3d NM" % round(560*ss((i-6)/112)), 9, 34)]),
    S("bands", fig="FIG. 02 · THIN FILM", labels=[("tag", .1, (70, 1440), lambda i: "FILM %3d NM" % round(230+200*i/65), 9, 34)]),
]
ENDSEC = 1.6
COVER = (0, 62, "One thin layer,", "a whole spectrum.", 330)
