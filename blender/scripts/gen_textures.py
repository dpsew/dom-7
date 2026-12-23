# -*- coding: utf-8 -*-
"""
Генератор бесшовных текстур (512x512) для «сталинки» в стилистике MiSide × PS2:
рисованные, чистые по форме, но грязные и потрёпанные по настроению.
Запуск: python gen_textures.py
Результат: A:\neiro\kitai\game\blender\textures\tex_*.png
"""
import os
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W = H = 512
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"))
os.makedirs(OUT, exist_ok=True)


def nrm(a):
    lo, hi = np.percentile(a, 2), np.percentile(a, 98)
    return np.clip((a - lo) / (hi - lo + 1e-9), 0.0, 1.0)


def tnoise(sx, sy=None, seed=0, h=H, w=W):
    """Периодический (бесшовный) гауссов шум; sx, sy — длина корреляции в пикселях."""
    if sy is None:
        sy = sx
    rng = np.random.default_rng(seed)
    white = rng.normal(size=(h, w))
    F = np.fft.fft2(white)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    filt = np.exp(-2.0 * (math.pi ** 2) * ((fx * sx) ** 2 + (fy * sy) ** 2))
    n = np.fft.ifft2(F * filt).real
    return nrm(n)


def fbm(seed, scales=(128, 48, 18, 7), weights=(1.0, 0.6, 0.35, 0.2)):
    acc = np.zeros((H, W))
    for i, (s, wgt) in enumerate(zip(scales, weights)):
        acc += wgt * (tnoise(s, s, seed + i * 17) - 0.5)
    return nrm(acc)


def save(arr, name):
    if isinstance(arr, np.ndarray):
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        im = Image.fromarray(arr, "RGB")
    else:
        im = arr
    p = os.path.join(OUT, name)
    im.save(p)
    print("saved", name, im.size)


def cracks_layer(seed, count, wmax=1, blur=0.6):
    cracks = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(cracks)
    rnd = random.Random(seed)
    for _ in range(count):
        x, y = rnd.randint(26, W - 26), rnd.randint(26, H - 26)
        pts = [(x, y)]
        for _ in range(rnd.randint(7, 16)):
            x += rnd.randint(-13, 13)
            y += rnd.randint(4, 15)
            x = min(max(x, 8), W - 8)
            y = min(max(y, 8), H - 8)
            pts.append((x, y))
        d.line(pts, fill=210, width=wmax)
    return np.array(cracks.filter(ImageFilter.GaussianBlur(blur)), float) / 255.0


# ---------------------------------------------------------------- фасад
def tex_plaster_ochre():
    base = np.array([160, 139, 96], float)     # выцветшая сталинская охра
    dark = np.array([76, 68, 52], float)
    light = np.array([190, 174, 132], float)
    img = np.zeros((H, W, 3)) + base
    t = np.clip((fbm(11) - 0.50) * 2.8, 0, 1)[..., None] * 0.65
    img = img * (1 - t) + dark * t
    t2 = np.clip((tnoise(100, 64, 23) - 0.60) * 3.0, 0, 1)[..., None] * 0.40
    img = img * (1 - t2) + light * t2
    st = tnoise(5, 110, 37)
    mask = np.clip((st - 0.55) * 3.5, 0, 1) * np.clip((tnoise(70, 140, 41) - 0.35) * 2.5, 0, 1) * 0.65
    img = img * (1 - mask[..., None]) + dark * mask[..., None]
    # отслоения штукатурки (светлые пятна раствора)
    rnd = random.Random(5)
    peel = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(peel)
    for _ in range(5):
        cx, cy = rnd.randint(50, W - 50), rnd.randint(50, H - 50)
        pts = []
        for i in range(9):
            a = 2 * math.pi * i / 9
            r = rnd.randint(14, 44)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.72))
        d.polygon(pts, fill=255)
    pe = np.array(peel.filter(ImageFilter.GaussianBlur(1.2)), float) / 255.0
    img = img * (1 - 0.5 * pe[..., None]) + np.array([124, 107, 86], float) * (0.5 * pe[..., None])
    cr = cracks_layer(5, 7)
    img = img * (1 - 0.65 * cr[..., None]) + np.array([44, 39, 31], float) * (0.65 * cr[..., None])
    g = tnoise(1.4, 1.4, 51) - 0.5
    img += 18 * g[..., None]
    save(img, "tex_plaster_ochre.png")


def tex_rust_base():
    """1-й этаж: тёмный рустованный камень (блоки 4x8 со смещением)."""
    cols, rows = 4, 8
    bw, bh = W // cols, H // rows
    rnd = random.Random(7)
    img = Image.new("RGB", (W, H), (24, 22, 21))
    d = ImageDraw.Draw(img)
    for r in range(rows):
        off = (bw // 2) if (r % 2) else 0
        for c in range(cols + 1):
            x = c * bw - off
            y = r * bh
            v = rnd.uniform(0.82, 1.12)
            base = (int(74 * v), int(70 * v), int(63 * v))
            for dx in (-W, 0, W):
                x0 = x + dx + 3
                x1 = x + dx + bw - 3
                y0 = y + 3
                y1 = y + bh - 3
                if x1 < 0 or x0 > W:
                    continue
                d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=base)
                d.line([(x0 + 4, y1 - 3), (x0 + 4, y0 + 4), (x1 - 4, y0 + 4)],
                       fill=(min(255, base[0] + 34), min(255, base[1] + 32), min(255, base[2] + 28)), width=3)
                d.line([(x0 + 4, y1 - 4), (x1 - 4, y1 - 4), (x1 - 4, y0 + 4)],
                       fill=(max(0, base[0] - 30), max(0, base[1] - 28), max(0, base[2] - 24)), width=3)
    arr = np.array(img, float)
    arr *= (0.78 + 0.44 * fbm(71)[..., None])
    st = tnoise(5, 120, 77)
    mask = np.clip((st - 0.58) * 3.2, 0, 1) * 0.6
    arr = arr * (1 - mask[..., None]) + np.array([22, 21, 19], float) * mask[..., None]
    damp = np.clip((tnoise(80, 50, 91) - 0.62) * 3.0, 0, 1) * 0.4
    arr = arr * (1 - damp[..., None]) + np.array([46, 58, 42], float) * damp[..., None]
    g = tnoise(1.5, 1.5, 97) - 0.5
    arr += 15 * g[..., None]
    save(arr, "tex_rust_base.png")


def tex_decor_white():
    base = np.array([192, 183, 162], float)
    dark = np.array([102, 94, 80], float)
    img = np.zeros((H, W, 3)) + base
    t = np.clip((fbm(201) - 0.50) * 2.6, 0, 1)[..., None] * 0.55
    img = img * (1 - t) + dark * t
    st = tnoise(6, 90, 207)
    mask = np.clip((st - 0.58) * 3.2, 0, 1) * 0.45
    img = img * (1 - mask[..., None]) + dark * mask[..., None]
    cr = cracks_layer(9, 8, blur=0.5)
    img = img * (1 - 0.6 * cr[..., None]) + np.array([62, 56, 46], float) * (0.6 * cr[..., None])
    g = tnoise(1.5, 1.5, 211) - 0.5
    img += 13 * g[..., None]
    save(img, "tex_decor_white.png")


# ---------------------------------------------------------------- интерьер
def _blob_mask(thr, seed, sx=42, sy=36, blur=0.8):
    p = tnoise(sx, sy, seed)
    m = ((p > thr) * 255).astype(np.uint8)
    return np.array(Image.fromarray(m).filter(ImageFilter.GaussianBlur(blur)), float) / 255.0


def tex_corridor_high():
    """Верх коридора: облезлая грязно-бежевая побелка с мелкими отслоениями."""
    base = np.array([190, 179, 150], float)
    stain = np.array([146, 132, 104], float)
    plaster = np.array([160, 150, 134], float)
    primer = np.array([176, 154, 138], float)
    img = np.zeros((H, W, 3)) + base
    # лёгкие пятна сырости
    t = np.clip((fbm(301) - 0.50) * 2.0, 0, 1)[..., None] * 0.24
    img = img * (1 - t) + stain * t
    # тонкие вертикальные потёки (везде, без крупных зон)
    st = tnoise(4, 100, 307)
    mask = np.clip((st - 0.56) * 3.0, 0, 1) * 0.26 * (0.45 + 0.55 * tnoise(160, 160, 311))
    img = img * (1 - mask[..., None]) + stain * mask[..., None]
    # редкие мелкие отслоения краски — только точечно
    for idx, (thr, col, strength, sx, sy) in enumerate(((0.935, plaster, 0.55, 9, 7),
                                                        (0.955, primer, 0.50, 6, 5))):
        m = _blob_mask(thr, 313 + idx * 4, sx, sy, 0.5)
        edge = np.clip(m * 1.6, 0, 1)
        rim = np.clip(edge - 0.65, 0, 1) * 1.8
        img = img * (1 - strength * edge[..., None]) + col * (strength * edge[..., None])
        img = img * (1 - 0.28 * rim[..., None]) + np.array([112, 100, 82], float) * (0.28 * rim[..., None])
    cr = cracks_layer(315, 6, blur=0.5)
    img = img * (1 - 0.3 * cr[..., None]) + np.array([104, 94, 78], float) * (0.3 * cr[..., None])
    g = tnoise(1.6, 1.6, 331) - 0.5
    img += 11 * g[..., None]
    save(img, "tex_corridor_high.png")


def tex_corridor_low():
    """Низ коридора: тёмно-зелёная масляная краска с царапинами, потёртостями и сколами."""
    base = np.array([48, 88, 76], float)
    dark = np.array([34, 64, 56], float)
    light = np.array([78, 120, 102], float)
    chip = np.array([138, 112, 98], float)
    img = np.zeros((H, W, 3)) + base
    t = np.clip((fbm(401) - 0.48) * 2.0, 0, 1)[..., None] * 0.20
    img = img * (1 - t) + dark * t
    st = tnoise(90, 14, 407)
    mask = np.clip((st - 0.58) * 3.0, 0, 1) * 0.34
    img = img * (1 - mask[..., None]) + light * mask[..., None]
    scr = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(scr)
    rnd = random.Random(21)
    for _ in range(30):
        x, y = rnd.randint(10, W - 10), rnd.randint(10, H - 10)
        L = rnd.randint(15, 95)
        ang = rnd.uniform(-0.5, 0.5) + (math.pi / 2 if rnd.random() < 0.3 else 0)
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=rnd.randint(90, 200), width=1)
    sc = np.array(scr.filter(ImageFilter.GaussianBlur(0.4)), float) / 255.0
    img = img * (1 - 0.42 * sc[..., None]) + np.array([124, 156, 136], float) * (0.42 * sc[..., None])
    # редкие мелкие сколы краски до грунтовки
    m = _blob_mask(0.94, 419, 8, 6, 0.5)
    edge = np.clip(m * 1.6 - 0.6, 0, 1) * 2.0
    img = img * (1 - 0.8 * m[..., None]) + chip * (0.8 * m[..., None])
    img = img * (1 - 0.5 * edge[..., None]) + dark * (0.5 * edge[..., None])
    st2 = tnoise(4, 80, 421)
    msk = np.clip((st2 - 0.6) * 3.0, 0, 1) * 0.18
    img = img * (1 - msk[..., None]) + dark * msk[..., None]
    g = tnoise(1.6, 1.6, 431) - 0.5
    img += 11 * g[..., None]
    save(img, "tex_corridor_low.png")


def _wall_medallion(d, cx, cy, dark, lite, mid):
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        L = 46 if ang % 90 == 0 else 34
        Wd = 9.5 if ang % 90 == 0 else 7.5
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        pts = [(cx + dx * 5, cy + dy * 5),
               (cx + dx * L * 0.45 + px * Wd, cy + dy * L * 0.45 + py * Wd),
               (cx + dx * L, cy + dy * L),
               (cx + dx * L * 0.45 - px * Wd, cy + dy * L * 0.45 - py * Wd)]
        d.polygon(pts, fill=dark)
    for ang in range(22, 360, 45):
        a = math.radians(ang)
        L = 30
        Wd = 6.5
        dx, dy = math.cos(a), math.sin(a)
        px, py = -dy, dx
        pts = [(cx + dx * 4, cy + dy * 4),
               (cx + dx * L * 0.5 + px * Wd, cy + dy * L * 0.5 + py * Wd),
               (cx + dx * L, cy + dy * L),
               (cx + dx * L * 0.5 - px * Wd, cy + dy * L * 0.5 - py * Wd)]
        d.polygon(pts, fill=lite)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=lite)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=dark)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=lite)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        px = cx + math.cos(a) * 58
        py = cy + math.sin(a) * 58
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=mid)


def tex_wallpaper_gg():
    """Обои комнаты ГГ в духе РФ 2000-х: тёплые бежево-охристые обои с крупным растительным
    орнаментом (дамаск), пожелтевшие, с потёками, плесенью и оторванными кусками."""
    S = 512
    bg = (156, 136, 98)
    bg2 = (148, 128, 92)
    dark = (98, 78, 52)
    lite = (190, 168, 126)
    mid = (122, 102, 70)
    img = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(img)
    for x in range(0, S, 32):
        d.rectangle([x, 0, x + 15, S], fill=bg2)
        d.line([(x + 22, 0), (x + 22, S)], fill=(146, 126, 90), width=1)
    for gy in range(4):
        for gx in range(4):
            cx = gx * 128 + 64 + (64 if gy % 2 else 0)
            cy = gy * 128 + 64
            for ox in (-S, 0, S):
                _wall_medallion(d, cx + ox, cy, dark, lite, mid)
    arr = np.array(img, float)
    arr *= (0.80 + 0.30 * fbm(501)[..., None])
    t = np.clip((fbm(503, scales=(160, 60, 24, 9)) - 0.55) * 2.6, 0, 1)[..., None] * 0.52
    arr = arr * (1 - t) + np.array([74, 62, 44], float) * t
    st = tnoise(5, 130, 507)
    ms = np.clip((st - 0.58) * 3.2, 0, 1) * 0.36 * (0.4 + 0.6 * tnoise(170, 170, 509))
    arr = arr * (1 - ms[..., None]) + np.array([60, 50, 36], float) * ms[..., None]
    mold = _blob_mask(0.905, 513, 26, 22, 4.0)
    arr = arr * (1 - 0.70 * mold[..., None]) + np.array([38, 44, 36], float) * (0.70 * mold[..., None])
    # большие рваные куски обоев + вертикальные прорехи
    big = _blob_mask(0.815, 517, 46, 62, 1.3)
    big = np.clip(big * 1.9 - 0.16, 0, 1)
    tear = tnoise(7, 96, 519)
    strip = np.clip((tear - 0.805) * 7.0, 0, 1) * (0.55 + 0.45 * np.clip((fbm(523) - 0.35) * 2.5, 0, 1))
    mask = np.clip(np.maximum(big, strip), 0, 1)
    # рваный неровный край разрыва
    edge_n = (tnoise(5, 5, 535) - 0.5) * 0.30 + (tnoise(16, 16, 537) - 0.5) * 0.22
    mask = np.clip((mask + edge_n) * 3.4, 0, 1)
    # тень и светлая бахрома бумаги по краю разрыва
    m8 = Image.fromarray((mask * 255).astype(np.uint8))
    halo = np.array(m8.filter(ImageFilter.GaussianBlur(3.0)), float) / 255.0
    rim_dark = np.clip(halo - 0.20, 0, 1) * 2.2 * (1.0 - mask)
    eroded = np.array(m8.filter(ImageFilter.MinFilter(9)), float) / 255.0
    rim_light = np.clip(mask - eroded, 0, 1) * 2.2
    arr = arr * (1 - 0.60 * rim_dark[..., None]) + np.array([30, 26, 20], float) * (0.60 * rim_dark[..., None])
    arr = arr * (1 - 0.72 * rim_light[..., None]) + np.array([206, 192, 164], float) * (0.72 * rim_light[..., None])
    # под обоями: старая серая краска, местами штукатурка и плесень
    under = np.zeros((H, W, 3)) + np.array([98, 102, 90], float)
    plaster = np.clip((fbm(529, scales=(90, 36, 15, 6)) - 0.50) * 2.4, 0, 1)[..., None] * 0.75
    under = under * (1 - plaster) + np.array([144, 136, 118], float) * plaster
    under *= (0.80 + 0.36 * fbm(531)[..., None])
    damp = _blob_mask(0.86, 533, 24, 20, 3.0)
    under = under * (1 - 0.55 * damp[..., None]) + np.array([52, 56, 46], float) * (0.55 * damp[..., None])
    arr = arr * (1 - mask[..., None]) + under * mask[..., None]
    g = tnoise(1.2, 1.2, 531) - 0.5
    arr += 9 * g[..., None]
    save(arr, "tex_wallpaper_gg.png")


def tex_parquet():
    S = 512
    planks_w = 64
    img = np.zeros((S, S, 3), float)
    rnd = random.Random(31)
    base_colors = [(100, 65, 40), (116, 76, 46), (90, 58, 35), (126, 85, 52)]
    grain = tnoise(3, 90, 601) - 0.5
    grain2 = tnoise(12, 160, 603) - 0.5
    for c in range(S // planks_w):
        x0 = c * planks_w
        off = (c % 2) * 128
        for seg in range(2):
            y0 = off + seg * 256
            col = np.array(base_colors[(c * 3 + seg * 5 + rnd.randint(0, 2)) % len(base_colors)], float) * rnd.uniform(0.88, 1.1)
            ys = (np.arange(256) + y0) % S
            xs = np.arange(x0, x0 + planks_w)
            tile = np.zeros((256, planks_w, 3)) + col
            tile *= (1.0 + 0.32 * grain[np.ix_(ys, xs)][..., None] + 0.26 * grain2[np.ix_(ys, xs)][..., None])
            img[np.ix_(ys, xs)] = tile
    for c in range(S // planks_w):
        img[:, c * planks_w:c * planks_w + 3] *= 0.25
        off = (c % 2) * 128
        for seg in range(2):
            yj = (off + seg * 256) % S
            img[yj:yj + 3, c * planks_w:(c + 1) * planks_w] *= 0.25
    wear = fbm(611)
    img *= (0.80 + 0.36 * wear[..., None])
    dark = np.clip((tnoise(120, 90, 617) - 0.55) * 2.6, 0, 1) * 0.5
    img = img * (1 - dark[..., None]) + np.array([26, 18, 12], float) * dark[..., None]
    save(img, "tex_parquet.png")


def tex_ceiling():
    base = np.array([186, 180, 164], float)
    dark = np.array([92, 78, 58], float)
    img = np.zeros((H, W, 3)) + base
    t = np.clip((fbm(701) - 0.52) * 2.6, 0, 1)[..., None] * 0.55
    img = img * (1 - t) + np.array([156, 148, 132], float) * t
    # пятна протечек: целиком внутри тайла (бесшовно), неровной формы, неброские
    rnd = random.Random(33)
    yy, xx = np.mgrid[0:H, 0:W]
    ring = np.zeros((H, W))
    fill = np.zeros((H, W))
    for i in range(4):
        cx, cy = rnd.randint(130, 382), rnd.randint(130, 382)
        R = rnd.uniform(24, 54)
        wx = (tnoise(46, 46, 733 + i * 7) - 0.5) * 44.0
        wy = (tnoise(46, 46, 739 + i * 7) - 0.5) * 44.0
        r = np.sqrt((xx + wx - cx) ** 2 + (yy + wy - cy) ** 2)
        ring = np.maximum(ring, np.exp(-((r - R) / 6.0) ** 2))
        fill = np.maximum(fill, np.clip((R - r) / 16.0, 0, 1))
    img = img * (1 - 0.18 * fill[..., None]) + np.array([152, 138, 114], float) * (0.18 * fill[..., None])
    img = img * (1 - 0.20 * ring[..., None]) + np.array([116, 100, 80], float) * (0.20 * ring[..., None])
    cr = cracks_layer(35, 6, blur=0.6)
    img = img * (1 - 0.42 * cr[..., None]) + dark * (0.42 * cr[..., None])
    g = tnoise(1.5, 1.5, 741) - 0.5
    img += 12 * g[..., None]
    save(img, "tex_ceiling.png")


def tex_concrete():
    base = np.array([112, 108, 100], float)
    img = np.zeros((H, W, 3)) + base
    img *= (0.74 + 0.45 * fbm(801)[..., None])
    p = tnoise(2.2, 2.2, 807)
    mask = (p < 0.16).astype(float)
    img = img * (1 - 0.5 * mask[..., None]) + np.array([44, 42, 38], float) * (0.5 * mask[..., None])
    d1 = np.clip((tnoise(90, 70, 811) - 0.58) * 2.8, 0, 1) * 0.5
    img = img * (1 - d1[..., None]) + np.array([56, 52, 46], float) * d1[..., None]
    st = tnoise(6, 100, 817)
    ms = np.clip((st - 0.60) * 3.0, 0, 1) * 0.35
    img = img * (1 - ms[..., None]) + np.array([46, 43, 38], float) * ms[..., None]
    img[:, 0:3] *= 0.4
    img[:, 254:258] *= 0.45
    g = tnoise(1.4, 1.4, 821) - 0.5
    img += 15 * g[..., None]
    save(img, "tex_concrete.png")


def tex_wood_dark():
    base = np.array([96, 64, 42], float)
    dark = np.array([44, 28, 19], float)
    grain = tnoise(3.0, 120, 901) - 0.5
    grain2 = tnoise(14, 180, 903) - 0.5
    t = np.clip(grain * 2.0 + 0.5, 0, 1)[..., None]
    img = np.zeros((H, W, 3)) + base
    img = img * (1 - 0.6 * t) + dark * (0.6 * t)
    img *= (1.0 + 0.5 * grain2[..., None])
    scr = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(scr)
    rnd = random.Random(37)
    for _ in range(20):
        x, y = rnd.randint(10, 500), rnd.randint(10, 480)
        L = rnd.randint(10, 70)
        d.line([(x, y), (x + rnd.randint(-8, 8), y + L)], fill=rnd.randint(70, 150), width=1)
    s = np.array(scr.filter(ImageFilter.GaussianBlur(0.5)), float) / 255.0
    img = img * (1 - 0.32 * s[..., None]) + np.array([156, 122, 88], float) * (0.32 * s[..., None])
    g = tnoise(1.5, 1.5, 907) - 0.5
    img += 9 * g[..., None]
    save(img, "tex_wood_dark.png")


def tex_plaid():
    S = 512
    base = np.array([88, 30, 35], float)
    green = np.array([32, 56, 43], float)
    cream = np.array([180, 162, 126], float)
    img = np.zeros((S, S, 3)) + base
    t = np.arange(S)

    def band(center, half):
        d = np.abs(((t - center + S / 2) % S) - S / 2)
        return np.clip((half - d) / 2.0, 0, 1)

    v_green = np.zeros(S)
    v_cream = np.zeros(S)
    for c in range(0, S, 128):
        v_green = np.maximum(v_green, band(c + 32, 22))
        v_cream = np.maximum(v_cream, band(c + 90, 3.5))
    img = img * (1 - 0.78 * v_green[None, :, None]) + green * (0.78 * v_green[None, :, None])
    img = img * (1 - 0.78 * v_green[:, None, None]) + green * (0.78 * v_green[:, None, None])
    img = img * (1 - 0.82 * v_cream[None, :, None]) + cream * (0.82 * v_cream[None, :, None])
    img = img * (1 - 0.82 * v_cream[:, None, None]) + cream * (0.82 * v_cream[:, None, None])
    img *= (0.80 + 0.40 * fbm(951)[..., None])
    g = tnoise(1.6, 1.6, 957) - 0.5
    img += 13 * g[..., None]
    save(img, "tex_plaid.png")


def tex_panelka():
    """Фасад панельной пяти/девятиэтажки (тайл 5.6 м = 3 окна × 2 этажа): серые панели со швами,
    тёмные окна (часть с фанерой, шторой или решёткой), потёки и грязь."""
    S = 512
    cw, ch = S / 3.0, S / 2.0
    img = Image.new("RGB", (S, S), (104, 102, 96))
    d = ImageDraw.Draw(img)
    rnd = random.Random(71)
    for r in range(2):
        for c in range(3):
            v = rnd.uniform(0.84, 1.12)
            col = (int(104 * v), int(102 * v), int(95 * v))
            d.rectangle([int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)], fill=col)
    seam = (44, 42, 38)
    for r in range(3):
        y = int(r * ch)
        d.rectangle([0, max(0, y - 3), S, y + 2], fill=seam)
    for c in range(3):
        x = int(c * cw)
        d.rectangle([max(0, x - 2), 0, x + 2, S], fill=seam)
    for r in range(2):
        for c in range(3):
            cx = (c + 0.5) * cw
            cy = (r + 0.5) * ch
            x0, x1 = cx - 43, cx + 43
            y0, y1 = cy - 60, cy + 60
            d.rectangle([x0 - 5, y0 - 5, x1 + 5, y1 + 5], fill=(140, 136, 124))
            d.rectangle([x0, y0, x1, y1], fill=(20, 24, 32))
            k = rnd.random()
            if k < 0.20:
                d.polygon([(x0, y1), (x0 + 48, y1), (x0, y0 + 42)], fill=(74, 70, 60))
            elif k < 0.42:
                d.rectangle([x0, y0, x1, y0 + 32], fill=(98, 88, 74))
            elif k < 0.54:
                for bx in range(x0 - 12, x1 + 14, 14):
                    d.line([(bx, y0 - 4), (bx, y1 + 4)], fill=(62, 60, 56), width=3)
            d.line([(cx, y0), (cx, y1)], fill=(138, 134, 122), width=5)
            d.line([(x0, cy - 14), (x1, cy - 14)], fill=(138, 134, 122), width=5)
            d.rectangle([x0 - 8, y1 + 5, x1 + 8, y1 + 11], fill=(124, 120, 110))
    arr = np.array(img, float)
    arr *= (0.80 + 0.34 * fbm(1101)[..., None])
    st = tnoise(6, 110, 1103)
    mask = np.clip((st - 0.58) * 3.0, 0, 1) * 0.45
    arr = arr * (1 - mask[..., None]) + np.array([48, 42, 36], float) * mask[..., None]
    d1 = np.clip((tnoise(140, 100, 1107) - 0.55) * 2.6, 0, 1) * 0.35
    arr = arr * (1 - d1[..., None]) + np.array([58, 56, 50], float) * d1[..., None]
    g = tnoise(1.4, 1.4, 1111) - 0.5
    arr += 12 * g[..., None]
    save(arr, "tex_panelka.png")


def tex_asphalt_yard():
    """Дворовый асфальт (тайл 4 м): тёмный, с заплатами, трещинами, масляными пятнами и лужами."""
    base = np.array([54, 55, 58], float)
    img = np.zeros((H, W, 3)) + base
    img *= (0.72 + 0.45 * fbm(1201)[..., None])
    rnd = random.Random(77)
    for _ in range(4):
        x0, y0 = rnd.randint(0, W - 130), rnd.randint(0, H - 110)
        w, h = rnd.randint(50, 120), rnd.randint(40, 100)
        img[y0:y0 + h, x0:x0 + w] *= rnd.uniform(0.76, 1.2)
    cr = cracks_layer(1211, 10, blur=0.5)
    cr2 = np.roll(cracks_layer(1213, 7, blur=0.5), (140, 200), axis=(0, 1))
    cr = np.clip(cr + cr2, 0, 1)
    img = img * (1 - 0.62 * cr[..., None]) + np.array([20, 20, 22], float) * (0.62 * cr[..., None])
    oil = _blob_mask(0.90, 1217, 34, 28, 5.0)
    img = img * (1 - 0.55 * oil[..., None]) + np.array([16, 16, 18], float) * (0.55 * oil[..., None])
    pud = _blob_mask(0.925, 1221, 46, 38, 3.0)
    img = img * (1 - 0.7 * pud[..., None]) + np.array([26, 32, 44], float) * (0.7 * pud[..., None])
    g = tnoise(1.5, 1.5, 1231) - 0.5
    img += 14 * g[..., None]
    save(img, "tex_asphalt_yard.png")



def _tile_tex(name, fn):
    fn()
    save_placeholder = None


def tex_wallpaper_soviet():
    """Обои «советские»: вертикальные полосы бежево-зелёные с мелким ромбом."""
    S = 512
    img = Image.new("RGB", (S, S), (150, 148, 112))
    d = ImageDraw.Draw(img)
    for x in range(0, S, 32):
        d.rectangle([x, 0, x + 13, S], fill=(134, 138, 104))
        d.line([(x + 20, 0), (x + 20, S)], fill=(108, 112, 82), width=1)
        for y in range(16, S, 32):
            cx = x + 22
            pts = [(cx, y - 9), (cx + 6, y), (cx, y + 9), (cx - 6, y)]
            d.polygon(pts, fill=(170, 160, 114))
            d.point((cx, y), fill=(96, 92, 68))
    arr = np.array(img, float)
    arr *= (0.82 + 0.30 * fbm(1301)[..., None])
    t = np.clip((fbm(1303, scales=(150, 56, 22, 8)) - 0.56) * 2.6, 0, 1)[..., None] * 0.42
    arr = arr * (1 - t) + np.array([80, 74, 58], float) * t
    mold = _blob_mask(0.91, 1307, 26, 22, 4.0)
    arr = arr * (1 - 0.6 * mold[..., None]) + np.array([42, 46, 38], float) * (0.6 * mold[..., None])
    g = tnoise(1.5, 1.5, 1311) - 0.5
    arr += 10 * g[..., None]
    save(arr, "tex_wallpaper_soviet.png")


def tex_wallpaper_blue():
    """Обои голубовато-серые с белёсыми цветочками (провинция 80-90-х)."""
    S = 512
    img = Image.new("RGB", (S, S), (112, 130, 140))
    d = ImageDraw.Draw(img)
    for gy in range(4):
        for gx in range(4):
            cx = gx * 128 + 64 + (64 if gy % 2 else 0)
            cy = gy * 128 + 64
            for ox in (-S, 0, S):
                x = cx + ox
                for ang in range(0, 360, 60):
                    a = math.radians(ang)
                    px = x + math.cos(a) * 22
                    py = cy + math.sin(a) * 22
                    d.ellipse([px - 9, py - 6, px + 9, py + 6], fill=(160, 176, 182))
                d.ellipse([x - 13, cy - 22, x + 13, cy + 4], fill=(186, 198, 200))
                d.ellipse([x - 8, cy - 5, x + 8, cy + 16], fill=(146, 166, 176))
                d.ellipse([x - 5, cy - 5, x + 5, cy + 5], fill=(196, 190, 140))
    arr = np.array(img, float)
    arr *= (0.82 + 0.30 * fbm(1321)[..., None])
    t = np.clip((fbm(1323, scales=(150, 60, 24, 9)) - 0.56) * 2.6, 0, 1)[..., None] * 0.40
    arr = arr * (1 - t) + np.array([58, 64, 66], float) * t
    mold = _blob_mask(0.915, 1327, 26, 22, 4.0)
    arr = arr * (1 - 0.55 * mold[..., None]) + np.array([36, 42, 40], float) * (0.55 * mold[..., None])
    g = tnoise(1.5, 1.5, 1331) - 0.5
    arr += 10 * g[..., None]
    save(arr, "tex_wallpaper_blue.png")


def tex_wallpaper_red():
    """Обои бордовые с золотистым дамаском — «блуд»/«мещанство»."""
    S = 512
    img = Image.new("RGB", (S, S), (92, 34, 38))
    d = ImageDraw.Draw(img)
    for gy in range(4):
        for gx in range(4):
            cx = gx * 128 + 64 + (64 if gy % 2 else 0)
            cy = gy * 128 + 64
            for ox in (-S, 0, S):
                x = cx + ox
                d.polygon([(x, cy - 46), (x + 26, cy), (x, cy + 46), (x - 26, cy)], outline=(152, 114, 62), width=3)
                d.polygon([(x, cy - 28), (x + 15, cy), (x, cy + 28), (x - 15, cy)], fill=(126, 54, 46))
                d.ellipse([x - 6, cy - 6, x + 6, cy + 6], fill=(176, 136, 76))
    arr = np.array(img, float)
    arr *= (0.82 + 0.30 * fbm(1341)[..., None])
    t = np.clip((fbm(1343, scales=(150, 60, 24, 9)) - 0.58) * 2.6, 0, 1)[..., None] * 0.36
    arr = arr * (1 - t) + np.array([48, 32, 30], float) * t
    g = tnoise(1.5, 1.5, 1351) - 0.5
    arr += 9 * g[..., None]
    save(arr, "tex_wallpaper_red.png")


def tex_wallpaper_yellow():
    """Обои жёлто-охристые в мелкий ромбик (провинция)."""
    S = 512
    img = Image.new("RGB", (S, S), (162, 138, 86))
    d = ImageDraw.Draw(img)
    for x in range(0, S, 16):
        d.line([(x, 0), (x, S)], fill=(142, 120, 76), width=1)
    for y in range(0, S, 64):
        for x in range(0, S, 64):
            ox = x + (32 if (y // 64) % 2 else 0)
            d.polygon([(ox, y + 18), (ox + 11, y + 32), (ox, y + 46), (ox - 11, y + 32)], fill=(116, 88, 54))
            d.polygon([(ox, y + 25), (ox + 6, y + 32), (ox, y + 39), (ox - 6, y + 32)], fill=(184, 158, 100))
    arr = np.array(img, float)
    arr *= (0.80 + 0.32 * fbm(1361)[..., None])
    t = np.clip((fbm(1363, scales=(150, 60, 24, 9)) - 0.54) * 2.8, 0, 1)[..., None] * 0.50
    arr = arr * (1 - t) + np.array([84, 66, 42], float) * t
    g = tnoise(1.5, 1.5, 1371) - 0.5
    arr += 10 * g[..., None]
    save(arr, "tex_wallpaper_yellow.png")


def tex_linoleum():
    """Советский линолеум: коричнево-жёлтая мраморная крошка."""
    base = np.array([96, 76, 50], float)
    img = np.zeros((H, W, 3)) + base
    n1 = fbm(1381, scales=(90, 34, 13, 5))
    n2 = fbm(1385, scales=(60, 22, 9, 4))
    img = img * (0.70 + 0.50 * n1[..., None])
    m = (tnoise(6, 6, 1391) > 0.64)
    img[m] = img[m] * 0.55 + np.array([150, 120, 72], float) * 0.45
    m2 = (tnoise(9, 9, 1393) < 0.30)
    img[m2] = img[m2] * 0.6 + np.array([60, 44, 30], float) * 0.4
    t = np.clip((tnoise(120, 90, 1397) - 0.58) * 2.6, 0, 1)[..., None] * 0.35
    img = img * (1 - t) + np.array([44, 34, 24], float) * t
    g = tnoise(1.4, 1.4, 1401) - 0.5
    img += 10 * g[..., None]
    save(img, "tex_linoleum.png")


def tex_tile():
    """Кафель советской ванной: бело-голубая плитка 8×8 с швами, подтёками и плесенью в швах."""
    S = 512
    n = 8
    sz = S // n
    img = Image.new("RGB", (S, S), (120, 126, 126))
    d = ImageDraw.Draw(img)
    rnd = random.Random(41)
    for r in range(n):
        for c in range(n):
            x0, y0 = c * sz, r * sz
            v = rnd.uniform(0.86, 1.06)
            if (r + c) % 4 == 0:
                col = (int(150 * v), int(170 * v), int(176 * v))
            else:
                col = (int(186 * v), int(188 * v), int(176 * v))
            d.rectangle([x0 + 2, y0 + 2, x0 + sz - 3, y0 + sz - 3], fill=col)
            d.line([(x0 + 3, y0 + 3), (x0 + sz - 4, y0 + 3)], fill=(int(col[0] * 1.12), int(col[1] * 1.12), int(col[2] * 1.12)), width=2)
    arr = np.array(img, float)
    arr *= (0.82 + 0.28 * fbm(1411)[..., None])
    st = tnoise(6, 90, 1413)
    ms = np.clip((st - 0.60) * 3.0, 0, 1) * 0.42
    arr = arr * (1 - ms[..., None]) + np.array([96, 84, 58], float) * ms[..., None]
    mold = np.clip((tnoise(22, 22, 1417) - 0.64) * 3.4, 0, 1) * 0.45
    arr = arr * (1 - mold[..., None]) + np.array([44, 58, 46], float) * mold[..., None]
    g = tnoise(1.5, 1.5, 1421) - 0.5
    arr += 10 * g[..., None]
    save(arr, "tex_tile.png")

def enhance_all(out_dir):
    """HD-проход (в духе MiSide): апскейл 512 → 1024, сочнее цвета, чище и светлее, мягкая S-кривая контраста."""
    for fn in sorted(os.listdir(out_dir)):
        if not (fn.startswith("tex_") and fn.endswith(".png")):
            continue
        p = os.path.join(out_dir, fn)
        im = Image.open(p).convert("RGB")
        if im.size[0] < 1024:
            im = im.resize((1024, 1024), Image.LANCZOS)
        arr = np.asarray(im, float) / 255.0
        luma = (arr[..., 0] * 0.2126 + arr[..., 1] * 0.7152 + arr[..., 2] * 0.0722)[..., None]
        arr = luma + (arr - luma) * 1.20                 # насыщенность +20%
        arr = np.clip(arr, 0.0, 1.0)
        arr = arr * arr * (3.0 - 2.0 * arr) * 0.45 + arr * 0.55   # мягкий контраст
        arr = np.clip(arr * 1.11 + 0.014, 0.0, 1.0)      # светлее, чуть приподняты тени
        Image.fromarray((arr * 255.0 + 0.5).astype(np.uint8), "RGB").save(p, optimize=True)
        print("  enhanced", fn)


if __name__ == "__main__":
    tex_plaster_ochre()
    tex_rust_base()
    tex_decor_white()
    tex_corridor_high()
    tex_corridor_low()
    tex_wallpaper_gg()
    tex_parquet()
    tex_ceiling()
    tex_concrete()
    tex_wood_dark()
    tex_plaid()
    tex_wallpaper_soviet()
    tex_wallpaper_blue()
    tex_wallpaper_red()
    tex_wallpaper_yellow()
    tex_linoleum()
    tex_tile()
    tex_panelka()
    tex_asphalt_yard()
    enhance_all(OUT)
    print("ALL TEXTURES DONE ->", OUT)
