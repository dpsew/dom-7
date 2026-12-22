# -*- coding: utf-8 -*-
"""
Подготовка сцены к экспорту в Godot (.glb):
  * открывает dom_stalinka.blend (запуск через blender -b ... --python export_for_godot.py -- out.glb);
  * убирает дверные полотна, которые должны быть открыты (дверь комнаты ГГ и входные двери подъездов);
  * «запекает» UV-трансформации (tile / offset / flip) в UV-координаты и заменяет материалы
    на простые Principled + Image Texture (иначе glTF-экспорттер не понимает наши Mapping/HueSat-цепочки);
  * экспортирует все меши дома и комнаты ГГ в один .glb (без света и камер).
Сам .blend не сохраняется.
"""
import bpy
import bmesh
import sys
import os

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
_HERE = os.path.dirname(os.path.abspath(__file__))
_GAME = os.path.dirname(os.path.dirname(_HERE))
OUT = argv[0] if argv else os.path.join(_GAME, "godot", "assets", "house", "dom_stalinka.glb")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

# --- 1. Показать всё скрытое ---
for lc in bpy.context.view_layer.layer_collection.children:
    lc.hide_viewport = False
    lc.exclude = False


def _unhide(lc):
    lc.hide_viewport = False
    lc.exclude = False
    for ch in lc.children:
        _unhide(ch)


_unhide(bpy.context.view_layer.layer_collection)
for o in bpy.data.objects:
    try:
        o.hide_set(False)
        o.hide_viewport = False
        o.hide_render = False
    except Exception:
        pass

# --- 2. Убрать дверные полотна, которые в прототипе открыты ---
def remove_faces_in_aabbs(obj_name, aabbs):
    obj = bpy.data.objects.get(obj_name)
    if obj is None or obj.type != 'MESH':
        print("  [skip] нет объекта", obj_name)
        return
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    to_del = []
    for f in bm.faces:
        c = f.calc_center_median()
        for (x0, x1, y0, y1, z0, z1) in aabbs:
            if x0 <= c.x <= x1 and y0 <= c.y <= y1 and z0 <= c.z <= z1:
                to_del.append(f)
                break
    bmesh.ops.delete(bm, geom=to_del, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    print("  убрано граней: %d из %s" % (len(to_del), obj_name))


print("[1/4] Открываем входные двери подъездов (двери квартир открыты в самой геометрии)...")
entr_abbs = []
# центры подъездов: STAIR_X центры при L_EXT=90, W_EXT=20 (ступицы у торцов)
import math as _m
_C = 44.49 - 5.1 / 2.0
for c in (-_C, _C):
    entr_abbs.append((c - 0.95, c + 0.95, -10.1, -9.7, 0.0, 2.4))
remove_faces_in_aabbs("Э1_Двери_подъездов", entr_abbs)

# --- 3. Материалы и UV ---
print("[2/4] Готовим простые материалы и печём UV...")


def find_bsdf(mat):
    if not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeBsdfPrincipled':
            return n
    return None


def analyze(mat):
    """Возвращает dict: image/loc/scale/ext/interp/rough/metallic/color/emission."""
    bsdf = find_bsdf(mat)
    info = {"image": None, "loc": (0.0, 0.0), "scale": (1.0, 1.0), "ext": 'REPEAT', "interp": 'Linear',
            "rough": 0.85, "metallic": 0.0, "color": (0.5, 0.5, 0.5), "em_color": None, "em_strength": 0.0,
            "uses_uv": False}
    if bsdf is not None:
        info["rough"] = float(bsdf.inputs["Roughness"].default_value)
        info["metallic"] = float(bsdf.inputs["Metallic"].default_value)
        try:
            if not bsdf.inputs["Base Color"].is_linked:
                bc = bsdf.inputs["Base Color"].default_value
                info["color"] = (bc[0], bc[1], bc[2])
            else:
                dc = mat.diffuse_color
                info["color"] = (dc[0], dc[1], dc[2])
        except Exception:
            pass
        try:
            es = float(bsdf.inputs["Emission Strength"].default_value)
            ec = bsdf.inputs["Emission Color"].default_value
            if es > 0.001 and (ec[0] + ec[1] + ec[2]) > 0.001:
                info["em_color"] = (ec[0], ec[1], ec[2])
                info["em_strength"] = es
        except Exception:
            pass
    if mat.use_nodes:
        tex = None
        mp = None
        for n in mat.node_tree.nodes:
            if n.bl_idname == 'ShaderNodeTexImage' and n.image is not None:
                tex = n
            elif n.bl_idname == 'ShaderNodeMapping':
                mp = n
        if tex is not None:
            info["image"] = tex.image
            info["ext"] = tex.extension
            info["interp"] = tex.interpolation
            info["uses_uv"] = True
            if mp is not None:
                l = mp.inputs["Location"].default_value
                s = mp.inputs["Scale"].default_value
                info["loc"] = (float(l[0]), float(l[1]))
                info["scale"] = (float(s[0]), float(s[1]))
            # эмиссия у текстовых материалов (не используется, но на всякий случай)
            return info
    return info


def make_simple(orig, info):
    m = bpy.data.materials.new(orig.name + "_GL")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Roughness"].default_value = info["rough"]
    bsdf.inputs["Metallic"].default_value = info["metallic"]
    if info["image"] is not None:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = info["image"]
        tex.extension = info["ext"]
        tex.interpolation = info["interp"]
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        c = info["color"]
        bsdf.inputs["Base Color"].default_value = (c[0], c[1], c[2], 1.0)
    if info["em_color"] is not None:
        e = info["em_color"]
        bsdf.inputs["Emission Color"].default_value = (e[0], e[1], e[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = info["em_strength"]
    return m


ROOTS = ("ДОМ_СТАЛИНКА", "Комната_ГГ")


def collect_mesh_objects():
    res = []

    def rec(coll):
        for o in coll.objects:
            if o.type == 'MESH':
                res.append(o)
        for ch in coll.children:
            rec(ch)

    for rn in ROOTS:
        c = bpy.data.collections.get(rn)
        if c is not None:
            rec(c)
    return res


meshes = collect_mesh_objects()
print("  мешей к экспорту:", len(meshes))

mat_cache = {}
done_mesh = set()
for obj in meshes:
    me = obj.data
    if me.name in done_mesh:
        continue
    done_mesh.add(me.name)
    slot_infos = {}
    for si, mat in enumerate(me.materials):
        if mat is None:
            slot_infos[si] = None
            continue
        key = mat.name
        if key not in mat_cache:
            info = analyze(mat)
            simple = make_simple(mat, info)
            mat_cache[key] = (info, simple)
            print("   mat %-32s -> %s%s" % (mat.name, "IMG" if info["image"] is not None else "color",
                                            (" scale(%.3f,%.3f)" % info["scale"]) if info["uses_uv"] else ""))
        info, simple = mat_cache[key]
        slot_infos[si] = info
        me.materials[si] = simple
    uvl = me.uv_layers.active
    if uvl is None:
        continue
    if not any(i is not None and i["uses_uv"] for i in slot_infos.values()):
        continue
    for poly in me.polygons:
        inf = slot_infos.get(poly.material_index)
        if inf is None or not inf["uses_uv"]:
            continue
        lx, ly = inf["loc"]
        sx, sy = inf["scale"]
        for li in poly.loop_indices:
            uv = uvl.data[li].uv
            uvl.data[li].uv = (lx + sx * uv[0], ly + sy * uv[1])

# --- 4. Экспорт ---
print("[3/4] Выделяем меши и экспортируем...")
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
if meshes:
    bpy.context.view_layer.objects.active = meshes[0]

print("[4/4] GLB ->", OUT)
kwargs = dict(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True,
              export_yup=True, export_texcoords=True, export_normals=True, export_materials='EXPORT',
              export_image_format='AUTO', export_cameras=False, export_lights=False, export_extras=False,
              export_animations=False)
try:
    bpy.ops.export_scene.gltf(**kwargs)
except TypeError as e:
    print("  fallback export args:", e)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_apply=True)
print("EXPORT_DONE size_MB=%.2f" % (os.path.getsize(OUT) / 1048576.0))


# --- 5. Данные для света квартир в Godot: точка лампы в прихожей/коридоре каждой квартиры ---
try:
    import json as _json
    import sys as _sys
    _sys.path.insert(0, _HERE)
    import apartments as _apart
    lights = []
    for _n in range(1, 8):
        _z0 = (_n - 1) * 3.3
        for _apt in _apart.plan_floor(_n):
            _rm = None
            for _r in _apt["rooms"]:
                if _r["kind"] == "corridor":
                    _rm = _r
                    break
            if _rm is None:
                for _r in _apt["rooms"]:
                    if _r["kind"] == "hall":
                        _rm = _r
                        break
            if _rm is None:
                continue
            _u = (_rm["u0"] + _rm["u1"]) / 2.0
            _v = (_rm["v0"] + _rm["v1"]) / 2.0
            _x = _apt["x0"] + _u
            _yg = 1.38 + _v
            if _apt["side"] == "S":
                _yg = -_yg
            # координаты Godot: (x, z_blender, -y_blender)
            lights.append([round(_x, 3), round(_z0 + 2.35, 3), round(-_yg, 3)])
    # лампы в жилых комнатах (только включённые: тёплые/холодные), для локального света в квартирах
    room_lights = []
    try:
        for _n in range(1, 8):
            for _lm in _apart.collect_room_lights(_n, (_n - 1) * 3.3):
                if _lm["kind"] != "living":
                    continue
                _p = _lm["pos"]
                room_lights.append([_p[0], _p[1], _p[2], 1 if _lm["mat"] == "lamp_c" else 0])
    except Exception as _e2:
        print("ROOM_LIGHTS error:", _e2)
    _out = os.path.join(_GAME, "godot", "scripts", "apartment_lights.json")
    with open(_out, "w", encoding="utf-8") as _f:
        _json.dump({"lights": lights, "room_lights": room_lights}, _f)
    print("APARTMENT_LIGHTS", len(lights), "ROOM_LIGHTS", len(room_lights), "->", _out)
except Exception as _e:
    print("APARTMENT_LIGHTS error:", _e)
