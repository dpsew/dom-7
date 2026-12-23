# -*- coding: utf-8 -*-
"""
NPC района «ДОМ 7»: алкаши, бомж и наркоманы в капюшонах.
Процедурные 2D-спрайты в стиле Клавы (толстый контур, приглушённые цвета, 3x суперсэмплинг):
  * npc_<id>.png       — 384x768 RGBA (фигура в полный рост для Sprite3D, billboard fixed Y)
  * npc_<id>_face.png  — 256x256 RGBA (крупный портрет для окна диалога)
Персонажи:
  tolya  — алкаш Толя у гаражей (бутылка, щетина, красное лицо)
  gena   — алкаш Гена у ларька «ПИВО» (бутылка, борода)
  bomzh  — бомж у остановки (пакет, заплатки, рвань)
  temnyy — наркоман Тёмный в открытом гараже (чёрная толстовка, запавшие глаза)
  kostya — наркоман Костя на детской площадке (бордовая толстовка с полосками, сигарета)
  krysa  — наркоман Крыса у магазина (синяя толстовка, бегающие глаза)
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

TEXDIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                       "godot", "assets", "textures"))
W, H = 384, 768
S = 3


def _mix(a, b, k):
    return tuple(int(a[i] * (1 - k) + b[i] * k) for i in range(3)) + (255,)


def _shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


class Pen:
    def __init__(self, img):
        self.d = ImageDraw.Draw(img, "RGBA")
        self.d.fontmode = "1"

    def ell(self, cx, cy, rx, ry, fill=None, outline=None, width=0):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
                       fill=fill, outline=outline, width=int(round(width * S)))

    def poly(self, pts, fill=None, outline=None, width=0):
        if fill is not None:
            self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
        if outline is not None:
            self.d.line([(x * S, y * S) for x, y in pts + [pts[0]]], fill=outline,
                        width=int(round(width * S)), joint="curve")

    def line(self, pts, fill, width):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(round(width * S)), joint="curve")

    def arc(self, cx, cy, rx, ry, a0, a1, fill, width):
        self.d.arc([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
                   start=a0, end=a1, fill=fill, width=int(round(width * S)))

    def rect(self, x0, y0, x1, y1, fill=None, outline=None, width=0):
        self.d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=outline,
                         width=int(round(width * S)))

    def rrect(self, x0, y0, x1, y1, r, fill=None, outline=None, width=0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill,
                                 outline=outline, width=int(round(width * S)))


def mir(pts, cx=192):
    return [(2 * cx - x, y) for x, y in pts]


def _bottle(p, top, ang_deg, length, r, glass, glass_hi, label, cap):
    """Бутылка: цилиндр + горлышко + крышка + этикетка. top — центр горлышка, ang — направление вниз."""
    a = math.radians(ang_deg)
    dx, dy = math.sin(a), math.cos(a)          # ось вниз
    px, py = dy, -dx                            # перпендикуляр
    tx, ty = top
    OL = (22, 18, 20, 255)

    def pt(along, across):
        return (tx + dx * along + px * across, ty + dy * along + py * across)

    # горлышко
    neck = [pt(0, -r * 0.36), pt(0, r * 0.36), pt(length * 0.24, r * 0.36), pt(length * 0.24, -r * 0.36)]
    p.poly(neck, fill=glass, outline=OL, width=3)
    # крышка
    p.poly([pt(-7, -r * 0.44), pt(-7, r * 0.44), pt(2, r * 0.44), pt(2, -r * 0.44)], fill=cap, outline=OL, width=2.5)
    # корпус
    body = [pt(length * 0.22, -r * 0.40), pt(length * 0.22, r * 0.40), pt(length * 0.32, r),
            pt(length * 0.93, r), pt(length, r * 0.72), pt(length, -r * 0.72), pt(length * 0.93, -r),
            pt(length * 0.32, -r)]
    p.poly(body, fill=glass, outline=OL, width=3.2)
    # блик
    p.line([pt(length * 0.36, -r * 0.62), pt(length * 0.86, -r * 0.62)], glass_hi, 3.5)
    # этикетка
    lab = [pt(length * 0.52, -r * 0.94), pt(length * 0.52, r * 0.94), pt(length * 0.78, r * 0.94), pt(length * 0.78, -r * 0.94)]
    p.poly(lab, fill=label, outline=OL, width=2)
    p.line([pt(length * 0.60, -r * 0.60), pt(length * 0.60, r * 0.60)], _shade(label, 0.72), 2.5)
    p.line([pt(length * 0.69, -r * 0.45), pt(length * 0.69, r * 0.45)], _shade(label, 0.72), 2.0)


def draw_hooded(p, c, seed=1):
    """Нарисовать фигуру в капюшоне. c — словарь параметров/цветов."""
    rnd = random.Random(seed)
    OL = (20, 17, 22, 255)
    JK, JKD, JKH = c["jk"], c["jkd"], c["jkh"]
    PANTS, PANTS_D = c["pants"], _shade(c["pants"], 0.72)
    SHOE = (24, 22, 24, 255)
    SKIN, SKIN_D = c["skin"], c["skind"]
    HOOD_IN = c["hood_in"]
    junkie = c.get("junkie", False)
    tilt = c.get("tilt", 0.0)
    drop = c.get("drop", 0.0)            # насколько голова опущена (наклон вниз)
    fx = 192 + tilt

    # --- тень под ногами ---
    p.ell(192, 748, 112, 15, fill=(0, 0, 0, 78))

    # --- ботинки ---
    for sx in (-1, 1):
        cx = 192 + sx * 44
        p.ell(cx + sx * 4, 738, 42, 19, fill=SHOE, outline=OL, width=5)
        p.line([(cx - 26, 748), (cx + 32, 748)], (62, 58, 56, 255), 5)       # подошва
        p.arc(cx + sx * 4, 732, 27, 9, 200, 320, (72, 68, 72, 255), 3)        # блик носка

    # --- штаны ---
    leg_l = [(124, 512), (186, 512), (176, 610), (164, 700), (158, 742), (116, 742), (118, 690), (122, 610)]
    leg_r = mir(leg_l)
    p.poly(leg_l, fill=PANTS, outline=OL, width=5.5)
    p.poly(leg_r, fill=PANTS, outline=OL, width=5.5)
    # тени/складки
    p.line([(150, 560), (144, 680), (142, 738)], PANTS_D, 4)
    p.line([(234, 560), (240, 680), (242, 738)], PANTS_D, 4)
    p.line([(128, 628), (160, 636)], PANTS_D, 3.5)
    p.line([(224, 636), (256, 628)], PANTS_D, 3.5)
    p.line([(134, 676), (156, 682)], PANTS_D, 3)
    p.line([(228, 682), (250, 676)], PANTS_D, 3)
    if junkie:
        # заплатка на колене
        p.poly([(132, 600), (168, 604), (166, 636), (130, 632)], fill=_mix(PANTS, (30, 30, 34, 255), 0.5),
               outline=PANTS_D, width=2.5)
        p.line([(138, 610), (162, 613)], PANTS_D, 2)
    if c.get("patches"):
        p.poly([(212, 580), (248, 588), (246, 622), (214, 614)], fill=c["patches"][0], outline=OL, width=2.5)
        p.line([(222, 592), (238, 600)], _shade(c["patches"][0], 0.7), 2.5)

    # --- торс (толстовка/куртка) ---
    torso = [(104, 330), (124, 282), (260, 282), (280, 330), (300, 420), (298, 500), (290, 552),
             (94, 552), (86, 500), (84, 420)]
    p.poly(torso, fill=JK, outline=OL, width=6)
    # боковые тени
    p.poly([(84, 420), (104, 330), (118, 330), (112, 430), (118, 520), (94, 552), (86, 500)], fill=JKD)
    p.poly(mir([(84, 420), (104, 330), (118, 330), (112, 430), (118, 520), (94, 552), (86, 500)]), fill=JKD)
    # блик на груди
    p.arc(192, 330, 62, 46, 205, 335, JKH, 5)
    # складки у пояса
    p.line([(112, 520), (150, 534), (190, 536)], JKD, 4)
    p.line([(272, 520), (236, 534), (196, 536)], JKD, 4)
    # резинка-пояс
    p.poly([(98, 536), (286, 536), (290, 552), (94, 552)], fill=JKD, outline=OL, width=4)
    for k in range(9):
        xx = 110 + k * 20.5
        p.line([(xx, 538), (xx - 1, 550)], _shade(JKD, 0.8), 2.2)

    if c.get("zip"):
        # куртка на молнии: воротник-стойка, планка, лацканы
        p.line([(192, 300), (192, 538)], JKD, 5.5)
        p.line([(192, 300), (192, 538)], JKH, 2.0)
        p.line([(174, 288), (192, 326)], OL, 3.5)
        p.line([(210, 288), (192, 326)], OL, 3.5)
        p.rect(188, 318, 196, 336, fill=(150, 140, 120, 255), outline=OL, width=1.8)   # собачка молнии
        # нагрудный карман
        p.poly([(214, 360), (266, 360), (266, 398), (240, 406), (214, 398)], fill=_mix(JK, JKD, 0.4), outline=JKD, width=3)
        p.line([(218, 364), (262, 364)], OL, 2)
    else:
        # карман-кенгуру
        p.poly([(136, 446), (248, 446), (262, 530), (122, 530)], fill=_mix(JK, JKD, 0.45), outline=JKD, width=3.5)
        p.line([(150, 460), (140, 520)], JKD, 3)
        p.line([(234, 460), (244, 520)], JKD, 3)

    if c.get("stripes"):
        # три полоски вдоль плеч/рукавов (как у «адидаса»)
        for sx in (-1, 1):
            for k in range(3):
                off = k * 8.0
                if sx < 0:
                    pts = [(108 + off, 330), (96 + off, 400), (92 + off, 470)]
                else:
                    pts = [(276 - off, 330), (288 - off, 400), (292 - off, 470)]
                p.line(pts, c.get("stripe_col", (196, 190, 178, 255)), 4.2)

    # --- грязь/пятна на одежде ---
    for _ in range(c.get("stains", 5)):
        sx_ = rnd.uniform(100, 284)
        sy_ = rnd.uniform(340, 528)
        rx_ = rnd.uniform(8, 22)
        ry_ = rnd.uniform(6, 13)
        p.ell(sx_, sy_, rx_, ry_, fill=(20, 16, 12, rnd.randint(26, 58)))

    # --- заплатки на рукавах/груди ---
    for (px_, py_, pw_, ph_, pc_) in c.get("patch_list", []):
        p.poly([(px_, py_), (px_ + pw_, py_ + 2), (px_ + pw_ - 2, py_ + ph_), (px_ + 2, py_ + ph_ - 2)],
               fill=pc_, outline=OL, width=2.5)
        for k in range(3):
            p.line([(px_ + 5, py_ + 6 + k * (ph_ - 12) / 2.0), (px_ + pw_ - 6, py_ + 6 + k * (ph_ - 12) / 2.0)],
                   _shade(pc_, 0.72), 2)

    # --- руки ---
    prop = c.get("prop", "none")
    if prop == "bottle":
        # левая рука в кармане
        arm_l = [(86, 336), (116, 326), (112, 420), (122, 486), (96, 518), (70, 506), (68, 420)]
        p.poly(arm_l, fill=JK, outline=OL, width=5.5)
        p.line([(80, 380), (76, 476)], JKD, 4)
        p.line([(96, 486), (122, 486)], OL, 4)         # вход в карман
        # правая рука согнута, держит бутылку
        arm_r = [(268, 330), (296, 340), (322, 420), (330, 500), (302, 520), (286, 470), (276, 420)]
        p.poly(arm_r, fill=JK, outline=OL, width=5.5)
        p.line([(288, 380), (300, 470)], JKD, 4)
        p.ell(313, 520, 21, 19, fill=SKIN, outline=OL, width=4.5)       # кисть
        p.line([(302, 515), (322, 512)], SKIN_D, 3)
        p.line([(303, 524), (322, 521)], SKIN_D, 3)
        _bottle(p, (312, 534), c.get("bottle_ang", -7), c.get("bottle_len", 138), c.get("bottle_r", 21),
                c["bottle"], c["bottle_hi"], c["bottle_label"], c["bottle_cap"])
        # пальцы поверх бутылки
        p.ell(311, 534, 17, 9, fill=SKIN, outline=OL, width=3.5)
    elif prop == "bag":
        # левая рука в кармане
        arm_l = [(86, 336), (116, 326), (112, 420), (122, 486), (96, 518), (70, 506), (68, 420)]
        p.poly(arm_l, fill=JK, outline=OL, width=5.5)
        p.line([(80, 380), (76, 476)], JKD, 4)
        p.line([(96, 486), (122, 486)], OL, 4)
        # правая рука с пакетом
        arm_r = [(268, 330), (296, 340), (318, 424), (322, 486), (294, 502), (284, 452), (274, 420)]
        p.poly(arm_r, fill=JK, outline=OL, width=5.5)
        p.line([(286, 380), (296, 456)], JKD, 4)
        # пакет
        BAG = c.get("bag_col", (36, 52, 46, 240))
        BAGD = _shade(BAG, 0.72)
        p.line([(300, 498), (288, 528)], BAGD, 4.5)          # ручки
        p.line([(312, 500), (330, 526)], BAGD, 4.5)
        bag = [(282, 526), (338, 522), (352, 600), (344, 648), (330, 660), (310, 650), (292, 662),
               (274, 646), (268, 592)]
        p.poly(bag, fill=BAG, outline=OL, width=5)
        p.line([(292, 548), (286, 620)], BAGD, 4)
        p.line([(322, 544), (332, 614)], BAGD, 4)
        p.poly([(286, 592), (336, 588), (338, 620), (284, 624)], fill=c.get("bag_label", (170, 150, 96, 255)), outline=OL, width=2.5)
        p.line([(296, 600), (328, 598)], OL, 2.5)
        p.line([(294, 612), (320, 610)], OL, 2.5)
        p.ell(306, 512, 19, 17, fill=SKIN, outline=OL, width=4.5)      # кисть поверх ручек
    else:
        # обе руки в карманах (наркоманы)
        for sx in (-1, 1):
            arm = [(86, 336), (116, 326), (114, 420), (124, 486), (98, 520), (70, 508), (66, 420)]
            if sx > 0:
                arm = mir(arm)
            p.poly(arm, fill=JK, outline=OL, width=5.5)
            p.line([(78, 384), (74, 480)] if sx < 0 else [(306, 384), (310, 480)], JKD, 4)
            p.line([(96, 488), (122, 488)] if sx < 0 else [(262, 488), (288, 488)], OL, 4)
            if c.get("stripes"):
                for k in range(3):
                    off = k * 7.5
                    if sx < 0:
                        pts = [(88 + off, 346), (74 + off, 420), (76 + off, 484)]
                    else:
                        pts = [(296 - off, 346), (310 - off, 420), (308 - off, 484)]
                    p.line(pts, c.get("stripe_col", (196, 190, 178, 255)), 4.0)

    # --- капюшон ---
    hy = 176 + drop
    # внешний контур капюшона
    hood = [(118 + tilt * 0.4, 322), (104 + tilt * 0.5, 240), (118 + tilt * 0.6, 150), (160 + tilt * 0.8, 84 + drop),
            (192 + tilt, 68 + drop), (228 + tilt * 0.8, 86 + drop), (266 + tilt * 0.6, 150), (280 + tilt * 0.5, 240),
            (268 + tilt * 0.4, 322), (236, 348), (192, 356), (150, 348)]
    p.poly(hood, fill=JK, outline=OL, width=6.5)
    # тень у основания капюшона на плечах
    p.line([(140, 322), (166, 346), (192, 352), (218, 346), (246, 322)], JKD, 5)
    # складки капюшона
    p.line([(126 + tilt * 0.5, 250), (140 + tilt * 0.5, 296)], JKD, 4)
    p.line([(258 + tilt * 0.5, 250), (244 + tilt * 0.5, 296)], JKD, 4)
    p.arc(192 + tilt, hy - 8, 84, 102, 248, 292, JKH, 4.5)             # блик по верху
    # внутренняя тень капюшона
    p.ell(192 + tilt, hy + 14, 66, 82, fill=HOOD_IN)
    p.ell(192 + tilt, hy + 10, 60, 76, outline=JKD, width=3)

    # --- лицо ---
    fy = hy + 26
    face_cx = fx
    p.ell(face_cx, fy + 4, 46, 58, fill=SKIN, outline=OL, width=4.5)
    # тени на щеках/подбородке
    p.arc(face_cx, fy + 4, 44, 56, 25, 155, SKIN_D, 4.5)
    if junkie:
        # впалые щёки
        p.ell(face_cx - 28, fy + 20, 11, 20, fill=_mix(SKIN, (40, 44, 52, 255), 0.55))
        p.ell(face_cx + 28, fy + 20, 11, 20, fill=_mix(SKIN, (40, 44, 52, 255), 0.55))
        p.ell(face_cx, fy + 34, 28, 10, fill=_mix(SKIN, (60, 60, 64, 255), 0.35))   # небритый подбородок
        # ссадины/прыщи
        rnd2 = random.Random(seed + 7)
        for _ in range(4):
            ax = face_cx + rnd2.uniform(-30, 30)
            ay = fy + rnd2.uniform(4, 44)
            p.ell(ax, ay, rnd2.uniform(2.2, 3.6), rnd2.uniform(2.2, 3.2), fill=(150, 70, 74, 190))
    if c.get("beard", 0) > 0:
        # щетина/борода по нижней челюсти
        b = c["beard"]
        rnd3 = random.Random(seed + 21)
        for _ in range(int(70 * b)):
            a = rnd3.uniform(0.12, 0.88) * math.pi
            rr_ = rnd3.uniform(0.78, 1.0)
            bx_ = face_cx + math.cos(a) * 44 * rr_
            by_ = fy + 4 + math.sin(a) * 55 * rr_
            if by_ < fy + 14:
                continue
            p.ell(bx_, by_, 1.9, 2.3, fill=(52, 40, 36, int(150 + 70 * b)))
        if b >= 0.9:
            # густая борода: сплошная масса по подбородку
            p.poly([(face_cx - 34, fy + 28), (face_cx - 22, fy + 52), (face_cx, fy + 64), (face_cx + 22, fy + 52),
                    (face_cx + 34, fy + 28), (face_cx + 22, fy + 42), (face_cx, fy + 46), (face_cx - 22, fy + 42)],
                   fill=(58, 44, 38, 235), outline=OL, width=3)
            p.line([(face_cx - 14, fy + 48), (face_cx, fy + 56), (face_cx + 14, fy + 48)], (90, 70, 60, 255), 2.5)

    # глаза
    ey = fy - 6
    if junkie:
        for sx in (-1, 1):
            ex = face_cx + sx * 20
            p.ell(ex, ey + 2, 17, 13, fill=(52, 60, 78, 150))           # тёмные круги
            p.ell(ex, ey, 11.5, 7.5, fill=(226, 226, 218, 255), outline=OL, width=2.6)   # белок
            pr = c.get("pupil", 5.0)
            p.ell(ex + c.get("look", 0.0) * sx, ey + 0.5, pr, pr, fill=(22, 22, 28, 255))
            p.ell(ex - 2.5, ey - 2.0, 1.6, 1.6, fill=(255, 255, 255, 230))
            p.arc(ex, ey, 14, 9.5, 190, 350, (40, 32, 44, 255), 4.5)      # верхнее веко
            p.arc(ex, ey + 14, 15, 9, 20, 160, _mix(SKIN, (60, 64, 76, 255), 0.55), 3.2)  # мешок
    else:
        for sx in (-1, 1):
            ex = face_cx + sx * 19
            p.ell(ex, ey, 9.5, 5.5, fill=(236, 226, 214, 255), outline=OL, width=2.6)
            p.ell(ex, ey + 0.4, 4.6, 4.6, fill=(44, 34, 30, 255))
            p.arc(ex, ey, 12, 7, 190, 350, (120, 62, 52, 255), 3.0)       # красноватое веко
            p.arc(ex, ey + 11, 13, 7, 25, 155, SKIN_D, 3.5)               # мешки
            p.line([(ex - 12, ey + 2), (ex - 16, ey - 1)], (150, 78, 66, 255), 2.4)   # лопнувшие сосуды
    # брови
    if junkie:
        p.line([(face_cx - 32, ey - 17), (face_cx - 10, ey - 13)], OL, 5.0)
        p.line([(face_cx + 32, ey - 15), (face_cx + 10, ey - 16)], OL, 5.0)
    else:
        p.line([(face_cx - 32, ey - 15), (face_cx - 10, ey - 19)], (74, 56, 46, 255), 5.5)
        p.line([(face_cx + 32, ey - 15), (face_cx + 10, ey - 18)], (74, 56, 46, 255), 5.5)
    # нос
    if junkie:
        p.line([(face_cx + 1, ey + 6), (face_cx - 3, ey + 20), (face_cx + 6, ey + 23)], SKIN_D, 3.5)
        # сопля/блеск под носом
        p.line([(face_cx + 3, ey + 24), (face_cx + 5, ey + 28)], (190, 214, 220, 230), 2.2)
    else:
        p.ell(face_cx, ey + 16, 11, 10, fill=(214, 120, 104, 200))
        p.line([(face_cx + 2, ey + 6), (face_cx - 3, ey + 20), (face_cx + 5, ey + 23)], (170, 88, 76, 255), 3.6)
        p.ell(face_cx - 4, ey + 22, 2.4, 1.8, fill=(80, 40, 36, 255))
        p.ell(face_cx + 5, ey + 22.5, 2.4, 1.8, fill=(80, 40, 36, 255))
    # рот
    my = fy + 34
    if c.get("cig"):
        p.line([(face_cx - 14, my), (face_cx + 2, my + 2)], OL, 4.2)
        p.poly([(face_cx + 6, my - 2), (face_cx + 34, my + 2), (face_cx + 34, my + 8), (face_cx + 6, my + 5)],
               fill=(236, 232, 220, 255), outline=OL, width=2.2)
        p.ell(face_cx + 35, my + 5, 3.6, 3.6, fill=(255, 120, 40, 255), outline=(120, 40, 20, 255), width=1.5)
        # дымок
        p.arc(face_cx + 44, my - 12, 8, 12, 150, 330, (200, 200, 205, 95), 4)
    elif junkie:
        p.line([(face_cx - 13, my + 2), (face_cx - 2, my), (face_cx + 13, my + 3)], OL, 4.0)
        p.line([(face_cx - 8, my + 6), (face_cx + 8, my + 6)], SKIN_D, 2.4)     # потрескавшаяся нижняя губа
    else:
        p.line([(face_cx - 17, my + 2), (face_cx - 2, my - 1), (face_cx + 16, my + 3)], OL, 4.6)
        p.line([(face_cx - 8, my + 9), (face_cx + 8, my + 9)], SKIN_D, 3.0)
    # морщины на лбу
    p.line([(face_cx - 20, fy - 28), (face_cx - 4, fy - 30)], SKIN_D, 2.4)
    p.line([(face_cx + 4, fy - 30), (face_cx + 20, fy - 28)], SKIN_D, 2.4)

    # --- козырёк капюшона поверх лба ---
    visor = [(face_cx - 50, hy - 12), (face_cx - 34, hy - 40), (face_cx, hy - 48), (face_cx + 34, hy - 40),
             (face_cx + 50, hy - 12), (face_cx + 36, hy - 22), (face_cx + 14, hy - 12), (face_cx - 6, hy - 8),
             (face_cx - 26, hy - 14), (face_cx - 38, hy - 22)]
    p.poly(visor, fill=_mix(JK, JKD, 0.35), outline=OL, width=5.5)
    p.arc(face_cx, hy - 18, 44, 26, 200, 340, JKH, 3.5)
    # швы капюшона сверху
    p.line([(face_cx - 8, hy - 106 + 2), (face_cx - 2, hy - 92)], JKD, 3.5)
    p.line([(face_cx + 8, hy - 106 + 2), (face_cx + 2, hy - 92)], JKD, 3.5)
    # шнурки капюшона
    if c.get("strings", True):
        sc = c.get("string_col", (196, 186, 164, 255))
        lx = face_cx - 16
        rx_ = face_cx + 16
        p.line([(lx, hy + 66), (lx - 6, hy + 96), (lx - 2, hy + 124)], sc, 4.6)
        p.line([(rx_, hy + 66), (rx_ + 6, hy + 92), (rx_ + 3, hy + 116)], sc, 4.6)
        p.rrect(lx - 6, hy + 122, lx + 2, hy + 134, 2, fill=(40, 38, 40, 255))
        p.rrect(rx_ - 1, hy + 114, rx_ + 7, hy + 126, 2, fill=(40, 38, 40, 255))


def render(c, seed):
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    p = Pen(img)
    draw_hooded(p, c, seed)
    out = img.resize((W, H), Image.LANCZOS)
    return out


NPCS = {
    "tolya": {
        "jk": (98, 84, 64, 255), "jkd": (62, 52, 40, 255), "jkh": (134, 118, 92, 255),
        "pants": (52, 48, 44, 255), "skin": (226, 162, 132, 255), "skind": (176, 106, 88, 255),
        "hood_in": (34, 26, 22, 255), "beard": 0.85, "zip": True, "prop": "bottle", "tilt": 5.0, "drop": 4.0,
        "bottle": (42, 82, 46, 255), "bottle_hi": (110, 160, 110, 255), "bottle_label": (188, 168, 118, 255),
        "bottle_cap": (150, 130, 70, 255), "bottle_ang": -8.0, "stains": 7, "stripe_col": None, "strings": False,
    },
    "gena": {
        "jk": (56, 82, 66, 255), "jkd": (34, 52, 40, 255), "jkh": (88, 116, 94, 255),
        "pants": (40, 40, 48, 255), "skin": (214, 170, 140, 255), "skind": (162, 112, 92, 255),
        "hood_in": (18, 28, 22, 255), "beard": 1.0, "zip": False, "prop": "bottle", "tilt": -6.0, "drop": 7.0,
        "bottle": (92, 54, 24, 255), "bottle_hi": (150, 100, 56, 255), "bottle_label": (160, 42, 34, 255),
        "bottle_cap": (170, 150, 90, 255), "bottle_ang": 6.0, "stains": 8, "strings": True,
        "string_col": (150, 150, 138, 255), "patch_list": [(226, 388, 38, 34, (110, 78, 44, 255))],
    },
    "bomzh": {
        "jk": (78, 74, 80, 255), "jkd": (46, 44, 52, 255), "jkh": (110, 106, 114, 255),
        "pants": (56, 46, 38, 255), "skin": (198, 158, 132, 255), "skind": (146, 106, 88, 255),
        "hood_in": (26, 22, 26, 255), "beard": 1.0, "zip": False, "prop": "bag", "tilt": 7.0, "drop": 6.0,
        "bag_col": (34, 50, 46, 242), "bag_label": (168, 144, 88, 255), "stains": 12, "strings": True,
        "string_col": (180, 170, 150, 255), "patches": [(118, 72, 52, 255), (58, 78, 110, 255)],
        "patch_list": [(134, 352, 40, 34, (96, 66, 42, 255)), (102, 430, 30, 28, (56, 78, 112, 255))],
    },
    "temnyy": {
        "jk": (30, 30, 38, 255), "jkd": (14, 14, 20, 255), "jkh": (60, 60, 72, 255),
        "pants": (22, 22, 28, 255), "skin": (188, 196, 182, 255), "skind": (126, 136, 134, 255),
        "hood_in": (6, 6, 9, 255), "junkie": True, "prop": "none", "tilt": 0.0, "drop": 9.0,
        "pupil": 5.6, "stains": 6, "stripe_col": None, "strings": True, "string_col": (120, 122, 130, 255),
    },
    "kostya": {
        "jk": (96, 34, 42, 255), "jkd": (58, 18, 26, 255), "jkh": (136, 58, 66, 255),
        "pants": (30, 30, 36, 255), "skin": (190, 194, 184, 255), "skind": (128, 138, 134, 255),
        "hood_in": (16, 6, 8, 255), "junkie": True, "stripes": True, "stripe_col": (198, 190, 176, 255),
        "prop": "none", "tilt": -5.0, "drop": 5.0, "cig": True, "pupil": 5.0, "stains": 5,
        "strings": False,
    },
    "krysa": {
        "jk": (32, 50, 78, 255), "jkd": (16, 28, 48, 255), "jkh": (62, 84, 118, 255),
        "pants": (34, 34, 40, 255), "skin": (192, 194, 186, 255), "skind": (130, 138, 140, 255),
        "hood_in": (8, 10, 16, 255), "junkie": True, "prop": "none", "tilt": 6.0, "drop": 2.0,
        "pupil": 4.2, "look": 2.0, "stains": 6, "strings": True, "string_col": (170, 178, 190, 255),
        "patch_list": [(206, 500, 34, 30, (64, 72, 54, 255))],
    },
    "kolyan": {
        "jk": (46, 64, 96, 255), "jkd": (26, 38, 62, 255), "jkh": (78, 100, 138, 255),
        "pants": (42, 40, 44, 255), "skin": (222, 166, 136, 255), "skind": (172, 108, 90, 255),
        "hood_in": (20, 26, 40, 255), "beard": 0.45, "zip": False, "prop": "bottle", "tilt": 4.0, "drop": 5.0,
        "bottle": (44, 80, 50, 255), "bottle_hi": (112, 158, 112, 255), "bottle_label": (176, 152, 96, 255),
        "bottle_cap": (160, 138, 80, 255), "bottle_ang": 5.0, "stains": 8, "strings": True,
        "string_col": (180, 186, 196, 255), "patch_list": [(212, 430, 36, 32, (110, 82, 50, 255))],
    },
    "petrovich": {
        "jk": (86, 68, 52, 255), "jkd": (52, 40, 30, 255), "jkh": (120, 98, 76, 255),
        "pants": (46, 42, 38, 255), "skin": (214, 164, 134, 255), "skind": (156, 104, 84, 255),
        "hood_in": (26, 20, 16, 255), "beard": 1.0, "zip": False, "prop": "none", "tilt": -4.0, "drop": 4.0,
        "stains": 10, "strings": True, "string_col": (164, 156, 140, 255),
        "patch_list": [(136, 360, 42, 36, (72, 86, 70, 255))],
    },
}


def main():
    os.makedirs(TEXDIR, exist_ok=True)
    for i, (nid, c) in enumerate(NPCS.items()):
        full = render(c, 100 + i * 13)
        path = os.path.join(TEXDIR, "npc_%s.png" % nid)
        full.save(path)
        # портрет для диалога: голова + плечи (кроп 256x256 из области 236x236 вокруг головы)
        bbox = (int((192 - 120)), int((56)), int((192 + 120)), int((56 + 240)))
        face = Image.new("RGBA", (256, 256), (26, 30, 40, 255))
        crop = full.crop(bbox)
        crop.thumbnail((256, 256), Image.LANCZOS)
        face.alpha_composite(crop, ((256 - crop.width) // 2, 256 - crop.height))
        fpath = os.path.join(TEXDIR, "npc_%s_face.png" % nid)
        face.save(fpath)
        print("saved", path, "and", fpath)


if __name__ == "__main__":
    main()
