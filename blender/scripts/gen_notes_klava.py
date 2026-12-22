# -*- coding: utf-8 -*-
"""
Генератор текстур для прототипа «ДОМ 7»:
  * 9 записок (game/godot/assets/textures/notes/note_01..09.png), 512x720;
  * портрет Клавы-ключницы (game/godot/assets/textures/klava_portrait.png), 512x640 RGBA.
Запуск: python gen_notes_klava.py
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

TEXDIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "textures"))
NOTES_DIR = os.path.join(TEXDIR, "notes")
os.makedirs(NOTES_DIR, exist_ok=True)
FONTS = r"C:\Windows\Fonts"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def fit_font(name, text, max_w, size, min_size=12):
    s = size
    while s > min_size:
        f = font(name, s)
        bb = f.getbbox(text)
        if bb[2] - bb[0] <= max_w:
            return f
        s -= 1
    return font(name, min_size)


def gnoise(h, w, sx, sy, seed):
    rng = np.random.default_rng(seed)
    white = rng.normal(size=(h, w))
    F = np.fft.fft2(white)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    filt = np.exp(-2.0 * (math.pi ** 2) * ((fx * sx) ** 2 + (fy * sy) ** 2))
    n = np.fft.ifft2(F * filt).real
    lo, hi = np.percentile(n, 2), np.percentile(n, 98)
    return np.clip((n - lo) / (hi - lo + 1e-9), 0.0, 1.0)


# ===================================================================== ЗАПИСКИ
NOTES = [
    ("note_01.png", "print", "ОБЪЯВЛЕНИЕ", [
        "УВАЖАЕМЫЕ ЖИЛЬЦЫ!", "",
        "Лифт не работает.", "Ремонт не планируется.",
        "Просьба не курить в подъезде", "и не шуметь после 23:00.", "",
        "Администрация.", "",
        "P.S. Выше своего этажа", "не поднимайтесь.", "Вам там не рады."]),
    ("note_02.png", "hand", "День 47", [
        "Опять не вышел.", "Завтра точно выйду. Наверное.", "Ещё одна катка — и всё.", "",
        "Клава сказала, что считает", "мои попытки.", "Интересно, что она с них имеет."]),
    ("note_03.png", "hand", "без даты", [
        "Я не помню, когда последний раз", "выходил из комнаты.",
        "Доставка. Энергетики. Ещё один заказ.", "",
        "Клава приходила сегодня. Сказала,", "что я должен пройти все семь.",
        "Я не помню, чтобы я ей что-то был должен.", "Или помню?"]),
    ("note_04.png", "hand", "Этаж 2", [
        "У них всё есть: отпуск, девушки,", "машины, фотографии в соцсетях.",
        "А у меня — сорок семь минут", "до следующей игры.", "",
        "Я лучше их. Правда. Правда же?"]),
    ("note_05.png", "hand", "Этаж 3", [
        "Ещё один заказ. Ещё один стакан.", "Ещё одна банка. Ещё одна коробка.", "",
        "Желудок уже не болит.", "Это ведь плохо, да?"]),
    ("note_06.png", "hand", "Этаж 4", [
        "Она не смотрит на тебя.", "Она вообще не знает,", "что ты есть.",
        "Закрой вкладку. Закрой вкладку.", "Закрой вкладку.", "",
        "Ты открыл её снова."]),
    ("note_07.png", "hand", "Этаж 5", [
        "Тише.", "Если сидеть тихо, он подумает,", "что дома никого нет.",
        "Не отвечай им. Не пиши в чат.", "Не бей по столу.", "",
        "Он всё равно знает, что ты здесь."]),
    ("note_08.png", "hand", "Этаж 6", [
        "Всё это моё: эти обои,", "этот компьютер, эта пыль.",
        "Я никому ничего не отдам.", "Даже если это единственное,", "что у меня есть."]),
    ("note_09.png", "hand", "Этаж 7", [
        "Никто не придёт. Никто не звонит.", "Дверь открыта. Ты можешь просто выйти.",
        "Тебе никто не мешает.", "", "Кроме тебя."]),
]


def make_note(fname, style, title, lines, seed):
    W, H = 512, 720
    rng = random.Random(seed)
    # бумага: тёплый пожелтевший лист + пятна и потёртости
    arr = np.zeros((H, W, 3), float)
    base = np.array([214, 203, 172], float) if style == "hand" else np.array([208, 206, 194], float)
    arr += base
    m = gnoise(H, W, 90, 90, seed)[..., None]
    arr *= (0.86 + 0.26 * m)
    # пятна
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(3):
        cx0, cy0 = rng.randint(40, W - 40), rng.randint(40, H - 40)
        R = rng.uniform(40, 120)
        d = np.sqrt((xx - cx0) ** 2 + (yy - cy0) ** 2)
        w_ = np.clip(1 - d / R, 0, 1) ** 2 * rng.uniform(0.15, 0.3)
        arr = arr * (1 - w_[..., None]) + np.array([150, 118, 78], float) * w_[..., None]
    # затемнение краёв
    ex = np.minimum(xx, W - 1 - xx) / 46.0
    ey = np.minimum(yy, H - 1 - yy) / 46.0
    edge = np.clip(np.minimum(ex, ey), 0, 1) ** 0.6
    arr *= (0.72 + 0.28 * edge[..., None])
    g = (gnoise(H, W, 1.3, 1.3, seed + 3) - 0.5)
    arr += 12 * g[..., None]
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    # сгиб пополам
    d.line([(0, H // 2), (W, H // 2)], fill=(245, 238, 220, 55), width=2)
    d.line([(0, H // 2 + 2), (W, H // 2 + 2)], fill=(90, 76, 58, 46), width=2)
    # мелкие царапины/волоски
    for _ in range(10):
        x0, y0 = rng.randint(10, W - 10), rng.randint(10, H - 10)
        d.line([(x0, y0), (x0 + rng.randint(-20, 20), y0 + rng.randint(-12, 12))], fill=(120, 100, 76, 40), width=1)
    ink = (38, 34, 52, 255) if style == "hand" else (34, 34, 40, 255)
    ink2 = (52, 48, 72, 235)
    if style == "print":
        head_font = font("arialbd.ttf", 40)
        d.text((W // 2, 44), title, font=head_font, fill=ink, anchor="ma")
        d.line([(W // 2 - 120, 100), (W // 2 + 120, 100)], fill=ink, width=3)
        y = 132
        for ln in lines:
            if ln:
                f = fit_font("arialbd.ttf", ln, 440, 27)
                d.text((W // 2, y), ln, font=f, fill=ink, anchor="ma")
                y += 40
            else:
                y += 24
    else:
        head_font = fit_font("segoeprb.ttf", title, 400, 40)
        d.text((W // 2 + rng.randint(-8, 8), 40), title, font=head_font, fill=ink, anchor="ma")
        ux0 = W // 2 - (head_font.getbbox(title)[2] - head_font.getbbox(title)[0]) // 2
        ux1 = W // 2 + (head_font.getbbox(title)[2] - head_font.getbbox(title)[0]) // 2
        d.line([(ux0, 98), (ux0 + rng.randint(-20, 0) + 6, 104)], fill=ink, width=3)
        d.line([(ux1 - 20, 104), (ux1 + rng.randint(-4, 14), 99)], fill=ink, width=3)
        y = 138
        for ln in lines:
            if ln:
                f = fit_font("segoepr.ttf", ln, 430, 31)
                xoff = rng.randint(-8, 8)
                d.text((46 + xoff, y), ln, font=f, fill=ink if rng.random() < 0.75 else ink2)
                y += 44 + rng.randint(-3, 4)
            else:
                y += 22
        # пара каракулей внизу
        if seed % 2 == 0 and y < H - 60:
            cx0 = W - 110
            cy0 = H - 78
            d.arc([cx0 - 20, cy0 - 16, cx0 + 20, cy0 + 16], 190, 350, fill=ink2, width=3)
            d.line([(cx0 - 20, cy0), (cx0 - 20, cy0 + 22)], fill=ink2, width=3)
            d.line([(cx0 - 26, cy0 + 14), (cx0 - 14, cy0 + 14)], fill=ink2, width=3)
            d.line([(cx0 - 20, cy0 + 22), (cx0 - 20, cy0 + 30)], fill=ink2, width=3)
            d.line([(cx0 - 20, cy0 + 26), (cx0 - 12, cy0 + 26)], fill=ink2, width=3)
        if seed % 3 == 1 and y < H - 50:
            d.line([(48, H - 56), (48 + rng.randint(100, 190), H - 60)], fill=ink2, width=2)
    im.save(os.path.join(NOTES_DIR, fname))
    print("saved note", fname)


# ===================================================================== КЛАВА
def make_klava():
    S = 3
    W, H = 512, 640
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    OL = (66, 36, 50, 255)
    SKIN = (255, 226, 206, 255)
    SKIN_SH = (240, 198, 180, 255)
    HAIR = (112, 70, 50, 255)
    HAIR_SH = (74, 44, 34, 255)
    HAIR_HI = (170, 116, 82, 255)
    WHITE = (252, 248, 242, 255)
    BLOUSE = (244, 240, 234, 255)
    BLOUSE_SH = (212, 206, 204, 255)
    RED = (214, 54, 46, 255)
    RED_SH = (168, 34, 38, 255)
    IRIS = (86, 166, 148, 255)
    IRIS_D = (42, 92, 86, 255)
    IRIS_L = (146, 218, 182, 255)
    PUPIL = (30, 24, 34, 255)
    LASH = (56, 30, 44, 255)
    BLUSH = (255, 206, 192, 255)
    FRECK = (212, 146, 122, 255)
    GOLD = (232, 182, 88, 255)
    GOLD_D = (158, 108, 46, 255)

    def sc(pts):
        return [(x * S, y * S) for x, y in pts]

    def ell(cx, cy, rx, ry, fill=None, outline=None, width=0):
        d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
                  fill=fill, outline=outline, width=int(round(width * S)))

    def poly(pts, fill=None, outline=None, width=0):
        if fill is not None:
            d.polygon(sc(pts), fill=fill)
        if outline is not None:
            d.line(sc(pts + [pts[0]]), fill=outline, width=int(round(width * S)), joint="curve")

    def line(pts, fill, width):
        d.line(sc(pts), fill=fill, width=int(round(width * S)), joint="curve")

    def arc(cx, cy, rx, ry, start, end, fill, width):
        d.arc([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S],
              start=start, end=end, fill=fill, width=int(round(width * S)))

    def mir(pts, cx=256):
        return [(2 * cx - x, y) for x, y in pts]

    # 1. задняя масса волос
    ell(256, 244, 146, 162, fill=HAIR, outline=OL, width=6.5)
    ell(150, 380, 56, 48, fill=HAIR, outline=OL, width=6)
    ell(362, 380, 56, 48, fill=HAIR, outline=OL, width=6)

    # 2. шея
    poly([(228, 352), (284, 352), (292, 470), (220, 470)], fill=SKIN, outline=OL, width=5)
    poly([(230, 366), (282, 366), (280, 398), (232, 398)], fill=SKIN_SH)

    # 3. плечи и блузка
    ell(256, 610, 246, 182, fill=BLOUSE, outline=OL, width=6.5)
    arc(150, 560, 40, 66, 20, 110, BLOUSE_SH, 5)
    arc(362, 560, 40, 66, 70, 160, BLOUSE_SH, 5)

    # 4. воротник
    c_left = [(198, 444), (256, 512), (222, 552), (160, 488), (176, 456)]
    poly(c_left, fill=WHITE, outline=OL, width=5)
    poly(mir(c_left), fill=WHITE, outline=OL, width=5)
    line([(176, 470), (222, 528)], BLOUSE_SH, 3.5)
    line([(336, 470), (290, 528)], BLOUSE_SH, 3.5)

    # 5. пионерский галстук
    poly([(236, 534), (208, 644), (262, 644), (258, 542)], fill=RED, outline=OL, width=5)
    poly([(276, 534), (344, 644), (292, 644), (254, 542)], fill=RED, outline=OL, width=5)
    line([(246, 556), (234, 628)], RED_SH, 4)
    line([(274, 556), (318, 628)], RED_SH, 4)
    poly([(236, 506), (276, 506), (284, 536), (230, 536)], fill=RED, outline=OL, width=5)
    line([(244, 520), (272, 520)], RED_SH, 3.5)

    # 6. лицо
    ell(256, 269, 102, 113, fill=SKIN, outline=OL, width=5.5)
    # лёгкая тень у подбородка/щеки
    arc(256, 272, 96, 108, 20, 80, SKIN_SH, 4)

    # 7. глаза
    for side, ex in ((-1, 212), (1, 300)):
        ey = 292
        ell(ex, ey, 31, 33, fill=WHITE, outline=OL, width=4)
        ell(ex, ey + 3, 21, 25, fill=IRIS, outline=IRIS_D, width=3)
        ell(ex, ey + 12, 14.5, 14.5, fill=IRIS_L)
        ell(ex, ey + 4, 9, 12, fill=PUPIL)
        ell(ex - 11, ey - 8, 7.5, 8.5, fill=WHITE)
        ell(ex + 9, ey + 12, 3.6, 4.2, fill=WHITE)
        arc(ex, ey, 31, 33, 186, 354, LASH, 8.5)
        # ресничка-хвостик с внешней стороны
        line([(ex + side * 28, ey - 15), (ex + side * 42, ey - 25)], LASH, 5.5)
        # бровь
        arc(ex, ey - 50, 27, 12, 205, 335, HAIR_SH, 5)
    # румянец, веснушки, нос, улыбка
    ell(186, 336, 27, 11, fill=BLUSH)
    ell(326, 336, 27, 11, fill=BLUSH)
    for fx, fy in ((234, 320), (245, 326), (256, 318), (267, 327), (277, 320),
                   (203, 326), (214, 331), (298, 331), (309, 326), (186, 331)):
        ell(fx, fy, 2.4, 2.2, fill=FRECK)
    ell(256, 328, 2.6, 2.0, fill=(206, 132, 120, 255))
    arc(256, 342, 21, 12, 22, 158, OL, 4.6)

    # 8. чёлка (два зеркальных крыла с зубчиками)
    bang_l = [(256, 118), (186, 132), (148, 186), (136, 288), (166, 244), (184, 268),
              (206, 240), (224, 266), (242, 242), (256, 258)]
    poly(bang_l, fill=HAIR, outline=OL, width=5.5)
    poly(mir(bang_l), fill=HAIR, outline=OL, width=5.5)
    # 9. боковые пряди
    lock_l = [(144, 226), (124, 300), (118, 384), (134, 440), (160, 452), (178, 424),
              (164, 372), (154, 308), (158, 258)]
    poly(lock_l, fill=HAIR, outline=OL, width=5.5)
    poly(mir(lock_l), fill=HAIR, outline=OL, width=5.5)
    # блики на волосах
    arc(256, 250, 114, 126, 202, 244, HAIR_HI, 7)
    arc(256, 250, 114, 126, 296, 338, HAIR_HI, 7)
    arc(152, 330, 22, 70, 150, 205, HAIR_HI, 5)
    arc(360, 330, 22, 70, 335, 390, HAIR_HI, 5)

    # 10. связка больших ключей (золото) справа внизу
    rcx, rcy, rr = 394, 506, 34
    ell(rcx, rcy, rr, rr, outline=GOLD_D, width=13)
    ell(rcx, rcy, rr, rr, outline=GOLD, width=8)
    arc(rcx, rcy, rr + 6, rr + 6, 190, 250, WHITE, 3)

    def key(ang_deg, shaft):
        a = math.radians(ang_deg)
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        bx, by = rcx + dx * 56, rcy + dy * 56
        ex, ey = bx + dx * shaft, by + dy * shaft
        # стержень
        line([(bx, by), (ex, ey)], GOLD_D, 14)
        line([(bx, by), (ex, ey)], GOLD, 8.5)
        # головка-кольцо
        ell(bx, by, 16, 16, fill=GOLD_D, outline=OL, width=4)
        ell(bx, by, 12, 12, fill=GOLD)
        ell(bx, by, 5, 5, fill=SKIN_SH, outline=GOLD_D, width=2.5)
        # зубцы у конца
        for off, ln in ((12, 15), (27, 11)):
            tx, ty = ex - dx * off, ey - dy * off
            line([(tx, ty), (tx + px * ln, ty + py * ln)], GOLD_D, 10)
            line([(tx, ty), (tx + px * ln, ty + py * ln)], GOLD, 5.5)

    key(104, 50)
    key(80, 54)
    key(132, 44)

    out = img.resize((W, H), Image.LANCZOS)
    p = os.path.join(TEXDIR, "klava_portrait.png")
    out.save(p)
    print("saved", p)


def make_lift_note():
    """Листок на дверь лифта (A4, печать + приписка маркером, скотч по углам): «ЛИФТ РАБОТАЕТ…»."""
    W, H = 512, 720
    rng = random.Random(991)
    arr = np.zeros((H, W, 3), float) + np.array([214, 211, 198], float)
    arr *= (0.85 + 0.27 * gnoise(H, W, 90, 90, 991)[..., None])
    yy, xx = np.mgrid[0:H, 0:W]
    for k in range(2):
        cx0, cy0 = rng.randint(70, W - 70), rng.randint(70, H - 70)
        dd = np.sqrt((xx - cx0) ** 2 + (yy - cy0) ** 2)
        w_ = np.clip(1 - dd / 120.0, 0, 1) ** 2 * 0.22
        arr = arr * (1 - w_[..., None]) + np.array([152, 130, 94], float) * w_[..., None]
    ex = np.minimum(xx, W - 1 - xx) / 42.0
    ey = np.minimum(yy, H - 1 - yy) / 42.0
    edge = np.clip(np.minimum(ex, ey), 0, 1) ** 0.6
    arr *= (0.74 + 0.26 * edge[..., None])
    arr += (gnoise(H, W, 1.3, 1.3, 994) - 0.5)[..., None] * 12
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    # полоски скотча по углам
    for (tx, ty) in ((42, 44), (W - 42, 44), (42, H - 44), (W - 42, H - 44)):
        d.rectangle([tx - 54, ty - 14, tx + 54, ty + 14], fill=(206, 190, 138, 255))
        d.line([(tx - 54, ty - 14), (tx + 54, ty - 14)], fill=(170, 154, 106, 255), width=2)
        d.line([(tx - 54, ty + 14), (tx + 54, ty + 14)], fill=(170, 154, 106, 255), width=2)
    ink = (26, 24, 32, 255)
    # сгиб
    d.line([(0, H // 2), (W, H // 2)], fill=(246, 240, 224, 46), width=2)
    f_lift = fit_font("ariblk.ttf", "ЛИФТ", 440, 158)
    d.text((W // 2, 74), "ЛИФТ", font=f_lift, fill=ink, anchor="ma")
    f_rab = fit_font("ariblk.ttf", "РАБОТАЕТ", 472, 96)
    d.text((W // 2, 270), "РАБОТАЕТ", font=f_rab, fill=ink, anchor="ma")
    d.line([(64, 396), (W - 64, 396)], fill=ink, width=6)
    d.text((W // 2, 420), "Ремонт не планировался.", font=font("arialbd.ttf", 33), fill=ink, anchor="ma")
    d.text((W // 2, 472), "Но вы всё равно", font=font("arialbd.ttf", 34), fill=ink, anchor="ma")
    d.text((W // 2, 520), "ходите пешком.", font=font("arialbd.ttf", 34), fill=ink, anchor="ma")
    d.text((W - 74, 592), "Администрация", font=font("georgiai.ttf", 31), fill=(40, 38, 52, 255), anchor="ra")
    # приписка маркером
    d.text((74, 606), "и не звоните!", font=font("segoeprb.ttf", 42), fill=(156, 40, 34, 255))
    d.line([(80, 668), (356, 657)], fill=(156, 40, 34, 210), width=5)
    im.save(os.path.join(NOTES_DIR, "note_10_lift.png"))
    print("saved note note_10_lift.png")


# ===================================================================== ПИСЬМА В ПОЧТОВЫХ ЯЩИКАХ
MAILS = [
    ("mail_01.png", "print", "КВИТАНЦИЯ", [
        "За содержание жилья ...... 1 240 р.",
        "Отопление ................ 980 р.",
        "Вывоз мусора ............. 120 р.",
        "Капремонт ................ 460 р.",
        "Лифт (не работает) ........ 0 р.", "",
        "ИТОГО: 2 800 р.",
        "Оплатить до 10 числа.", "Долг растёт."]),
    ("mail_02.png", "print", "ИЗВЕЩЕНИЕ", [
        "Гражданину квартиры № 77.",
        "Явиться для проверки", "документов и беседы.",
        "Место: кабинет ключницы.", "Время: после заката.", "",
        "За неявку —", "ответственность", "по всей строгости дома."]),
    ("mail_03.png", "print", "ШЕСТЁРОЧКА", [
        "ПРОДУКТЫ • 24 ЧАСА", "",
        "НОЧЬЮ СКИДКИ ДО -30%", "на всё, что осталось", "на полках!",
        "Ждём вас, наш", "любимый покупатель.", "",
        "Магазин у дома."]),
    ("mail_04.png", "hand", "Клаве от соседа", [
        "Если вы читаете это,", "значит открыли чужой ящик.", "Ай-ай-ай.", "",
        "Ордер № 77 лежит", "в ящике № 7.", "Не перепутайте.", "",
        "И не задерживайтесь.", "Клава."]),
    ("mail_05.png", "hand", "Соседям", [
        "Кто снова бросает окурки", "мимо урны —", "мы всё видим.", "",
        "Мы знаем, кто вы.", "Мы знаем, где вы спите.", "",
        "С уважением,", "жильцы вашего этажа."]),
    ("mail_06.png", "print", "ПАМЯТКА", [
        "ПРАВИЛА ПОВЕДЕНИЯ В ДОМЕ", "",
        "1. Не шуметь после 23:00.", "2. Не курить в подъезде.",
        "3. Не открывать чужие двери.", "4. Не ждать лифт.",
        "5. Не читать чужие письма.", "", "6. Не спускаться ниже.", "",
        "Администрация."]),
]


def make_door_spill():
    """мягкое тёплое пятно света из-под двери на полу коридора (128×128 RGBA, ярко у стены сверху)."""
    W = H = 128
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    u = xx / (W - 1)
    v = yy / (H - 1)
    side = np.clip(np.minimum(u, 1.0 - u) / 0.16, 0, 1) ** 1.4
    fall = np.clip(1.0 - v, 0, 1) ** 1.6
    gap = np.exp(-(v / 0.07) ** 2) * 0.9
    a = np.clip((fall * 0.70 + gap) * side, 0, 1)
    out = np.zeros((H, W, 4), np.uint8)
    out[..., 0] = 255
    out[..., 1] = 208
    out[..., 2] = 148
    out[..., 3] = (a * 235).astype(np.uint8)
    p = os.path.join(TEXDIR, "door_spill.png")
    Image.fromarray(out, "RGBA").save(p)
    print("saved", p)


if __name__ == "__main__":
    for i, (fn, style, title, lines) in enumerate(NOTES):
        make_note(fn, style, title, lines, 900 + i * 13)
    for i, (fn, style, title, lines) in enumerate(MAILS):
        make_note(fn, style, title, lines, 1200 + i * 17)
    make_lift_note()
    make_door_spill()
    make_klava()
    print("NOTES + KLAVA DONE")
