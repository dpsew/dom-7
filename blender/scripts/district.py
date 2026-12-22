# -*- coding: utf-8 -*-
"""
Внешняя локация «неблагополучный район» вокруг дома (коллекция «Район»):
  * дворовый асфальт с заплатами/трещинами/лужами, тротуар, дорога, асфальт и парковка у магазина;
  * магазин «ШЕСТЁРОЧКА» — большой отдельно стоящий павильон далеко к востоку от дома (как «Пятёрочка» в спальнике):
    зелёно-белый фасад, светящаяся вывеска с красным кругом-«6», входная группа с тамбуром и раздвижными дверями,
    две большие витрины с решётками/рамами и акционными плакатами, крыльцо со ступенями и пандусом, тележки, ящик «ЛЁД»,
    штендер «АКЦИЯ», урны, вентблоки на крыше, парковка с разметкой и машинами;
  * ларёк «ПИВО» у западного подъезда (закрытые жалюзи, вывеска, ступенька);
  * гаражный кооператив вдоль юго-западного забора (7 гаражей, разные ворота, один открыт с хламом, номера, граффити);
  * мусорная площадка у южного выезда (плита, бетонная ограда, 4 контейнера, пакеты, коробки);
  * детская площадка в глубине двора (песочница с грибком, ржавые качели, покрышки, сломанная лавочка, сломанный фонарь);
  * машины: две у дома, разобранная на кирпичах у гаражей, две на парковке магазина;
  * забор из профлиста по периметру двора (въездные ворота-проём на юге, калитка к магазину на востоке, распахнутые створки);
  * бетонные столбы ЛЭП с провисающими проводами вдоль южного забора, провода к дому и магазину;
  * лавочки и урны у подъездов и на площадке;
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
        "car_silver": hg._mat("Район_машина_серая", (0.21, 0.22, 0.23), 0.42, metallic=0.45, grime=(0.09, 0.085, 0.075), gscale=1.2, gpos=(0.40, 0.64)),
        "car_dark": hg._mat("Район_машина_чёрная", (0.025, 0.03, 0.038), 0.42, metallic=0.45, grime=(0.05, 0.045, 0.04), gscale=1.2, gpos=(0.40, 0.64)),
        "car_glass": hg._mat("Район_машина_стекло", (0.012, 0.016, 0.022), 0.1, metallic=0.1),
        "chrome": hg._mat("Район_хром", (0.34, 0.35, 0.36), 0.3, metallic=0.8, grime=(0.14, 0.12, 0.1), gscale=2.0, gpos=(0.42, 0.66)),
        # ларёк
        "kiosk_wall": hg._mat("Ларёк_стена", (0.12, 0.14, 0.16), 0.7, metallic=0.15, grime=(0.07, 0.055, 0.04), gscale=1.1, gpos=(0.40, 0.64)),
        "shutter": hg._mat("Ларёк_ставни_жалюзи", (0.19, 0.19, 0.20), 0.55, metallic=0.45, grime=(0.11, 0.065, 0.04), gscale=1.8, gpos=(0.42, 0.66)),
        "kiosk_glow": hg._mat("Ларёк_вывеска_буквы", (0.35, 0.10, 0.05), 0.5, emission=(1.0, 0.35, 0.12), emit_strength=1.8),
        # магазин «ШЕСТЁРОЧКА»
        "shop_facade_white": hg._mat("Магазин_фасад_белый", (0.46, 0.47, 0.44), 0.75, grime=(0.16, 0.14, 0.11), gscale=2.2, gpos=(0.42, 0.66)),
        "shop_facade_green": hg._mat("Магазин_фасад_зелёный", (0.025, 0.16, 0.07), 0.62, metallic=0.15, grime=(0.035, 0.07, 0.04), gscale=1.8, gpos=(0.42, 0.66)),
        "sign_board_green": hg._mat("Магазин_вывеска_зелёный_фон", (0.008, 0.055, 0.03), 0.55, metallic=0.2),
        "sign_glow": hg._mat("Магазин_вывеска_буквы", (0.4, 0.32, 0.12), 0.5, emission=(1.0, 0.86, 0.50), emit_strength=3.2),
        "sign_disc_red": hg._mat("Магазин_логотип_красный", (0.52, 0.035, 0.025), 0.45, emission=(1.0, 0.09, 0.06), emit_strength=1.15),
        "sign_white": hg._mat("Магазин_логотип_цифра", (0.6, 0.6, 0.55), 0.45, emission=(1.0, 0.97, 0.88), emit_strength=2.4),
        "shop_lamp": hg._mat("Магазин_лампа_над_дверью", (0.4, 0.3, 0.15), 0.4, emission=(1.0, 0.86, 0.62), emit_strength=6.5),
        "shop_frame": hg._mat("Магазин_рама_окна", (0.42, 0.42, 0.38), 0.6, metallic=0.2, grime=(0.16, 0.14, 0.11), gscale=2.0, gpos=(0.42, 0.66)),
        "shop_door": hg._mat("Магазин_дверь_металл", (0.085, 0.10, 0.10), 0.55, metallic=0.45, grime=(0.08, 0.05, 0.035), gscale=1.8, gpos=(0.42, 0.66)),
        "shop_window_dark": hg._mat("Магазин_витрина_темнота", (0.02, 0.024, 0.028), 0.2, metallic=0.1),
        "shop_glass_glow": hg._mat("Магазин_витрина_свет", (0.04, 0.085, 0.05), 0.15, metallic=0.1, emission=(0.32, 0.60, 0.38), emit_strength=0.55),
        "promo_red": hg._mat("Магазин_плакат_красный", (0.45, 0.05, 0.04), 0.5, emission=(1.0, 0.16, 0.10), emit_strength=1.5),
        "promo_yellow": hg._mat("Магазин_плакат_жёлтый", (0.5, 0.4, 0.1), 0.5, emission=(1.0, 0.82, 0.24), emit_strength=1.5),
        "promo_white": hg._mat("Магазин_плакат_белый", (0.5, 0.5, 0.46), 0.6, emission=(0.92, 0.92, 0.86), emit_strength=0.9),
        "paint_line": hg._mat("Район_разметка_белая", (0.42, 0.42, 0.39), 0.85, grime=(0.2, 0.19, 0.16), gscale=2.4, gpos=(0.42, 0.66)),
        "panel_metal": hg._mat("Магазин_вентблок", (0.16, 0.17, 0.18), 0.55, metallic=0.4, grime=(0.09, 0.08, 0.07), gscale=1.4, gpos=(0.42, 0.66)),
        "win_warm": hg._mat("Район_окно_тёплый_свет", (0.3, 0.22, 0.1), 0.4, emission=(1.0, 0.70, 0.36), emit_strength=2.4),
        "win_cold": hg._mat("Район_окно_холодный_свет", (0.1, 0.12, 0.2), 0.4, emission=(0.55, 0.70, 0.98), emit_strength=2.2),
        "graffiti_white": hg._mat("Район_надпись_белая", (0.5, 0.49, 0.45), 0.85, grime=(0.2, 0.19, 0.16), gscale=1.6, gpos=(0.4, 0.64)),
    }


# ============================ ДВОР, ТРОТУАР, ДОРОГА ============================
def _paving(col, M):
    # двор до восточного забора и асфальт вокруг магазина (к востоку от забора)
    hg._make_obj("Район_Асфальт_двора", [(-47.0, 49.0, -35.0, -10.0, G, G + 0.025)], M["yard_asph"], col)
    hg._make_obj("Район_Асфальт_у_магазина", [(49.0, 84.0, -35.0, -10.0, G, G + 0.025)], M["yard_asph"], col)
    # тротуар вдоль дороги
    hg._make_obj("Район_Тротуар", [(-70.0, 84.0, -36.9, -35.0, G, G + 0.06)], M["sidewalk"], col)
    # дорога (чуть ниже двора)
    hg._make_obj("Район_Дорога", [(-100.0, 100.0, -46.5, -36.9, G - 0.03, G + 0.015)], M["yard_asph"], col)
    # бордюр между двором и тротуаром
    hg._make_obj("Район_Бордюр", [(-47.0, 84.0, -35.12, -34.95, G, G + 0.10)], hg._mats()["stair"], col)


# ============================ МАГАЗИН «ШЕСТЁРОЧКА» ============================
def _disc_x(col, name, x_face, yc, zc, radius, mat, thick=0.05, sides=26):
    """Круглый диск-логотип в плоскости YZ (лицом на запад, −X), с крышками."""
    xf = x_face
    xb = x_face + thick
    verts, faces = [], []
    for k in range(sides):
        a = 2.0 * math.pi * k / sides
        y = yc + radius * math.cos(a)
        z = zc + radius * math.sin(a)
        verts.append((xb, y, z))
        verts.append((xf, y, z))
    for k in range(sides):
        j = (k + 1) % sides
        faces.append((2 * k, 2 * k + 1, 2 * j + 1, 2 * j))
    cf = len(verts)
    verts.append((xf, yc, zc))
    cb = len(verts)
    verts.append((xb, yc, zc))
    for k in range(sides):
        j = (k + 1) % sides
        faces.append((cf, 2 * j + 1, 2 * k + 1))
        faces.append((cb, 2 * k, 2 * j))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _shop_window(col, M, xw, ya, yb, za, zb, tag):
    """Витрина на западном фасаде (x=xw, лицом −X): тёмное стекло с зеленоватым отсветом,
    белая рама с импостами и акционные плакаты за стеклом."""
    R90 = R(90)
    rot_w = (R90, 0.0, R(-90))
    glass = [(xw + 0.03, xw + 0.05, ya, yb, za, zb)]
    hg._make_obj("Магазин_Витрина_%s_стекло" % tag, glass, M["shop_glass_glow"], col)
    f = 0.09
    frame = [
        (xw - 0.05, xw + 0.05, ya - f, ya, za - f, zb + f),
        (xw - 0.05, xw + 0.05, yb, yb + f, za - f, zb + f),
        (xw - 0.05, xw + 0.05, ya - f, yb + f, za - f, za),
        (xw - 0.05, xw + 0.05, ya - f, yb + f, zb, zb + f),
    ]
    # стойки-импосты: делим на 3 секции
    for k in (1, 2):
        by = ya + (yb - ya) * k / 3.0
        frame.append((xw - 0.04, xw + 0.05, by - 0.04, by + 0.04, za, zb))
    # горизонтальная перемычка в верхней трети
    fz = za + (zb - za) * 0.68
    frame.append((xw - 0.04, xw + 0.05, ya, yb, fz - 0.035, fz + 0.035))
    hg._make_obj("Магазин_Витрина_%s_рама" % tag, frame, M["shop_frame"], col)
    # подоконная полоса (цоколь витрины)
    hg._make_obj("Магазин_Витрина_%s_цоколь" % tag, [(xw - 0.06, xw + 0.04, ya - 0.02, yb + 0.02, G, za - 0.02)], M["shop_facade_green"], col)
    # плакаты за стеклом (чуть впереди стекла)
    px0, px1 = xw + 0.015, xw + 0.028
    yc = (ya + yb) / 2.0
    posters = [
        (px0, px1, ya + 0.35, ya + 1.55, za + 0.28, zb - 0.35, M["promo_yellow"]),
        (px0, px1, yc - 0.62, yc + 0.62, za + 0.30, za + 1.45, M["promo_red"]),
        (px0, px1, yb - 1.15, yb - 0.35, za + 0.32, zb - 0.42, M["promo_white"]),
    ]
    for k, (pxa, pxb, pya, pyb, pza, pzb, mat) in enumerate(posters):
        hg._make_obj("Магазин_Витрина_%s_плакат_%d" % (tag, k), [(pxa, pxb, pya, pyb, pza, pzb)], mat, col)
    tx = xw + 0.010
    hg._text_mesh("Магазин_Витрина_%s_текст_скидки" % tag, "СКИДКИ", 0.24, M["sign_white"], col,
                  (tx, ya + 0.95, za + 0.95), rot_w, max_width=0.95, extrude=0.006, spacing=1.05)
    hg._text_mesh("Магазин_Витрина_%s_текст_до50" % tag, "ДО -50%", 0.17, M["sign_white"], col,
                  (tx, ya + 0.95, za + 0.58), rot_w, max_width=0.92, extrude=0.006)
    hg._text_mesh("Магазин_Витрина_%s_текст_акция" % tag, "АКЦИЯ", 0.30, M["sign_white"], col,
                  (tx, yc, za + 0.92), rot_w, max_width=1.05, extrude=0.006, spacing=1.06)
    hg._text_mesh("Магазин_Витрина_%s_текст_1plus1" % tag, "1 + 1", 0.25, M["promo_yellow"], col,
                  (tx, yc, za + 0.48), rot_w, max_width=0.85, extrude=0.006)
    hg._text_mesh("Магазин_Витрина_%s_текст_свежее" % tag, "СВЕЖЕЕ", 0.16, M["promo_red"], col,
                  (tx, yb - 0.75, za + 0.98), rot_w, max_width=0.72, extrude=0.006)
    # ценник-цифры
    hg._text_mesh("Магазин_Витрина_%s_текст_99" % tag, "99", 0.30, M["sign_white"], col,
                  (tx, yb - 0.75, za + 0.60), rot_w, max_width=0.62, extrude=0.006)


def _shop(col, M):
    stair = hg._mats()["stair"]
    x0, x1, y0, y1 = 56.0, 70.0, -22.0, -8.0
    top = G + 4.30
    # корпус, крыша-парапет, вентблоки
    hg._make_obj("Магазин_Корпус", [(x0, x1, y0, y1, G, top)], M["shop_brick"], col)
    hg._make_obj("Магазин_Парапет", [(x0 - 0.14, x1 + 0.14, y0 - 0.14, y1 + 0.14, top, top + 0.22)], M["sidewalk"], col)
    hg._make_obj("Магазин_Вентблоки", [
        (x0 + 2.0, x0 + 3.8, y0 + 1.8, y0 + 3.4, top + 0.22, top + 1.15),
        (x0 + 7.2, x0 + 9.4, y0 + 4.4, y0 + 5.8, top + 0.22, top + 0.98),
        (x0 + 4.0, x0 + 5.2, y1 - 3.2, y1 - 1.8, top + 0.22, top + 0.90),
    ], M["panel_metal"], col)
    # фасадные панели (запад, x=x0): белая облицовка + зелёный цоколь
    hg._make_obj("Магазин_Фасад_белый", [(x0 - 0.04, x0 + 0.02, y0, y1, G + 0.50, top - 1.35)], M["shop_facade_white"], col)
    hg._make_obj("Магазин_Фасад_цоколь", [(x0 - 0.06, x0 + 0.02, y0, y1, G, G + 0.50)], M["shop_facade_green"], col)
    # вывеска: зелёный щит на всю ширину фасада, белая окантовка
    hg._make_obj("Магазин_Вывеска_щит", [(x0 - 0.10, x0 + 0.02, y0 - 0.12, y1 + 0.12, top - 1.35, top + 0.08)], M["sign_board_green"], col)
    hg._make_obj("Магазин_Вывеска_окантовка", [
        (x0 - 0.13, x0 + 0.02, y0 - 0.16, y1 + 0.16, top + 0.08, top + 0.20),
        (x0 - 0.13, x0 + 0.02, y0 - 0.16, y1 + 0.16, top - 1.47, top - 1.35),
    ], M["shop_facade_white"], col)
    # логотип: красный круг с белой «6» + надпись «ШЕСТЁРОЧКА»
    zc_sign = top - 0.61
    _disc_x(col, "Магазин_Логотип_круг", x0 - 0.155, -20.35, zc_sign, 0.52, M["sign_disc_red"], thick=0.05)
    rot_w = (R(90), 0.0, R(-90))
    hg._text_mesh("Магазин_Логотип_цифра_6", "6", 0.70, M["sign_white"], col,
                  (x0 - 0.165, -20.35, zc_sign - 0.015), rot_w, max_width=0.50, extrude=0.018)
    hg._text_mesh("Магазин_Надпись_шестерочка", "ШЕСТЁРОЧКА", 0.86, M["sign_glow"], col,
                  (x0 - 0.155, -14.20, zc_sign), rot_w, max_width=9.55, extrude=0.028, spacing=1.04)
    # подпись мелким шрифтом на вывеске под логотипом/по правому краю
    hg._text_mesh("Магазин_Надпись_продукты", "ПРОДУКТЫ • 24 ЧАСА", 0.17, M["promo_white"], col,
                  (x0 - 0.125, -12.10, top - 1.24), rot_w, max_width=3.6, extrude=0.008, spacing=1.08)

    # входная группа: тамбур (выступ 54.40..56.0), центр y=-15.0
    xp, ya, yb = 54.40, -16.75, -13.25
    pt = G + 2.78
    # площадка и ступени
    hg._make_obj("Магазин_Крыльцо", [
        (xp - 1.20, x0, ya - 0.25, yb + 0.25, G, G + 0.12),
        (xp - 1.65, xp - 1.20, ya - 0.05, yb + 0.05, G, G + 0.06),
    ], stair, col)
    # пандус для тележек у северного края крыльца
    hg._make_obj("Магазин_Пандус", [(xp - 2.30, x0, yb + 0.25, yb + 1.05, G, G + 0.07)], M["shop_frame"], col)
    # каркас тамбура: белые стойки и перекрытие
    hg._make_obj("Магазин_Тамбур", [
        (xp, xp + 0.12, ya, ya + 0.22, G + 0.12, pt),
        (xp, xp + 0.12, yb - 0.22, yb, G + 0.12, pt),
        (xp, x0, ya, yb, pt, pt + 0.14),
        (xp + 0.12, x0, ya + 0.22, ya + 0.30, G + 0.12, pt),
        (xp + 0.12, x0, yb - 0.30, yb - 0.22, G + 0.12, pt),
    ], M["shop_facade_white"], col)
    # зелёная шапка тамбура
    hg._make_obj("Магазин_Тамбур_шапка", [(xp - 0.04, x0, ya - 0.06, yb + 0.06, pt - 0.52, pt)], M["shop_facade_green"], col)
    # раздвижные двери (стекло со слабым светом) и рама
    d0, d1 = ya + 0.30, yb - 0.30
    dg0, dg1 = G + 0.12, pt - 0.52
    dm = (d0 + d1) / 2.0
    hg._make_obj("Магазин_Двери_стекло", [
        (xp + 0.10, xp + 0.14, d0, dm - 0.05, dg0 + 0.06, dg1 - 0.08),
        (xp + 0.10, xp + 0.14, dm + 0.05, d1, dg0 + 0.06, dg1 - 0.08),
    ], M["shop_glass_glow"], col)
    hg._make_obj("Магазин_Двери_рама", [
        (xp + 0.05, xp + 0.16, d0, d0 + 0.07, dg0, dg1),
        (xp + 0.05, xp + 0.16, d1 - 0.07, d1, dg0, dg1),
        (xp + 0.05, xp + 0.16, dm - 0.055, dm + 0.055, dg0, dg1),
        (xp + 0.05, xp + 0.16, d0, d1, dg1 - 0.08, dg1),
        (xp + 0.05, xp + 0.16, d0, d1, dg0, dg0 + 0.06),
        (xp + 0.09, xp + 0.15, dm - 0.16, dm - 0.13, G + 1.02, G + 1.46),   # ручки
        (xp + 0.09, xp + 0.15, dm + 0.13, dm + 0.16, G + 1.02, G + 1.46),
    ], M["shop_frame"], col)
    # текст на дверях: «ОТКРЫТО» + «24 ЧАСА», «НАЛИЧНЫЕ / КАРТА»
    hg._text_mesh("Магазин_Двери_открыто", "ОТКРЫТО", 0.13, M["sign_white"], col,
                  (xp + 0.085, dm, G + 1.86), rot_w, max_width=0.72, extrude=0.006, spacing=1.08)
    hg._text_mesh("Магазин_Двери_24часа", "24 ЧАСА", 0.11, M["promo_yellow"], col,
                  (xp + 0.085, dm, G + 1.66), rot_w, max_width=0.66, extrude=0.006)
    # плакат «СКИДКИ» на двери
    hg._make_obj("Магазин_Двери_плакат", [(xp + 0.075, xp + 0.095, dm + 0.14, dm + 0.66, G + 0.72, G + 1.42)], M["promo_red"], col)
    hg._text_mesh("Магазин_Двери_скидки", "СКИДКИ", 0.12, M["sign_white"], col,
                  (xp + 0.065, dm + 0.40, G + 1.16), rot_w, max_width=0.44, extrude=0.005)
    hg._text_mesh("Магазин_Двери_скидки2", "-30%", 0.17, M["promo_yellow"], col,
                  (xp + 0.065, dm + 0.40, G + 0.92), rot_w, max_width=0.46, extrude=0.005)
    # лампы над входом (две светящиеся плашки)
    hg._make_obj("Магазин_Лампы_входа", [
        (xp - 0.30, xp - 0.06, -16.45, -15.75, pt - 0.66, pt - 0.56),
        (xp - 0.30, xp - 0.06, -14.25, -13.55, pt - 0.66, pt - 0.56),
    ], M["shop_lamp"], col)
    # надпись на «шапке» тамбура
    hg._text_mesh("Магазин_Надпись_у_дома", "МАГАЗИН У ДОМА", 0.15, M["promo_white"], col,
                  (xp - 0.045, -15.0, pt - 0.27), rot_w, max_width=2.45, extrude=0.008, spacing=1.1)

    # две большие витрины по сторонам входа
    _shop_window(col, M, x0 - 0.06, -21.40, -17.20, G + 0.62, G + 2.98, "юг")
    _shop_window(col, M, x0 - 0.06, -12.80, -8.60, G + 0.62, G + 2.98, "север")

    # тележки (3 шт.) у входа
    import props_first
    carts = []
    for k in range(3):
        cy = -12.55 - k * 0.42
        carts += [
            (53.75, 54.30, cy - 0.17, cy + 0.17, G + 0.52, G + 0.88),
            (53.78, 53.85, cy - 0.15, cy + 0.15, G + 0.12, G + 0.52),
            (54.20, 54.28, cy - 0.15, cy + 0.15, G + 0.12, G + 0.52),
            (53.64, 53.77, cy - 0.18, cy + 0.18, G + 0.86, G + 0.97),
        ]
    hg._make_obj("Магазин_Тележки", carts, M["chrome"], col)
    hg._make_obj("Магазин_Тележки_корзины", [
        (53.77, 54.28, -12.70, -12.38, G + 0.56, G + 0.82),
        (53.77, 54.28, -13.12, -12.80, G + 0.56, G + 0.82),
        (53.77, 54.28, -13.54, -13.22, G + 0.56, G + 0.82),
    ], M["shop_frame"], col)

    # ящик «ЛЁД» у входа (с юга)
    icx0, icx1, icy0, icy1 = 54.70, 55.60, -17.05, -16.35
    hg._make_obj("Магазин_Лёд", [(icx0, icx1, icy0, icy1, G + 0.12, G + 1.02)], M["shop_frame"], col)
    hg._make_obj("Магазин_Лёд_крышка", [(icx0 - 0.03, icx1 + 0.03, icy0 - 0.03, icy1 + 0.03, G + 1.02, G + 1.08)], M["shop_facade_green"], col)
    hg._text_mesh("Магазин_Лёд_надпись", "ЛЁД", 0.25, M["promo_red"], col,
                  (icx0 - 0.008, (icy0 + icy1) / 2, G + 0.62), rot_w, max_width=0.66, extrude=0.006)

    # штендер «АКЦИЯ» у входа
    sx = 52.75
    hg._make_obj("Магазин_Штендер", [
        (sx, sx + 0.05, -17.55, -16.85, G, G + 1.02),
        (sx - 0.06, sx + 0.11, -17.58, -16.82, G + 1.02, G + 1.52),
    ], M["shop_frame"], col)
    hg._make_obj("Магазин_Штендер_плакат", [(sx - 0.075, sx - 0.06, -17.53, -16.87, G + 1.08, G + 1.46)], M["promo_yellow"], col)
    hg._text_mesh("Магазин_Штендер_акция", "АКЦИЯ", 0.13, M["sign_white"], col,
                  (sx - 0.08, -17.20, G + 1.27), rot_w, max_width=0.60, extrude=0.005)

    # урны у входа
    props_first._cones_obj("Магазин_Урны", [
        ((52.85, -13.55, G + 0.08), (52.85, -13.55, G + 0.62), 0.15, 0.17, 10),
        ((52.85, -16.55, G + 0.08), (52.85, -16.55, G + 0.62), 0.15, 0.17, 10),
    ], M["rust"], col)

    # разметка парковки перед магазином (6 мест, вдоль оси X)
    lines = []
    for ly in (-22.2, -19.6, -17.0, -14.4, -11.8, -9.2):
        lines.append((49.0, 54.6, ly - 0.05, ly + 0.05, G + 0.025, G + 0.034))
    lines += [(49.0, 49.1, -22.2, -9.2, G + 0.025, G + 0.034),
              (54.5, 54.6, -22.2, -9.2, G + 0.025, G + 0.034)]
    hg._make_obj("Магазин_Разметка_парковки", lines, M["paint_line"], col)

    # труба ливнёвки на юго-западном углу
    hg._make_obj("Магазин_Труба", [(x0 - 0.14, x0 + 0.02, y0 - 0.14, y0, G, top + 0.15)], M["rust"], col)
    # граффити на южной стене (смотрит на юг, +Y? нет: южная стена y=y0, наружу −Y)
    pf = props_first._mats()
    hg._text_mesh("Магазин_Граффити", "ЦОЙ ЖИВ", 0.42, pf["graf_red"], col,
                  (62.5, y0 - 0.012, G + 1.55), (R(90), 0.0, 0.0), max_width=2.6, extrude=0.004)
    # пара мусорных пакетов/коробок у южной стены
    import props_floors
    hg._make_obj("Магазин_Пакеты", props_floors._bag_cluster(58.2, y0 - 0.55, G + 0.025), M["bag"], col)
    hg._make_obj("Магазин_Коробки", props_floors._boxes_cluster(59.6, 60.5, y0 - 0.85, y0 - 0.15, G + 0.025, 2), M["carton"], col)


# ============================ ЛАРЁК «ПИВО» ============================
def _kiosk(col, M):
    x0, x1, y0, y1 = -21.6, -19.0, -15.6, -13.3
    top = G + 2.45
    hg._make_obj("Ларёк_Корпус", [(x0, x1, y0, y1, G, top)], M["kiosk_wall"], col)
    hg._make_obj("Ларёк_Крыша", [(x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.38, top, top + 0.12)], M["rust"], col)
    hg._make_obj("Ларёк_Ставня", [(x0 + 0.32, x0 + 1.86, y1, y1 + 0.05, G + 0.95, G + 1.85)], M["shutter"], col)
    hg._make_obj("Ларёк_Подоконник", [(x0 + 0.22, x0 + 1.96, y1, y1 + 0.22, G + 0.88, G + 0.95)], M["rust"], col)
    hg._make_obj("Ларёк_Дверь", [(x1, x1 + 0.04, -15.15, -14.25, G, G + 2.05)], M["shop_door"], col)
    hg._make_obj("Ларёк_Вывеска_щит", [(x0 - 0.05, x1 + 0.05, y1, y1 + 0.10, top - 0.62, top - 0.10)], M["sign_board_green"], col)
    hg._text_mesh("Ларёк_Надпись_пиво", "ПИВО", 0.34, M["kiosk_glow"], col,
                  ((x0 + x1) / 2.0, y1 + 0.105, top - 0.36), (R(90), 0.0, R(180)), max_width=1.45, extrude=0.02, spacing=1.1)
    hg._text_mesh("Ларёк_Надпись_сигареты", "СИГАРЕТЫ • 24 ЧАСА", 0.11, M["graffiti_white"], col,
                  ((x0 + x1) / 2.0, y1 + 0.056, G + 1.40), (R(90), 0.0, R(180)), max_width=1.40, extrude=0.004)
    hg._make_obj("Ларёк_Ступень", [(x0 + 0.1, x1 - 0.1, y1 + 0.05, y1 + 0.45, G, G + 0.12)], hg._mats()["stair"], col)


# ============================ ГАРАЖИ ============================
def _garages(col, M):
    """Гаражный кооператив вдоль юго-западного забора: 7 гаражей в ряд, ворота лицом во двор (+Y, север).
    Координаты: x -39.0..-16.6, y -24.8..-19.0 (вплотную к внутренней стороне южного забора)."""
    import props_first
    n, gw = 7, 3.2
    gx_start, gy0, gy1 = -39.0, -24.8, -19.0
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
    """Мусорка у южного выезда: x 21.2..30.0, y -24.7..-19.7; ограда с трёх сторон (юг/запад/восток),
    открыта на север во двор."""
    import props_floors
    x0, x1, y0, y1 = 21.2, 30.0, -24.7, -19.7
    hg._make_obj("Район_Мусорка_плита", [(x0, x1, y0, y1, G, G + 0.04)], M["sidewalk"], col)
    hg._make_obj("Район_Мусорка_ограда", [
        (x0, x0 + 0.14, y0, y1, G + 0.04, G + 1.50),
        (x1 - 0.14, x1, y0, y1, G + 0.04, G + 1.50),
        (x0, x1, y0, y0 + 0.14, G + 0.04, G + 1.50),
    ], M["fence_concrete"], col)
    # контейнеры (открытая сторона на север, +Y)
    bodies, lids = [], []
    for xc in (22.5, 24.0, 25.5, 28.4):
        yc = -22.65
        bodies.append((xc - 0.52, xc + 0.52, yc - 0.48, yc + 0.48, G + 0.04, G + 0.62))
        lids.append((xc - 0.54, xc + 0.54, yc - 0.50, yc + 0.50, G + 0.62, G + 0.69))
        lids.append((xc - 0.10, xc + 0.10, yc + 0.48, yc + 0.56, G + 0.50, G + 0.60))
    hg._make_obj("Район_Мусорка_контейнеры", bodies, M["dumpster"], col)
    hg._make_obj("Район_Мусорка_крышки", lids, M["dumpster_lid"], col)
    # пакеты и коробки рядом (не перекрывают подход с севера)
    hg._make_obj("Район_Мусорка_пакеты_1", props_floors._bag_cluster(26.9, -19.2, G + 0.025), M["bag"], col)
    hg._make_obj("Район_Мусорка_пакеты_2", props_floors._bag_cluster(22.0, -20.4, G + 0.025), M["bag"], col)
    hg._make_obj("Район_Мусорка_пакеты_3", props_floors._bag_cluster(29.2, -23.6, G + 0.04), M["bag"], col)
    hg._make_obj("Район_Мусорка_коробки", props_floors._boxes_cluster(27.6, 28.5, -20.7, -20.0, G + 0.025, 2), M["carton"], col)


# ============================ ДЕТСКАЯ ПЛОЩАДКА ============================
def _bench_parts(x0, x1, y_seat, back=True, h_seat=0.42, broken=False):
    """Скамейка: возвращает (wood_boxes, metal_boxes). Спинка — со стороны +Y (сидят лицом к −Y)."""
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
    """Детская площадка в глубине двора: x ~2.4..13.8, y ~-19.6..-12.6.
    Песочница с грибком, качели, покрышки, сломанная и целая лавочки, сломанный фонарь."""
    import props_first
    # песочница с грибком (ближе к дому, в центре зоны)
    sx0, sx1, sy0, sy1 = 4.2, 6.6, -15.1, -13.3
    hg._make_obj("Район_Песочница_борт", [
        (sx0, sx1, sy0, sy0 + 0.08, G, G + 0.20), (sx0, sx1, sy1 - 0.08, sy1, G, G + 0.20),
        (sx0, sx0 + 0.08, sy0, sy1, G, G + 0.20), (sx1 - 0.08, sx1, sy0, sy1, G, G + 0.20),
    ], M["wood_old"], col)
    hg._make_obj("Район_Песочница_песок", [(sx0 + 0.08, sx1 - 0.08, sy0 + 0.08, sy1 - 0.08, G, G + 0.12)], M["sand"], col)
    pcx, pcy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    props_first._cones_obj("Район_Грибок_столбик", [((pcx, pcy, G), (pcx, pcy, G + 2.05), 0.06, 0.05, 8)], M["wood_old"], col)
    props_first._cones_obj("Район_Грибок_шляпка", [
        ((pcx, pcy, G + 1.72), (pcx, pcy, G + 1.86), 0.30, 0.92, 10),
        ((pcx, pcy, G + 1.86), (pcx, pcy, G +2.26), 0.92, 0.10, 10),
    ], M["mushroom_red"], col)
    # ржавые качели (восточнее песочницы)
    yc, xa, xb, top = -15.6, 9.2, 12.0, G + 2.25
    posts = []
    for x in (xa, xb):
        for sy_ in (-0.55, 0.55):
            posts.append(((x, yc + sy_, G), (x, yc, top), 0.035, 0.03, 6))
    props_first._cones_obj("Район_Качели_опоры", posts, M["rust_paint"], col)
    hg._make_obj("Район_Качели_перекладина", [(xa - 0.25, xb + 0.25, yc - 0.035, yc + 0.035, top - 0.03, top + 0.03)], M["rust_paint"], col)
    chains, seats = [], []
    for scx in (xa + 0.65, xb - 0.65):
        seats.append((scx - 0.26, scx + 0.26, yc - 0.10, yc + 0.10, G + 0.52, G + 0.56))
        for dx in (-0.22, 0.22):
            chains.append(((scx + dx, yc, G + 0.56), (scx + dx, yc, top), 0.013, 0.013, 4))
    props_first._cones_obj("Район_Качели_цепи", chains, M["rust"], col)
    hg._make_obj("Район_Качели_сиденья", seats, M["wood_old"], col)
    # крашеные покрышки
    props_first._cones_obj("Район_Покрышки", [
        ((2.6, -18.2, G), (2.6, -18.2, G + 0.24), 0.34, 0.34, 10),
        ((13.4, -13.2, G), (13.4, -13.2, G + 0.24), 0.34, 0.34, 10),
        ((4.0, -19.4, G), (4.0, -19.4, G + 0.24), 0.34, 0.34, 10),
    ], M["tire_paint"], col)
    # сломанная лавочка у песочницы (лицом на юг, к площадке)
    wood, metal = _bench_parts(6.9, 8.7, -12.95, back=True, broken=True)
    hg._make_obj("Район_Лавочка_детская_доски", wood, M["wood_old"], col)
    hg._make_obj("Район_Лавочка_детская_каркас", metal, M["rust"], col)
    # целая лавочка с западной стороны песочницы
    wood, metal = _bench_parts(2.4, 4.0, -16.0, back=True)
    hg._make_obj("Район_Лавочка_вторая_доски", wood, M["wood_old"], col)
    hg._make_obj("Район_Лавочка_вторая_каркас", metal, M["rust"], col)


# ============================ МАШИНЫ ============================
def _car(col, M, name, x0, yc, length, paint, wheels=True):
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
    import props_first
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
    # две машины у дома (параллельно фасаду), разобранная «на кирпичах» у гаражей, две на парковке магазина
    _car(col, M, "Район_Машина_бордовая", -15.8, -11.75, 4.15, M["car_red"])
    _car(col, M, "Район_Машина_синяя", 15.6, -11.85, 4.70, M["car_blue"])
    _car(col, M, "Район_Машина_зелёная", -28.2, -17.4, 4.15, M["car_green"], wheels=False)
    _car(col, M, "Район_Машина_серая", 49.9, -20.9, 4.15, M["car_silver"])
    _car(col, M, "Район_Машина_чёрная", 49.8, -10.3, 4.30, M["car_dark"])


# ============================ ЗАБОРЫ И ВОРОТА ============================
def _fences(col, M):
    """Профлист по периметру двора (дом 90×20: запад x=-47, восток x=49, юг y=-25.3):
    юг с въездным проёмом 30.0..33.8, восток с калиткой к магазину (y -17.6..-14.4)."""
    import props_first
    a, b, posts = [], [], []
    step = 3.15

    def run_x(x0, x1, y0, y1, nseg):
        seg = (x1 - x0) / nseg
        for k in range(nseg):
            xa = x0 + k * seg + 0.02
            xb = x0 + (k + 1) * seg - 0.02
            (a if k % 2 == 0 else b).append((xa, xb, y0, y1, G, G + 2.05))
        for k in range(nseg + 1):
            px = x0 + k * seg
            posts.append((max(x0 - 0.05, px - 0.06), min(x1 + 0.05, px + 0.06), y0 - 0.05, y1 + 0.05, G, G + 2.16))

    def run_y(y0, y1, x0, x1, nseg):
        seg = (y1 - y0) / nseg
        for k in range(nseg):
            ya = y0 + k * seg + 0.02
            yb = y0 + (k + 1) * seg - 0.02
            (a if k % 2 == 0 else b).append((x0, x1, ya, yb, G, G + 2.05))
        for k in range(nseg + 1):
            py = y0 + k * seg
            posts.append((x0 - 0.05, x1 + 0.05, max(y0 - 0.05, py - 0.06), min(y1 + 0.05, py + 0.06), G, G + 2.16))

    # южный забор (y ~ -25.3): до въезда и после
    run_x(-47.0, 30.0, -25.34, -25.28, 24)
    run_x(33.8, 49.0, -25.34, -25.28, 5)
    # западный забор
    run_y(-25.34, -10.0, -47.07, -47.0, 5)
    # восточный забор с калиткой к магазину (проём y -17.6..-14.4)
    run_y(-25.28, -17.6, 49.0, 49.07, 3)
    run_y(-14.4, -10.0, 49.0, 49.07, 2)
    hg._make_obj("Район_Забор_профлист_а", a, M["fence_metal"], col)
    hg._make_obj("Район_Забор_профлист_б", b, M["fence_metal2"], col)
    hg._make_obj("Район_Забор_столбы", posts, M["post_concrete"], col)
    # столбы калитки (повыше) и распахнутые наружу створки (к востоку, к магазину)
    hg._make_obj("Район_Калитка_столбы", [
        (48.94, 49.15, -17.72, -17.50, G, G + 2.45),
        (48.94, 49.15, -14.50, -14.28, G, G + 2.45),
    ], M["post_concrete"], col)
    hg._make_obj("Район_Калитка_створки", [
        (49.15, 50.55, -17.63, -17.56, G + 0.12, G + 1.98),
        (49.15, 50.55, -14.44, -14.37, G + 0.12, G + 1.98),
    ], M["fence_metal2"], col)
    # граффити на внутренней стороне восточного забора (смотрит на запад, −X)
    pf = props_first._mats()
    hg._text_mesh("Район_Граффити_забор", "ЦОЙ ЖИВ", 0.42, pf["graf_red"], col,
                  (48.985, -21.0, G + 1.35), (R(90), 0.0, R(-90)), max_width=2.5, extrude=0.004)


def _poles_wires(col, M):
    import props_first
    # линия ЛЭП вдоль южного забора (между забором и тротуаром, на бетонных опорах)
    py = -29.0
    px = [-36.0, -14.0, 8.0, 32.0, 54.0, 76.0]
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
    # провода от столба к дому и к крыше магазина
    hg._wire_parts(verts, faces, (8.0, py, zw), (10.5, -hg.HY - 0.14, 8.2), 0.85, r=0.022, segs=18, sides=5)
    hg._wire_parts(verts, faces, (54.0, py, zw), (57.5, -16.0, G + 4.45), 0.75, r=0.020, segs=16, sides=5)
    # провода от уличных фонарей: к дому (фонари двора) и к магазину (новый фонарь калитки)
    drops = {0: (-5.2, -hg.HY - 0.14, 8.4), 1: (22.6, -hg.HY - 0.14, 8.2), 2: (-25.8, -hg.HY - 0.14, 8.3)}
    for idx, p in drops.items():
        lx, ly = hg.LAMP_POS[idx]
        hg._wire_parts(verts, faces, (lx, ly, 5.12), p, 0.82, r=0.022, segs=18, sides=5)
    for idx in range(min(3, len(hg.LAMP_POS) - 1)):
        pa, pb = hg.LAMP_POS[idx], hg.LAMP_POS[idx + 1]
        hg._wire_parts(verts, faces, (pa[0], pa[1], 5.08), (pb[0], pb[1], 5.08), 1.3, r=0.026, segs=24)
    if len(hg.LAMP_POS) > 3:
        lx, ly = hg.LAMP_POS[3]
        hg._wire_parts(verts, faces, (lx, ly, 5.12), (56.0, ly - 1.5, G + 4.35), 0.55, r=0.022, segs=14, sides=5)
    mesh = bpy.data.meshes.new("Район_Провода")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Район_Провода", mesh)
    col.objects.link(obj)
    obj.data.materials.append(hg._mats()["wire"])


def _broken_lamp(col, M):
    """Сломанный фонарь у детской площадки: столб без плафона."""
    lx, ly, top = 13.8, -17.2, G + 5.2
    hg._make_obj("Район_Сломанный_фонарь", [
        (lx - 0.20, lx + 0.20, ly - 0.20, ly + 0.20, G, G + 0.12),
        (lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, G + 0.12, top),
        (lx - 0.05, lx + 0.05, ly, ly + 1.25, top - 0.12, top),
    ], hg._mats()["street_metal"], col)


# ============================ ЛАВОЧКИ И УРНЫ У ПОДЪЕЗДОВ ============================
def _benches(col, M):
    import props_first
    wood, metal = [], []
    for (x0, x1, y) in ((-46.3, -44.6, -12.45), (44.7, 46.4, -12.45)):
        w, m_ = _bench_parts(x0, x1, y, back=True)
        wood += w
        metal += m_
    hg._make_obj("Район_Лавочки_доски", wood, M["wood_old"], col)
    hg._make_obj("Район_Лавочки_каркас", metal, M["rust"], col)
    urns = []
    for (ux, uy) in ((-46.65, -12.35), (46.75, -12.35)):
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
        for (fc, fx_, fy_, c, zc) in lst:
            if fc == "W":
                boxes.append((fx_ - 0.06, fx_, c - 0.44, c + 0.44, zc - 0.62, zc + 0.62))
            elif fc == "E":
                boxes.append((fx_, fx_ + 0.06, c - 0.44, c + 0.44, zc - 0.62, zc + 0.62))
            elif fc == "N":
                boxes.append((c - 0.44, c + 0.44, fy_, fy_ + 0.06, zc - 0.62, zc + 0.62))
            else:
                boxes.append((c - 0.44, c + 0.44, fy_ - 0.06, fy_, zc - 0.62, zc + 0.62))
        if boxes:
            hg._make_obj(name + "_окна_" + suffix, boxes, M[key], col)


def _panelki(col, M):
    # восточная 5-этажка — за магазином, дальше к востоку
    _panelka(col, M, "Район_Панелька_восток", 86.0, 97.0, -33.0, -2.0, 5, "W", 201, 0.18)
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
