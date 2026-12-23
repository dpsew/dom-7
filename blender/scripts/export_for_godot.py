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


# --- 5. Данные для света, атмосферы и интерактива квартир в Godot -> apartment_lights.json ---
try:
    import json as _json
    import sys as _sys
    _sys.path.insert(0, _HERE)
    import apartments as _apart
    import house_gen as _hg

    lights = []        # [x, y, z, on, sw]  прихожая/коридор квартиры (group 0)
    room_lights = []   # [x, y, z, cold, on] жилые комнаты (group 1)
    lamps = []         # [x, y, z, cold, on, group, light_idx, sw_x, sw_y, sw_z, sw_yaw, apt_num]
    tvs = []           # [x, y, z, on, apt_num]
    radios = []        # [x, y, z, axis, w, ht, apt_num]
    doors = []         # [x0, x1, z_wall, floor, apt_num, hall_on, hall_light_idx, seed] — пороги квартир
    mailboxes = []     # [x, y, z, num]
    apt_doors = []     # [x_e0, x_e1, side (-1 север / +1 юг), apt_num] — створки входных дверей квартир

    def _gd(ap, u, v, h, z0):
        x = ap["x0"] + u
        yg = 1.38 + v
        if ap["side"] == "S":
            yg = -yg
        return [round(x, 3), round(z0 + h, 3), round(-yg, 3)]

    def _sw_pos(ap, su, sv, face, z0):
        # точка выключателя чуть вынесена со стены внутрь комнаты (чтобы её не перекрывала стена)
        p = _gd(ap, su, sv, 1.26, z0)
        sign_v = -1.0 if ap["side"] == "N" else 1.0    # куда смотрит +v по оси z в Godot
        if face == "S":
            p[2] = round(p[2] + sign_v * 0.016, 3)
        elif face == "N":
            p[2] = round(p[2] - sign_v * 0.016, 3)
        elif face == "W":
            p[0] = round(p[0] + 0.016, 3)
        else:
            p[0] = round(p[0] - 0.016, 3)
        return p

    hall_light_idx = {}
    for _n in range(1, 8):
        _z0 = (_n - 1) * _hg.H_STORY
        for _grp in _apart.collect_apt_fixtures(_n, _z0):
            _ap = _grp["ap"]
            _num = _ap["num"]
            _side = _ap["side"]
            _hall = None
            _corr = None
            _living = []
            for _lp in _grp["lamps"]:
                if _lp["kind"] == "hall":
                    _hall = _lp
                elif _lp["kind"] == "corridor":
                    _corr = _lp
                elif _lp["kind"] == "living":
                    _living.append(_lp)
            # прихожая: интерактивная лампа + выключатель у двери
            if _hall is not None:
                _on = _hall["mat"] in ("lamp_w", "lamp_c")
                _cold = 1 if _hall["mat"] == "lamp_c" else 0
                _p = _gd(_ap, _hall["u"], _hall["v"], 2.35, _z0)
                _hidx = len(lights)
                lights.append([_p[0], _p[1], _p[2], 1 if _on else 0, 1])
                hall_light_idx[_num] = _hidx
                _bp = _gd(_ap, _hall["u"], _hall["v"], 2.59, _z0)
                _sw = _grp["switches"].get(_hall["ri"])
                if _sw is not None:
                    _su, _sv, _face = _sw
                    _sp = _sw_pos(_ap, _su, _sv, _face, _z0)
                    _yaw = 0.0 if _face in ("S", "N") else 1.5708
                else:
                    _sp = _bp
                    _yaw = 0.0
                lamps.append([_bp[0], _bp[1], _bp[2], _cold, 1 if _on else 0, 0, _hidx,
                              _sp[0], _sp[1], _sp[2], _yaw, _num])
            # коридорчик T4/T5: статичный плафон в меше + отдельный свет
            if _corr is not None:
                _on = _corr["mat"] in ("lamp_w", "lamp_c")
                _p = _gd(_ap, _corr["u"], _corr["v"], 2.35, _z0)
                lights.append([_p[0], _p[1], _p[2], 1 if _on else 0, 0])
            # жилые комнаты: свет + интерактивный плафон + выключатель у двери
            for _lp in _living:
                _on = _lp["mat"] in ("lamp_w", "lamp_c")
                _cold = 1 if _lp["mat"] == "lamp_c" else 0
                _p = _gd(_ap, _lp["u"], _lp["v"], 2.62, _z0)
                _ri = len(room_lights)
                room_lights.append([_p[0], _p[1], _p[2], _cold, 1 if _on else 0])
                _sw = _grp["switches"].get(_lp["ri"])
                if _sw is None:
                    continue
                _su, _sv, _face = _sw
                _bp = _gd(_ap, _lp["u"], _lp["v"], 2.59, _z0)
                _sp = _sw_pos(_ap, _su, _sv, _face, _z0)
                _yaw = 0.0 if _face in ("S", "N") else 1.5708
                lamps.append([_bp[0], _bp[1], _bp[2], _cold, 1 if _on else 0, 1, _ri,
                              _sp[0], _sp[1], _sp[2], _yaw, _num])
            for _tv in _grp["tvs"]:
                _p = _gd(_ap, _tv["u"], _tv["v"], _tv["h"], _z0)
                tvs.append([_p[0], _p[1], _p[2], 1 if _tv["on"] else 0, _num])
            for _rd in _grp["radios"]:
                _p = _gd(_ap, _rd["u"], _rd["v"], _rd["h"], _z0)
                radios.append([_p[0], _p[1], _p[2], 0 if _rd["axis"] == "x" else 1,
                               round(_rd["w"], 3), round(_rd["ht"], 3), _num])
            # порог двери квартиры: свет из щели под дверью + звуки за дверью
            _e0, _e1 = _ap["entry"]
            _hall_on = 1 if (_hall is not None and _hall["mat"] in ("lamp_w", "lamp_c")) else 0
            _hli = hall_light_idx.get(_num, -1)
            doors.append([round(_e0, 3), round(_e1, 3), -1.0 if _side == "N" else 1.0, _n, _num,
                          _hall_on, _hli, (_num * 37 + 11) % 100])
            _de = _grp.get("doors", [0.0, 0.0])
            apt_doors.append([round(_ap["x0"] + _de[0], 3), round(_ap["x0"] + _de[1], 3),
                              -1 if _side == "N" else 1, _num])
    # почтовые ящики в вестибюлях всех 5 подъездов 1-го этажа (4×5 в каждом подъезде, номера 1..100)
    _yw = -_hg.IY + 0.035
    for _k in range(_hg.N_SEC):
        _bx0 = _hg.CORES[_k][0] + 3.54
        for _r in range(4):
            for _c in range(5):
                _cx = _bx0 + (_c + 0.5) * (1.30 / 5.0)
                _cy = 0.95 + (_r + 0.5) * ((1.78 - 0.95) / 4.0)
                _mz = -(_yw + 0.075)
                _bnum = _k * 20 + _r * 5 + _c + 1
                mailboxes.append([round(_cx, 3), round(_cy, 3), round(_mz, 3), _bnum])
    _out = os.path.join(_GAME, "godot", "scripts", "apartment_lights.json")
    with open(_out, "w", encoding="utf-8") as _f:
        _json.dump({"lights": lights, "room_lights": room_lights, "lamps": lamps,
                    "tvs": tvs, "radios": radios, "doors": doors, "mailboxes": mailboxes,
                    "apt_doors": apt_doors}, _f)
    print("APARTMENT_LIGHTS lights=%d room_lights=%d lamps=%d tvs=%d radios=%d doors=%d mailboxes=%d apt_doors=%d -> %s" % (
        len(lights), len(room_lights), len(lamps), len(tvs), len(radios), len(doors), len(mailboxes), len(apt_doors), _out))
except Exception as _e:
    import traceback as _tb
    _tb.print_exc()
    print("APARTMENT_LIGHTS error:", _e)
