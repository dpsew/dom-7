# -*- coding: utf-8 -*-
# Headless-рендер комнаты ГГ: blender -b dom_stalinka.blend --python render_gg_room.py -- out.png mode
# mode: "desk" (вид от двери на стол/монитор/ковёр) | "corner" (вид от окна на шкаф/полку/дверь)
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0]
mode = argv[1] if len(argv) > 1 else "desk"
scene = bpy.context.scene


def _show_all(lc):
    lc.hide_viewport = False
    lc.exclude = False
    for ch in lc.children:
        _show_all(ch)


_show_all(bpy.context.view_layer.layer_collection)

cd = bpy.data.cameras.new("GGCam")
cam = bpy.data.objects.new("GGCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam
cd.clip_start = 0.02
cd.clip_end = 200.0
if mode == "desk":
    pos = Vector((-20.38, -1.72, 1.62))
    target = Vector((-22.58, -4.30, 1.04))
    cd.lens = 17
else:
    pos = Vector((-23.48, -4.42, 1.62))
    target = Vector((-21.45, -2.45, 1.12))
    cd.lens = 16
cam.location = pos
cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out
try:
    scene.eevee.taa_render_samples = 48
except Exception:
    pass
scene.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
print("ROOM_RENDERED:", out)
