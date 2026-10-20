"""Instrumental de demonstração original, sintetizado sem recursos externos."""
from array import array
import math
from pathlib import Path
import random
import sys
import wave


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
