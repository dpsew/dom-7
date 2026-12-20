# -*- coding: utf-8 -*-
# Headless-превью дома: blender -b dom_stalinka.blend --python render_house.py -- out.png mode
# mode: exterior | facade | cutaway | corridor
import bpy, sys, math
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = argv[0]
mode = argv[1] if len(argv) > 1 else "exterior"
scene = bpy.context.scene


def _show_all(lc):
    lc.hide_viewport = False
    lc.exclude = False
    for ch in lc.children:
        _show_all(ch)


_show_all(bpy.context.view_layer.layer_collection)

roof = bpy.data.objects.get("Кровля_плита")
if roof:
    roof.hide_render = (mode not in ("exterior", "facade"))

# ---- камера ----
cam_data = bpy.data.cameras.new("PreviewCam")
cam = bpy.data.objects.new("PreviewCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.clip_start = 0.05
cam_data.clip_end = 500.0

if mode == "exterior":
    pos, target, lens = Vector((38.0, -55.0, 15.5)), Vector((0.0, -0.5, 11.6)), 34
elif mode == "facade":
    pos, target, lens = Vector((0.0, -82.0, 12.0)), Vector((0.0, 0.0, 11.6)), 33
elif mode == "cutaway":
    pos, target, lens = Vector((25.0, -38.0, 45.0)), Vector((0.0, 0.2, 20.3)), 28
elif mode == "corridor":
    z0 = 3 * (3.0 + 0.3)  # 4-й этаж
    pos, target, lens = Vector((-3.8, 0.0, z0 + 1.62)), Vector((20.0, 0.0, z0 + 1.46)), 20
else:
    raise SystemExit("unknown mode")

cam.location = pos
cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
cam_data.lens = lens

# ---- свет ----
def _new_world(name):
    w = bpy.data.worlds.new(name)
    w.use_nodes = True
    scene.world = w
    return w, w.node_tree.nodes.get("Background")

if mode == "corridor":
    world, bg = _new_world("PreviewCorridorWorld")
    bg.inputs[0].default_value = (0.02, 0.025, 0.03, 1.0)
    bg.inputs[1].default_value = 0.25
    z0 = 3 * 3.3
    for x in (-22.0, -15.0, -8.0, -1.0, 6.0, 13.0, 20.0):
        ld = bpy.data.lights.new("CorrLight", 'POINT')
        ld.energy = 55.0
        ld.color = (1.0, 0.78, 0.55)
        ld.shadow_soft_size = 0.25
        lo = bpy.data.objects.new("CorrLight", ld)
        scene.collection.objects.link(lo)
        lo.location = (x, 0.0, z0 + 2.55)
elif bpy.data.objects.get("Свет_солнце_сумерки") is None:
    world, bg = _new_world("PreviewWorld")
    bg.inputs[0].default_value = (0.10, 0.12, 0.16, 1.0)
    bg.inputs[1].default_value = 1.0
    sun_data = bpy.data.lights.new("PreviewSun", 'SUN')
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.84, 0.68)
    sun_data.angle = math.radians(4.0)
    sun = bpy.data.objects.new("PreviewSun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(55), 0.0, math.radians(35))
# иначе используется штатный сумеречный свет сцены (Свет_и_атмосфера)

# ---- рендер ----
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass
scene.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
print("PREVIEW_RENDERED:", out)
