# 3D render pipeline (conceptfab-quality standard, approved 2026-12-15)
- Setup: `python3 -m venv /tmp/bv && /tmp/bv/bin/pip install bpy` (Blender 5.x, Cycles CPU). Fonts: sparse clone of github.com/google/fonts (ofl/fraunces, ofl/ibmplexmono) to /tmp/gf; Inter local.
- Scenes: blender_scene.py (aluminium puck), blender_living_hinge.py (flip-top cap), knob.py (roughness knob), scene_dolly.py (dolly zoom). Args: `-- <out.png> <shot> <WxH> <samples> [extra]`. Reel frames 1296x2304 @96 (~5 min) or 1080x1920 @48-64 for sequences.
- Reel: reel3.py <shots.txt> <out.mp4> (see *_shots.txt: LAYER/T1/T2/L1/L2/SRC lines, then shots; FLEX lines = stop-motion sequences). Paths in scripts point to /tmp/fl and /tmp/gf; adjust.
- Cover: cover2.py <img> <out> <word1> <word2-italic> <label> <y> <size>.
- Style rules: render-style-guide.md.
