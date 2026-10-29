import json
from pathlib import Path
import tempfile
import unittest
import wave

from rapfriends.audio import generate_lobby, LOBBY_BPM
from rapfriends.model import Note, Session, load_chart

ROOT = Path(__file__).resolve().parents[1]


class RhythmTests(unittest.TestCase):
    def test_judgement_boundaries(self):
        for error, score in ((0, 350), (0.045, 350), (0.046, 200), (0.09, 200), (0.091, 100), (0.15, 100)):
            for direction in (-1, 1):
                with self.subTest(error=error, direction=direction):
                    session = Session([Note(1, 0, "player")])
                    self.assertIsNotNone(session.hit(0, 1 + error * direction))
                    self.assertEqual(session.score, score)

    def test_wrong_key_and_duplicate_hit(self):
        session = Session([Note(1, 0, "player")])
        self.assertIsNone(session.hit(1, 1))
        self.assertIsNotNone(session.hit(0, 1))
        self.assertIsNone(session.hit(0, 1))
        self.assertEqual(session.hits, 1)

    def test_miss_breaks_combo_once(self):
        session = Session([Note(1, 0, "player"), Note(2, 1, "player")])
        session.hit(0, 1)
        session.advance(2.16)
        session.advance(4)
        self.assertEqual((session.misses, session.combo, session.max_combo), (1, 0, 1))
        self.assertEqual(session.accuracy, 50)

    def test_opponent_does_not_affect_accuracy(self):
        session = Session([Note(1, 0, "opponent")])
        self.assertEqual(len(session.advance(1)), 1)
        self.assertEqual(session.misses, 0)

    def test_easy_filter_keeps_whole_beats_without_changing_note_times(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "chart.json"
            path.write_text(json.dumps({"bpm": 120, "beats": 10, "duration": 5, "notes": [
                {"beat": beat, "lane": lane, "side": "player"}
                for beat, lane in ((1, 0), (1.5, 1), (2, 2), (2.5, 3))]}))
            _, normal, _ = load_chart(path)
            _, easy, duration = load_chart(path, True)
            self.assertEqual([n.time for n in normal], [0.5, 0.75, 1, 1.25])
            self.assertEqual([n.time for n in easy], [0.5, 1])
            session = Session(easy)
            for note in easy:
                session.hit(note.lane, note.time)
            session.advance(duration + 1)
            self.assertEqual(session.accuracy, 100)

    def test_invalid_chart_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "chart.json"
            for invalid in ({"beat": -1, "lane": 0, "side": "player"}, {"beat": 1, "lane": 4, "side": "player"}):
                path.write_text(json.dumps({"bpm": 112, "beats": 16, "notes": [invalid]}))
                with self.assertRaises(ValueError):
                    load_chart(path)

    def test_generated_audio_format_and_duration(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "lobby.wav"
            generate_lobby(path, rate=8000)
            with wave.open(str(path)) as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getsampwidth(), 2)
                self.assertEqual(audio.getframerate(), 8000)
                self.assertAlmostEqual(audio.getnframes() / audio.getframerate(), 64 * 60 / LOBBY_BPM, places=3)
                self.assertTrue(any(audio.readframes(audio.getnframes())))


if __name__ == "__main__":
    unittest.main()
