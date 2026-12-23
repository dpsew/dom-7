# -*- coding: utf-8 -*-
"""
Детали 1-го этажа для «ДОМ 7» (добавляются в коллекцию «Этаж_1»):
  * почтовые ящики (4×5) в обоих вестибюлях;
  * пожарный щит в коридоре 1-го этажа (доска, огнетушитель, лом, ведро, надпись «ПРИ ПОЖАРЕ ЗВОНИТЬ 01»);
  * вандализм (граффити, окурки, баллончики, бутылка).
  Лифты всех этажей (включая 1-й), коврик у двери ГГ (6-й этаж) и таблички квартир — в props_floors.py.
"""
import math
import bpy
import house_gen as hg


def _mats():
    return {
        "lift_metal": hg._mat("Металл_лифта", (0.20, 0.21, 0.23), 0.45, metallic=0.5,
                              grime=(0.08, 0.075, 0.07), gscale=0.8, gpos=(0.38, 0.62)),
        "lift_door": hg._mat("Двери_лифта", (0.26, 0.27, 0.29), 0.38, metallic=0.5,
                             grime=(0.11, 0.095, 0.08), gscale=0.7, gpos=(0.38, 0.62)),
        "lift_panel": hg._mat("Панель_лифта", (0.14, 0.14, 0.15), 0.5, metallic=0.3,
                              grime=(0.06, 0.055, 0.05), gscale=1.2, gpos=(0.40, 0.64)),
        "mailbox": hg._mat("Почтовые_ящики", (0.12, 0.16, 0.18), 0.55, metallic=0.25,
                           grime=(0.055, 0.065, 0.07), gscale=1.0, gpos=(0.40, 0.64)),
        "mail_dark": hg._mat("Почтовые_ящики_тёмные", (0.018, 0.02, 0.024), 0.6),
        "mail_plate": hg._mat("Таблички_ящиков", (0.50, 0.47, 0.40), 0.7,
                              grime=(0.20, 0.18, 0.14), gscale=1.8, gpos=(0.38, 0.62)),
        "fire_red": hg._mat("Пожарный_щит_красный", (0.30, 0.045, 0.035), 0.7,
                            grime=(0.10, 0.03, 0.025), gscale=0.9, gpos=(0.40, 0.64)),
        "fire_white": hg._mat("Табличка_пожарного_щита", (0.62, 0.60, 0.54), 0.8,
                              grime=(0.22, 0.20, 0.17), gscale=1.3, gpos=(0.38, 0.62)),
        "sign_dark": hg._mat("Надпись_табличка_тёмная", (0.04, 0.035, 0.035), 0.8),
        "lamp_red": hg._mat("Лампочка_вызова", (0.15, 0.02, 0.02), 0.4,
                            emission=(1.0, 0.12, 0.08), emit_strength=5.0),
        "mat_rug": hg._mat("Коврик_у_двери", (0.09, 0.045, 0.04), 0.95,
                           grime=(0.035, 0.02, 0.02), gscale=1.4, gpos=(0.40, 0.64)),
        # --- вандализм: краска, окурки, баллончики, бутылка ---
        "graf_black": hg._mat("Граффити_чёрная_краска", (0.022, 0.022, 0.028), 0.85,
                              grime=(0.012, 0.012, 0.016), gscale=1.6, gpos=(0.4, 0.66)),
        "graf_red": hg._mat("Граффити_красная_краска", (0.38, 0.045, 0.04), 0.85,
                            grime=(0.12, 0.028, 0.025), gscale=1.6, gpos=(0.4, 0.64)),
        "graf_white": hg._mat("Граффити_белая_краска", (0.55, 0.54, 0.50), 0.88,
                              grime=(0.21, 0.20, 0.17), gscale=1.6, gpos=(0.4, 0.64)),
        "spray_can": hg._mat("Баллон_аэрозоль", (0.42, 0.40, 0.35), 0.40, metallic=0.5,
                             grime=(0.16, 0.13, 0.10), gscale=1.6, gpos=(0.4, 0.64)),
        "spray_cap": hg._mat("Колпачок_баллона", (0.03, 0.03, 0.035), 0.5),
        "cig_paper": hg._mat("Окурок_бумага", (0.60, 0.58, 0.52), 0.9),
        "cig_filter": hg._mat("Окурок_фильтр", (0.44, 0.26, 0.10), 0.9),
        "bottle_green": hg._mat("Бутылка_зелёное_стекло", (0.025, 0.075, 0.04), 0.2, metallic=0.1),
    }


def _cones_obj(name, cones, material, coll):
    """Слить цилиндры/конусы [(p0, p1, r0, r1, sides), ...] в один объект."""
    verts, faces = [], []
    for c in cones:
        hg._add_cone(verts, faces, c[0], c[1], c[2], c[3], c[4] if len(c) > 4 else 8)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def _mailboxes(col, M, k):
    """Почтовые ящики 4×5 в вестибюле подъезда k (0..4) на южной стене справа от входа: x = CX0+3.54..4.84."""
    tag = str(k + 1)
    x0 = hg.CORES[k][0] + 3.54
    x1 = x0 + 1.30
    yw = -hg.IY + 0.035
    rows, cols = 4, 5
    z0, z1 = 0.95, 1.78
    cw = (x1 - x0) / cols
    ch = (z1 - z0) / rows
    backs, doors, darks, plates = [], [], [], []
    backs.append((x0 - 0.03, x1 + 0.03, yw - 0.02, yw + 0.02, z0 - 0.03, z1 + 0.03))
    for r in range(rows):
        for c in range(cols):
            cx0 = x0 + c * cw + 0.012
            cx1 = x0 + (c + 1) * cw - 0.012
            cz0 = z0 + r * ch + 0.012
            cz1 = z0 + (r + 1) * ch - 0.012
            doors.append((cx0, cx1, yw + 0.02, yw + 0.055, cz0, cz1))
            darks.append((cx0 + 0.045, cx1 - 0.045, yw + 0.055, yw + 0.061, cz1 - 0.058, cz1 - 0.040))
            plates.append((cx0 + 0.020, cx0 + 0.085, yw + 0.055, yw + 0.059, cz0 + 0.045, cz0 + 0.095))
            darks.append((cx1 - 0.055, cx1 - 0.035, yw + 0.055, yw + 0.063, cz0 + 0.030, cz0 + 0.050))
    hg._make_obj("Э1_Почтовые_ящики_корпус_%s" % tag, backs + doors, M["mailbox"], col)
    hg._make_obj("Э1_Почтовые_ящики_детали_%s" % tag, darks, M["mail_dark"], col)
    hg._make_obj("Э1_Почтовые_ящики_таблички_%s" % tag, plates, M["mail_plate"], col)


def _fire_board(col, M):
    """Пожарный щит на северной стене коридора 1-го этажа (крыло 1, в свободном от дверей пролёте)."""
    import apartments
    cx, gap = apartments.free_corridor_span("N", 1, wing=1)
    if cx is None or gap < 1.45:
        return
    ywall = hg.CORR_Y1 - 0.006          # внутренняя грань стены коридора (y=1.0)
    xo = cx - 12.80
    def X(a, b):
        return (a + xo, b + xo)
    board = [(*X(12.20, 13.40), ywall - 0.06, ywall, 1.05, 2.02)]
    hg._make_obj("Э1_Пожарный_щит_доска", board, M["fire_red"], col)
    frame = [
        (*X(12.20, 13.40), ywall - 0.074, ywall, 1.94, 2.02),
        (*X(12.20, 13.40), ywall - 0.074, ywall, 1.05, 1.13),
        (*X(12.20, 12.27), ywall - 0.074, ywall, 1.13, 1.94),
        (*X(13.33, 13.40), ywall - 0.074, ywall, 1.13, 1.94),
        (*X(12.30, 13.30), ywall - 0.070, ywall, 1.85, 1.95),
    ]
    hg._make_obj("Э1_Пожарный_щит_рамка", frame, M["fire_white"], col)
    hg._make_obj("Э1_Огнетушитель", [(*X(12.36, 12.54), ywall - 0.13, ywall - 0.06, 1.20, 1.66)], M["fire_red"], col)
    hg._make_obj("Э1_Огнетушитель_детали",
                 [(*X(12.41, 12.49), ywall - 0.125, ywall - 0.065, 1.66, 1.74),
                  (*X(12.55, 12.60), ywall - 0.125, ywall - 0.075, 1.34, 1.66),
                  (*X(12.54, 12.60), ywall - 0.125, ywall - 0.075, 1.34, 1.38)], M["mail_dark"], col)
    hg._make_obj("Э1_Лом", [(*X(12.80, 12.86), ywall - 0.10, ywall - 0.06, 1.18, 1.82),
                            (*X(12.74, 12.80), ywall - 0.10, ywall - 0.06, 1.78, 1.84)], M["lift_metal"], col)
    hg._make_obj("Э1_Ведро", [(*X(13.00, 13.24), ywall - 0.13, ywall - 0.06, 1.17, 1.38)], M["lift_metal"], col)
    hg._make_obj("Э1_Ведро_ручка", [(*X(12.98, 13.26), ywall - 0.125, ywall - 0.095, 1.38, 1.41)], M["mail_dark"], col)
    hg._text_mesh("Э1_Надпись_пожарный_щит", "ПРИ ПОЖАРЕ ЗВОНИТЬ 01", 0.10, M["fire_red"], col,
                  (cx, ywall - 0.072, 1.900), (math.radians(90), 0.0, 0.0), max_width=0.94, extrude=0.002)


def _hall_wall_finish(col):
    """Внутренняя отделка стен вестибюлей/лестничных кабин 1-го этажа (все 5 подъездов): зелёная краска снизу, побелка сверху."""
    HM = hg._mats()
    CL = HM["corr_low"]
    CH = HM["corr_high"]
    IY = hg.IY
    for k in range(hg.N_SEC):
        tag = str(k + 1)
        x0, x1 = hg.CORES[k][0], hg.CORES[k][1]
        c = hg.core_cx(k)
        ops = [(c - 0.87, c + 0.87, 0.0, 2.37)]
        low = hg._wall_x(ops, x0, x1, -IY, -IY + 0.02, 0.0, 1.50)
        high = hg._wall_x(ops, x0, x1, -IY, -IY + 0.02, 1.50, 3.0)
        hg._make_obj("Э1_Стена_вестибюля_низ_%s" % tag, low, CL, col)
        hg._make_obj("Э1_Стена_вестибюля_верх_%s" % tag, high, CH, col)
        hg._make_obj("Э1_Стена_северная_низ_%s" % tag, [(x0, x1, IY - 0.02, IY, 0.0, 1.50)], CL, col)
        hg._make_obj("Э1_Стена_северная_верх_%s" % tag, [(x0, x1, IY - 0.02, IY, 1.50, 3.0)], CH, col)
        if k in (0, hg.N_SEC - 1):
            wx = -hg.IX if k == 0 else hg.IX
            fx0, fx1 = (wx - 0.02, wx) if k > 0 else (wx, wx + 0.02)
            wops = [(-3.60, -1.90, 0.80, 2.65), (1.90, 3.60, 0.80, 2.65)]
            wlow = hg._wall_y(wops, fx0, fx1, -IY, IY, 0.0, 1.50)
            whigh = hg._wall_y(wops, fx0, fx1, -IY, IY, 1.50, 3.0)
            hg._make_obj("Э1_Стена_торцевая_низ_%s" % tag, wlow, CL, col)
            hg._make_obj("Э1_Стена_торцевая_верх_%s" % tag, whigh, CH, col)


def _vandalism(col, M):
    """Вандализм: граффити в вестибюлях (чередуются по подъездам), коридоре, лестничных кабинах и на фасаде;
    окурки, пустые баллончики из-под краски, брошенная бутылка."""
    import apartments
    R90 = math.radians(90)

    def gr(name, text, mat, loc, rot, size, maxw):
        hg._text_mesh("Э1_Граффити_" + name, text, size, mat, col, loc, rot, max_width=maxw, extrude=0.002)

    # вестибюли: надписи на стене у лифта (смотрит в кабину, −X)
    for k in range(hg.N_SEC):
        xw = hg.CORES[k][1] - 0.004
        if k % 2 == 0:
            gr("сломали_до_вас_%d" % (k + 1), "СЛОМАЛИ ДО ВАС", M["graf_black"], (xw, -5.95, 1.94), (R90, 0.0, -R90), 0.135, 0.92)
            gr("не_ходи_наверх_%d" % (k + 1), "НЕ ХОДИ НАВЕРХ", M["graf_red"], (xw, 3.30, 1.95), (R90, 0.0, -R90), 0.235, 1.75)
        else:
            gr("его_не_починят_%d" % (k + 1), "ЕГО НЕ ПОЧИНЯТ", M["graf_red"], (xw, -5.95, 1.94), (R90, 0.0, -R90), 0.135, 0.92)
            gr("они_смотрят_%d" % (k + 1), "ОНИ СМОТРЯТ", M["graf_black"], (xw, 3.30, 1.95), (R90, 0.0, -R90), 0.235, 1.55)
    # коридор 1-го этажа (в свободных от дверей пролётах крыльев; «ЦОЙ ЖИВ» — в крыле 3, чтобы не пересекался с трафаретом)
    cs, _ = apartments.free_corridor_span("S")
    cn, _ = apartments.free_corridor_span("N", 1, wing=3)
    if cs is not None:
        gr("выхода_нет", "ВЫХОДА НЕТ", M["graf_red"], (cs, -hg.CORR_Y1 + 0.007, 1.96), (R90, 0.0, math.radians(180)), 0.30, 1.95)
    if cn is not None:
        gr("цой_жив", "ЦОЙ ЖИВ", M["graf_black"], (cn, hg.CORR_Y1 - 0.007, 1.88), (R90, 0.0, 0.0), 0.23, 1.02)
    # фасад между подъездами (рустованный 1-й этаж)
    w1c = (hg.WINGS[1][0] + hg.WINGS[1][1]) / 2.0
    w2c = (hg.WINGS[2][0] + hg.WINGS[2][1]) / 2.0
    gr("цой_жив_фасад", "ЦОЙ ЖИВ", M["graf_red"], (w1c, -hg.HY - 0.007, 1.50), (R90, 0.0, 0.0), 0.22, 1.15)
    gr("нет_выхода_фасад", "НЕТ ВЫХОДА", M["graf_white"], (w2c, -hg.HY - 0.007, 1.50), (R90, 0.0, 0.0), 0.20, 1.12)

    # окурки: (x, y, z_низа, вдоль_X) — в вестибюле подъезда 1 и в коридоре крыла 0
    x0 = hg.CORES[0][0]
    c0 = hg.core_cx(0)
    butts = [
        (x0 + 3.75, -8.95, 0.001, True), (x0 + 4.25, -8.40, 0.001, False), (x0 + 4.60, -7.95, 0.001, True),
        (x0 + 4.95, -6.70, 0.001, True), (x0 + 1.61, -5.70, 0.001, False), (x0 + 4.16, -8.80, 0.001, True),
        (c0 + 0.70, -10.75, -0.149, True), (c0 - 0.05, -10.55, -0.149, False), (c0 + 0.20, -10.65, -0.149, False),
        (-36.60, 0.60, 0.001, True), (-35.40, 0.22, 0.001, True), (-34.80, -0.55, 0.001, False),
        (-32.20, 0.65, 0.001, True), (-30.50, 0.70, 0.001, True), (x0 + 4.40, -8.60, 0.001, True),
    ]
    bodies, filters = [], []
    for (bx, by, bz, along_x) in butts:
        if along_x:
            bodies.append((bx, bx + 0.026, by, by + 0.008, bz, bz + 0.008))
            filters.append((bx - 0.010, bx, by, by + 0.008, bz, bz + 0.008))
        else:
            bodies.append((bx, bx + 0.008, by, by + 0.026, bz, bz + 0.008))
            filters.append((bx, bx + 0.008, by - 0.010, by, bz, bz + 0.008))
    hg._make_obj("Э1_Окурки", bodies, M["cig_paper"], col)
    hg._make_obj("Э1_Окурки_фильтр", filters, M["cig_filter"], col)

    # пустые баллончики из-под краски (лежат в вестибюле подъезда 1)
    bx0 = x0 + 4.05
    _cones_obj("Э1_Баллончик_в",
               [((bx0, -8.15, 0.034), (bx0, -8.34, 0.034), 0.032, 0.032, 10),
                ((bx0, -8.34, 0.034), (bx0, -8.39, 0.034), 0.031, 0.030, 10)], M["spray_can"], col)
    _cones_obj("Э1_Баллончик_в_крышка",
               [((bx0, -8.39, 0.034), (bx0, -8.425, 0.034), 0.024, 0.020, 10)], M["spray_cap"], col)
    by0 = x0 + 1.35
    _cones_obj("Э1_Баллончик_з",
               [((by0, -8.90, 0.034), (by0 + 0.16, -9.01, 0.034), 0.032, 0.032, 10),
                ((by0 + 0.16, -9.01, 0.034), (by0 + 0.205, -9.04, 0.034), 0.030, 0.029, 10)], M["spray_can"], col)
    _cones_obj("Э1_Баллончик_з_крышка",
               [((by0 + 0.205, -9.04, 0.034), (by0 + 0.235, -9.06, 0.034), 0.024, 0.020, 10)], M["spray_cap"], col)
    # брошенная зелёная бутылка в коридоре 1-го этажа (крыло 0)
    bx, by = -31.6, 0.55
    _cones_obj("Э1_Бутылка_зелёная",
               [((bx, by, 0.0), (bx, by, 0.22), 0.044, 0.044, 10),
                ((bx, by, 0.22), (bx, by, 0.27), 0.044, 0.022, 10),
                ((bx, by, 0.27), (bx, by, 0.30), 0.022, 0.022, 10)], M["bottle_green"], col)
    _cones_obj("Э1_Бутылка_зелёная_крышка",
               [((bx, by, 0.30), (bx, by, 0.315), 0.024, 0.024, 10)], M["spray_cap"], col)


def build_floor1_props(col):
    M = _mats()
    _hall_wall_finish(col)
    for k in range(hg.N_SEC):
        _mailboxes(col, M, k)
    _fire_board(col, M)
    _vandalism(col, M)
    print("Детали 1-го этажа: отделка вестибюлей, почтовые ящики (5 подъездов), пожарный щит, вандализм")
