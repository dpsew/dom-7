# -*- coding: utf-8 -*-
"""
Live bridge for Blender.
Запускает Blender GUI и раз в ~0.4 сек проверяет файл live/_cmd.py.
Если файл появился — выполняет его код внутри уже открытого Blender.
Результат (OK / ERROR + print) пишется в live/_log.txt.

Запуск:
  blender.exe --factory-startup --python live_bridge.py
"""
import bpy
import os
import sys
import time
import traceback
import io
import contextlib
from mathutils import Vector

LIVE_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "live"))
CMD = os.path.join(LIVE_DIR, "_cmd.py")
LOG = os.path.join(LIVE_DIR, "_log.txt")
HEART = os.path.join(LIVE_DIR, "_heartbeat.txt")
os.makedirs(LIVE_DIR, exist_ok=True)


# ----------------------------------------------------------------------------
# Helpers, доступные в каждом live-скрипте
# ----------------------------------------------------------------------------
def win():
    return bpy.context.window_manager.windows[0]


def log(msg):
    print(msg)


def reset_scene():
    """Полностью очистить сцену и данные (объекты, меши, материалы, коллекции)."""
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                  bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            if item.users == 0:
                try:
                    block.remove(item)
                except Exception:
                    pass
    try:
        bpy.data.orphans_purge(do_recursive=True)
    except Exception:
        pass
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0


def get_collection(name, parent=None):
    coll = bpy.data.collections.get(name)
    if coll is None:
        coll = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def mat(name, color, rough=0.85, metallic=0.0):
    """Простой Principled-материал. color = (r, g, b) 0..1."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    r, g, b = color
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    m.diffuse_color = (r, g, b, 1.0)
    return m


def box(name, x0, x1, y0, y1, z0, z1, material=None, coll=None):
    """Прямоугольный параллелепипед по границам. Возвращает объект."""
    verts = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 3, 2, 1),  # низ
        (4, 5, 6, 7),  # верх
        (0, 1, 5, 4),  # -Y
        (1, 2, 6, 5),  # +X
        (2, 3, 7, 6),  # +Y
        (3, 0, 4, 7),  # -X
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    target = coll or bpy.context.scene.collection
    target.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def set_shading(mode='MATERIAL'):
    """mode: WIREFRAME, SOLID, MATERIAL, RENDERED"""
    for area in win().screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.shading.type = mode


def set_view(direction=(1.0, -1.2, 0.9), target=(2.0, 1.5, 1.0),
             distance=9.0, shading='MATERIAL', overlays=False, lens=35,
             camera=False):
    """
    Поставить вьюпорт в перспективу: камера смотрит на target со стороны direction.
    direction — вектор ОТ target К глазам.
    """
    for area in win().screen.areas:
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        r3d = space.region_3d
        if camera:
            r3d.view_perspective = 'CAMERA'
        else:
            r3d.view_perspective = 'PERSP'
            d = Vector(direction).normalized()
            r3d.view_rotation = (-d).to_track_quat('-Z', 'Y')
            r3d.view_location = Vector(target)
            r3d.view_distance = float(distance)
        space.shading.type = shading
        space.overlay.show_overlays = bool(overlays)
        space.lens = lens
        space.clip_start = 0.05
        space.clip_end = 500.0
        area.tag_redraw()


def look_through_camera(cam_name=None, shading='MATERIAL', overlays=False):
    """Переключить вьюпорт в камеру (или на конкретную камеру)."""
    for area in win().screen.areas:
        if area.type != 'VIEW_3D':
            continue
        space = area.spaces.active
        r3d = space.region_3d
        if cam_name:
            space.camera = bpy.data.objects.get(cam_name)
        r3d.view_perspective = 'CAMERA'
        space.shading.type = shading
        space.overlay.show_overlays = bool(overlays)
        area.tag_redraw()


def deselect_all():
    for o in bpy.context.view_layer.objects:
        try:
            o.select_set(False)
        except Exception:
            pass


def select_only(names):
    deselect_all()
    objs = []
    for n in ([names] if isinstance(names, str) else names):
        o = bpy.data.objects.get(n)
        if o:
            o.select_set(True)
            objs.append(o)
    if objs:
        bpy.context.view_layer.objects.active = objs[0]


def save_blend(path=None):
    path = path or os.path.join(os.path.dirname(LIVE_DIR), "locations", "floor01.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path)
    return path


# ----------------------------------------------------------------------------
# Мост
# ----------------------------------------------------------------------------
def _write_log(text):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(time.strftime("[%H:%M:%S] ") + text + "\n")
    except Exception:
        pass


def _run_cmd():
    if not os.path.exists(CMD):
        return
    try:
        with open(CMD, "r", encoding="utf-8") as f:
            code = f.read()
        os.remove(CMD)
    except Exception as e:
        _write_log("READ FAIL: %r" % (e,))
        return
    buf = io.StringIO()
    _g["__name__"] = "__live__"
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            exec(compile(code, "live_cmd.py", "exec"), _g)
        out = buf.getvalue().strip()
        _write_log("OK" + ("\n" + out if out else ""))
    except Exception:
        out = buf.getvalue().strip()
        _write_log("ERROR" + ("\n" + out if out else "") + "\n" + traceback.format_exc())


def _poll():
    try:
        with open(HEART, "w", encoding="utf-8") as f:
            f.write(str(time.time()))
        _run_cmd()
    except Exception:
        pass
    return 0.35


# экспортируем helpers в globals моста — они будут видны в exec
_g = globals()
bpy.app.timers.register(_poll, first_interval=0.6, persistent=True)
_write_log("BRIDGE STARTED (Blender %s)" % bpy.app.version_string)
