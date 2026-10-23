"""Judgement colors and a short toss animation, driven by song time."""
COLORS = {"PERFEITO": (75, 235, 255), "BOA": (110, 255, 90), "QUASE": (255, 220, 65),
          "ERRO!": (255, 85, 140),
          "CONTINUA!": (255, 85, 140), "SEGURA A TECLA!": (255, 125, 60)}


def judgement_style(label, age):
    age = max(0.0, min(0.55, age))
    offset = -190 * age + 360 * age * age
    size = 42 if age < 0.06 else 36 if age < 0.12 else 32
    angle = -6 if age < 0.08 else 2 if age < 0.18 else 0
    return COLORS.get(label, (245, 241, 224)), round(offset), size, angle
