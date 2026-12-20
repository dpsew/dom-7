# -*- coding: utf-8 -*-
"""
Генератор звуков для прототипа «ДОМ 7» (чистый numpy, без сэмплов извне):
  amb_interior_loop.wav  — гул дома (16 с, бесшовный)
  amb_exterior_loop.wav  — ветер во дворе (16 с, бесшовный)
  hum_loop.wav           — жужжание лампы (4 с, бесшовный)
  step_1..4.wav          — шаги по паркету
  creak_1..3.wav         — скрипы половиц
  paper.wav              — шелест бумаги (записки)
  bang_1..2.wav          — дальние удары/хлопки
  glitch.wav             — цифровой глитч (Клава)
  blip.wav               — тихий тик диалога
Запуск: python gen_audio.py
"""
import os
import math
import random
import wave
import numpy as np

SR = 22050
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "godot", "assets", "audio"))
os.makedirs(OUT, exist_ok=True)


def save_wav(name, sig, peak=0.85):
    sig = np.asarray(sig, float)
    sig = sig - np.mean(sig) if len(sig) > SR * 2 else sig
    m = np.max(np.abs(sig)) + 1e-9
    sig = np.clip(sig / m * peak, -1.0, 1.0)
    data = (sig * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("saved %-24s %.2fs" % (name, len(sig) / SR))


def band_noise(n, seed, f_lo, f_hi, power=6.0):
    """Шум, отфильтрованный супер-гауссовым полосовым фильтром (циклический — для петель бесшовный)."""
    rng = np.random.default_rng(seed)
    white = rng.normal(size=n)
    F = np.fft.rfft(white)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    fc = 0.5 * (f_lo + f_hi)
    bw = 0.5 * (f_hi - f_lo) + 1e-9
    H = np.exp(-((f - fc) / bw) ** power)
    out = np.fft.irfft(F * H, n=n)
    return out / (np.max(np.abs(out)) + 1e-9)


# ------------------------------------------------------------------ шаги
def make_step(idx, seed):
    rng = random.Random(seed)
    n = int(0.26 * SR)
    t = np.arange(n) / SR
    f0 = rng.uniform(52.0, 68.0)
    thump = np.sin(2 * np.pi * (f0 * t + 7.0 * t * t)) * np.exp(-t / 0.055)
    noise = band_noise(n, seed + 1, 220, 1500) * np.exp(-t / 0.034) * 0.5
    click = band_noise(n, seed + 2, 1700, 5200) * np.exp(-t / 0.009) * 0.28
    sig = (thump * 0.95 + noise + click) * (1.0 - np.exp(-t / 0.0035))
    save_wav("step_%d.wav" % idx, sig, 0.8)


# ------------------------------------------------------------------ скрипы
def make_creak(idx, seed, dur=1.25):
    rng = random.Random(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    f0 = rng.uniform(170.0, 270.0)
    f1 = rng.uniform(110.0, 200.0)
    freq = np.linspace(f0, f1, n) + 16.0 * np.sin(2 * np.pi * rng.uniform(0.6, 1.3) * t + rng.uniform(0, 6))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    raw = np.sign(np.sin(ph)) * 0.32 + np.sin(ph * 1.5) * 0.25 + np.sin(ph * 0.5) * 0.15
    spec = np.fft.rfft(raw)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    tone = np.fft.irfft(spec * np.exp(-((fr - 700.0) / 520.0) ** 6), n=n)
    gate = np.clip(np.sin(2 * np.pi * rng.uniform(2.2, 3.8) * t + 0.7 * np.sin(2 * np.pi * 0.7 * t)) + 0.55, 0, 1)
    grain = band_noise(n, seed + 5, 500, 2600) * 0.25 * gate
    sig = (tone + grain) * (0.35 + 0.65 * gate) * (np.sin(np.pi * t / dur) ** 0.5)
    save_wav("creak_%d.wav" % idx, sig, 0.7)


# ------------------------------------------------------------------ гул лампы (петля 4 с)
def make_hum(dur=4.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    buzz = np.zeros(n)
    for k, amp in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.12), (6, 0.08)):
        buzz += amp * np.sin(2 * np.pi * (100.0 * k) * t + 0.3 * k) * (1.0 if k == 1 else (0.7 + 0.3 * np.sin(2 * np.pi * 0.5 * t + k)))
    buzz = np.tanh(buzz * 1.8)
    hiss = band_noise(n, 1001, 2500, 6000) * 0.07 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t))
    rng = np.random.default_rng(1002)
    crack = np.zeros(n)
    for _ in range(18):
        pos = int(rng.integers(0, n))
        L = int(0.004 * SR)
        seg = rng.normal(0, 1, L) * np.exp(-np.arange(L) / (0.0012 * SR))
        idx = (pos + np.arange(L)) % n
        crack[idx] += seg * 0.5
    sig = buzz * 0.42 + hiss + crack * 0.28
    save_wav("hum_loop.wav", sig, 0.5)


# ------------------------------------------------------------------ эмбиент дома (петля 16 с)
def make_amb_interior(dur=16.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    drone = np.zeros(n)
    for f, a, ph in ((36.0, 0.55, 0.0), (36.0625, 0.35, 1.3), (48.0, 0.30, 2.1), (72.0, 0.18, 0.7), (96.0, 0.07, 1.9)):
        lfo = 0.72 + 0.28 * np.sin(2 * np.pi * (0.0625 * (1 + int(f) % 3)) * t + ph)
        drone += a * np.sin(2 * np.pi * f * t + ph) * lfo
    rumble = band_noise(n, 2001, 25, 160) * 0.55 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.125 * t + 0.5))
    air = band_noise(n, 2002, 600, 2400) * 0.06 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.0625 * t + 2.0))
    whine = np.sin(2 * np.pi * 3968.0 * t + 2.0 * np.sin(2 * np.pi * 0.1875 * t)) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t + 1.0))
    sig = drone * 0.35 + rumble + air + whine
    save_wav("amb_interior_loop.wav", sig, 0.55)


# ------------------------------------------------------------------ ветер во дворе (петля 16 с)
def make_amb_exterior(dur=16.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    wind1 = band_noise(n, 3001, 90, 520) * (0.55 + 0.25 * np.sin(2 * np.pi * 0.125 * t + 0.4) + 0.15 * np.sin(2 * np.pi * 0.3125 * t + 1.7) + 0.08 * np.sin(2 * np.pi * 0.0625 * t))
    wind2 = band_noise(n, 3002, 500, 1600) * 0.35 * (0.45 + 0.30 * np.sin(2 * np.pi * 0.25 * t + 2.2) + 0.20 * np.sin(2 * np.pi * 0.4375 * t))
    hum = 0.10 * np.sin(2 * np.pi * 50.0 * t) + 0.05 * np.sin(2 * np.pi * 100.0 * t + 0.8) + 0.04 * np.sin(2 * np.pi * 100.0625 * t)
    sig = wind1 * 0.6 + wind2 * 0.4 + hum * 0.5
    save_wav("amb_exterior_loop.wav", sig, 0.55)


# ------------------------------------------------------------------ бумага
def make_paper():
    n = int(0.38 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(4001)
    hi = band_noise(n, 4002, 1800, 6500)
    mod = np.clip(rng.normal(0, 1, n), 0, None)
    mod = np.convolve(mod, np.ones(140) / 140, mode="same")
    env = (np.sin(np.pi * t / 0.38) ** 0.5) * (0.45 + 1.8 * mod)
    sig = hi * env + band_noise(n, 4003, 400, 1400) * 0.25 * env
    save_wav("paper.wav", sig, 0.65)


# ------------------------------------------------------------------ дальние удары
def make_bang(idx, seed):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    f0 = 46.0 + idx * 11.0
    thud = np.sin(2 * np.pi * (f0 * t + 5.0 * t * np.exp(-t * 6.0))) * np.exp(-t / 0.16)
    body = band_noise(n, seed + 1, 60, 300) * np.exp(-t / 0.09)
    tail = band_noise(n, seed + 2, 150, 900) * np.exp(-t / 0.5) * 0.15
    sig = (thud + body * 0.9 + tail) * (1.0 - np.exp(-t / 0.003))
    save_wav("bang_%d.wav" % idx, sig, 0.8)


# ------------------------------------------------------------------ глитч и блип
def make_glitch():
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(5001)
    sig = np.zeros(n)
    pos = 0
    while pos < n:
        seg = int(rng.uniform(0.012, 0.05) * SR)
        end = min(n, pos + seg)
        tt = t[pos:end] - t[pos]
        kind = int(rng.integers(0, 3))
        if kind == 0:
            f = float(rng.choice([220.0, 440.0, 660.0, 880.0, 1320.0, 1760.0]))
            s = np.sign(np.sin(2 * np.pi * f * tt)) * 0.4
        elif kind == 1:
            f = float(rng.uniform(1500.0, 4200.0))
            s = np.sin(2 * np.pi * f * tt) * 0.35
        else:
            s = rng.normal(0, 1, end - pos) * 0.3
        if rng.random() < 0.3:
            s = s * 0
        sig[pos:end] = s
        pos = end
    sig = np.round(sig * 6.0) / 6.0
    fade = np.clip(t / 0.004, 0, 1) * np.clip((0.42 - t) / 0.02, 0, 1)
    save_wav("glitch.wav", sig * fade, 0.6)


def make_blip():
    n = int(0.055 * SR)
    t = np.arange(n) / SR
    sig = np.sin(2 * np.pi * 880.0 * t) * np.exp(-t / 0.012) + 0.3 * np.sin(2 * np.pi * 1320.0 * t) * np.exp(-t / 0.008)
    save_wav("blip.wav", sig, 0.5)


if __name__ == "__main__":
    for i in range(1, 5):
        make_step(i, 100 + i * 17)
    for i in range(1, 4):
        make_creak(i, 200 + i * 23, dur=1.1 + i * 0.12)
    make_hum()
    make_amb_interior()
    make_amb_exterior()
    make_paper()
    make_bang(1, 301)
    make_bang(2, 317)
    make_glitch()
    make_blip()
    print("ALL AUDIO DONE ->", OUT)
