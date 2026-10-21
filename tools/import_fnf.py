"""Convert legacy FNF section charts, preserving timestamps, sides and sustains."""
import argparse
import json
from pathlib import Path


def convert(data, song_id, duration, difficulty="normal"):
    source = data["song"]
    bpm = float(source["bpm"])
    notes = {}
    for section in source["notes"]:
        for timestamp, raw_lane, length, *_ in section["sectionNotes"]:
            if not 0 <= raw_lane < 8 or timestamp < 0:
                continue
            player = bool(section["mustHitSection"]) ^ (raw_lane >= 4)
            item = {"beat": round(timestamp * bpm / 60000, 9), "lane": int(raw_lane) % 4,
                    "side": "player" if player else "opponent", "length": max(0, length / 1000)}
            key = (item["beat"], item["lane"], item["side"])
            # The source contains a few duplicate heads. Keep the longest sustain.
            if key not in notes or item["length"] > notes[key]["length"]:
                notes[key] = item
    if any(n["beat"] * 60 / bpm + n["length"] + 0.15 > duration for n in notes.values()):
        raise ValueError("A música termina antes das últimas notas do mapa.")
    return {"id": song_id, "title": source["song"], "bpm": bpm, "beats": duration * bpm / 60,
            "duration": duration, "audio": f"music/{song_id}.ogg", "difficulty": difficulty,
            "chart_credit": "Smoke 'Em Out Struggle / atsuover e Rageminer",
            "chart_source": f"https://github.com/Whittyexexd/Garcello-Mod/tree/main/assets/preload/data/{song_id}",
            "notes": sorted(notes.values(), key=lambda n: (n["beat"], n["side"], n["lane"]))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--id", required=True)
    parser.add_argument("--duration", type=float, required=True)
    parser.add_argument("--difficulty", default="normal", choices=("easy", "normal"))
    args = parser.parse_args()
    chart = convert(json.loads(args.source.read_text().rstrip("\0")), args.id, args.duration, args.difficulty)
    args.destination.write_text(json.dumps(chart, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
