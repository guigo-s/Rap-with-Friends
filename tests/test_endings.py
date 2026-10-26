import importlib.util
from pathlib import Path
import tempfile
import unittest

from rapfriends.audio import ending_pcm


class EndingAudioTests(unittest.TestCase):
    def test_original_cues_have_valid_pcm_lengths_and_silence_tail(self):
        for kind, seconds in (("death", 0.7), ("gameover", 4), ("victory", 1.1)):
            pcm = ending_pcm(kind, 8000, 2)
            self.assertEqual(len(pcm), round(seconds * 8000) * 4)
            self.assertTrue(any(pcm))
            self.assertEqual(pcm[-4:], b"\0\0\0\0")


@unittest.skipUnless(importlib.util.find_spec("pygame"), "Pygame necessário")
class EndingGameTests(unittest.TestCase):
    def test_wrong_press_at_zero_life_goes_to_death_without_saving_score(self):
        import pygame as pg
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            with tempfile.TemporaryDirectory() as folder:
                game.save_path = Path(folder) / "progress.json"
                game.state, game.song_time = "play", 1.0
                game.meta = {"title": "Test"}
                game.session = Session([Note(10, 0, "player")])
                game.session.health = 0.01
                game.session.score = 900
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_d))
                self.assertEqual(game.state, "gameover")
                self.assertFalse(game.pressed_keys)
                self.assertFalse(game.records)
                self.assertFalse(game.save_path.exists())
                game.screen_started -= 1
                game.render()
                self.assertEqual(len(game.buttons), 2)
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
                self.assertEqual(game.state, "songs")
        finally:
            game.stop_music()

    def test_death_from_missed_notes_works_with_ghost_tapping_and_retries_same_song(self):
        import pygame as pg
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            game.open_extras()
            game.song_index = 1
            game.start()
            game.ghost_tapping = True
            game.session = Session([Note(0.2, 0, "player")])
            game.session.health = 0.01
            game.music_started = True
            game.update(game.origin + 1)
            self.assertEqual(game.state, "gameover")
            self.assertEqual(game.session.misses, 1)
            game.screen_started -= 1
            game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
            self.assertEqual(game.state, "play")
            self.assertEqual(game.song["id"], "expurgation")
            self.assertTrue(game.extra_mode)
            self.assertGreater(game.session.health, 0)
        finally:
            game.stop_music()

    def test_surviving_completion_saves_result_and_returns_to_same_play_selection(self):
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            game.menu_action(0)
            game.start()
            game.session = Session([Note(1, 0, "player")])
            game.session.hit(0, 1)
            game.finish()
            self.assertEqual(game.state, "result")
            self.assertEqual(game.records[game.record_key], game.session.score)
            game.screen_started -= 1
            game.render()
            game.result_action()
            self.assertEqual(game.song["id"], "headache")
            self.assertEqual(game.state, "songs")
        finally:
            game.stop_music()
