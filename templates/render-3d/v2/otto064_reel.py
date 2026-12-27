import os; D = os.environ.get("FRAMES", "/tmp/w/r/064")
LAYER = "STORY"
END = ("Let the film", "find the form.", "Frei Otto studied soap films for light structures.", "Munich Olympic Stadium, 1972, with G. Behnisch.", "SOURCES: DEZEEN, WIKIPEDIA")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("rise", light=True, title=("Let the film", "find the form.", 1440, 1.9), labels=[("tag", 2.4, (70, 1500), "TENSION SHAPES THE SURFACE", 9, 34)]),
    S("tip", light=True, fig="FIG. 02 · SOAP FILM"),
]
ENDSEC = 1.7
COVER = (0, 110, "Let the film", "find the form.", 1440)
