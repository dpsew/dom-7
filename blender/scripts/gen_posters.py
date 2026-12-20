# -*- coding: utf-8 -*-
"""
Генератор плакатов и бордюра в духе РФ 2000-х для комнаты ГГ:
  poster_rock_2004.png      — рок-фестиваль «СЕВЕРНЫЙ ШУМ», тур 2004
  poster_pop_2004.png       — поп-тур «КАРАМЕЛЬ», 2005
  poster_film_2000.png      — сериал «ЖЁСТКИЕ ПРАВИЛА»
  poster_racing_2004.png    — стрит-рейсинг «НОЧНОЙ ДРИФТ», 2004
  tex_border_2000.png       — бордюр для обоев (бесшовный, 128x128)
Запуск: python gen_posters.py
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

TEX = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"))
FONTS = r"C:\Windows\Fonts"
PW, PH = 512, 720
os.makedirs(TEX, exist_ok=True)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def fit_font(name, text, max_w, max_size, min_size=10):
    for s in range(max_size, min_size - 1, -1):
        f = font(name, s)
        bb = f.getbbox(text)
        if bb[2] - bb[0] <= max_w:
            return f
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


def grad_v(w, h, c0, c1, power=1.0):
    t = (np.linspace(0.0, 1.0, h) ** power)[:, None, None]
    c0 = np.array(c0, float)
    c1 = np.array(c1, float)
    arr = c0[None, None, :] * (1 - t) + c1[None, None, :] * t
    return np.repeat(arr, w, axis=1)


def add_glow(arr, cx, cy, radius, color, strength=1.0, power=2.0):
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / radius
    g = np.clip(1 - r, 0, 1) ** power * strength
    return arr + g[..., None] * np.array(color, float)[None, None, :]


def finish_poster(arr, name, seed, fade=0.10, crease=True, vignette=0.55, dirt=0.26):
    h, w = arr.shape[:2]
    m = gnoise(h, w, 110, 110, seed)
    arr = arr * (1 - dirt + 2 * dirt * (0.45 + 0.55 * m[..., None]))
    yy, xx = np.mgrid[0:h, 0:w]
    ex = np.minimum(xx, w - 1 - xx) / (w * 0.5)
    ey = np.minimum(yy, h - 1 - yy) / (h * 0.5)
    edge = np.clip(np.minimum(ex * 2.4, ey * 2.4), 0, 1)
    edge_mask = ((1 - edge) ** 1.6) * vignette
    arr = arr * (1 - edge_mask[..., None]) + np.array([16, 14, 12], float) * edge_mask[..., None]
    arr = arr * (1 - fade) + (arr * np.array([1.0, 0.96, 0.88], float) + np.array([12, 9, 4], float)) * fade
    arr = arr + (gnoise(h, w, 1.2, 1.2, seed + 5) - 0.5)[..., None] * 22
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(seed)
    for _ in range(16):
        x0 = rnd.randint(0, w); y0 = rnd.randint(0, h)
        x1 = x0 + rnd.randint(-60, 60); y1 = y0 + rnd.randint(-90, 90)
        d.line([(x0, y0), (x1, y1)], fill=(235, 228, 210, rnd.randint(25, 70)),
               width=rnd.choice([1, 1, 2]))
    if crease:
        yc = h // 2 + rnd.randint(-18, 18)
        d.line([(0, yc), (w, yc)], fill=(245, 238, 225, 60), width=2)
        d.line([(0, yc + 2), (w, yc + 2)], fill=(20, 16, 14, 70), width=2)
        d.line([(0, int(h * 0.16)), (int(w * 0.22), 0)], fill=(240, 232, 215, 55), width=2)
    for cx0, cy0, sx, sy in ((0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1)):
        if rnd.random() < 0.75:
            a = rnd.randint(10, 24); b = rnd.randint(8, 20)
            d.polygon([(cx0, cy0), (cx0 + sx * a * 1.8, cy0), (cx0, cy0 + sy * b * 1.6)],
                      fill=(26, 23, 20, 200))
    im.save(os.path.join(TEX, name))
    print("saved", name)


def poster_rock():
    W, H = PW, PH
    arr = grad_v(W, H, (18, 10, 34), (52, 14, 26), power=1.3)
    cx, cy = W // 2, int(H * 0.68)
    arr = add_glow(arr, cx, cy, 330, (190, 70, 40), 0.55, 1.6)
    arr = add_glow(arr, cx, cy, 190, (240, 170, 60), 0.45, 1.8)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    for ang in range(198, 344, 12):
        x2 = cx + math.cos(math.radians(ang)) * 640
        y2 = cy + math.sin(math.radians(ang)) * 640
        d.line([(cx, cy), (x2, y2)], fill=(255, 210, 120, 24), width=9)
    d.rectangle([0, int(H * 0.80), W, H], fill=(10, 8, 14, 255))
    bx, by = cx, int(H * 0.80)
    sil = (8, 7, 12, 255)
    d.polygon([(bx - 34, by), (bx - 6, by), (bx - 10, by - 118), (bx - 34, by - 118)], fill=sil)
    d.polygon([(bx + 8, by), (bx + 38, by), (bx + 30, by - 118), (bx + 6, by - 118)], fill=sil)
    d.polygon([(bx - 36, by - 112), (bx + 34, by - 104), (bx + 30, by - 205), (bx - 30, by - 212)], fill=sil)
    d.ellipse([bx - 26, by - 262, bx + 22, by - 208], fill=sil)
    d.polygon([(bx - 34, by - 240), (bx - 46, by - 194), (bx - 22, by - 214)], fill=sil)
    d.polygon([(bx + 18, by - 244), (bx + 42, by - 202), (bx + 16, by - 212)], fill=sil)
    d.line([(bx - 24, by - 198), (bx - 84, by - 150)], fill=sil, width=20)
    d.line([(bx + 24, by - 196), (bx + 96, by - 128)], fill=sil, width=18)
    d.polygon([(bx - 46, by - 152), (bx + 8, by - 174), (bx + 48, by - 118), (bx - 8, by - 82), (bx - 58, by - 108)], fill=sil)
    d.line([(bx + 34, by - 144), (bx + 152, by - 226)], fill=sil, width=13)
    d.ellipse([bx - 22, by - 136, bx + 6, by - 108], outline=(230, 180, 90, 130), width=3)
    rnd = random.Random(4)
    for _ in range(60):
        x = rnd.randint(0, W); y = rnd.randint(int(H * 0.35), int(H * 0.8)); r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 220, 140, rnd.randint(60, 190)))
    rnd = random.Random(8)
    for k in range(22):
        hx = 12 + k * 24 + rnd.randint(-6, 6); hy = H - 26 + rnd.randint(-14, 6); rr = rnd.randint(14, 20)
        d.ellipse([hx - rr, hy - rr, hx + rr, hy + rr], fill=(6, 5, 9, 255))
        if rnd.random() < 0.4:
            d.line([(hx + rr - 4, hy - 4), (hx + rr + 10, hy - 58)], fill=(6, 5, 9, 255), width=7)
    d.text((W // 2, 40), "Ф Е С Т И В А Л Ь", font=font("arialbd.ttf", 24), fill=(240, 205, 120, 255), anchor="ma")
    f1 = fit_font("impact.ttf", "СЕВЕРНЫЙ", 470, 98)
    f2 = fit_font("impact.ttf", "ШУМ", 470, 132)
    d.text((W // 2, 76), "СЕВЕРНЫЙ", font=f1, fill=(250, 215, 70, 255), anchor="ma", stroke_width=4, stroke_fill=(30, 12, 20, 255))
    d.text((W // 2, 178), "ШУМ", font=f2, fill=(250, 215, 70, 255), anchor="ma", stroke_width=5, stroke_fill=(30, 12, 20, 255))
    d.text((W // 2, 326), "БОЛЬШОЙ ТУР • 2004", font=font("arialbd.ttf", 27), fill=(245, 240, 230, 255), anchor="ma")
    d.text((W // 2, 364), "РОК-КЛУБ «ПОДВАЛ»  •  12 НОЯБРЯ  •  20:00", font=font("arialbd.ttf", 16), fill=(225, 215, 200, 255), anchor="ma")
    d.text((W - 18, H - 22), "16+", font=font("arialbd.ttf", 18), fill=(230, 225, 210, 200), anchor="rs")
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 77) - 0.5)[..., None] * 18
    finish_poster(arr2, "poster_rock_2004.png", seed=101, crease=True)


def poster_pop():
    W, H = PW, PH
    arr = grad_v(W, H, (40, 16, 88), (255, 110, 180), power=0.9)
    arr = add_glow(arr, int(W * 0.5), int(H * 0.42), 340, (255, 170, 220), 0.5, 1.8)
    arr = add_glow(arr, int(W * 0.15), int(H * 0.12), 220, (110, 230, 255), 0.45, 1.8)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(12)
    for _ in range(24):
        x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(8, 36)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, rnd.randint(40, 110)), width=2)
        d.ellipse([x - r + 4, y - r + 4, x - r + 12, y - r + 12], fill=(255, 255, 255, rnd.randint(70, 150)))
    hx, hy, s = W // 2, 392, 150
    heart = []
    for i in range(120):
        t = 2 * math.pi * i / 120
        px = 16 * math.sin(t) ** 3
        py = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        heart.append((hx + px * s / 16, hy + py * s / 16))
    d.polygon(heart, fill=(255, 235, 245, 215))
    d.polygon([(hx + (px - hx) * 0.82, hy + (py - hy) * 0.82) for px, py in heart], fill=(255, 150, 205, 235))
    d.ellipse([hx - 68, hy - 66, hx - 30, hy - 38], fill=(255, 245, 250, 170))

    def star(x, y, r, col):
        pts = []
        for i in range(8):
            a = math.pi / 4 * i
            rr = r if i % 2 == 0 else r * 0.38
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        d.polygon(pts, fill=col)

    for _ in range(16):
        star(rnd.randint(10, W - 10), rnd.randint(10, H - 10), rnd.randint(6, 16), (255, 255, 255, rnd.randint(120, 230)))
    bx, by = W // 2, 640
    dark = (96, 22, 88, 255)
    lite = (255, 205, 232, 255)
    d.polygon([(bx - 44, by - 300), (bx - 92, by - 150), (bx - 76, by - 10), (bx - 34, by - 46), (bx - 40, by - 240)], fill=dark)
    d.polygon([(bx + 44, by - 300), (bx + 98, by - 150), (bx + 70, by - 4), (bx + 30, by - 50), (bx + 40, by - 240)], fill=dark)
    d.polygon([(bx - 26, by), (bx - 4, by), (bx - 8, by - 170), (bx - 28, by - 170)], fill=lite)
    d.polygon([(bx + 4, by), (bx + 28, by), (bx + 26, by - 170), (bx + 6, by - 170)], fill=lite)
    d.polygon([(bx - 34, by - 268), (bx + 34, by - 268), (bx + 58, by - 140), (bx - 58, by - 140)], fill=lite)
    d.polygon([(bx - 60, by - 148), (bx + 60, by - 148), (bx + 76, by - 112), (bx - 76, by - 112)], fill=(255, 170, 220, 255))
    d.rectangle([bx - 12, by - 292, bx + 12, by - 262], fill=(255, 220, 205, 255))
    d.ellipse([bx - 34, by - 356, bx + 34, by - 284], fill=(255, 224, 208, 255))
    d.pieslice([bx - 40, by - 364, bx + 40, by - 286], 180, 360, fill=dark)
    d.polygon([(bx - 40, by - 330), (bx - 30, by - 250), (bx - 46, by - 268)], fill=dark)
    d.polygon([(bx + 40, by - 330), (bx + 30, by - 250), (bx + 46, by - 268)], fill=dark)
    d.line([(bx + 30, by - 252), (bx + 74, by - 292)], fill=(255, 210, 205, 255), width=15)
    d.line([(bx + 74, by - 292), (bx + 46, by - 330)], fill=(60, 50, 70, 255), width=10)
    d.ellipse([bx + 32, by - 348, bx + 62, by - 318], fill=(50, 44, 60, 255))
    fbig = fit_font("ariblk.ttf", "КАРАМЕЛЬ", 470, 96)
    d.text((W // 2, 30), "КАРАМЕЛЬ", font=fbig, fill=(255, 255, 255, 255), anchor="ma",
           stroke_width=5, stroke_fill=(190, 40, 130, 255))
    d.text((W // 2, 136), "ТУР 2005", font=font("arialbd.ttf", 30), fill=(255, 245, 160, 255), anchor="ma",
           stroke_width=2, stroke_fill=(120, 20, 90, 255))
    d.text((W // 2, 686), "ТВОЯ ЛЮБОВЬ — ЭТО ШОУ!", font=font("arialbd.ttf", 22), fill=(255, 255, 255, 240), anchor="mm",
           stroke_width=2, stroke_fill=(130, 30, 100, 255))
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 78) - 0.5)[..., None] * 16
    finish_poster(arr2, "poster_pop_2004.png", seed=202, crease=True, dirt=0.22, fade=0.12)


def poster_film():
    W, H = PW, PH
    arr = grad_v(W, H, (8, 8, 12), (64, 10, 12), power=1.1)
    arr = add_glow(arr, W // 2, int(H * 0.52), 300, (190, 40, 26), 0.65, 1.9)
    arr = add_glow(arr, W // 2, int(H * 0.52), 150, (255, 140, 50), 0.35, 2.0)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(21)
    x = 0
    while x < W:
        bw = rnd.randint(28, 70); bh = rnd.randint(40, 150)
        d.rectangle([x, H * 0.78 - bh, x + bw, H * 0.81], fill=(8, 7, 10, 255))
        for _ in range(rnd.randint(1, 4)):
            wx = x + rnd.randint(4, max(5, bw - 8)); wy = H * 0.78 - rnd.randint(8, max(10, bh - 8))
            d.rectangle([wx, wy, wx + 4, wy + 6], fill=(255, 190, 90, rnd.randint(90, 200)))
        x += bw + rnd.randint(0, 6)
    bx, by = W // 2, 566
    sil = (6, 6, 9, 255)
    d.polygon([(bx - 130, by), (bx + 130, by), (bx + 104, by - 150), (bx + 50, by - 186),
               (bx - 50, by - 186), (bx - 104, by - 150)], fill=sil)
    d.rectangle([bx - 24, by - 214, bx + 24, by - 176], fill=sil)
    d.ellipse([bx - 42, by - 286, bx + 42, by - 200], fill=sil)
    d.pieslice([bx - 46, by - 290, bx + 46, by - 214], 180, 360, fill=sil)
    d.polygon([(bx - 52, by - 186), (bx, by - 148), (bx + 52, by - 186), (bx + 34, by - 200), (bx - 34, by - 200)], fill=sil)
    d.arc([bx - 132, by - 190, bx + 132, by + 20], 200, 280, fill=(255, 90, 50, 170), width=4)
    d.text((W // 2, 40), "НОВЫЙ СЕРИАЛ ОСЕНИ", font=font("arialbd.ttf", 23), fill=(235, 200, 130, 255), anchor="ma")
    f1 = fit_font("impact.ttf", "ЖЁСТКИЕ", 470, 92)
    f2 = fit_font("impact.ttf", "ПРАВИЛА", 470, 106)
    d.text((W // 2, 76), "ЖЁСТКИЕ", font=f1, fill=(245, 240, 232, 255), anchor="ma", stroke_width=3, stroke_fill=(20, 8, 10, 255))
    d.text((W // 2, 166), "ПРАВИЛА", font=f2, fill=(226, 44, 32, 255), anchor="ma", stroke_width=4, stroke_fill=(20, 8, 10, 255))
    d.text((W // 2, 592), "ОНИ НЕ ИГРАЮТ ПО ПРАВИЛАМ", font=font("arialbd.ttf", 23), fill=(245, 238, 226, 255), anchor="ma")
    d.text((W // 2, 638), "ПО БУДНЯМ  •  21:00", font=font("arialbd.ttf", 24), fill=(235, 190, 120, 255), anchor="ma")
    d.text((W - 18, H - 22), "16+", font=font("arialbd.ttf", 18), fill=(230, 225, 210, 200), anchor="rs")
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 79) - 0.5)[..., None] * 18
    finish_poster(arr2, "poster_film_2000.png", seed=303, crease=True, dirt=0.26)


def poster_racing():
    W, H = PW, PH
    arr = grad_v(W, H, (4, 6, 20), (10, 20, 54), power=1.0)
    arr = add_glow(arr, W // 2, int(H * 0.66), 320, (40, 150, 235), 0.55, 1.8)
    arr = add_glow(arr, int(W * 0.78), int(H * 0.60), 190, (240, 50, 170), 0.45, 1.9)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    horizon = int(H * 0.60)
    for k in range(-8, 9):
        d.line([(W // 2 + k * 22, horizon), (W // 2 + k * 120, H)], fill=(70, 130, 220, 46), width=2)
    for k in range(1, 9):
        y = horizon + int((H - horizon) * (k / 9.0) ** 1.7)
        d.line([(0, y), (W, y)], fill=(70, 130, 220, 38), width=2)
    rnd = random.Random(33)
    x = 0
    while x < W:
        bw = rnd.randint(20, 54); bh = rnd.randint(26, 120)
        d.rectangle([x, horizon - bh, x + bw, horizon], fill=(6, 8, 18, 255))
        for _ in range(rnd.randint(2, 5)):
            wx = x + rnd.randint(3, max(4, bw - 6)); wy = horizon - rnd.randint(6, max(8, bh - 6))
            col = rnd.choice([(255, 200, 110, 190), (120, 220, 255, 170), (245, 90, 170, 160)])
            d.rectangle([wx, wy, wx + 4, wy + 5], fill=col)
        x += bw + rnd.randint(0, 5)
    d.polygon([(W // 2 - 38, horizon), (W // 2 + 38, horizon), (W + 220, H), (-220, H)], fill=(8, 10, 18, 235))
    for k in range(7):
        t0 = k / 7.0; t1 = t0 + 0.06
        y0 = horizon + (H - horizon) * t0 ** 1.6; y1 = horizon + (H - horizon) * t1 ** 1.6
        w0 = 3 + 26 * t0 ** 1.5; w1 = 3 + 26 * t1 ** 1.5
        d.line([(W // 2, y0), (W // 2, y1)], fill=(240, 240, 240, 190), width=max(2, int((w0 + w1) / 2)))
    cy = int(H * 0.70)
    ox = 26
    body = [(ox + 40, cy + 52), (ox + 64, cy + 18), (ox + 138, cy + 4), (ox + 190, cy - 22), (ox + 300, cy - 22),
            (ox + 372, cy + 6), (ox + 438, cy + 20), (ox + 470, cy + 46), (ox + 452, cy + 66), (ox + 60, cy + 66)]
    d.line([(ox + 56, cy + 72), (ox + 458, cy + 72)], fill=(255, 60, 190, 220), width=9)
    d.line([(ox + 70, cy + 78), (ox + 446, cy + 78)], fill=(70, 220, 255, 150), width=4)
    d.polygon(body, fill=(10, 12, 22, 255), outline=(120, 220, 255, 255))
    d.polygon([(ox + 196, cy - 16), (ox + 236, cy - 36), (ox + 300, cy - 36), (ox + 336, cy - 14)], fill=(40, 90, 140, 235))
    for wx in (ox + 118, ox + 382):
        d.ellipse([wx - 38, cy + 36, wx + 38, cy + 112], fill=(6, 7, 12, 255), outline=(140, 150, 170, 255), width=5)
        d.ellipse([wx - 16, cy + 58, wx + 16, cy + 90], fill=(90, 100, 120, 255))
    for _ in range(22):
        x0 = rnd.randint(0, W); y0 = rnd.randint(horizon + 20, H - 30); L = rnd.randint(30, 130)
        d.line([(x0, y0), (x0 - L, y0)], fill=rnd.choice([(120, 220, 255, 70), (255, 90, 200, 70)]), width=2)
    f1 = fit_font("ariblk.ttf", "НОЧНОЙ", 470, 76)
    f2 = fit_font("ariblk.ttf", "ДРИФТ", 470, 104)
    d.text((W // 2, 30), "НОЧНОЙ", font=f1, fill=(120, 232, 255, 255), anchor="ma", stroke_width=3, stroke_fill=(8, 10, 30, 255))
    d.text((W // 2, 96), "ДРИФТ", font=f2, fill=(120, 232, 255, 255), anchor="ma", stroke_width=4, stroke_fill=(8, 10, 30, 255))
    d.text((W // 2, 206), "СТРИТ-РЕЙСИНГ • 2004", font=font("arialbd.ttf", 26), fill=(255, 110, 200, 255), anchor="ma",
           stroke_width=2, stroke_fill=(8, 10, 30, 255))
    d.text((W // 2, 686), "СУББОТА 23:00  •  АЭРОДРОМ «ВОСТОЧНЫЙ»", font=font("arialbd.ttf", 16), fill=(235, 240, 255, 240), anchor="mm")
    arr2 = np.array(im, float) + (gnoise(H, W, 1.2, 1.2, 80) - 0.5)[..., None] * 18
    finish_poster(arr2, "poster_racing_2004.png", seed=404, crease=True, dirt=0.22, fade=0.08)


def tex_border_2000():
    S = 128
    img = Image.new("RGB", (S, S), (168, 146, 100))
    d = ImageDraw.Draw(img)
    dark = (70, 52, 34); mid = (122, 98, 62); red = (126, 44, 36); lite = (214, 190, 134); olive = (84, 86, 56)
    d.rectangle([0, 0, S, 11], fill=dark); d.rectangle([0, 13, S, 18], fill=lite)
    d.rectangle([0, S - 12, S, S], fill=dark); d.rectangle([0, S - 19, S, S - 14], fill=lite)
    d.rectangle([0, 22, S, 25], fill=mid); d.rectangle([0, S - 26, S, S - 23], fill=mid)
    cx, cy = 64, 64
    for ang in range(0, 360, 45):
        a = math.radians(ang); L = 30 if ang % 90 == 0 else 22
        dx, dy = math.cos(a), math.sin(a); px, py = -dy, dx
        pts = [(cx + dx * 9, cy + dy * 9), (cx + dx * L * 0.55 + px * 7, cy + dy * L * 0.55 + py * 7),
               (cx + dx * L, cy + dy * L), (cx + dx * L * 0.55 - px * 7, cy + dy * L * 0.55 - py * 7)]
        d.polygon(pts, fill=olive if ang % 90 else red)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=lite)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=red)
    for xx in (0, 128):
        d.polygon([(xx, cy - 14), (xx + 8, cy), (xx, cy + 14), (xx - 8, cy)], fill=red)
    arr = np.array(img, float)
    n = gnoise(S, S, 30, 30, 77)
    arr *= (0.86 + 0.24 * n[..., None])
    g = gnoise(S, S, 1.3, 1.3, 79) - 0.5
    arr += 10 * g[..., None]
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(TEX, "tex_border_2000.png"))
    print("saved tex_border_2000.png")


if __name__ == "__main__":
    poster_film()          # «ЖЁСТКИЕ ПРАВИЛА» — используется в комнате ГГ
    tex_border_2000()      # бордюр обоев
    print("POSTERS + BORDER DONE")
