"""Pack a folder of rendered PNG frames into one near-lossless H.264 file.
blender -b -P encode.py -- <framesdir> <out.mp4>"""
import bpy, os, sys
src, out = sys.argv[sys.argv.index("--")+1:][:2]; src = os.path.abspath(src)
fs = sorted(f for f in os.listdir(src) if f.endswith(".png") and "part" not in f)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
im = bpy.data.images.load(os.path.join(src, fs[0])); w, h = im.size
sq = sc.sequence_editor_create(); st = sq.strips.new_image("f", os.path.join(src, fs[0]), 1, 1)
for f in fs[1:]: st.elements.append(f)
r = sc.render; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.fps = 30
sc.frame_start = 1; sc.frame_end = len(fs); sc.view_settings.view_transform = 'Standard'
try: r.image_settings.media_type = 'VIDEO'
except Exception: pass
r.image_settings.file_format = 'FFMPEG'; r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'; r.ffmpeg.ffmpeg_preset = 'GOOD'; r.ffmpeg.audio_codec = 'NONE'
r.filepath = os.path.abspath(out); r.use_file_extension = False; bpy.ops.render.render(animation=True); print("ENCODED", len(fs), out)
