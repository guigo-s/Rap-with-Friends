"""Regras de ritmo, independentes da janela e do áudio."""
from dataclasses import dataclass
import json
import math
from pathlib import Path

WINDOWS = ((0.045, "PERFEITO", 350, 1.0), (0.09, "BOA", 200, 0.75), (0.15, "QUASE", 100, 0.4))
MISS_WINDOW = 0.15


@dataclass
class Note:
    time: float
    lane: int
    side: str
    resolved: bool = False
    length: float = 0.0
    hold_done: bool = False
    hold_broken: bool = False
    hit: bool = False


def load_chart(path: Path, easy: bool = False):
    data = json.loads(path.read_text(encoding="utf-8"))
    bpm = float(data["bpm"])
    if not 30 <= bpm <= 300:
        raise ValueError("O BPM deve estar entre 30 e 300.")
    notes = []
    seen = set()
    for item in data["notes"]:
        beat, lane, side = item["beat"], item["lane"], item["side"]
        length = float(item.get("length", 0))
        if not isinstance(beat, (float, int)) or not math.isfinite(beat) or beat < 0 or not math.isfinite(length) or length < 0 or not isinstance(lane, int) or lane not in range(4) or side not in ("player", "opponent"):
            raise ValueError(f"Nota inválida: {item}")
        key = (beat, lane, side)
        if key in seen:
            raise ValueError(f"Nota duplicada: {item}")
        seen.add(key)
        if not easy or data.get("preserve_all_notes") or data.get("difficulty") == "easy" or beat == int(beat):
            notes.append(Note(beat * 60 / bpm, lane, side, length=length))
    if not notes or not any(n.side == "player" for n in notes):
        raise ValueError("O mapa precisa de notas para o jogador.")
    notes.sort(key=lambda note: note.time)
    duration = float(data.get("duration", float(data["beats"]) * 60 / bpm))
    if not math.isfinite(duration) or duration <= 0 or max(n.time + n.length for n in notes) + MISS_WINDOW > duration:
        raise ValueError("Há notas demasiado perto do fim da música.")
    return data, notes, duration


class Session:
    def __init__(self, notes):
        self.notes = notes
        self.score = self.combo = self.max_combo = self.misses = self.hits = 0
        self.quality = 0.0
        self.health = 0.6
        self.feedback = "VAMOS A ISSO!"
        self.feedback_until = 0.0
        self.last_delta = None
        self.last_missed_lanes = []

    def wrong_press(self, song_time):
        self.combo = 0
        self.misses += 1
        self.score -= 10
        self.health = max(0.0, self.health - 0.025)
        self.feedback = "ERRO!"
        self.feedback_until = song_time + 0.55
        self.last_delta = None

    @property
    def accuracy(self):
        count = self.hits + self.misses
        return self.quality / count * 100 if count else 100.0

    def hit(self, lane, song_time):
        candidates = [n for n in self.notes if not n.resolved and n.side == "player" and n.lane == lane and abs(n.time - song_time) <= MISS_WINDOW + 1e-9]
        if not candidates:
            return None  # Teclas fora da janela não penalizam esta demo escolar.
        note = min(candidates, key=lambda n: abs(n.time - song_time))
        error = abs(note.time - song_time)
        for limit, label, points, quality in WINDOWS:
            if error <= limit + 1e-9:
                break
        note.resolved = True
        note.hit = True
        self.score += points
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.hits += 1
        self.quality += quality
        self.health = min(1.0, self.health + 0.025)
        self.feedback = label
        self.feedback_until = song_time + 0.55
        self.last_delta = (song_time - note.time) * 1000
        return note

    def advance(self, song_time):
        self.last_missed_lanes = []
        opponent = []
        for note in self.notes:
            if note.resolved:
                continue
            if note.side == "opponent" and note.time <= song_time:
                note.resolved = True
                opponent.append(note)
            elif note.side == "player" and song_time > note.time + MISS_WINDOW:
                self.last_missed_lanes.append(note.lane)
                note.resolved = True
                self.combo = 0
                self.misses += 1
                self.health = max(0.0, self.health - 0.045)
                self.feedback = "CONTINUA!"
                self.feedback_until = song_time + 0.55
                self.last_delta = None
        return opponent

    def advance_holds(self, song_time, held_lanes):
        """A hold earns one bonus, or one miss when released too early."""
        broken = []
        for note in self.notes:
            if note.side != "player" or not note.hit or not note.length or note.hold_done or note.hold_broken:
                continue
            if song_time < note.time:
                continue
            if note.lane not in held_lanes and song_time < note.time + note.length - 0.075:
                note.hold_broken = True
                broken.append(note.lane)
                self.combo = 0
                self.misses += 1
                self.health = max(0.0, self.health - 0.035)
                self.feedback = "SEGURA A TECLA!"
                self.feedback_until = song_time + 0.55
            elif song_time >= note.time + note.length - 0.075:
                note.hold_done = True
                self.score += 100
        return broken
