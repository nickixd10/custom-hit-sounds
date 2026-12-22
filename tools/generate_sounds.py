#!/usr/bin/env python3
"""
Generates the built-in sounds of Custom Hit Sounds.

Every sound is synthesised from scratch (sine waves, filtered noise, FM, plucked strings), so they
are 100% original and released under CC0 - anyone may use them anywhere.

Needs: python3, numpy, ffmpeg (with libvorbis).
Usage:  python3 tools/generate_sounds.py [name ...]   (no names: only the sounds that have no file yet)
Writes: src/main/resources/assets/customhitsounds/sounds/*.ogg, sounds.json (the entries of hit,
        hit1-3 and classic_hit* are kept as they are) and library.txt (names, groups and the wave
        pictures of the sound list).
"""
import json
import math
import os
import subprocess
import tempfile
import wave
import sys
import zlib

import numpy as np

SR = 44100
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "src", "main", "resources", "assets", "customhitsounds")
rng = np.random.default_rng(1234)  # fixed seed: same output every run


# ---------------------------------------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def env(dur, attack=0.002, decay=0.2):
    t = t_axis(dur)
    a = np.clip(t / max(attack, 1e-5), 0, 1)
    return a * np.exp(-t / decay)


def sweep(f0, f1, dur, curve="exp"):
    """Sine whose frequency glides from f0 to f1."""
    t = t_axis(dur)
    if curve == "exp":
        f = f0 * (f1 / f0) ** (t / dur)
    else:
        f = f0 + (f1 - f0) * (t / dur)
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase)


def tone(freq, dur, phase=0.0):
    return np.sin(2 * np.pi * freq * t_axis(dur) + phase)


def noise(dur):
    return rng.uniform(-1, 1, int(SR * dur))


def biquad(x, kind, freq, q=0.707):
    """RBJ cookbook biquad (lowpass / highpass / bandpass)."""
    w0 = 2 * math.pi * freq / SR
    alpha = math.sin(w0) / (2 * q)
    cs = math.cos(w0)
    if kind == "lp":
        b = [(1 - cs) / 2, 1 - cs, (1 - cs) / 2]
    elif kind == "hp":
        b = [(1 + cs) / 2, -(1 + cs), (1 + cs) / 2]
    else:  # band pass, constant peak gain
        b = [alpha, 0.0, -alpha]
    a = [1 + alpha, -2 * cs, 1 - alpha]
    b = [v / a[0] for v in b]
    a = [v / a[0] for v in a]
    y = np.zeros_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b[0] * xi + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        x2, x1, y2, y1 = x1, xi, y1, yi
        y[i] = yi
    return y


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[: len(p)] += p
    return out


def delay(x, seconds):
    return np.concatenate([np.zeros(int(SR * seconds)), x])


def partials(freqs, amps, dur, decays):
    return mix(*[a * tone(f, dur, rng.uniform(0, 6.28)) * env(dur, 0.001, d) for f, a, d in zip(freqs, amps, decays)])


def square(freq_curve):
    phase = 2 * np.pi * np.cumsum(freq_curve) / SR
    return np.sign(np.sin(phase))


def finish(x, target_rms_db=-14.0, peak=0.89):
    """Even out loudness between sounds: scale to a target RMS, then soft-limit the peaks."""
    x = np.asarray(x, dtype=np.float64)
    fade = min(len(x), int(SR * 0.01))
    x[-fade:] *= np.linspace(1, 0, fade)
    x = x - np.mean(x)
    if np.max(np.abs(x)) == 0:
        return x
    x = x / np.max(np.abs(x))
    rms = np.sqrt(np.mean(x ** 2))
    x = x * (10 ** (target_rms_db / 20) / rms)
    if np.max(np.abs(x)) > peak:
        x = peak * np.tanh(x / peak)
    return x


# ---------------------------------------------------------------------------------------------- sounds
def ding():
    d = 0.45
    return partials([1760, 1760 * 2.0, 1760 * 2.76, 1760 * 5.4], [1, 0.25, 0.18, 0.06], d, [0.16, 0.08, 0.05, 0.02])


def double_ding():
    return mix(0.8 * ding(), delay(partials([2093, 4186, 2093 * 2.76], [1, 0.25, 0.15], 0.4, [0.14, 0.07, 0.04]), 0.075))


def bell():
    d = 1.0
    t = t_axis(d)
    index = 4.0 * np.exp(-t / 0.25)
    mod = np.sin(2 * np.pi * 880 * 3.5 * t)
    car = np.sin(2 * np.pi * 880 * t + index * mod)
    return car * env(d, 0.001, 0.35)


def click():
    n = biquad(noise(0.012), "hp", 3000) * env(0.012, 0.0005, 0.003)
    return mix(n, 0.6 * tone(4200, 0.015) * env(0.015, 0.0005, 0.004))


def tick():
    return mix(tone(2600, 0.04) * env(0.04, 0.0005, 0.008), 0.3 * biquad(noise(0.01), "hp", 5000) * env(0.01, 0.0002, 0.002))


def pop():
    d = 0.09
    return sweep(950, 230, d) * env(d, 0.001, 0.03)


def bubble():
    d = 0.11
    return mix(sweep(280, 1300, d) * env(d, 0.004, 0.05), 0.4 * delay(sweep(500, 1700, 0.06) * env(0.06, 0.002, 0.02), 0.05))


def punch():
    d = 0.22
    body = sweep(140, 48, d) * env(d, 0.001, 0.07)
    smack = biquad(noise(0.05), "lp", 1800) * env(0.05, 0.0005, 0.012)
    return np.tanh(2.2 * mix(body, 0.8 * smack))


def thwack():
    d = 0.16
    crack = biquad(noise(d), "bp", 1500, 1.2) * env(d, 0.0005, 0.03)
    body = sweep(190, 90, 0.12) * env(0.12, 0.001, 0.04)
    return np.tanh(1.8 * mix(2.2 * crack, body))


def slap():
    hit = biquad(noise(0.08), "hp", 1200) * env(0.08, 0.0003, 0.012)
    return mix(hit, 0.35 * delay(hit, 0.011), 0.15 * delay(hit, 0.023))


def snare():
    d = 0.25
    rattle = biquad(noise(d), "bp", 3200, 0.8) * env(d, 0.0008, 0.06)
    shell = sweep(260, 180, 0.1) * env(0.1, 0.0008, 0.03)
    return mix(1.6 * rattle, shell)


def smash():
    d = 0.9
    boom = sweep(75, 32, d) * env(d, 0.002, 0.25)
    crunch = biquad(noise(0.35), "lp", 900) * env(0.35, 0.001, 0.08)
    metal = partials([523, 1187, 1789, 2633], [0.5, 0.35, 0.25, 0.15], 0.6, [0.18, 0.12, 0.08, 0.05])
    return np.tanh(2.5 * mix(1.3 * boom, crunch, 0.5 * metal))


def clank():
    d = 0.7
    f = 610
    ring = partials([f, f * 2.32, f * 3.86, f * 5.1, f * 6.7], [1, 0.7, 0.5, 0.35, 0.2], d, [0.25, 0.18, 0.12, 0.08, 0.05])
    strike = biquad(noise(0.02), "hp", 2000) * env(0.02, 0.0003, 0.004)
    return mix(ring, 0.8 * strike)


def glass():
    d = 0.45
    return mix(
        partials([2390, 3910, 5660, 7310], [1, 0.6, 0.4, 0.25], d, [0.14, 0.1, 0.07, 0.05]),
        0.3 * biquad(noise(0.01), "hp", 6000) * env(0.01, 0.0002, 0.002),
    )


def coin():
    def note(f, d):
        t = t_axis(d)
        return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * env(d, 0.001, 0.12)

    return mix(0.8 * note(1046.5, 0.07), delay(note(1568.0, 0.35), 0.06))


def laser():
    d = 0.18
    f = 2200 * (180 / 2200) ** (t_axis(d) / d)
    return (0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * square(f)) * env(d, 0.001, 0.07)


def retro():
    d = 0.12
    steps = np.repeat([440, 330, 247, 185, 139, 110], int(SR * d / 6) + 1)[: int(SR * d)]
    sq = square(steps) * env(d, 0.0005, 0.05)
    crush = np.sign(noise(0.04)) * env(0.04, 0.0005, 0.01)
    return mix(0.6 * sq, 0.4 * crush)


def bass():
    d = 0.35
    return np.tanh(1.5 * sweep(160, 42, d) * env(d, 0.001, 0.12))


def oof():
    """Formant synthesis of a short 'oof' grunt (made from scratch, no samples)."""
    d = 0.34
    t = t_axis(d)
    f0 = 200 * (115 / 200) ** (t / d)
    phase = np.cumsum(f0) / SR
    pulses = ((phase % 1.0) < (np.roll(phase, 1) % 1.0)).astype(float)  # one impulse per glottal cycle
    pulses[0] = 1.0
    voiced = mix(
        1.0 * biquad(pulses, "bp", 360, 6),
        0.55 * biquad(pulses, "bp", 820, 7),
        0.12 * biquad(pulses, "bp", 2400, 9),
    )
    amp = np.clip(t / 0.015, 0, 1) * np.clip((d - t) / 0.12, 0, 1)
    voiced = voiced * amp
    fric = biquad(noise(0.09), "hp", 1800) * env(0.09, 0.01, 0.03)
    return mix(voiced / (np.max(np.abs(voiced)) + 1e-9), 0.2 * delay(fric, d - 0.05))


def bonk():
    d = 0.22
    wood = mix(sweep(640, 480, d) * env(d, 0.0008, 0.05), 0.4 * tone(1530, d) * env(d, 0.0008, 0.02))
    knock = biquad(noise(0.01), "bp", 2500, 1.5) * env(0.01, 0.0002, 0.003)
    return mix(wood, 0.8 * knock)


def thud():
    d = 0.3
    low = sweep(95, 45, d) * env(d, 0.002, 0.09)
    dust = biquad(noise(0.1), "lp", 600) * env(0.1, 0.001, 0.025)
    return np.tanh(1.6 * mix(low, 0.7 * dust))


def splat():
    d = 0.3
    t = t_axis(d)
    wet = biquad(noise(d), "lp", 1400) * env(d, 0.002, 0.07) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t))
    squelch = sweep(420, 140, 0.15) * env(0.15, 0.002, 0.04)
    return mix(1.4 * wet, 0.5 * squelch)


def boing():
    d = 0.6
    t = t_axis(d)
    f = 230 + 110 * np.sin(2 * np.pi * 13 * t) * np.exp(-t / 0.25) + 60 * (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.002, 0.2)


def crunch():
    d = 0.2
    out = np.zeros(int(SR * d))
    for _ in range(18):
        start = int(rng.uniform(0, 0.13) * SR)
        g = biquad(noise(0.02), "bp", rng.uniform(900, 3500), 1.3) * env(0.02, 0.0003, 0.004)
        out[start:start + len(g)] += g * rng.uniform(0.4, 1.0)
    return out * env(d, 0.001, 0.08)


def soft_land():
    d = 0.2
    return mix(biquad(noise(d), "lp", 450) * env(d, 0.003, 0.04), 0.6 * sweep(110, 60, 0.15) * env(0.15, 0.002, 0.04))


# ---------------------------------------------------------------------------------------------- 2.0 helpers
def modes(f0, ratios, amps, decays, dur=None):
    """A struck object: each partial rings and dies on its own."""
    d = dur or min(1.6, max(decays) * 6)
    return partials([f0 * r for r in ratios], amps, d, decays)


def burst(dur, decay, kind="bp", freq=2000, q=1.0, attack=0.0004):
    """Filtered noise with a fast start."""
    return biquad(noise(dur), kind, freq, q) * env(dur, attack, decay)


def svf(x, cutoff, q=1.0, out="bp"):
    """State variable filter whose cutoff moves (array of Hz)."""
    y = np.zeros_like(x)
    low = band = 0.0
    damp = 1.0 / q
    f = 2 * np.sin(np.pi * np.clip(cutoff, 20, SR / 6.5) / SR)
    for i in range(len(x)):
        low += f[i] * band
        high = x[i] - low - damp * band
        band += f[i] * high
        y[i] = band if out == "bp" else low if out == "lp" else high
    return y


def glide(f0, f1, dur, power=1.0):
    t = t_axis(dur) / dur
    return f0 * (f1 / f0) ** (t ** power)


def osc(freq, shape="sine"):
    ph = np.cumsum(freq) / SR
    if shape == "sine":
        return np.sin(2 * np.pi * ph)
    if shape == "saw":
        return 2 * (ph % 1.0) - 1
    if shape == "tri":
        return 4 * np.abs(ph % 1.0 - 0.5) - 1
    if shape == "pulse":
        return np.where(ph % 1.0 < 0.25, 1.0, -0.34)
    return np.sign(np.sin(2 * np.pi * ph))


def hold(dur, attack, release):
    """Flat envelope with a soft start and end."""
    t = t_axis(dur)
    return np.clip(t / attack, 0, 1) * np.clip((dur - t) / release, 0, 1)


def pluck(freq, dur, bright=0.5, damping=0.996):
    """Karplus-Strong plucked string."""
    n = int(SR / freq)
    line = biquad(rng.uniform(-1, 1, n), "lp", 1500 + 9000 * bright)
    out = np.zeros(int(SR * dur))
    prev = 0.0
    for i in range(len(out)):
        v = line[i % n]
        out[i] = v
        line[i % n] = damping * (0.5 * v + 0.5 * prev)
        prev = v
    out = biquad(biquad(out, "hp", 0.6 * freq), "hp", 0.6 * freq) * np.exp(-t_axis(dur) / (0.35 * dur)) * hold(dur, 0.0004, 0.08)
    return out / (np.max(np.abs(out)) + 1e-9)


def room(x, seconds=0.35, wet=0.25, dark=4000):
    """A short artificial echo tail."""
    tail = biquad(noise(seconds), "lp", dark) * np.exp(-t_axis(seconds) / (seconds / 5))
    n = len(x) + len(tail)
    w = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tail, n), n)
    return mix(x / (np.max(np.abs(x)) + 1e-9), wet * w / (np.max(np.abs(w)) + 1e-9))


def drive(x, amount):
    return np.tanh(amount * x / (np.max(np.abs(x)) + 1e-9))


def crush(x, step, levels=8):
    """Lower sample rate and bit depth, like an old console."""
    idx = (np.arange(len(x)) // step) * step
    return np.round(x[idx] * levels) / levels


def voice(f0, formants, dur, breath=0.0):
    """Glottal pulses through formant filters. formants: (Hz, q, level)."""
    ph = np.cumsum(f0) / SR
    pulses = np.zeros(len(f0))
    pulses[1:][np.floor(ph[1:]) > np.floor(ph[:-1])] = 1.0
    src = pulses + breath * noise(dur)[: len(f0)]
    out = mix(*[lvl * biquad(src, "bp", f, q) for f, q, lvl in formants])
    return out / (np.max(np.abs(out)) + 1e-9)


def debris(dur, count, lo, hi, spread=1.0, size=0.018, q=1.4):
    """Many small broken pieces; more of them at the start."""
    out = np.zeros(int(SR * (dur + 0.05)))
    for _ in range(count):
        at = dur * rng.uniform(0, 1) ** (1 + spread)
        g = burst(size, size / 5, "bp", rng.uniform(lo, hi), q) * rng.uniform(0.25, 1.0) * (1 - 0.7 * at / dur)
        i = int(at * SR)
        out[i:i + len(g)] += g
    return out


# ---------------------------------------------------------------------------------------------- 2.0: clicks
def soft_click():
    return mix(0.9 * tone(1500, 0.03) * env(0.03, 0.001, 0.005), 0.5 * burst(0.012, 0.003, "lp", 3500))


def mouse_click():
    down = mix(burst(0.01, 0.0018, "bp", 4200, 1.5), 0.4 * tone(2100, 0.012) * env(0.012, 0.0003, 0.003))
    up = mix(burst(0.01, 0.0015, "bp", 5600, 1.5), 0.3 * tone(2900, 0.01) * env(0.01, 0.0003, 0.002))
    return mix(down, delay(0.6 * up, 0.055))


def keyboard():
    return mix(1.2 * burst(0.03, 0.006, "bp", 2100, 0.9), 0.9 * sweep(330, 250, 0.05) * env(0.05, 0.0008, 0.013),
               delay(0.25 * burst(0.01, 0.002, "hp", 4500), 0.018))


def snap():
    return room(mix(burst(0.05, 0.007, "bp", 2300, 3), 0.6 * burst(0.02, 0.004, "bp", 1250, 2)), 0.22, 0.3, 6000)


def wood_block():
    return mix(modes(1040, [1, 2.57, 4.1], [1, 0.45, 0.2], [0.035, 0.015, 0.008]), 0.4 * burst(0.008, 0.002, "bp", 2800))


def clave():
    return modes(2480, [1, 2.8], [1, 0.12], [0.045, 0.01])


def pebble():
    a = modes(3100, [1, 1.73, 2.6], [1, 0.6, 0.4], [0.010, 0.007, 0.004], 0.07)
    b = modes(2650, [1, 1.81, 2.4], [1, 0.5, 0.4], [0.010, 0.007, 0.004], 0.07)
    return mix(a, delay(0.75 * b, 0.048))


def cork():
    return mix(osc(glide(380, 1150, 0.05, 0.6)) * env(0.05, 0.001, 0.018), 0.35 * burst(0.03, 0.006, "hp", 2500))


def ratchet():
    out = []
    for i in range(5):
        out.append(delay((1 - 0.12 * i) * mix(burst(0.012, 0.002, "bp", 3300 + 180 * i, 2), 0.3 * tone(1500, 0.012) * env(0.012, 0.0003, 0.002)), 0.021 * i))
    return mix(*out)


def camera():
    return mix(burst(0.02, 0.004, "bp", 3600, 1), delay(0.7 * burst(0.05, 0.018, "bp", 1700, 0.8), 0.02), delay(0.9 * burst(0.02, 0.003, "bp", 4300, 1), 0.085))


# ---------------------------------------------------------------------------------------------- 2.0: dings
def chime():
    return modes(1318.5, [1, 2.76, 5.4, 8.9], [1, 0.45, 0.2, 0.06], [0.32, 0.16, 0.07, 0.03], 1.1)


def triangle():
    return mix(modes(3150, [1, 1.71, 2.33, 3.02, 3.6], [1, 0.8, 0.55, 0.35, 0.2], [0.28, 0.3, 0.2, 0.14, 0.1], 1.1), 0.3 * burst(0.006, 0.001, "hp", 6000))


def marimba():
    return mix(modes(523.25, [1, 3.93, 9.2], [1, 0.28, 0.07], [0.13, 0.04, 0.012], 0.55), 0.18 * burst(0.012, 0.003, "lp", 1600))


def kalimba():
    return mix(0.7 * pluck(784, 0.7, 0.2, 0.994), 0.6 * modes(784, [1, 5.8], [1, 0.12], [0.2, 0.025], 0.7), 0.2 * burst(0.01, 0.002, "bp", 3200))


def music_box():
    def note(f):
        return modes(f, [1, 2.0, 3.01, 6.2], [1, 0.3, 0.2, 0.1], [0.22, 0.12, 0.07, 0.02], 0.7)

    return room(mix(0.8 * note(1318.5), delay(note(1975.5), 0.075)), 0.4, 0.15, 7000)


def crystal():
    d = 0.8
    t = t_axis(d)
    m = np.sin(2 * np.pi * 2637 * 1.414 * t) * 1.6 * np.exp(-t / 0.08)
    return mix(np.sin(2 * np.pi * 2637 * t + m) * env(d, 0.0006, 0.17), 0.3 * tone(3951, d) * env(d, 0.0006, 0.1))


def ping():
    return mix(tone(2960, 0.4) * env(0.4, 0.0006, 0.075), 0.15 * tone(5920, 0.1) * env(0.1, 0.0004, 0.02))


def doorbell():
    def note(f, d):
        return mix(tone(f, d) * env(d, 0.002, 0.24), 0.35 * tone(f * 2, d) * env(d, 0.001, 0.12), 0.2 * tone(f * 3.01, d) * env(d, 0.001, 0.05))

    return mix(note(1046.5, 0.5), delay(0.9 * note(830.6, 0.75), 0.16))


def arpeggio():
    return mix(*[delay((0.75 + 0.08 * i) * modes(f, [1, 2, 3], [1, 0.25, 0.1], [0.14, 0.07, 0.03], 0.5), 0.05 * i) for i, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0])])


def sparkle():
    out = []
    for i in range(9):
        f = rng.choice([2093, 2349, 2637, 3136, 3520, 4186, 4699]) * rng.uniform(0.998, 1.002)
        out.append(delay(rng.uniform(0.4, 0.9) * (1 - 0.06 * i) * tone(f, 0.25) * env(0.25, 0.0008, 0.05), 0.032 * i))
    return room(mix(*out), 0.35, 0.2, 9000)


def harp():
    return mix(*[delay(0.8 * pluck(f, 0.6, 0.35, 0.995), 0.038 * i) for i, f in enumerate([523.25, 659.25, 784, 1046.5, 1318.5])])


def wind_chime():
    out = [delay(rng.uniform(0.5, 1) * modes(f, [1, 2.76, 5.4], [1, 0.3, 0.1], [0.25, 0.12, 0.04], 0.8), at)
           for f, at in ((1760, 0.0), (2217, 0.07), (1480, 0.13), (2637, 0.2))]
    return mix(*out)


def desk_bell():
    return mix(modes(2217, [1, 2.0, 2.99, 4.16, 5.43], [1, 0.2, 0.5, 0.25, 0.15], [0.5, 0.3, 0.2, 0.1, 0.05], 1.2), 0.35 * burst(0.008, 0.0015, "bp", 4500))


def cowbell():
    d = 0.35
    a = osc(np.full(int(SR * d), 587.0), "square") + osc(np.full(int(SR * d), 845.0), "square")
    return biquad(a, "bp", 1300, 1.3) * env(d, 0.0008, 0.07)


def sonar_ping():
    p = tone(1150, 0.35) * env(0.35, 0.003, 0.1)
    return mix(p, delay(0.35 * p, 0.19), delay(0.13 * p, 0.38))


def two_tone():
    return mix(0.85 * modes(1396.9, [1, 2], [1, 0.2], [0.06, 0.03], 0.2), delay(modes(1864.7, [1, 2], [1, 0.2], [0.11, 0.05], 0.4), 0.06))


# ---------------------------------------------------------------------------------------------- 2.0: punches
def jab():
    return drive(mix(sweep(210, 85, 0.09) * env(0.09, 0.0008, 0.026), 0.9 * burst(0.03, 0.007, "bp", 1300, 0.7)), 2.0)


def uppercut():
    w = svf(noise(0.055), glide(500, 2600, 0.055), 1.6) * np.linspace(0, 1, int(SR * 0.055)) ** 1.5
    hit = drive(mix(sweep(230, 60, 0.2) * env(0.2, 0.0008, 0.06), 1.1 * burst(0.05, 0.011, "lp", 2600)), 2.4)
    return mix(0.35 * w / (np.max(np.abs(w)) + 1e-9), delay(hit, 0.045))


def body_blow():
    return drive(mix(sweep(115, 52, 0.28) * env(0.28, 0.0015, 0.075), 0.7 * burst(0.09, 0.022, "lp", 520)), 1.7)


def karate_chop():
    w = svf(noise(0.05), glide(900, 4200, 0.05), 2.2) * np.linspace(0, 1, int(SR * 0.05)) ** 2
    hit = mix(burst(0.06, 0.010, "bp", 2100, 0.8), 0.6 * modes(430, [1, 2.4], [1, 0.4], [0.03, 0.012]))
    return mix(0.4 * w / (np.max(np.abs(w)) + 1e-9), delay(1.1 * hit / np.max(np.abs(hit)), 0.04))


def whip():
    w = svf(noise(0.06), glide(600, 5200, 0.06, 1.6), 2.5) * np.linspace(0, 1, int(SR * 0.06)) ** 3
    crack = burst(0.05, 0.006, "hp", 1800)
    return room(mix(0.4 * w / (np.max(np.abs(w)) + 1e-9), delay(crack / np.max(np.abs(crack)), 0.055)), 0.25, 0.22, 5000)


def kick_drum():
    return drive(mix(osc(46 + 170 * np.exp(-t_axis(0.3) / 0.022)) * env(0.3, 0.0006, 0.1), 0.35 * burst(0.008, 0.0015, "hp", 2500)), 1.5)


def clap():
    b = burst(0.03, 0.005, "bp", 1450, 1.1)
    tail = burst(0.16, 0.035, "bp", 1600, 0.9)
    return mix(0.8 * b, delay(0.7 * b, 0.010), delay(0.9 * b, 0.021), delay(tail, 0.030))


def knockout():
    hit = drive(mix(sweep(170, 42, 0.4) * env(0.4, 0.0008, 0.12), 1.2 * burst(0.09, 0.016, "lp", 2300), 0.5 * burst(0.03, 0.006, "bp", 3200)), 3.0)
    return room(hit, 0.6, 0.4, 1800)


def bone_crack():
    parts = [delay(a * mix(burst(0.02, 0.003, "bp", f, 2.2), 0.4 * modes(f / 3.1, [1, 2.3], [1, 0.4], [0.008, 0.005], 0.04)), at)
             for f, a, at in ((2100, 1.0, 0), (3200, 0.7, 0.013), (1700, 0.9, 0.03), (2700, 0.5, 0.052), (3600, 0.35, 0.071))]
    return mix(*parts, 0.35 * sweep(150, 80, 0.08) * env(0.08, 0.001, 0.025))


def axe_chop():
    wood = modes(236, [1, 2.2, 3.7, 5.3], [1, 0.7, 0.4, 0.2], [0.05, 0.03, 0.018, 0.01])
    return drive(mix(wood, 1.1 * burst(0.03, 0.006, "bp", 1900, 0.9), 0.35 * delay(debris(0.08, 7, 1500, 4200), 0.02)), 1.6)


def rimshot():
    return mix(modes(410, [1, 1.62, 2.9, 4.4], [1, 0.8, 0.6, 0.4], [0.03, 0.022, 0.016, 0.01]), 0.9 * burst(0.05, 0.009, "hp", 2200))


def wet_slap():
    s = mix(burst(0.05, 0.008, "bp", 1500, 0.8), 0.5 * burst(0.1, 0.028, "lp", 900))
    return mix(s, delay(0.4 * osc(glide(500, 260, 0.05)) * env(0.05, 0.002, 0.012), 0.008))


def pillow():
    return mix(burst(0.22, 0.05, "lp", 700, 0.6, 0.004), 0.7 * sweep(120, 70, 0.16) * env(0.16, 0.004, 0.045), 0.2 * burst(0.2, 0.06, "hp", 3000, 0.7, 0.01))


# ---------------------------------------------------------------------------------------------- 2.0: metal
def sword_clash():
    ring = modes(1720, [1, 1.49, 1.93, 2.71, 3.44, 4.2], [1, 0.9, 0.7, 0.6, 0.4, 0.25], [0.2, 0.26, 0.16, 0.12, 0.08, 0.05], 0.9)
    return mix(ring, 0.9 * burst(0.03, 0.006, "hp", 3000), delay(0.35 * burst(0.12, 0.03, "bp", 5200, 2.5), 0.01))


def shield_bash():
    return drive(mix(modes(178, [1, 2.31, 3.6, 5.2, 7.4], [1, 0.8, 0.6, 0.35, 0.2], [0.16, 0.13, 0.09, 0.06, 0.03], 0.7), 0.9 * burst(0.04, 0.009, "lp", 2400)), 1.8)


def frying_pan():
    return mix(modes(447, [1, 1.52, 2.36, 3.31, 4.9, 6.8], [0.8, 1, 0.8, 0.5, 0.35, 0.2], [0.24, 0.3, 0.2, 0.13, 0.07, 0.04], 1.0), 0.8 * burst(0.015, 0.003, "bp", 2600))


def anvil_ring():
    return mix(modes(1175, [1, 1.99, 2.94, 4.23, 5.87], [0.7, 1, 0.55, 0.45, 0.25], [0.35, 0.3, 0.17, 0.1, 0.05], 1.2), 0.9 * burst(0.012, 0.002, "hp", 2600))


def chain():
    out = []
    for i in range(8):
        f = rng.uniform(2300, 4700)
        out.append(delay(rng.uniform(0.4, 1) * modes(f, [1, 1.47, 2.2], [1, 0.6, 0.4], [0.02, 0.016, 0.01], 0.12), 0.027 * i + rng.uniform(0, 0.012)))
    return mix(*out)


def gong():
    d = 1.6
    t = t_axis(d)
    low = modes(98, [1, 1.48, 2.09, 2.76, 3.4, 4.3], [1, 0.8, 0.7, 0.5, 0.4, 0.3], [0.5, 0.45, 0.4, 0.3, 0.25, 0.2], d)
    wash = biquad(noise(d), "bp", 1500, 0.8) * np.clip(t / 0.09, 0, 1) * np.exp(-t / 0.28)
    return mix(low, 0.5 * wash, 0.4 * burst(0.03, 0.007, "lp", 900))


def tin_can():
    return mix(modes(760, [1, 1.41, 2.12, 2.9, 4.4], [1, 0.9, 0.7, 0.5, 0.3], [0.05, 0.04, 0.035, 0.025, 0.012], 0.3), 0.7 * burst(0.02, 0.004, "bp", 3300), delay(0.3 * modes(910, [1, 1.7], [1, 0.6], [0.03, 0.02], 0.15), 0.06))


def metal_pipe():
    return mix(modes(342, [1, 2.756, 5.404, 8.933], [1, 0.9, 0.6, 0.3], [0.42, 0.3, 0.16, 0.07], 1.4), 0.6 * burst(0.012, 0.0025, "bp", 3000), delay(0.4 * modes(342, [2.756, 5.404], [1, 0.6], [0.2, 0.1], 0.8), 0.13))


def blade_draw():
    d = 0.6
    t = t_axis(d)
    scrape = svf(noise(d), glide(3000, 6500, d, 0.5), 5) * np.clip(t / 0.02, 0, 1) * np.exp(-t / 0.11)
    ring = modes(3270, [1, 1.34, 1.87, 2.3], [0.8, 1, 0.6, 0.4], [0.2, 0.24, 0.16, 0.1], d) * np.clip(t / 0.03, 0, 1)
    return mix(scrape / np.max(np.abs(scrape)), 0.55 * ring)


def ricochet():
    d = 0.4
    t = t_axis(d)
    whine = osc(glide(3300, 1250, d, 0.8) * (1 + 0.012 * np.sin(2 * np.pi * 31 * t))) * np.clip(t / 0.01, 0, 1) * np.exp(-t / 0.12)
    return mix(0.9 * burst(0.02, 0.003, "hp", 2500), 0.7 * whine)


# ---------------------------------------------------------------------------------------------- 2.0: arcade
def blip():
    d = 0.06
    return osc(np.full(int(SR * d), 988.0), "square") * env(d, 0.0008, 0.022)


def jump():
    d = 0.17
    return osc(glide(290, 980, d, 0.8), "pulse") * env(d, 0.001, 0.09)


def power_up():
    f = np.concatenate([np.full(int(SR * 0.035), v) for v in (392, 494, 587, 784, 988, 1175)])
    d = (len(f) + 0.5) / SR
    return osc(f, "pulse") * hold(d, 0.001, 0.05)


def combo():
    return mix(*[delay((0.7 + 0.15 * i) * osc(np.full(int(SR * 0.07), f), "square") * env(0.07, 0.0008, 0.03), 0.055 * i) for i, f in enumerate((659.3, 880.0, 1318.5))])


def zap():
    d = 0.2
    t = t_axis(d)
    f = glide(2600, 180, d, 0.55) * (1 + 0.35 * np.sign(np.sin(2 * np.pi * 95 * t)))
    return mix(osc(f, "saw") * env(d, 0.0008, 0.065), 0.35 * burst(0.05, 0.012, "hp", 3000))


def pixel_boom():
    d = 0.4
    t = t_axis(d)
    n = rng.uniform(-1, 1, int(SR * d))
    step = (6 + 60 * t / d).astype(int)
    out = np.zeros(len(n))
    i = 0
    while i < len(n):
        out[i:i + step[i]] = n[i]
        i += step[i]
    return np.round(out * 4) / 4 * env(d, 0.0005, 0.11)


def damage():
    d = 0.22
    t = t_axis(d)
    f = glide(420, 95, d, 0.7) * (1 + 0.12 * np.sign(np.sin(2 * np.pi * 34 * t)))
    return crush(mix(0.8 * osc(f, "square"), 0.5 * noise(d)) * env(d, 0.0006, 0.08), 5, 6)


def level_up():
    seq = ((523.3, 0), (659.3, 0.07), (784, 0.14), (1046.5, 0.21))
    return mix(*[delay(osc(np.full(int(SR * dd), f), "pulse") * env(dd, 0.001, dd / 2.6), at) for (f, at), dd in zip(seq, (0.09, 0.09, 0.09, 0.42))])


def glitch():
    f = np.concatenate([np.full(int(SR * rng.uniform(0.006, 0.022)), rng.choice([180, 360, 740, 1480, 2200, 3100, 90])) for _ in range(12)])
    x = osc(f, "square")
    gate = np.repeat(rng.choice([1.0, 1.0, 0.3, 0.0], len(x) // 400 + 1), 400)[: len(x)]
    gate[:400] = 1.0
    return crush(x * gate, 4, 5) * hold((len(x) + 0.5) / SR, 0.0008, 0.03)


def menu_select():
    a = osc(np.full(int(SR * 0.045), 740.0), "tri") * hold(0.045, 0.001, 0.01)
    b = osc(np.full(int(SR * 0.12), 1108.7), "tri") * env(0.12, 0.001, 0.045)
    return mix(a, delay(b, 0.042))


def arcade_crit():
    d = 0.32
    chord = sum(osc(np.full(int(SR * d), f), "pulse") for f in (880, 1108.7, 1318.5)) / 3
    return mix(0.8 * chord * env(d, 0.0008, 0.09), 0.9 * crush(noise(0.08) * env(0.08, 0.0005, 0.018), 5, 5), 0.7 * osc(glide(300, 60, 0.12), "square") * env(0.12, 0.0006, 0.035))


def charge_shot():
    a = osc(glide(260, 1900, 0.09, 1.4), "saw") * np.linspace(0.15, 0.8, int(SR * 0.09))
    b = osc(glide(1700, 120, 0.24, 0.6), "square") * env(0.24, 0.0006, 0.075)
    return mix(0.55 * a, delay(b, 0.088))


# ---------------------------------------------------------------------------------------------- 2.0: funny
def quack():
    d = 0.2
    t = t_axis(d)
    v = voice(glide(265, 190, d) * (1 + 0.03 * np.sin(2 * np.pi * 40 * t)), [(1080, 5, 1), (1720, 7, 0.9), (3000, 6, 0.35)], d, 0.03)
    return v * np.clip(t / 0.012, 0, 1) * np.clip((d - t) / 0.06, 0, 1)


def squeaky_toy():
    d = 0.24
    t = t_axis(d)
    f = 1150 + 950 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7
    return mix(osc(f), 0.35 * osc(2 * f), 0.15 * osc(3 * f), 0.05 * noise(d)) * hold(d, 0.006, 0.05)


def toy_hammer():
    sq = 0.09
    f = glide(1500, 2500, sq, 0.6)
    return mix(osc(glide(700, 260, 0.05)) * env(0.05, 0.0008, 0.015), delay(0.7 * mix(osc(f), 0.3 * osc(2 * f)) * hold(sq, 0.004, 0.03), 0.03),
               delay(0.5 * osc(glide(2300, 1500, 0.07)) * hold(0.07, 0.004, 0.03), 0.13))


def raspberry():
    d = 0.36
    t = t_axis(d)
    f = 62 + 14 * np.sin(2 * np.pi * 5 * t) - 18 * t / d
    flap = np.clip(osc(f) + 0.35, 0, 1) ** 0.6
    return mix(biquad(noise(d), "bp", 520, 0.8) * 1.4, biquad(noise(d), "bp", 1500, 1) * 0.35) * flap * hold(d, 0.006, 0.08)


def slide_down():
    d = 0.42
    t = t_axis(d)
    f = glide(1900, 420, d, 1.15) * (1 + 0.012 * np.sin(2 * np.pi * 7 * t))
    return mix(osc(f), 0.12 * osc(2 * f), 0.03 * noise(d)) * hold(d, 0.008, 0.05)


def slide_up():
    d = 0.32
    f = glide(430, 2100, d, 0.85)
    return mix(osc(f), 0.12 * osc(2 * f), 0.03 * noise(d)) * hold(d, 0.008, 0.05)


def plop():
    return mix(osc(glide(300, 980, 0.07, 1.7)) * env(0.07, 0.002, 0.03), 0.3 * burst(0.05, 0.01, "bp", 1900, 1), delay(0.35 * osc(glide(600, 1500, 0.04, 1.4)) * env(0.04, 0.002, 0.014), 0.085))


def rubber_band():
    d = 0.4
    t = t_axis(d)
    f = 155 * (1 + 0.5 * np.exp(-t / 0.03)) * (1 + 0.05 * np.sin(2 * np.pi * 19 * t) * np.exp(-t / 0.15))
    return biquad(mix(osc(f, "saw"), 0.4 * osc(2.01 * f, "saw")), "bp", 900, 0.6) * env(d, 0.0008, 0.09)


def boop():
    return mix(osc(glide(560, 505, 0.13)) * env(0.13, 0.003, 0.045), 0.18 * tone(1040, 0.08) * env(0.08, 0.002, 0.02))


def clown_horn():
    def honk(f, d):
        t = t_axis(d)
        x = osc(np.full(len(t), f) * (1 + 0.01 * np.sin(2 * np.pi * 22 * t)), "saw")
        return mix(biquad(x, "bp", 950, 2.2), 0.6 * biquad(x, "bp", 1900, 3)) * hold(d, 0.008, 0.03)

    return mix(honk(311, 0.11), delay(0.95 * honk(247, 0.17), 0.13))


def cartoon_bite():
    return mix(debris(0.05, 12, 1400, 4200, 0.3), delay(0.8 * debris(0.06, 12, 1100, 3600, 0.5), 0.09), 0.5 * sweep(240, 140, 0.05) * env(0.05, 0.001, 0.014))


def meow_synth():
    d = 0.34
    t = t_axis(d)
    f0 = 480 + 260 * np.sin(np.pi * np.clip(t / d * 1.15, 0, 1)) - 120 * (t / d)
    x = osc(f0, "saw")
    open_ = np.sin(np.pi * t / d)
    y = svf(x, 700 + 1500 * open_, 3.5) + 0.5 * svf(x, 2300 + 700 * open_, 5)
    return y / np.max(np.abs(y)) * hold(d, 0.02, 0.1)


# ---------------------------------------------------------------------------------------------- 2.0: bass
def sub_drop():
    d = 0.85
    return drive(osc(glide(120, 29, d, 0.6)) * env(d, 0.002, 0.3), 1.6)


def deep_boom():
    return drive(mix(sweep(64, 36, 0.8) * env(0.8, 0.003, 0.24), 0.8 * burst(0.3, 0.07, "lp", 260, 0.7, 0.001)), 1.7)


def explosion():
    d = 1.0
    n = svf(noise(d), glide(4200, 160, d, 0.45), 0.9, "lp") * env(d, 0.001, 0.24)
    return drive(mix(n / np.max(np.abs(n)), 0.8 * sweep(80, 34, 0.6) * env(0.6, 0.001, 0.18), 0.25 * debris(0.6, 26, 400, 2400)), 2.6)


def cannon():
    return room(drive(mix(sweep(130, 38, 0.5) * env(0.5, 0.0008, 0.13), 1.1 * burst(0.12, 0.022, "lp", 1500)), 3.2), 0.8, 0.5, 900)


def thunder():
    d = 1.3
    t = t_axis(d)
    rumble = biquad(noise(d), "lp", 230) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 3.1 * t + 4 * np.sin(2 * np.pi * 1.3 * t)))) * np.exp(-t / 0.42)
    crack = mix(burst(0.12, 0.02, "hp", 1500), delay(0.7 * burst(0.1, 0.02, "bp", 1900, 0.7), 0.035), delay(0.5 * burst(0.12, 0.03, "bp", 900, 0.7), 0.07))
    return drive(mix(1.0 * rumble / np.max(np.abs(rumble)), 0.8 * crack), 1.8)


def taiko():
    return drive(mix(osc(78 + 60 * np.exp(-t_axis(0.55) / 0.03)) * env(0.55, 0.001, 0.15), 0.35 * modes(196, [1, 1.59, 2.14], [1, 0.6, 0.4], [0.07, 0.05, 0.03], 0.4), 0.45 * burst(0.03, 0.006, "lp", 1400)), 1.4)


def timpani():
    return mix(modes(110, [1, 1.5, 1.98, 2.44, 2.9], [1, 0.75, 0.5, 0.3, 0.15], [0.32, 0.26, 0.18, 0.11, 0.06], 1.2), 0.35 * burst(0.03, 0.007, "lp", 900))


def wub():
    d = 0.42
    t = t_axis(d)
    x = mix(osc(np.full(len(t), 58.0), "saw"), osc(np.full(len(t), 58.6), "saw"))
    y = svf(x, 160 + 1300 * np.abs(np.cos(2 * np.pi * 4.6 * t)) ** 1.5, 3, "lp")
    return drive(y, 2.0) * hold(d, 0.002, 0.07)


# ---------------------------------------------------------------------------------------------- 2.0: magic
def frost():
    d = 0.7
    ice = mix(*[delay(rng.uniform(0.3, 0.8) * tone(rng.uniform(3200, 7200), 0.2) * env(0.2, 0.0006, 0.035), rng.uniform(0, 0.22)) for _ in range(16)])
    return mix(0.8 * burst(0.3, 0.05, "hp", 5000, 0.7, 0.002), ice, 0.5 * modes(1568, [1, 2.41], [1, 0.5], [0.16, 0.08], d))


def fireball():
    d = 0.55
    t = t_axis(d)
    flame = svf(noise(d), 380 + 900 * np.exp(-t / 0.09), 1.1) * (0.75 + 0.25 * np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 9 * t))) * np.clip(t / 0.006, 0, 1) * np.exp(-t / 0.15)
    return drive(mix(flame / np.max(np.abs(flame)), 0.7 * sweep(110, 50, 0.3) * env(0.3, 0.002, 0.09), 0.2 * debris(0.35, 16, 1800, 5000)), 1.6)


def arcane():
    d = 0.6
    t = t_axis(d)
    index = 5 * np.exp(-t / 0.12)
    x = np.sin(2 * np.pi * np.cumsum(glide(440, 880, d, 0.4)) / SR + index * np.sin(2 * np.pi * np.cumsum(glide(660, 1210, d, 0.4)) / SR))
    return room(x * env(d, 0.002, 0.16), 0.4, 0.2, 6000)


def teleport():
    d = 0.36
    t = t_axis(d)
    f = 500 + 1900 * np.abs(np.sin(2 * np.pi * (2 * t + 6 * t ** 2)))
    return mix(osc(f), 0.5 * osc(f * 1.503)) * hold(d, 0.003, 0.16)


def heal():
    d = 0.8
    parts = [delay(tone(f, d) * np.clip(t_axis(d) / 0.02, 0, 1) * np.exp(-t_axis(d) / 0.2), 0.035 * i) for i, f in enumerate((784, 987.8, 1174.7, 1568))]
    return room(mix(*parts), 0.5, 0.18, 7000)


def void_hit():
    d = 0.8
    t = t_axis(d)
    drone = mix(osc(np.full(len(t), 73.4), "saw"), osc(np.full(len(t), 77.8), "saw"), 0.7 * osc(np.full(len(t), 103.8), "saw"))
    return drive(mix(svf(drone, glide(1700, 140, d, 0.5), 1.4, "lp") * env(d, 0.002, 0.22), 0.9 * sweep(150, 40, 0.3) * env(0.3, 0.001, 0.08)), 2.0)


def spell_break():
    return mix(0.9 * glass(), delay(0.8 * osc(glide(1800, 300, 0.25, 0.7), "tri") * env(0.25, 0.002, 0.08), 0.01), 0.5 * debris(0.3, 14, 3000, 6500))


# ---------------------------------------------------------------------------------------------- 2.0: falls
def body_fall():
    a = drive(mix(sweep(120, 62, 0.14) * env(0.14, 0.001, 0.035), 0.6 * burst(0.05, 0.012, "lp", 900)), 1.5)
    b = drive(mix(sweep(96, 44, 0.3) * env(0.3, 0.001, 0.085), 0.8 * burst(0.1, 0.024, "lp", 700)), 1.8)
    return mix(0.6 * a, delay(b, 0.085))


def heavy_land():
    return drive(mix(sweep(84, 33, 0.6) * env(0.6, 0.001, 0.16), 0.9 * burst(0.12, 0.025, "lp", 1100), 0.35 * delay(debris(0.4, 24, 700, 2800), 0.03)), 2.0)


def gravel():
    return mix(debris(0.28, 46, 1300, 5200, 0.6, 0.012, 1.2), 0.4 * burst(0.12, 0.03, "lp", 700))


def wood_crash():
    a = modes(173, [1, 2.1, 3.4, 4.9], [1, 0.8, 0.5, 0.3], [0.06, 0.04, 0.025, 0.012])
    b = modes(228, [1, 1.9, 3.1, 5.0], [1, 0.8, 0.5, 0.3], [0.05, 0.035, 0.02, 0.01])
    return drive(mix(a, delay(0.8 * b, 0.045), delay(0.5 * modes(301, [1, 2.2], [1, 0.6], [0.04, 0.02]), 0.11), 0.6 * debris(0.22, 22, 900, 3800)), 1.7)


def splash():
    d = 0.6
    t = t_axis(d)
    water = svf(noise(d), glide(900, 3600, d, 0.4), 0.9) * np.clip(t / 0.004, 0, 1) * np.exp(-t / 0.11)
    drops = mix(*[delay(rng.uniform(0.15, 0.4) * osc(glide(f, f * 1.9, 0.035)) * env(0.035, 0.002, 0.012), at) for f, at in ((700, 0.14), (950, 0.2), (620, 0.27), (1200, 0.33), (840, 0.4))])
    return mix(water / np.max(np.abs(water)), drops, 0.5 * sweep(180, 80, 0.12) * env(0.12, 0.001, 0.035))


def snow_thump():
    return mix(burst(0.18, 0.035, "lp", 1100, 0.7, 0.002), 0.5 * debris(0.12, 30, 2200, 5200, 0.4, 0.006), 0.7 * sweep(100, 60, 0.15) * env(0.15, 0.002, 0.04))


def leaves():
    d = 0.34
    t = t_axis(d)
    flutter = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 17 * t + 2 * np.sin(2 * np.pi * 7 * t)))
    return mix(biquad(noise(d), "bp", 5200, 0.8) * flutter * env(d, 0.004, 0.09), 0.35 * burst(0.08, 0.018, "lp", 500))


def tumble():
    out = []
    for i, at in enumerate((0, 0.12, 0.225, 0.315)):
        f = 125 - 9 * i
        out.append(delay((1 - 0.17 * i) * drive(mix(sweep(f, f * 0.5, 0.12) * env(0.12, 0.001, 0.03), 0.7 * burst(0.05, 0.01, "lp", 1100 - 120 * i)), 1.5), at))
    return mix(*out)


def crater():
    return room(drive(mix(sweep(70, 27, 0.9) * env(0.9, 0.001, 0.25), 1.0 * burst(0.2, 0.04, "lp", 1300), 0.5 * delay(debris(0.7, 40, 500, 2600, 0.5), 0.04)), 2.8), 0.7, 0.3, 1200)


def ball_bounce():
    out = []
    at = 0.0
    for i in range(4):
        out.append(delay(0.62 ** i * mix(osc(glide(235 + 12 * i, 150, 0.09)) * env(0.09, 0.0008, 0.025), 0.25 * burst(0.01, 0.002, "bp", 1500)), at))
        at += 0.17 * 0.72 ** i
    return mix(*out)


def carpet():
    return mix(burst(0.16, 0.03, "lp", 380, 0.7, 0.002), 0.6 * sweep(88, 55, 0.14) * env(0.14, 0.002, 0.04), 0.12 * burst(0.1, 0.03, "bp", 2400, 0.7, 0.004))


FIRST = {
    # The sounds of 1.x: made one after the other from one random generator.
    # name: (function, shown name, group, subtitle)
    "ding": (ding, "Ding", "Bells", "hit"), "double_ding": (double_ding, "Double Ding", "Bells", "hit"),
    "bell": (bell, "Bell", "Bells", "hit"), "click": (click, "Click", "Clicks", "hit"),
    "tick": (tick, "Tick", "Clicks", "hit"), "pop": (pop, "Pop", "Funny", "hit"),
    "bubble": (bubble, "Bubble", "Funny", "hit"), "punch": (punch, "Punch", "Punches", "hit"),
    "thwack": (thwack, "Thwack", "Punches", "hit"), "slap": (slap, "Slap", "Punches", "hit"),
    "snare": (snare, "Snare", "Punches", "hit"), "smash": (smash, "Heavy Smash", "Metal", "hit"),
    "clank": (clank, "Metal Clank", "Metal", "hit"), "glass": (glass, "Glass Tink", "Bells", "hit"),
    "coin": (coin, "Coin", "Arcade", "hit"), "laser": (laser, "Laser", "Arcade", "hit"),
    "retro": (retro, "Retro Hit", "Arcade", "hit"), "bass": (bass, "Bass Kick", "Bass", "hit"),
    "oof": (oof, "Oof", "Funny", "hit"), "bonk": (bonk, "Bonk", "Funny", "hit"),
    "thud": (thud, "Thud", "Falls", "fall"), "splat": (splat, "Splat", "Falls", "fall"),
    "boing": (boing, "Boing", "Funny", "fall"), "crunch": (crunch, "Crunch", "Falls", "fall"),
    "soft_land": (soft_land, "Soft Landing", "Falls", "fall"),
}


def table(group, sub, *sounds):
    return {fn.__name__: (fn, name, group, sub) for fn, name in sounds}


NEW = {
    # The sounds of 2.0: each has its own random generator, so adding one never changes another.
    **table("Clicks", "hit", (soft_click, "Soft Click"), (mouse_click, "Mouse Click"), (keyboard, "Keyboard"), (snap, "Finger Snap"),
            (wood_block, "Wood Block"), (clave, "Clave"), (pebble, "Pebbles"), (cork, "Cork"), (ratchet, "Ratchet"), (camera, "Camera")),
    **table("Bells", "hit", (chime, "Chime"), (triangle, "Triangle"), (marimba, "Marimba"), (kalimba, "Kalimba"), (music_box, "Music Box"),
            (crystal, "Crystal"), (ping, "Ping"), (doorbell, "Doorbell"), (arpeggio, "Arpeggio"), (sparkle, "Sparkle"), (harp, "Harp"),
            (wind_chime, "Wind Chime"), (desk_bell, "Desk Bell"), (cowbell, "Cowbell"), (sonar_ping, "Sonar"), (two_tone, "Two Tone")),
    **table("Punches", "hit", (jab, "Jab"), (uppercut, "Uppercut"), (body_blow, "Body Blow"), (karate_chop, "Karate Chop"), (whip, "Whip"),
            (kick_drum, "Kick Drum"), (clap, "Clap"), (knockout, "Knockout"), (bone_crack, "Bone Crack"), (axe_chop, "Axe Chop"),
            (rimshot, "Rimshot"), (wet_slap, "Wet Slap"), (pillow, "Pillow")),
    **table("Metal", "hit", (sword_clash, "Sword Clash"), (shield_bash, "Shield Bash"), (frying_pan, "Frying Pan"), (anvil_ring, "Anvil Ring"),
            (chain, "Chain"), (gong, "Gong"), (tin_can, "Tin Can"), (metal_pipe, "Metal Pipe"), (blade_draw, "Blade"), (ricochet, "Ricochet")),
    **table("Arcade", "hit", (blip, "Blip"), (jump, "Jump"), (power_up, "Power Up"), (combo, "Combo"), (zap, "Zap"), (pixel_boom, "Pixel Boom"),
            (damage, "Damage"), (level_up, "Level Up"), (glitch, "Glitch"), (menu_select, "Menu Select"), (arcade_crit, "Arcade Crit"),
            (charge_shot, "Charge Shot")),
    **table("Funny", "hit", (quack, "Quack"), (squeaky_toy, "Squeaky Toy"), (toy_hammer, "Toy Hammer"), (raspberry, "Raspberry"),
            (slide_down, "Whistle Down"), (slide_up, "Whistle Up"), (plop, "Plop"), (rubber_band, "Rubber Band"), (boop, "Boop"),
            (clown_horn, "Clown Horn"), (cartoon_bite, "Bite"), (meow_synth, "Robot Meow")),
    **table("Bass", "hit", (sub_drop, "Sub Drop"), (deep_boom, "Deep Boom"), (explosion, "Explosion"), (cannon, "Cannon"), (thunder, "Thunder"),
            (taiko, "Taiko"), (timpani, "Timpani"), (wub, "Wub")),
    **table("Magic", "hit", (frost, "Frost"), (fireball, "Fireball"), (arcane, "Arcane"), (teleport, "Teleport"), (heal, "Heal"),
            (void_hit, "Void"), (spell_break, "Spell Break")),
    **table("Falls", "fall", (body_fall, "Body Fall"), (heavy_land, "Heavy Landing"), (gravel, "Gravel"), (wood_crash, "Wood Crash"),
            (splash, "Splash"), (snow_thump, "Snow"), (leaves, "Leaves"), (tumble, "Tumble"), (crater, "Crater"), (ball_bounce, "Ball"),
            (carpet, "Carpet")),
}
SOUNDS = {**FIRST, **NEW}
GROUPS = ["Clicks", "Bells", "Punches", "Metal", "Arcade", "Funny", "Bass", "Magic", "Falls"]


def loudness(x):
    """How loud a sound seems, in dB: the loudest 60 ms, with bass counting less (as ears do)."""
    y = 0.75 * biquad(np.asarray(x, float), "hp", 180) + 0.25 * np.asarray(x, float)
    n = int(SR * 0.06)
    y = np.concatenate([y, np.zeros(max(0, n - len(y)))])
    power = np.convolve(y ** 2, np.ones(n) / n, "valid")
    return 10 * np.log10(np.max(power) + 1e-12)


def level(x, target=-12.0, peak=0.89):
    """Same perceived loudness for every 2.0 sound, without clipping. Starts at once, ends at zero."""
    x = np.asarray(x, dtype=np.float64)
    x = x - np.mean(x)
    x = x / (np.max(np.abs(x)) + 1e-12)
    start = np.argmax(np.abs(x) > 0.01)
    x = x[max(0, start - int(SR * 0.001)):]
    quiet = np.nonzero(np.abs(x) > 0.002)[0]
    x = x[: quiet[-1] + 1]
    fade = min(len(x), int(SR * 0.012))
    x[-fade:] *= np.linspace(1, 0, fade)
    for _ in range(4):
        x = x * 10 ** ((target - loudness(x)) / 20)
        if np.max(np.abs(x)) > peak:
            x = peak * np.tanh(x / peak)
    return x


def write_ogg(samples, path):
    pcm = (np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes()
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = tmp.name
    try:
        with wave.open(wav_path, "wb") as w:
            w.setnchannels(1)  # mono -> positional audio works in Minecraft
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-ac", "1", "-c:a", "libvorbis",
                        "-q:a", "6", "-map_metadata", "-1", "-fflags", "+bitexact", path], check=True)
    finally:
        os.remove(wav_path)


def read_ogg(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(float)


WAVE_BARS = 32


def picture(x):
    """The wave of a sound as 32 digits (0-9) for the sound list, and its length in milliseconds."""
    audible = np.nonzero(np.abs(x) > 0.01)[0]
    end = audible[-1] + 1 if len(audible) else len(x)
    bars = [np.max(np.abs(c)) if len(c) else 0 for c in np.array_split(x[:end], WAVE_BARS)]
    top = max(bars) or 1
    return "".join(str(min(9, int(round(9 * (b / top) ** 0.7)))) for b in bars), int(round(1000 * end / SR))


def main():
    global rng
    sound_dir = os.path.join(OUT, "sounds")
    os.makedirs(sound_dir, exist_ok=True)
    path = lambda name: os.path.join(sound_dir, name + ".ogg")
    wanted = set(sys.argv[1:]) or {n for n in SOUNDS if not os.path.exists(path(n))}
    if wanted & set(FIRST):
        for name, (fn, *_) in FIRST.items():  # all of them, in order: they share one generator
            samples = finish(fn())
            if name in wanted:
                write_ogg(samples, path(name))
    for name in NEW:
        if name in wanted:
            rng = np.random.default_rng(zlib.crc32(name.encode()))
            write_ogg(level(NEW[name][0]()), path(name))
            print("wrote", name)

    with open(os.path.join(OUT, "sounds.json")) as f:
        kept = {k: v for k, v in json.load(f).items() if k not in SOUNDS}
    sounds_json = dict(kept)
    for name, (_, _, _, sub) in SOUNDS.items():
        sounds_json[name] = {"sounds": ["customhitsounds:" + name], "subtitle": "subtitles.customhitsounds." + sub}
    with open(os.path.join(OUT, "sounds.json"), "w") as f:
        json.dump(sounds_json, f, indent=2)
        f.write("\n")

    with open(os.path.join(OUT, "library.txt"), "w") as f:
        f.write("; Written by tools/generate_sounds.py: id | name | group | milliseconds | wave\n")
        for name in ("hit1", "hit2", "hit3"):
            bars, ms = picture(read_ogg(path(name)))
            f.write(f"{name} | Hit {name[-1]} | Featured | {ms} | {bars}\n")
        for group in GROUPS:
            for name, (_, label, g, _) in SOUNDS.items():
                if g == group:
                    bars, ms = picture(read_ogg(path(name)))
                    f.write(f"{name} | {label} | {group} | {ms} | {bars}\n")


if __name__ == "__main__":
    main()
