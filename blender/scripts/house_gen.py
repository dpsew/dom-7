# -*- coding: utf-8 -*-
"""
Параметрический генератор 7-этажной «сталинки» коридорного типа — тёмная версия
под сеттинг психологического хоррора (постсоветский панк, PS2).

Ориентиры сталинок:
  - кирпичные стены 50-70 см (наружные 0.51 м — 2 кирпича);
  - потолки 3.0-3.2 м (чистыми 3.0 м, перекрытие 0.30 м, шаг этажа 3.30 м);
  - длинный коридор 1.5-2 м (1.8 м), лестницы в торцах, двухмаршевые;
  - фасад: цоколь, рустованный 1-й этаж, пилястры, пояса, сандрики, карниз, парапет.

Тёмная версия добавляет:
  - грязную штукатурку с потёками (процедурный шум), тёмную палитру;
  - два подъезда на южном фасаде (порталы, козырьки, крыльцо, тусклые фонари);
  - окна в трёх состояниях: тёмные, заколоченные фанерой, открытые; на каждом
    этаже 2 окна тускло светятся «цветом греха» этажа;
  - коридоры с двухцветной покраской (масляная краска снизу, облезлая побелка сверху);
  - бетонные потолки-побелка (низ перекрытия), тёмные лестницы;
  - мёртвые деревья и уличные фонари во дворе, сумеречный свет.

Координаты: X — вдоль дома (центр 0), Y — поперёк (центр 0), Z — вверх.
"""
import bpy
import math
import os
import random
from mathutils import Vector, Quaternion

# ============================ ПАРАМЕТРЫ ============================
FLOORS = 7
GG_FLOOR = 6                     # комната ГГ (Серёги) — южная квартира №0 на 6-м этаже (Алчность)
H_CLEAR = 3.00
H_SLAB = 0.30
H_STORY = H_CLEAR + H_SLAB      # 3.30 м
T_EXT = 0.51                    # наружные стены (2 кирпича)
INNER_D = 3.60                   # глубина входной зоны квартиры (прихожая/кухня/санузел)
OUTER_D = 4.51                   # глубина жилых комнат у фасада
T_INT = 0.10                     # перегородки внутри квартир
T_CORR = 0.38                   # стены коридора (1.5 кирпича)
T_PART = 0.25                   # перегородки между комнатами
T_STAIR = 0.38                  # стена между лестничной клеткой и комнатами
L_EXT = 90.0
W_EXT = 20.0
CORR_W = 2.00
ROOMS_PER_SIDE = 9
STAIR_L = 5.10
WIN_W, WIN_H, WIN_SILL = 1.25, 1.80, 0.80
DOOR_W, DOOR_H = 0.95, 2.20
N_RISERS = 10
RISER = H_STORY / (2.0 * N_RISERS)   # 0.165 м
GOING = 0.27
MID_DEPTH = 1.30
RUN = (N_RISERS - 1) * GOING         # 2.43 м
HOLE_Y = 1.50
DADO_H = 1.50                        # высота масляной панели в коридоре
ENTR_W, ENTR_H = 1.70, 2.35          # подъездная дверь на южном фасаде

# Светящиеся окна по этажам: (комната idx, окно 0..1). Юг: idx секции 0..4 (большая кв.), север: idx 0..9 (пары малых кв.)
GLOW_WINDOWS = {
    1: [(1, 0), (7, 1)],
    2: [(3, 1), (8, 0)],
    3: [(0, 0), (6, 1)],
    4: [(2, 0), (9, 1)],
    5: [(4, 1), (5, 0)],
    6: [(1, 1), (8, 1)],
    7: [(2, 1), (7, 0)],
}
# ПОРЯДОК ГРЕХОВ ПОД ЛИЧНОСТЬ ГГ (хикки-задрот, дотер, живёт один, в сети и в играх
# ведёт себя как полу-скуф: высокомерный, завистливый, токсичный, жадный):
#   1 Гордыня   — высокомерие в играх и в интернете
#   2 Зависть   — зависть нормисам с их «прекрасной жизнью», соцсетями и девушками
#   3 Чревоугодие — обжорство, доставка, энергетики
#   4 Блуд      — «отношения» через интернет, вкладки, парасоциалка
#   5 Гнев      — раздражительный агрессор за ПК и в комментариях
#   6 Алчность  — жадный собственник, всё «моё»
#   7 Уныние    — апатия, отчаяние, суицидальные наклонности
# Цвета «грехов»: (RGB, сила свечения)
GLOW_COLORS = {
    1: ((0.72, 0.70, 1.00), 2.7),   # Гордыня — холодный бело-фиолетовый
    2: ((0.20, 0.80, 0.30), 2.1),   # Зависть — ядовито-зелёный
    3: ((0.95, 0.60, 0.15), 2.1),   # Чревоугодие — жирный янтарный
    4: ((0.85, 0.10, 0.10), 2.3),   # Блуд — продавленный красный
    5: ((1.00, 0.25, 0.06), 2.9),   # Гнев — оранжево-красный
    6: ((0.95, 0.68, 0.18), 2.1),   # Алчность — золотой
    7: ((0.85, 0.62, 0.25), 1.5),   # Уныние — тусклый жёлтый
}

# Надписи-трафареты на глухих стенах лестничных клеток (южный фасад, этажи 2-7;
# 1-й этаж занят подъездом, поэтому он пишется на северном фасаде)
SIN_WORDS = {1: "ГОРДЫНЯ", 2: "ЗАВИСТЬ", 3: "ЧРЕВОУГОДИЕ", 4: "БЛУД",
             5: "ГНЕВ", 6: "АЛЧНОСТЬ", 7: "УНЫНИЕ"}
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V", 6: "VI", 7: "VII"}
# Цвета краски для надписей (выцветшие, запылённые трафареты в тон греху этажа)
PAINT_COLORS = {
    1: (0.76, 0.75, 0.80),
    2: (0.44, 0.56, 0.42),
    3: (0.74, 0.62, 0.38),
    4: (0.60, 0.30, 0.26),
    5: (0.72, 0.38, 0.25),
    6: (0.74, 0.64, 0.40),
    7: (0.72, 0.63, 0.44),
}
# Трафареты в коридорах этажей — голос дома, под каждого греха ГГ
STENCILS = {
    1: "ТЫ ЛУЧШЕ ВСЕХ",            # гордыня в играх и в сети
    2: "У НИХ ВСЁ ЕСТЬ",           # зависть нормисам
    3: "ЕЩЁ ОДИН ЗАКАЗ",           # обжорство
    4: "ЗАКРОЙ ЭТУ ВКЛАДКУ",       # блуд
    5: "ТИШЕ",                     # гнев, токсичность
    6: "НЕ ОТДАВАЙ СВОЁ",          # жадность, собственник
    7: "НИКТО НЕ ПРИДЁТ",          # уныние, отчаяние
}

# ============================ ПРОИЗВОДНЫЕ ============================
HX = L_EXT / 2.0
HY = W_EXT / 2.0
IX = HX - T_EXT
IY = HY - T_EXT
CORR_Y0, CORR_Y1 = -CORR_W / 2.0, CORR_W / 2.0
# ---------- 5 подъездов (секций) ----------
# Планировка «как в жизни»: дом разделён на N_SEC секций шириной SEC_P ≈ 17.8 м. В каждой секции:
#   * лестнично-лифтовой узел (кабина 5.10 м) у западной границы секции: свой вход с южного фасада, лестница,
#     лифт на восточной стене кабины (дверь смотрит в кабину), почтовые ящики, табличка «ПОДЪЕЗД N»;
#   * крыло квартир к востоку от кабины (≈ 11.94 м): на юг (к улице) — одна большая 3-комн. квартира,
#     на север (во двор) — две компактные квартиры (1-комн. и 2-комн. «малосемейки») с общим коридором.
# 3 квартиры на этаж в секции → 15 на этаже, 105 квартир; сквозная нумерация по этажам:
#   этаж f: (f-1)*15+1 .. f*15, в секции k: № (f-1)*15 + k*3 + {1: сев.-левая, 2: южная большая, 3: сев.-правая}.
#   Квартира № 77 = 6-й этаж, секция 1 (подъезд 1), №2 — большая южная квартира ГГ (T4GG).
N_SEC = 5
SEC_P = 2.0 * IX / N_SEC
CORES = [(-IX + k * SEC_P, -IX + k * SEC_P + STAIR_L) for k in range(N_SEC)]      # кабины лестниц (x0, x1)
WING_X0 = [CORES[k][1] + T_STAIR for k in range(N_SEC)]                            # начало крыла квартир секции
WING_X1 = [(CORES[k + 1][0] - T_STAIR) if k < N_SEC - 1 else IX for k in range(N_SEC)]
WINGS = [(WING_X0[k], WING_X1[k]) for k in range(N_SEC)]
CORE_INNER = [(CORES[k][1], WING_X0[k]) for k in range(N_SEC)]                     # стена кабина|крыло (с проёмом лифта)
SEC_WALLS = [(WING_X1[k], CORES[k + 1][0]) for k in range(N_SEC - 1)]              # глухие стены между секциями


def core_cx(k):
    return (CORES[k][0] + CORES[k][1]) / 2.0


ROOMS_X0 = WING_X0[0]
ROOMS_X1 = WING_X1[-1]
ROOM_DEPTH = IY - (CORR_Y1 + T_CORR)
ROOM_Y_N = (CORR_Y1 + T_CORR, IY)
ROOM_Y_S = (-IY, -CORR_Y1 - T_CORR)

ROOT_NAME = "ДОМ_СТАЛИНКА"
TEX_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"))
LAMP_POS = [(-1.0, -13.2), (26.5, -13.2), (-18.4, -13.3), (45.0, -20.0)]     # уличные фонари (x, y)
# Деревья расставлены по-живому: вдоль заборов, у домов и по краям площадки, не на проездах, парковке и у магазина
TREE_POS = [(-44.5, -14.0), (-13.0, -13.8), (2.0, -14.0), (16.5, -14.5), (32.0, -13.6),
            (46.6, -23.5), (-44.0, -22.5), (49.8, -27.0), (88.0, -5.5), (-1.5, -17.2),
            (-36.0, 12.5), (-13.0, 12.5), (9.0, 12.0), (25.0, 12.0), (38.0, 13.5),
            # аллея вдоль южного тротуара за дорогой (между тротуаром и панельками)
            (68.0, -49.4), (92.0, -49.3), (116.0, -49.4), (140.0, -49.3), (160.5, -49.2),
            (-48.0, -49.4), (24.0, -49.4),
            # севернее дома / у дальних панелек
            (52.0, 16.5), (-54.0, 18.0), (128.0, -3.5)]


# ============================ КОЛЛЕКЦИИ И МАТЕРИАЛЫ ============================
def _root():
    c = bpy.data.collections.get(ROOT_NAME)
    if c is None:
        c = bpy.data.collections.new(ROOT_NAME)
        bpy.context.scene.collection.children.link(c)
    return c


def _coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or _root()).children.link(c)
    return c


def _mat(name, color, rough=0.9, metallic=0.0, grime=None, gscale=0.5,
         gstretch=(1.0, 1.0, 1.0), gpos=(0.42, 0.66), emission=None,
         emit_strength=0.0):
    """Principled-материал; grime — процедурные грязные потёки (шум)."""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    m.diffuse_color = (color[0], color[1], color[2], 1.0)
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (emission[0], emission[1], emission[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if grime is not None:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (gscale * gstretch[0], gscale * gstretch[1], gscale * gstretch[2])
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.62
        noise.inputs["Distortion"].default_value = 0.4
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = gpos[0]
        ramp.color_ramp.elements[1].position = gpos[1]
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.inputs["Color1"].default_value = (color[0], color[1], color[2], 1.0)
        mix.inputs["Color2"].default_value = (grime[0], grime[1], grime[2], 1.0)
        nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def _mat_img(name, filename, tile=2.0, rough=0.9, metallic=0.0, value=1.0,
             saturation=1.0, tint=None):
    """Материал с рисованной текстурой (PNG) по UV. UV заданы в метрах (box-projection),
    tile — сколько метров покрывает один повтор текстуры."""
    path = TEX_DIR + "\\" + filename
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    img = bpy.data.images.get(filename)
    if img is None:
        img = bpy.data.images.load(path, check_existing=True)
    else:
        try:
            if img.filepath != path:
                img.filepath = path
            img.reload()
        except Exception:
            pass
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = 'Linear'
    tex.extension = 'REPEAT'
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile, 1.0 / tile, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = saturation
    hsv.inputs["Value"].default_value = value
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    col_out = hsv.outputs["Color"]
    if tint is not None:
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Fac"].default_value = 1.0
        nt.links.new(col_out, mix.inputs["Color1"])
        mix.inputs["Color2"].default_value = (tint[0], tint[1], tint[2], 1.0)
        col_out = mix.outputs["Color"]
    nt.links.new(col_out, bsdf.inputs["Base Color"])
    m.diffuse_color = (0.55, 0.5, 0.42, 1.0)
    return m


def _mats():
    M = {
        # фасад: рисованные текстуры — тёмный рустованный низ и охра с потёками
        "ext_base": _mat_img("Фасад_1этаж_руст", "tex_rust_base.png", tile=3.2, rough=0.95, value=0.95),
        "ext": _mat_img("Фасад_штукатурка_грязь", "tex_plaster_ochre.png", tile=4.0, rough=0.95, value=0.98),
        "decor": _mat_img("Лепнина_грязная", "tex_decor_white.png", tile=2.0, rough=0.92, value=0.95),
        "plinth": _mat("Цоколь_бетон_тёмный", (0.055, 0.055, 0.06), 0.95,
                       grime=(0.02, 0.02, 0.022), gscale=0.7, gpos=(0.4, 0.65)),
        "roof": _mat("Кровля_тёмная", (0.03, 0.028, 0.028), 0.85),
        "ground": _mat("Земля_мёртвый_газон", (0.032, 0.042, 0.028), 1.0,
                       grime=(0.015, 0.02, 0.014), gscale=0.18, gpos=(0.38, 0.62)),
        "asphalt": _mat("Асфальт_мокрый", (0.028, 0.03, 0.034), 0.5,
                        grime=(0.012, 0.013, 0.016), gscale=0.3, gpos=(0.42, 0.68)),
        # интерьер: рисованные текстуры — зелёная масляная краска снизу, облезлая побелка сверху
        "corr_low": _mat_img("Краска_коридор_низ", "tex_corridor_low.png", tile=2.0, rough=0.5, value=1.15),
        "corr_high": _mat_img("Краска_коридор_верх", "tex_corridor_high.png", tile=2.2, rough=0.95, value=0.95),
        "part": _mat("Стены_комнат", (0.22, 0.20, 0.16), 0.95,
                     grime=(0.085, 0.075, 0.06), gscale=0.5, gstretch=(1.0, 1.0, 0.5),
                     gpos=(0.40, 0.64)),
        "floor": _mat_img("Паркет_тёмный", "tex_parquet.png", tile=1.8, rough=0.7, value=0.95),
        "ceiling": _mat_img("Потолок_побелка_грязная", "tex_ceiling.png", tile=3.0, rough=0.95, value=0.95),
        "door": _mat_img("Двери_старое_дерево", "tex_wood_dark.png", tile=0.8, rough=0.68,
                         value=0.62, tint=(0.85, 0.70, 0.60)),
        "frame": _mat_img("Рамы_окон_облупившиеся", "tex_decor_white.png", tile=1.6, rough=0.75, value=0.78),
        "glass": _mat("Стекло_тёмное", (0.006, 0.010, 0.016), 0.08, metallic=0.0),
        "stair": _mat_img("Лестница_бетон_тёмный", "tex_concrete.png", tile=2.2, rough=0.92, value=0.7),
        "rail": _mat("Перила_металл", (0.055, 0.06, 0.065), 0.42, metallic=0.6,
                     grime=(0.02, 0.02, 0.022), gscale=1.2, gpos=(0.40, 0.64)),
        "plywood": _mat_img("Фанера_заколоченных_окон", "tex_wood_dark.png", tile=0.5, rough=0.9,
                            value=1.35, saturation=1.1, tint=(1.0, 0.88, 0.72)),
        "entr_door": _mat("Дверь_подъезда", (0.04, 0.06, 0.052), 0.6,
                          grime=(0.055, 0.032, 0.018), gscale=1.1, gpos=(0.45, 0.68)),
        "lamp": _mat("Лампа_подъезд_свет", (0.2, 0.12, 0.04), 0.4,
                     emission=(1.0, 0.58, 0.26), emit_strength=9.0),
        "bark": _mat("Кора_мёртвых_деревьев", (0.022, 0.019, 0.017), 1.0),
        "street_metal": _mat("Металл_фонаря", (0.03, 0.032, 0.036), 0.6, metallic=0.6),
        "street_lamp": _mat("Фонарь_улица_свет", (0.2, 0.25, 0.32), 0.3,
                            emission=(0.58, 0.72, 0.95), emit_strength=7.0),
        # таблички подъездов (синие эмалированные с белыми буквами)
        "entr_plate": _mat("Табличка_подъезда_синяя", (0.035, 0.075, 0.17), 0.5,
                           emission=(0.05, 0.09, 0.20), emit_strength=0.25,
                           grime=(0.03, 0.04, 0.05), gscale=2.2, gpos=(0.42, 0.66)),
        "entr_plate_txt": _mat("Табличка_подъезда_буквы", (0.72, 0.72, 0.66), 0.5,
                               emission=(0.78, 0.80, 0.86), emit_strength=0.38),
        # --- балконы/лоджии, кондиционеры, тарелки, бельё ---
        "balc_slab": _mat("Балкон_плита", (0.25, 0.245, 0.23), 0.92, grime=(0.12, 0.115, 0.10), gscale=1.4, gpos=(0.40, 0.64)),
        "balc_parapet": _mat("Балкон_парапет", (0.22, 0.21, 0.20), 0.88, grime=(0.10, 0.095, 0.085), gscale=1.6, gpos=(0.40, 0.64)),
        "balc_metal": _mat("Балкон_металл", (0.055, 0.075, 0.065), 0.55, metallic=0.45, grime=(0.06, 0.045, 0.03), gscale=1.6, gpos=(0.42, 0.66)),
        "balc_frame": _mat("Балкон_рама", (0.38, 0.37, 0.33), 0.6, grime=(0.13, 0.11, 0.08), gscale=1.4, gpos=(0.42, 0.66)),
        "balc_glass": _mat("Балкон_стекло", (0.035, 0.06, 0.085), 0.08, metallic=0.25),
        "ac_white": _mat("Кондиционер_корпус", (0.46, 0.46, 0.43), 0.5, grime=(0.14, 0.13, 0.11), gscale=1.8, gpos=(0.42, 0.66)),
        "ac_dark": _mat("Кондиционер_решётка", (0.04, 0.045, 0.05), 0.6),
        "dish": _mat("Тарелка_спутниковая", (0.35, 0.36, 0.37), 0.45, metallic=0.35, grime=(0.12, 0.105, 0.085), gscale=2.0, gpos=(0.42, 0.66)),
        "cloth_w": _mat("Бельё_белое", (0.64, 0.62, 0.57), 0.95, grime=(0.18, 0.17, 0.15), gscale=0.3, gpos=(0.5, 0.7)),
        "cloth_r": _mat("Бельё_красное", (0.40, 0.065, 0.06), 0.95, grime=(0.14, 0.05, 0.04), gscale=0.3, gpos=(0.5, 0.7)),
        "cloth_b": _mat("Бельё_синее", (0.075, 0.12, 0.28), 0.95, grime=(0.05, 0.06, 0.09), gscale=0.3, gpos=(0.5, 0.7)),
        "cloth_g": _mat("Бельё_зелёное", (0.10, 0.22, 0.14), 0.95, grime=(0.06, 0.08, 0.05), gscale=0.3, gpos=(0.5, 0.7)),
        "cloth_y": _mat("Бельё_жёлтое", (0.48, 0.37, 0.10), 0.95, grime=(0.16, 0.12, 0.05), gscale=0.3, gpos=(0.5, 0.7)),
    }
    for n in range(1, FLOORS + 1):
        c, s = GLOW_COLORS[n]
        M["glow_%d" % n] = _mat("Окно_свет_этаж_%d" % n, tuple(v * 0.25 for v in c),
                                0.3, emission=c, emit_strength=s)
        M["paint_%d" % n] = _mat("Краска_трафарет_этаж_%d" % n, PAINT_COLORS[n], 0.85,
                                 grime=(0.12, 0.10, 0.085), gscale=0.9, gpos=(0.36, 0.66))
    M["paint_dark"] = _mat("Краска_трафарет_тёмная", (0.09, 0.04, 0.035), 0.88,
                           grime=(0.035, 0.022, 0.02), gscale=1.0, gpos=(0.34, 0.62))
    M["wire"] = _mat("Провод_чёрный", (0.012, 0.012, 0.015), 0.65)
    return M


# ============================ ГЕОМЕТРИЯ ============================
def _make_obj(name, boxes, material, coll, material_bottom=None):
    """Слить коробки (x0,x1,y0,y1,z0,z1) в один меш. material_bottom — для низа перекрытий."""
    verts = []
    faces = []
    for (x0, x1, y0, y1, z0, z1) in boxes:
        if x1 - x0 < 1e-5 or y1 - y0 < 1e-5 or z1 - z0 < 1e-5:
            continue
        n = len(verts)
        verts += [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        faces += [
            (n + 0, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7),
            (n + 0, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5),
            (n + 2, n + 3, n + 7, n + 6), (n + 3, n + 0, n + 4, n + 7),
        ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    # UV-развёртка «box projection» в мировых метрах (для текстур по UV)
    if faces:
        uvl = mesh.uv_layers.new(name="UVMap")
        for poly in mesh.polygons:
            pn = poly.normal
            ax, ay, az = abs(pn.x), abs(pn.y), abs(pn.z)
            for li in poly.loop_indices:
                co = mesh.vertices[mesh.loops[li].vertex_index].co
                if ax >= ay and ax >= az:
                    uvl.data[li].uv = (co.y, co.z)
                elif ay >= ax and ay >= az:
                    uvl.data[li].uv = (co.x, co.z)
                else:
                    uvl.data[li].uv = (co.x, co.y)
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    if material_bottom is not None:
        obj.data.materials.append(material_bottom)
        for poly in obj.data.polygons:
            # faces идут по 6 на коробку: индекс 1 — верхняя грань (пол), остальные — потолок/торцы
            poly.material_index = 0 if (poly.index % 6) == 1 else 1
    return obj


def _mesh_obj(name, verts, faces, material, coll):
    """Меш из готовых вершин/граней (например, слитые трубы поручней)."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    if material is not None:
        obj.data.materials.append(material)
    return obj


def _wall_x(openings, x0, x1, y0, y1, z0, z1):
    boxes = []
    cur = x0
    for ox0, ox1, oz0, oz1 in sorted(openings, key=lambda o: o[0]):
        ox0 = max(ox0, x0); ox1 = min(ox1, x1)
        if ox0 > cur + 1e-6:
            boxes.append((cur, ox0, y0, y1, z0, z1))
        if oz0 > z0 + 1e-6:
            boxes.append((ox0, ox1, y0, y1, z0, oz0))
        if oz1 < z1 - 1e-6:
            boxes.append((ox0, ox1, y0, y1, oz1, z1))
        cur = max(cur, ox1)
    if cur < x1 - 1e-6:
        boxes.append((cur, x1, y0, y1, z0, z1))
    return boxes


def _wall_y(openings, x0, x1, y0, y1, z0, z1):
    boxes = []
    cur = y0
    for oy0, oy1, oz0, oz1 in sorted(openings, key=lambda o: o[0]):
        oy0 = max(oy0, y0); oy1 = min(oy1, y1)
        if oy0 > cur + 1e-6:
            boxes.append((x0, x1, cur, oy0, z0, z1))
        if oz0 > z0 + 1e-6:
            boxes.append((x0, x1, oy0, oy1, z0, oz0))
        if oz1 < z1 - 1e-6:
            boxes.append((x0, x1, oy0, oy1, oz1, z1))
        cur = max(cur, oy1)
    if cur < y1 - 1e-6:
        boxes.append((x0, x1, cur, y1, z0, z1))
    return boxes


def _slab_with_holes(x0, x1, y0, y1, z0, z1, holes):
    xs = sorted(set([x0, x1] + [h[0] for h in holes] + [h[1] for h in holes]))
    ys = sorted(set([y0, y1] + [h[2] for h in holes] + [h[3] for h in holes]))
    boxes = []
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx0, cx1, cy0, cy1 = xs[i], xs[i + 1], ys[j], ys[j + 1]
            if cx1 - cx0 < 1e-6 or cy1 - cy0 < 1e-6:
                continue
            mx, my = (cx0 + cx1) / 2.0, (cy0 + cy1) / 2.0
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes):
                continue
            boxes.append((cx0, cx1, cy0, cy1, z0, z1))
    return boxes


def _ring_out(boxes, out, z0, z1):
    X, Y = HX + out, HY + out
    boxes.append((-X, X, HY, Y, z0, z1))
    boxes.append((-X, X, -Y, -HY, z0, z1))
    boxes.append((HX, X, -HY, HY, z0, z1))
    boxes.append((-X, -HX, -HY, HY, z0, z1))


def _ring_in(boxes, out, z0, z1, thick):
    X1, Y1 = HX + out, HY + out
    xi, yi = X1 - thick, Y1 - thick
    boxes.append((-X1, X1, yi, Y1, z0, z1))
    boxes.append((-X1, X1, -Y1, -yi, z0, z1))
    boxes.append((-X1, -xi, -yi, yi, z0, z1))
    boxes.append((xi, X1, -yi, yi, z0, z1))


# ---------- окна ----------
def _npos(wall, out):
    """out — смещение НАРУЖУ от наружной грани стены (минус = внутрь стены)."""
    if wall == 'N':
        return HY + out
    if wall == 'S':
        return -HY - out
    if wall == 'E':
        return HX + out
    if wall == 'W':
        return -HX - out
    raise ValueError(wall)


def _nbox(wall, a0, a1, z0, z1, out0, out1):
    n0, n1 = sorted((_npos(wall, out0), _npos(wall, out1)))
    if wall in ('N', 'S'):
        return (a0, a1, n0, n1, z0, z1)
    return (n0, n1, a0, a1, z0, z1)


def _window_parts(a0, a1, z0, z1, wall):
    """Переплёты, стекло, наружные наличники/отлив/сандрик."""
    ft = 0.075
    f0, f1 = -0.27, -0.14
    frames = [
        _nbox(wall, a0, a0 + ft, z0, z1, f0, f1),
        _nbox(wall, a1 - ft, a1, z0, z1, f0, f1),
        _nbox(wall, a0 + ft, a1 - ft, z0, z0 + ft, f0, f1),
        _nbox(wall, a0 + ft, a1 - ft, z1 - ft, z1, f0, f1),
    ]
    am = (a0 + a1) / 2.0
    frames.append(_nbox(wall, am - 0.035, am + 0.035, z0 + ft, z1 - ft, f0, f1))
    zt = z0 + 0.70 * (z1 - z0)
    frames.append(_nbox(wall, a0 + ft, a1 - ft, zt - 0.035, zt + 0.035, f0, f1))
    glass = [_nbox(wall, a0 + 0.02, a1 - 0.02, z0 + 0.02, z1 - 0.02, -0.222, -0.190)]
    cw = 0.11
    decor = [
        _nbox(wall, a0 - cw, a0, z0, z1, 0.0, 0.045),
        _nbox(wall, a1, a1 + cw, z0, z1, 0.0, 0.045),
        _nbox(wall, a0 - cw, a1 + cw, z1, z1 + cw, 0.0, 0.045),
        _nbox(wall, a0 - 0.14, a1 + 0.14, z0 - 0.09, z0, -0.03, 0.13),
        _nbox(wall, a0 - 0.20, a1 + 0.20, z1 + 0.06, z1 + 0.23, -0.03, 0.19),
    ]
    return frames, glass, decor


def _board_boxes(a0, a1, z0, z1, wall, h):
    """Заколоченное окно: 2-3 горизонтальные доски/фанерных щита снаружи."""
    n_planks = 2 + (h % 2)
    gap = 0.03
    usable = (z1 - z0) - 0.06
    ph = (usable - gap * (n_planks - 1)) / n_planks
    boxes = []
    for k in range(n_planks):
        bz0 = z0 + 0.03 + k * (ph + gap)
        bz1 = bz0 + ph
        ext0 = 0.05 + ((h >> (k + 1)) % 4) * 0.04
        ext1 = 0.05 + ((h >> (k + 3)) % 4) * 0.04
        boxes.append(_nbox(wall, a0 - ext0, a1 + ext1, bz0, bz1, 0.052, 0.085))
    return boxes


def _win_state(n, i, side, wi):
    if side == 'S' and (i, wi) in GLOW_WINDOWS.get(n, []):
        return 'glow', 0
    h = (n * 53 + i * 29 + wi * 17 + (0 if side == 'S' else 41)) % 100
    if h < 15:
        return 'board', h
    if h < 20:
        return 'open', h
    return 'glass', h


def _room_window_x(rx0, rx1):
    return [(rx0 + 0.75, rx0 + 0.75 + WIN_W), (rx1 - 0.75 - WIN_W, rx1 - 0.75)]


def _entrances():
    """Входные двери подъездов на южном фасаде — по центру каждой лестничной кабины (5 шт.)."""
    return [(core_cx(k) - ENTR_W / 2.0, core_cx(k) + ENTR_W / 2.0) for k in range(N_SEC)]


# ---------- деревья и фонарь ----------
def _add_cone(verts, faces, p0, p1, r0, r1, sides=6):
    p0 = Vector(p0); p1 = Vector(p1)
    axis = p1 - p0
    if axis.length < 1e-6:
        return
    axis.normalize()
    ref = Vector((0.0, 0.0, 1.0)) if abs(axis.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = axis.cross(ref).normalized()
    v = axis.cross(u).normalized()
    base = len(verts)
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        d = u * math.cos(a) + v * math.sin(a)
        verts.append(tuple(p0 + d * r0))
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        d = u * math.cos(a) + v * math.sin(a)
        verts.append(tuple(p1 + d * r1))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((base + i, base + j, base + sides + j, base + sides + i))


def _trees_object(M, coll):
    verts, faces = [], []
    for idx, (bx, by) in enumerate(TREE_POS):
        rng = random.Random(1000 + idx * 37)
        h = rng.uniform(6.0, 8.5)
        top = Vector((bx + rng.uniform(-0.5, 0.5), by + rng.uniform(-0.4, 0.4), -0.45 + h))
        _add_cone(verts, faces, (bx, by, -0.6), top, 0.30, 0.11, 7)

        def branch(p, d, length, rad, depth):
            d = d.normalized()
            end = p + d * length
            _add_cone(verts, faces, p, end, rad, max(rad * 0.55, 0.012), 5)
            if depth <= 0:
                return
            for _k in range(rng.randint(2, 3)):
                ax = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.6))).normalized()
                nd = d.copy()
                nd.rotate(Quaternion(ax, math.radians(rng.uniform(20, 46))))
                nd.z = max(nd.z, 0.12)
                nd.normalize()
                branch(end - d * length * rng.uniform(0.0, 0.15), nd, length * rng.uniform(0.55, 0.72),
                       rad * 0.55, depth - 1)

        for _k in range(rng.randint(4, 5)):
            d = Vector((rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), 1.0)).normalized()
            t = rng.uniform(0.55, 0.93)
            start = Vector((bx + (top.x - bx) * t, by + (top.y - by) * t, -0.45 + h * t))
            branch(start, d, rng.uniform(1.7, 2.6), 0.09, 2)
    mesh = bpy.data.meshes.new("Деревья_мёртвые")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Деревья_мёртвые", mesh)
    coll.objects.link(obj)
    obj.data.materials.append(M["bark"])
    return obj


def _street_lamp(M, coll):
    metal, bulbs = [], []
    for (lx, ly) in LAMP_POS:
        metal.append((lx - 0.20, lx + 0.20, ly - 0.20, ly + 0.20, -0.45, 0.10))     # тумба
        metal.append((lx - 0.075, lx + 0.075, ly - 0.075, ly + 0.075, 0.10, 5.20))  # столб
        metal.append((lx - 0.05, lx + 0.05, ly - 1.25, ly, 5.08, 5.20))             # стрела к дороге
        metal.append((lx - 0.24, lx + 0.24, ly - 1.45, ly - 1.00, 5.14, 5.26))      # козырёк плафона
        bulbs.append((lx - 0.16, lx + 0.16, ly - 1.37, ly - 1.09, 5.00, 5.12))      # плафон
    _make_obj("Фонари_уличные", metal, M["street_metal"], coll)
    _make_obj("Фонари_уличные_плафоны", bulbs, M["street_lamp"], coll)


# ---------- надписи, провода, подвал ----------
def _text_mesh(name, body, size, material, coll, loc, rot, extrude=0.004,
               spacing=1.0, max_width=None):
    """Плоская объёмная надпись: шрифт Blender → меш."""
    cu = bpy.data.curves.new(name + "_font", 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    cu.space_character = spacing
    cu.resolution_u = 2
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    coll.objects.link(tmp)
    tmp.location = loc
    tmp.rotation_euler = rot
    bpy.context.view_layer.update()
    deg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(deg))
    obj = bpy.data.objects.new(name, me)
    obj.location = loc
    obj.rotation_euler = rot
    coll.objects.link(obj)
    obj.data.materials.append(material)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    if max_width and len(me.vertices):
        xs = [v.co.x for v in me.vertices]
        w = max(xs) - min(xs)
        if w > max_width:
            k = max_width / w
            obj.scale = (k, k, k)
    return obj


def _wire_parts(verts, faces, p0, p1, sag, r=0.022, segs=18, sides=5):
    p0 = Vector(p0); p1 = Vector(p1)
    pts = []
    for i in range(segs + 1):
        t = i / segs
        p = p0.lerp(p1, t)
        p.z -= sag * 4.0 * t * (1.0 - t)
        pts.append(p)
    for i in range(segs):
        _add_cone(verts, faces, pts[i], pts[i + 1], r, r, sides)


def add_wires():
    """Провисающие провода от уличных фонарей к дому и между фонарями."""
    M = _mats()
    site = _coll("Площадка")
    for nm in ("Провода_двора", "Крепления_проводов"):
        old = bpy.data.objects.get(nm)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
    verts, faces = [], []
    _wire_parts(verts, faces, (LAMP_POS[0][0], LAMP_POS[0][1], 5.12), (-5.2, -HY - 0.14, 8.4), 0.85)
    _wire_parts(verts, faces, (LAMP_POS[1][0], LAMP_POS[1][1], 5.12), (22.6, -HY - 0.14, 8.2), 0.85)
    _wire_parts(verts, faces, (LAMP_POS[0][0], LAMP_POS[0][1], 5.08), (LAMP_POS[1][0], LAMP_POS[1][1], 5.08),
                1.35, r=0.026, segs=26)
    mesh = bpy.data.meshes.new("Провода_двора")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Провода_двора", mesh)
    site.objects.link(obj)
    obj.data.materials.append(M["wire"])
    ab = []
    for ax, az in ((-5.2, 8.4), (22.6, 8.2)):
        ab.append((ax - 0.07, ax + 0.07, -HY - 0.16, -HY, az - 0.09, az + 0.09))
    _make_obj("Крепления_проводов", ab, M["street_metal"], site)
    print("Провода готовы")


def add_facade_texts():
    """Огромные выцветшие трафареты на глухих стенах лестничных кабин над подъездами:
    на этажах 2–7 слова грехов и римские цифры чередуются по пяти башням-кабинам."""
    M = _mats()
    col = _coll("Надписи_на_фасаде", _coll("Фасад_и_кровля", _root()))
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    rot_s = (math.radians(90), 0.0, 0.0)                  # лицом на юг (-Y)
    rot_n = (math.radians(90), 0.0, math.radians(180))   # лицом на север (+Y)
    for n in range(1, FLOORS + 1):
        z0 = (n - 1) * H_STORY
        paint = M["paint_%d" % n]
        word = SIN_WORDS[n]
        numeral = ROMAN[n]
        L = len(word)
        size_word = 0.48 if L <= 4 else (0.42 if L <= 6 else (0.385 if L <= 8 else 0.36))
        if n == 1:
            _text_mesh("Надпись_Э1_Слово", word, size_word, paint, col,
                       (core_cx(0), HY + 0.006, z0 + 1.45), rot_n, max_width=3.8)
            _text_mesh("Надпись_Э1_Цифра", numeral, 1.55, paint, col,
                       (core_cx(N_SEC - 1), HY + 0.006, z0 + 1.42), rot_n, max_width=2.4)
        else:
            # этажи 2–7: трафареты под межэтажным поясом, НАД окном лестничной кабины (окно z0+0.45..2.10)
            for k in range(N_SEC):
                cx = core_cx(k)
                if k % 2 == 0:
                    _text_mesh("Надпись_Э%d_Слово_%d" % (n, k + 1), word, size_word, paint, col,
                               (cx, -HY - 0.006, z0 + 2.47), rot_s, max_width=4.2)
                else:
                    _text_mesh("Надпись_Э%d_Цифра_%d" % (n, k + 1), numeral, 0.62, paint, col,
                               (cx, -HY - 0.006, z0 + 2.47), rot_s, max_width=2.0)
    print("Надписи на фасаде готовы")


def add_basement_windows():
    """Небольшие цокольные окна подвала с решётками на южном и северном фасадах."""
    M = _mats()
    col = _coll("Фасад_и_кровля", _root())
    for nm in ("Окна_подвала", "Рамы_подвала", "Решётки_подвала"):
        old = bpy.data.objects.get(nm)
        if old is not None:
            bpy.data.objects.remove(old, do_unlink=True)
    glass, frames, bars = [], [], []
    for cx in (-36.0, -27.0, -18.0, -9.0, 0.0, 9.0, 18.0, 27.0, 36.0):
        x0, x1 = cx - 0.46, cx + 0.46
        z0, z1 = 0.20, 0.62
        for wall in ('S', 'N'):
            glass.append(_nbox(wall, x0, x1, z0, z1, 0.070, 0.090))
            ft = 0.045
            frames += [
                _nbox(wall, x0 - ft, x1 + ft, z1, z1 + ft, 0.065, 0.105),
                _nbox(wall, x0 - ft, x1 + ft, z0 - ft, z0, 0.065, 0.105),
                _nbox(wall, x0 - ft, x0, z0, z1, 0.065, 0.105),
                _nbox(wall, x1, x1 + ft, z0, z1, 0.065, 0.105),
            ]
            for k in range(1, 4):
                bx = x0 + (x1 - x0) * k / 4.0
                bars.append(_nbox(wall, bx - 0.014, bx + 0.014, z0, z1, 0.092, 0.118))
            bz = (z0 + z1) / 2.0
            bars.append(_nbox(wall, x0, x1, bz - 0.014, bz + 0.014, 0.096, 0.122))
    _make_obj("Окна_подвала", glass, M["glass"], col)
    _make_obj("Рамы_подвала", frames, M["decor"], col)
    _make_obj("Решётки_подвала", bars, M["street_metal"], col)
    print("Окна подвала готовы:", len(glass))


def add_corridor_stencils(n):
    """Трафаретная надпись на стене коридора этажа n (верхняя, светлая часть стены) — в свободном от дверей пролёте."""
    M = _mats()
    col = _coll("Этаж_%d" % n, _root())
    old = bpy.data.objects.get("Э%d_Трафарет" % n)
    if old is not None:
        bpy.data.objects.remove(old, do_unlink=True)
    text = STENCILS[n]
    z0 = (n - 1) * H_STORY
    import apartments
    side = "N" if n % 2 == 1 else "S"
    cx, gap = apartments.free_corridor_span(side, n)
    if cx is None or gap < 1.2:
        return
    maxw = min(2.95, gap - 0.15)
    if side == "N":
        loc = (cx, CORR_Y1 - 0.006, z0 + 2.06)
        rot = (math.radians(90), 0.0, 0.0)
    else:
        loc = (cx, -CORR_Y1 + 0.006, z0 + 2.06)
        rot = (math.radians(90), 0.0, math.radians(180))
    size = min(0.50, max(0.26, maxw / (0.60 * max(1, len(text)))))
    _text_mesh("Э%d_Трафарет" % n, text, size, M["paint_dark"], col, loc, rot,
               max_width=maxw, extrude=0.003)
    print("Трафарет этажа %d: %s (x=%.1f, ширина %.1f)" % (n, text, cx, maxw))


# ---------- КОМНАТА ГГ ----------
def build_gg_room():
    """Мрачная комната ГГ — в отдельном модуле room_gg.py."""
    import room_gg
    return room_gg.build_gg_room()


# ============================ ПОСТРОЕНИЕ ============================
def setup():
    """Коллекции, материалы, площадка, деревья, фонари. Вызывать после reset_scene()."""
    _root()
    M = _mats()
    site = _coll("Площадка")
    _make_obj("Площадка_газон", [(-115.0, 185.0, -80.0, 80.0, -0.80, -0.45)], M["ground"], site)
    # северный тротуар; южный двор целиком строит district.py (асфальт с текстурой)
    walk = [(-38.0, 38.0, HY, 9.0, -0.45, -0.425)]
    _make_obj("Площадка_асфальт", walk, M["asphalt"], site)
    _trees_object(M, site)
    _street_lamp(M, site)
    add_wires()
    print("Площадка, деревья, фонари и провода готовы")


def build_floor(n):
    """Построить этаж n (1..7): оболочка (стены/окна/перегородки/лестницы) + квартиры (apartments.py)."""
    z0 = (n - 1) * H_STORY
    zt = z0 + H_CLEAR
    zs = -0.45 if n == 1 else z0 - H_SLAB
    col = _coll("Этаж_%d" % n, _root())
    M = _mats()
    import apartments
    plan = apartments.plan_floor(n)

    # --- 1. Перекрытие: сверху паркет, снизу грязная побелка ---
    holes = []
    if n >= 2:
        for k in range(N_SEC):
            holes.append((CORES[k][0], CORES[k][0] + MID_DEPTH + RUN, -HOLE_Y, HOLE_Y))
    slab = _slab_with_holes(-HX, HX, -HY, HY, zs, z0, holes)
    _make_obj("Э%d_Пол" % n, slab, M["floor"], col, material_bottom=M["ceiling"])

    # --- 2. Наружные стены, окна (по комнатам квартир), декор ---
    n_open, s_open, end_open = [], [], []
    frames, glass, glow, boards, decor = [], [], [], [], []
    for ap in plan:
        sd = ap["side"]
        for win in ap["windows"]:
            a0, a1 = win["xa"], win["xb"]
            zo0, zo1 = z0 + WIN_SILL, z0 + WIN_SILL + WIN_H
            (n_open if sd == "N" else s_open).append((a0, a1, zo0, zo1))
            f, g, d = _window_parts(a0, a1, zo0, zo1, sd)
            frames += f; decor += d
            state, h = _win_state(n, ap["idx"], sd, win["wi"])
            if state == "glass":
                glass += g
            elif state == "glow":
                glow += g
            elif state == "board":
                boards += _board_boxes(a0, a1, zo0, zo1, sd, h)
    # окна лестничных кабин на южном фасаде над входами (этажи 2–7; невысокие, чтобы над ними помещались трафареты)
    if n >= 2:
        for k in range(N_SEC):
            cx = core_cx(k)
            a0, a1 = cx - 0.95, cx + 0.95
            zo0, zo1 = z0 + 0.45, z0 + 2.10
            s_open.append((a0, a1, zo0, zo1))
            f, g, d = _window_parts(a0, a1, zo0, zo1, "S")
            frames += f
            decor += d
            hh = (n * 31 + k * 17) % 100
            if hh < 12:
                boards += _board_boxes(a0, a1, zo0, zo1, "S", hh)
            else:
                glass += g
    for (a0, a1) in ((-3.60, -1.90), (1.90, 3.60)):
        zo0, zo1 = z0 + 0.80, z0 + 2.65
        end_open.append((a0, a1, zo0, zo1))
        for wall in ('W', 'E'):
            f, g, d = _window_parts(a0, a1, zo0, zo1, wall)
            frames += f; glass += g; decor += d
            hh = (n * 41 + int((a0 + 5) * 10) + (0 if wall == 'W' else 7)) % 100
            if hh < 22:
                boards += _board_boxes(a0, a1, zo0, zo1, wall, hh)
    if n == 1:
        for d0, d1 in _entrances():
            s_open.append((d0, d1, z0, z0 + ENTR_H))
        portals, porch, leaves, bulbs = [], [], [], []
        for d0, d1 in _entrances():
            c = (d0 + d1) / 2.0
            portals += [
                (d0 - 0.18, d0, -HY - 0.08, -HY + 0.02, 0.0, ENTR_H),
                (d1, d1 + 0.18, -HY - 0.08, -HY + 0.02, 0.0, ENTR_H),
                (d0 - 0.18, d1 + 0.18, -HY - 0.08, -HY + 0.02, ENTR_H, ENTR_H + 0.23),
            ]
            leaves.append((d0 + 0.05, d1 - 0.05, -HY + 0.15, -HY + 0.24, 0.02, ENTR_H - 0.03))
            porch += [
                (d0 - 0.45, d1 + 0.45, -HY - 1.15, -HY - 0.02, 2.68, 2.84),
                (d0 - 0.45, d1 + 0.45, -HY - 1.20, -HY - 1.12, 2.60, 2.84),
                (d0 - 0.45, d1 + 0.45, -HY - 1.00, -HY, -0.45, -0.15),
                (d0 - 0.65, d1 + 0.65, -HY - 1.34, -HY - 1.00, -0.45, -0.29),
                (d0 - 0.60, d0 - 0.42, -HY - 1.00, -HY, -0.45, -0.04),
                (d1 + 0.42, d1 + 0.60, -HY - 1.00, -HY, -0.45, -0.04),
            ]
            bulbs.append((c - 0.055, c + 0.055, -HY - 0.20, -HY - 0.09, 2.43, 2.54))
        _make_obj("Э1_Порталы_подъездов", portals, M["decor"], col)
        _make_obj("Э1_Крыльца_и_козырьки", porch, M["stair"], col)
        _make_obj("Э1_Двери_подъездов", leaves, M["entr_door"], col)
        _make_obj("Э1_Фонари_подъездов", bulbs, M["lamp"], col)
        # --- подъезды 1..5: синие таблички над козырьками и в вестибюлях (сквозная нумерация по этажам) ---
        plates_f, plates_i = [], []
        for k, (d0, d1) in enumerate(_entrances()):
            c = (d0 + d1) / 2.0
            pnum = str(k + 1)
            ibx = CORES[k][0] + 4.19
            plates_f.append((c - 1.42, c + 1.42, -HY - 0.040, -HY, 2.98, 3.72))
            plates_i.append((ibx - 0.78, ibx + 0.78, -IY, -IY + 0.022, 1.88, 2.32))
            _text_mesh("Э1_Подъезд_номер_%s" % pnum, "ПОДЪЕЗД " + pnum, 0.27, M["entr_plate_txt"], col,
                       (c, -HY - 0.046, 3.35), (math.radians(90), 0.0, 0.0), max_width=2.5, extrude=0.004, spacing=1.08)
            _text_mesh("Э1_Вестибюль_подъезд_%s" % pnum, "ПОДЪЕЗД " + pnum, 0.15, M["entr_plate_txt"], col,
                       (ibx, -IY + 0.028, 2.10), (math.radians(90), 0.0, math.radians(180)), max_width=1.32, extrude=0.003, spacing=1.08)
        _make_obj("Э1_Таблички_подъездов_фасад", plates_f, M["entr_plate"], col)
        _make_obj("Э1_Таблички_подъездов_вестибюль", plates_i, M["entr_plate"], col)

    ext = []
    ext += _wall_x(n_open, -IX, IX, IY, HY, z0, zt)
    ext += _wall_x(s_open, -IX, IX, -HY, -IY, z0, zt)
    ext += _wall_y(end_open, -HX, -IX, -HY, HY, z0, zt)
    ext += _wall_y(end_open, IX, HX, -HY, HY, z0, zt)
    _make_obj("Э%d_Стены_наружные" % n, ext, M["ext_base"] if n == 1 else M["ext"], col)

    # --- 2b. Балконы, лоджии, кондиционеры, спутниковые тарелки и бельё на фасадах (этажи 2–7) ---
    add_balconies(col, n, z0, plan)

    # --- 3. Стены коридоров (по крыльям секций) и стены лестничных кабин ---
    doors_n = [ap["entry"] for ap in plan if ap["side"] == "N"]
    doors_s = [ap["entry"] for ap in plan if ap["side"] == "S"]
    z_mid = z0 + DADO_H
    corr_low, corr_high = [], []
    for k in range(N_SEC):
        wx0, wx1 = WINGS[k]
        for doors, y0, y1 in ((doors_n, CORR_Y1, CORR_Y1 + T_CORR),
                              (doors_s, -CORR_Y1 - T_CORR, -CORR_Y1)):
            op = [(d0, d1, z0, z0 + DOOR_H) for (d0, d1) in doors if d0 > wx0 - 0.05 and d1 < wx1 + 0.05]
            corr_low += _wall_x(op, wx0, wx1, y0, y1, z0, z_mid)
            corr_high += _wall_x(op, wx0, wx1, y0, y1, z_mid, zt)
    # стена между кабиной и крылом: проём коридора (y -1..+1) и проём двери лифта (y -4.28..-3.02, h 2.15)
    yh0, yh1 = -3.65 - 0.63, -3.65 + 0.63
    for k in range(N_SEC):
        sx0, sx1 = CORE_INNER[k]
        corr_low.append((sx0, sx1, CORR_Y1, IY, z0, z_mid))
        corr_high.append((sx0, sx1, CORR_Y1, IY, z_mid, zt))
        corr_low.append((sx0, sx1, -IY, yh0, z0, z_mid))
        corr_low.append((sx0, sx1, yh1, -CORR_Y1, z0, z_mid))
        corr_high.append((sx0, sx1, -IY, yh0, z_mid, zt))
        corr_high.append((sx0, sx1, yh1, -CORR_Y1, z_mid, zt))
        corr_high.append((sx0, sx1, yh0, yh1, z0 + 2.15, zt))
    # глухие стены между секциями (от конца крыла k до кабины k+1)
    for k in range(N_SEC - 1):
        bx0, bx1 = SEC_WALLS[k]
        corr_low.append((bx0, bx1, -IY, IY, z0, z_mid))
        corr_high.append((bx0, bx1, -IY, IY, z_mid, zt))
    # разделительная стенка между маршами лестницы (как в сталинках) — в каждой кабине
    for k in range(N_SEC):
        _xa = CORES[k][0] + MID_DEPTH
        _xb = CORES[k][0] + MID_DEPTH + RUN
        corr_low.append((_xa, _xb, -0.08, 0.08, z0, z_mid))
        corr_high.append((_xa, _xb, -0.08, 0.08, z_mid, zt))
    _make_obj("Э%d_Стены_коридор_низ" % n, corr_low, M["corr_low"], col)
    _make_obj("Э%d_Стены_коридор_верх" % n, corr_high, M["corr_high"], col)

    # --- 4. Перегородки между квартирами (только внутри крыла: две малые квартиры на севере) ---
    parts = []
    for side in ("N", "S"):
        aps = [ap for ap in plan if ap["side"] == side]
        y0, y1 = (CORR_Y1 + T_CORR, IY) if side == "N" else (-IY, -CORR_Y1 - T_CORR)
        for i in range(len(aps) - 1):
            if aps[i]["sec"] == aps[i + 1]["sec"]:
                bx0 = aps[i]["x1"]
                parts.append((bx0, bx0 + T_PART, y0, y1, z0, zt))
    _make_obj("Э%d_Перегородки" % n, parts, M["part"], col)

    # --- 5. Двери квартир: все открыты (полотно внутри прихожей рисует apartments.py) ---
    # --- 6. Окна ---
    _make_obj("Э%d_Рамы_окон" % n, frames, M["frame"], col)
    if glass:
        _make_obj("Э%d_Стёкла" % n, glass, M["glass"], col)
    if glow:
        _make_obj("Э%d_Свет_в_окнах" % n, glow, M["glow_%d" % n], col)
    if boards:
        _make_obj("Э%d_Фанера_на_окнах" % n, boards, M["plywood"], col)
    _make_obj("Э%d_Декор_окон" % n, decor, M["decor"], col)

    # --- 7. Лестница: двухмаршевая, как в 7-этажных домах РФ ---
    # (разделительная стенка между маршами — в стенах коридора; ступени — плиты 0.22 м, под маршами воздух;
    #  поручни — стальные трубы на стойках; бетонные бортики вокруг проёма — с коллизией)
    st = []
    rail = []
    parapet = []
    hcon = []      # трубы поручней, стойки, балясины, кронштейны: (p0, p1, radius, sides)
    half = H_STORY / 2.0
    for _k in range(N_SEC):
        cx_start = CORES[_k][0]
        _sgn = 1.0
        _base = cx_start

        def U(u, _b=_base, _s=_sgn):
            return _b + _s * u

        def BX(u0, u1, y0, y1, za, zb):
            a, b = sorted((U(u0), U(u1)))
            return (a, b, y0, y1, za, zb)

        if n < FLOORS:
            # промежуточная площадка (полуэтаж) — плита толщиной 0.20
            st.append(BX(0.0, MID_DEPTH, -HOLE_Y, HOLE_Y, z0 + half - 0.20, z0 + half))
            # марш A (южный, y -1.35..-0.08): 9 ступеней-плит от пола этажа вверх к площадке
            for i in range(1, N_RISERS):
                u1 = MID_DEPTH + RUN - (i - 1) * GOING
                u0 = u1 - GOING
                top = z0 + i * RISER
                st.append(BX(u0, u1, -1.35, -0.08, top - 0.22, top))
            # марш B (северный, y 0.08..1.35): 9 ступеней-плит от площадки вверх к следующему этажу
            for i in range(1, N_RISERS):
                u0 = MID_DEPTH + (i - 1) * GOING
                u1 = u0 + GOING
                top = z0 + half + i * RISER
                st.append(BX(u0, u1, 0.08, 1.35, top - 0.22, top))
            hr = 0.94
            # поручни марша A: на разделительной стенке (y=-0.115) и у внешнего края (y=-1.31)
            for yy in (-0.115, -1.31):
                hcon.append(((U(MID_DEPTH + RUN), yy, z0 + hr), (U(MID_DEPTH), yy, z0 + half + hr), 0.026, 6))
                if yy < -1.0:
                    for i in range(1, N_RISERS):
                        uc = MID_DEPTH + RUN - (i - 0.5) * GOING
                        ztop = z0 + hr + (MID_DEPTH + RUN - uc) * (half / RUN)
                        zb = z0 + i * RISER
                        hcon.append(((U(uc), yy, zb), (U(uc), yy, ztop), 0.016 if i % 3 == 1 else 0.011, 5))
            # поручни марша B
            for yy in (0.115, 1.31):
                hcon.append(((U(MID_DEPTH), yy, z0 + half + hr), (U(MID_DEPTH + RUN), yy, z0 + H_STORY + hr), 0.026, 6))
                if yy > 1.0:
                    for i in range(1, N_RISERS):
                        uc = MID_DEPTH + (i - 0.5) * GOING
                        ztop = z0 + half + hr + (uc - MID_DEPTH) * (half / RUN)
                        zb = z0 + half + i * RISER
                        hcon.append(((U(uc), yy, zb), (U(uc), yy, ztop), 0.016 if i % 3 == 1 else 0.011, 5))
            # кронштейны поручней к разделительной стенке
            for k in (0.22, 0.52, 0.82):
                u = MID_DEPTH + k * RUN
                zp = z0 + hr + (1.0 - k) * half
                hcon.append(((U(u), -0.08, zp), (U(u), -0.115, zp), 0.014, 5))
                zp2 = z0 + half + hr + k * half
                hcon.append(((U(u), 0.08, zp2), (U(u), 0.115, zp2), 0.014, 5))
        # бетонные бортики вокруг проёма с внешних сторон (с коллизией)
        parapet.append(BX(0.0, MID_DEPTH + RUN, -HOLE_Y - 0.08, -HOLE_Y + 0.08, z0, z0 + 0.95))
        parapet.append(BX(0.0, MID_DEPTH + RUN, HOLE_Y - 0.08, HOLE_Y + 0.08, z0, z0 + 0.95))
        rail.append(BX(0.0, MID_DEPTH + RUN, -HOLE_Y - 0.035, -HOLE_Y + 0.035, z0 + 0.95, z0 + 1.0))
        rail.append(BX(0.0, MID_DEPTH + RUN, HOLE_Y - 0.035, HOLE_Y + 0.035, z0 + 0.95, z0 + 1.0))
        if n == FLOORS:
            # верхний этаж: марша вверх нет — проём в зоне марша A ограждён бортиком с поручнем
            parapet.append(BX(3.69, 3.77, -HOLE_Y, -0.08, z0, z0 + 0.95))
            rail.append(BX(3.69, 3.725, -HOLE_Y, -0.04, z0 + 0.95, z0 + 1.0))
    _make_obj("Э%d_Лестница" % n, st, M["stair"], col)
    _make_obj("Э%d_Парапет" % n, parapet, M["stair"], col)
    _make_obj("Э%d_Перила" % n, rail, M["rail"], col)
    if hcon:
        hv, hf = [], []
        for (p0, p1, rr_, sd_) in hcon:
            _add_cone(hv, hf, p0, p1, rr_, rr_, sd_)
        _mesh_obj("Э%d_Поручни" % n, hv, hf, M["rail"], col)

    if n == 1:
        import props_first
        props_first.build_floor1_props(col)
    add_corridor_stencils(n)
    import props_floors
    props_floors.add_floor_details(col, n)
    apartments.build_floor_interiors(col, n, z0, plan)
    print("Этаж %d готов (z=%.2f..%.2f), объектов: %d" % (n, z0, zt, len(col.objects)))


def add_balconies(col, n, z0, plan):
    """Балконы, застеклённые лоджии, кондиционеры, спутниковые тарелки и бельё на фасадах (этажи 2–7).
    Южный фасад (к улице): у больших квартир — балконы/лоджии у жилых комнат (открытый металл, бетонный парапет
    или остеклённая лоджия), часть комнат без балкона — с кондиционером или тарелкой. Северный фасад (во двор):
    редкие кондиционеры и тарелки у малых квартир. Всё детерминировано (random.Random от этажа/секции/комнаты)."""
    if n < 2:
        return
    M = _mats()
    balc = {"slab": [], "parapet": [], "metal": [], "frame": [], "glass": []}
    clothes = {"w": [], "r": [], "b": [], "g": [], "y": []}
    ac, ac_d = [], []
    dish_v, dish_f = [], []
    cl_keys = ["w", "r", "b", "g", "y"]

    def window_center(ap, room):
        ws = room.get("win") or []
        if not ws:
            return None
        if len(ws) > 1:
            return ap["x0"] + (ws[0] + ws[-1]) / 2.0
        return ap["x0"] + ws[0]

    for ap in plan:
        if ap["side"] != "S":
            continue
        k = ap["sec"]
        for ri, r in enumerate(ap["rooms"]):
            if r["kind"] != "living" or not r.get("win"):
                continue
            rnd = random.Random(n * 1310 + k * 97 + ri * 17 + 3)
            xc = window_center(ap, r)
            rw = r["u1"] - r["u0"]
            style = rnd.randrange(100)
            bw = min(2.75, max(2.15, rw * 0.64))
            bx0, bx1 = xc - bw / 2.0, xc + bw / 2.0
            fb = z0 + 0.42          # верх плиты балкона
            balc["slab"].append((bx0 - 0.14, bx1 + 0.14, -HY - 1.08, -HY, fb - 0.15, fb))
            for bxx in (bx0 + 0.12, bx1 - 0.25):
                balc["parapet"].append((bxx, bxx + 0.13, -HY - 0.95, -HY, fb - 0.42, fb - 0.15))
            yb0, yb1 = -HY - 1.03, -HY - 0.98      # передняя грань ограждения
            if style < 42:
                # открытый балкон: бетонный парапет (сталинский) или металлические прутья
                if style < 16:
                    balc["parapet"].append((bx0 - 0.06, bx1 + 0.06, -HY - 1.06, -HY - 0.94, fb, fb + 0.92))
                    balc["metal"].append((bx0 - 0.07, bx1 + 0.07, -HY - 1.08, -HY - 0.93, fb + 0.92, fb + 0.98))
                    for sx0 in (bx0 - 0.05, bx1 - 0.05):
                        balc["parapet"].append((sx0, sx0 + 0.10, -HY - 0.95, -HY, fb, fb + 0.92))
                else:
                    nb = max(6, int((bx1 - bx0) / 0.14))
                    for i in range(nb + 1):
                        bxx = bx0 + (bx1 - bx0) * i / nb
                        balc["metal"].append((bxx - 0.014, bxx + 0.014, yb0, yb1, fb, fb + 0.94))
                    balc["metal"].append((bx0 - 0.04, bx1 + 0.04, -HY - 1.07, -HY - 0.96, fb + 0.94, fb + 1.0))
                    balc["metal"].append((bx0 - 0.04, bx1 + 0.04, -HY - 1.07, -HY - 0.96, fb + 0.02, fb + 0.07))
                    for sx0 in (bx0 - 0.035, bx1 - 0.005):
                        nb2 = 5
                        for i in range(nb2 + 1):
                            byy = -HY - 1.0 + 0.98 * i / nb2
                            balc["metal"].append((sx0, sx0 + 0.04, byy - 0.014, byy + 0.014, fb, fb + 0.94))
                        balc["metal"].append((sx0, sx0 + 0.04, -HY - 1.05, -HY, fb + 0.94, fb + 1.0))
                # бельё на переднем ограждении
                if style % 3 != 0:
                    cx_ = bx0 + 0.25
                    lap = 0
                    while cx_ + 0.35 < bx1 - 0.15 and lap < 5:
                        cw_ = rnd.uniform(0.32, 0.62)
                        cd_ = rnd.uniform(0.45, 0.85)
                        if cx_ + cw_ > bx1 - 0.10:
                            break
                        clothes[cl_keys[rnd.randrange(5)]].append(
                            (cx_, cx_ + cw_, -HY - 1.10, -HY - 1.075, fb + 0.98 - cd_, fb + 0.97))
                        cx_ += cw_ + rnd.uniform(0.05, 0.22)
                        lap += 1
                if style % 5 == 1:
                    dx_ = bx1 - 0.45
                    _add_cone(dish_v, dish_f, (dx_, -HY - 0.75, fb + 0.80), (dx_ + 0.28, -HY - 1.02, fb + 1.12), 0.30, 0.10, 10)
                    _add_cone(dish_v, dish_f, (dx_, -HY - 0.60, fb), (dx_, -HY - 0.72, fb + 0.86), 0.022, 0.022, 5)
            elif style < 78:
                # застеклённая лоджия: бетонный низ + рама со стеклом до z0+2.36 + крыша
                gh = 2.36
                balc["parapet"].append((bx0 - 0.06, bx1 + 0.06, -HY - 1.07, -HY - 0.95, fb, fb + 0.86))
                for sx0 in (bx0 - 0.05, bx1 - 0.05):
                    balc["parapet"].append((sx0, sx0 + 0.10, -HY - 0.96, -HY, fb, fb + 0.86))
                balc["glass"].append((bx0, bx1, -HY - 1.03, -HY - 0.995, fb + 0.90, z0 + gh - 0.05))
                for sx0 in (bx0 - 0.005, bx1 - 0.03):
                    balc["glass"].append((sx0, sx0 + 0.035, -HY - 0.95, -HY - 0.02, fb + 0.90, z0 + gh - 0.05))
                balc["frame"].append((bx0 - 0.04, bx1 + 0.04, -HY - 1.06, -HY - 0.96, fb + 0.86, fb + 0.92))
                balc["frame"].append((bx0 - 0.04, bx1 + 0.04, -HY - 1.06, -HY - 0.96, z0 + gh - 0.07, z0 + gh))
                nm = 3 + ((style // 3) % 2)
                for i in range(nm + 1):
                    bxx = bx0 + (bx1 - bx0) * i / nm
                    balc["frame"].append((bxx - 0.03, bxx + 0.03, -HY - 1.055, -HY - 0.985, fb + 0.90, z0 + gh - 0.05))
                balc["frame"].append((bx0 - 0.04, bx1 + 0.04, -HY - 1.05, -HY - 0.99, fb + 1.55, fb + 1.62))
                for sx0 in (bx0 - 0.04, bx1 - 0.02):
                    balc["frame"].append((sx0, sx0 + 0.06, -HY - 0.98, -HY - 0.90, fb + 0.90, z0 + gh - 0.05))
                balc["slab"].append((bx0 - 0.12, bx1 + 0.12, -HY - 1.10, -HY, z0 + gh, z0 + gh + 0.09))
                if style % 4 == 2:
                    dx_ = bx0 + 0.35
                    _add_cone(dish_v, dish_f, (dx_, -HY - 0.70, fb + 0.55), (dx_ - 0.25, -HY - 1.00, fb + 0.86), 0.29, 0.10, 10)
                    _add_cone(dish_v, dish_f, (dx_, -HY - 0.60, fb), (dx_, -HY - 0.68, fb + 0.62), 0.022, 0.022, 5)
            else:
                # без балкона: кондиционер под окном или спутниковая тарелка на стене
                if style < 92:
                    ax0, ax1 = xc - 0.42, xc + 0.42
                    az0 = z0 + 0.16
                    ac.append((ax0, ax1, -HY - 0.34, -HY, az0, az0 + 0.52))
                    ac_d.append((ax0 + 0.07, ax1 - 0.07, -HY - 0.352, -HY - 0.335, az0 + 0.08, az0 + 0.44))
                    for bx_ in (ax0 + 0.06, ax1 - 0.10):
                        ac_d.append((bx_, bx_ + 0.04, -HY - 0.32, -HY, az0 - 0.24, az0))
                else:
                    dx_ = xc + 0.55
                    _add_cone(dish_v, dish_f, (dx_, -HY - 0.10, z0 + 1.55), (dx_ + 0.22, -HY - 0.42, z0 + 1.80), 0.30, 0.10, 10)
                    _add_cone(dish_v, dish_f, (dx_, -HY, z0 + 1.15), (dx_, -HY - 0.16, z0 + 1.55), 0.022, 0.022, 5)
    # северный фасад: редкие кондиционеры и тарелки у малых квартир
    for ap in plan:
        if ap["side"] != "N":
            continue
        k = ap["sec"]
        rnd = random.Random(n * 733 + k * 53 + (ap["idx"] % 2) * 29 + 11)
        for win in ap["windows"]:
            xc = (win["xa"] + win["xb"]) / 2.0
            roll = rnd.randrange(100)
            if roll < 9:
                ax0, ax1 = xc - 0.42, xc + 0.42
                az0 = z0 + 0.16
                ac.append((ax0, ax1, HY, HY + 0.34, az0, az0 + 0.52))
                ac_d.append((ax0 + 0.07, ax1 - 0.07, HY + 0.335, HY + 0.352, az0 + 0.08, az0 + 0.44))
                for bx_ in (ax0 + 0.06, ax1 - 0.10):
                    ac_d.append((bx_, bx_ + 0.04, HY, HY + 0.32, az0 - 0.24, az0))
            elif roll < 13:
                dx_ = xc + 0.5
                _add_cone(dish_v, dish_f, (dx_, HY + 0.10, z0 + 1.55), (dx_ - 0.20, HY + 0.42, z0 + 1.80), 0.30, 0.10, 10)
                _add_cone(dish_v, dish_f, (dx_, HY, z0 + 1.15), (dx_, HY + 0.16, z0 + 1.55), 0.022, 0.022, 5)
    for key in ("slab", "parapet", "metal", "frame", "glass"):
        if balc[key]:
            _make_obj("Э%d_Балконы_%s" % (n, key), balc[key], M["balc_" + key], col)
    for ck, lst in clothes.items():
        if lst:
            _make_obj("Э%d_Бельё_%s" % (n, ck), lst, M["cloth_" + ck], col)
    if ac:
        _make_obj("Э%d_Кондиционеры" % n, ac, M["ac_white"], col)
        _make_obj("Э%d_Кондиционеры_решётки" % n, ac_d, M["ac_dark"], col)
    if dish_v:
        _mesh_obj("Э%d_Тарелки_спутниковые" % n, dish_v, dish_f, M["dish"], col)


def finish_top():
    """Цоколь с проёмами под подъезды, пилястры, пояса, карниз, кровля, парапет."""
    M = _mats()
    root = _root()
    col = _coll("Фасад_и_кровля", root)

    # --- Цоколь (с проёмами под подъезды на южном фасаде) ---
    Xo, Yo = HX + 0.08, HY + 0.08
    site = _coll("Площадка")
    plinth = [(-Xo, Xo, HY, Yo, -0.45, 0.80),
              (HX, Xo, -HY, HY, -0.45, 0.80),
              (-Xo, -HX, -HY, HY, -0.45, 0.80)]
    plinth += _wall_x([(d0 - 0.18, d1 + 0.18, -0.45, 0.80) for d0, d1 in _entrances()],
                      -Xo, Xo, -Yo, -HY, -0.45, 0.80)
    _make_obj("Цоколь", plinth, M["plinth"], site)

    # --- Межэтажные пояса ---
    belts = []
    for n in range(1, FLOORS):
        zb0 = (n - 1) * H_STORY + 2.90
        zb1 = (n - 1) * H_STORY + 3.08
        _ring_out(belts, 0.07, zb0, zb1)
    _make_obj("Пояса_межэтажные", belts, M["decor"], col)

    # --- Пилястры (на границах секций и по углам) ---
    pil = []
    z_p0, z_p1 = 0.80, 22.66
    xs = [-HX + 0.40]
    for k in range(N_SEC - 1):
        xs.append((SEC_WALLS[k][0] + SEC_WALLS[k][1]) / 2.0)
    xs.append(HX - 0.40)
    for xc in xs:
        pil.append((xc - 0.28, xc + 0.28, HY - 0.02, HY + 0.10, z_p0, z_p1))
        pil.append((xc - 0.28, xc + 0.28, -HY - 0.10, -HY + 0.02, z_p0, z_p1))
    for yc, w in ((0.0, 0.90), (-HY + 0.40, 0.56), (HY - 0.40, 0.56)):
        pil.append((HX - 0.02, HX + 0.11, yc - w / 2.0, yc + w / 2.0, z_p0, z_p1))
        pil.append((-HX - 0.11, -HX + 0.02, yc - w / 2.0, yc + w / 2.0, z_p0, z_p1))
    _make_obj("Пилястры", pil, M["decor"], col)

    # --- Венчающий карниз ---
    corn = []
    _ring_in(corn, 0.13, 22.66, 22.84, 0.60)
    _ring_in(corn, 0.34, 22.84, 23.30, 0.90)
    _make_obj("Карниз_венчающий", corn, M["decor"], col)

    # --- Кровля (скрыта в окне просмотра; включается «глазом») ---
    roof = _make_obj("Кровля_плита", [(-HX, HX, -HY, HY, 23.28, 23.42)], M["roof"], col)
    roof.hide_set(True)

    # --- Парапет ---
    par = []
    t = 0.38
    par.append((-HX, HX, HY - t, HY, 23.30, 24.25))
    par.append((-HX, HX, -HY, -HY + t, 23.30, 24.25))
    par.append((-HX, -HX + t, -HY + t, HY - t, 23.30, 24.25))
    par.append((HX - t, HX, -HY + t, HY - t, 23.30, 24.25))
    _make_obj("Парапет", par, M["ext"], col)
    cop = []
    _ring_out(cop, 0.06, 24.25, 24.37)
    _make_obj("Парапет_карниз", cop, M["decor"], col)

    add_facade_texts()
    add_basement_windows()
    print("Фасад и кровля готовы: пилястр %d, поясов %d" % (len(pil), FLOORS - 1))


def setup_lighting():
    """Сумеречный свет для viewport RENDERED: холодные сумерки, фонари, лампы подъездов."""
    col = _coll("Свет_и_атмосфера", _root())
    scene = bpy.context.scene
    world = bpy.data.worlds.get("Мир_сумерки") or bpy.data.worlds.new("Мир_сумерки")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.028, 0.038, 0.065, 1.0)
    bg.inputs["Strength"].default_value = 1.0
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    sun_d = bpy.data.lights.new("Свет_солнце_сумерки", 'SUN')
    sun_d.energy = 1.25
    sun_d.color = (0.60, 0.70, 1.0)
    sun_d.angle = math.radians(8.0)
    sun = bpy.data.objects.new("Свет_солнце_сумерки", sun_d)
    col.objects.link(sun)
    sun.rotation_euler = (math.radians(62.0), 0.0, math.radians(35.0))

    # уличные фонари
    for (lx, ly) in LAMP_POS:
        ld = bpy.data.lights.new("Свет_фонарь_улица", 'POINT')
        ld.energy = 420.0
        ld.color = (0.58, 0.72, 1.0)
        ld.shadow_soft_size = 0.25
        lo = bpy.data.objects.new("Свет_фонарь_улица", ld)
        col.objects.link(lo)
        lo.location = (lx, ly - 1.23, 4.88)

    # тёплые лампы над подъездами
    for d0, d1 in _entrances():
        ld = bpy.data.lights.new("Свет_лампа_подъезд", 'POINT')
        ld.energy = 55.0
        ld.color = (1.0, 0.58, 0.28)
        ld.shadow_soft_size = 0.1
        lo = bpy.data.objects.new("Свет_лампа_подъезд", ld)
        col.objects.link(lo)
        lo.location = ((d0 + d1) / 2.0, -HY - 0.32, 2.46)

    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        pass
    try:
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    print("Свет и атмосфера готовы")


def build_all():
    setup()
    for n in range(1, FLOORS + 1):
        build_floor(n)
    finish_top()
    import district
    district.build_district()
    setup_lighting()
    build_gg_room()


if __name__ == "__main__":
    print("house_gen: модуль для live-шагов; запускать через build_all() или по этажам.")
