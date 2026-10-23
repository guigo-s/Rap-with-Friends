"""A single downbeat pulse and alternating metronome lean for scene/idle."""
import math


def metronome_motion(beat):
    pulse = math.exp(-9 * (beat - math.floor(beat)))
    direction = -1 if math.floor(beat) % 2 == 0 else 1
    return pulse, direction * 2.2 * pulse
