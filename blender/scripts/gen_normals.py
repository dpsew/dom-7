# -*- coding: utf-8 -*-
"""
Генератор normal-map (3D-рельеф текстур) для «ДОМ 7»:
читает бесшовные текстуры blender/textures/tex_*.png и печёт normal-map PNG в
godot/assets/textures/normals/<имя>_n.png (карта высот — яркость текстуры: швы/грязь/узор впалые, светлые пятна выпуклые).
Плюс noise_plaster_n.png — мягкий шум-рельеф для крашеных стен (материалы без текстуры).
Запуск: python gen_normals.py
"""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_IN = os.path.normpath(os.path.join(HERE, "..", "textures"))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "godot", "assets", "textures", "normals"))

STRENGTH = {
    "wallpaper": 2.2, "tile": 3.4, "rust_base": 3.2, "plaster": 1.8, "decor": 1.6,
    "corridor_high": 1.7, "corridor_low": 1.35, "parquet": 2.1, "ceiling": 1.5,
    "concrete": 2.0, "wood_dark": 2.5, "plaid": 2.5, "panelka": 2.2,
    "asphalt": 3.2, "linoleum": 1.35, "border": 1.9,
}


def strength_for(name):
    for key, v in STRENGTH.items():
        if key in name:
            return v
    return 1.8


def height_to_normal(h, strength, k=5.0):
    """h — карта высот [0..1] (H×W), возвращает RGB uint8 normal-map (бесшовный: np.roll)."""
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength * k
    ny = dy * strength * k          # в Godot Y нормали направлен вверх (изображение — сверху вниз)
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx /= ln
    ny /= ln
    nz /= ln
    out = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    return (np.clip(out, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)


def make_normal(path, out_path, strength):
    im = Image.open(path).convert("RGB")
    if im.size[0] != 1024:
        im = im.resize((1024, 1024), Image.LANCZOS)
    arr = np.asarray(im, float) / 255.0
    gray = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    g_im = Image.fromarray((np.clip(gray, 0, 1) * 255).astype(np.uint8), "L")
    blur = np.asarray(g_im.filter(ImageFilter.GaussianBlur(2.2)), float) / 255.0
    h = 0.45 * gray + 0.55 * blur
    nb = height_to_normal(h, strength, 5.0)
    Image.fromarray(nb, "RGB").save(out_path, optimize=True)
    print("normal:", os.path.basename(out_path))


def make_plaster_noise():
    rng = np.random.default_rng(4242)
    n = 512
    a = rng.random((n, n))
    im = Image.fromarray((a * 255).astype(np.uint8), "L")
    for r, w in ((10.0, 0.45), (3.0, 0.35), (1.0, 0.20)):
        b = im.filter(ImageFilter.GaussianBlur(r))
        if r == 10.0:
            acc = np.asarray(b, float) / 255.0 * w
        else:
            acc += np.asarray(b, float) / 255.0 * w
    h = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    nb = height_to_normal(h, 1.9, 5.0)
    p = os.path.join(OUT, "noise_plaster_n.png")
    Image.fromarray(nb, "RGB").resize((512, 512), Image.LANCZOS).save(p, optimize=True)
    print("normal: noise_plaster_n.png")


def main():
    os.makedirs(OUT, exist_ok=True)
    for fn in sorted(os.listdir(TEX_IN)):
        if fn.startswith("tex_") and fn.endswith(".png"):
            base = fn[:-4]
            make_normal(os.path.join(TEX_IN, fn), os.path.join(OUT, base + "_n.png"), strength_for(base))
    make_plaster_noise()
    print("NORMALS DONE ->", OUT)


if __name__ == "__main__":
    main()
