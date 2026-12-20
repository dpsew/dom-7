# -*- coding: utf-8 -*-
"""
Два плаката «по доте» в духе РФ 2000-х для комнаты ГГ:
  poster_dota_tournament.png — «DOTA • ТУРНИР 5×5» в компьютерном клубе «РЕСПАУН»
  poster_dota_night.png      — «DOTA • НОЧНЫЕ КАТКИ» (герой с мечом и рогами)
Запуск: python gen_dota_posters.py
"""
import os
import sys
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_posters import font, fit_font, gnoise, grad_v, add_glow, finish_poster, TEX

PW, PH = 512, 720


def draw_grad_text(im, xy, text, fnt, top_col, bot_col, stroke_col, stroke_w=4, shadow=True, anchor="ma"):
    """Текст с вертикальным градиентом, обводкой и тенью (im меняется на месте)."""
    W, H = im.size
    tmp = Image.new("L", (W, H), 0)
    ImageDraw.Draw(tmp).text(xy, text, font=fnt, fill=255, anchor=anchor)
    bbox = tmp.getbbox()
    if bbox is None:
        return
    x0, y0, x1, y1 = bbox
    t = np.clip((np.arange(H)[:, None] - y0) / max(1, (y1 - y0)), 0, 1)
    top = np.array(top_col, float)
    bot = np.array(bot_col, float)
    grad = top[None, None, :] * (1 - t[..., None]) + bot[None, None, :] * t[..., None]
    base = np.array(im, float)
    if stroke_w > 0:
        out_mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(out_mask).text(xy, text, font=fnt, fill=255, anchor=anchor,
                                      stroke_width=stroke_w, stroke_fill=255)
        om = np.array(out_mask, float) / 255.0
        if shadow:
            sh = np.array(out_mask.filter(ImageFilter.GaussianBlur(3.2)), float) / 255.0
            sh = np.roll(np.roll(sh, 3, axis=0), 3, axis=1)
            base = base * (1 - 0.6 * sh[..., None]) + np.array([5, 5, 9], float) * (0.6 * sh[..., None])
        base = base * (1 - om[..., None]) + np.array(stroke_col[:3], float)[None, None, :] * om[..., None]
    m = np.array(tmp, float) / 255.0
    base = base * (1 - m[..., None]) + grad * m[..., None]
    im.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB"))


def poster_dota_tournament():
    W, H = PW, PH
    arr = grad_v(W, H, (7, 10, 26), (26, 8, 30), power=1.15)
    arr = add_glow(arr, W // 2, 110, 300, (200, 80, 30), 0.38, 1.7)
    arr = add_glow(arr, 64, int(H * 0.66), 230, (40, 190, 110), 0.42, 1.8)
    arr = add_glow(arr, W - 64, int(H * 0.52), 230, (220, 50, 40), 0.42, 1.8)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")

    # --- карта: река, три линии, вышки, крипы, две базы ---
    mtop, mbot = 324, 576
    A = (72, mbot - 26)
    B = (W - 72, mtop + 34)
    for k in range(0, 64):
        t = k / 64.0
        x = 10 + t * (W - 20) * 0.92
        y = mtop + 8 + t * (mbot - mtop - 8)
        d.ellipse([x - 15, y - 6, x + 15, y + 6], fill=(40, 125, 185, 38))
    lanes = [
        [A, (72, mtop + 10), B],
        [A, (W // 2, (mtop + mbot) // 2 + 42), B],
        [A, (W - 72, mbot - 6), B],
    ]
    for li, (p0, pm, p1) in enumerate(lanes):
        pts = []
        for k in range(41):
            t = k / 40.0
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * pm[0] + t ** 2 * p1[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * pm[1] + t ** 2 * p1[1]
            pts.append((x, y))
        for k in range(len(pts) - 1):
            t = k / (len(pts) - 1.0)
            col = (int(70 + 160 * t), int(220 - 150 * t), int(110 - 50 * t), 165)
            d.line([pts[k], pts[k + 1]], fill=col, width=5)
        for frac, col in ((0.22, (90, 235, 140, 255)), (0.78, (255, 90, 70, 255))):
            idx = int(frac * (len(pts) - 1))
            tx, ty = pts[idx]
            d.rectangle([tx - 7, ty - 26, tx + 7, ty + 4], fill=(10, 12, 22, 255), outline=col, width=3)
            d.polygon([(tx - 10, ty - 26), (tx, ty - 40), (tx + 10, ty - 26)], fill=col)
        rndc = random.Random(li + 3)
        for _ in range(7):
            t = rndc.uniform(0.14, 0.48)
            idx = int(t * (len(pts) - 1))
            cx0, cy0 = pts[idx]
            oi = min(len(pts) - 1, idx + 2 + rndc.randint(0, 6))
            ox0, oy0 = pts[oi]
            d.ellipse([cx0 - 4, cy0 - 4, cx0 + 4, cy0 + 4], fill=(150, 255, 180, 220))
            d.ellipse([ox0 - 4, oy0 - 4, ox0 + 4, oy0 + 4], fill=(255, 120, 90, 220))
    # база Radiant
    ax, ay = A
    d.ellipse([ax - 44, ay - 44, ax + 44, ay + 44], fill=(10, 30, 22, 238), outline=(90, 240, 150, 255), width=4)
    d.polygon([(ax, ay - 30), (ax + 16, ay + 4), (ax, ay + 24), (ax - 16, ay + 4)], fill=(70, 220, 130, 255))
    d.rectangle([ax - 50, ay + 28, ax + 50, ay + 44], fill=(8, 18, 16, 255))
    d.text((ax, ay + 36), "RADIANT", font=font("arialbd.ttf", 13), fill=(170, 255, 200, 255), anchor="mm")
    # база Dire
    bx, by = B
    d.ellipse([bx - 44, by - 44, bx + 44, by + 44], fill=(36, 10, 12, 238), outline=(255, 90, 70, 255), width=4)
    d.polygon([(bx, by - 30), (bx + 20, by - 8), (bx + 12, by + 24), (bx - 12, by + 24), (bx - 20, by - 8)], fill=(220, 60, 50, 255))
    d.rectangle([bx - 50, by + 28, bx + 50, by + 44], fill=(20, 8, 10, 255))
    d.text((bx, by + 36), "DIRE", font=font("arialbd.ttf", 13), fill=(255, 180, 160, 255), anchor="mm")
    # два героя сошлись на миду
    hx, hy = W // 2, (mtop + mbot) // 2 + 42
    for off, col, face in ((-38, (150, 255, 190, 240), 1), (40, (255, 120, 95, 240), -1)):
        cx0 = hx + off
        d.ellipse([cx0 - 12, hy - 58, cx0 + 12, hy - 32], fill=(10, 14, 22, 255))
        d.polygon([(cx0 - 22, hy - 26), (cx0 + 22, hy - 26), (cx0 + 30, hy + 24), (cx0 - 30, hy + 24)],
                  fill=(10, 14, 22, 255), outline=col)
        d.line([(cx0 + 20 * face, hy - 14), (cx0 + 46 * face, hy - 46)], fill=(10, 14, 22, 255), width=7)
        d.line([(cx0 + 46 * face, hy - 46), (cx0 + 58 * face, hy - 76)], fill=col, width=4)

    # --- тексты ---
    draw_grad_text(im, (W // 2, 22), "DOTA", fit_font("impact.ttf", "DOTA", 470, 160),
                   (255, 222, 95), (236, 72, 30), (20, 8, 10, 255), 6)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 190), "ТУРНИР 5×5", font=fit_font("impact.ttf", "ТУРНИР 5×5", 460, 52),
           fill=(250, 240, 220, 255), anchor="ma", stroke_width=3, stroke_fill=(20, 10, 16, 255))
    d.text((W // 2, 256), "КОМПЬЮТЕРНЫЙ КЛУБ «РЕСПАУН»", font=font("arialbd.ttf", 23),
           fill=(255, 205, 90, 255), anchor="ma", stroke_width=2, stroke_fill=(15, 10, 18, 255))
    d.text((W // 2, 618), "ПЯТНИЦА  •  18:00  •  ВХОД 100 Р.", font=font("arialbd.ttf", 24),
           fill=(240, 240, 245, 255), anchor="ma", stroke_width=2, stroke_fill=(10, 10, 16, 255))
    d.text((W // 2, 658), "ПРИЗОВОЙ ФОНД 3000 Р.", font=font("arialbd.ttf", 25),
           fill=(255, 210, 80, 255), anchor="ma", stroke_width=2, stroke_fill=(20, 10, 10, 255))
    d.text((W - 16, H - 16), "12+", font=font("arialbd.ttf", 17), fill=(225, 220, 205, 210), anchor="rs")
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 81) - 0.5)[..., None] * 16
    finish_poster(arr2, "poster_dota_tournament.png", seed=505, crease=True, dirt=0.24, fade=0.09)


def poster_dota_night():
    W, H = PW, PH
    arr = grad_v(W, H, (5, 8, 18), (40, 12, 16), power=1.15)
    arr = add_glow(arr, W // 2, int(H * 0.62), 300, (210, 60, 30), 0.55, 1.8)
    arr = add_glow(arr, W // 2, int(H * 0.62), 150, (255, 160, 60), 0.30, 2.0)
    arr = add_glow(arr, 80, 130, 230, (40, 110, 200), 0.32, 1.9)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    # магический круг под героем
    cx, cy = W // 2, 478
    for r, wd, col in ((205, 5, (255, 110, 50, 110)), (168, 3, (255, 180, 90, 90)), (120, 3, (255, 90, 60, 80))):
        d.ellipse([cx - r, cy - r * 0.30, cx + r, cy + r * 0.30], outline=col, width=wd)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        px = cx + 190 * math.cos(a)
        py = cy + 190 * 0.30 * math.sin(a)
        d.ellipse([px - 4, py - 3, px + 4, py + 3], fill=(255, 190, 100, 150))
    # герой: плащ, рогатый шлем, горящие глаза, огромный меч
    bx, by = cx, 600
    sil = (7, 7, 12, 255)
    d.polygon([(bx - 78, by - 218), (bx + 78, by - 218), (bx + 132, by - 10), (bx + 60, by), (bx - 60, by), (bx - 132, by - 10)], fill=sil)
    d.polygon([(bx - 58, by - 222), (bx + 58, by - 222), (bx + 44, by - 90), (bx - 44, by - 90)],
              fill=(18, 18, 28, 255), outline=(120, 110, 120, 150))
    d.ellipse([bx - 100, by - 250, bx - 38, by - 188], fill=sil, outline=(190, 80, 50, 180), width=3)
    d.ellipse([bx + 38, by - 250, bx + 100, by - 188], fill=sil, outline=(190, 80, 50, 180), width=3)
    d.rectangle([bx - 20, by - 252, bx + 20, by - 218], fill=sil)
    d.ellipse([bx - 34, by - 304, bx + 34, by - 238], fill=sil)
    d.polygon([(bx - 30, by - 294), (bx - 62, by - 350), (bx - 14, by - 308)], fill=sil)
    d.polygon([(bx + 30, by - 294), (bx + 62, by - 350), (bx + 14, by - 308)], fill=sil)
    d.polygon([(bx - 20, by - 274), (bx - 6, by - 268), (bx - 16, by - 262)], fill=(255, 80, 40, 255))
    d.polygon([(bx + 20, by - 274), (bx + 6, by - 268), (bx + 16, by - 262)], fill=(255, 80, 40, 255))
    # меч
    d.line([(bx + 68, by - 180), (bx + 80, by - 120)], fill=sil, width=26)
    d.polygon([(bx + 62, by - 198), (bx + 92, by - 202), (bx + 142, by - 350), (bx + 114, by - 354)],
              fill=(16, 18, 28, 255), outline=(255, 150, 80, 220))
    d.line([(bx + 50, by - 206), (bx + 102, by - 212)], fill=(160, 120, 70, 255), width=8)
    d.line([(bx + 124, by - 268), (bx + 134, by - 330)], fill=(255, 170, 90, 200), width=3)
    # левая рука и щит
    d.line([(bx - 70, by - 180), (bx - 112, by - 122)], fill=sil, width=24)
    d.polygon([(bx - 152, by - 190), (bx - 100, by - 160), (bx - 110, by - 92), (bx - 162, by - 112)],
              fill=(14, 16, 26, 255), outline=(130, 200, 255, 190))
    # искры
    rnd = random.Random(41)
    for _ in range(55):
        x = rnd.randint(0, W); y = rnd.randint(int(H * 0.36), H - 30); r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([(255, 160, 80, 200), (255, 90, 50, 180), (120, 200, 255, 150)]))
    # тексты
    draw_grad_text(im, (W // 2, 18), "DOTA", fit_font("impact.ttf", "DOTA", 300, 78),
                   (245, 218, 205), (205, 55, 38), (18, 8, 10, 255), 4)
    draw_grad_text(im, (W // 2, 98), "НОЧНЫЕ КАТКИ", fit_font("impact.ttf", "НОЧНЫЕ КАТКИ", 470, 76),
                   (255, 228, 135), (242, 82, 30), (18, 8, 10, 255), 5)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((W // 2, 184), "5 ПРОТИВ 5  •  ОДИН ТРОН", font=font("arialbd.ttf", 25),
           fill=(245, 240, 232, 255), anchor="ma", stroke_width=2, stroke_fill=(15, 8, 12, 255))
    d.text((W // 2, 636), "ЖДЁМ ТЕБЯ НА МИДУ", font=fit_font("impact.ttf", "ЖДЁМ ТЕБЯ НА МИДУ", 460, 38),
           fill=(255, 215, 100, 255), anchor="ma", stroke_width=3, stroke_fill=(20, 8, 10, 255))
    d.text((W // 2, 700), "НОЧЬ • ПАБЫ • РЕЙТИНГ", font=font("arialbd.ttf", 15),
           fill=(225, 215, 205, 230), anchor="mm")
    d.text((W - 16, 16), "16+", font=font("arialbd.ttf", 17), fill=(230, 225, 210, 200), anchor="rs")
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 82) - 0.5)[..., None] * 16
    finish_poster(arr2, "poster_dota_night.png", seed=606, crease=True, dirt=0.26, fade=0.10)


if __name__ == "__main__":
    poster_dota_tournament()
    poster_dota_night()
    print("DOTA POSTERS DONE")
