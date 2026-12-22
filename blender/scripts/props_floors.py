# -*- coding: utf-8 -*-
"""
Детали для каждого этажа (добавляются в коллекцию «Этаж_n» из house_gen.build_floor):
  * крупный номер этажа + слово «ЭТАЖ» на стене лестничной клетки (обе клетки, цвет греха этажа);
  * лифты в обоих торцах на каждом этаже: портал, створки, панель вызова, табло, электрощиток;
    на 7-м этаже створки разъехались (тёмная кабина с красным отсветом — точка прибытия), на 6-м на панели
    завандалено красное «66», на 2–5 кнопка погашена;
  * вандализм 6-го этажа: чёрно-красное «666» на стене коридора у квартиры ГГ и приписанное «66» к цифре «6»
    на стенах обеих лестничных клеток (вместе читается «666»);
  * металлические таблички с номерами квартир у каждой двери (101..120, 201..220, …; у двери ГГ на 6-м — «77»);
  * коврик у двери квартиры ГГ на 6-м этаже;
  * мусоропровод в каждом торце лестничной клетки (ствол от пола до потолка, люк с рычагом, надпись, мокрое пятно);
  * чугунные радиаторы под торцевыми окнами лестничных клеток + стояки отопления;
  * батареи-«початки» на подоконниках лестничных клеток (зелёные и коричневые бутылки, банка);
  * хлам на площадках верхних этажей: картонные коробки и мусорные пакеты.
"""
import math
import bpy
import house_gen as hg

R = math.radians


def _floors_mats():
    return {
        "plate": hg._mat("Табличка_квартиры", (0.58, 0.56, 0.50), 0.55, metallic=0.25,
                         grime=(0.22, 0.20, 0.17), gscale=1.8, gpos=(0.38, 0.62)),
        "digits": hg._mat("Номер_цифры_тёмные", (0.03, 0.03, 0.035), 0.8),
        "carton": hg._mat("Подъезд_картон", (0.27, 0.20, 0.13), 0.9,
                          grime=(0.11, 0.085, 0.055), gscale=1.3, gpos=(0.40, 0.64)),
        "bag": hg._mat("Подъезд_мусорный_пакет", (0.018, 0.02, 0.024), 0.42),
        # --- мусоропровод ---
        "chute_pipe": hg._mat("Мусоропровод_ствол", (0.20, 0.22, 0.21), 0.70, metallic=0.25,
                              grime=(0.075, 0.075, 0.065), gscale=1.3, gpos=(0.40, 0.64)),
        "chute_hatch": hg._mat("Мусоропровод_люк", (0.17, 0.18, 0.175), 0.55, metallic=0.45,
                               grime=(0.10, 0.06, 0.04), gscale=2.0, gpos=(0.40, 0.62)),
        "chute_dark": hg._mat("Мусоропровод_тёмный_металл", (0.03, 0.03, 0.032), 0.6, metallic=0.4),
        "chute_sign": hg._mat("Надпись_мусоропровод", (0.045, 0.04, 0.038), 0.85,
                              grime=(0.03, 0.025, 0.022), gscale=1.4, gpos=(0.38, 0.64)),
        "chute_stain": hg._mat("Пятно_помойки", (0.05, 0.038, 0.028), 0.32,
                               grime=(0.022, 0.018, 0.014), gscale=2.4, gpos=(0.40, 0.68)),
        # --- отопление ---
        "radiator": hg._mat("Радиатор_чугун", (0.40, 0.42, 0.38), 0.78, metallic=0.1,
                            grime=(0.14, 0.12, 0.09), gscale=2.2, gpos=(0.40, 0.66)),
        "rad_pipe": hg._mat("Труба_отопления", (0.22, 0.20, 0.17), 0.6, metallic=0.35,
                            grime=(0.08, 0.06, 0.045), gscale=1.6, gpos=(0.40, 0.64)),
        "can": hg._mat("Банка_алюминий", (0.42, 0.43, 0.45), 0.35, metallic=0.75,
                       grime=(0.14, 0.11, 0.08), gscale=3.0, gpos=(0.42, 0.66)),
        "bottle_brown": hg._mat("Бутылка_коричневое_стекло", (0.06, 0.028, 0.012), 0.2, metallic=0.1),
        # --- лифт (кабина 7-го этажа, кнопка) ---
        "lift_void": hg._mat("Лифт_кабина_темнота", (0.006, 0.006, 0.008), 0.9),
        "lift_glow": hg._mat("Лифт_кабина_красный_отсвет", (0.3, 0.02, 0.015), 0.4,
                             emission=(1.0, 0.10, 0.07), emit_strength=1.6),
    }


# ---------------- номер этажа ----------------
# (ковры на стенах коридоров убраны — не зашли по стилю)
def _floor_number(col, n, z0, M, paint):
    """Большая цифра этажа и слово «ЭТАЖ» на стене лестничной клетки (северная половина, обе клетки)."""
    R90 = math.radians(90)
    SX = hg.IX - hg.STAIR_L
    for side in (+1, -1):
        x = SX + 0.004 if side > 0 else -SX - 0.004
        rot = (R90, 0.0, R90 if side > 0 else -R90)
        tag = "в" if side > 0 else "з"
        hg._text_mesh("Э%d_Номер_этажа_%s_цифра" % (n, tag), str(n), 0.82, paint, col,
                      (x, 1.95, z0 + 2.08), rot, max_width=0.60, extrude=0.003)
        hg._text_mesh("Э%d_Номер_этажа_%s_слово" % (n, tag), "ЭТАЖ", 0.21, paint, col,
                      (x, 1.95, z0 + 2.74), rot, max_width=0.74, extrude=0.003, spacing=1.2)


# ---------------- таблички квартир ----------------
def _apartment_plates(col, n, z0, M):
    """Металлические таблички с номерами квартир у каждой входной двери (по плану apartments.py)."""
    import apartments
    R90 = math.radians(90)
    plates = []
    zc = z0 + 1.56
    ph = 0.050
    hw = 0.095
    for ap in apartments.plan_floor(n):
        xa, xb = ap["entry"]
        num = ap["num"]
        px = xa - 0.17
        if ap["side"] == "N":
            y0, y1 = hg.CORR_Y1 - 0.014, hg.CORR_Y1
            plates.append((px - hw, px + hw, y0, y1, zc - ph, zc + ph))
            hg._text_mesh("Э%d_Номер_%d" % (n, num), str(num), 0.095, M["digits"], col,
                          (px, y0 - 0.0055, zc), (R90, 0.0, 0.0), max_width=0.165, extrude=0.0015)
        else:
            y0, y1 = -hg.CORR_Y1, -hg.CORR_Y1 + 0.014
            plates.append((px - hw, px + hw, y0, y1, zc - ph, zc + ph))
            hg._text_mesh("Э%d_Номер_%d" % (n, num), str(num), 0.095, M["digits"], col,
                          (px, y1 + 0.0055, zc), (R90, 0.0, math.radians(180)), max_width=0.165, extrude=0.0015)
    hg._make_obj("Э%d_Таблички_квартир" % n, plates, M["plate"], col)


# ---------------- мусоропровод ----------------
def _chute(col, n, z0, M):
    """Мусоропровод в юго-восточном/юго-западном углу торцевой стены лестничной клетки:
    ствол во всю высоту, люк с рычагом и петлями, надпись «МУСОРОПРОВОД», мокрое пятно на полу."""
    R90 = math.radians(90)
    yc = -4.72

    def X(side, d, wx):
        return wx - side * d

    def XR(side, wx, a, b):
        xa, xb = X(side, a, wx), X(side, b, wx)
        return (min(xa, xb), max(xa, xb))

    for side in (+1, -1):
        tag = "в" if side > 0 else "з"
        wx = side * hg.IX
        pipe = [(*XR(side, wx, 0.0, 0.32), yc - 0.16, yc + 0.16, z0, z0 + 3.0)]
        hg._make_obj("Э%d_Мусоропровод_ствол_%s" % (n, tag), pipe, M["chute_pipe"], col)
        hatch = [(*XR(side, wx, 0.32, 0.355), yc - 0.26, yc + 0.26, z0 + 0.94, z0 + 1.40)]
        hg._make_obj("Э%d_Мусоропровод_люк_%s" % (n, tag), hatch, M["chute_hatch"], col)
        details = [
            (*XR(side, wx, 0.355, 0.385), yc - 0.19, yc + 0.19, z0 + 1.27, z0 + 1.32),   # рычаг
            (*XR(side, wx, 0.355, 0.385), yc - 0.025, yc + 0.025, z0 + 1.03, z0 + 1.29),   # ножка рычага
            (*XR(side, wx, 0.355, 0.378), yc - 0.25, yc - 0.21, z0 + 0.98, z0 + 1.36),   # петля
            (*XR(side, wx, 0.355, 0.378), yc + 0.21, yc + 0.25, z0 + 0.98, z0 + 1.36),   # петля
            # тёмная рамка-обрамление люка на стволе
            (*XR(side, wx, 0.32, 0.372), yc - 0.31, yc + 0.31, z0 + 1.40, z0 + 1.44),
            (*XR(side, wx, 0.32, 0.372), yc - 0.31, yc + 0.31, z0 + 0.90, z0 + 0.94),
            (*XR(side, wx, 0.32, 0.372), yc - 0.31, yc - 0.26, z0 + 0.94, z0 + 1.40),
            (*XR(side, wx, 0.32, 0.372), yc + 0.26, yc + 0.31, z0 + 0.94, z0 + 1.40),
        ]
        hg._make_obj("Э%d_Мусоропровод_детали_%s" % (n, tag), details, M["chute_dark"], col)
        tx = wx - side * 0.008
        rot = (R90, 0.0, R90 if side < 0 else -R90)
        hg._text_mesh("Э%d_Надпись_мусоропровод_%s" % (n, tag), "МУСОРОПРОВОД", 0.085, M["chute_sign"], col,
                      (tx, -4.06, z0 + 1.62), rot, max_width=0.86, extrude=0.002)
        stain = [(*XR(side, wx, 0.0, 0.95), yc - 0.46, yc + 0.48, z0 + 0.001, z0 + 0.004)]
        hg._make_obj("Э%d_Пятно_мусоропровод_%s" % (n, tag), stain, M["chute_stain"], col)


# ---------------- радиаторы и подоконники ----------------
def _radiators(col, n, z0, M):
    """Чугунные радиаторы под двумя торцевыми окнами лестничной клетки + стояки отопления."""
    n_sec, sec_w, gap = 8, 0.080, 0.024
    total = n_sec * sec_w + (n_sec - 1) * gap
    for side in (+1, -1):
        tag = "в" if side > 0 else "з"
        wx = side * hg.IX

        def XR(a, b):
            xa, xb = wx - side * a, wx - side * b
            return (min(xa, xb), max(xa, xb))

        for wi, wy in enumerate((-2.75, 2.75)):
            y0 = wy - total / 2.0
            secs = []
            for k in range(n_sec):
                ya = y0 + k * (sec_w + gap)
                secs.append((*XR(0.0, 0.135), ya, ya + sec_w, z0 + 0.16, z0 + 0.66))
            # коллекторы (верхний и нижний) и подводки-стояки
            secs.append((*XR(0.0, 0.105), y0 - 0.03, y0 + total + 0.03, z0 + 0.20, z0 + 0.25))
            secs.append((*XR(0.0, 0.105), y0 - 0.03, y0 + total + 0.03, z0 + 0.57, z0 + 0.62))
            hg._make_obj("Э%d_Радиатор_%s_%d" % (n, tag, wi), secs, M["radiator"], col)
            risers = [
                (*XR(0.0, 0.075), y0 - 0.075, y0 - 0.030, z0, z0 + 3.0),
                (*XR(0.0, 0.075), y0 + total + 0.030, y0 + total + 0.075, z0, z0 + 3.0),
            ]
            hg._make_obj("Э%d_Стояки_%s_%d" % (n, tag, wi), risers, M["rad_pipe"], col)


def _sill_bottles(col, n, z0, M):
    """Бутылки и банка на подоконниках торцевых окон лестничной клетки (силуэты на фоне окон).
    Подоконник — верх стены под окном, z = z0 + 0.80; бутылки стоят в проёме у внутренней кромки стены."""
    import props_first
    PM = props_first._mats()
    PM["bottle_brown"] = M["bottle_brown"]
    PM["can"] = M["can"]
    bz = z0 + 0.80
    var = (n * 2 + (0 if n % 2 else 1)) % 3

    def bottle(bx, by, h=0.30, r=0.040):
        return [((bx, by, bz), (bx, by, bz + h * 0.63), r, r, 8),
                ((bx, by, bz + h * 0.63), (bx, by, bz + h * 0.83), r, r * 0.40, 8),
                ((bx, by, bz + h * 0.83), (bx, by, bz + h), r * 0.40, r * 0.40, 8)]

    for side in (+1, -1):
        tag = "в" if side > 0 else "з"
        bx = side * (hg.IX + 0.22)
        green = bottle(bx, -2.45 + 0.07 * var)
        green += bottle(bx - side * 0.04, -3.05 + 0.05 * ((var + 1) % 3), h=0.27, r=0.036)
        props_first._cones_obj("Э%d_Бутылки_зелёные_%s" % (n, tag), green, PM["bottle_green"], col)
        brown = bottle(bx + side * 0.03, 3.05 - 0.08 * var)
        props_first._cones_obj("Э%d_Бутылки_коричневые_%s" % (n, tag), brown, PM["bottle_brown"], col)
        if var != 2:
            cx = bx - side * 0.02
            cy = 2.35 + 0.10 * var
            can = [((cx, cy, bz), (cx, cy, bz + 0.122), 0.033, 0.033, 10)]
            props_first._cones_obj("Э%d_Банка_%s" % (n, tag), can, PM["can"], col)


# ---------------- хлам на площадках ----------------
def _boxes_cluster(x0, x1, y0, y1, z0, n_boxes=2):
    out = []
    h = 0.30
    for k in range(n_boxes):
        inset = 0.03 * k
        out.append((x0 + inset, x1 - inset * 0.5, y0 + inset, y1 - inset, z0 + k * h, z0 + (k + 1) * h))
    return out


def _bag_cluster(cx, cy, z0):
    return [
        (cx - 0.22, cx + 0.22, cy - 0.24, cy + 0.22, z0, z0 + 0.48),
        (cx - 0.25, cx - 0.12, cy - 0.18, cy + 0.06, z0, z0 + 0.36),
        (cx - 0.12, cx + 0.14, cy - 0.27, cy - 0.16, z0, z0 + 0.38),
        (cx - 0.14, cx + 0.12, cy - 0.20, cy + 0.02, z0 + 0.48, z0 + 0.60),
        (cx - 0.05, cx + 0.05, cy - 0.13, cy - 0.03, z0 + 0.60, z0 + 0.72),
    ]


def _landing_clutter(col, n, z0, M):
    """Хлам на площадках верхних этажей (этажи 2..7): коробки и мусорные пакеты у стен, вне прохода."""
    if n < 2:
        return
    variant = (n - 2) % 3
    # хлам у стен лестничных клеток (западная x -44.49..-39.39, восточная x 39.39..44.49, в стороне от лестницы и лифта)
    west_boxes = _boxes_cluster(-43.75, -43.15, 5.9, 6.5, z0, 2)
    west_bag = _bag_cluster(-42.7, 8.3, z0)
    east_boxes = _boxes_cluster(43.15, 43.75, 5.9, 6.5, z0, 2)
    east_bag = _bag_cluster(42.7, 8.3, z0)
    if variant == 0:
        hg._make_obj("Э%d_Хлам_запад" % n, west_boxes, M["carton"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, east_bag, M["bag"], col)
    elif variant == 1:
        hg._make_obj("Э%d_Хлам_запад" % n, west_bag, M["bag"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, east_boxes, M["carton"], col)
    else:
        b1 = _boxes_cluster(-43.75, -43.15, 5.9, 6.5, z0, 1)
        b2 = _boxes_cluster(43.15, 43.75, 5.9, 6.5, z0, 2)
        hg._make_obj("Э%d_Хлам_запад" % n, west_bag, M["bag"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, b2, M["carton"], col)
        hg._make_obj("Э%d_Хлам_запад_коробка" % n, b1, M["carton"], col)


# ---------------- лифты на каждом этаже ----------------
def _elevators(col, n, z0, M, PM):
    """Лифт в обоих торцах (лестничная клетка): портал с «карманами» под раздвижные створки, ниша кабины за
    проёмом в стене (на 7-м этаже — тёмная, с красным отсветом по контуру), панель вызова, табло, электрощиток.
    Раздвижные двери — динамические: рисуются и анимируются в Godot по кнопкам этажей."""
    R90 = math.radians(90)
    SX = hg.IX - hg.STAIR_L
    yc = -3.65
    for side in (+1, -1):
        wx = SX if side > 0 else -SX
        tag = "в" if side > 0 else "з"

        def X(d):
            return wx + side * d

        def XR(a, b):
            xa, xb = X(a), X(b)
            return (min(xa, xb), max(xa, xb))

        def Z(v):
            return z0 + v

        # портал: стойки-карманы (куда уезжают створки) и верхняя перекладина
        portal = [
            (*XR(0.0, 0.055), yc - 1.34, yc - 1.17, Z(0.0), Z(2.30)),
            (*XR(0.0, 0.055), yc + 1.17, yc + 1.34, Z(0.0), Z(2.30)),
            (*XR(0.0, 0.055), yc - 1.34, yc + 1.34, Z(2.15), Z(2.32)),
        ]
        hg._make_obj("Э%d_Лифт_портал_%s" % (n, tag), portal, PM["lift_metal"], col)
        # ниша кабины (проём в стене лестничной клетки уже вырезан в house_gen.build_floor)
        if n == 7:
            # 7-й этаж: тёмная кабина с красным отсветом по контуру (точка прибытия)
            hg._make_obj("Э%d_Лифт_ниша_%s" % (n, tag), [
                (*XR(-0.38, -0.34), yc - 0.66, yc + 0.66, Z(0.0), Z(2.15)),
            ], M["lift_void"], col)
            vx0, vx1 = XR(-0.345, -0.325)
            hg._make_obj("Э%d_Лифт_кабина_свет_%s" % (n, tag), [
                (vx0, vx1, yc - 0.42, yc - 0.37, Z(0.03), Z(2.07)),
                (vx0, vx1, yc + 0.37, yc + 0.42, Z(0.03), Z(2.07)),
                (vx0, vx1, yc - 0.42, yc + 0.42, Z(1.96), Z(2.07)),
                (vx0, vx1, yc - 0.42, yc + 0.42, Z(0.0), Z(0.08)),
            ], M["lift_glow"], col)
            hg._make_obj("Э%d_Лифт_ниша_пол_%s" % (n, tag), [
                (*XR(-0.36, 0.0), yc - 0.63, yc + 0.63, Z(0.0), Z(0.02)),
                (*XR(-0.38, 0.0), yc - 0.63, yc + 0.63, Z(2.12), Z(2.15)),
            ], M["lift_void"], col)
            # пульт с кнопками этажей (чтобы можно было уехать и с 7-го)
            hg._make_obj("Э%d_Лифт_ниша_пульт_%s" % (n, tag), [
                (*XR(-0.345, -0.325), yc + 0.22, yc + 0.56, Z(1.05), Z(1.55)),
            ], PM["lift_panel"], col)
            btns = []
            for k in range(7):
                by = yc + 0.26 + (k % 2) * 0.15
                bz = Z(1.11 + (k // 2) * 0.115)
                btns.append((*XR(-0.325, -0.318), by, by + 0.10, bz, bz + 0.07))
            hg._make_obj("Э%d_Лифт_ниша_кнопки_%s" % (n, tag), btns, PM["lamp_red"], col)
        else:
            # стенки ниши: металл, зеркало, поручень, лампа, пульт с 7 кнопками этажей
            hg._make_obj("Э%d_Лифт_ниша_стенки_%s" % (n, tag), [
                (*XR(-0.38, -0.36), yc - 0.66, yc + 0.66, Z(0.0), Z(2.15)),
                (*XR(-0.36, 0.0), yc - 0.66, yc - 0.63, Z(0.0), Z(2.15)),
                (*XR(-0.36, 0.0), yc + 0.63, yc + 0.66, Z(0.0), Z(2.15)),
                (*XR(-0.38, 0.0), yc - 0.63, yc + 0.63, Z(2.13), Z(2.15)),
            ], PM["lift_metal"], col)
            hg._make_obj("Э%d_Лифт_ниша_пол_%s" % (n, tag), [
                (*XR(-0.36, 0.0), yc - 0.63, yc + 0.63, Z(0.0), Z(0.022)),
            ], PM["lift_panel"], col)
            hg._make_obj("Э%d_Лифт_ниша_зеркало_%s" % (n, tag), [
                (*XR(-0.362, -0.352), yc - 0.42, yc + 0.14, Z(0.82), Z(1.92)),
            ], PM["mail_plate"], col)
            hg._make_obj("Э%d_Лифт_ниша_поручень_%s" % (n, tag), [
                (*XR(-0.355, -0.285), yc - 0.50, yc + 0.50, Z(0.98), Z(1.03)),
            ], PM["lift_door"], col)
            hg._make_obj("Э%d_Лифт_ниша_лампа_%s" % (n, tag), [
                (*XR(-0.28, -0.10), yc - 0.26, yc + 0.26, Z(2.10), Z(2.13)),
            ], hg._mats()["lamp"], col)
            hg._make_obj("Э%d_Лифт_ниша_пульт_%s" % (n, tag), [
                (*XR(-0.36, -0.335), yc + 0.22, yc + 0.56, Z(1.05), Z(1.55)),
            ], PM["lift_panel"], col)
            btns = []
            for k in range(7):
                by = yc + 0.26 + (k % 2) * 0.15
                bz = Z(1.11 + (k // 2) * 0.115)
                btns.append((*XR(-0.335, -0.325), by, by + 0.10, bz, bz + 0.07))
            hg._make_obj("Э%d_Лифт_ниша_кнопки_%s" % (n, tag), btns, PM["lamp_red"], col)
        # панель вызова и табло (снаружи, справа от портала)
        xp0, xp1 = XR(0.0, 0.030)
        xb0, xb1 = XR(0.030, 0.042)
        panel = [
            (xp0, xp1, -2.29, -2.13, Z(1.10), Z(1.52)),
            (xp0, xp1, yc - 0.28, yc + 0.28, Z(2.38), Z(2.56)),
        ]
        hg._make_obj("Э%d_Лифт_панель_%s" % (n, tag), panel, PM["lift_panel"], col)
        btn_mat = PM["lamp_red"] if n in (1, 7) else PM["mail_dark"]
        hg._make_obj("Э%d_Лифт_кнопка_%s" % (n, tag),
                     [(xb0, xb1, -2.235, -2.185, Z(1.40), Z(1.44))], btn_mat, col)
        xs0, xs1 = XR(0.030, 0.037)
        hg._make_obj("Э%d_Лифт_табло_%s" % (n, tag),
                     [(xs0, xs1, yc - 0.22, yc + 0.22, Z(2.42), Z(2.52))], PM["mail_dark"], col)
        if n == hg.GG_FLOOR:
            # завандаленная кнопка лифта его этажа: красное «66» на панели
            rot_front = (R90, 0.0, R90 if side > 0 else R(-90))
            hg._text_mesh("Э%d_Лифт_66_%s" % (n, tag), "66", 0.13, PM["graf_red"], col,
                          (X(0.047), -2.21, Z(1.61)), rot_front, max_width=0.18, extrude=0.002)
        # электрощиток рядом с лифтом
        xe0, xe1 = XR(0.0, 0.12)
        xq0, xq1 = XR(0.12, 0.135)
        xh0, xh1 = XR(0.135, 0.150)
        xd0, xd1 = XR(0.135, 0.141)
        hg._make_obj("Э%d_Электрощиток_%s" % (n, tag),
                     [(xe0, xe1, -1.70, -1.10, Z(1.45), Z(2.05))], PM["lift_panel"], col)
        hg._make_obj("Э%d_Электрощиток_дверца_%s" % (n, tag),
                     [(xq0, xq1, -1.66, -1.14, Z(1.49), Z(2.01))], PM["lift_metal"], col)
        hg._make_obj("Э%d_Электрощиток_детали_%s" % (n, tag),
                     [(xh0, xh1, -1.22, -1.18, Z(1.68), Z(1.80)),
                      (xd0, xd1, -1.57, -1.54, Z(1.92), Z(1.95)),
                      (xd0, xd1, -1.51, -1.48, Z(1.92), Z(1.95))], PM["mail_dark"], col)


# ---------------- вандализм 6-го этажа: 666 ----------------
def _vandal_666(col, n, z0, M, PM):
    if n != hg.GG_FLOOR:
        return
    R90 = math.radians(90)
    SX = hg.IX - hg.STAIR_L
    # 1) красное «666» на южной стене коридора рядом с дверью квартиры ГГ (смотрит в коридор, +Y)
    hg._text_mesh("Э6_Граффити_666_коридор", "666", 0.95, PM["graf_red"], col,
                  (-33.50, -hg.CORR_Y1 + 0.0075, z0 + 1.95), (R90, 0.0, math.radians(180)),
                  max_width=2.15, extrude=0.004, spacing=1.1)
    # 2) приписанное красное «66» к напечатанной цифре «6» на стенах лестничных клеток (вместе — «666»)
    hg._text_mesh("Э6_Граффити_666_лестница_в", "66", 0.82, PM["graf_red"], col,
                  (SX + 0.010, 2.86, z0 + 2.08), (R90, 0.0, R90), max_width=1.18, extrude=0.003, spacing=1.05)
    hg._text_mesh("Э6_Граффити_666_лестница_з", "66", 0.82, PM["graf_red"], col,
                  (-SX - 0.010, 1.04, z0 + 2.08), (R90, 0.0, R(-90)), max_width=1.18, extrude=0.003, spacing=1.05)


# ---------------- коврик у двери ГГ (6-й этаж) ----------------
def _gg_door_mat(col, n, z0, PM):
    if n != hg.GG_FLOOR:
        return
    import apartments
    plan = apartments.plan_floor(n)
    ap = [a for a in plan if a.get("is_gg")][0]
    xa, xb = ap["entry"]
    hg._make_obj("Э%d_Коврик_у_двери" % n,
                 [(xa - 0.10, xb + 0.10, -hg.CORR_Y1 + 0.04, -hg.CORR_Y1 + 0.56,
                   z0 + 0.001, z0 + 0.016)], PM["mat_rug"], col)


def add_floor_details(col, n):
    import props_first
    M = _floors_mats()
    HM = hg._mats()
    PM = props_first._mats()
    z0 = (n - 1) * hg.H_STORY
    _floor_number(col, n, z0, M, HM["paint_%d" % n])
    _apartment_plates(col, n, z0, M)
    _elevators(col, n, z0, M, PM)
    _vandal_666(col, n, z0, M, PM)
    _gg_door_mat(col, n, z0, PM)
    _chute(col, n, z0, M)
    _radiators(col, n, z0, M)
    _sill_bottles(col, n, z0, M)
    _landing_clutter(col, n, z0, M)
    print("Этаж %d: номер этажа, таблички квартир (20), лифты, мусоропровод, радиаторы, хлам" % n)
