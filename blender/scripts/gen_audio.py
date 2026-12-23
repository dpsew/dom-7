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
  glitch.wav             — цифровой глитч (диалоги)
  blip.wav               — тихий тик диалога
  --- атмосфера квартир и интерактив ---
  tv_loop.wav            — бортмотание телевизора в комнате (петля 6 с)
  door_tv.wav            — то же, приглушённо через дверь (петля 6 с)
  radio_loop.wav         — лоу-фай радио в комнате (петля 8 с)
  door_radio.wav         — радио за дверью, приглушённо (петля 8 с)
  door_steps.wav         — muffled шаги за дверью (петля 6.6 с)
  door_cry.wav           — детский плач за дверью (петля 6.8 с)
  click.wav              — щелчок выключателя / кнопки
  mail_clank.wav         — лязг открываемого почтового ящика
  lift_ding.wav          — звонок прибытия лифта
  lift_doors.wav         — раздвижение/закрытие створок лифта
  lift_move.wav          — гул движения кабины лифта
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


# ================================================================== атмосфера квартир / интерактив
def lowpass_cyclic(sig, fc, power=3.0):
    n = len(sig)
    F = np.fft.rfft(sig)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    H = 1.0 / (1.0 + (f / max(fc, 1.0)) ** (2.0 * power))
    return np.fft.irfft(F * H, n=n)


def bandpass_cyclic(sig, f_lo, f_hi, power=4.0):
    n = len(sig)
    F = np.fft.rfft(sig)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    fc = 0.5 * (f_lo + f_hi)
    bw = 0.5 * (f_hi - f_lo) + 1e-9
    H = np.exp(-((f - fc) / bw) ** power)
    return np.fft.irfft(F * H, n=n)


def edge_fade(sig, fade=0.05):
    n = len(sig)
    k = max(1, min(n // 2, int(fade * SR)))
    w = np.ones(n)
    ramp = np.linspace(0.0, 1.0, k) ** 1.4
    w[:k] = ramp
    w[-k:] = ramp[::-1]
    return sig * w


def mock_voice(n, seed, base, formants=((480.0, 240.0), (1250.0, 340.0)), rate=1.0):
    """Макет «речи» для приглушённого телевизора: слоги-огибающая + интонированный тон + форманты."""
    rng = np.random.default_rng(seed)
    t = np.arange(n) / SR
    env = np.zeros(n)
    pos = 0
    while pos < n:
        if rng.random() < 0.22:
            pos += int(rng.uniform(0.10, 0.34) * SR / rate)
            continue
        L = int(rng.uniform(0.09, 0.26) * SR / rate)
        end = min(n, pos + L)
        tt = np.arange(end - pos) / SR
        e = np.sin(np.pi * tt / (L / SR)) ** 0.6
        env[pos:end] = np.maximum(env[pos:end], e * rng.uniform(0.45, 1.0))
        pos = end
    f0 = base * (1.0 + 0.22 * np.sin(2 * np.pi * rng.uniform(0.35, 0.85) * t + rng.uniform(0, 6.28))
                 + 0.10 * np.sin(2 * np.pi * 2.9 * t + rng.uniform(0, 6.28)))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    src = np.sign(np.sin(ph)) * 0.35 + np.sin(ph) * 0.45 + 0.25 * np.sin(2 * ph + 0.4)
    F = np.fft.rfft(src)
    f = np.fft.rfftfreq(n, 1.0 / SR)
    out = np.zeros(n)
    for fc, bw in formants:
        out += np.fft.irfft(F * np.exp(-((f - fc) / bw) ** 2), n=n)
    cons = band_noise(n, seed + 7, 900, 3200) * 0.22 * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t + seed))
    return (out + cons) * env


def make_tv(name, dur, seed, lp=None, hiss=0.10, voices=4):
    n = int(dur * SR)
    sig = np.zeros(n)
    bases = [118.0, 164.0, 232.0, 300.0, 148.0, 205.0][:voices]
    for k, base in enumerate(bases):
        v = mock_voice(n, seed + 11 * k, base, rate=1.0 + 0.12 * (k % 3))
        v /= np.max(np.abs(v)) + 1e-9
        amp = 0.55 if k == 0 else (0.40 if k == 1 else 0.28)
        sig += amp * v
    sig = sig + np.tanh(sig * 1.8) * 0.22
    tt = np.arange(n) / SR
    hiss_sig = band_noise(n, seed + 99, 900, 5200) * hiss * (0.75 + 0.25 * np.sin(2 * np.pi * 0.5 * tt + 1.0))
    sig = sig * 0.85 + hiss_sig
    if lp:
        sig = lowpass_cyclic(sig, lp, power=3.0)
    else:
        sig = bandpass_cyclic(sig, 220.0, 4200.0)
    sig = edge_fade(sig, 0.06)
    save_wav(name, sig, 0.5)


def make_radio(name, dur, seed, lp=None, hiss=0.035):
    n = int(dur * SR)
    t = np.arange(n) / SR
    beat = 0.5
    chords = [
        ([220.0, 261.63, 329.63, 440.0], [110.0, 164.81]),
        ([174.61, 220.0, 261.63, 349.23], [87.31, 130.81]),
        ([261.63, 329.63, 392.0, 523.25], [130.81, 196.0]),
        ([196.0, 246.94, 293.66, 392.0], [98.0, 146.83]),
    ]
    sig = np.zeros(n)
    for b in range(4):
        for hz in chords[b][1]:
            i0 = int(b * 2.0 * SR)
            L = int(2.0 * SR)
            tt = np.arange(L) / SR
            env = np.minimum(tt / 0.03, 1.0) * np.exp(-tt / 1.3)
            seg = 0.24 * np.sin(2 * np.pi * hz * tt + 0.1) * env
            end = min(n, i0 + L)
            sig[i0:end] += seg[:end - i0]
    notes = [0, 1, 2, 1, 3, 2, 1, 0, 0, 2, 1, 3, 2, 1, 2, 0]
    for i in range(16):
        b = i // 4
        f = chords[b][0][notes[i] % 4]
        if i in (7, 15):
            f *= 0.5
        i0 = int(i * beat * SR)
        end = min(n, i0 + int(0.48 * SR))
        L2 = end - i0
        tt = np.arange(L2) / SR
        vib = 1.0 + 0.004 * np.sin(2 * np.pi * 5.2 * tt + i)
        ph = 2 * np.pi * f * np.cumsum(vib) / SR
        tone = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
        env = np.minimum(tt / 0.015, 1.0) * np.exp(-tt / 0.36)
        sig[i0:end] += 0.30 * tone * env
    # «плавание» настройки и хорус
    sig = sig * (0.9 + 0.10 * np.sin(2 * np.pi * 0.5 * t)) + 0.35 * np.roll(sig, 23)
    sig += band_noise(n, seed + 5, 1600, 5200) * hiss
    if lp:
        sig = lowpass_cyclic(sig, lp, power=3.0)
    else:
        sig = bandpass_cyclic(sig, 180.0, 3000.0)
    sig = np.tanh(sig * 1.3) * 0.8
    sig = edge_fade(sig, 0.08)
    save_wav(name, sig, 0.5)


def make_door_steps(name="door_steps.wav", seed=6400):
    n = int(6.6 * SR)
    sig = np.zeros(n)
    rng = np.random.default_rng(seed)
    pat = [(0.30, 0.95, 60), (0.83, 0.80, 56), (1.36, 0.68, 62), (1.90, 0.55, 58),
           (3.50, 0.55, 57), (4.08, 0.72, 61), (4.66, 0.88, 55), (5.25, 0.98, 59)]
    for (st, amp, f0) in pat:
        i0 = int(st * SR)
        L = int(0.26 * SR)
        tt = np.arange(L) / SR
        f = f0 * (1.0 + 0.25 * np.exp(-tt / 0.02))
        thump = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.055)
        body = band_noise(L, seed + int(st * 100), 40, 260) * np.exp(-tt / 0.05) * 0.9
        step = (thump + body) * (1.0 - np.exp(-tt / 0.004))
        sig[i0:i0 + L] += step * amp * rng.uniform(0.85, 1.0)
    sig = lowpass_cyclic(sig, 320.0, power=3.0)
    sig = edge_fade(sig, 0.08)
    save_wav(name, sig, 0.5)


def make_door_cry(name="door_cry.wav", seed=6500):
    n = int(6.8 * SR)
    sig = np.zeros(n)
    rng = random.Random(seed)
    tc = 0.35
    while tc < 6.1:
        L = rng.uniform(0.30, 0.52)
        i0 = int(tc * SR)
        Ln = min(n - i0, int(L * SR))
        tt = np.arange(Ln) / SR
        f0 = rng.uniform(370, 480) * (1.05 - 0.35 * tt / max(L, 1e-6)) * (1.0 + 0.05 * np.sin(2 * np.pi * 11.0 * tt + rng.uniform(0, 6)))
        ph = 2 * np.pi * np.cumsum(f0) / SR
        tone = np.sign(np.sin(ph)) * 0.36 + np.sin(ph) * 0.42 + 0.3 * np.sin(2 * ph + 0.6)
        F = np.fft.rfft(tone)
        f = np.fft.rfftfreq(Ln, 1.0 / SR)
        H = np.exp(-((f - 900.0) / 380.0) ** 2) + 0.5 * np.exp(-((f - 1750.0) / 500.0) ** 2)
        seg = np.fft.irfft(F * H, n=Ln)
        env = np.minimum(tt / 0.04, 1.0) * np.clip((L - tt) / 0.14, 0, 1) ** 1.1
        sig[i0:i0 + Ln] += seg * env * rng.uniform(0.55, 1.0)
        # всхлип-вдох
        L2 = int(rng.uniform(0.12, 0.20) * SR)
        j0 = i0 + Ln + int(0.02 * SR)
        if j0 + L2 < n:
            tt2 = np.arange(L2) / SR
            sig[j0:j0 + L2] += band_noise(L2, seed + int(tc * 100), 650, 2100) * np.sin(np.pi * tt2 / (L2 / SR)) ** 1.2 * 0.34
        tc += L + rng.uniform(0.32, 0.72)
    sig = lowpass_cyclic(sig, 780.0, power=3.0)
    sig = edge_fade(sig, 0.10)
    save_wav(name, sig, 0.45)


def make_click():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    sig = band_noise(n, 6601, 1800, 5200) * np.exp(-t / 0.0035) * 0.8
    sig += np.sin(2 * np.pi * 190.0 * t) * np.exp(-t / 0.018) * 0.6
    save_wav("click.wav", sig, 0.6)


def make_mail_clank():
    n = int(0.34 * SR)
    t = np.arange(n) / SR
    sig = np.zeros(n)
    for f, a, d in ((1180.0, 0.5, 0.045), (1730.0, 0.35, 0.035), (2620.0, 0.22, 0.025)):
        sig += a * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    sig += band_noise(n, 6701, 1200, 5200) * np.exp(-t / 0.012) * 0.7
    sig += band_noise(n, 6702, 300, 1200) * np.exp(-t / 0.060) * 0.5
    save_wav("mail_clank.wav", sig, 0.55)


def make_lift_sounds():
    # звонок прибытия: два удара колокольчика
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    ding = np.zeros(n)
    for off, g in ((0.0, 1.0), (0.34, 0.75)):
        i0 = int(off * SR)
        tt = t[:n - i0]
        seg = (np.sin(2 * np.pi * 1180.0 * tt) + 0.45 * np.sin(2 * np.pi * 2360.0 * tt) + 0.22 * np.sin(2 * np.pi * 3540.0 * tt)) * np.exp(-tt / 0.22)
        seg *= (1.0 - np.exp(-tt / 0.004))
        ding[i0:] += g * seg
    save_wav("lift_ding.wav", ding, 0.5)
    # створки: короткий металлический шорох + стук в конце
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    slide = band_noise(n, 6801, 140, 900) * np.sin(np.pi * t / 0.5) ** 0.8 * 0.9
    slide += band_noise(n, 6802, 1200, 3600) * np.sin(np.pi * t / 0.5) ** 1.5 * 0.35
    i0 = int(0.44 * SR)
    tt = t[:n - i0]
    slide[i0:] += np.sin(2 * np.pi * 150.0 * tt) * np.exp(-tt / 0.03) * 0.8
    save_wav("lift_doors.wav", slide, 0.5)
    # движение кабины: низкий гул + гудение тросов
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    hum = 0.6 * np.sin(2 * np.pi * 50.0 * t) + 0.3 * np.sin(2 * np.pi * 100.0 * t + 0.4) + 0.18 * np.sin(2 * np.pi * 150.0 * t + 1.1)
    rumble = band_noise(n, 6803, 25, 140) * (0.6 + 0.3 * np.sin(2 * np.pi * 0.8 * t))
    whine = np.sin(2 * np.pi * (430.0 + 60.0 * np.sin(2 * np.pi * 0.5 * t)) * t) * 0.06
    env = np.minimum(t / 0.25, 1.0) * np.minimum((2.2 - t) / 0.35, 1.0)
    save_wav("lift_move.wav", (hum * 0.35 + rumble * 0.8 + whine) * env, 0.45)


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
    make_tv("tv_loop.wav", 6.0, 6100, None, 0.10, 4)
    make_tv("door_tv.wav", 6.0, 6200, 520.0, 0.05, 3)
    make_radio("radio_loop.wav", 8.0, 6300, None, 0.035)
    make_radio("door_radio.wav", 8.0, 6400, 430.0, 0.02)
    make_door_steps()
    make_door_cry()
    make_click()
    make_mail_clank()
    make_lift_sounds()
    print("ALL AUDIO DONE ->", OUT)
