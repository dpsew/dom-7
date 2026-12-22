# -*- coding: utf-8 -*-
"""
Квартиры «ДОМ 7»: план этажа (9 квартир на сторону, 2–3-комнатные, разные планировки)
и генератор интерьеров (стены, отделка, мебель, быт, «жизнь» по архетипам жильцов).

Планировки (советские, локальные координаты квартиры: u вдоль коридора 0..w, v от коридорной стены к фасаду 0..8.11):
  T1  — 2-комн. «распашонка»: прихожая по центру, кухня и санузел по сторонам, 2 комнаты у фасада.
  T2  — 3-комн. «распашонка»: большая комната + две смежные (проходная) + кухня с кладовкой.
  T3  — 2-комн. «линейная»: Г-образная прихожая, кухня/санузел/кладовая в глубине, проходная комната.
  T4  — 3-комн. с внутренним коридором: прихожая, кухня, ванная, кладовая; коридор к трём изолированным комнатам.
  T5  — 2-комн. с внутренним коридором (тот же принцип, две комнаты).
  T5GG — квартира ГГ на 6-м этаже (юг, первая от лестницы): T5, правая комната 4.577×4.51 — его комната (room_gg).
Вход с общего коридора — в прихожую; все двери квартир открыты, войти можно в любую.
"""
import math
import random
import bpy

D_OUT = 8.11
V_IN = 3.60
V_OUT = 3.70
T_INT = 0.10
DOOR_H = 2.05
Z_WALL = 3.0
WIN_W = 1.25
WIN_H = 1.80
WIN_SILL = 0.80

# ============================ ПЛАН ЭТАЖА ============================
_N_NOM = [("T1", 6.8), ("T4", 9.7), ("T3", 6.9), ("T2", 9.5), ("T5", 7.1),
          ("T4", 9.7), ("T1", 6.8), ("T3", 6.9), ("T2", 9.5)]
_S_NOM = [("T5GG", 8.6), ("T3", 6.9), ("T4", 9.7), ("T1", 6.8), ("T2", 9.5),
          ("T5", 7.1), ("T3", 6.9), ("T4", 9.7), ("T2", 9.5)]


def _hg():
    import house_gen as hg
    return hg


def floor_grid():
    """Постоянная сетка квартир по X (одинаковая на всех этажах): x0,x1 (чистые границы), w, tpl, idx, side."""
    hg = _hg()
    x_start, x_end = hg.ROOMS_X0, hg.ROOMS_X1
    total = (x_end - x_start) - hg.T_PART * (len(_N_NOM) - 1)
    grid = {}
    for side, nom in (("N", _N_NOM), ("S", _S_NOM)):
        widths = [n for _, n in nom]
        if side == "S":
            rest = total - 8.6
            sc = rest / sum(widths[1:])
            widths = [8.6] + [w * sc for w in widths[1:]]
        else:
            sc = total / sum(widths)
            widths = [w * sc for w in widths]
        x = x_start
        arr = []
        for i, ((tpl, _), w) in enumerate(zip(nom, widths)):
            arr.append({"side": side, "idx": i, "tpl": tpl, "x0": x, "x1": x + w, "w": w})
            x += w + hg.T_PART
        grid[side] = arr
    return grid


def partition_centers():
    hg = _hg()
    arr = floor_grid()["N"]
    return [a["x1"] + hg.T_PART / 2.0 for a in arr[:-1]]


def free_corridor_span(side):
    """Самый широкий свободный от дверей участок стены коридора: (центр_x, ширина)."""
    hg = _hg()
    arr = floor_grid()[side]
    doors = []
    for a in arr:
        e0, e1 = _entry_global(a)
        doors.append((e0 - 0.28, e1 + 0.28))
    doors.sort()
    cur = hg.ROOMS_X0 + 0.30
    end = hg.ROOMS_X1 - 0.30
    best = (None, 0.0)
    for (a, b) in doors + [(end, end)]:
        a = min(max(a, cur), end)
        if a - cur > best[1]:
            best = ((cur + a) / 2.0, a - cur)
        cur = max(cur, b)
    return best[0], best[1]


def _entry_local(tpl, w):
    if tpl == "T1":
        a = (w - 1.8) / 2.0
        return (a + 0.425, a + 1.375)
    if tpl == "T2":
        a = (w - 1.8) / 2.0
        return (a + 0.425, a + 1.375)
    if tpl == "T3":
        return (0.50, 1.45)
    return (0.55, 1.50)


def _entry_global(spec):
    e = _entry_local(spec["tpl"], spec["w"])
    return spec["x0"] + e[0], spec["x0"] + e[1]


def _split_wall(mat, along, a0, a1, b0, b1, ops=()):
    ops_s = sorted((max(a0, o[0]), min(a1, o[1]), (o[2] if len(o) > 2 else DOOR_H)) for o in ops)
    out = []
    cur = a0

    def add(x0, x1, z0, z1):
        if x1 - x0 < 1e-4 or z1 - z0 < 1e-4:
            return
        out.append((mat, (x0, x1, b0, b1, z0, z1) if along == "u" else (b0, b1, x0, x1, z0, z1)))

    for (oa, ob, top) in ops_s:
        if oa > cur + 1e-4:
            add(cur, oa, 0.0, Z_WALL)
        if top < Z_WALL - 1e-4:
            add(oa, ob, top, Z_WALL)
        cur = max(cur, ob)
    if cur < a1 - 1e-4:
        add(cur, a1, 0.0, Z_WALL)
    return out


def hw(mat, ua, ub, va, vb, ops=()):
    """Стена вдоль U (толщина по V)."""
    return _split_wall(mat, "u", ua, ub, va, vb, ops)


def vw(mat, ua, ub, va, vb, ops=()):
    """Стена вдоль V (толщина по U)."""
    return _split_wall(mat, "v", va, vb, ua, ub, ops)


def _r(kind, u0, u1, v0, v1, **kw):
    d = {"kind": kind, "u0": u0, "u1": u1, "v0": v0, "v1": v1}
    d.update(kw)
    return d


def _auto_windows(rooms):
    out = []
    for i, r in enumerate(rooms):
        if r["kind"] == "living" and abs(r["v1"] - D_OUT) < 0.02:
            w = r["u1"] - r["u0"]
            if w >= 4.4:
                out.append((r["u0"] + 1.375, i))
                out.append((r["u1"] - 1.375, i))
            else:
                out.append(((r["u0"] + r["u1"]) / 2.0, i))
    return out


# ---------- шаблоны планировок ----------
def _t1(w):
    t, hw_, vs, vo, D = T_INT, 1.80, V_IN, V_OUT, D_OUT
    a = (w - hw_) / 2.0
    uc = a + hw_ / 2.0
    lu = a - t
    rx = a + hw_ + t
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", 0, lu, 0, vs),
             _r("bath", rx, w, 0, 1.90), _r("storage", rx, w, 2.00, vs),
             _r("living", 0, uc - t / 2, vo, D), _r("living", uc + t / 2, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.2, 2.1)])
    walls += vw("wall_liv", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.4), (2.4, 3.2)])
    walls += hw("wall_bath", rx, w, 1.90, 2.00)
    walls += hw("wall_liv", 0, w, vs, vo, [(a + 0.05, a + 0.85), (a + 0.95, a + 1.75)])
    walls += vw("wall_liv", uc - t / 2, uc + t / 2, vo, D)
    return {"walls": walls, "rooms": rooms, "entry": (a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475)}


def _t2(w):
    t, hw_, vs, vo, D = T_INT, 1.80, V_IN, V_OUT, D_OUT
    a = (w - hw_) / 2.0
    uc = a + hw_ / 2.0
    LW = a - t
    kw = min(2.55, max(2.2, LW - 1.05))
    k0, k1 = a - t - kw, a - t
    p1 = k0 - t
    rx = a + hw_ + t
    mid = (uc + t / 2 + w) / 2.0
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", k0, k1, 0, vs), _r("pantry", 0, p1, 0, vs),
             _r("bath", rx, w, 0, 1.90), _r("storage", rx, w, 2.00, vs),
             _r("living", 0, uc - t / 2, vo, D), _r("living", uc + t / 2, mid - t / 2, vo, D),
             _r("living", mid + t / 2, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.2, 2.1)])
    walls += vw("wall_kit", k0 - t, k0, 0, vs, [(0.7, 1.5)])
    walls += vw("wall_liv", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.4), (2.4, 3.2)])
    walls += hw("wall_bath", rx, w, 1.90, 2.00)
    walls += hw("wall_liv", 0, w, vs, vo, [(a + 0.05, a + 0.85), (a + 0.95, a + 1.75)])
    walls += vw("wall_liv", uc - t / 2, uc + t / 2, vo, D)
    walls += vw("wall_liv", mid - t / 2, mid + t / 2, vo, D, [(5.0, 5.9)])
    return {"walls": walls, "rooms": rooms, "entry": (a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475)}


def _t3(w):
    t, hv, hh, vs, vo, D = T_INT, 1.55, 1.15, V_IN, V_OUT, D_OUT
    vin = hh + t
    kw = min(2.45, max(2.0, 0.40 * (w - hv - t)))
    k0, k1 = hv + t, hv + t + kw
    b0, b1 = k1 + t, k1 + t + 1.35
    s0 = b1 + t
    um = 0.52 * w
    rooms = [_r("hall", 0, hv, 0, vs), _r("hall2", hv, w, 0, hh),
             _r("kitchen", k0, k1, vin, vs), _r("bath", b0, b1, vin, vs),
             _r("storage", s0, w, vin, vs),
             _r("living", 0, um - t / 2, vo, D), _r("living", um + t / 2, w, vo, D)]
    walls = hw("wall_kit", hv, w, hh, vin, [(k0 + 0.15, k0 + 0.95), (b0 + 0.20, b0 + 1.00), (s0 + 0.20, s0 + 1.00)])
    walls += vw("wall_hall", hv, hv + t, vin, vs)
    walls += vw("wall_kit", k1, k1 + t, vin, vs)
    walls += vw("wall_bath", b1, b1 + t, vin, vs)
    walls += hw("wall_liv", 0, w, vs, vo, [(0.35, 1.25)])
    walls += vw("wall_liv", um - t / 2, um + t / 2, vo, D, [(5.0, 5.9)])
    return {"walls": walls, "rooms": rooms, "entry": (0.50, 1.45)}


def _t4(w):
    t = T_INT
    h1 = 2.15
    k0 = h1 + t
    kw = min(3.2, max(2.6, 0.31 * w))
    k1 = k0 + kw
    b0, b1 = k1 + t, k1 + t + 1.40
    p0 = b1 + t
    v_in0, v_in1, v_c1, vs, vo, D = 0.0, 2.20, 2.30, V_IN, V_OUT, D_OUT
    rw = (w - 2 * t) / 3.0
    r1a, r1b = 0.0, rw
    r2a, r2b = rw + t, 2 * rw + t
    r3a, r3b = 2 * rw + 2 * t, w
    c1, c2, c3 = (r1a + r1b) / 2.0, (r2a + r2b) / 2.0, (r3a + r3b) / 2.0
    rooms = [_r("hall", 0, h1, v_in0, v_in1), _r("kitchen", k0, k1, v_in0, v_in1),
             _r("bath", b0, b1, v_in0, v_in1), _r("storage", p0, w, v_in0, v_in1),
             _r("corridor", 0, w, v_c1, vs),
             _r("living", r1a, r1b, vo, D), _r("living", r2a, r2b, vo, D), _r("living", r3a, r3b, vo, D)]
    walls = vw("wall_kit", h1, k0, v_in0, v_in1)
    walls += vw("wall_kit", k1, b0, v_in0, v_in1)
    walls += vw("wall_bath", b1, p0, v_in0, v_in1)
    walls += hw("wall_liv", 0, w, v_in1, v_c1, [(0.55, 1.85), (k0 + 0.25, k0 + 1.15),
                                                 (b0 + 0.20, b0 + 1.05), (p0 + 0.25, p0 + 1.05)])
    walls += vw("wall_liv", r1b, r2a, vo, D)
    walls += vw("wall_liv", r2b, r3a, vo, D)
    walls += hw("wall_liv", 0, w, vs, vo, [(c1 - 0.45, c1 + 0.45), (c2 - 0.45, c2 + 0.45), (c3 - 0.45, c3 + 0.45)])
    return {"walls": walls, "rooms": rooms, "entry": (0.55, 1.50)}


def _t5(w, gg=False):
    t = T_INT
    h1 = 2.15
    k0 = h1 + t
    kw = min(2.7, max(2.2, 0.33 * w))
    k1 = k0 + kw
    b0, b1 = k1 + t, k1 + t + 1.35
    p0 = b1 + t
    vs, vo, D = V_IN, V_OUT, D_OUT
    rooms = [_r("hall", 0, h1, 0, 2.20), _r("kitchen", k0, k1, 0, 2.20),
             _r("bath", b0, b1, 0, 2.20), _r("storage", p0, w, 0, 2.20),
             _r("corridor", 0, w, 2.30, vs)]
    if gg:
        u2 = w - 4.577
        cL = (0.0 + (u2 - t)) / 2.0
        rooms += [_r("living", 0, u2 - t, vo, D), _r("living", u2, w, vo, D)]
        walls = hw("wall_liv", 0, w, vs, vo, [(cL - 0.45, cL + 0.45), (w - 1.5, w - 0.55)])
        walls += vw("wall_liv", u2 - t, u2, vo, D)
    else:
        um = 0.52 * w
        cL = (0.0 + (um - t / 2)) / 2.0
        cR = ((um + t / 2) + w) / 2.0
        rooms += [_r("living", 0, um - t / 2, vo, D), _r("living", um + t / 2, w, vo, D)]
        walls = hw("wall_liv", 0, w, vs, vo, [(cL - 0.45, cL + 0.45), (cR - 0.45, cR + 0.45)])
        walls += vw("wall_liv", um - t / 2, um + t / 2, vo, D)
    walls += vw("wall_kit", h1, k0, 0, 2.20)
    walls += vw("wall_kit", k1, b0, 0, 2.20)
    walls += vw("wall_bath", b1, p0, 0, 2.20)
    walls += hw("wall_liv", 0, w, 2.20, 2.30, [(0.55, 1.85), (k0 + 0.25, k0 + 1.15),
                                                (b0 + 0.20, b0 + 1.05), (p0 + 0.25, p0 + 1.05)])
    return {"walls": walls, "rooms": rooms, "entry": (0.55, 1.50)}


def _tpl(tpl, w):
    if tpl == "T1":
        d = _t1(w)
    elif tpl == "T2":
        d = _t2(w)
    elif tpl == "T3":
        d = _t3(w)
    elif tpl == "T4":
        d = _t4(w)
    elif tpl == "T5GG":
        d = _t5(w, gg=True)
    else:
        d = _t5(w, gg=False)
    d["windows"] = _auto_windows(d["rooms"])
    return d


def plan_floor(n):
    hg = _hg()
    grid = floor_grid()
    plan = []
    for side in ("N", "S"):
        for spec in grid[side]:
            d = _tpl(spec["tpl"], spec["w"])
            rooms = [dict(r) for r in d["rooms"]]
            apt = {"floor": n, "side": side, "idx": spec["idx"], "tpl": spec["tpl"],
                   "x0": spec["x0"], "x1": spec["x1"], "w": spec["w"], "rooms": rooms,
                   "walls": d["walls"], "windows": [], "is_gg": (n == hg.GG_FLOOR and side == "S" and spec["idx"] == 0)}
            wi = 0
            for (uc, ri) in d["windows"]:
                apt["windows"].append({"xa": spec["x0"] + uc - WIN_W / 2.0, "xb": spec["x0"] + uc + WIN_W / 2.0,
                                       "wi": wi, "room": ri, "uc": uc})
                rooms[ri].setdefault("win", []).append(uc)
                wi += 1
            e = _entry_local(spec["tpl"], spec["w"])
            apt["entry"] = (spec["x0"] + e[0], spec["x0"] + e[1])
            apt["entry_local"] = e
            num = n * 100 + spec["idx"] * 2 + (1 if side == "N" else 2)
            if apt["is_gg"]:
                num = 77
            apt["num"] = num
            plan.append(apt)
    return plan


def gg_translation():
    """Сдвиг комнаты ГГ (room_gg строится в старых координатах 1-го этажа) в его квартиру на 6-м этаже: (dx, dy, dz)."""
    hg = _hg()
    plan = plan_floor(hg.GG_FLOOR)
    apt = [a for a in plan if a["is_gg"]][0]
    r = apt["rooms"][-1]  # правая комната 4.577
    new_x0 = apt["x0"] + r["u0"]
    dx = new_x0 - (-24.01)
    dy = -(hg.IY) - (-5.79)
    dz = (hg.GG_FLOOR - 1) * hg.H_STORY
    return dx, dy, dz


# ============================ МАТЕРИАЛЫ ============================
def _mats():
    hg = _hg()
    M = {
        "wp_gg": hg._mat_img("Кв_обои_беж", "tex_wallpaper_gg.png", tile=2.0, rough=0.95, value=1.0),
        "wp_soviet": hg._mat_img("Кв_обои_полосатые", "tex_wallpaper_soviet.png", tile=2.0, rough=0.95, value=1.0),
        "wp_blue": hg._mat_img("Кв_обои_голубые", "tex_wallpaper_blue.png", tile=2.0, rough=0.95, value=1.0),
        "wp_red": hg._mat_img("Кв_обои_бордовые", "tex_wallpaper_red.png", tile=2.0, rough=0.95, value=1.0),
        "wp_yellow": hg._mat_img("Кв_обои_жёлтые", "tex_wallpaper_yellow.png", tile=2.0, rough=0.95, value=1.0),
        "linoleum": hg._mat_img("Кв_линолеум", "tex_linoleum.png", tile=1.9, rough=0.72, value=1.0),
        "tile": hg._mat_img("Кв_кафель", "tex_tile.png", tile=1.5, rough=0.35, value=1.0),
        "hall_a": hg._mat("Кв_краска_прихожая_зелёная", (0.23, 0.30, 0.23), 0.72, grime=(0.10, 0.10, 0.08), gscale=1.4, gpos=(0.42, 0.66)),
        "hall_b": hg._mat("Кв_краска_прихожая_беж", (0.38, 0.34, 0.26), 0.75, grime=(0.16, 0.13, 0.09), gscale=1.4, gpos=(0.42, 0.66)),
        "hall_c": hg._mat("Кв_краска_прихожая_синяя", (0.20, 0.27, 0.34), 0.72, grime=(0.09, 0.09, 0.09), gscale=1.4, gpos=(0.42, 0.66)),
        "kit_a": hg._mat("Кв_краска_кухня_салат", (0.34, 0.40, 0.30), 0.68, grime=(0.14, 0.14, 0.10), gscale=1.5, gpos=(0.42, 0.66)),
        "kit_b": hg._mat("Кв_краска_кухня_беж", (0.42, 0.38, 0.28), 0.7, grime=(0.17, 0.14, 0.10), gscale=1.5, gpos=(0.42, 0.66)),
        "kit_c": hg._mat("Кв_краска_кухня_голубая", (0.28, 0.36, 0.40), 0.68, grime=(0.12, 0.13, 0.12), gscale=1.5, gpos=(0.42, 0.66)),
        "corr_a": hg._mat("Кв_краска_коридор", (0.32, 0.30, 0.24), 0.75, grime=(0.13, 0.11, 0.08), gscale=1.2, gpos=(0.42, 0.66)),
        # мебель и быт
        "wood_d": hg._mat("Кв_дерево_тёмное", (0.085, 0.055, 0.035), 0.55, grime=(0.045, 0.03, 0.02), gscale=1.5, gpos=(0.42, 0.66)),
        "wood_m": hg._mat("Кв_дерево_среднее", (0.20, 0.13, 0.07), 0.55, grime=(0.10, 0.065, 0.035), gscale=1.5, gpos=(0.42, 0.66)),
        "wood_l": hg._mat("Кв_дерево_светлое", (0.36, 0.27, 0.15), 0.6, grime=(0.18, 0.14, 0.08), gscale=1.4, gpos=(0.42, 0.66)),
        "polish": hg._mat("Кв_полировка_красная", (0.19, 0.075, 0.05), 0.32, grime=(0.09, 0.045, 0.03), gscale=1.4, gpos=(0.42, 0.66)),
        "fab_brown": hg._mat("Кв_обивка_коричневая", (0.16, 0.10, 0.07), 0.92, grime=(0.08, 0.055, 0.04), gscale=2.5, gpos=(0.42, 0.68)),
        "fab_green": hg._mat("Кв_обивка_зелёная", (0.09, 0.15, 0.10), 0.92, grime=(0.06, 0.07, 0.05), gscale=2.5, gpos=(0.42, 0.68)),
        "fab_blue": hg._mat("Кв_обивка_синяя", (0.075, 0.11, 0.18), 0.92, grime=(0.05, 0.06, 0.07), gscale=2.5, gpos=(0.42, 0.68)),
        "fab_red": hg._mat("Кв_обивка_бордовая", (0.24, 0.06, 0.06), 0.92, grime=(0.10, 0.05, 0.045), gscale=2.5, gpos=(0.42, 0.68)),
        "fab_rose": hg._mat("Кв_покрывало_розовое", (0.36, 0.22, 0.20), 0.95, grime=(0.16, 0.12, 0.11), gscale=2.0, gpos=(0.42, 0.68)),
        "blanket_w": hg._mat("Кв_бельё_белое", (0.48, 0.47, 0.42), 0.95, grime=(0.20, 0.19, 0.16), gscale=2.2, gpos=(0.42, 0.68)),
        "blanket_g": hg._mat("Кв_одеяло_серое", (0.22, 0.23, 0.22), 0.95, grime=(0.11, 0.11, 0.10), gscale=2.2, gpos=(0.42, 0.68)),
        "blanket_d": hg._mat("Кв_одеяло_тёмное", (0.06, 0.065, 0.075), 0.95, grime=(0.04, 0.04, 0.045), gscale=2.2, gpos=(0.42, 0.68)),
        "metal": hg._mat("Кв_металл", (0.20, 0.21, 0.22), 0.45, metallic=0.55, grime=(0.10, 0.085, 0.07), gscale=1.8, gpos=(0.42, 0.66)),
        "chrome": hg._mat("Кв_хром", (0.38, 0.39, 0.40), 0.28, metallic=0.8, grime=(0.16, 0.14, 0.11), gscale=2.2, gpos=(0.42, 0.66)),
        "enamel": hg._mat("Кв_эмаль_белая", (0.55, 0.55, 0.51), 0.4, grime=(0.22, 0.20, 0.17), gscale=2.0, gpos=(0.42, 0.66)),
        "fridge": hg._mat("Кв_холодильник", (0.58, 0.58, 0.54), 0.38, grime=(0.22, 0.20, 0.17), gscale=2.0, gpos=(0.42, 0.66)),
        "appl_dark": hg._mat("Кв_техника_тёмная", (0.025, 0.027, 0.032), 0.4, grime=(0.05, 0.045, 0.04), gscale=2.0, gpos=(0.42, 0.66)),
        "tv_screen": hg._mat("Кв_экран_телевизора", (0.06, 0.08, 0.10), 0.18, metallic=0.1, emission=(0.30, 0.38, 0.50), emit_strength=0.45),
        "mirror": hg._mat("Кв_зеркало", (0.34, 0.37, 0.39), 0.12, metallic=0.85, grime=(0.10, 0.09, 0.08), gscale=2.4, gpos=(0.42, 0.66)),
        "glass": hg._mat("Кв_стекло", (0.012, 0.018, 0.024), 0.1, metallic=0.1),
        "cardboard": hg._mat("Кв_картон", (0.30, 0.22, 0.13), 0.9, grime=(0.13, 0.095, 0.06), gscale=1.6, gpos=(0.42, 0.66)),
        "paper": hg._mat("Кв_бумага", (0.55, 0.53, 0.46), 0.9, grime=(0.22, 0.20, 0.17), gscale=2.0, gpos=(0.42, 0.68)),
        "paper_y": hg._mat("Кв_бумага_жёлтая", (0.50, 0.43, 0.24), 0.9, grime=(0.22, 0.18, 0.10), gscale=2.0, gpos=(0.42, 0.68)),
        "book_r": hg._mat("Кв_книги_красные", (0.26, 0.05, 0.045), 0.8),
        "book_b": hg._mat("Кв_книги_синие", (0.05, 0.08, 0.17), 0.8),
        "book_g": hg._mat("Кв_книги_зелёные", (0.06, 0.14, 0.08), 0.8),
        "book_y": hg._mat("Кв_книги_жёлтые", (0.34, 0.26, 0.08), 0.8),
        "cloth_beige": hg._mat("Кв_шторы_беж", (0.40, 0.34, 0.24), 0.95, grime=(0.18, 0.15, 0.10), gscale=2.6, gpos=(0.42, 0.68)),
        "cloth_dark": hg._mat("Кв_шторы_тёмные", (0.05, 0.045, 0.05), 0.95, grime=(0.035, 0.03, 0.035), gscale=2.6, gpos=(0.42, 0.70)),
        "cloth_red": hg._mat("Кв_шторы_красные", (0.26, 0.055, 0.05), 0.95, grime=(0.11, 0.045, 0.04), gscale=2.6, gpos=(0.42, 0.68)),
        "cloth_green": hg._mat("Кв_шторы_зелёные", (0.10, 0.17, 0.10), 0.95, grime=(0.06, 0.08, 0.05), gscale=2.6, gpos=(0.42, 0.68)),
        "rug_red": hg._mat("Кв_ковёр_красный", (0.28, 0.06, 0.055), 0.95, grime=(0.12, 0.05, 0.04), gscale=3.0, gpos=(0.42, 0.68)),
        "rug_blue": hg._mat("Кв_ковёр_синий", (0.07, 0.10, 0.19), 0.95, grime=(0.05, 0.06, 0.08), gscale=3.0, gpos=(0.42, 0.68)),
        "rug_brown": hg._mat("Кв_ковёр_коричневый", (0.20, 0.14, 0.07), 0.95, grime=(0.09, 0.07, 0.04), gscale=3.0, gpos=(0.42, 0.68)),
        "rug_green": hg._mat("Кв_ковёр_зелёный", (0.08, 0.17, 0.10), 0.95, grime=(0.05, 0.08, 0.05), gscale=3.0, gpos=(0.42, 0.68)),
        "bottle_g": hg._mat("Кв_бутылка_зелёная", (0.03, 0.09, 0.045), 0.2, metallic=0.1),
        "bottle_b": hg._mat("Кв_бутылка_коричневая", (0.075, 0.035, 0.015), 0.2, metallic=0.1),
        "bottle_c": hg._mat("Кв_бутылка_прозрачная", (0.32, 0.36, 0.36), 0.12, metallic=0.1),
        "gold": hg._mat("Кв_позолота", (0.36, 0.27, 0.09), 0.35, metallic=0.7, grime=(0.18, 0.13, 0.05), gscale=2.6, gpos=(0.42, 0.68)),
        "icon": hg._mat("Кв_икона_доска", (0.16, 0.09, 0.045), 0.7),
        "icon_face": hg._mat("Кв_икона_лик", (0.42, 0.30, 0.18), 0.7),
        "toy_r": hg._mat("Кв_игрушки_красные", (0.36, 0.07, 0.06), 0.8),
        "toy_b": hg._mat("Кв_игрушки_синие", (0.07, 0.14, 0.30), 0.8),
        "toy_y": hg._mat("Кв_игрушки_жёлтые", (0.42, 0.32, 0.07), 0.8),
        "food": hg._mat("Кв_еда_упаковки", (0.42, 0.26, 0.08), 0.8),
        "food_r": hg._mat("Кв_еда_красная_упаковка", (0.36, 0.08, 0.05), 0.8),
        "plastic_w": hg._mat("Кв_пластик_белый", (0.48, 0.48, 0.45), 0.6, grime=(0.2, 0.19, 0.16), gscale=2.6, gpos=(0.42, 0.68)),
        "green_p": hg._mat("Кв_растение_зелень", (0.04, 0.12, 0.045), 0.9),
        "flower_r": hg._mat("Кв_цветы_красные", (0.34, 0.05, 0.05), 0.9),
        "lamp_w": hg._mat("Кв_лампа_тёплый_свет", (0.45, 0.36, 0.18), 0.4, emission=(1.0, 0.80, 0.48), emit_strength=1.5),
        "lamp_c": hg._mat("Кв_лампа_холодный_свет", (0.35, 0.4, 0.45), 0.4, emission=(0.72, 0.84, 1.0), emit_strength=1.2),
        "lamp_off": hg._mat("Кв_лампа_выключена", (0.30, 0.30, 0.28), 0.5),
    }
    return M


# ============================ ПОСТРОИТЕЛЬ КВАРТИРЫ ============================
class _AptBuilder:
    def __init__(self, ap, z0):
        self.ap = ap
        self.z0 = z0
        self.b = {}

    def box(self, mat, u0, u1, v0, v1, h0, h1):
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4 or h1 - h0 < 1e-4:
            return
        if u0 > u1:
            u0, u1 = u1, u0
        if v0 > v1:
            v0, v1 = v1, v0
        ax0, ax1 = self.ap["x0"] + u0, self.ap["x0"] + u1
        if self.ap["side"] == "N":
            y0, y1 = 1.38 + v0, 1.38 + v1
        else:
            y0, y1 = -(1.38 + v1), -(1.38 + v0)
        self.b.setdefault(mat, []).append((ax0, ax1, y0, y1, self.z0 + h0, self.z0 + h1))

    def flush(self, col, name, M):
        verts, faces, midx, uvs_flag = [], [], [], []
        keys = [k for k in self.b.keys() if self.b[k]]
        for si, key in enumerate(keys):
            for (x0, x1, y0, y1, z0, z1) in self.b[key]:
                if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
                    continue
                n = len(verts)
                verts += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                          (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
                faces += [(n, n + 3, n + 2, n + 1), (n + 4, n + 5, n + 6, n + 7),
                          (n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5),
                          (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7)]
                midx += [si] * 6
        if not verts:
            return None
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts, [], faces)
        mesh.update()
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
        for key in keys:
            mesh.materials.append(M[key])
        for poly, mi in zip(mesh.polygons, midx):
            poly.material_index = mi
        obj = bpy.data.objects.new(name, mesh)
        col.objects.link(obj)
        return obj


# ============================ МЕБЕЛЬ (примитивы) ============================
def _legs(B, mat, u0, u1, v0, v1, h, s=0.05):
    B.box(mat, u0, u0 + s, v0, v0 + s, 0, h)
    B.box(mat, u1 - s, u1, v0, v0 + s, 0, h)
    B.box(mat, u0, u0 + s, v1 - s, v1, 0, h)
    B.box(mat, u1 - s, u1, v1 - s, v1, 0, h)


def _table(B, u0, v0, w, d, top_mat="wood_m", leg_mat="wood_d", h=0.75):
    B.box(top_mat, u0, u0 + w, v0, v0 + d, h - 0.04, h)
    _legs(B, leg_mat, u0 + 0.04, u0 + w - 0.04, v0 + 0.04, v0 + d - 0.04, h - 0.04)


def _chair(B, u, v, mat="wood_m", back_dir="+v"):
    B.box(mat, u, u + 0.42, v, v + 0.42, 0.42, 0.46)
    for (du, dv) in ((0.02, 0.02), (0.36, 0.02), (0.02, 0.36), (0.36, 0.36)):
        B.box("wood_d", u + du, u + du + 0.04, v + dv, v + dv + 0.04, 0, 0.42)
    if back_dir == "+v":
        B.box(mat, u, u + 0.42, v + 0.36, v + 0.42, 0.46, 0.90)
    elif back_dir == "-v":
        B.box(mat, u, u + 0.42, v, v + 0.06, 0.46, 0.90)
    elif back_dir == "+u":
        B.box(mat, u + 0.36, u + 0.42, v, v + 0.42, 0.46, 0.90)
    else:
        B.box(mat, u, u + 0.06, v, v + 0.42, 0.46, 0.90)


def _stool(B, u, v, mat="wood_m"):
    B.box(mat, u, u + 0.36, v, v + 0.36, 0.42, 0.46)
    for (du, dv) in ((0.02, 0.02), (0.30, 0.02), (0.02, 0.30), (0.30, 0.30)):
        B.box("wood_d", u + du, u + du + 0.04, v + dv, v + dv + 0.04, 0, 0.42)


def _sofa_u(B, u0, v0, w, fab="fab_brown", d=0.85):
    B.box("wood_d", u0, u0 + w, v0, v0 + d, 0.10, 0.34)
    B.box(fab, u0, u0 + w, v0, v0 + d - 0.16, 0.34, 0.46)
    B.box(fab, u0, u0 + w, v0 + d - 0.20, v0 + d, 0.34, 0.90)
    B.box(fab, u0, u0 + 0.16, v0, v0 + d, 0.34, 0.64)
    B.box(fab, u0 + w - 0.16, u0 + w, v0, v0 + d, 0.34, 0.64)
    _legs(B, "wood_d", u0 + 0.04, u0 + w - 0.04, v0 + 0.04, v0 + d - 0.04, 0.10, 0.05)


def _sofa_v(B, u0, v0, length, fab="fab_brown", d=0.85):
    """Диван вдоль стены u=u0.. (спинка у u0, лицом в +u)."""
    B.box("wood_d", u0, u0 + d, v0, v0 + length, 0.10, 0.34)
    B.box(fab, u0 + 0.16, u0 + d, v0, v0 + length, 0.34, 0.46)
    B.box(fab, u0, u0 + 0.20, v0, v0 + length, 0.34, 0.90)
    B.box(fab, u0, u0 + d, v0, v0 + 0.16, 0.34, 0.64)
    B.box(fab, u0, u0 + d, v0 + length - 0.16, v0 + length, 0.34, 0.64)


def _bed_u(B, u0, v0, w=1.95, d=0.90, blanket="blanket_w", pillow="blanket_w"):
    B.box("wood_m", u0, u0 + w, v0, v0 + d, 0.12, 0.32)
    _legs(B, "wood_d", u0 + 0.05, u0 + w - 0.05, v0 + 0.05, v0 + d - 0.05, 0.12, 0.05)
    B.box(blanket, u0 + 0.05, u0 + w - 0.05, v0 + 0.02, v0 + d - 0.02, 0.32, 0.50)
    B.box(pillow, u0 + 0.08, u0 + 0.45, v0 + 0.10, v0 + d - 0.10, 0.50, 0.60)
    B.box("wood_m", u0, u0 + 0.06, v0, v0 + d, 0.12, 0.72)


def _bed_v(B, u0, v0, length=1.95, d=0.90, blanket="blanket_w", pillow="blanket_w"):
    B.box("wood_m", u0, u0 + d, v0, v0 + length, 0.12, 0.32)
    _legs(B, "wood_d", u0 + 0.05, u0 + d - 0.05, v0 + 0.05, v0 + length - 0.05, 0.12, 0.05)
    B.box(blanket, u0 + 0.02, u0 + d - 0.02, v0 + 0.05, v0 + length - 0.05, 0.32, 0.50)
    B.box(pillow, u0 + 0.10, u0 + d - 0.10, v0 + 0.08, v0 + 0.45, 0.50, 0.60)
    B.box("wood_m", u0, u0 + d, v0, v0 + 0.06, 0.12, 0.72)


def _wardrobe(B, u0, v0, w=1.05, d=0.55, h=2.15, mat="wood_m"):
    B.box("wood_d", u0, u0 + w, v0, v0 + d, 0, 0.08)
    B.box(mat, u0, u0 + w, v0, v0 + d, 0.08, h)
    B.box("wood_d", u0 + w / 2 - 0.012, u0 + w / 2 + 0.012, v0 + d - 0.012, v0 + d + 0.002, 0.12, h - 0.06)
    B.box("chrome", u0 + w / 2 - 0.07, u0 + w / 2 - 0.035, v0 + d, v0 + d + 0.025, 0.95, 1.14)
    B.box("chrome", u0 + w / 2 + 0.035, u0 + w / 2 + 0.07, v0 + d, v0 + d + 0.025, 0.95, 1.14)
    B.box("wood_d", u0, u0 + w, v0, v0 + d, h, h + 0.05)


def _shelf(B, u0, v0, w=1.2, h=1.9, d=0.30, mat="wood_m", rng=None, books=True):
    B.box("wood_d", u0, u0 + 0.04, v0, v0 + d, 0, h)
    B.box("wood_d", u0 + w - 0.04, u0 + w, v0, v0 + d, 0, h)
    ns = max(3, int(h / 0.38))
    for k in range(ns + 1):
        z = min(h, k * (h - 0.03) / ns)
        B.box(mat, u0, u0 + w, v0, v0 + d, z, z + 0.03)
    if books and rng is not None:
        cols = ["book_r", "book_b", "book_g", "book_y", "paper"]
        for k in range(ns):
            z0 = k * (h - 0.03) / ns + 0.03
            z1 = min(h, (k + 1) * (h - 0.03) / ns) - 0.02
            if z1 - z0 < 0.12 or rng.random() < 0.25:
                continue
            cur = u0 + 0.06
            while cur < u0 + w - 0.12:
                if rng.random() < 0.18:
                    cur += rng.uniform(0.06, 0.22)
                    continue
                bw = rng.uniform(0.025, 0.055)
                bh = (z1 - z0) * rng.uniform(0.62, 0.95)
                B.box(rng.choice(cols), cur, cur + bw, v0 + 0.04, v0 + d - 0.05, z0, z0 + bh)
                cur += bw + 0.004


def _tv(B, u0, v0, screen_on=True, w=0.62):
    B.box("wood_m", u0, u0 + w + 0.14, v0, v0 + 0.48, 0, 0.52)
    B.box("wood_d", u0 + 0.05, u0 + w + 0.09, v0 + 0.03, v0 + 0.45, 0.52, 0.56)
    B.box("appl_dark", u0 + 0.02, u0 + w + 0.12, v0 + 0.06, v0 + 0.42, 0.56, 0.98)
    B.box("tv_screen" if screen_on else "glass", u0 + 0.10, u0 + w + 0.04, v0 + 0.42, v0 + 0.432, 0.62, 0.92)


def _fridge(B, u0, v0, mat="fridge", along="u", size=0.62):
    if along == "u":
        B.box(mat, u0, u0 + size, v0, v0 + 0.62, 0, 1.66)
        B.box("appl_dark", u0 + 0.03, u0 + size - 0.03, v0 + 0.62, v0 + 0.625, 1.06, 1.09)
        B.box("chrome", u0 + size - 0.10, u0 + size - 0.06, v0 + 0.62, v0 + 0.66, 1.10, 1.42)
        B.box("chrome", u0 + size - 0.10, u0 + size - 0.06, v0 + 0.62, v0 + 0.66, 0.70, 0.96)
    else:
        B.box(mat, u0, u0 + 0.62, v0, v0 + size, 0, 1.66)
        B.box("appl_dark", u0 + 0.62, u0 + 0.625, v0 + 0.03, v0 + size - 0.03, 1.06, 1.09)
        B.box("chrome", u0 + 0.62, u0 + 0.66, v0 + size - 0.10, v0 + size - 0.06, 1.10, 1.42)


def _stove(B, u0, v0):
    B.box("enamel", u0, u0 + 0.60, v0, v0 + 0.60, 0, 0.85)
    B.box("metal", u0, u0 + 0.60, v0, v0 + 0.60, 0.85, 0.87)
    for (du, dv) in ((0.10, 0.10), (0.36, 0.10), (0.10, 0.36), (0.36, 0.36)):
        B.box("appl_dark", u0 + du, u0 + du + 0.15, v0 + dv, v0 + dv + 0.15, 0.87, 0.885)
    B.box("appl_dark", u0 + 0.06, u0 + 0.54, v0 + 0.60, v0 + 0.615, 0.20, 0.66)
    B.box("chrome", u0 + 0.08, u0 + 0.52, v0 + 0.615, v0 + 0.625, 0.70, 0.73)


def _kitchen_sink(B, u0, v0):
    B.box("enamel", u0, u0 + 0.50, v0, v0 + 0.56, 0, 0.82)
    B.box("chrome", u0, u0 + 0.52, v0, v0 + 0.58, 0.82, 0.85)
    B.box("metal", u0 + 0.08, u0 + 0.44, v0 + 0.08, v0 + 0.48, 0.82, 0.845)
    B.box("chrome", u0 + 0.24, u0 + 0.28, v0 + 0.02, v0 + 0.06, 0.85, 1.03)
    B.box("chrome", u0 + 0.24, u0 + 0.34, v0 + 0.04, v0 + 0.08, 1.00, 1.04)


def _bath(B, u0, v0, along="u"):
    """Ванна (коробка с тёмной чашей сверху)."""
    if along == "u":
        B.box("enamel", u0, u0 + 1.68, v0, v0 + 0.74, 0, 0.56)
        B.box("hall_c", u0 + 0.12, u0 + 1.56, v0 + 0.10, v0 + 0.64, 0.50, 0.562)
        B.box("chrome", u0 + 1.58, u0 + 1.64, v0 + 0.30, v0 + 0.36, 0.56, 0.74)
    else:
        B.box("enamel", u0, u0 + 0.74, v0, v0 + 1.68, 0, 0.56)
        B.box("hall_c", u0 + 0.10, u0 + 0.64, v0 + 0.12, v0 + 1.56, 0.50, 0.562)
        B.box("chrome", u0 + 0.30, u0 + 0.36, v0 + 1.58, v0 + 1.64, 0.56, 0.74)


def _toilet(B, u0, v0, face_u=True):
    B.box("enamel", u0, u0 + 0.38, v0, v0 + 0.52, 0, 0.42)
    B.box("enamel", u0 + 0.03, u0 + 0.35, v0 + 0.04, v0 + 0.48, 0.42, 0.46)
    B.box("enamel", u0 + 0.02, u0 + 0.36, v0 + 0.40, v0 + 0.54, 0.42, 0.84)


def _radiator_room(B, u0, v0, n=5, along="u"):
    if along == "u":
        for k in range(n):
            B.box("enamel", u0 + k * 0.09, u0 + k * 0.09 + 0.065, v0, v0 + 0.10, 0.58, 1.38)
    else:
        for k in range(n):
            B.box("enamel", u0, u0 + 0.10, v0 + k * 0.09, v0 + k * 0.09 + 0.065, 0.58, 1.38)


def _curtains(B, room, rng, closed=False, mat="cloth_beige"):
    wins = room.get("win")
    if not wins:
        return
    v1 = room["v1"]
    for uc in wins:
        a, b = uc - 0.625, uc + 0.625
        if closed:
            B.box(mat, a - 0.25, b + 0.25, v1 - 0.10, v1 - 0.04, 0.08, 2.72)
        else:
            B.box(mat, a - 0.30, a - 0.02, v1 - 0.10, v1 - 0.05, 0.06, 2.70)
            B.box(mat, b + 0.02, b + 0.30, v1 - 0.10, v1 - 0.05, 0.06, 2.70)
            B.box(mat, a - 0.32, b + 0.32, v1 - 0.11, v1 - 0.045, 2.68, 2.76)
    uc = wins[0]
    B.box("chrome", uc - 0.95, uc + 0.95, v1 - 0.08, v1 - 0.05, 2.78, 2.81)


def _ceiling_lamp(B, room, mat="lamp_w"):
    uc = (room["u0"] + room["u1"]) / 2.0
    vc = (room["v0"] + room["v1"]) / 2.0
    B.box("appl_dark", uc - 0.04, uc + 0.04, vc - 0.04, vc + 0.04, 2.62, 2.98)
    B.box(mat, uc - 0.20, uc + 0.20, vc - 0.20, vc + 0.20, 2.52, 2.66)


def _rug_floor(B, u, v, w, d, mat="rug_red"):
    B.box(mat, u, u + w, v, v + d, 0.012, 0.022)


def _plant(B, u, v, rng, flowers=False):
    """Горшок с геранью/фикусом на подоконнике или табурете."""
    B.box("wood_m", u, u + 0.16, v, v + 0.16, 0.0, 0.16)
    B.box("wood_d", u - 0.01, u + 0.17, v - 0.01, v + 0.17, 0.16, 0.19)
    for (du, dv, dz, dh) in ((0.0, 0.03, 0.19, 0.22), (0.08, 0.01, 0.19, 0.30), (0.03, 0.09, 0.19, 0.26),
                             (0.11, 0.10, 0.19, 0.18), (0.05, 0.05, 0.19, 0.34)):
        B.box("green_p", u + du, u + du + 0.06, v + dv, v + dv + 0.06, dz, dz + dh)
    if flowers:
        for (du, dv, dz) in ((0.02, 0.06, 0.40), (0.10, 0.03, 0.48), (0.07, 0.12, 0.45)):
            B.box("flower_r", u + du, u + du + 0.05, v + dv, v + dv + 0.05, dz, dz + 0.05)


def _books_pile(B, u, v, n, rng, w=0.20, d=0.27):
    cols = ["book_r", "book_b", "book_g", "book_y"]
    z = 0.0
    for k in range(n):
        th = rng.uniform(0.025, 0.05)
        off = rng.uniform(-0.015, 0.015)
        B.box(rng.choice(cols), u + off, u + off + w, v, v + d, z, z + th)
        z += th


def _bottles(B, pts, rng, kinds=("bottle_g", "bottle_b", "bottle_c")):
    for (u, v) in pts:
        m = rng.choice(kinds)
        B.box(m, u, u + 0.07, v, v + 0.07, 0.0, 0.24)
        B.box(m, u + 0.02, u + 0.05, v + 0.02, v + 0.05, 0.24, 0.31)


def _boxes_stack(B, u, v, n, rng, max_w=0.62):
    z = 0.0
    for k in range(n):
        w = rng.uniform(0.36, max_w)
        d = rng.uniform(0.30, max_w)
        h = rng.uniform(0.24, 0.42)
        off = rng.uniform(-0.05, 0.05)
        B.box("cardboard", u + off, u + off + w, v, v + d, z, z + h)
        if rng.random() < 0.5:
            B.box("paper", u + off + 0.05, u + off + w - 0.05, v + d, v + d + 0.006, z + h * 0.3, z + h * 0.7)
        z += h
    return z


# ============================ НАПОЛНЕНИЕ ПО АРХЕТИПАМ ============================
ARCH_NAMES = {
    "gordynya": "Гордыня", "zavist": "Зависть", "chrev": "Чревоугодие", "blud": "Блуд",
    "gnev": "Гнев", "alchnost": "Алчность", "unynie": "Уныние",
    "babushka": "Бабушка", "family": "Семья", "alkash": "Холостяк", "student": "Студент",
    "sluzh": "Служащий", "sovet": "Советский инженер", "odinokiy": "Одинокий", "svyashch": "Бывший священник",
}

WP_CHOICES = ["wp_gg", "wp_soviet", "wp_blue", "wp_red", "wp_yellow"]


def _pick_archetype(n, rng, ap):
    if ap.get("is_gg"):
        return "gg"
    floor_arch = {1: "gordynya", 2: "zavist", 3: "chrev", 4: "blud", 5: "gnev", 6: "alchnost", 7: "unynie"}[n]
    r = rng.random()
    if r < 0.40:
        return floor_arch
    if r < 0.80:
        return rng.choice(["babushka", "family", "alkash", "student", "sluzh", "sovet", "odinokiy"])
    if r < 0.88 and n in (2, 4, 6):
        return "svyashch"
    return rng.choice(["babushka", "family", "alkash", "odinokiy"])


def _inner_floor_overlay(B, ap, style):
    for r in ap["rooms"]:
        k = r["kind"]
        if k == "bath":
            B.box("tile", r["u0"], r["u1"], r["v0"], r["v1"], 0.0, 0.014)
        elif k in ("kitchen", "hall", "hall2", "corridor", "storage", "pantry"):
            mat = "linoleum" if (k != "storage" and not (k == "kitchen" and style.get("kitchen_tile"))) else ("tile" if k == "kitchen" else "wood_m")
            B.box(mat, r["u0"], r["u1"], r["v0"], r["v1"], 0.0, 0.012)


def _overlay_facade(B, room, mat):
    """Полоса отделки на внутренней стороне фасадной стены комнаты (с проёмами под окна)."""
    D = D_OUT
    wins = room.get("win", [])
    u0, u1 = room["u0"], room["u1"]
    v0, v1 = D - 0.014, D
    if not wins:
        B.box(mat, u0, u1, v0, v1, 0.0, Z_WALL)
        return
    spans = sorted((uc - WIN_W / 2, uc + WIN_W / 2) for uc in wins)
    cur = u0
    for (a, b) in spans:
        a, b = max(u0, a), min(u1, b)
        if a > cur:
            B.box(mat, cur, a, v0, v1, 0.0, Z_WALL)
        B.box(mat, a, b, v0, v1, 0.0, WIN_SILL - 0.01)
        B.box(mat, a, b, v0, v1, WIN_SILL + WIN_H + 0.01, Z_WALL)
        cur = max(cur, b)
    if cur < u1:
        B.box(mat, cur, u1, v0, v1, 0.0, Z_WALL)


def _overlay_side(B, ap, room, mat, side):
    """Полоса отделки на боковой стене комнаты у границы квартиры (side=0 левая, 1 правая)."""
    if side == 0 and room["u0"] <= 0.001:
        B.box(mat, 0.0, 0.014, room["v0"], room["v1"], 0.0, Z_WALL)
    if side == 1 and room["u1"] >= ap["w"] - 0.001:
        B.box(mat, ap["w"] - 0.014, ap["w"], room["v0"], room["v1"], 0.0, Z_WALL)


def _furnish_living(B, ap, room, rng, arch, style, idx):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w = u1 - u0
    d = v1 - v0
    # шторы и свет
    closed = arch == "unynie" and rng.random() < 0.8
    cur_mat = rng.choice(["cloth_beige", "cloth_green", "cloth_red", "cloth_dark"] if arch not in ("unynie",) else ["cloth_dark", "cloth_dark", "cloth_red"])
    _curtains(B, room, rng, closed=closed, mat=cur_mat)
    lamp_mat = "lamp_off" if (arch == "unynie" and rng.random() < 0.5) else ("lamp_c" if rng.random() < 0.3 else "lamp_w")
    _ceiling_lamp(B, room, lamp_mat)
    _radiator_room(B, u0 + 0.25 if w > 2.2 else u0 + 0.1, D_OUT - 0.42, 5, "u")
    fab = rng.choice(["fab_brown", "fab_green", "fab_blue", "fab_red"])
    wood = rng.choice(["wood_m", "wood_l", "polish"])
    rug = rng.choice(["rug_red", "rug_blue", "rug_brown", "rug_green"])
    big = w >= 2.95

    # --- базовый набор: диван + ТВ/сервант; или кровать ---
    mode = "living"
    if arch in ("student", "alkash", "odinokiy") and rng.random() < 0.4:
        mode = "bedroom"
    if arch in ("unynie",):
        mode = "bedroom"
    if not big:
        mode = "bedroom"

    if mode == "living":
        # диван вдоль левой стены (спинка к u0), если места хватает
        sofa_len = min(2.0, d - 0.9)
        _sofa_v(B, u0 + 0.08, v0 + d - sofa_len - 0.55, sofa_len, fab)
        # журнальный стол перед диваном
        _table(B, u0 + 1.15, v0 + 1.05, 0.85, 0.50, top_mat=wood, leg_mat="wood_d", h=0.52)
        _rug_floor(B, u0 + 0.95, v0 + 0.75, min(2.0, w - 1.1), min(1.55, d - 0.9), rug)
        # ТВ на тумбе у правой стены, экраном к дивану
        tv_on = arch not in ("unynie",) and rng.random() < 0.65
        _tv(B, u1 - 0.92, v0 + 0.75, tv_on)
        # сервант/стенка или стеллаж у правой стены в глубине
        if w >= 3.2 and rng.random() < 0.7:
            _shelf(B, u1 - 0.40 - 1.15, v0 + 0.80, 1.15, 1.85, 0.30, wood, rng, books=True)
        else:
            _shelf(B, u0 + 0.10, v0 + 0.10, min(1.15, w - 1.5), 1.7, 0.30, wood, rng, books=True)
    else:
        # спальня: кровать у левой стены, шкаф, тумбочка
        bl = rng.choice(["blanket_w", "blanket_g", "blanket_d"]) if arch != "chrev" else "blanket_g"
        _bed_v(B, u0 + 0.08, v0 + d - 2.05, 1.98, 0.88, bl)
        _stool(B, u0 + 0.95, v0 + d - 2.25)
        if w >= 2.8:
            _wardrobe(B, u1 - 1.05, v0 + d - 0.60, 1.0, 0.55, 2.12, wood)
        if rng.random() < 0.7:
            _table(B, u1 - 1.0, v0 + 0.25, 0.85, 0.50, top_mat=wood, leg_mat="wood_d", h=0.62)
            _stool(B, u1 - 0.85, v0 + 0.80)
        if w >= 2.5:
            _rug_floor(B, u0 + 0.9, v0 + 0.55, min(1.7, w - 1.2), 1.3, rug)

    # --- образование/сервант: книги, грамоты, посуда ---
    def shelf_small():
        if mode == "living":
            _shelf(B, u0 + 0.12, v0 + 0.10, min(1.1, w - 1.6), 1.65, 0.28, wood, rng, books=True)

    # --- архетипические детали ---
    if arch == "gordynya":
        # грамоты на стене и кубки на полке/серванте
        for k in range(3):
            B.box("paper_y", u0 + 0.20 + k * 0.34, u0 + 0.44 + k * 0.34, v1 - 0.035, v1 - 0.015, 1.55 + (k % 2) * 0.12, 1.78 + (k % 2) * 0.12)
        # кубки на журнальном/стуле
        bx, bv = u0 + 0.28, v0 + 0.25
        if mode == "bedroom":
            bx, bv = u1 - 0.55, v0 + 0.95
        for k in range(2):
            B.box("gold", bx + k * 0.22, bx + k * 0.22 + 0.12, bv, bv + 0.12, 0.0, 0.30)
            B.box("gold", bx + k * 0.22 - 0.02, bx + k * 0.22 + 0.14, bv - 0.02, bv + 0.14, 0.30, 0.36)
        # тренажёр-гантели/стопка журналов
        B.box("appl_dark", u0 + 1.15, u0 + 1.45, v0 + 0.30, v0 + 0.40, 0.014, 0.06)
        B.box("appl_dark", u0 + 1.35, u0 + 1.65, v0 + 0.30, v0 + 0.40, 0.06, 0.115)
    elif arch == "zavist":
        # стена с вырезками/фото и бинокль на подоконнике
        for k in range(7):
            pu = u0 + 0.25 + (k % 4) * 0.33
            pv = v1 - 0.035
            pz = 1.45 + (k // 4) * 0.30 + (k % 3) * 0.03
            B.box("paper" if k % 2 else "paper_y", pu, pu + 0.24, pv, v1 - 0.015, pz, pz + 0.28)
            if k % 2 == 0:
                B.box("toy_r", pu + 0.05, pu + 0.19, pv - 0.005, pv + 0.006, pz + 0.10, pz + 0.24)
        B.box("appl_dark", u0 + 0.9, u0 + 1.18, D_OUT - 0.42, D_OUT - 0.32, WIN_SILL + 0.01, WIN_SILL + 0.10)
        _bottles(B, [(u1 - 0.85, v0 + 0.25), (u1 - 0.72, v0 + 0.30)], rng)
    elif arch == "chrev":
        # завалы еды и упаковок
        for k in range(8):
            pu = u0 + 0.35 + (k % 4) * 0.45 + rng.uniform(-0.05, 0.05)
            pv = v0 + 0.25 + (k // 4) * 0.50
            B.box(rng.choice(["food", "food_r", "plastic_w", "food"]), pu, pu + rng.uniform(0.20, 0.34), pv, pv + rng.uniform(0.16, 0.28), 0.012, rng.uniform(0.09, 0.22))
        _bottles(B, [(u1 - 0.5, v0 + 0.35), (u1 - 0.36, v0 + 0.5), (u1 - 0.7, v0 + 0.45)], rng, ("bottle_c", "bottle_b"))
        B.box("plastic_w", u0 + 0.75, u0 + 1.05, v0 + 0.55, v0 + 0.85, 0.012, 0.07)
    elif arch == "blud":
        # красная ткань, журналы, зеркало
        B.box("cloth_red", u0 + 0.95, u0 + 1.55, v0 + 0.25, v0 + 0.70, 0.012, 0.04)
        for k in range(4):
            B.box(rng.choice(["toy_r", "paper", "paper_y"]), u0 + 1.0 + k * 0.14, u0 + 1.12 + k * 0.14, v0 + 0.30, v0 + 0.52, 0.04 + k * 0.012, 0.052 + k * 0.012)
        _mirror_wall(B, u0 + 0.5, v1, 1.45, 2.25, 0.55, 1.45)
    elif arch == "gnev":
        # разгром: перевёрнутый стул, разбитое, тёмное пятно/дыра на стене
        cu = u0 + 0.8
        cv = v0 + 0.7
        B.box("wood_m", cu, cu + 0.44, cv, cv + 0.44, 0.012, 0.06)
        B.box("wood_d", cu + 0.04, cu + 0.08, cv + 0.04, cv + 0.38, 0.06, 0.44)
        B.box("wood_d", cu + 0.36, cu + 0.40, cv + 0.04, cv + 0.38, 0.06, 0.44)
        B.box("appl_dark", u1 - 0.45, u1 - 0.12, v1 - 0.035, v1 - 0.015, 1.05, 1.42)
        B.box("appl_dark", u1 - 0.40, u1 - 0.16, v1 - 0.034, v1 - 0.016, 1.55, 1.72)
        for k in range(5):
            pu = u0 + 0.3 + k * 0.33
            B.box(rng.choice(["glass", "plastic_w", "glass"]), pu, pu + 0.10, v1 - 0.45, v1 - 0.30, 0.014, 0.03)
        _bottles(B, [(u0 + 1.3, v0 + 0.3)], rng)
    elif arch == "alchnost":
        # коробки, склад, всё подписано
        hz = _boxes_stack(B, u0 + 0.15, v0 + 0.2, 3, rng)
        _boxes_stack(B, u1 - 0.65, v0 + 0.2, 2, rng)
        _boxes_stack(B, u0 + 0.25, v1 - 0.75, 2, rng)
        if mode == "living":
            _boxes_stack(B, u1 - 0.75, v1 - 0.8, 2, rng)
        for k in range(3):
            B.box("paper", u0 + 0.18 + k * 0.55, u0 + 0.46 + k * 0.55, v0 + 0.2, v0 + 0.215, 0.28, 0.42)
    elif arch == "unynie":
        # пустота, таблетки, дневник, недопитые бутылки; шторы закрыты
        _table(B, u0 + 0.25, v0 + 0.25, 0.70, 0.45, top_mat="wood_d", leg_mat="wood_d", h=0.58)
        for k in range(5):
            B.box("paper", u0 + 0.30 + (k % 3) * 0.12, u0 + 0.37 + (k % 3) * 0.12, v0 + 0.32 + (k // 3) * 0.14, v0 + 0.40 + (k // 3) * 0.14, 0.60, 0.68)
        _bottles(B, [(u0 + 0.85, v0 + 0.35), (u0 + 0.97, v0 + 0.45)], rng, ("bottle_c", "bottle_b"))
        B.box("paper", u0 + 0.30, u0 + 0.52, v0 + 0.45, v0 + 0.62, 0.60, 0.612)
    elif arch == "babushka":
        # иконы в углу, лампадка, герань, ковёр, сервант с посудой
        _icons(B, u1 - 0.55, v1, 1.55, 2.45, u0, u1, v0, v1, rng)
        _plant(B, u0 + 0.35, v1 - 0.30, rng, flowers=True)
        _plant(B, u0 + 0.60, v1 - 0.32, rng, flowers=True)
        for k in range(4):
            B.box(rng.choice(["plastic_w", "paper", "enamel"]), u0 + 0.9 + k * 0.18, u0 + 1.04 + k * 0.18, v1 - 0.24, v1 - 0.10, 0.50, 0.62)
        if mode == "living":
            B.box("blanket_w", u0 + 0.25, u0 + 0.70, v0 + d - 2.15, v0 + d - 1.35, 0.46, 0.56)
    elif arch == "family":
        # игрушки, детские рисунки, разбросанные вещи
        for k in range(6):
            pu = u0 + 0.3 + rng.uniform(0, max(0.2, w - 1.0))
            pv = v0 + 0.3 + rng.uniform(0, max(0.2, d - 1.0))
            B.box(rng.choice(["toy_r", "toy_b", "toy_y", "plastic_w"]), pu, pu + rng.uniform(0.10, 0.22), pv, pv + rng.uniform(0.10, 0.20), 0.014, rng.uniform(0.06, 0.16))
        for k in range(4):
            B.box("paper", u0 + 0.25 + k * 0.32, u0 + 0.50 + k * 0.32, v1 - 0.035, v1 - 0.015, 1.30 + (k % 2) * 0.08, 1.58 + (k % 2) * 0.08)
    elif arch == "alkash":
        # бутылки, грязная посуда, продавленный диван/старый ТВ
        pts = [(u0 + 0.55 + rng.uniform(0, max(0.1, w - 1.2)), v0 + 0.25 + rng.uniform(0, max(0.1, d - 0.8))) for _ in range(5)]
        _bottles(B, pts, rng)
        for k in range(3):
            pu = u0 + 0.45 + k * 0.22
            B.box("glass", pu, pu + 0.12, v0 + 0.30, v0 + 0.42, 0.014, 0.10)
        B.box("paper", u0 + 0.8, u0 + 1.1, v0 + 0.28, v0 + 0.44, 0.014, 0.10)
    elif arch == "student":
        # книги/конспекты, коробки, ноутбук/ПК на столе
        _books_pile(B, u0 + 0.9, v0 + 0.25, rng.randint(3, 6), rng)
        _boxes_stack(B, u1 - 0.65, v0 + 0.20, 2, rng)
        B.box("appl_dark", u0 + 1.15, u0 + 1.60, v0 + 0.32, v0 + 0.50, 0.62, 0.65)
        B.box("tv_screen", u0 + 1.20, u0 + 1.55, v0 + 0.50, v0 + 0.512, 0.67, 0.90)
        for k in range(3):
            B.box("paper", u0 + 0.35 + k * 0.12, u0 + 0.50 + k * 0.12, v0 + 0.5, v0 + 0.75, 0.60, 0.615)
    elif arch == "svyashch":
        _icons(B, u1 - 0.60, v1, 1.45, 2.55, u0, u1, v0, v1, rng, bigger=True)
        _shelf(B, u0 + 0.12, v0 + 0.10, min(1.3, w - 0.4), 1.9, 0.30, "wood_d", rng, books=True)
        B.box("cloth_red", u0 + 0.9, u0 + 1.5, v0 + 0.3, v0 + 0.7, 0.012, 0.04)
    elif arch == "sluzh":
        # аккуратный быт: сервант с посудой, часы, книги, цветок
        _plant(B, u0 + 0.35, v1 - 0.30, rng)
        _shelf(B, u0 + 0.12, v0 + 0.10, min(1.1, w - 1.6), 1.75, 0.28, "wood_m", rng, books=True)
        for k in range(4):
            B.box(rng.choice(["plastic_w", "paper_y", "enamel"]), u0 + 0.9 + k * 0.16, u0 + 1.03 + k * 0.16, v0 + 0.25, v0 + 0.38, 0.52, 0.64)
    elif arch == "sovet":
        # советский инженер: чертежи, стеллаж, радиоприёмник
        _shelf(B, u0 + 0.12, v0 + 0.10, min(1.35, w - 0.4), 1.9, 0.30, "wood_m", rng, books=True)
        B.box("appl_dark", u0 + 1.0, u0 + 1.38, v0 + 0.30, v0 + 0.46, 0.62, 0.78)
        B.box("plastic_w", u0 + 1.06, u0 + 1.32, v0 + 0.46, v0 + 0.472, 0.66, 0.74)
        B.box("paper", u0 + 0.35, u0 + 0.85, v0 + 0.40, v0 + 0.68, 0.60, 0.612)
    elif arch == "odinokiy":
        _shelf(B, u0 + 0.12, v0 + 0.10, min(1.0, w - 1.6), 1.7, 0.28, "wood_d", rng, books=True)
        B.box("paper", u0 + 0.95, u0 + 1.2, v0 + 0.35, v0 + 0.52, 0.014, 0.10)
    elif arch == "gg":
        pass

    # общие мелочи на полу: тапки, газеты (если не разгром)
    if arch not in ("gnev", "unynie") and rng.random() < 0.6 and w > 2.6:
        B.box("paper", u0 + w * 0.5, u0 + w * 0.5 + 0.28, v0 + 0.22, v0 + 0.42, 0.014, 0.025)


def _mirror_wall(B, u, v, z0, z1, w, d=0.03):
    B.box("wood_d", u - 0.04, u + w + 0.04, v - 0.05, v, z0 - 0.04, z1 + 0.04)
    B.box("mirror", u, u + w, v - 0.064, v - 0.05, z0, z1)


def _icons(B, u, v, z0, z1, u0, u1, v0, v1, rng, bigger=False):
    # полка-уголок с иконами у фасадной стены
    B.box("wood_d", u - 0.35, u + 0.35, v - 0.08, v, z0 - 0.05, z0)
    n = 3 if bigger else 2
    for k in range(n):
        iu = u - 0.32 + k * 0.24
        B.box("icon", iu, iu + 0.20, v - 0.06, v - 0.03, z0, z0 + (0.34 if k == 0 else 0.28))
        B.box("icon_face", iu + 0.04, iu + 0.16, v - 0.068, v - 0.06, z0 + 0.07, z0 + 0.24)
        B.box("gold", iu - 0.01, iu + 0.21, v - 0.072, v - 0.066, z0 + 0.25, z0 + 0.29)
    # лампадка
    B.box("gold", u - 0.04, u + 0.04, v - 0.18, v - 0.08, z0 + 0.08, z0 + 0.20)
    B.box("lamp_w", u - 0.025, u + 0.025, v - 0.16, v - 0.095, z0 + 0.20, z0 + 0.27)


def _furnish_kitchen(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w = u1 - u0
    d = v1 - v0
    # плита и мойка у стены v0 (короткая сторона), холодильник у другой стены
    _stove(B, u0 + 0.10, v0 + 0.10)
    _kitchen_sink(B, u0 + 0.78, v0 + 0.10)
    # навесные шкафчики над мойкой/плитой
    B.box("wood_m", u0 + 0.10, u0 + 1.35, v0 + 0.02, v0 + 0.36, 1.50, 2.10)
    B.box("wood_d", u0 + 0.11, u0 + 1.34, v0 + 0.36, v0 + 0.37, 1.78, 1.80)
    # холодильник в углу у противоположной стены
    fz = u1 - 0.68
    _fridge(B, fz, v0 + 0.08)
    # стол и табуретки в центре/у окна нет окна — в глубине
    tw = min(1.0, w - 0.5)
    tu = u0 + 0.35
    tv = v1 - 0.95
    if tv < v0 + 0.85:
        tv = v0 + 0.95
    _table(B, tu, tv, tw, 0.62, top_mat=rng.choice(["wood_m", "wood_l"]), leg_mat="wood_d", h=0.75)
    _stool(B, tu + 0.05, tv - 0.42)
    _stool(B, tu + tw - 0.42, tv - 0.42)
    # скатерть/клеёнка
    if rng.random() < 0.6:
        B.box(rng.choice(["cloth_red", "cloth_beige", "plastic_w"]), tu + 0.02, tu + tw - 0.02, tv + 0.02, tv + 0.60, 0.75, 0.758)
    _ceiling_lamp(B, room, "lamp_off" if arch == "unynie" and rng.random() < 0.5 else "lamp_w")
    _radiator_room(B, u0 + 0.2 if w > 1.8 else u0 + 0.05, v0 + 0.02, 3, "u")

    # посуда/кастрюли на столе и полке
    for k in range(rng.randint(2, 4)):
        pu = tu + 0.12 + k * 0.16
        B.box(rng.choice(["plastic_w", "enamel", "chrome"]), pu, pu + 0.12, tv + 0.14 + (k % 2) * 0.14, tv + 0.28 + (k % 2) * 0.14, 0.758, 0.85 + (k % 3) * 0.03)
    # кастрюли/чайник на плите
    B.box("chrome", u0 + 0.16, u0 + 0.34, v0 + 0.16, v0 + 0.34, 0.885, 1.00)
    B.box("enamel", u0 + 0.40, u0 + 0.54, v0 + 0.38, v0 + 0.52, 0.885, 1.03)

    if arch == "chrev":
        # горы еды, пакеты, коробки, забитый стол
        for k in range(10):
            pu = u0 + 0.15 + rng.uniform(0, max(0.1, w - 0.45))
            pv = v0 + 0.15 + rng.uniform(0, max(0.1, d - 0.45))
            B.box(rng.choice(["food", "food_r", "cardboard", "plastic_w"]), pu, pu + rng.uniform(0.14, 0.30), pv, pv + rng.uniform(0.12, 0.26), 0.014, rng.uniform(0.07, 0.20))
        _bottles(B, [(u0 + 0.45, v1 - 0.30), (u0 + 0.62, v1 - 0.38), (u1 - 0.3, v1 - 0.35), (u1 - 0.45, v0 + 0.85)], rng, ("bottle_c", "bottle_b", "food_r"))
    elif arch == "alkash":
        _bottles(B, [(u0 + 0.30 + k * 0.13, v1 - 0.35) for k in range(4)], rng)
        B.box("glass", u0 + 0.75, u0 + 0.88, v1 - 0.42, v1 - 0.30, 0.014, 0.11)
    elif arch in ("babushka", "sovet", "sluzh"):
        # банки с крупами на полке, коробка с крупой
        for k in range(5):
            B.box(rng.choice(["plastic_w", "paper_y", "food"]), u0 + 0.12 + k * 0.12, u0 + 0.21 + k * 0.12, v0 + 0.05, v0 + 0.15, 2.12, 2.30)
    elif arch == "unynie":
        _bottles(B, [(u0 + 0.4, v0 + 0.8)], rng, ("bottle_c",))
        B.box("paper", u0 + 0.9, u0 + 1.15, v1 - 0.4, v1 - 0.2, 0.014, 0.03)
    elif arch == "family":
        for k in range(4):
            B.box(rng.choice(["toy_r", "toy_y", "plastic_w"]), u0 + 0.1 + k * 0.12, u0 + 0.2 + k * 0.12, v1 - 0.28, v1 - 0.16, 0.014, 0.10)
    elif arch == "gnev":
        B.box("enamel", u0 + 0.55, u0 + 0.75, v0 + 0.55, v0 + 0.72, 0.014, 0.08)
        _bottles(B, [(u0 + 0.85, v0 + 0.62)], rng)
    # банка/бутылка на подоконнике? кухня без окна — нет


def _furnish_bath(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w = u1 - u0
    # ванна вдоль дальней стены
    if v1 - v0 > 1.2:
        if w >= 1.55:
            _bath(B, u0 + 0.06, v1 - 0.78, "u")
            _toilet(B, u1 - 0.45, v0 + 0.10)
            # раковина у стены
            B.box("enamel", u0 + 0.05, u0 + 0.42, v0 + 0.05, v0 + 0.36, 0.0, 0.80)
            B.box("enamel", u0 + 0.06, u0 + 0.42, v0 + 0.06, v0 + 0.38, 0.80, 0.86)
            B.box("chrome", u0 + 0.20, u0 + 0.24, v0 + 0.04, v0 + 0.08, 0.86, 1.02)
            _mirror_wall(B, u0 + 0.06, v0 + 0.0, 1.15, 1.62, 0.32)
            # зеркало на стене v0? развернём на стене u0+... (плоскость XZ): отдельный бокс
            B.box("mirror", u0 + 0.02, u0 + 0.04, v0 + 0.08, v0 + 0.40, 1.15, 1.62)
            # полотенце/стиральная машина
            if rng.random() < 0.5 and w > 1.9:
                B.box("enamel", u1 - 0.48, u1 - 0.08, v1 - 0.55, v1 - 0.15, 0.0, 0.85)
        else:
            _bath(B, u0 + 0.04, v1 - 0.78, "u")
            _toilet(B, u1 - 0.42, v0 + 0.10)
    else:
        _bath(B, u0 + 0.04, v1 - 0.78, "u")
    _ceiling_lamp(B, room, "lamp_off" if arch == "unynie" and rng.random() < 0.5 else "lamp_c")
    B.box("cloth_red" if rng.random() < 0.5 else "cloth_beige", u0 + 0.5, u0 + 0.9, v0 + 0.02, v0 + 0.05, 0.9, 1.35)
    if arch == "gnev":
        B.box("glass", u0 + 0.3, u0 + 0.45, v0 + 0.5, v0 + 0.62, 0.014, 0.03)
    if arch == "blud":
        for k in range(3):
            B.box("lamp_w", u0 + 0.6 + k * 0.15, u0 + 0.68 + k * 0.15, v1 - 0.85, v1 - 0.75, 0.56, 0.66)


def _furnish_hall(B, ap, room, rng, arch, style, entry):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    # вешалка с одеждой на стене рядом со входом (не перекрывая проход)
    hu = u0 + 0.10 if (entry[0] - u0) > 0.55 else u1 - 0.75
    B.box("wood_d", hu, hu + 0.62, v0 + 0.02, v0 + 0.07, 1.72, 1.80)
    for k in range(4):
        B.box("chrome", hu + 0.06 + k * 0.14, hu + 0.09 + k * 0.14, v0 + 0.05, v0 + 0.12, 1.70, 1.74)
    coats = ["cloth_dark", "cloth_beige", "cloth_green", "cloth_red", "fab_blue"]
    for k in range(rng.randint(1, 3)):
        cw = rng.uniform(0.20, 0.28)
        cx = hu + 0.05 + k * 0.16
        B.box(rng.choice(coats), cx, cx + cw, v0 + 0.07, v0 + 0.22, 0.95 + rng.uniform(0, 0.15), 1.70)
    # обувница/тумба и обувь
    if w >= 1.6:
        su = u1 - 0.55 if abs(u1 - entry[1]) > 0.6 else u0 + 0.1
        B.box("wood_m", su, su + 0.50, v0 + 0.04, v0 + 0.36, 0.0, 0.44)
        B.box("wood_d", su, su + 0.50, v0 + 0.04, v0 + 0.36, 0.44, 0.47)
        for k in range(rng.randint(2, 4)):
            B.box("cloth_dark" if k % 2 else "wood_m", su + 0.06 + k * 0.10, su + 0.14 + k * 0.10, v0 + 0.10, v0 + 0.28, 0.47, 0.55)
    # зеркало в прихожей, если есть свободная стена
    if w >= 1.5:
        mu = u0 + 0.05
        B.box("wood_d", mu, mu + 0.42, v0 + 0.01, v0 + 0.035, 1.05, 1.72)
        B.box("mirror", mu + 0.03, mu + 0.39, v0 + 0.035, v0 + 0.045, 1.08, 1.69)
    # коврик у входа
    B.box(rng.choice(["rug_red", "rug_brown", "rug_green"]), u0 + 0.15, u1 - 0.15, v0 + 0.05, v0 + 0.55, 0.012, 0.024)
    _ceiling_lamp(B, room, "lamp_w" if rng.random() < 0.75 else "lamp_off")


def _furnish_corridor(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    # ковровая дорожка
    if rng.random() < 0.7:
        B.box(rng.choice(["rug_red", "rug_brown", "rug_blue"]), u0 + 0.15, u1 - 0.15, (v0 + v1) / 2 - 0.28, (v0 + v1) / 2 + 0.28, 0.012, 0.022)
    # вешалка/полка и хлам у стен
    _shelf(B, u0 + 0.8, v0 + 0.04, min(1.0, w * 0.35), 1.6, 0.25, "wood_d", rng, books=(arch in ("student", "sovet", "sluzh", "gg")))
    if arch in ("alchnost", "gg"):
        _boxes_stack(B, u1 - 0.7, v0 + 0.06, 2, rng)
    if arch == "alkash":
        _bottles(B, [(u0 + 0.5, v0 + 0.15), (u0 + 0.62, v0 + 0.22)], rng)
    if arch == "family":
        B.box("toy_b", u0 + 1.4, u0 + 1.66, v0 + 0.08, v0 + 0.22, 0.014, 0.16)
    _ceiling_lamp(B, {"u0": (u0 + u1) / 2 - 0.4, "u1": (u0 + u1) / 2 + 0.4, "v0": v0 + 0.3, "v1": v0 + 0.7}, "lamp_w" if rng.random() < 0.6 else "lamp_off")


def _furnish_storage(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    kind = room["kind"]
    if kind == "pantry":
        # кладовая-ниша: полки с банками
        for k in range(3):
            z = 0.25 + k * 0.55
            B.box("wood_m", u0 + 0.04, u0 + min(w - 0.08, 0.9), v0 + 0.05, v0 + 0.45, z, z + 0.04)
            for j in range(min(4, int((w - 0.1) / 0.16))):
                if rng.random() < 0.8:
                    B.box(rng.choice(["plastic_w", "paper_y", "food", "glass"]), u0 + 0.08 + j * 0.15, u0 + 0.20 + j * 0.15, v0 + 0.10, v0 + 0.30, z + 0.04, z + 0.20 + rng.uniform(0, 0.06))
    else:
        # кладовая/гардеробная: коробки, лыжи, банки, старая утварь
        _boxes_stack(B, u0 + 0.12, v0 + 0.10, rng.randint(1, 3), rng)
        _boxes_stack(B, u1 - 0.62, v1 - 0.62, rng.randint(1, 2), rng)
        if w > 1.7:
            B.box("wood_d", u0 + 0.12, u1 - 0.12, v0 + 0.05, v0 + 0.12, 1.9, 1.96)
            for k in range(rng.randint(1, 3)):
                B.box("cloth_dark" if k % 2 else "cloth_beige", u0 + 0.2 + k * 0.38, u0 + 0.52 + k * 0.38, v0 + 0.06, v0 + 0.12, 1.0, 1.90)
        if rng.random() < 0.6:
            B.box("wood_l", u0 + 0.3, u0 + 1.9 if w > 2.1 else u1 - 0.2, v1 - 0.25, v1 - 0.14, 0.014, 0.04)   # лыжи/доски
        _ceiling_lamp(B, room, "lamp_off" if rng.random() < 0.6 else "lamp_c")


def _furnish_hall2(B, ap, room, rng, arch, style):
    # продолжение прихожей (Т3): тапки, коврик, коробки
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    B.box(rng.choice(["rug_red", "rug_brown", "rug_green"]), u0 + 0.15, u1 - 0.15, v0 + 0.15, v0 + 0.65, 0.012, 0.024)
    if arch in ("alchnost",):
        _boxes_stack(B, u1 - 0.7, v0 + 0.05, 2, rng)
    elif arch == "family":
        B.box("toy_r", u0 + 0.5, u0 + 0.72, v0 + 0.10, v0 + 0.26, 0.014, 0.14)
    if rng.random() < 0.5:
        B.box("wood_d", u0 + 0.25, u0 + 0.42, v0 + 0.25, v0 + 0.42, 0.014, 0.07)
        B.box("wood_d", u0 + 0.46, u0 + 0.63, v0 + 0.25, v0 + 0.42, 0.014, 0.07)


def _door_leaf(B, entry):
    """Открытое дверное полотно внутрь прихожей (все двери квартир открыты — можно войти в любую)."""
    e0, e1 = entry
    B.box("wood_m", e0, e0 + 0.045, 0.025, 0.90, 0.02, 2.02)
    B.box("chrome", e0 + 0.045, e0 + 0.075, 0.78, 0.82, 1.00, 1.08)


def _build_apartment(col, n, z0, ap, M, idx_floor):
    rng = random.Random(n * 100003 + (ap["idx"] + 1) * 7919 + (0 if ap["side"] == "N" else 409))
    arch = _pick_archetype(n, rng, ap)
    wall_keys = {
        "wall_liv": rng.choice(["wp_gg", "wp_soviet", "wp_blue", "wp_red", "wp_yellow"]),
        "wall_kit": rng.choice(["kit_a", "kit_b", "kit_c"]),
        "wall_bath": "tile",
        "wall_hall": rng.choice(["hall_a", "hall_b", "hall_c"]),
        "wall_corr": rng.choice(["hall_a", "hall_b", "hall_c", "corr_a"]),
    }
    style = {"kitchen_tile": rng.random() < 0.3}
    B = _AptBuilder(ap, z0)
    # стены квартиры
    for (matkey, (u0, u1, v0, v1, h0, h1)) in ap["walls"]:
        B.box(wall_keys.get(matkey, matkey), u0, u1, v0, v1, h0, h1)
    _inner_floor_overlay(B, ap, style)
    # отделка фасадной стены и стен у границ квартиры
    for ri, r in enumerate(ap["rooms"]):
        kind = r["kind"]
        if kind == "bath":
            fm = "tile"
        elif kind in ("kitchen", "hall", "hall2", "corridor", "storage", "pantry"):
            fm = wall_keys["wall_kit"] if kind == "kitchen" else wall_keys["wall_corr"]
        else:
            fm = wall_keys["wall_liv"]
        if abs(r["v1"] - D_OUT) < 0.02:
            _overlay_facade(B, r, fm)
        _overlay_side(B, ap, r, fm, 0)
        _overlay_side(B, ap, r, fm, 1)
    # мебель
    living_idx = 0
    for ri, r in enumerate(ap["rooms"]):
        kind = r["kind"]
        if ap.get("is_gg") and kind == "living" and r["u0"] >= ap["w"] - 4.6:
            continue   # комната ГГ — рисуется room_gg
        if kind == "living":
            living_idx += 1
            _furnish_living(B, ap, r, rng, arch, style, living_idx)
        elif kind == "kitchen":
            _furnish_kitchen(B, ap, r, rng, arch, style)
        elif kind == "bath":
            _furnish_bath(B, ap, r, rng, arch, style)
        elif kind == "hall":
            _furnish_hall(B, ap, r, rng, arch, style, ap["entry_local"])
        elif kind == "hall2":
            _furnish_hall2(B, ap, r, rng, arch, style)
        elif kind == "corridor":
            _furnish_corridor(B, ap, r, rng, arch, style)
        elif kind in ("storage", "pantry"):
            _furnish_storage(B, ap, r, rng, arch, style)
    if not ap.get("is_gg"):
        _door_leaf(B, ap["entry_local"])
    else:
        _door_leaf(B, ap["entry_local"])
    name = "Кв_%d_%s_%02d" % (n, ap["side"], ap["idx"])
    obj = B.flush(col, name, M)
    return obj, arch


def build_floor_interiors(col, n, z0, plan):
    M = _mats()
    built = 0
    for ap in plan:
        obj, arch = _build_apartment(col, n, z0, ap, M, 0)
        if obj is not None:
            built += 1
    print("Этаж %d: квартир с интерьерами — %d" % (n, built))
