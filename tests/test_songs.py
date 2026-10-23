import json
from pathlib import Path
import unittest

from rapfriends.model import Note, Session, load_chart
from tools.import_fnf import convert

ROOT = Path(__file__).resolve().parents[1]


class SongTests(unittest.TestCase):
    def test_garcello_difficulties_preserve_the_source_normal_and_hard_notes(self):
        import hashlib
        for song in ("headache", "nerves", "release"):
            for rwf, fnf in (("easy", "normal"), ("normal", "hard")):
                filename = f"{song}{'-easy' if rwf == 'easy' else ''}.json"
                meta, notes, duration = load_chart(ROOT / "charts" / filename, rwf == "easy")
                source = ROOT / meta["source_file"]
                self.assertEqual(meta["source_difficulty"], fnf)
                # Git for Windows may check out LF as CRLF; JSON content is unchanged.
                normalized = source.read_text(encoding="utf-8").encode("utf-8")
                self.assertEqual(hashlib.sha256(normalized).hexdigest(), meta["source_sha256"])
                converted = convert(json.loads(source.read_text()), song, duration, rwf)
                self.assertEqual(meta["notes"], converted["notes"])
                self.assertEqual(len(notes), len(converted["notes"]))
                for actual, expected in zip(notes, converted["notes"]):
                    self.assertAlmostEqual(actual.time, expected["beat"] * 60 / meta["bpm"], places=7)
                    self.assertEqual((actual.lane, actual.side, actual.length), (expected["lane"], expected["side"], expected["length"]))

    def test_ogg_starts_with_vorbis_audio_not_an_embedded_cover_video(self):
        for name in ("headache", "nerves", "release", "lobby"):
            with self.subTest(song=name), (ROOT / "assets/music" / f"{name}.ogg").open("rb") as audio:
                header = audio.read(27)
                self.assertEqual(header[:4], b"OggS")
                audio.read(header[26])  # Ogg page segment table.
                self.assertEqual(audio.read(7), b"\x01vorbis")

    def test_catalog_audio_and_charts_are_complete(self):
        catalog = json.loads((ROOT / "charts/catalog.json").read_text())
        self.assertEqual([s["id"] for s in catalog[:3]], ["headache", "nerves", "release"])
        catalog += json.loads((ROOT / "charts/bonus-catalog.json").read_text())
        for song in catalog:
            for difficulty in ("easy", "normal"):
                with self.subTest(song=song["id"], difficulty=difficulty):
                    meta, notes, duration = load_chart(ROOT / "charts" / song[difficulty], difficulty == "easy")
                    self.assertTrue((ROOT / "assets" / meta["audio"]).is_file())
                    self.assertGreater(duration, 30)
                    self.assertEqual({n.side for n in notes}, {"player", "opponent"})
                    session = Session(notes)
                    for note in notes:
                        session.advance(note.time)
                        session.advance_holds(note.time, set(range(4)))
                        if note.side == "player":
                            self.assertIsNotNone(session.hit(note.lane, note.time))
                    session.advance_holds(duration, set(range(4)))
                    session.advance(duration + 1)
                    self.assertEqual(session.accuracy, 100)
                    self.assertTrue(all(n.hold_done for n in notes if n.side == "player" and n.length))

    def test_sustain_bonus_is_awarded_once(self):
        session = Session([Note(1, 0, "player", length=1)])
        session.hit(0, 1)
        session.advance_holds(1.5, {0})
        self.assertEqual(session.score, 350)
        session.advance_holds(2, {0})
        session.advance_holds(3, set())
        self.assertEqual(session.score, 450)
        self.assertEqual(session.misses, 0)

    def test_early_release_counts_one_failure(self):
        session = Session([Note(1, 0, "player", length=1)])
        session.hit(0, 1)
        for now in (1.5, 1.7, 2.5):
            session.advance_holds(now, set())
        self.assertEqual(session.misses, 1)
        self.assertEqual(session.combo, 0)
        self.assertEqual(session.score, 350)

    def test_missing_hold_head_cannot_earn_bonus_or_duplicate_miss(self):
        session = Session([Note(1, 0, "player", length=1)])
        session.advance(1.2)
        session.advance_holds(3, {0})
        self.assertEqual((session.misses, session.score), (1, 0))

    def test_fnf_sides_times_and_duplicate_sustains(self):
        data = {"song": {"bpm": 120, "song": "Test", "notes": [
            {"mustHitSection": False, "sectionNotes": [[1000, 0, 250], [1000, 4, 0], [1000, 4, 500]]},
            {"mustHitSection": True, "sectionNotes": [[2000, 1, 0], [2000, 5, 0]]},
        ]}}
        chart = convert(data, "test", 4)
        self.assertEqual(len(chart["notes"]), 4)
        heads = {(n["beat"], n["lane"], n["side"]): n["length"] for n in chart["notes"]}
        self.assertEqual(heads[2, 0, "player"], 0.5)
        self.assertIn((4, 1, "opponent"), heads)
        self.assertIn((4, 1, "player"), heads)
