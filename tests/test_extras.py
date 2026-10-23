import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

from rapfriends.unlock import SequenceInput, SEQUENCE
from rapfriends.model import load_chart
from tools.prepare_bonus import TRACKS, convert_track

ROOT = Path(__file__).resolve().parents[1]


class SequenceTests(unittest.TestCase):
    def test_only_complete_sequence_unlocks_and_resets(self):
        code = SequenceInput()
        for direction in SEQUENCE[:-1]:
            self.assertFalse(code.feed(direction))
        self.assertTrue(code.feed(SEQUENCE[-1]))
        self.assertFalse(code.feed(SEQUENCE[-1]))

    def test_wrong_keys_repetition_and_overlapping_prefix(self):
        code = SequenceInput()
        code.feed("up")
        code.feed("up", repeat=True)
        for direction in SEQUENCE[2:]:
            self.assertFalse(code.feed(direction))
        code.reset()
        for direction in SEQUENCE[:4]:
            code.feed(direction)
        code.feed(None)
        for direction in SEQUENCE[4:]:
            self.assertFalse(code.feed(direction))
        code.feed("up")
        for direction in SEQUENCE:
            unlocked = code.feed(direction)
        self.assertTrue(unlocked)


class ExtraChartTests(unittest.TestCase):
    def test_bundled_charts_preserve_source_times_sides_and_sustains(self):
        catalog = json.loads((ROOT / "charts/bonus-catalog.json").read_text())
        self.assertEqual([s["id"] for s in catalog], [s["id"] for s in TRACKS])
        for song, entry in zip(catalog, TRACKS):
            for difficulty in entry["charts"]:
                data, notes, duration = load_chart(ROOT / "charts" / song[difficulty], difficulty == "easy")
                content = (ROOT / data["source_file"]).read_text(encoding="utf-8")
                self.assertEqual(hashlib.sha256(content.encode()).hexdigest(), data["source_sha256"])
                expected = convert_track(json.loads(content), entry, duration, difficulty)
                self.assertEqual(data["notes"], expected["notes"])
                self.assertEqual(len(notes), len(expected["notes"]))
                self.assertGreater(len(notes), 500)
                with (ROOT / "assets" / data["audio"]).open("rb") as audio:
                    header = audio.read(27)
                    self.assertEqual(header[:4], b"OggS")
                    audio.read(header[26])
                    self.assertEqual(audio.read(7), b"\x01vorbis")

    def test_hazard_notes_are_excluded_but_no_animation_notes_are_kept(self):
        data = {"strumLines": [{"type": 1, "notes": [
            {"time": 1000, "id": 0, "sLen": 500, "type": 0},
            {"time": 1500, "id": 1, "sLen": 0, "type": 1},
            {"time": 2000, "id": 2, "sLen": 0, "type": 2}]}],
            "noteTypes": ["Nota veneno", "No Animation"]}
        chart = convert_track(data, TRACKS[-1], 4)
        self.assertEqual([(n["lane"], n["length"], n["side"]) for n in chart["notes"]],
                         [(0, 0.5, "player"), (2, 0, "player")])


@unittest.skipUnless(importlib.util.find_spec("pygame"), "Pygame necessário")
class ExtraGameTests(unittest.TestCase):
    def test_hidden_entry_only_from_main_menu_and_no_freeplay_leak(self):
        import pygame as pg
        from main import Game
        game = Game(testing=True)
        keys = {"up": pg.K_UP, "down": pg.K_DOWN, "left": pg.K_LEFT, "right": pg.K_RIGHT}
        try:
            for direction in SEQUENCE[:-1]:
                game.event(pg.event.Event(pg.KEYDOWN, key=keys[direction]))
                self.assertEqual(game.state, "menu")
            game.event(pg.event.Event(pg.KEYDOWN, key=keys[SEQUENCE[-1]]))
            self.assertEqual(game.state, "extras")
            self.assertFalse(game.story_mode)
            self.assertEqual(len(game.catalog), 5)
            game.render()
            game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
            self.assertEqual(game.state, "menu")
            self.assertIs(game.catalog, game.regular_catalog)
            game.render()
            self.assertEqual(len(game.buttons), 3)
            game.menu_action(1)
            for direction in SEQUENCE:
                game.event(pg.event.Event(pg.KEYDOWN, key=keys[direction]))
            self.assertEqual(game.state, "songs")
            self.assertEqual(len(game.catalog), 4)
        finally:
            game.stop_music()

    def test_each_extra_track_loads_plays_pauses_and_returns_to_regular_menu(self):
        from main import Game
        game = Game(testing=True)
        try:
            game.open_extras()
            for i in range(len(game.catalog)):
                game.song_index = i
                game.start()
                self.assertEqual(game.state, "play", game.notice)
                self.assertGreater(game.duration, 140)
                game.update(game.origin)
                self.assertTrue(game.music_started)
                game.pause()
                self.assertEqual(game.state, "pause")
                game.pause()
                self.assertEqual(game.state, "play")
                game.stop_music()
            game.enter_menu()
            self.assertFalse(game.extra_mode)
            self.assertIs(game.catalog, game.regular_catalog)
            self.assertEqual(game.song_index, 0)
        finally:
            game.stop_music()
