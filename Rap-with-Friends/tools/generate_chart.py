"""Recria o mapa da demo. Atenção: substitui alterações manuais no JSON."""
import json
from pathlib import Path


def build():
    notes = []
    patterns = ((0, 1, 2, 3), (0, 2, 1, 3), (3, 2, 1, 0), (1, 0, 3, 2))
    for bar in range(2, 23):
        side = "opponent" if bar % 4 < 2 else "player"
        pattern = patterns[(bar // 2) % 4]
        for step, lane in enumerate(pattern):
            notes.append({"beat": bar * 4 + step, "lane": lane, "side": side})
            if bar >= 10 and step in (1, 3):
                notes.append({"beat": bar * 4 + step + 0.5, "lane": (lane + 1) % 4, "side": side})
    return {"title": "Primeiro encontro", "bpm": 112, "beats": 96,
            "audio": "demo.wav", "notes": sorted(notes, key=lambda n: n["beat"])}


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "charts" / "primeiro_encontro.json"
    path.write_text(json.dumps(build(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Mapa criado: {path}")
