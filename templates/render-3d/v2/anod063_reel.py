import os; D = os.environ.get("FRAMES", "/tmp/w/r/063")
LAYER = "FORM"
END = ("Colour", "in the surface.", "Anodizing grows a porous oxide on aluminium.", "Dye enters the pores, then sealing closes them.", "SOURCE: XOMETRY")
def S(n, **k): return dict(src=f"{D}/{n}.mp4", track=f"{D}/{n}/track.json", **k)
SHOTS = [
    S("cap", title=("Colour", "in the surface.", 1440, 1.7), labels=[("pin", 1.75, "bare", (-20, -170), "BARE"), ("pin", 1.9, "dyed", (-120, 420), "ANODIZED")]),
    S("layer", fig="FIG. 02 · SCHEMATIC SECTION", labels=[("tag", .15, (70, 1560), lambda i: "OXIDE GROWS" if i < 48 else "PORES TAKE DYE" if i < 100 else "SEALED", 9, 34), ("pin", .3, "alu", (-60, -90), "ALUMINIUM")]),
]
ENDSEC = 1.7
COVER = (0, 74, "Colour", "in the surface.", 1440)
