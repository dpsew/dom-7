# -*- coding: utf-8 -*-
"""
Внешняя локация «неблагополучный район» вокруг дома (коллекция «Район»):
  * дворовый асфальт с заплатами/трещинами/лужами, тротуар и дорога;
  * магазин «ПРОДУКТЫ 24» у восточного подъезда (павильон, крыльцо, козырёк, витрина с решёткой,
    вывеска со светящимися буквами и «24», лампа над дверью, окно с решёткой на северной стене, мусор у входа);
  * ларёк «ПИВО» у западного подъезда (закрытые жалюзи, вывеска, ступенька);
  * гаражный кооператив (7 гаражей, разные ворота, один открыт с хламом, номера, граффити «ЦОЙ ЖИВ»/«КИНО»);
  * мусорная площадка (плита, бетонная ограда, 4 контейнера, пакеты, коробки);
  * детская площадка (песочница с грибком, ржавые качели, покрышки, сломанная лавочка);
  * три машины («шестёрка», «Волга», разобранная на кирпичах у гаражей);
  * заборы из профлиста по периметру двора, бетонные столбы и провода, сломанный фонарь;
  * лавочки и урны у подъездов;
  * фоновые панельки (5 и 9 этажей) с редкими светящимися окнами — «спальный район».
Координаты Blender: X вдоль дома, Y поперёк (юг = −Y, там двор), Z вверх. Земля: G = −0.45.
"""
import math
import random
import bpy
from mathutils import Vector
import house_gen as hg

G = -0.45
R = math.radians


def _mats():
    return {
        # текстуры (value=1.0, чтобы ничего не терялось при экспорте в glTF)
        "yard_asph": hg._mat_img("Район_асфальт_двора", "tex_asphalt_yard.png", tile=4.0, rough=0.72, value=1.0),
        "panelka": hg._mat_img("Район_панелька", "tex_panelka.png", tile=5.6, rough=0.92, value=1.0),
        "shop_brick": hg._mat_img("Магазин_кирпич", "tex_rust_base.png", tile=1.9, rough=0.92, value=1.0),
        "sidewalk": hg._mat_img("Район_тротуар", "tex_concrete.png", tile=1.7, rough=0.9, value=1.0),
        # гаражный кооператив
        "garage_wall": hg._mat("Гаражи_стена", (0.20, 0.19, 0.17), 0.85, grime=(0.09, 0.07, 0.055), gscale=0.9, gpos=(0.40, 0.64)),
        "garage_door_a": hg._mat("Гаражи_ворота_ржавые", (0.24, 0.13, 0.07), 0.75, metallic=0.2, grime=(0.07, 0.045, 0.03), gscale=1.3, gpos=(0.40, 0.64)),
        "garage_door_b": hg._mat("Гаражи_ворота_зелёные", (0.10, 0.17, 0.12), 0.75, metallic=0.2, grime=(0.07, 0.045, 0.03), gscale=1.3, gpos=(0.42, 0.66)),
        "garage_door_c": hg._mat("Гаражи_ворота_серые", (0.16, 0.17, 0.19), 0.75, metallic=0.25, grime=(0.08, 0.05, 0.03), gscale=1.3, gpos=(0.42, 0.66)),
        "garage_roof": hg._mat("Гаражи_крыша", (0.11, 0.10, 0.095), 0.8, grime=(0.085, 0.05, 0.03), gscale=1.0, gpos=(0.40, 0.66)),
        "garage_dark": hg._mat("Гаражи_темнота", (0.008, 0.008, 0.01), 0.95),
        # заборы и столбы
        "fence_metal": hg._mat("Район_забор_профлист_серый", (0.13, 0.15, 0.14), 0.7, metallic=0.3, grime=(0.10, 0.06, 0.04), gscale=0.8, gpos=(0.40, 0.64)),
        "fence_metal2": hg._mat("Район_забор_профлист_бурый", (0.17, 0.11, 0.08), 0.75, metallic=0.25, grime=(0.10, 0.06, 0.035), gscale=0.8, gpos=(0.40, 0.64)),
        "fence_concrete": hg._mat("Район_плиты_бетон", (0.30, 0.30, 0.28), 0.92, grime=(0.11, 0.11, 0.095), gscale=1.2, gpos=(0.40, 0.64)),
        "post_concrete": hg._mat("Район_столб_бетон", (0.26, 0.26, 0.24), 0.92, grime=(0.11, 0.11, 0.095), gscale=1.6, gpos=(0.40, 0.64)),
        # мусорка
        "dumpster": hg._mat("Район_контейнер", (0.06, 0.12, 0.09), 0.65, metallic=0.3, grime=(0.055, 0.04, 0.03), gscale=1.6, gpos=(0.40, 0.64)),
        "dumpster_lid": hg._mat("Район_крышка_контейнера", (0.05, 0.06, 0.065), 0.6, metallic=0.35),
        "bag": hg._mat("Подъезд_мусорный_пакет", (0.018, 0.02, 0.024), 0.42),
        "carton": hg._mat("Подъезд_картон", (0.27, 0.20, 0.13), 0.9, grime=(0.11, 0.085, 0.055), gscale=1.3, gpos=(0.40, 0.64)),
        # ржавый металл / качели / дерево / песок / покрышки
        "rust": hg._mat("Район_ржавый_металл", (0.16, 0.09, 0.055), 0.72, metallic=0.25, grime=(0.26, 0.13, 0.06), gscale=1.8, gpos=(0.44, 0.68)),
        "rust_paint": hg._mat("Район_качели_краска", (0.09, 0.16, 0.22), 0.7, metallic=0.2, grime=(0.19, 0.10, 0.055), gscale=2.0, gpos=(0.42, 0.66)),
        "wood_old": hg._mat("Район_старое_дерево", (0.16, 0.115, 0.075), 0.9, grime=(0.07, 0.05, 0.035), gscale=1.6, gpos=(0.40, 0.64)),
        "sand": hg._mat("Район_песок", (0.34, 0.29, 0.19), 0.95, grime=(0.15, 0.13, 0.09), gscale=1.8, gpos=(0.40, 0.64)),
        "tire": hg._mat("Район_покрышка", (0.02, 0.02, 0.022), 0.85),
        "tire_paint": hg._mat("Район_покрышка_крашеная", (0.40, 0.42, 0.40), 0.85, grime=(0.14, 0.13, 0.11), gscale=2.5, gpos=(0.42, 0.66)),
        "mushroom_red": hg._mat("Район_грибок_красный", (0.34, 0.07, 0.06), 0.8, grime=(0.12, 0.06, 0.05), gscale=2.5, gpos=(0.42, 0.66)),
        # машины
        "car_red": hg._mat("Район_машина_бордовая", (0.16, 0.035, 0.035), 0.45, metallic=0.35, grime=(0.07, 0.05, 0.045), gscale=1.2, gpos=(0.40, 0.64)),
        "car_blue": hg._mat("Район_машина_синяя", (0.055, 0.085, 0.14), 0.45, metallic=0.35, grime=(0.055, 0.055, 0.05), gscale=1.2, gpos=(0.40, 0.64)),
        "car_green": hg._mat("Район_машина_зелёная", (0.05, 0.09, 0.06), 0.5, metallic=0.3, grime=(0.075, 0.05, 0.035), gscale=1.2, gpos=(0.40, 0.64)),
        "car_glass": hg._mat("Район_машина_стекло", (0.012, 0.016, 0.022), 0.1, metallic=0.1),
        "chrome": hg._mat("Район_хром", (0.34, 0.35, 0.36), 0.3, metallic=0.8, grime=(0.14, 0.12, 0.1), gscale=2.0, gpos=(0.42, 0.66)),
        # ларёк
        "kiosk_wall": hg._mat("Ларёк_стена", (0.12, 0.14, 0.16), 0.7, metallic=0.15, grime=(0.07, 0.055, 0.04), gscale=1.1, gpos=(0.40, 0.64)),
        "shutter": hg._mat("Ларёк_ставни_жалюзи", (0.19, 0.19, 0.20), 0.55, metallic=0.45, grime=(0.11, 0.065, 0.04), gscale=1.8, gpos=(0.42, 0.66)),
        "sign_board": hg._mat("Магазин_вывеска_фон", (0.035, 0.045, 0.07), 0.6, metallic=0.2),
        "sign_glow": hg._mat("Магазин_вывеска_буквы", (0.4, 0.32, 0.12), 0.5, emission=(1.0, 0.80, 0.42), emit_strength=2.8),
        "sign_glow_red": hg._mat("Магазин_вывеска_24", (0.4, 0.08, 0.04), 0.5, emission=(1.0, 0.22, 0.08), emit_strength=3.2),
        "kiosk_glow": hg._mat("Ларёк_вывеска_буквы", (0.35, 0.10, 0.05), 0.5, emission=(1.0, 0.35, 0.12), emit_strength=1.8),
        "shop_lamp": hg._mat("Магазин_лампа_над_дверью", (0.4, 0.3, 0.15), 0.4, emission=(1.0, 0.82, 0.55), emit_strength=6.0),
        "shop_frame": hg._mat("Магазин_рама_окна", (0.42, 0.42, 0.38), 0.6, metallic=0.2, grime=(0.16, 0.14, 0.11), gscale=2.0, gpos=(0.42, 0.66)),
        "shop_door": hg._mat("Магазин_дверь_металл", (0.085, 0.10, 0.10), 0.55, metallic=0.45, grime=(0.08, 0.05, 0.035), gscale=1.8, gpos=(0.42, 0.66)),
        "shop_window_dark": hg._mat("Магазин_витрина_темнота", (0.02, 0.024, 0.028), 0.2, metallic=0.1),
        "win_warm": hg._mat("Район_окно_тёплый_свет", (0.3, 0.22, 0.1), 0.4, emission=(1.0, 0.70, 0.36), emit_strength=2.4),
        "win_cold": hg._mat("Район_окно_холодный_свет", (0.1, 0.12, 0.2), 0.4, emission=(0.55, 0.70, 0.98), emit_strength=2.2),
        "graffiti_white": hg._mat("Район_надпись_белая", (0.5, 0.49, 0.45), 0.85, grime=(0.2, 0.19, 0.16), gscale=1.6, gpos=(0.4, 0.64)),
    }


# ============================ ДВОР, ТРОТУАР, ДОРОГА ============================
def _paving(col, M):
    # двор и подъезд к гаражам/дороге
    hg._make_obj("Район_Асфальт_двора", [(-48.0, 48.0, -35.0, -6.3, G, G + 0.025)], M["yard_asph"], col)
    # тротуар вдоль дороги
    hg._make_obj("Район_Тротуар", [(-70.0, 70.0, -36.9, -35.0, G, G + 0.06)], M["sidewalk"], col)
    # дорога (чуть ниже двора)
    hg._make_obj("Район_Дорога", [(-96.0, 96.0, -46.5, -36.9, G - 0.03, G + 0.015)], M["yard_asph"], col)
    # бордюр между двором и тротуаром
    hg._make_obj("Район_Бордюр", [(-48.0, 48.0, -35.12, -34.95, G, G + 0.10)], hg._mats()["stair"], col)


# ============================ МАГАЗИН «ПРОДУКТЫ 24» ============================
def _shop(col, M):
    stair = hg._mats()["stair"]
    x0, x1, y0, y1 = 33.0, 41.0, -13.6, -8.0
    top = 2.75
    hg._make_obj("Магазин_Корпус", [(x0, x1, y0, y1, G, top)], M["shop_brick"], col)
    hg._make_obj("Магазин_Парапет", [(x0 - 0.14, x1 + 0.14, y0 - 0.14, y1 + 0.14, top, top + 0.20)], M["sidewalk"], col)
    # крыльцо со ступенями с западной стороны (к дому)
    hg._make_obj("Магазин_Крыльцо", [
        (31.55, x0, -11.95, -9.25, G, G + 0.16),
        (31.05, 31.55, -11.95, -9.25, G, G + 0.08),
    ], stair, col)
    # козырёк с опорами
    hg._make_obj("Магазин_Козырёк", [
        (30.95, x0 + 0.02, -12.25, -8.95, G + 2.42, G + 2.54),
        (31.08, 31.15, -12.20, -12.13, G, G + 2.42),
        (31.08, 31.15, -9.07, -9.00, G, G + 2.42),
    ], M["rust"], col)
    # дверь (западный фасад)
    hg._make_obj("Магазин_Дверь", [(x0 - 0.06, x0, -11.10, -10.15, G + 0.16, G + 2.12)], M["shop_door"], col)
    hg._make_obj("Магазин_Дверь_рама", [
        (x0 - 0.07, x0, -11.20, -11.10, G + 0.16, G + 2.22),
        (x0 - 0.07, x0, -10.15, -10.05, G + 0.16, G + 2.22),
        (x0 - 0.07, x0, -11.20, -10.05, G + 2.12, G + 2.22),
    ], M["shop_frame"], col)
    hg._make_obj("Магазин_Дверь_детали", [
        (x0 - 0.11, x0 - 0.06, -10.33, -10.26, G + 1.02, G + 1.24),
        (x0 - 0.075, x0 - 0.06, -10.74, -10.52, G + 1.52, G + 1.68),
    ], M["chrome"], col)
    # витрина севернее двери с рамой и решёткой
    wy0, wy1, wz0, wz1 = -9.95, -8.45, G + 0.95, G + 2.05
    hg._make_obj("Магазин_Витрина_стекло", [(x0 - 0.03, x0, wy0, wy1, wz0, wz1)], M["shop_window_dark"], col)
    hg._make_obj("Магазин_Витрина_рама", [
        (x0 - 0.07, x0, wy0 - 0.10, wy0, wz0 - 0.10, wz1 + 0.10),
        (x0 - 0.07, x0, wy1, wy1 + 0.10, wz0 - 0.10, wz1 + 0.10),
        (x0 - 0.07, x0, wy0, wy1, wz0 - 0.10, wz0),
        (x0 - 0.07, x0, wy0, wy1, wz1, wz1 + 0.10),
        (x0 - 0.06, x0, (wy0 + wy1) / 2 - 0.03, (wy0 + wy1) / 2 + 0.03, wz0, wz1),
        (x0 - 0.06, x0, wy0, wy1, wz0 + 0.72, wz0 + 0.78),
    ], M["shop_frame"], col)
    bars = []
    for k in range(7):
        by = wy0 + 0.12 + k * (wy1 - wy0 - 0.24) / 6.0
        bars.append((x0 - 0.11, x0 - 0.07, by - 0.018, by + 0.018, wz0 - 0.06, wz1 + 0.06))
    bars.append((x0 - 0.11, x0 - 0.07, wy0 - 0.04, wy1 + 0.04, wz0 + 0.48, wz0 + 0.53))
    hg._make_obj("Магазин_Витрина_решётка", bars, M["rust"], col)
    # лампа над дверью
    hg._make_obj("Магазин_Лампа", [(x0 - 0.24, x0 - 0.06, -10.82, -10.43, G + 2.30, G + 2.40)], M["shop_lamp"], col)
    # вывеска на фасаде
    hg._make_obj("Магазин_Вывеска_щит", [(x0 - 0.16, x0, -13.35, -8.15, top + 0.22, top + 1.24)], M["sign_board"], col)
    sx = x0 - 0.168
    rot_w = (R(90), 0.0, R(-90))
    hg._text_mesh("Магазин_Надпись_продукты", "ПРОДУКТЫ", 0.42, M["sign_glow"], col,
                  (sx, -11.28, top + 0.73), rot_w, max_width=2.62, extrude=0.02, spacing=1.08)
    hg._text_mesh("Магазин_Надпись_24", "24", 0.52, M["sign_glow_red"], col,
                  (sx, -8.86, top + 0.73), rot_w, max_width=0.92, extrude=0.02)
    # северная стена (к дому): окно с решёткой
    nx0, nx1, nz0, nz1 = 35.2, 37.6, G + 0.95, G + 1.95
    hg._make_obj("Магазин_Окно_север_стекло", [(nx0, nx1, y1, y1 + 0.03, nz0, nz1)], M["shop_window_dark"], col)
    hg._make_obj("Магазин_Окно_север_рама", [
        (nx0 - 0.10, nx0, y1, y1 + 0.08, nz0 - 0.10, nz1 + 0.10),
        (nx1, nx1 + 0.10, y1, y1 + 0.08, nz0 - 0.10, nz1 + 0.10),
        (nx0, nx1, y1, y1 + 0.08, nz0 - 0.10, nz0),
        (nx0, nx1, y1, y1 + 0.08, nz1, nz1 + 0.10),
        ((nx0 + nx1) / 2 - 0.03, (nx0 + nx1) / 2 + 0.03, y1, y1 + 0.07, nz0, nz1),
    ], M["shop_frame"], col)
    nbars = []
    for k in range(6):
        bx = nx0 + 0.15 + k * (nx1 - nx0 - 0.30) / 5.0
        nbars.append((bx - 0.018, bx + 0.018, y1 + 0.06, y1 + 0.10, nz0 - 0.06, nz1 + 0.06))
    nbars.append((nx0 - 0.04, nx1 + 0.04, y1 + 0.06, y1 + 0.10, nz0 + 0.47, nz0 + 0.52))
    hg._make_obj("Магазин_Окно_север_решётка", nbars, M["rust"], col)
    # водосточная труба на северо-восточном углу
    hg._make_obj("Магазин_Труба", [(x1 - 0.10, x1 + 0.05, y1 - 0.02, y1 + 0.10, G, top + 0.15)], M["rust"], col)
    # хлам у входа: ящики, пакеты, урна
    import props_floors
    hg._make_obj("Магазин_Ящики", props_floors._boxes_cluster(31.75, 32.65, -13.05, -12.25, G, 2), M["carton"], col)
    hg._make_obj("Магазин_Пакеты", props_floors._bag_cluster(33.75, -8.75, G), M["bag"], col)
    import props_first
    props_first._cones_obj("Магазин_Урна", [
        ((32.62, -9.55, G + 0.16), (32.62, -9.55, G + 0.62), 0.16, 0.17, 10),
    ], M["rust"], col)
    # граффити на северной стене
    pf = props_first._mats()
    hg._text_mesh("Магазин_Граффити", "ЦОЙ ЖИВ", 0.24, pf["graf_red"], col,
                  (38.9, y1 + 0.008, G + 1.45), (R(90), 0.0, R(180)), max_width=1.6, extrude=0.004)


# ============================ ЛАРЁК «ПИВО» ============================
def _kiosk(col, M):
    x0, x1, y0, y1 = -21.6, -19.0, -12.6, -10.3
    top = G + 2.45
    hg._make_obj("Ларёк_Корпус", [(x0, x1, y0, y1, G, top)], M["kiosk_wall"], col)
    hg._make_obj("Ларёк_Крыша", [(x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.38, top, top + 0.12)], M["rust"], col)
    hg._make_obj("Ларёк_Ставня", [(x0 + 0.32, x0 + 1.86, y1, y1 + 0.05, G + 0.95, G + 1.85)], M["shutter"], col)
    hg._make_obj("Ларёк_Подоконник", [(x0 + 0.22, x0 + 1.96, y1, y1 + 0.22, G + 0.88, G + 0.95)], M["rust"], col)
    hg._make_obj("Ларёк_Дверь", [(x1, x1 + 0.04, -12.15, -11.25, G, G + 2.05)], M["shop_door"], col)
    hg._make_obj("Ларёк_Вывеска_щит", [(x0 - 0.05, x1 + 0.05, y1, y1 + 0.10, top - 0.62, top - 0.10)], M["sign_board"], col)
    hg._text_mesh("Ларёк_Надпись_пиво", "ПИВО", 0.34, M["kiosk_glow"], col,
                  ((x0 + x1) / 2.0, y1 + 0.105, top - 0.36), (R(90), 0.0, R(180)), max_width=1.45, extrude=0.02, spacing=1.1)
    hg._text_mesh("Ларёк_Надпись_сигареты", "СИГАРЕТЫ • 24 ЧАСА", 0.11, M["graffiti_white"], col,
                  ((x0 + x1) / 2.0, y1 + 0.056, G + 1.40), (R(90), 0.0, R(180)), max_width=1.40, extrude=0.004)
    hg._make_obj("Ларёк_Ступень", [(x0 + 0.1, x1 - 0.1, y1 + 0.05, y1 + 0.45, G, G + 0.12)], hg._mats()["stair"], col)


# ============================ ГАРАЖИ ============================
def _garages(col, M):
    import props_first
    n, gw = 7, 3.2
    gx_start, gy0, gy1 = -36.4, -31.4, -25.6
    zt = G + 2.45
    pf = props_first._mats()
    body, roof, dark, doors = [], [], [], {"a": [], "b": [], "c": []}
    det, junk = [], []
    for i in range(n):
        gx0 = gx_start + i * gw
        gx1 = gx0 + gw
        gxc = (gx0 + gx1) / 2.0
        if i == 4:
            # открытый гараж: задняя и боковые стены, крыша, поднятые ворота, хлам внутри
            body += [
                (gx0 + 0.05, gx1 - 0.05, gy0, gy0 + 0.15, G, zt),
                (gx0 + 0.05, gx0 + 0.20, gy0, gy1, G, zt),
                (gx1 - 0.20, gx1 - 0.05, gy0, gy1, G, zt),
                (gx0 + 0.05, gx1 - 0.05, gy0, gy1, zt - 0.15, zt),
            ]
            dark.append((gx0 + 0.21, gx1 - 0.21, gy0 + 0.15, gy0 + 0.17, G, zt - 0.15))
            doors["c"].append((gx0 + 0.12, gx1 - 0.12, gy1 - 0.07, gy1 + 0.03, G + 1.55, zt - 0.02))
            # хлам: коробки и покрышки
            junk += [
                (gx0 + 0.35, gx0 + 1.05, gy0 + 0.75, gy0 + 1.45, G, G + 0.42),
                (gx0 + 0.42, gx0 + 0.95, gy0 + 0.85, gy0 + 1.35, G + 0.42, G + 0.72),
                (gx1 - 0.95, gx1 - 0.35, gy0 + 0.55, gy0 + 1.05, G, G + 0.50),
            ]
            props_first._cones_obj("Район_Гараж_хлам_покрышки", [
                ((gx1 - 0.62, gy0 + 1.75, G), (gx1 - 0.62, gy0 + 1.75, G + 0.42), 0.32, 0.32, 10),
                ((gx0 + 1.45, gy0 + 0.55, G), (gx0 + 1.45, gy0 + 0.55, G + 0.21), 0.32, 0.32, 10),
            ], M["tire"], col)
        else:
            body.append((gx0 + 0.05, gx1 - 0.05, gy0, gy1, G, zt))
            key = ("a", "b", "c")[(i * 7 + 3) % 3]
            doors[key].append((gx0 + 0.14, gx1 - 0.14, gy1 - 0.07, gy1 + 0.02, G + 0.02, zt - 0.08))
            det.append((gxc - 0.07, gxc + 0.07, gy1 + 0.02, gy1 + 0.075, G + 0.45, G + 0.60))  # замок
            det.append((gxc - 0.22, gxc + 0.22, gy1 + 0.02, gy1 + 0.04, zt - 0.52, zt - 0.34))  # номерная табличка
            hg._text_mesh("Район_Гараж_номер_%d" % (i + 1), str(10 + i), 0.14, M["graffiti_white"], col,
                          (gxc, gy1 + 0.045, zt - 0.43), (R(90), 0.0, R(180)), max_width=0.36, extrude=0.003)
        roof.append((gx0 - 0.08, gx1 + 0.08, gy0 - 0.12, gy1 + 0.26, zt, zt + 0.09))
    hg._make_obj("Район_Гаражи_корпуса", body, M["garage_wall"], col)
    hg._make_obj("Район_Гаражи_крыши", roof, M["garage_roof"], col)
    if dark:
        hg._make_obj("Район_Гаражи_темнота", dark, M["garage_dark"], col)
        hg._make_obj("Район_Гараж_хлам", junk, M["carton"], col)
    hg._make_obj("Район_Гаражи_ворота_а", doors["a"], M["garage_door_a"], col)
    hg._make_obj("Район_Гаражи_ворота_б", doors["b"], M["garage_door_b"], col)
    hg._make_obj("Район_Гаражи_ворота_в", doors["c"], M["garage_door_c"], col)
    # замки и номерные таблички — тёмный металл
    hg._make_obj("Район_Гаражи_замки", det, M["rust"], col)
    # граффити на воротах (гараж №2 — «ЦОЙ ЖИВ», гараж №6 — «КИНО»)
    gx1_2 = gx_start + 1 * gw + gw / 2.0
    hg._text_mesh("Район_Граффити_цой_жив", "ЦОЙ ЖИВ", 0.30, pf["graf_red"], col,
                  (gx1_2, gy1 + 0.028, G + 1.30), (R(90), 0.0, R(180)), max_width=2.3, extrude=0.004)
    gx1_6 = gx_start + 5 * gw + gw / 2.0
    hg._text_mesh("Район_Граффити_кино", "КИНО", 0.30, pf["graf_black"], col,
                  (gx1_6, gy1 + 0.028, G + 1.25), (R(90), 0.0, R(180)), max_width=1.7, extrude=0.004)


# ============================ МУСОРНАЯ ПЛОЩАДКА ============================
def _garbage(col, M):
    import props_floors
    x0, x1, y0, y1 = -13.2, -3.8, -17.4, -12.5
    hg._make_obj("Район_Мусорка_плита", [(x0, x1, y0, y1, G, G + 0.04)], M["sidewalk"], col)
    # бетонная ограда с трёх сторон
    hg._make_obj("Район_Мусорка_ограда", [
        (x0, x0 + 0.14, y0, y1, G + 0.04, G + 1.54),
        (x1 - 0.14, x1, y0, y1, G + 0.04, G + 1.54),
        (x0, x1, y0, y0 + 0.14, G + 0.04, G + 1.54),
    ], M["fence_concrete"], col)
    # контейнеры
    bodies, lids = [], []
    for xc in (-12.2, -10.8, -9.4, -6.3):
        yc = -16.2 if xc != -6.3 else -15.4
        bodies.append((xc - 0.52, xc + 0.52, yc - 0.48, yc + 0.48, G + 0.04, G + 0.62))
        lids.append((xc - 0.54, xc + 0.54, yc - 0.50, yc + 0.50, G + 0.62, G + 0.69))
        lids.append((xc - 0.10, xc + 0.10, yc + 0.48, yc + 0.56, G + 0.50, G + 0.60))   # ручка
    hg._make_obj("Район_Мусорка_контейнеры", bodies, M["dumpster"], col)
    hg._make_obj("Район_Мусорка_крышки", lids, M["dumpster_lid"], col)
    # пакеты и коробки рядом
    hg._make_obj("Район_Мусорка_пакеты_1", props_floors._bag_cluster(-5.0, -14.6, G + 0.04), M["bag"], col)
    hg._make_obj("Район_Мусорка_пакеты_2", props_floors._bag_cluster(-12.3, -14.2, G + 0.04), M["bag"], col)
    hg._make_obj("Район_Мусорка_пакеты_3", props_floors._bag_cluster(-7.8, -13.6, G + 0.04), M["bag"], col)
    hg._make_obj("Район_Мусорка_коробки", props_floors._boxes_cluster(-4.9, -4.2, -13.6, -12.9, G + 0.04, 2), M["carton"], col)


# ============================ ДЕТСКАЯ ПЛОЩАДКА ============================
def _bench_parts(x0, x1, y_seat, back=True, h_seat=0.42, broken=False):
    """Скамейка: возвращает (wood_boxes, metal_boxes). Спинка — со стороны +Y (к дому)."""
    wood, metal = [], []
    wood.append((x0, x1, y_seat, y_seat + 0.30, G + h_seat, G + h_seat + 0.045))
    if back:
        wood.append((x0, x1, y_seat + 0.27, y_seat + 0.31, G + h_seat + 0.22, G + h_seat + 0.50))
        if broken:
            wood[-1] = (x0, x0 + (x1 - x0) * 0.55, y_seat + 0.27, y_seat + 0.31, G + h_seat + 0.22, G + h_seat + 0.50)
    for lx in (x0 + 0.08, x1 - 0.16):
        metal.append((lx, lx + 0.08, y_seat + 0.04, y_seat + 0.24, G, G + h_seat))
        metal.append((lx, lx + 0.08, y_seat + 0.24, y_seat + 0.30, G + h_seat * 0.4, G + h_seat + (0.46 if back else 0.02)))
    return wood, metal


def _playground(col, M):
    import props_first
    # песочница с грибком
    sx0, sx1, sy0, sy1 = 3.0, 5.4, -16.9, -15.0
    hg._make_obj("Район_Песочница_борт", [
        (sx0, sx1, sy0, sy0 + 0.08, G, G + 0.20), (sx0, sx1, sy1 - 0.08, sy1, G, G + 0.20),
        (sx0, sx0 + 0.08, sy0, sy1, G, G + 0.20), (sx1 - 0.08, sx1, sy0, sy1, G, G + 0.20),
    ], M["wood_old"], col)
    hg._make_obj("Район_Песочница_песок", [(sx0 + 0.08, sx1 - 0.08, sy0 + 0.08, sy1 - 0.08, G, G + 0.12)], M["sand"], col)
    pcx, pcy = 4.9, -15.6
    props_first._cones_obj("Район_Грибок_столбик", [((pcx, pcy, G), (pcx, pcy, G + 2.05), 0.06, 0.05, 8)], M["wood_old"], col)
    props_first._cones_obj("Район_Грибок_шляпка", [
        ((pcx, pcy, G + 1.72), (pcx, pcy, G + 1.86), 0.30, 0.92, 10),
        ((pcx, pcy, G + 1.86), (pcx, pcy, G + 2.26), 0.92, 0.10, 10),
    ], M["mushroom_red"], col)
    # ржавые качели
    yc, xa, xb, top = -18.2, 8.2, 11.0, G + 2.25
    posts = []
    for x in (xa, xb):
        for sy_ in (-0.55, 0.55):
            posts.append(((x, yc + sy_, G), (x, yc, top), 0.035, 0.03, 6))
    props_first._cones_obj("Район_Качели_опоры", posts, M["rust_paint"], col)
    hg._make_obj("Район_Качели_перекладина", [(xa - 0.25, xb + 0.25, yc - 0.035, yc + 0.035, top - 0.03, top + 0.03)], M["rust_paint"], col)
    chains, seats = [], []
    for scx in (8.85, 10.35):
        seats.append((scx - 0.26, scx + 0.26, yc - 0.10, yc + 0.10, G + 0.52, G + 0.56))
        for dx in (-0.22, 0.22):
            chains.append(((scx + dx, yc, G + 0.56), (scx + dx, yc, top), 0.013, 0.013, 4))
    props_first._cones_obj("Район_Качели_цепи", chains, M["rust"], col)
    hg._make_obj("Район_Качели_сиденья", seats, M["wood_old"], col)
    # крашеные покрышки
    props_first._cones_obj("Район_Покрышки", [
        ((2.3, -19.6, G), (2.3, -19.6, G + 0.24), 0.34, 0.34, 10),
        ((13.6, -15.3, G), (13.6, -15.3, G + 0.24), 0.34, 0.34, 10),
        ((4.0, -21.2, G), (4.0, -21.2, G + 0.24), 0.34, 0.34, 10),
    ], M["tire_paint"], col)
    # сломанная лавочка
    wood, metal = _bench_parts(6.6, 8.4, -21.5, back=True, broken=True)
    hg._make_obj("Район_Лавочка_детская_доски", wood, M["wood_old"], col)
    hg._make_obj("Район_Лавочка_детская_каркас", metal, M["rust"], col)


# ============================ МАШИНЫ ============================
def _car(col, M, name, x0, yc, length, paint, wheels=True):
    import props_first
    zb, zt = G, G + 0.30
    body = [(x0, x0 + length, yc - 0.81, yc + 0.81, G + 0.30, G + 0.86)]
    cab0, cab1 = x0 + length * 0.24, x0 + length * 0.76
    body.append((cab0, cab1, yc - 0.72, yc + 0.72, G + 0.86, G + 1.32))
    hg._make_obj(name + "_кузов", body, paint, col)
    glass = [
        (cab0 + 0.02, cab0 + 0.09, yc - 0.66, yc + 0.66, G + 0.93, G + 1.27),
        (cab1 - 0.09, cab1 - 0.02, yc - 0.66, yc + 0.66, G + 0.93, G + 1.27),
        (cab0 + 0.10, cab1 - 0.10, yc - 0.745, yc - 0.72, G + 0.93, G + 1.27),
        (cab0 + 0.10, cab1 - 0.10, yc + 0.72, yc + 0.745, G + 0.93, G + 1.27),
    ]
    hg._make_obj(name + "_стёкла", glass, M["car_glass"], col)
    hg._make_obj(name + "_бамперы", [
        (x0 - 0.09, x0, yc - 0.80, yc + 0.80, G + 0.38, G + 0.49),
        (x0 + length, x0 + length + 0.09, yc - 0.80, yc + 0.80, G + 0.38, G + 0.49),
    ], M["chrome"], col)
    axles = (x0 + 0.78, x0 + length - 0.82)
    if wheels:
        cones = []
        for ax in axles:
            for y_side in (-1, 1):
                y0w, y1w = yc + y_side * 0.68, yc + y_side * 0.88
                cones.append(((ax, min(y0w, y1w), G + 0.30), (ax, max(y0w, y1w), G + 0.30), 0.30, 0.30, 10))
        props_first._cones_obj(name + "_колёса", cones, M["tire"], col)
    else:
        bricks = []
        for ax in axles:
            for dy in (-0.42, 0.22):
                bricks.append((ax - 0.24, ax + 0.24, yc + dy, yc + dy + 0.22, G, G + 0.30))
        hg._make_obj(name + "_кирпичи", bricks, M["mushroom_red"], col)


def _cars(col, M):
    _car(col, M, "Район_Машина_бордовая", -15.8, -8.55, 4.15, M["car_red"])
    _car(col, M, "Район_Машина_синяя", 15.6, -8.65, 4.70, M["car_blue"])
    _car(col, M, "Район_Машина_зелёная", -11.2, -23.8, 4.15, M["car_green"], wheels=False)


# ============================ ЗАБОРЫ, СТОЛБЫ, ПРОВОДА ============================
def _fences(col, M):
    a, b, posts = [], [], []
    step = 3.15

    def fence_x(x0, x1, y0, y1, nseg):
        seg = (y1 - y0) / nseg
        for k in range(nseg):
            ya = y0 + k * seg + 0.02
            yb = y0 + (k + 1) * seg - 0.02
            (a if k % 2 == 0 else b).append((x0, x1, ya, yb, G, G + 2.05))
            posts.append((x0 - 0.04, x1 + 0.04, ya - 0.10, ya + 0.04, G, G + 2.16))

    def fence_y(y0, y1, x0, x1, nseg):
        seg = (x1 - x0) / nseg
        for k in range(nseg):
            xa = x0 + k * seg + 0.02
            xb = x0 + (k + 1) * seg - 0.02
            (a if k % 2 == 0 else b).append((xa, xb, y0, y1, G, G + 2.05))
            posts.append((xa - 0.10, xa + 0.04, y0 - 0.04, y1 + 0.04, G, G + 2.16))

    fence_x(46.0, 46.07, -25.27, -6.3, 6)        # восточный забор
    fence_x(-40.57, -40.5, -25.27, -6.3, 6)      # западный забор
    fence_y(-25.34, -25.27, -40.5, -36.5, 1)     # юго-западный примыкает к гаражам
    fence_y(-25.34, -25.27, 26.0, 30.5, 1)       # юго-восточный (с проездом-дырой 30.5..33.5)
    fence_y(-25.34, -25.27, 33.5, 46.0, 4)
    hg._make_obj("Район_Забор_профлист_а", a, M["fence_metal"], col)
    hg._make_obj("Район_Забор_профлист_б", b, M["fence_metal2"], col)
    hg._make_obj("Район_Забор_столбы", posts, M["post_concrete"], col)
    # граффити на восточном заборе (смотрит во двор, −X)
    import props_first
    pf = props_first._mats()
    hg._text_mesh("Район_Граффити_забор", "ЦОЙ ЖИВ", 0.42, pf["graf_red"], col,
                  (45.992, -15.5, G + 1.35), (R(90), 0.0, R(-90)), max_width=2.5, extrude=0.004)


def _poles_wires(col, M):
    import props_first
    py = -24.3
    px = [-39.0, -17.5, 4.0, 25.5, 47.5]
    ztop = G + 6.6
    poles, arms = [], []
    for x in px:
        poles.append(((x, py, G), (x, py, ztop), 0.135, 0.09, 8))
        arms.append((x - 0.65, x + 0.65, py - 0.05, py + 0.05, ztop - 0.50, ztop - 0.42))
    props_first._cones_obj("Район_Столбы_ЛЭП", poles, M["post_concrete"], col)
    hg._make_obj("Район_Траверсы_ЛЭП", arms, M["wood_old"], col)
    verts, faces = [], []
    zw = ztop - 0.44
    for i in range(len(px) - 1):
        for dy in (-0.52, 0.0, 0.52):
            hg._wire_parts(verts, faces, (px[i], py + dy * 0.05, zw), (px[i + 1], py + dy * 0.05, zw),
                           0.70, r=0.015, segs=12, sides=4)
    # провода от нового фонаря к дому и к соседнему фонарю
    lp = (-24.6, -11.6)
    hg._wire_parts(verts, faces, (lp[0], lp[1], 5.12), (-25.8, -hg.HY - 0.14, 8.3), 0.8, r=0.022, segs=16, sides=5)
    hg._wire_parts(verts, faces, (lp[0], lp[1], 5.12), (hg.LAMP_POS[0][0], hg.LAMP_POS[0][1], 5.10), 1.25, r=0.022, segs=22, sides=5)
    mesh = bpy.data.meshes.new("Район_Провода")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Район_Провода", mesh)
    col.objects.link(obj)
    obj.data.materials.append(hg._mats()["wire"])


def _broken_lamp(col, M):
    """Сломанный фонарь на детской площадке: столб без плафона."""
    lx, ly, top = 12.6, -13.3, G + 5.2
    hg._make_obj("Район_Сломанный_фонарь", [
        (lx - 0.20, lx + 0.20, ly - 0.20, ly + 0.20, G, G + 0.12),
        (lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, G + 0.12, top),
        (lx - 0.05, lx + 0.05, ly, ly + 1.25, top - 0.12, top),
    ], hg._mats()["street_metal"], col)


# ============================ ЛАВОЧКИ И УРНЫ У ПОДЪЕЗДОВ ============================
def _benches(col, M):
    import props_first
    wood, metal = [], []
    for (x0, x1, y) in ((-25.7, -24.0, -8.45), (28.0, 29.7, -8.45)):
        w, m_ = _bench_parts(x0, x1, y, back=True)
        wood += w
        metal += m_
    hg._make_obj("Район_Лавочки_доски", wood, M["wood_old"], col)
    hg._make_obj("Район_Лавочки_каркас", metal, M["rust"], col)
    urns = []
    for (ux, uy) in ((-23.5, -8.15), (30.1, -8.15)):
        urns.append(((ux, uy, G + 0.02), (ux, uy, G + 0.56), 0.17, 0.19, 10))
    props_first._cones_obj("Район_Урны", urns, M["rust"], col)


# ============================ ФОНОВЫЕ ПАНЕЛЬКИ ============================
def _window_cols(lo, hi, pitch=5.6 / 3.0):
    first = pitch / 2.0
    import math as _m
    k = _m.ceil((lo + 0.55 - first) / pitch)
    cols = []
    c = first + k * pitch
    while c + 0.55 < hi:
        cols.append(c)
        c += pitch
    return cols


def _panelka(col, M, name, x0, x1, y0, y1, floors, face, seed, lit_frac=0.13, roof_box=True):
    """Фоновая панелька: коробка с текстурой (3 окна × 2 этажа, шаг 2.8 м) и редкими светящимися окнами."""
    top = G + floors * 2.8
    hg._make_obj(name, [(x0, x1, y0, y1, G, top)], M["panelka"], col)
    if roof_box:
        hg._make_obj(name + "_надстройка", [
            (x0 + 1.2, x0 + 4.4, y0 + 2.2, y0 + 5.8, top, top + 2.2),
        ], M["post_concrete"], col)
    rnd = random.Random(seed)
    warm, cold = [], []
    fx = fy = 0.0
    if face in ("W", "E"):
        cols = _window_cols(y0, y1)
        fx = x0 if face == "W" else x1
    else:
        cols = _window_cols(x0, x1)
        fy = y0 if face == "S" else y1
    for k in range(floors):
        zc = 1.4 + 2.8 * k
        for c in cols:
            if rnd.random() > lit_frac:
                continue
            (cold if rnd.random() < 0.3 else warm).append((face, fx, fy, c, zc))
    for lst, key, suffix in ((warm, "win_warm", "тёплые"), (cold, "win_cold", "холодные")):
        boxes = []
        for (fc, fx, fy, c, zc) in lst:
            if fc == "W":
                boxes.append((fx - 0.06, fx, c - 0.44, c + 0.44, zc - 0.62, zc + 0.62))
            elif fc == "E":
                boxes.append((fx, fx + 0.06, c - 0.44, c + 0.44, zc - 0.62, zc + 0.62))
            elif fc == "N":
                boxes.append((c - 0.44, c + 0.44, fy, fy + 0.06, zc - 0.62, zc + 0.62))
            else:
                boxes.append((c - 0.44, c + 0.44, fy - 0.06, fy, zc - 0.62, zc + 0.62))
        if boxes:
            hg._make_obj(name + "_окна_" + suffix, boxes, M[key], col)


def _panelki(col, M):
    # восточная 5-этажка (торцом к двору)
    _panelka(col, M, "Район_Панелька_восток", 56.0, 67.0, -39.4, -5.0, 5, "W", 201, 0.18)
    # западная 9-этажка
    _panelka(col, M, "Район_Панелька_запад", -70.0, -59.0, -32.0, -4.0, 9, "E", 202, 0.15)
    # южная 9-этажка за дорогой
    _panelka(col, M, "Район_Панелька_юг_9", -8.4, 36.4, -60.0, -49.0, 9, "N", 203, 0.22)
    # юго-западная 5-этажка за дорогой
    _panelka(col, M, "Район_Панелька_юг_5", -64.4, -30.8, -58.0, -47.0, 5, "N", 204, 0.19)
    # северная 5-этажка за нашим домом
    _panelka(col, M, "Район_Панелька_север", -18.0, 15.6, 34.0, 45.0, 5, "S", 205, 0.16, roof_box=False)


# ============================ СБОРКА ============================
def build_district():
    col = hg._coll("Район", hg._root())
    # если пересобираем — убираем старое
    for o in list(col.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    M = _mats()
    _paving(col, M)
    _shop(col, M)
    _kiosk(col, M)
    _garages(col, M)
    _garbage(col, M)
    _playground(col, M)
    _cars(col, M)
    _fences(col, M)
    _poles_wires(col, M)
    _broken_lamp(col, M)
    _benches(col, M)
    _panelki(col, M)
    print("Район готов: объектов в коллекции «Район» —", len(col.objects))
