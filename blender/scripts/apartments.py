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

# ============================ ПЛАН ЭТАЖА (5 подъездов × 3 квартиры) ============================
# Дом разделён на N_SEC = 5 секций-подъездов (см. house_gen: CORES / WINGS). В каждой секции k:
#   * юг (к улице): одна большая 3-комн. квартира на всё крыло (T4 / T2; у квартиры ГГ — T4GG с комнатой 4.577 м);
#   * север (во двор): две компактные квартиры в крыле — 1-комн. «малосемейка» T6 и 2-комн. «малогабаритка» T7
#     (всегда разные в паре; на разных этажах/секциях чередуются).
# Слоты: S — idx 0..4 (по секциям), N — idx 0..9 (2*sec + 0/1). Нумерация сквозная по этажам:
#   этаж f, секция k: (f-1)*15 + k*3 + {1: N-левая, 2: S-большая, 3: N-правая}.
#   № 77 = 6-й этаж, секция 0 (подъезд 1), №2 — квартира ГГ.
_CANON_FLOORS = (1,)


def _hg():
    import house_gen as hg
    return hg


def _floor_plan_tpl(n):
    """Шаблоны по слотам этажа n: возвращает (tpl_N[10], tpl_S[5]). Детерминированно от этажа."""
    hg = _hg()
    rnd = random.Random(7717 + n * 131)
    # --- юг: большие 3-комн. квартиры ---
    s_tpl = [("T4", "T2", "T4", "T2", "T4"), ("T2", "T4", "T2", "T4", "T2")][(n - 1) % 2]
    s_tpl = list(s_tpl)
    if n not in _CANON_FLOORS:
        rnd.shuffle(s_tpl)
        # не повторяем прошлый этаж в той же секции
        prev = _floor_plan_tpl(n - 1)[1]
        for _try in range(8):
            if all(s_tpl[k] != prev[k] for k in range(5)):
                break
            rnd.shuffle(s_tpl)
    if n == hg.GG_FLOOR:
        s_tpl[0] = "T4GG"                # квартира № 77 — большая южная в подъезде 1
    # --- север: пары компактных (T6 1-комн. + T7 2-комн.) ---
    n_tpl = []
    for k in range(5):
        if (k + n) % 2 == 0:
            n_tpl += ["T6", "T7"]
        else:
            n_tpl += ["T7", "T6"]
    if n not in _CANON_FLOORS:
        prev = _floor_plan_tpl(n - 1)[0]
        rnd.shuffle(spins := [(0, k) for k in range(5)])
        for (_, k) in spins:
            if n_tpl[2 * k] == prev[2 * k]:
                n_tpl[2 * k], n_tpl[2 * k + 1] = n_tpl[2 * k + 1], n_tpl[2 * k]
    return n_tpl, s_tpl


def _floor_nom(n):
    """Сетка крыльев секций: S-слоты (большие кв.) — во всю ширину крыла; N-слоты (пары малых) — с лёгким гулянием ширины."""
    hg = _hg()
    n_tpl, s_tpl = _floor_plan_tpl(n)
    rnd = random.Random(313 + n * 59)
    nom_n, nom_s = [], []
    for k in range(hg.N_SEC):
        w0, w1 = hg.WINGS[k]
        ww = w1 - w0
        nom_s.append({"tpl": s_tpl[k], "w": ww, "x0": w0, "x1": w1})
        d = 0.0 if n in _CANON_FLOORS else rnd.uniform(-0.12, 0.12)
        wl = (ww - hg.T_PART) / 2.0 + d
        nom_n.append({"tpl": n_tpl[2 * k], "w": wl, "x0": w0, "x1": w0 + wl})
        x1 = w0 + wl + hg.T_PART
        nom_n.append({"tpl": n_tpl[2 * k + 1], "w": w1 - x1, "x0": x1, "x1": w1})
    return nom_n, nom_s


def floor_grid(n=1):
    """Сетка квартир по X для этажа n: x0,x1 (чистые границы), w, tpl, idx, side, sec."""
    hg = _hg()
    nom_n, nom_s = _floor_nom(n)
    grid = {"N": [], "S": []}
    for i, a in enumerate(nom_s):
        grid["S"].append({"side": "S", "idx": i, "sec": i, "tpl": a["tpl"], "x0": a["x0"], "x1": a["x1"], "w": a["w"]})
    for i, a in enumerate(nom_n):
        grid["N"].append({"side": "N", "idx": i, "sec": i // 2, "tpl": a["tpl"], "x0": a["x0"], "x1": a["x1"], "w": a["w"]})
    return grid


def free_corridor_span(side, n=1, wing=None):
    """Самый широкий свободный от дверей участок стены коридора этажа n (в пределах одного крыла): (центр_x, ширина).
    wing — номер крыла 0..4 (если None — ищем по всем крыльям)."""
    hg = _hg()
    arr = floor_grid(n)[side]
    best = (None, 0.0)
    for k in range(hg.N_SEC):
        if wing is not None and k != wing:
            continue
        wx0, wx1 = hg.WINGS[k]
        doors = []
        for a in arr:
            if a["sec"] != k:
                continue
            e0, e1 = _entry_global(a)
            doors.append((e0 - 0.28, e1 + 0.28))
        doors.sort()
        cur = wx0 + 0.30
        end = wx1 - 0.30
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
    if tpl in ("T6", "T7"):
        return (w / 2.0 - 0.475, w / 2.0 + 0.475)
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


# ---------- шаблоны планировок (параметризованы шириной w и rng: пропорции комнат «как в жизни», но разные) ----------
def _t1(w, rng):
    """2-комн. распашонка: прихожая по центру, кухня и санузел по сторонам, 2 комнаты у фасада."""
    t, vs, vo, D = T_INT, V_IN, V_OUT, D_OUT
    hw_ = rng.choice([1.70, 1.80, 1.90])
    bs = rng.choice([1.78, 1.90, 2.02])            # глубина санузла (за ним кладовая)
    a = (w - hw_) / 2.0
    uc = a + hw_ / 2.0
    lu = a - t
    rx = a + hw_ + t
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", 0, lu, 0, vs),
             _r("bath", rx, w, 0, bs), _r("storage", rx, w, bs + t, vs),
             _r("living", 0, uc - t / 2, vo, D), _r("living", uc + t / 2, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.2, 2.1)])
    walls += vw("wall_liv", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.4), (2.4, 3.2)])
    walls += hw("wall_bath", rx, w, bs, bs + t)
    walls += hw("wall_liv", 0, w, vs, vo, [(a + 0.05, a + 0.85), (a + 0.95, a + 1.75)])
    walls += vw("wall_liv", uc - t / 2, uc + t / 2, vo, D)
    doors = [("v", -0.10, 0.0, a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475),
             ("u", a - t, a, 1.2, 2.1),
             ("u", a + hw_, a + hw_ + t, 0.5, 1.4),
             ("u", a + hw_, a + hw_ + t, 2.4, 3.2),
             ("v", vs, vo, a + 0.05, a + 0.85),
             ("v", vs, vo, a + 0.95, a + 1.75)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475)}


def _t2(w, rng):
    """3-комн. распашонка: большая комната + две смежные (проходная) + кухня с кладовкой."""
    t, vs, vo, D = T_INT, V_IN, V_OUT, D_OUT
    hw_ = rng.choice([1.70, 1.80, 1.90])
    bs = rng.choice([1.78, 1.90, 2.02])
    a = (w - hw_) / 2.0
    uc = a + hw_ / 2.0
    LW = a - t
    kw = min(rng.uniform(2.20, 2.75), LW - 0.85)
    k0, k1 = a - t - kw, a - t
    p1 = k0 - t
    rx = a + hw_ + t
    mid = (uc + t / 2) + (w - (uc + t / 2)) * rng.uniform(0.44, 0.56)
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", k0, k1, 0, vs), _r("pantry", 0, p1, 0, vs),
             _r("bath", rx, w, 0, bs), _r("storage", rx, w, bs + t, vs),
             _r("living", 0, uc - t / 2, vo, D), _r("living", uc + t / 2, mid - t / 2, vo, D),
             _r("living", mid + t / 2, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.2, 2.1)])
    walls += vw("wall_kit", k0 - t, k0, 0, vs, [(0.7, 1.5)])
    walls += vw("wall_liv", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.4), (2.4, 3.2)])
    walls += hw("wall_bath", rx, w, bs, bs + t)
    walls += hw("wall_liv", 0, w, vs, vo, [(a + 0.05, a + 0.85), (a + 0.95, a + 1.75)])
    walls += vw("wall_liv", uc - t / 2, uc + t / 2, vo, D)
    walls += vw("wall_liv", mid - t / 2, mid + t / 2, vo, D, [(5.0, 5.9)])
    doors = [("v", -0.10, 0.0, a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475),
             ("u", a - t, a, 1.2, 2.1),
             ("u", k0 - t, k0, 0.7, 1.5),
             ("u", a + hw_, a + hw_ + t, 0.5, 1.4),
             ("u", a + hw_, a + hw_ + t, 2.4, 3.2),
             ("v", vs, vo, a + 0.05, a + 0.85),
             ("v", vs, vo, a + 0.95, a + 1.75),
             ("u", mid - t / 2, mid + t / 2, 5.0, 5.9)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (a + hw_ / 2 - 0.475, a + hw_ / 2 + 0.475)}


def _t3(w, rng):
    """2-комн. линейная: Г-образная прихожая, кухня/санузел/кладовая в глубине, проходная комната."""
    t, vs, vo, D = T_INT, V_IN, V_OUT, D_OUT
    hv = rng.choice([1.55, 1.62, 1.70])            # ширина прихожей у входа (вход 0.50..1.45)
    hh = rng.choice([1.08, 1.15, 1.24])            # глубина Г-образного коридора
    bw = rng.uniform(1.30, 1.42)                   # ширина санузла
    vin = hh + t
    zone = w - hv - t
    kw = min(rng.uniform(1.95, 2.45), max(1.90, zone - bw - t - 0.80))
    k0, k1 = hv + t, hv + t + kw
    b0 = k1 + t
    b1 = b0 + bw
    s0 = b1 + t
    um = rng.uniform(0.46, 0.58) * w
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
    doors = [("v", -0.10, 0.0, 0.50, 1.45),
             ("v", hh, vin, k0 + 0.15, k0 + 0.95),
             ("v", hh, vin, b0 + 0.20, b0 + 1.00),
             ("v", hh, vin, s0 + 0.20, s0 + 1.00),
             ("v", vs, vo, 0.35, 1.25),
             ("u", um - t / 2, um + t / 2, 5.0, 5.9)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (0.50, 1.45)}


def _t4(w, rng, gg=False):
    """3-комн. с внутренним коридором: прихожая, кухня, ванная, кладовая; коридор к трём комнатам.
    gg=True — квартира ГГ (№ 77) в широком крыле: правая комната ровно 4.577 м под room_gg, две другие — поровну."""
    t = T_INT
    h1 = rng.choice([2.06, 2.15, 2.24])            # ширина прихожей (вход 0.55..1.50)
    k0 = h1 + t
    bw = rng.uniform(1.32, 1.48)                   # ширина ванной
    kw = min(rng.uniform(2.55, 3.10), w - k0 - bw - 0.20 - 1.15)
    k1 = k0 + kw
    b0, b1 = k1 + t, k1 + t + bw
    p0 = b1 + t
    v_in0, v_in1, vs, vo, D = 0.0, 2.20, V_IN, V_OUT, D_OUT
    v_c1 = rng.choice([2.26, 2.32, 2.40])          # глубина коридора 1.20..1.34 м
    if gg:
        rem = w - 4.577 - 2 * t
        r1a, r1b = 0.0, rem / 2.0
        r2a, r2b = r1b + t, r1b + t + rem / 2.0
        r3a, r3b = w - 4.577, w
    else:
        f1 = rng.uniform(0.295, 0.335)
        f2 = rng.uniform(0.32, 0.36)
        r1a, r1b = 0.0, w * f1
        r2a, r2b = r1b + t, r1b + t + w * f2
        r3a, r3b = r2b + t, w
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
    doors = [("v", -0.10, 0.0, 0.55, 1.50),
             ("v", v_in1, v_c1, 0.55, 1.85),
             ("v", v_in1, v_c1, k0 + 0.25, k0 + 1.15),
             ("v", v_in1, v_c1, b0 + 0.20, b0 + 1.05),
             ("v", v_in1, v_c1, p0 + 0.25, p0 + 1.05),
             ("v", vs, vo, c1 - 0.45, c1 + 0.45),
             ("v", vs, vo, c2 - 0.45, c2 + 0.45),
             ("v", vs, vo, c3 - 0.45, c3 + 0.45)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (0.55, 1.50)}


def _t5(w, rng=None, gg=False):
    """2-комн. с внутренним коридором. gg=True — квартира ГГ (фиксированная геометрия, правая комната 4.577 м)."""
    t = T_INT
    h1 = 2.15
    k0 = h1 + t
    vs, vo, D = V_IN, V_OUT, D_OUT
    if gg:
        kw = min(2.7, max(2.2, 0.33 * w))
        k1 = k0 + kw
        b0, b1 = k1 + t, k1 + t + 1.35
        p0 = b1 + t
        rooms = [_r("hall", 0, h1, 0, 2.20), _r("kitchen", k0, k1, 0, 2.20),
                 _r("bath", b0, b1, 0, 2.20), _r("storage", p0, w, 0, 2.20),
                 _r("corridor", 0, w, 2.30, vs)]
        u2 = w - 4.577
        cL = (0.0 + (u2 - t)) / 2.0
        rooms += [_r("living", 0, u2 - t, vo, D), _r("living", u2, w, vo, D)]
        walls = hw("wall_liv", 0, w, vs, vo, [(cL - 0.45, cL + 0.45), (w - 1.5, w - 0.55)])
        walls += vw("wall_liv", u2 - t, u2, vo, D)
        walls += vw("wall_kit", h1, k0, 0, 2.20)
        walls += vw("wall_kit", k1, b0, 0, 2.20)
        walls += vw("wall_bath", b1, p0, 0, 2.20)
        walls += hw("wall_liv", 0, w, 2.20, 2.30, [(0.55, 1.85), (k0 + 0.25, k0 + 1.15),
                                                    (b0 + 0.20, b0 + 1.05), (p0 + 0.25, p0 + 1.05)])
        doors = [("v", -0.10, 0.0, 0.55, 1.50),
                 ("v", 2.20, 2.30, 0.55, 1.85),
                 ("v", 2.20, 2.30, k0 + 0.25, k0 + 1.15),
                 ("v", 2.20, 2.30, b0 + 0.20, b0 + 1.05),
                 ("v", 2.20, 2.30, p0 + 0.25, p0 + 1.05),
                 ("v", vs, vo, cL - 0.45, cL + 0.45), ("v", vs, vo, w - 1.5, w - 0.55)]
        return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (0.55, 1.50)}
    if rng is None:
        rng = random.Random(1)
    h1 = rng.choice([2.06, 2.16, 2.24])
    k0 = h1 + t
    bw = rng.uniform(1.25, 1.45)
    kw = min(rng.uniform(2.20, 2.75), max(1.95, w - k0 - bw - 0.20 - 1.15))
    k1 = k0 + kw
    b0, b1 = k1 + t, k1 + t + bw
    p0 = b1 + t
    v_c = rng.choice([2.26, 2.30, 2.36])          # глубина коридора 1.24..1.34 м
    c0 = v_c - t
    rooms = [_r("hall", 0, h1, 0, c0), _r("kitchen", k0, k1, 0, c0),
             _r("bath", b0, b1, 0, c0), _r("storage", p0, w, 0, c0),
             _r("corridor", 0, w, v_c, vs)]
    um = rng.uniform(0.46, 0.58) * w
    cL = (0.0 + (um - t / 2)) / 2.0
    cR = ((um + t / 2) + w) / 2.0
    rooms += [_r("living", 0, um - t / 2, vo, D), _r("living", um + t / 2, w, vo, D)]
    walls = hw("wall_liv", 0, w, vs, vo, [(cL - 0.45, cL + 0.45), (cR - 0.45, cR + 0.45)])
    walls += vw("wall_liv", um - t / 2, um + t / 2, vo, D)
    walls += vw("wall_kit", h1, k0, 0, c0)
    walls += vw("wall_kit", k1, b0, 0, c0)
    walls += vw("wall_bath", b1, p0, 0, c0)
    walls += hw("wall_liv", 0, w, c0, v_c, [(0.55, 1.85), (k0 + 0.25, k0 + 1.15),
                                             (b0 + 0.20, b0 + 1.05), (p0 + 0.25, p0 + 1.05)])
    doors = [("v", -0.10, 0.0, 0.55, 1.50),
             ("v", c0, v_c, 0.55, 1.85),
             ("v", c0, v_c, k0 + 0.25, k0 + 1.15),
             ("v", c0, v_c, b0 + 0.20, b0 + 1.05),
             ("v", c0, v_c, p0 + 0.25, p0 + 1.05),
             ("v", vs, vo, cL - 0.45, cL + 0.45), ("v", vs, vo, cR - 0.45, cR + 0.45)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (0.55, 1.50)}


def _t6(w, rng):
    """1-комн. «малосемейка» (север крыла, ~5.85 м): прихожая по центру, кухня слева, санузел и кладовая справа,
    одна большая жилая комната во всю ширину у фасада."""
    t, vs, vo, D = T_INT, V_IN, V_OUT, D_OUT
    hw_ = 1.45
    a = (w - hw_) / 2.0
    bs = rng.choice([1.75, 1.85, 1.95])            # глубина санузла (за ним кладовая)
    uc = w / 2.0
    lu = a - t
    rx = a + hw_ + t
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", 0, lu, 0, vs),
             _r("bath", rx, w, 0, bs), _r("storage", rx, w, bs + t, vs),
             _r("living", 0, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.3, 2.2)])
    walls += vw("wall_bath", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.25), (2.3, 3.1)])
    walls += hw("wall_bath", rx, w, bs, bs + t)
    walls += hw("wall_liv", 0, w, vs, vo, [(uc - 0.475, uc + 0.475)])
    doors = [("v", -0.10, 0.0, uc - 0.475, uc + 0.475),
             ("u", a - t, a, 1.3, 2.2),
             ("u", a + hw_, a + hw_ + t, 0.5, 1.25),
             ("u", a + hw_, a + hw_ + t, 2.3, 3.1),
             ("v", vs, vo, uc - 0.475, uc + 0.475)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (uc - 0.475, uc + 0.475)}


def _t7(w, rng):
    """2-комн. «малогабаритка» (север крыла, ~5.85 м): прихожая по центру, кухня слева, санузел и кладовая справа,
    две комнаты у фасада (вторая — проходная)."""
    t, vs, vo, D = T_INT, V_IN, V_OUT, D_OUT
    hw_ = 1.80
    a = (w - hw_) / 2.0
    bs = rng.choice([1.75, 1.85, 1.95])
    uc = w * 0.54
    lu = a - t
    rx = a + hw_ + t
    rooms = [_r("hall", a, a + hw_, 0, vs), _r("kitchen", 0, lu, 0, vs),
             _r("bath", rx, w, 0, bs), _r("storage", rx, w, bs + t, vs),
             _r("living", 0, uc - t / 2, vo, D), _r("living", uc + t / 2, w, vo, D)]
    walls = vw("wall_kit", a - t, a, 0, vs, [(1.3, 2.2)])
    walls += vw("wall_bath", a + hw_, a + hw_ + t, 0, vs, [(0.5, 1.25), (2.3, 3.1)])
    walls += hw("wall_bath", rx, w, bs, bs + t)
    walls += hw("wall_liv", 0, w, vs, vo, [(a + 0.06, a + 0.92)])
    walls += vw("wall_liv", uc - t / 2, uc + t / 2, vo, D, [(5.0, 5.9)])
    doors = [("v", -0.10, 0.0, w / 2 - 0.475, w / 2 + 0.475),
             ("u", a - t, a, 1.3, 2.2),
             ("u", a + hw_, a + hw_ + t, 0.5, 1.25),
             ("u", a + hw_, a + hw_ + t, 2.3, 3.1),
             ("v", vs, vo, a + 0.06, a + 0.92),
             ("u", uc - t / 2, uc + t / 2, 5.0, 5.9)]
    return {"walls": walls, "rooms": rooms, "doors": doors, "entry": (w / 2 - 0.475, w / 2 + 0.475)}


def _tpl(tpl, w, seed=0):
    rng = random.Random(seed * 7919 + 13)
    if tpl == "T1":
        d = _t1(w, rng)
    elif tpl == "T2":
        d = _t2(w, rng)
    elif tpl == "T3":
        d = _t3(w, rng)
    elif tpl == "T4":
        d = _t4(w, rng)
    elif tpl == "T4GG":
        d = _t4(w, rng, gg=True)
    elif tpl == "T6":
        d = _t6(w, rng)
    elif tpl == "T7":
        d = _t7(w, rng)
    elif tpl == "T5GG":
        d = _t5(w, None, gg=True)
    else:
        d = _t5(w, rng, gg=False)
    d["windows"] = _auto_windows(d["rooms"])
    return d


def apt_number(floor, sec, side, idx):
    """Сквозная нумерация по этажам: на этаже 15 квартир (по 3 на подъезд-секцию, слева направо).
    В секции: №1 — северная левая малая, №2 — южная большая (в секции 0 на 6-м этаже это квартира ГГ № 77),
    №3 — северная правая малая."""
    if side == "S":
        off = 2
    else:
        off = 1 if (idx % 2) == 0 else 3
    return (floor - 1) * 15 + sec * 3 + off


def _room_doors(ap, r):
    """Дверные проёмы, выходящие в комнату r: {"W"/"E": [(v0,v1)...], "S"/"N": [(u0,u1)...]}."""
    U0, U1, V0, V1 = r["u0"], r["u1"], r["v0"], r["v1"]
    out = {"W": [], "E": [], "S": [], "N": []}
    for (orient, w0, w1, a0, a1) in ap.get("doors", ()):
        if orient == "u":
            lo, hi = max(a0, V0), min(a1, V1)
            if hi - lo > 0.12:
                if abs(w0 - U0) < 0.12 or abs(w1 - U0) < 0.12:
                    out["W"].append((lo, hi))
                if abs(w0 - U1) < 0.12 or abs(w1 - U1) < 0.12:
                    out["E"].append((lo, hi))
        else:
            lo, hi = max(a0, U0), min(a1, U1)
            if hi - lo > 0.12:
                if abs(w0 - V0) < 0.12 or abs(w1 - V0) < 0.12:
                    out["S"].append((lo, hi))
                if abs(w0 - V1) < 0.12 or abs(w1 - V1) < 0.12:
                    out["N"].append((lo, hi))
    return out


def plan_floor(n):
    hg = _hg()
    grid = floor_grid(n)
    plan = []
    for side in ("N", "S"):
        for spec in grid[side]:
            seed = n * 1000 + (0 if side == "N" else 500) + spec["sec"] * 53 + (0 if side == "S" else (spec["idx"] % 2) * 211)
            d = _tpl(spec["tpl"], spec["w"], seed)
            rooms = [dict(r) for r in d["rooms"]]
            apt = {"floor": n, "side": side, "idx": spec["idx"], "sec": spec["sec"], "tpl": spec["tpl"],
                   "x0": spec["x0"], "x1": spec["x1"], "w": spec["w"], "rooms": rooms,
                   "walls": d["walls"], "doors": d.get("doors", []), "windows": [],
                   "is_gg": (n == hg.GG_FLOOR and side == "S" and spec["sec"] == 0)}
            wi = 0
            for (uc, ri) in d["windows"]:
                apt["windows"].append({"xa": spec["x0"] + uc - WIN_W / 2.0, "xb": spec["x0"] + uc + WIN_W / 2.0,
                                       "wi": wi, "room": ri, "uc": uc})
                rooms[ri].setdefault("win", []).append(uc)
                wi += 1
            e = _entry_local(spec["tpl"], spec["w"])
            apt["entry"] = (spec["x0"] + e[0], spec["x0"] + e[1])
            apt["entry_local"] = e
            num = apt_number(n, spec["sec"], side, spec["idx"])
            apt["num"] = num
            for r in rooms:
                r["doors"] = _room_doors(apt, r)
            for ri_, r in enumerate(rooms):
                r["ri"] = ri_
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
    def __init__(self, ap, z0, dry=False):
        self.ap = ap
        self.z0 = z0
        self.dry = dry
        self.b = {}
        self.lamps = []      # (room kind, material, uc, vc, room index) — потолочные лампы
        self.tvs = []        # экраны телевизоров (интерактивные, рисуются в Godot)
        self.radios = []     # шкалы радиоприёмников

    def box(self, mat, u0, u1, v0, v1, h0, h1):
        if self.dry:
            return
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
        if self.dry:
            return None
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
    # экран — отдельная интерактивная деталь (создаётся в Godot по fixtures); здесь только запись
    B.tvs.append({"u": u0 + 0.10 + (w - 0.06) / 2.0, "v": v0 + 0.426, "h": 0.77,
                  "w": w - 0.06, "ht": 0.30, "on": bool(screen_on)})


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


def _bath(B, u0, v0, along="u", length=1.68):
    """Ванна (коробка с тёмной чашей сверху); length — длина вдоль стены."""
    if along == "u":
        B.box("enamel", u0, u0 + length, v0, v0 + 0.74, 0, 0.56)
        B.box("hall_c", u0 + 0.12, u0 + length - 0.12, v0 + 0.10, v0 + 0.64, 0.50, 0.562)
        B.box("chrome", u0 + length - 0.10, u0 + length - 0.04, v0 + 0.30, v0 + 0.36, 0.56, 0.74)
    else:
        B.box("enamel", u0, u0 + 0.74, v0, v0 + length, 0, 0.56)
        B.box("hall_c", u0 + 0.10, u0 + 0.64, v0 + 0.12, v0 + length - 0.12, 0.50, 0.562)
        B.box("chrome", u0 + 0.30, u0 + 0.36, v0 + length - 0.10, v0 + length - 0.04, 0.56, 0.74)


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
    # плафоны жилых комнат и прихожих рисует Godot (их можно включать/выключать по выключателю);
    # в статичном меше — только патрон; для кухни/ванной/кладовой/коридора плафон остаётся здесь
    if room.get("kind") not in ("living", "hall"):
        B.box(mat, uc - 0.20, uc + 0.20, vc - 0.20, vc + 0.20, 2.52, 2.66)
    B.lamps.append((room.get("kind", ""), mat, uc, vc, room.get("ri", -1)))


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


def _bottles(B, pts, rng, kinds=("bottle_g", "bottle_b", "bottle_c"), z=0.0):
    for (u, v) in pts:
        m = rng.choice(kinds)
        B.box(m, u, u + 0.07, v, v + 0.07, z, z + 0.24)
        B.box(m, u + 0.02, u + 0.05, v + 0.02, v + 0.05, z + 0.24, z + 0.31)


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


def _overlay_room(B, ap, room, mat):
    """Обои жилой комнаты по всему периметру (слой 0.014 м поверх стен) с проёмами под окна и двери.
    Позволяет сделать обои в каждой комнате своими (в одной квартире — разные комнаты)."""
    T = 0.014
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    dr = room.get("doors", {})

    def strip(ua, ub, va, vb, z0, z1):
        if ub - ua > 1e-4 and vb - va > 1e-4 and z1 - z0 > 1e-4:
            B.box(mat, ua, ub, va, vb, z0, z1)

    def wall_along_u(ua, ub, va, vb, ops):
        # стена в плоскости U (толщина по V), проёмы ops=[(o0,o1,top)] вдоль U
        cur = ua
        for (o0, o1, top) in sorted(ops):
            o0, o1 = max(ua, o0), min(ub, o1)
            if o1 <= cur + 1e-5:
                continue
            if o0 > cur + 1e-5:
                strip(cur, o0, va, vb, 0.0, Z_WALL)
            strip(o0, o1, va, vb, top, Z_WALL)
            cur = max(cur, o1)
        if cur < ub - 1e-5:
            strip(cur, ub, va, vb, 0.0, Z_WALL)

    def wall_along_v(va, vb, ua, ub, ops):
        cur = va
        for (o0, o1, top) in sorted(ops):
            o0, o1 = max(va, o0), min(vb, o1)
            if o1 <= cur + 1e-5:
                continue
            if o0 > cur + 1e-5:
                strip(ua, ub, cur, o0, 0.0, Z_WALL)
            strip(ua, ub, o0, o1, top, Z_WALL)
            cur = max(cur, o1)
        if cur < vb - 1e-5:
            strip(ua, ub, cur, vb, 0.0, Z_WALL)

    # W / E / S — двери на всю высоту проёма (сверху перемычка)
    wall_along_v(v0, v1, u0, u0 + T, [(a, b, DOOR_H) for (a, b) in dr.get("W", ())])
    wall_along_v(v0, v1, u1 - T, u1, [(a, b, DOOR_H) for (a, b) in dr.get("E", ())])
    wall_along_u(u0, u1, v0, v0 + T, [(a, b, DOOR_H) for (a, b) in dr.get("S", ())])
    # N (фасад): двери (если есть) + окна с подоконной и надоконной частью
    cur = u0
    cuts = []
    for (a, b) in dr.get("N", ()):
        cuts.append((a, b, "door"))
    for uc in (room.get("win") or []):
        cuts.append((uc - WIN_W / 2.0, uc + WIN_W / 2.0, "win"))
    cuts.sort(key=lambda c: c[0])
    for (a, b, kind_) in cuts:
        a, b = max(u0, a), min(u1, b)
        if b <= cur + 1e-5:
            continue
        if a > cur + 1e-5:
            strip(cur, a, v1 - T, v1, 0.0, Z_WALL)
        if kind_ == "door":
            strip(a, b, v1 - T, v1, DOOR_H, Z_WALL)
        else:
            strip(a, b, v1 - T, v1, 0.0, WIN_SILL - 0.01)
            strip(a, b, v1 - T, v1, WIN_SILL + WIN_H + 0.01, Z_WALL)
        cur = max(cur, b)
    if cur < u1 - 1e-5:
        strip(cur, u1, v1 - T, v1, 0.0, Z_WALL)


# ============================ РАЗМЕЩЕНИЕ (двери и окна) ============================
def _free_spans(lo, hi, blocks, pad=0.08):
    """Свободные интервалы [a,b] в [lo,hi] вне blocks=[(a,b),...] (с запасом pad с каждой стороны)."""
    res = []
    cur = lo
    for (a, b) in sorted(blocks):
        a2, b2 = max(lo, a - pad), min(hi, b + pad)
        if a2 > cur + 1e-6:
            res.append((cur, a2))
        cur = max(cur, b2)
    if cur < hi - 1e-6:
        res.append((cur, hi))
    return res


def _near_room_door(room, ua, ub, va, vb, depth=1.02):
    """Попадает ли прямоугольник [ua..ub]×[va..vb] в зону открывания двери комнаты (глубиной depth от стены)."""
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    for side, arr in room.get("doors", {}).items():
        for (a, b) in arr:
            if side in ("W", "E"):
                if vb > a - 0.22 and va < b + 0.22:
                    if (side == "W" and ua < u0 + depth) or (side == "E" and ub > u1 - depth):
                        return True
            else:
                if ub > a - 0.22 and ua < b + 0.22:
                    if (side == "S" and va < v0 + depth) or (side == "N" and vb > v1 - depth):
                        return True
    return False


def _win_blocks(room, pad=0.05):
    return [(uc - WIN_W / 2.0 - pad, uc + WIN_W / 2.0 + pad) for uc in (room.get("win") or [])]


def _free(room, side, pad=0.08, avoid_win=False, extra=(), lo=None, hi=None):
    """Свободные от дверей (и окон для N) интервалы вдоль стены комнаты."""
    if side in ("S", "N"):
        a, b = room["u0"], room["u1"]
    else:
        a, b = room["v0"], room["v1"]
    if lo is not None:
        a = max(a, lo)
    if hi is not None:
        b = min(b, hi)
    blocks = list(room.get("doors", {}).get(side, ())) + list(extra)
    if avoid_win and side == "N":
        blocks += _win_blocks(room)
    return _free_spans(a, b, blocks, pad)


def _spots(room, side, width, pad=0.08, avoid_win=False, extra=(), prefer="start", margin=0.03, lo=None, hi=None):
    """Все позиции (a,b) предмета шириной width на свободных участках стены side."""
    out = []
    for s in _free(room, side, pad=pad, avoid_win=avoid_win, extra=extra, lo=lo, hi=hi):
        if s[1] - s[0] >= width + 2 * margin - 1e-6:
            if prefer == "end":
                out.append((s[1] - margin - width, s[1] - margin))
            elif prefer == "center":
                c = (s[0] + s[1]) * 0.5
                out.append((c - width * 0.5, c + width * 0.5))
            else:
                out.append((s[0] + margin, s[0] + margin + width))
    return out


def _row(room, side, n_max, width, gap=0.04, pad=0.06, avoid_win=False, prefer="start", lo=None, hi=None):
    """Ряд до n_max предметов шириной width на самом длинном свободном участке стены."""
    spans = _free(room, side, pad=pad, avoid_win=avoid_win, lo=lo, hi=hi)
    if not spans:
        return []
    s = max(spans, key=lambda z: z[1] - z[0])
    cnt = min(n_max, int((s[1] - s[0] + gap) / (width + gap)))
    if cnt <= 0:
        return []
    total = cnt * width + (cnt - 1) * gap
    if prefer == "end":
        st = s[1] - total - 0.02
    elif prefer == "center":
        st = s[0] + (s[1] - s[0] - total) * 0.5
    else:
        st = s[0] + 0.02
    st = max(s[0], min(st, s[1] - total))
    return [(st + k * (width + gap), st + k * (width + gap) + width) for k in range(cnt)]


def _wall_item(B, mat, room, side, a, b, z0, z1, depth=0.02, lift=0.0):
    """Плоский предмет на стене комнаты (side: S/N/W/E)."""
    if side == "S":
        B.box(mat, a, b, room["v0"] + lift, room["v0"] + lift + depth, z0, z1)
    elif side == "N":
        B.box(mat, a, b, room["v1"] - lift - depth, room["v1"] - lift, z0, z1)
    elif side == "W":
        B.box(mat, room["u0"] + lift, room["u0"] + lift + depth, a, b, z0, z1)
    else:
        B.box(mat, room["u1"] - lift - depth, room["u1"] - lift, a, b, z0, z1)


def _mirror_on(B, room, side, a, z0, z1, w):
    """Зеркало в деревянной раме на стене side (a — начало вдоль стены)."""
    _wall_item(B, "wood_d", room, side, a - 0.04, a + w + 0.04, z0 - 0.04, z1 + 0.04, depth=0.036)
    _wall_item(B, "mirror", room, side, a, a + w, z0, z1, depth=0.018, lift=0.016)


def _shelf_v(B, u_wall, v0, length=1.15, h=1.9, d=0.30, mat="wood_m", rng=None, books=True, side=-1):
    """Стеллаж вдоль боковой стены (side=-1 — спинкой к E (u1), +1 — к W (u0)), length вдоль v."""
    def U(t0, t1):
        return (u_wall - t1, u_wall - t0) if side < 0 else (u_wall + t0, u_wall + t1)
    B.box("wood_d", *U(0.0, d), v0, v0 + 0.04, 0, h)
    B.box("wood_d", *U(0.0, d), v0 + length - 0.04, v0 + length, 0, h)
    ns = max(3, int(h / 0.38))
    for k in range(ns + 1):
        z = min(h, k * (h - 0.03) / ns)
        B.box(mat, *U(0.0, d), v0, v0 + length, z, z + 0.03)
    if books and rng is not None:
        cols = ["book_r", "book_b", "book_g", "book_y", "paper"]
        for k in range(ns):
            z0 = k * (h - 0.03) / ns + 0.03
            z1 = min(h, (k + 1) * (h - 0.03) / ns) - 0.02
            if z1 - z0 < 0.12 or rng.random() < 0.25:
                continue
            cur = v0 + 0.06
            while cur < v0 + length - 0.12:
                if rng.random() < 0.18:
                    cur += rng.uniform(0.06, 0.22)
                    continue
                bw = rng.uniform(0.025, 0.055)
                bh = (z1 - z0) * rng.uniform(0.62, 0.95)
                B.box(rng.choice(cols), *U(0.04, d - 0.05), cur, cur + bw, z0, z0 + bh)
                cur += bw + 0.004


def _wardrobe_v(B, u_wall, v0, w=1.05, d=0.55, h=2.15, mat="wood_m", side=-1):
    """Шкаф вдоль боковой стены: глубина d от стены u_wall, ширина w вдоль v."""
    def U(t0, t1):
        return (u_wall - t1, u_wall - t0) if side < 0 else (u_wall + t0, u_wall + t1)
    B.box("wood_d", *U(0.0, d), v0, v0 + w, 0, 0.08)
    B.box(mat, *U(0.0, d), v0, v0 + w, 0.08, h)
    B.box("wood_d", *U(0.0, d + 0.002), v0 + w / 2 - 0.012, v0 + w / 2 + 0.012, 0.12, h - 0.06)
    B.box("chrome", *U(d, d + 0.025), v0 + w / 2 - 0.07, v0 + w / 2 - 0.035, 0.95, 1.14)
    B.box("chrome", *U(d, d + 0.025), v0 + w / 2 + 0.035, v0 + w / 2 + 0.07, 0.95, 1.14)
    B.box("wood_d", *U(0.0, d), v0, v0 + w, h, h + 0.05)


def _bed_v2(B, u_wall, v0, length=1.95, d=0.90, blanket="blanket_w", pillow="blanket_w", side=-1):
    """Кровать вдоль боковой стены (side=-1 — у E, +1 — у W), изголовье у v0."""
    def U(t0, t1):
        return (u_wall - t1, u_wall - t0) if side < 0 else (u_wall + t0, u_wall + t1)
    B.box("wood_m", *U(0.0, d), v0, v0 + length, 0.12, 0.32)
    for (t0, vv) in ((0.0, v0 + 0.05), (0.0, v0 + length - 0.10), (d - 0.05, v0 + 0.05), (d - 0.05, v0 + length - 0.10)):
        B.box("wood_d", *U(t0, t0 + 0.05), vv, vv + 0.05, 0.0, 0.12)
    B.box(blanket, *U(0.02, d - 0.02), v0 + 0.05, v0 + length - 0.05, 0.32, 0.50)
    B.box(pillow, *U(0.10, d - 0.10), v0 + 0.08, v0 + 0.45, 0.50, 0.60)
    B.box("wood_m", *U(0.0, d), v0, v0 + 0.06, 0.12, 0.72)


# ============================ ЖИЛЫЕ КОМНАТЫ ============================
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
    # чугунный радиатор под окном (у свободного от проёма окна края)
    wins_ = sorted(room.get("win") or [])
    rl5 = 5 * 0.09 + 4 * 0.0 + 0.065
    rpos, rn = None, 5
    if len(wins_) == 1:
        wc = wins_[0]
        left = (wc - WIN_W / 2.0 - 0.06) - u0
        right = u1 - (wc + WIN_W / 2.0 + 0.06)
        if left >= rl5 + 0.04:
            rpos = u0 + 0.05
        elif right >= rl5 + 0.04:
            rpos = u1 - 0.05 - rl5
        elif left >= 0.44:
            rpos, rn = u0 + 0.04, 4
        elif right >= 0.44:
            rpos, rn = u1 - 0.04 - (4 * 0.09 + 0.065), 4
    elif len(wins_) >= 2:
        gap = (wins_[1] - WIN_W / 2.0 - 0.06) - (wins_[0] + WIN_W / 2.0 + 0.06)
        if gap >= rl5 + 0.06:
            rpos = wins_[0] + WIN_W / 2.0 + 0.06 + (gap - rl5) * 0.5
        elif wins_[0] - WIN_W / 2.0 - 0.06 - u0 >= rl5 + 0.04:
            rpos = u0 + 0.05
        else:
            rpos = u1 - 0.05 - rl5
    if rpos is not None:
        _radiator_room(B, rpos, D_OUT - 0.42, rn, "u")
    fab = rng.choice(["fab_brown", "fab_green", "fab_blue", "fab_red"])
    wood = rng.choice(["wood_m", "wood_l", "polish"])
    rug = rng.choice(["rug_red", "rug_blue", "rug_brown", "rug_green"])
    big = w >= 2.95

    # --- базовый набор: гостиная (диван + ТВ + столик + стеллаж) или спальня ---
    mode = "living"
    if arch in ("student", "alkash", "odinokiy") and rng.random() < 0.4:
        mode = "bedroom"
    if arch in ("unynie",):
        mode = "bedroom"
    if not big:
        mode = "bedroom"

    A = {}      # якоря поставленной мебели (для деталей архетипа)
    if mode == "living":
        # ТВ на стене v0 у правого угла (в свободном от двери месте)
        tv_sp = _spots(room, "S", 0.80, pad=0.10, prefer="end")
        tv_u = None
        if tv_sp:
            tv_u = tv_sp[-1][0] + 0.02
            tv_on = rng.random() < 0.35
            _tv(B, tv_u, v0 + 0.025, tv_on)
            A["tv"] = (tv_u, tv_u + 0.76, v0 + 0.025, v0 + 0.505)
        # диван вдоль левой стены в дальней половине (не перекрывая дверь в стене W)
        spans = [s for s in _free(room, "W", pad=0.12, lo=v0 + 0.10, hi=v1 - 0.45) if s[1] - s[0] >= 1.2]
        if spans:
            s = spans[-1]
            slen = min(2.0, s[1] - s[0])
            sv0 = s[1] - slen
            _sofa_v(B, u0 + 0.05, sv0, slen, fab)
            A["sofa"] = (u0 + 0.05, u0 + 0.90, sv0, sv0 + slen)
            # журнальный столик перед диваном
            sc = sv0 + slen * 0.5
            tu = u0 + 1.18
            if tu + 0.85 <= u1 - 0.34:
                _table(B, tu, sc - 0.25, 0.85, 0.50, top_mat=wood, leg_mat="wood_d", h=0.52)
                A["table"] = (tu, tu + 0.85, sc - 0.25, sc + 0.25, 0.52)
            rw = min(2.0, w - 1.45)
            if rw >= 0.8:
                rv0 = max(v0 + 0.15, sc - 0.80)
                rd = min(1.55, v1 - 0.40 - rv0)
                if rd > 0.5:
                    _rug_floor(B, u0 + 1.0, rv0, rw, rd, rug)
        # стеллаж вдоль правой стены в глубине (у окна)
        if rng.random() < 0.72:
            sv = v1 - 0.45 - 1.15
            _shelf_v(B, u1, sv, 1.15, 1.85, 0.30, wood, rng, books=True, side=-1)
            A["shelf"] = (u1 - 0.30, u1, sv, sv + 1.15, 1.85)
    else:
        bl = rng.choice(["blanket_w", "blanket_g", "blanket_d"]) if arch != "chrev" else "blanket_g"
        sW = [s for s in _free(room, "W", pad=0.12, lo=v0 + 0.10, hi=v1 - 0.45) if s[1] - s[0] >= 1.45]
        sE = [s for s in _free(room, "E", pad=0.12, lo=v0 + 0.10, hi=v1 - 0.45) if s[1] - s[0] >= 1.45]
        bed_side = None
        sv = None
        if sW:
            bed_side, sv = "W", sW[-1]
        elif sE:
            bed_side, sv = "E", sE[-1]
        if bed_side:
            blen = min(1.98, sv[1] - sv[0])
            bv = sv[1] - blen
            if bed_side == "W":
                _bed_v2(B, u0, bv, blen, 0.88, bl, side=+1)
                A["bed"] = (u0, u0 + 0.88, bv, bv + blen, 0.50)
                _stool(B, u0 + 0.98, bv + 0.02)
                A["bedstool"] = (u0 + 0.64, u0 + 1.45, bv - 0.06, bv + 0.78)
            else:
                _bed_v2(B, u1, bv, blen, 0.88, bl, side=-1)
                A["bed"] = (u1 - 0.88, u1, bv, bv + blen, 0.50)
                _stool(B, u1 - 1.34, bv + 0.02)
                A["bedstool"] = (u1 - 1.68, u1 - 0.87, bv - 0.06, bv + 0.78)
        # шкаф вдоль правой стены в глубине (если кровать слева и хватает ширины)
        if bed_side == "W" and w >= 2.75:
            wv = v1 - 0.50 - 1.05
            _wardrobe_v(B, u1, wv, 1.05, 0.55, 2.12, wood, side=-1)
            A["wardrobe"] = (u1 - 0.55, u1, wv, wv + 1.05)
        # стол в углу у правой стены + табурет (не в зоне двери южной стены)
        def _desk_clear(side_, dv_):
            if side_ == "E":
                bu0_, bu1_ = u1 - 1.36, u1
            else:
                bu0_, bu1_ = u0, u0 + 0.94
            for (da_, db_) in room.get("doors", {}).get("S", ()):
                if bu1_ > da_ - 0.24 and bu0_ < db_ + 0.24 and dv_ + 0.92 > v0 and dv_ < v0 + 0.80:
                    return False
            return True
        if rng.random() < 0.7:
            if bed_side == "W":
                e_sp = _free(room, "E", pad=0.10, lo=v0 + 0.08, hi=v1 - 0.45)
                if "wardrobe" in A:
                    e_sp = [s for s in e_sp if s[1] <= A["wardrobe"][2] - 0.06]
                e_sp = [s for s in e_sp if s[1] - s[0] >= 0.90 and _desk_clear("E", s[0] + 0.03)]
                if e_sp:
                    dv = e_sp[0][0] + 0.03
                    _table(B, u1 - 0.50, dv, 0.50, 0.85, top_mat=wood, leg_mat="wood_d", h=0.62)
                    _stool(B, u1 - 0.92, dv + 0.22)
                    A["desk"] = (u1 - 0.50, u1, dv, dv + 0.85, 0.62)
                    A["deskstool"] = (u1 - 1.32, u1 - 0.52, dv - 0.02, dv + 0.90)
            elif bed_side == "E":
                w_sp = _free(room, "W", pad=0.10, lo=v0 + 0.08, hi=A["bed"][2] - 0.12)
                w_sp = [s for s in w_sp if s[1] - s[0] >= 0.90 and _desk_clear("W", s[0] + 0.03)]
                if w_sp:
                    dv = w_sp[0][0] + 0.03
                    _table(B, u0, dv, 0.50, 0.85, top_mat=wood, leg_mat="wood_d", h=0.62)
                    _stool(B, u0 + 0.50, dv + 0.22)
                    A["desk"] = (u0, u0 + 0.50, dv, dv + 0.85, 0.62)
                    A["deskstool"] = (u0 + 0.12, u0 + 0.92, dv - 0.02, dv + 0.90)
        if w >= 2.5:
            _rug_floor(B, u0 + 0.95, v0 + 0.55, min(1.35, w - 1.65), 1.3, rug)

    def _top_row(n_max, item_w, item_d, gap=0.05, cross=0.10, start=0.07):
        """Ряд предметов на столе/столе-тумбе: [(u0,u1,v0,v1,h, у_стены_ли), ...] вдоль длинной стороны."""
        res = []
        if "table" in A:
            t = A["table"]
            for k in range(n_max):
                s = t[0] + start + k * (item_w + gap)
                if s + item_w > t[1] - 0.03:
                    break
                res.append((s, s + item_w, t[2] + cross, t[2] + cross + item_d, t[4], None))
            return res
        if "desk" in A:
            d = A["desk"]
            e_wall = d[0] >= u1 - 0.52
            for k in range(n_max):
                s = d[2] + start + k * (item_w + gap)
                if s + item_w > d[3] - 0.03:
                    break
                if e_wall:          # стол у E-стены: спинка к u1, лицо в -u
                    res.append((d[1] - cross - item_d, d[1] - cross, s, s + item_w, d[4], "E"))
                else:               # у W-стены: спинка к u0, лицо в +u
                    res.append((d[0] + cross, d[0] + cross + item_d, s, s + item_w, d[4], "W"))
            return res
        return res

    def _floor_spot():
        """Свободное место на полу в глубине комнаты (u, v) для мелочей."""
        return u0 + 1.12, v1 - 0.72

    # --- архетипические детали ---
    if arch == "gordynya":
        # грамоты на свободном от окна месте фасадной стены
        rr = _row(room, "N", 3, 0.24, gap=0.10, pad=0.05, avoid_win=True, prefer="start")
        for k, (a, b) in enumerate(rr):
            dz = (k % 2) * 0.12
            B.box("paper_y", a, b, v1 - 0.035, v1 - 0.015, 1.55 + dz, 1.78 + dz)
        # кубки на столе/тумбе (или на полу в углу)
        tr = _top_row(2, 0.14, 0.14, gap=0.08, cross=0.08)
        if tr:
            for k, (a, b, c, d2, hz, _w) in enumerate(tr):
                B.box("gold", a, a + 0.12, c + 0.01, c + 0.13, hz, hz + 0.30)
                B.box("gold", a - 0.02, a + 0.14, c - 0.01, c + 0.15, hz + 0.30, hz + 0.36)
        else:
            bx, bv = u0 + 1.05, v1 - 0.95
            for k in range(2):
                B.box("gold", bx + k * 0.22, bx + k * 0.22 + 0.12, bv, bv + 0.12, 0.0, 0.30)
                B.box("gold", bx + k * 0.22 - 0.02, bx + k * 0.22 + 0.14, bv - 0.02, bv + 0.14, 0.30, 0.36)
        # гантели на полу под окном
        gu, gv = u0 + 1.12, v1 - 0.62
        B.box("appl_dark", gu, gu + 0.30, gv, gv + 0.10, 0.014, 0.06)
        B.box("appl_dark", gu + 0.20, gu + 0.50, gv, gv + 0.10, 0.06, 0.115)
    elif arch == "zavist":
        # вырезки и фото на свободной стене
        for side in (("N", "S") if mode == "living" else ("S", "N")):
            rr = _row(room, side, 4, 0.24, gap=0.09, pad=0.06, avoid_win=(side == "N"), prefer="start")
            if rr:
                for k, (a, b) in enumerate(rr):
                    dz = (k % 2) * 0.05
                    _wall_item(B, "paper" if k % 2 else "paper_y", room, side, a, b, 1.45 + dz, 1.73 + dz, depth=0.018, lift=0.004)
                    if k % 2 == 0:
                        _wall_item(B, "toy_r", room, side, a + 0.05, b - 0.05, 1.54 + dz, 1.68 + dz, depth=0.012, lift=0.022)
                break
        # бинокль на подоконнике
        wc = (room.get("win") or [u0 + w * 0.5])[0]
        B.box("appl_dark", wc - 0.22, wc + 0.06, D_OUT - 0.42, D_OUT - 0.32, WIN_SILL + 0.01, WIN_SILL + 0.10)
        B.box("appl_dark", wc - 0.04, wc + 0.02, D_OUT - 0.38, D_OUT - 0.36, WIN_SILL + 0.10, WIN_SILL + 0.16)
        # недопитые бутылки на столе (или на полу)
        tr = _top_row(2, 0.07, 0.07, gap=0.10, cross=0.10)
        if tr:
            _bottles(B, [(r[0], r[2]) for r in tr], rng, z=tr[0][4])
        else:
            fu, fv = _floor_spot()
            _bottles(B, [(fu, fv), (fu + 0.12, fv + 0.06)], rng)
    elif arch == "chrev":
        # завалы еды и упаковок на полу в глубине комнаты (не в зоне открывания дверей)
        for k in range(8):
            pu = u0 + 0.75 + rng.uniform(0, max(0.12, min(0.85, w - 1.15)))
            pv = v0 + 0.95 + rng.uniform(0, max(0.12, min(1.0, d - 1.45)))
            pu2, pv2 = pu + rng.uniform(0.20, 0.34), pv + rng.uniform(0.16, 0.28)
            if _near_room_door(room, pu, pu2, pv, pv2):
                continue
            B.box(rng.choice(["food", "food_r", "plastic_w", "food"]), pu, pu2, pv, pv2, 0.012, rng.uniform(0.09, 0.22))
        tr = _top_row(1, 0.30, 0.24, cross=0.12)
        if tr:
            B.box("plastic_w", tr[0][0], tr[0][1], tr[0][2], tr[0][3], tr[0][4], tr[0][4] + 0.06)
        br = _top_row(3, 0.07, 0.07, gap=0.08, cross=0.10)
        if br:
            _bottles(B, [(r[0], r[2]) for r in br[1:]], rng, ("bottle_c", "bottle_b"), z=br[0][4])
        else:
            fu, fv = _floor_spot()
            _bottles(B, [(fu, fv)], rng, ("bottle_c", "bottle_b"))
    elif arch == "blud":
        # красная ткань и журналы на полу, зеркало на свободной стене
        B.box("cloth_red", u0 + 1.05, u0 + 1.65, v0 + 1.00, v0 + 1.45, 0.012, 0.04)
        for k in range(4):
            B.box(rng.choice(["toy_r", "paper", "paper_y"]), u0 + 1.10 + k * 0.14, u0 + 1.22 + k * 0.14, v0 + 1.05, v0 + 1.27, 0.04 + k * 0.012, 0.052 + k * 0.012)
        for side in ("S", "W", "N", "E"):
            rr = _row(room, side, 1, 0.55, pad=0.12, avoid_win=(side == "N"), prefer="end",
                      lo=(v0 + 1.10 if side in ("E", "W") else None), hi=(v1 - 1.75 if side == "E" else (v1 - 0.50 if side == "W" else None)))
            if rr:
                _mirror_on(B, room, side, rr[0][0], 1.45, 2.25, rr[0][1] - rr[0][0])
                break
    elif arch == "gnev":
        # разгром: перевёрнутый стул, дыра в стене, разбитое
        cu, cv = u0 + 0.80, v0 + 1.05
        B.box("wood_m", cu, cu + 0.44, cv, cv + 0.44, 0.012, 0.06)
        B.box("wood_d", cu + 0.04, cu + 0.08, cv + 0.04, cv + 0.38, 0.06, 0.44)
        B.box("wood_d", cu + 0.36, cu + 0.40, cv + 0.04, cv + 0.38, 0.06, 0.44)
        rr = _row(room, "N", 1, 0.45, pad=0.10, avoid_win=True, prefer="end")
        if rr:
            a = rr[0][0]
            _wall_item(B, "appl_dark", room, "N", a, a + 0.30, 1.05, 1.42, depth=0.03)
            _wall_item(B, "appl_dark", room, "N", a + 0.05, a + 0.25, 1.55, 1.72, depth=0.03)
        for k in range(5):
            pu = u0 + 0.30 + k * 0.33
            B.box(rng.choice(["glass", "plastic_w", "glass"]), pu, pu + 0.10, v1 - 0.45, v1 - 0.30, 0.014, 0.03)
        _bottles(B, [_floor_spot()], rng)
    elif arch == "alchnost":
        # коробки и склад: у левой стены и в свободном месте южной стены
        wig = any(d0 - v0 < 1.42 for (d0, d1) in room.get("doors", {}).get("W", ()))
        sv = v0 + (0.42 if wig else 0.86)
        _boxes_stack(B, u0 + 0.10, sv, 3, rng, max_w=0.50)
        sp = [] if wig else _spots(room, "S", 0.58, pad=0.12, prefer="start")
        if sp:
            a = sp[0][0]
            if "tv" not in A or abs(a - A["tv"][0]) > 0.70:
                _boxes_stack(B, a, v0 + 0.06, 2, rng, max_w=0.52)
        rr = _row(room, "S", 3, 0.22, gap=0.08, pad=0.10, prefer="end", lo=(A["tv"][1] - 0.10 if "tv" in A else None))
        for k, (a, b) in enumerate(rr):
            _wall_item(B, "paper", room, "S", a, b, 1.38 + (k % 2) * 0.08, 1.64 + (k % 2) * 0.08, depth=0.014)
    elif arch == "unynie":
        # пустота, таблетки, дневник, недопитые бутылки
        wig = any(d0 - v0 < 1.95 for (d0, d1) in room.get("doors", {}).get("W", ()))
        tu = u0 + (0.82 if wig else 0.30)
        tv = v0 + 1.05
        _table(B, tu, tv, 0.70, 0.45, top_mat="wood_d", leg_mat="wood_d", h=0.58)
        for k in range(5):
            B.box("paper", tu + 0.06 + (k % 3) * 0.12, tu + 0.13 + (k % 3) * 0.12, tv + 0.07 + (k // 3) * 0.14, tv + 0.15 + (k // 3) * 0.14, 0.60, 0.68)
        _bottles(B, [(tu + 0.06, tv + 0.19), (tu + 0.18, tv + 0.25)], rng, ("bottle_c", "bottle_b"), z=0.58)
        B.box("paper", tu + 0.06, tu + 0.28, tv + 0.27, tv + 0.37, 0.60, 0.612)
    elif arch == "babushka":
        _icons_try(B, room, rng, 1.55, False)
        _plant(B, u0 + 0.35, v1 - 0.30, rng, flowers=True)
        _plant(B, u0 + 0.60, v1 - 0.32, rng, flowers=True)
        # банки на подоконнике
        wc = (room.get("win") or [u0 + w * 0.5])[0]
        for k in range(4):
            B.box(rng.choice(["plastic_w", "paper", "enamel"]), wc - 0.45 + k * 0.18, wc - 0.31 + k * 0.18, D_OUT - 0.42, D_OUT - 0.28, WIN_SILL, WIN_SILL + 0.12)
        if "sofa" in A:
            s = A["sofa"]
            B.box("blanket_w", u0 + 0.25, u0 + 0.78, s[2] + 0.28, s[2] + 1.02, 0.46, 0.56)
    elif arch == "family":
        for k in range(6):
            pu = u0 + 0.75 + rng.uniform(0, max(0.2, w - 1.2))
            pv = v0 + 0.95 + rng.uniform(0, max(0.2, d - 1.5))
            B.box(rng.choice(["toy_r", "toy_b", "toy_y", "plastic_w"]), pu, pu + rng.uniform(0.10, 0.22), pv, pv + rng.uniform(0.10, 0.20), 0.014, rng.uniform(0.06, 0.16))
        for side in ("N", "S"):
            rr = _row(room, side, 4, 0.25, gap=0.07, pad=0.06, avoid_win=(side == "N"), prefer="start")
            if rr:
                for k, (a, b) in enumerate(rr):
                    dz = (k % 2) * 0.08
                    _wall_item(B, "paper", room, side, a, b, 1.30 + dz, 1.58 + dz, depth=0.016, lift=0.004)
                break
    elif arch == "alkash":
        pts = [(u0 + 0.75 + rng.uniform(0, max(0.1, min(0.9, w - 1.2))), v0 + 0.90 + rng.uniform(0, max(0.1, min(1.0, d - 1.4)))) for _ in range(4)]
        _bottles(B, pts, rng)
        tr = _top_row(2, 0.07, 0.07, gap=0.09, cross=0.10)
        if tr:
            _bottles(B, [(r[0], r[2]) for r in tr], rng, z=tr[0][4])
        for k in range(3):
            pu = u0 + 0.80 + k * 0.22
            pv = v0 + 0.92
            B.box("glass", pu, pu + 0.12, pv, pv + 0.14, 0.014, 0.10)
        B.box("paper", u0 + 1.05, u0 + 1.35, v0 + 1.05, v0 + 1.21, 0.014, 0.10)
    elif arch == "student":
        _books_pile(B, u0 + 0.95, v0 + 1.10, rng.randint(3, 6), rng)
        sp = _spots(room, "S", 0.58, pad=0.12, prefer="start")
        # коробки не ставим на зону табурета у кровати/стола
        def _clash_boxes(a):
            bx = (a, a + 0.56, v0 + 0.02, v0 + 0.66)
            for key in ("bedstool", "deskstool"):
                if key in A:
                    z = A[key]
                    if bx[0] < z[1] and bx[1] > z[0] and bx[2] < z[3] and bx[3] > z[2]:
                        return True
            return False
        sp = [s for s in sp if not _clash_boxes(s[0])]
        if sp:
            a = sp[0][0]
            if "tv" not in A or abs(a - A["tv"][0]) > 0.70:
                _boxes_stack(B, a, v0 + 0.06, 2, rng, max_w=0.55)
        if "desk" in A:
            mr = _top_row(1, 0.30, 0.07, cross=0.06)
            if mr:
                a, b, c, d2, hz, wall = mr[0]
                B.box("appl_dark", a, b, c, d2, hz, hz + 0.30)
                if wall == "E":
                    B.box("tv_screen", a - 0.004, a + 0.004, c + 0.01, d2 - 0.01, hz + 0.05, hz + 0.27)
                else:
                    B.box("tv_screen", b - 0.004, b + 0.004, c + 0.01, d2 - 0.01, hz + 0.05, hz + 0.27)
            kr = _top_row(1, 0.28, 0.14, cross=0.17)
            if kr:
                a, b, c, d2, hz, wall = kr[0]
                B.box("appl_dark", a, b, c, d2, hz, hz + 0.03)
            pr = _top_row(1, 0.18, 0.20, cross=0.17, start=0.54)
            if pr:
                a, b, c, d2, hz, wall = pr[0]
                B.box("paper", a, b, c, d2, hz, hz + 0.012)
    elif arch == "svyashch":
        _icons_try(B, room, rng, 1.45, True)
        sp = _spots(room, "S", 1.10, pad=0.12, prefer="start", margin=0.05)
        if sp:
            a = sp[0][0]
            if "tv" not in A or (a + 1.10 < A["tv"][0] - 0.06):
                _shelf(B, a, v0 + 0.05, 1.10, 1.9, 0.30, "wood_d", rng, books=True)
        B.box("cloth_red", u0 + 1.05, u0 + 1.65, v0 + 1.00, v0 + 1.40, 0.012, 0.04)
    elif arch == "sluzh":
        _plant(B, u0 + 0.35, v1 - 0.30, rng)
        sp = _spots(room, "S", 1.05, pad=0.12, prefer="start", margin=0.05)
        if sp:
            a = sp[0][0]
            if "tv" not in A or (a + 1.05 < A["tv"][0] - 0.06):
                _shelf(B, a, v0 + 0.05, 1.05, 1.75, 0.28, "wood_m", rng, books=True)
        for (a, b, c, d2, hz, _w) in _top_row(4, 0.13, 0.13, gap=0.03, cross=0.12):
            B.box(rng.choice(["plastic_w", "paper_y", "enamel"]), a, b, c, d2, hz, hz + 0.12)
    elif arch == "sovet":
        sp = _spots(room, "S", 1.15, pad=0.12, prefer="start", margin=0.05)
        if sp:
            a = sp[0][0]
            if "tv" not in A or (a + 1.15 < A["tv"][0] - 0.06):
                _shelf(B, a, v0 + 0.05, 1.15, 1.9, 0.30, "wood_m", rng, books=True)
        rr = _top_row(1, 0.36, 0.16, cross=0.08)
        if rr:
            a, b, c, d2, hz, wall = rr[0]
            B.box("appl_dark", a, b, c, d2, hz, hz + 0.16)
            # шкала радиоприёмника — светящаяся интерактивная деталь (рисуется в Godot)
            if wall == "E":
                B.radios.append({"u": a - 0.006, "v": (c + d2) / 2.0, "h": hz + 0.08, "axis": "x",
                                 "w": min(0.13, d2 - c - 0.04), "ht": 0.085})
            elif wall == "W":
                B.radios.append({"u": b + 0.006, "v": (c + d2) / 2.0, "h": hz + 0.08, "axis": "x",
                                 "w": min(0.13, d2 - c - 0.04), "ht": 0.085})
            else:
                B.radios.append({"u": (a + b) / 2.0, "v": c - 0.004, "h": hz + 0.08, "axis": "z",
                                 "w": min(0.28, b - a - 0.08), "ht": 0.085})
        B.box("paper", u0 + 0.95, u0 + 1.45, v0 + 1.05, v0 + 1.33, 0.014, 0.026)
    elif arch == "odinokiy":
        sp = _spots(room, "S", 0.95, pad=0.12, prefer="start", margin=0.05)
        if sp:
            a = sp[0][0]
            if "tv" not in A or (a + 0.95 < A["tv"][0] - 0.06):
                _shelf(B, a, v0 + 0.05, 0.95, 1.7, 0.28, "wood_d", rng, books=True)
        B.box("paper", u0 + 1.05, u0 + 1.30, v0 + 1.05, v0 + 1.22, 0.014, 0.10)
    elif arch == "gg":
        pass
    # общие мелочи на полу: газеты (если не разгром)
    if arch not in ("gnev", "unynie", "chrev", "alkash", "family", "student") and rng.random() < 0.6 and w > 2.6:
        B.box("paper", u0 + 1.05, u0 + 1.33, v0 + 1.02, v0 + 1.22, 0.014, 0.025)


def _icons(B, room, side, a, z0, rng, bigger=False):
    """Полка-уголок с иконами и лампадкой на стене side (a — начало вдоль стены, ширина 0.72)."""
    W = 0.72
    _wall_item(B, "wood_d", room, side, a, a + W, z0 - 0.05, z0, depth=0.09)
    n = 3 if bigger else 2
    for k in range(n):
        ia = a + 0.04 + k * 0.24
        _wall_item(B, "icon", room, side, ia, ia + 0.20, z0, z0 + (0.34 if k == 0 else 0.28), depth=0.05, lift=0.02)
        _wall_item(B, "icon_face", room, side, ia + 0.04, ia + 0.16, z0 + 0.07, z0 + 0.24, depth=0.012, lift=0.055)
        _wall_item(B, "gold", room, side, ia - 0.01, ia + 0.21, z0 + 0.25, z0 + 0.29, depth=0.012, lift=0.06)
    # лампадка
    _wall_item(B, "gold", room, side, a + 0.41, a + 0.49, z0 + 0.08, z0 + 0.20, depth=0.10, lift=0.08)
    _wall_item(B, "lamp_w", room, side, a + 0.425, a + 0.475, z0 + 0.20, z0 + 0.27, depth=0.055, lift=0.095)


def _icons_try(B, room, rng, z0=1.55, bigger=False):
    """Иконы: фасадная стена (не на окне), иначе боковая в углу у окна, иначе южная."""
    for side in ("N", "E", "W", "S"):
        if side == "N":
            sp = _spots(room, side, 0.72, pad=0.06, avoid_win=True, prefer="end")
            if sp:
                _icons(B, room, side, sp[-1][0], z0, rng, bigger)
                return True
        elif side in ("E", "W"):
            sp = _spots(room, side, 0.72, pad=0.06, prefer="end", lo=room["v0"] + 0.10, hi=room["v1"] - 1.75)
            if sp:
                _icons(B, room, side, sp[-1][0], z0, rng, bigger)
                return True
        else:
            sp = _spots(room, side, 0.72, pad=0.08, prefer="end")
            if sp:
                _icons(B, room, side, sp[-1][0], z0, rng, bigger)
                return True
    return False


# ============================ КУХНЯ ============================
def _k_line(B, room, side, a):
    """Плита + мойка + навесной шкафчик вдоль стены side ("W" — от u0, "S" — от v0); длина 1.24."""
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    if side == "W":
        # плита
        B.box("enamel", u0 + 0.06, u0 + 0.66, a, a + 0.60, 0.0, 0.85)
        B.box("metal", u0 + 0.06, u0 + 0.66, a, a + 0.60, 0.85, 0.87)
        for (du, dv) in ((0.10, 0.10), (0.36, 0.10), (0.10, 0.34), (0.36, 0.34)):
            B.box("appl_dark", u0 + 0.06 + du, u0 + 0.06 + du + 0.15, a + dv, a + dv + 0.15, 0.87, 0.885)
        B.box("appl_dark", u0 + 0.66, u0 + 0.675, a + 0.08, a + 0.52, 0.20, 0.66)
        B.box("chrome", u0 + 0.675, u0 + 0.69, a + 0.10, a + 0.50, 0.70, 0.73)
        # мойка
        sa = a + 0.68
        B.box("enamel", u0 + 0.06, u0 + 0.62, sa, sa + 0.52, 0.0, 0.82)
        B.box("chrome", u0 + 0.06, u0 + 0.64, sa, sa + 0.52, 0.82, 0.85)
        B.box("metal", u0 + 0.14, u0 + 0.56, sa + 0.08, sa + 0.44, 0.82, 0.845)
        B.box("chrome", u0 + 0.10, u0 + 0.14, sa + 0.24, sa + 0.28, 0.85, 1.03)
        B.box("chrome", u0 + 0.14, u0 + 0.26, sa + 0.24, sa + 0.28, 1.00, 1.04)
        # навесной шкафчик
        B.box("wood_m", u0 + 0.02, u0 + 0.38, a - 0.02, a + 1.24, 1.50, 2.10)
        B.box("wood_d", u0 + 0.38, u0 + 0.39, a, a + 1.22, 1.78, 1.80)
        # кастрюли/чайник
        B.box("chrome", u0 + 0.12, u0 + 0.30, a + 0.12, a + 0.30, 0.885, 1.00)
        B.box("enamel", u0 + 0.36, u0 + 0.50, a + 0.32, a + 0.46, 0.885, 1.03)
    else:
        _stove(B, u0 + a, v0 + 0.06)
        _kitchen_sink(B, u0 + a + 0.68, v0 + 0.06)
        B.box("wood_m", u0 + a - 0.02, u0 + a + 1.25, v0 + 0.02, v0 + 0.36, 1.50, 2.10)
        B.box("wood_d", u0 + a, u0 + a + 1.22, v0 + 0.36, v0 + 0.37, 1.78, 1.80)
        B.box("chrome", u0 + a + 0.16, u0 + a + 0.34, v0 + 0.16, v0 + 0.34, 0.885, 1.00)
        B.box("enamel", u0 + a + 0.40, u0 + a + 0.54, v0 + 0.38, v0 + 0.52, 0.885, 1.03)


def _furnish_kitchen(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w = u1 - u0
    d = v1 - v0
    A = {}
    # линия плита+мойка: вдоль левой стены, если у её начала нет двери; иначе вдоль южной стены
    lo_v = v0 + 0.10
    if any(a0 < u0 + 0.74 and a1 > u0 - 0.05 for (a0, a1) in room.get("doors", {}).get("S", ())):
        lo_v = v0 + 0.76      # дверь в южной стене у левого угла (Т3): отступаем от проёма
    wfree = [s for s in _free(room, "W", pad=0.06, lo=lo_v) if s[1] - s[0] >= 1.26 and s[0] <= v0 + 1.25]
    if wfree:
        a = wfree[0][0] + 0.02
        _k_line(B, room, "W", a)
        A["line"] = ("W", a, a + 1.24)
        # холодильник в углу у фасада и восточной стены (вне двери)
        fu, fv = u1 - 0.66, v1 - 0.66
        if d >= 2.9:
            if w >= 2.35:
                tu, tv = u0 + 0.90, v0 + 2.62
                st1, st2 = (u0 + 0.95, v0 + 2.12), (u0 + 1.40, v0 + 2.12)
            else:
                # узкая кухня «малосемейки»: стол у окна слева от холодильника, табуретки ближе к центру
                tu, tv = u0 + 0.08, v0 + 3.04
                st1, st2 = (u0 + 0.10, v0 + 2.52), (u0 + 0.55, v0 + 2.52)
        else:
            tu, tv = u0 + 1.27, v0 + 0.92
            st1, st2 = (u0 + 1.30, v0 + 0.44), (u0 + 1.74, v0 + 0.44)
    else:
        a = 0.10
        _k_line(B, room, "S", a)
        A["line"] = ("S", a, a + 1.24)
        fu, fv = u0 + 0.04, v1 - 0.66
        tw = min(0.95, w - 0.5)
        tu, tv = u1 - 0.15 - tw, v0 + 2.62
        st1, st2 = (tu + 0.05, v0 + 2.20), (tu + tw - 0.42, v0 + 2.20)
    _fridge(B, fu, fv, "fridge", "u", 0.62)
    A["fridge"] = (fu, fu + 0.62, fv, fv + 0.62)
    # стол и табуретки
    if tu + 0.80 <= u1 - 0.06 and tv + 0.50 <= v1 - 0.06:
        _table(B, tu, tv, 0.85, 0.50, top_mat=rng.choice(["wood_m", "wood_l"]), leg_mat="wood_d", h=0.75)
        A["table"] = (tu, tu + 0.85, tv, tv + 0.50, 0.75)
        if rng.random() < 0.6:
            B.box(rng.choice(["cloth_red", "cloth_beige", "plastic_w"]), tu + 0.02, tu + 0.83, tv + 0.02, tv + 0.48, 0.75, 0.758)
        for (su, sv) in (st1, st2):
            if su >= u0 + 0.02 and su + 0.36 <= u1 - 0.02 and sv >= v0 + 0.02 and sv + 0.36 <= v1 - 0.02:
                _stool(B, su, sv)
    _ceiling_lamp(B, room, "lamp_off" if arch == "unynie" and rng.random() < 0.5 else "lamp_w")
    # радиатор у восточной стены в южном углу (линия плиты — у западной/южной стены)
    _radiator_room(B, u1 - 0.12, v0 + 0.10, 3, "v")

    # посуда/кастрюли на столе, тарелки на полке
    top = A.get("table")
    if top:
        for k in range(rng.randint(2, 4)):
            pu = top[0] + 0.12 + k * 0.16
            B.box(rng.choice(["plastic_w", "enamel", "chrome"]), pu, pu + 0.12, top[2] + 0.14 + (k % 2) * 0.14, top[2] + 0.28 + (k % 2) * 0.14, top[4], top[4] + 0.09 + (k % 3) * 0.03)

    if arch == "chrev":
        for k in range(8):
            pu = u0 + 0.70 + rng.uniform(0, max(0.1, min(0.8, w - 1.15)))
            pv = v0 + 0.72 + rng.uniform(0, max(0.1, min(0.9, d - 1.4)))
            du = rng.uniform(0.14, 0.30)
            dv = rng.uniform(0.12, 0.26)
            if "table" in A and top and top[0] - 0.1 < pu < top[1] and top[2] - 0.1 < pv < top[3]:
                continue
            if _near_room_door(room, pu, pu + du, pv, pv + dv, depth=0.86):
                continue
            B.box(rng.choice(["food", "food_r", "cardboard", "plastic_w"]), pu, pu + du, pv, pv + dv, 0.014, rng.uniform(0.07, 0.20))
        if top:
            _bottles(B, [(top[0] + 0.62, top[2] + 0.08), (top[0] + 0.72, top[2] + 0.24)], rng, ("bottle_c", "bottle_b"), z=top[4])
        _bottles(B, [(u0 + 0.72, v1 - 0.85), (u0 + 0.86, v1 - 0.80)], rng, ("bottle_c", "bottle_b"))
    elif arch == "alkash":
        if top:
            _bottles(B, [(top[0] + 0.12, top[2] + 0.10), (top[0] + 0.26, top[2] + 0.24), (top[0] + 0.58, top[2] + 0.12)], rng, z=top[4])
        _bottles(B, [(u0 + 0.72, v0 + 0.80), (u0 + 0.84, v0 + 0.92), (u0 + 0.72, v0 + 1.02)], rng)
        B.box("glass", u0 + 0.95, u0 + 1.08, v0 + 0.84, v0 + 0.96, 0.014, 0.11)
    elif arch in ("babushka", "sovet", "sluzh"):
        # банки с крупами на шкафчике/столе
        if top:
            for k in range(5):
                bb = rng.choice(["plastic_w", "paper_y", "food"])
                pu = top[0] + 0.08 + k * 0.13
                B.box(bb, pu, pu + 0.10, top[2] + 0.30, top[2] + 0.42, top[4], top[4] + 0.15)
    elif arch == "unynie":
        _bottles(B, [(u0 + 0.75, v0 + 0.85)], rng, ("bottle_c",))
        B.box("paper", u0 + 0.9, u0 + 1.15, v0 + 1.0, v0 + 1.2, 0.014, 0.03)
    elif arch == "family":
        for k in range(4):
            B.box(rng.choice(["toy_r", "toy_y", "plastic_w"]), u0 + 0.72 + k * 0.12, u0 + 0.82 + k * 0.12, v0 + 0.86, v0 + 0.98, 0.014, 0.10)
    elif arch == "gnev":
        B.box("enamel", u0 + 0.75, u0 + 0.95, v0 + 0.85, v0 + 1.02, 0.014, 0.08)
        _bottles(B, [(u0 + 1.05, v0 + 0.90)], rng)


# ============================ САНУЗЕЛ ============================
def _basin(B, u, v, side):
    """Раковина-тумба у стены side (для "S" u — левый край, v — координата стены; для "W"/"E" v — начало вдоль стены)."""
    if side == "S":
        B.box("enamel", u, u + 0.42, v, v + 0.34, 0.0, 0.80)
        B.box("enamel", u - 0.02, u + 0.44, v, v + 0.36, 0.80, 0.86)
        B.box("chrome", u + 0.18, u + 0.22, v + 0.02, v + 0.06, 0.86, 1.02)
    elif side == "W":
        B.box("enamel", u, u + 0.34, v, v + 0.42, 0.0, 0.80)
        B.box("enamel", u, u + 0.36, v - 0.02, v + 0.44, 0.80, 0.86)
        B.box("chrome", u + 0.02, u + 0.06, v + 0.18, v + 0.22, 0.86, 1.02)
    else:
        B.box("enamel", u - 0.34, u, v, v + 0.42, 0.0, 0.80)
        B.box("enamel", u - 0.36, u, v - 0.02, v + 0.44, 0.80, 0.86)
        B.box("chrome", u - 0.06, u - 0.02, v + 0.18, v + 0.22, 0.86, 1.02)


def _toilet_v(B, u0, v_wall, direction=1):
    """Унитаз у стены v_wall: direction=+1 — бачок у v_wall, чаша в +v; -1 — чаша в -v."""
    if direction > 0:
        B.box("enamel", u0, u0 + 0.38, v_wall + 0.12, v_wall + 0.50, 0.0, 0.42)
        B.box("enamel", u0 + 0.03, u0 + 0.35, v_wall + 0.14, v_wall + 0.54, 0.42, 0.46)
        B.box("enamel", u0 + 0.04, u0 + 0.34, v_wall, v_wall + 0.14, 0.42, 0.84)
    else:
        B.box("enamel", u0, u0 + 0.38, v_wall - 0.50, v_wall - 0.12, 0.0, 0.42)
        B.box("enamel", u0 + 0.03, u0 + 0.35, v_wall - 0.54, v_wall - 0.14, 0.42, 0.46)
        B.box("enamel", u0 + 0.04, u0 + 0.34, v_wall - 0.14, v_wall, 0.42, 0.84)


def _toilet_u(B, u_wall, v0, side=1):
    """Унитаз у боковой стены u_wall: side=+1 — бачок у W-стены (u_wall), чаша в +u; -1 — у E-стены, чаша в -u."""
    if side > 0:
        B.box("enamel", u_wall + 0.12, u_wall + 0.50, v0, v0 + 0.38, 0.0, 0.42)
        B.box("enamel", u_wall + 0.14, u_wall + 0.54, v0 + 0.03, v0 + 0.35, 0.42, 0.46)
        B.box("enamel", u_wall, u_wall + 0.14, v0 + 0.04, v0 + 0.34, 0.42, 0.84)
    else:
        B.box("enamel", u_wall - 0.50, u_wall - 0.12, v0, v0 + 0.38, 0.0, 0.42)
        B.box("enamel", u_wall - 0.54, u_wall - 0.14, v0 + 0.03, v0 + 0.35, 0.42, 0.46)
        B.box("enamel", u_wall - 0.14, u_wall, v0 + 0.04, v0 + 0.34, 0.42, 0.84)


def _furnish_bath(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w = u1 - u0
    d = v1 - v0
    A = {}
    if room["doors"].get("W"):
        # T1/T2/T6/T7: дверь в стене W (умывальник слева, ванна вдоль фасадной стены, унитаз в правом углу)
        blen = min(1.68, w - 0.80)
        bx = u1 - 0.06 - blen
        _bath(B, bx, v1 - 0.80, "u", length=blen)
        A["tub"] = (bx, bx + blen, v1 - 0.80, v1 - 0.06, 0.56)
        _toilet_v(B, u1 - 0.46, v0 + 0.08, +1)
        _basin(B, u0 + 0.85, v0 + 0.06, "S")
        _mirror_on(B, room, "S", u0 + 0.86, 1.15, 1.62, 0.40)
        towel = ("S", u0 + 0.45, u0 + 0.80)
    elif room["doors"].get("N"):
        # T4/T5: дверь в стене v1, ванна поперёк у v0
        blen = w - 0.12
        _bath(B, u0 + 0.06, v0 + 0.06, "u", length=blen)
        A["tub"] = (u0 + 0.06, u0 + 0.06 + blen, v0 + 0.06, v0 + 0.80, 0.56)
        _toilet_u(B, u0, v0 + 0.88, +1)
        _basin(B, u1, v0 + 0.88, "E")
        _mirror_on(B, room, "E", v0 + 0.90, 1.15, 1.62, 0.40)
        towel = ("W", v0 + 0.90, v0 + 1.25)
    else:
        # T3: дверь в стене v0, ванна поперёк у v1
        blen = w - 0.12
        _bath(B, u0 + 0.06, v1 - 0.80, "u", length=blen)
        A["tub"] = (u0 + 0.06, u0 + 0.06 + blen, v1 - 0.80, v1 - 0.06, 0.56)
        _toilet_u(B, u1, v0 + 0.82, -1)
        _basin(B, u0, v0 + 0.82, "W")
        _mirror_on(B, room, "W", v0 + 0.84, 1.15, 1.62, 0.40)
        towel = ("N", u0 + 0.30, u0 + 0.66)
    _ceiling_lamp(B, room, "lamp_off" if arch == "unynie" and rng.random() < 0.5 else "lamp_c")
    # полотенце на стене
    ts, ta, tb = towel
    _wall_item(B, "cloth_red" if rng.random() < 0.5 else "cloth_beige", room, ts, ta, tb, 0.95, 1.38, depth=0.035)
    if arch == "gnev":
        tub = A["tub"]
        B.box("glass", tub[0] + 0.28, tub[0] + 0.43, tub[2] + 0.30, tub[2] + 0.42, 0.014, 0.03)
    if arch == "blud":
        tub = A["tub"]
        for k in range(3):
            cu = tub[0] + 0.35 + k * 0.15
            cv = tub[2] + 0.10
            B.box("lamp_w", cu, cu + 0.06, cv, cv + 0.06, 0.56, 0.66)
            B.box("gold", cu + 0.01, cu + 0.05, cv + 0.01, cv + 0.05, 0.66, 0.70)


# ============================ ПРИХОЖАЯ ============================
def _furnish_hall(B, ap, room, rng, arch, style, entry):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    occ = {}         # side -> [(a,b)] занятые участки стен

    def alloc(sides, length, pad=0.10, margin=0.05):
        for side in sides:
            spans = _free(room, side, pad=pad, extra=occ.get(side, ()))
            for s in spans:
                if s[1] - s[0] >= length + 2 * margin:
                    a = s[0] + margin
                    occ.setdefault(side, []).append((a - 0.05, a + length + 0.05))
                    return side, a
        return None, None

    # вешалка с одеждой на боковой стене (свободный от дверей участок)
    side, a = alloc(("W", "E"), 0.62, margin=0.04)
    if side is not None:
        _wall_item(B, "wood_d", room, side, a, a + 0.62, 1.72, 1.80, depth=0.05)
        for k in range(4):
            hx = a + 0.06 + k * 0.14
            _wall_item(B, "chrome", room, side, hx, hx + 0.03, 1.70, 1.74, depth=0.07, lift=0.05)
        coats = ["cloth_dark", "cloth_beige", "cloth_green", "cloth_red", "fab_blue"]
        for k in range(rng.randint(1, 3)):
            cw = rng.uniform(0.20, 0.28)
            cx = a + 0.05 + k * 0.16
            _wall_item(B, rng.choice(coats), room, side, cx, cx + cw, 0.95 + rng.uniform(0, 0.15), 1.70, depth=0.15, lift=0.07)
    # обувница/тумба (0.50×0.34) и обувь
    side, a = alloc(("W", "E", "S", "N"), 0.50)
    if side is not None:
        _wall_item(B, "wood_m", room, side, a, a + 0.50, 0.0, 0.44, depth=0.34)
        _wall_item(B, "wood_d", room, side, a, a + 0.50, 0.44, 0.47, depth=0.35)
        for k in range(rng.randint(2, 4)):
            sx = a + 0.06 + k * 0.10
            _wall_item(B, "cloth_dark" if k % 2 else "wood_m", room, side, sx, sx + 0.08, 0.47, 0.55, depth=0.20, lift=0.05)
    # зеркало на стене
    side, a = alloc(("S", "W", "E", "N"), 0.42)
    if side is not None:
        _mirror_on(B, room, side, a, 1.05, 1.72, 0.42)
    # коврик у входа
    B.box(rng.choice(["rug_red", "rug_brown", "rug_green"]), u0 + 0.15, u1 - 0.15, v0 + 0.05, v0 + 0.55, 0.012, 0.024)
    _ceiling_lamp(B, room, "lamp_w" if rng.random() < 0.75 else "lamp_off")


def _furnish_corridor(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    occ = {}
    def alloc(sides, length, pad=0.10, margin=0.05):
        for side in sides:
            spans = _free(room, side, pad=pad, extra=occ.get(side, ()))
            for s in spans:
                if s[1] - s[0] >= length + 2 * margin:
                    a = s[0] + margin
                    occ.setdefault(side, []).append((a - 0.05, a + length + 0.05))
                    return side, a
        return None, None
    # ковровая дорожка по центру коридора
    if rng.random() < 0.7:
        B.box(rng.choice(["rug_red", "rug_brown", "rug_blue"]), u0 + 0.30, u1 - 0.30, (v0 + v1) / 2 - 0.24, (v0 + v1) / 2 + 0.24, 0.012, 0.022)
    side, a = alloc(("S",), min(1.0, w * 0.30))
    if side is not None:
        sw = min(1.0, w * 0.30)
        _shelf(B, a, v0 + 0.05, sw, 1.6, 0.25, "wood_d", rng, books=(arch in ("student", "sovet", "sluzh", "gg")))
    if arch in ("alchnost", "gg"):
        side, a = alloc(("S", "N"), 0.52, pad=0.12)
        if side == "S":
            _boxes_stack(B, a, v0 + 0.06, 2, rng, max_w=0.46)
        elif side == "N":
            _boxes_stack(B, a, v1 - 0.52, 2, rng, max_w=0.46)
    if arch == "alkash":
        side, a = alloc(("S", "N"), 0.30, pad=0.12)
        if side == "S":
            _bottles(B, [(a, v0 + 0.12), (a + 0.12, v0 + 0.20)], rng)
        elif side == "N":
            _bottles(B, [(a, v1 - 0.24), (a + 0.12, v1 - 0.18)], rng)
    if arch == "family":
        side, a = alloc(("S", "N"), 0.28, pad=0.12)
        if side == "S":
            B.box("toy_b", a, a + 0.26, v0 + 0.10, v0 + 0.24, 0.014, 0.16)
        elif side == "N":
            B.box("toy_b", a, a + 0.26, v1 - 0.24, v1 - 0.10, 0.014, 0.16)
    _ceiling_lamp(B, room, "lamp_w" if rng.random() < 0.6 else "lamp_off")


def _furnish_storage(B, ap, room, rng, arch, style):
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    kind = room["kind"]
    if kind == "pantry":
        # кладовая-ниша: полки с банками вдоль южной стены (вне двери)
        for k in range(3):
            z = 0.25 + k * 0.55
            B.box("wood_m", u0 + 0.04, u0 + min(w - 0.08, 0.9), v0 + 0.05, v0 + 0.45, z, z + 0.04)
            for j in range(min(4, int((w - 0.1) / 0.16))):
                if rng.random() < 0.8:
                    B.box(rng.choice(["plastic_w", "paper_y", "food", "glass"]), u0 + 0.08 + j * 0.15, u0 + 0.20 + j * 0.15, v0 + 0.10, v0 + 0.30, z + 0.04, z + 0.20 + rng.uniform(0, 0.06))
    else:
        # кладовая/гардеробная: коробки, лыжи, банки, старая утварь
        occ = {}
        def _corners(side):
            # углы стены S/N, перекрытые дверями боковых стен (дверная зона ~0.72 м)
            out = []
            if side not in ("S", "N"):
                return out
            v_wall = v0 if side == "S" else v1
            for side2 in ("W", "E"):
                for (d0, d1) in room.get("doors", {}).get(side2, ()):
                    near = (d0 < v_wall + 0.82) if side == "S" else (d1 > v_wall - 0.82)
                    if near:
                        if side2 == "W":
                            out.append((u0 - 0.5, u0 + 0.80))
                        else:
                            out.append((u1 - 0.80, u1 + 0.5))
            return out
        def alloc(sides, length, pad=0.08, margin=0.06):
            for side in sides:
                spans = _free(room, side, pad=pad, extra=occ.get(side, []) + _corners(side))
                for s in spans:
                    if s[1] - s[0] >= length + 2 * margin:
                        a = s[0] + margin
                        occ.setdefault(side, []).append((a - 0.05, a + length + 0.05))
                        return side, a
            return None, None
        side, a = alloc(("S", "N", "W", "E"), 0.60)
        if side == "S":
            _boxes_stack(B, a, v0 + 0.06, rng.randint(1, 3), rng, max_w=0.56)
        elif side == "N":
            _boxes_stack(B, a, v1 - 0.62, rng.randint(1, 3), rng, max_w=0.56)
        elif side == "W":
            _boxes_stack(B, u0 + 0.06, a, rng.randint(1, 3), rng, max_w=0.56)
        elif side == "E":
            _boxes_stack(B, u1 - 0.62, a, rng.randint(1, 3), rng, max_w=0.56)
        if w >= 2.2:
            side, a = alloc(("S", "N", "W", "E"), 0.60)
            if side == "S":
                _boxes_stack(B, a, v0 + 0.06, rng.randint(1, 2), rng, max_w=0.56)
            elif side == "N":
                _boxes_stack(B, a, v1 - 0.62, rng.randint(1, 2), rng, max_w=0.56)
            elif side == "W":
                _boxes_stack(B, u0 + 0.06, a, rng.randint(1, 2), rng, max_w=0.56)
            elif side == "E":
                _boxes_stack(B, u1 - 0.62, a, rng.randint(1, 2), rng, max_w=0.56)
        # штанга с одеждой вдоль длинной свободной стены (S предпочтительно; там стена коридора/санузла без дверей, кроме T3)
        for side in ("S", "N", "E", "W"):
            spans = _free(room, side, pad=0.08, extra=occ.get(side, []) + _corners(side))
            cand = [s for s in spans if s[1] - s[0] >= 1.10]
            if cand:
                s = max(cand, key=lambda z: z[1] - z[0])
                if side in ("S", "N"):
                    _wall_item(B, "wood_d", room, side, s[0] + 0.05, s[1] - 0.05, 1.90, 1.96, depth=0.07, lift=0.0)
                    for k in range(rng.randint(1, 3)):
                        ca = s[0] + 0.12 + k * 0.38
                        if ca + 0.32 <= s[1] - 0.05:
                            _wall_item(B, "cloth_dark" if k % 2 else "cloth_beige", room, side, ca, ca + 0.32, 1.0, 1.90, depth=0.06, lift=0.0)
                else:
                    _wall_item(B, "wood_d", room, side, s[0] + 0.05, s[1] - 0.05, 1.90, 1.96, depth=0.07, lift=0.0)
                    for k in range(rng.randint(1, 3)):
                        ca = s[0] + 0.12 + k * 0.38
                        if ca + 0.32 <= s[1] - 0.05:
                            _wall_item(B, "cloth_dark" if k % 2 else "cloth_beige", room, side, ca, ca + 0.32, 1.0, 1.90, depth=0.06, lift=0.0)
                break
        # лыжи/доски на полу вдоль стены
        if w > 1.7 and rng.random() < 0.6:
            ss = _free(room, "N", pad=0.08, extra=occ.get("N", ()))
            ss = [s for s in ss if s[1] - s[0] >= 1.4]
            if ss:
                s = ss[0]
                B.box("wood_l", s[0] + 0.1, min(s[1] - 0.1, s[0] + 1.7), v1 - 0.40, v1 - 0.28, 0.014, 0.04)
        _ceiling_lamp(B, room, "lamp_off" if rng.random() < 0.6 else "lamp_c")


def _furnish_hall2(B, ap, room, rng, arch, style):
    # продолжение прихожей (Т3): дорожка, тапки, коробки
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    w, d = u1 - u0, v1 - v0
    B.box(rng.choice(["rug_red", "rug_brown", "rug_green"]), u0 + 0.15, u1 - 0.15, v0 + 0.08, v0 + 0.36, 0.012, 0.024)
    if arch in ("alchnost",):
        _boxes_stack(B, u1 - 0.50, v0 + 0.02, 2, rng, max_w=0.36)
    elif arch == "family":
        B.box("toy_r", u0 + 0.5, u0 + 0.72, v0 + 0.10, v0 + 0.24, 0.014, 0.14)
    if rng.random() < 0.5:
        B.box("wood_d", u0 + 0.25, u0 + 0.42, v0 + 0.14, v0 + 0.31, 0.014, 0.07)
        B.box("wood_d", u0 + 0.46, u0 + 0.63, v0 + 0.14, v0 + 0.31, 0.014, 0.07)


def _door_leaf(B, entry):
    """Открытое дверное полотно внутрь прихожей (все двери квартир открыты — можно войти в любую)."""
    e0, e1 = entry
    B.box("wood_m", e0, e0 + 0.045, 0.025, 0.90, 0.02, 2.02)
    B.box("chrome", e0 + 0.045, e0 + 0.075, 0.78, 0.82, 1.00, 1.08)


def _switch_spot(room):
    """Место для настенного выключателя у двери внутри комнаты: (u, v, сторона_стены) или None."""
    u0, u1, v0, v1 = room["u0"], room["u1"], room["v0"], room["v1"]
    d = room.get("doors", {})
    for side in ("S", "N", "W", "E"):
        for (a0, a1) in d.get(side, ()):
            if side in ("S", "N"):
                for u in (a0 - 0.20, a1 + 0.20):
                    if u0 + 0.12 <= u <= u1 - 0.12:
                        return (u, v0 if side == "S" else v1, side)
            else:
                for v in (a0 - 0.20, a1 + 0.20):
                    if v0 + 0.12 <= v <= v1 - 0.12:
                        return (u0 if side == "W" else u1, v, side)
    return None


def _build_apartment(col, n, z0, ap, M, idx_floor, dry=False, lamps_out=None, fixtures_out=None):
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
    B = _AptBuilder(ap, z0, dry=dry)
    # стены квартиры
    for (matkey, (u0, u1, v0, v1, h0, h1)) in ap["walls"]:
        B.box(wall_keys.get(matkey, matkey), u0, u1, v0, v1, h0, h1)
    _inner_floor_overlay(B, ap, style)
    # обои жилых комнат: у каждой комнаты свои (соседние комнаты — точно разные)
    room_wp = {}
    last_wp = wall_keys["wall_liv"]
    for ri, r in enumerate(ap["rooms"]):
        if r["kind"] != "living":
            continue
        if ap.get("is_gg") and r["u0"] >= ap["w"] - 4.6:
            continue   # комната ГГ — рисуется room_gg, обои её
        choices = [w_ for w_ in WP_CHOICES if w_ != last_wp] or list(WP_CHOICES)
        wp_ = rng.choice(choices)
        room_wp[ri] = wp_
        last_wp = wp_
    # отделка фасадной стены и стен у границ квартиры (нежилые комнаты) + обои по периметру жилых
    for ri, r in enumerate(ap["rooms"]):
        kind = r["kind"]
        if kind == "living":
            if ri in room_wp:
                _overlay_room(B, ap, r, room_wp[ri])
            continue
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
    # дверные полотна квартир — динамические (отдельные створки на петлях, открываются/закрываются по E в Godot);
    # в статичный меш квартиры полотно не входит
    if lamps_out is not None:
        for (lkind, lmat, luc, lvc, lri) in B.lamps:
            lamps_out.append({"kind": lkind, "mat": lmat, "u": luc, "v": lvc, "ri": lri})
    if fixtures_out is not None:
        fixtures_out["tvs"] = list(B.tvs)
        fixtures_out["radios"] = list(B.radios)
        fixtures_out["doors"] = list(ap["entry_local"])
        sw = {}
        for ri_, r_ in enumerate(ap["rooms"]):
            if ap.get("is_gg") and r_["kind"] == "living" and r_["u0"] >= ap["w"] - 4.6:
                continue
            if r_["kind"] in ("living", "hall"):
                sp = _switch_spot(r_)
                if sp is not None:
                    sw[ri_] = sp
        fixtures_out["switches"] = sw
    name = "Кв_%d_%s_%02d" % (n, ap["side"], ap["idx"])
    obj = B.flush(col, name, M)
    return obj, arch


def collect_apt_fixtures(n, z0=None):
    """Данные для атмосферы и интерактива квартир этажа n (dry-run генератора):
    [{ap, arch, lamps:[{kind,mat,u,v,ri}], tvs:[...], radios:[...], switches:{ri:(u,v,side)}}]."""
    hg = _hg()
    if z0 is None:
        z0 = (n - 1) * hg.H_STORY
    out = []
    for ap in plan_floor(n):
        lamps = []
        fx = {}
        _obj, arch = _build_apartment(None, n, z0, ap, None, 0, dry=True, lamps_out=lamps, fixtures_out=fx)
        out.append({"ap": ap, "arch": arch, "lamps": lamps,
                    "tvs": fx.get("tvs", []), "radios": fx.get("radios", []), "switches": fx.get("switches", {}),
                    "doors": fx.get("doors", [0.0, 0.0])})
    return out


def build_floor_interiors(col, n, z0, plan):
    M = _mats()
    built = 0
    for ap in plan:
        obj, arch = _build_apartment(col, n, z0, ap, M, 0)
        if obj is not None:
            built += 1
    print("Этаж %d: квартир с интерьерами — %d" % (n, built))
