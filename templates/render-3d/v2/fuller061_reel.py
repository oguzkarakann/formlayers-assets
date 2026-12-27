import os; D = os.environ.get("FRAMES", "/tmp/w/r/061")
LAYER = "STORY"
END = ("Triangles", "hold their shape.", "Buckminster Fuller, US Patent 2,682,235.", "Filed in 1951, granted on 29 June 1954.", "SOURCE: US PATENT 2,682,235")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("build", title=("Triangles", "hold their shape.", 1440, 1.9), labels=[("tag", 2.4, (70, 1500), "US 2,682,235 · 1954", 9, 34)]),
    S("hub", fig="FIG. 02 · HUB", labels=[("pin", .5, "hub", (-110, 330), "SIX STRUTS, SIX TRIANGLES")]),
]
ENDSEC = 1.7
COVER = (0, 128, "Triangles", "hold their shape.", 1440)
