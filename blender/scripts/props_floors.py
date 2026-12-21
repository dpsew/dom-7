# -*- coding: utf-8 -*-
"""
Детали для каждого этажа (добавляются в коллекцию «Этаж_n» из house_gen.build_floor):
  * крупный номер этажа + слово «ЭТАЖ» на стене лестничной клетки (обе клетки, цвет греха этажа);
  * металлические таблички с номерами квартир у каждой двери (101..120, 201..220, …, у двери ГГ — «77»);
  * мусоропровод в каждом торце лестничной клетки (ствол от пола до потолка, люк с рычагом, надпись, мокрое пятно);
  * чугунные радиаторы под торцевыми окнами лестничных клеток + стояки отопления;
  * батареи-«початки» на подоконниках лестничных клеток (зелёные и коричневые бутылки, банка);
  * ковры на стенах коридоров верхних этажей (2..7) — классика постсоветского подъезда;
  * хлам на площадках верхних этажей: картонные коробки и мусорные пакеты.
"""
import math
import bpy
import house_gen as hg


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
    }


def _carpet_mat():
    return hg._mat_img("Ковёр_на_стене", "tex_carpet.png", tile=1.0, rough=0.95, value=0.98)


# ---------------- номер этажа ----------------
def _floor_number(col, n, z0, M, paint):
    """Большая цифра этажа и слово «ЭТАЖ» на стене лестничной клетки (северная половина, обе клетки)."""
    R90 = math.radians(90)
    for side in (+1, -1):
        x = 24.394 if side > 0 else -24.394
        rot = (R90, 0.0, R90 if side > 0 else -R90)
        tag = "в" if side > 0 else "з"
        hg._text_mesh("Э%d_Номер_этажа_%s_цифра" % (n, tag), str(n), 0.82, paint, col,
                      (x, 1.95, z0 + 2.08), rot, max_width=0.60, extrude=0.003)
        hg._text_mesh("Э%d_Номер_этажа_%s_слово" % (n, tag), "ЭТАЖ", 0.21, paint, col,
                      (x, 1.95, z0 + 2.74), rot, max_width=0.74, extrude=0.003, spacing=1.2)


# ---------------- таблички квартир ----------------
def _apartment_plates(col, n, z0, M):
    """Таблички с номерами квартир рядом с каждой дверью (20 шт. на этаж). У двери ГГ — «77»."""
    R90 = math.radians(90)
    rooms = hg._rooms()
    plates = []
    zc = z0 + 1.56
    ph = 0.050
    hw = 0.095
    # северный ряд (нечётные номера: n*100 + 2*i + 1), двери на северной стене коридора (y=0.9, лицом в коридор -Y)
    for i, (rx0, rx1) in enumerate(rooms):
        num = n * 100 + 2 * i + 1
        px = rx0 + 1.50 + 0.130
        plates.append((px - hw, px + hw, 0.886, 0.900, zc - ph, zc + ph))
        hg._text_mesh("Э%d_Номер_%d" % (n, num), str(num), 0.095, M["digits"], col,
                      (px, 0.8845, zc), (R90, 0.0, 0.0), max_width=0.165, extrude=0.0015)
    # южный ряд (чётные номера: n*100 + 2*i + 2), двери на южной стене коридора (y=-0.9, лицом в коридор +Y)
    for i, (rx0, rx1) in enumerate(rooms):
        if n == 1 and i == 0:
            num = 77                      # особая квартира ГГ
        else:
            num = n * 100 + 2 * i + 2
        px = rx1 - 1.50 - 0.130
        plates.append((px - hw, px + hw, -0.900, -0.886, zc - ph, zc + ph))
        hg._text_mesh("Э%d_Номер_%d" % (n, num), str(num), 0.095, M["digits"], col,
                      (px, -0.8845, zc), (R90, 0.0, math.radians(180)), max_width=0.165, extrude=0.0015)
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
            (*XR(side, wx, 0.355, 0.390), yc - 0.19, yc + 0.19, z0 + 1.27, z0 + 1.32),   # рычаг
            (*XR(side, wx, 0.355, 0.378), yc - 0.25, yc - 0.21, z0 + 0.98, z0 + 1.36),   # петля
            (*XR(side, wx, 0.355, 0.378), yc + 0.21, yc + 0.25, z0 + 0.98, z0 + 1.36),   # петля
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


# ---------------- ковры на стенах коридоров ----------------
# этаж: {"N": [(простенок 0..8, ширина, высота), ...], "S": [...]}
# На нечётных этажах трафарет висит на северной стене (простенок 4), на чётных — на южной (простенок 4):
# его не трогаем.
CARPETS = {
    2: {"N": [(1, 1.85, 1.45), (7, 1.60, 1.30)], "S": [(3, 1.75, 1.55)]},
    3: {"N": [(0, 1.70, 1.60), (6, 1.90, 1.40)], "S": [(7, 1.65, 1.35)]},
    4: {"N": [(2, 1.80, 1.50), (8, 1.55, 1.25)], "S": [(6, 1.85, 1.60)]},
    5: {"N": [(1, 1.60, 1.35), (5, 1.80, 1.55)], "S": [(8, 1.70, 1.30)]},
    6: {"N": [(0, 1.85, 1.55), (6, 1.60, 1.40)], "S": [(2, 1.75, 1.50)]},
    7: {"N": [(2, 1.65, 1.45), (8, 1.80, 1.60)], "S": [(7, 1.70, 1.35)]},
}


def _wall_carpets(col, n, z0, M):
    """Ковры на стенах коридора: плоские квады с UV 0..1 (цельный рисунок ковра), 6 мм от стены."""
    spec = CARPETS.get(n)
    if not spec:
        return
    rooms = hg._rooms()
    verts, faces, uvs = [], [], []
    for wall_key, items in spec.items():
        for (i, w, hgt) in items:
            rx0, rx1 = rooms[i]
            if wall_key == "N":
                cx = (rx0 + 1.50 + rooms[i + 1][0] + 0.55) / 2.0
                y = hg.CORR_Y1 - 0.008
                xa, xb = cx - w / 2.0, cx + w / 2.0
                zb_, zt_ = z0 + 2.46 - hgt, z0 + 2.46
                quad = [(xa, y, zb_), (xb, y, zb_), (xb, y, zt_), (xa, y, zt_)]   # нормаль −Y (в коридор)
                quv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            else:
                cx = (rx1 - 0.55 + rooms[i + 1][1] - 1.50) / 2.0
                y = -hg.CORR_Y1 + 0.008
                xa, xb = cx - w / 2.0, cx + w / 2.0
                zb_, zt_ = z0 + 2.46 - hgt, z0 + 2.46
                quad = [(xa, y, zb_), (xa, y, zt_), (xb, y, zt_), (xb, y, zb_)]   # нормаль +Y (в коридор)
                quv = [(0, 0), (0, 1), (1, 1), (1, 0)]
            base = len(verts)
            verts += quad
            faces.append((base, base + 1, base + 2, base + 3))
            uvs += quv
    if not verts:
        return
    name = "Э%d_Ковры_на_стене" % n
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    uvl = mesh.uv_layers.new(name="UVMap")
    for li in range(len(mesh.loops)):
        uvl.data[li].uv = uvs[li]
    obj = bpy.data.objects.new(name, mesh)
    col.objects.link(obj)
    obj.data.materials.append(_carpet_mat())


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
    # западная клетка: площадка x -25.76..-24.39; восточная: x 24.39..25.76
    west_boxes = _boxes_cluster(-25.55, -25.12, -5.05, -4.55, z0, 2)
    west_bag = _bag_cluster(-25.25, 3.95, z0)
    east_boxes = _boxes_cluster(25.12, 25.55, -5.05, -4.55, z0, 2)
    east_bag = _bag_cluster(25.25, 3.95, z0)
    if variant == 0:
        hg._make_obj("Э%d_Хлам_запад" % n, west_boxes, M["carton"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, east_bag, M["bag"], col)
    elif variant == 1:
        hg._make_obj("Э%d_Хлам_запад" % n, west_bag, M["bag"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, east_boxes, M["carton"], col)
    else:
        b1 = _boxes_cluster(-25.55, -25.12, -5.05, -4.55, z0, 1)
        b2 = _boxes_cluster(25.12, 25.55, -5.05, -4.55, z0, 2)
        hg._make_obj("Э%d_Хлам_запад" % n, west_bag, M["bag"], col)
        hg._make_obj("Э%d_Хлам_восток" % n, b2, M["carton"], col)
        hg._make_obj("Э%d_Хлам_запад_коробка" % n, b1, M["carton"], col)


def add_floor_details(col, n):
    M = _floors_mats()
    HM = hg._mats()
    z0 = (n - 1) * hg.H_STORY
    _floor_number(col, n, z0, M, HM["paint_%d" % n])
    _apartment_plates(col, n, z0, M)
    _chute(col, n, z0, M)
    _radiators(col, n, z0, M)
    _sill_bottles(col, n, z0, M)
    _wall_carpets(col, n, z0, M)
    _landing_clutter(col, n, z0, M)
    print("Этаж %d: номер этажа, таблички квартир (20), мусоропровод, радиаторы, ковры, хлам" % n)
