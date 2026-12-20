# -*- coding: utf-8 -*-
# Headless-проверка генератора дома: blender -b --factory-startup --python test_build.py
import sys, os, bpy, importlib, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import house_gen
importlib.reload(house_gen)

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)

t0 = __import__("time").time()
house_gen.build_all()
print("BUILD_TIME %.2fs" % (__import__("time").time() - t0))
objs = [o for o in bpy.data.objects if o.type == 'MESH']
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
print("OBJECTS", len(objs), "TRIS", tris)
# границы сцены
import mathutils
mn = mathutils.Vector((1e9, 1e9, 1e9)); mx = mathutils.Vector((-1e9, -1e9, -1e9))
for o in objs:
    for v in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(v)
        mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
        mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
print("BBOX min", tuple(round(v, 2) for v in mn), "max", tuple(round(v, 2) for v in mx))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GAME, "blender", "locations", "dom_stalinka.blend"))
print("TEST_BUILD_OK")
