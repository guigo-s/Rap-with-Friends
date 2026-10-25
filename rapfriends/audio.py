"""Instrumental de demonstração original, sintetizado sem recursos externos."""
from array import array
from functools import lru_cache
import math
from pathlib import Path
import random
import sys
import wave


def feedback_pcm(rate=22050, channels=1, confirm=False):
    pcm = array("h")
    duration = 0.075 if confirm else 0.035
    for i in range(int(rate * duration)):
        t = i / rate
        frequency = (700 + 550 * t / duration) if confirm else 520
        value = int(math.sin(math.tau * frequency * t) * (1 - t / duration) ** 2 * 4000)
        pcm.extend([value] * channels)
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


@lru_cache(maxsize=12)
def ending_pcm(kind, rate=22050, channels=1):
    """Original defeat cue, quiet retry loop and short victory fanfare."""
    duration = {"death": 0.7, "gameover": 4.0, "victory": 1.1}[kind]
    pcm = array("h")
    phase = 0.0
    for i in range(round(duration * rate)):
        t = i / rate
        if kind == "death":
            frequency = 65 + 220 * math.exp(-5 * t)
            phase += math.tau * frequency / rate
            value = math.sin(phase) * (1 - t / duration) ** 2 * 7000
        elif kind == "gameover":
            step = int(t / 0.5)
            local = t % 0.5
            frequency = (130.81, 0, 155.56, 0, 116.54, 0, 103.83, 0)[step % 8]
            envelope = min(1, local / 0.015) * math.exp(-7 * local)
            value = math.sin(math.tau * frequency * local) * envelope * 3300
        else:
            value = 0
            for start, frequency, length in ((0, 523.25, 0.2), (0.16, 659.25, 0.2), (0.32, 783.99, 0.25), (0.55, 1046.5, 0.55)):
                local = t - start
                if 0 <= local < length:
                    envelope = min(1, local / 0.008) * (1 - local / length) ** 2
                    value += math.sin(math.tau * frequency * local) * envelope * 5200
        pcm.extend([round(value)] * channels)
    if sys.byteorder != "little":
        pcm.byteswap()
    return pcm.tobytes()


def generate_lobby(path: Path, rate=22050):
    """Original 8-bar, 92 BPM swung boom-bap loop, without external samples."""
    bpm, beats = 92, 32
    step = 60 / bpm
    size = round(beats * step * rate)
    samples = array("f", [0]) * size
    rng = random.Random(983)

    def voice(beat, duration, frequency, volume, kind):
        start = round(beat * step * rate)
        phase = 0.0
        for i in range(round(duration * rate)):
            t = i / rate
            envelope = min(1, t / 0.004) * math.exp(-t * (12 if kind in ("kick", "snare") else 7))
            if kind == "kick":
                phase += math.tau * (43 + 100 * math.exp(-t * 45)) / rate
                value = math.sin(phase)
            elif kind == "snare":
                value = rng.uniform(-1, 1) * 0.75 + math.sin(math.tau * 175 * t) * 0.25
            elif kind == "hat":
                value = rng.uniform(-1, 1) * math.exp(-t * 60)
            else:
                value = math.sin(math.tau * frequency * t) + 0.16 * math.sin(math.tau * frequency * 2 * t)
            samples[(start + i) % size] += value * envelope * volume

    roots = (65.406, 58.27, 51.913, 58.27)
    for bar in range(8):
        base, root = bar * 4, roots[bar % 4]
        for beat in (0, 1.75, 2.5):
            voice(base + beat, 0.35, 0, 0.60, "kick")
        for beat in (1, 3):
            voice(base + beat + 0.025, 0.20, 0, 0.32, "snare")
        for i in range(8):
            voice(base + i // 2 + (0.58 if i % 2 else 0), 0.08, 0, 0.12 if i % 2 == 0 else 0.075, "hat")
        for beat in (0, 1.75, 2.5, 3.5):
            voice(base + beat, 0.35, root, 0.25, "bass")
        for ratio in (4, 4.75, 6, 7):
            voice(base + 0.12, 0.72, root * ratio, 0.045, "keys")
        for beat, ratio in ((1.5, 8), (2.75, 6), (3.58, 7)):
            voice(base + beat, 0.17, root * ratio, 0.075, "keys")
    pcm = array("h", (round(math.tanh(value) * 26000) for value in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as output:
        output.setparams((1, 2, rate, 0, "NONE", "not compressed"))
        output.writeframes(pcm.tobytes())


def generate_demo(path: Path, bpm=112, beats=96, rate=22050):
    beat_seconds = 60 / bpm
    samples = array("f", [0.0]) * int((beats * beat_seconds + 0.3) * rate)
    rng = random.Random(17)

    def voice(start, duration, frequency, volume, kind):
        first = int(start * rate)
        length = int(duration * rate)
        phase = 0.0
        for i in range(min(length, len(samples) - first)):
            t = i / rate
            envelope = min(1.0, t / 0.008) * max(0.0, 1 - i / length) ** 2
            if kind == "kick":
                phase += 2 * math.pi * (48 + 130 * math.exp(-t * 35)) / rate
                value = math.sin(phase) * math.exp(-t * 11)
            elif kind == "snare":
                value = (rng.uniform(-1, 1) * 0.8 + math.sin(2 * math.pi * 180 * t) * 0.2)
            elif kind == "hat":
                value = rng.uniform(-1, 1)
            else:
                value = math.sin(2 * math.pi * frequency * t) + 0.22 * math.sin(4 * math.pi * frequency * t)
            samples[first + i] += value * envelope * volume

    roots = (130.81, 155.56, 103.83, 116.54)
    for beat in range(beats):
        start = beat * beat_seconds
        root = roots[(beat // 8) % 4]
        if beat % 4 in (0, 2):
            voice(start, 0.3, 0, 0.65, "kick")
        if beat % 4 in (1, 3):
            voice(start, 0.18, 0, 0.3, "snare")
        for sub in (0, 0.5):
            voice(start + sub * beat_seconds, 0.055, 0, 0.09, "hat")
        voice(start, beat_seconds * 0.8, root / 2, 0.26, "bass")
        if beat >= 4:
            ratio = (1, 1.5, 2, 1.25, 1.5, 2, 1.25, 1)[beat % 8]
            voice(start, 0.22, root * ratio * 2, 0.15, "lead")
        if beat % 4 == 0:
            for ratio in (1, 1.2, 1.5):
                voice(start, beat_seconds * 3.5, root * ratio, 0.055, "pad")
    pcm = array("h", (int(max(-1, min(1, x)) * 28000) for x in samples))
    if sys.byteorder != "little":
        pcm.byteswap()
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(pcm.tobytes())
