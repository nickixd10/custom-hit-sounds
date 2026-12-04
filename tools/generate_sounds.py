#!/usr/bin/env python3
"""
Generates the built-in sounds of Custom Hit Sounds.

Every sound is synthesised from scratch (sine waves, filtered noise, FM), so they are 100% original
and released under CC0 - anyone may use them anywhere.

Needs: python3, numpy, ffmpeg (with libvorbis).
Usage:  python3 tools/generate_sounds.py
Writes: src/main/resources/assets/customhitsounds/sounds/*.ogg and sounds.json
"""
import json
import math
import os
import subprocess
import tempfile
import wave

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


SOUNDS = {
    # name: (function, subtitle)
    "ding": (ding, "hit"), "double_ding": (double_ding, "hit"), "bell": (bell, "hit"), "click": (click, "hit"),
    "tick": (tick, "hit"), "pop": (pop, "hit"), "bubble": (bubble, "hit"), "punch": (punch, "hit"),
    "thwack": (thwack, "hit"), "slap": (slap, "hit"), "snare": (snare, "hit"), "smash": (smash, "hit"),
    "clank": (clank, "hit"), "glass": (glass, "hit"), "coin": (coin, "hit"), "laser": (laser, "hit"),
    "retro": (retro, "hit"), "bass": (bass, "hit"), "oof": (oof, "hit"), "bonk": (bonk, "hit"),
    "thud": (thud, "fall"), "splat": (splat, "fall"), "boing": (boing, "fall"), "crunch": (crunch, "fall"),
    "soft_land": (soft_land, "fall"),
}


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


def main():
    sound_dir = os.path.join(OUT, "sounds")
    os.makedirs(sound_dir, exist_ok=True)
    sounds_json = {}
    for name, (fn, sub) in SOUNDS.items():
        write_ogg(finish(fn()), os.path.join(sound_dir, name + ".ogg"))
        sounds_json[name] = {"sounds": ["customhitsounds:" + name], "subtitle": "subtitles.customhitsounds." + sub}
        print("wrote", name)
    with open(os.path.join(OUT, "sounds.json"), "w") as f:
        json.dump(sounds_json, f, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
