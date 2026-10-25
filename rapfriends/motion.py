"""Beat-driven character easing, with optional idle bounce."""
import math


class OpponentMotion:
    TARGETS = {None: (1.0, 0.0), 0: (0.985, -2.8), 1: (0.95, 0.5),
               2: (1.025, 0.8), 3: (0.985, 2.8)}

    def __init__(self, idle_bounce=True):
        self.idle_bounce = idle_bounce
        self.last_beat = None
        self.stretch, self.tilt = self.TARGETS[None]
        self.sway = 0.0
        self.compression = 0.04

    def sample(self, beat, lane):
        target_stretch, target_tilt = self.TARGETS[lane]
        target_sway = (1.4 * math.cos(math.pi * beat) if self.idle_bounce else 0.0) if lane is None else 0.35 * math.sin(math.tau * beat)
        target_compression = (0.04 if self.idle_bounce else 0.0) if lane is None else 0.012
        if self.last_beat is None or beat < self.last_beat:
            self.stretch, self.tilt = target_stretch, target_tilt
            self.sway, self.compression = target_sway, target_compression
        else:
            # Exponential easing is independent of FPS and freezes with song time.
            amount = -math.expm1(-12 * (beat - self.last_beat))
            self.stretch += (target_stretch - self.stretch) * amount
            self.tilt += (target_tilt - self.tilt) * amount
            self.sway += (target_sway - self.sway) * amount
            self.compression += (target_compression - self.compression) * amount
        self.last_beat = beat
        pulse = (1 + math.cos(math.tau * beat)) / 2
        return self.stretch * (1 - self.compression * pulse), self.tilt + self.sway
