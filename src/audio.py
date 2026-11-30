import asyncio
import hashlib
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100
VOICE = "zh-CN-YunjianNeural"
RATE = "+8%"


def tts(text: str, cache: Path) -> np.ndarray:
    """Synthesize narration with edge-tts, cached by text hash. Returns mono float32."""
    import edge_tts

    cache.mkdir(parents=True, exist_ok=True)
    key = hashlib.md5(f"{VOICE}|{RATE}|{text}".encode()).hexdigest()[:12]
    mp3, wav = cache / f"{key}.mp3", cache / f"{key}.wav"
    if not wav.exists():
        asyncio.run(edge_tts.Communicate(text, VOICE, rate=RATE).save(str(mp3)))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3),
                        "-ac", "1", "-ar", str(SR), str(wav)], check=True)
    return load_wav(wav)


def load_wav(path: Path) -> np.ndarray:
    with wave.open(str(path)) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if w.getnchannels() == 2:
            data = data.reshape(-1, 2).mean(axis=1)
    return data.astype(np.float32) / 32768


def load_any(path: Path, cache: Path) -> np.ndarray:
    out = cache / "external_bgm.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path),
                    "-ac", "1", "-ar", str(SR), str(out)], check=True)
    return load_wav(out)


def save_wav(path: Path, data: np.ndarray):
    data = np.clip(data, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((data * 32767).astype(np.int16).tobytes())


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _saw(freq, t, harmonics=10, detune=0.0):
    out = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        out += np.sin(2 * np.pi * freq * (1 + detune) * k * t + k) / k
    return out


def _env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * SR), int(release * SR)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _add(buf, start, sig):
    s = int(start * SR)
    if s >= len(buf):
        return
    sig = sig[: len(buf) - s]
    buf[s: s + len(sig)] += sig


def taiko(length=0.9, f0=95, f1=48):
    t = np.arange(int(length * SR)) / SR
    freq = f1 + (f0 - f1) * np.exp(-t * 18)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 5.5)
    rng = np.random.default_rng(1)
    noise = rng.standard_normal(len(t)) * np.exp(-t * 40)
    noise = np.convolve(noise, np.ones(12) / 12, mode="same")
    return body * 0.9 + noise * 0.35


def boom(length=2.5):
    t = np.arange(int(length * SR)) / SR
    freq = 30 + 50 * np.exp(-t * 4)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    rng = np.random.default_rng(7)
    noise = np.convolve(rng.standard_normal(len(t)), np.ones(60) / 60, mode="same")
    return (np.sin(phase) * 1.0 + noise * 2.0) * np.exp(-t * 2.2)


# D minor epic progression, two bars per chord line, 8 chords.
PROG = [(38, [62, 65, 69]), (34, [58, 62, 65]), (41, [60, 65, 69]), (36, [60, 64, 67]),
        (38, [62, 65, 69]), (34, [58, 62, 65]), (31, [58, 62, 67]), (33, [57, 61, 64])]


def bgm(duration: float, bpm: float = 92) -> np.ndarray:
    """Dark cinematic loop: string pad, staccato ostinato, taiko, choir. Original composition."""
    n = int(duration * SR)
    pad = np.zeros(n)
    ost = np.zeros(n)
    drums = np.zeros(n)
    choir = np.zeros(n)
    beat = 60 / bpm
    bar = beat * 4
    hit = taiko()
    small = taiko(0.5, 140, 80) * 0.5
    bars = int(duration / bar) + 1
    for b in range(bars):
        t0 = b * bar
        root, chord = PROG[b % len(PROG)]
        seg_t = np.arange(int((bar + 0.6) * SR)) / SR
        env = _env(len(seg_t), 0.35, 0.8)
        p = sum(_saw(hz(m - 12), seg_t, 8, d) for m in chord for d in (-0.003, 0.003))
        p += _saw(hz(root), seg_t, 6) * 1.2
        _add(pad, t0, p * env)

        # staccato strings ostinato (16ths) from bar 2
        if b >= 2:
            pattern = [0, 12, 7, 12, 0, 12, 7, 15]
            step = beat / 2
            for i in range(8):
                nt = np.arange(int(step * 0.95 * SR)) / SR
                tone = _saw(hz(root + 12 + pattern[i]), nt, 7) * np.exp(-nt * 14)
                _add(ost, t0 + i * step, tone * (1.0 if i % 2 == 0 else 0.7))

        # taiko from bar 4
        if b >= 4:
            for pos, s in [(0, hit), (2, hit), (3.5, small)]:
                _add(drums, t0 + pos * beat, s)
            if b % 4 == 3:
                for k in range(4):
                    _add(drums, t0 + (3 + k * 0.25) * beat, small)

        # choir "ah" from bar 8
        if b >= 8:
            vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * seg_t)
            c = sum(np.sin(2 * np.pi * hz(m) * vib * seg_t) + 0.3 * np.sin(4 * np.pi * hz(m) * vib * seg_t)
                    for m in chord)
            _add(choir, t0, c * _env(len(seg_t), 0.6, 0.9))

    def norm(x):
        return x / (np.abs(x).max() + 1e-9)

    mix = norm(pad) * 0.45 + norm(ost) * 0.32 + norm(drums) * 0.6 + norm(choir) * 0.18
    fade = _env(n, 2.0, 4.0)
    return (norm(mix) * fade).astype(np.float32)


def mix(voice_clips, duration, boom_times, external_bgm=None):
    """voice_clips: [(start_sec, samples)]. Ducks BGM under narration."""
    n = int(duration * SR)
    voice = np.zeros(n, dtype=np.float32)
    for start, clip in voice_clips:
        _add(voice, start, clip)
    if external_bgm is not None:
        reps = int(np.ceil(n / len(external_bgm)))
        music = np.tile(external_bgm, reps)[:n] * _env(n, 1.0, 3.0)
        music = music / (np.abs(music).max() + 1e-9)
    else:
        music = bgm(duration)
    sfx = np.zeros(n, dtype=np.float32)
    b = boom()
    for t in boom_times:
        _add(sfx, t, b)
    sfx /= np.abs(sfx).max() + 1e-9

    # sidechain ducking envelope from voice energy
    win = int(0.05 * SR)
    energy = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode="same"))
    active = (energy > 0.01).astype(np.float32)
    smooth = np.convolve(active, np.ones(int(0.4 * SR)) / int(0.4 * SR), mode="same")
    music_gain = 0.55 - 0.33 * np.clip(smooth, 0, 1)

    out = voice * 0.95 + music * music_gain + sfx * 0.35
    return out / max(1.0, np.abs(out).max() / 0.98)
