import importlib.util
from pathlib import Path
import unittest
import tempfile


@unittest.skipUnless(importlib.util.find_spec("pygame"), "Pygame necessário para testar o desenho")
class ArrowRenderingTests(unittest.TestCase):
    def test_ghost_tapping_option_persists_and_only_ignores_empty_presses(self):
        import pygame as pg
        import json
        from unittest.mock import patch
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            self.assertFalse(game.ghost_tapping)
            with tempfile.TemporaryDirectory() as folder:
                game.save_path = Path(folder) / "progress.json"
                game.state, game.option_selected = "help", 6
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
                self.assertTrue(game.ghost_tapping)
                self.assertTrue(json.loads(game.save_path.read_text())["ghost_tapping"])
                with patch("main.data_directory", return_value=Path(folder)):
                    restored = Game()
                self.assertTrue(restored.ghost_tapping)
                restored.stop_music()
                game.state, game.song_time = "play", 1.0
                game.session = Session([Note(1, 0, "player"), Note(2, 1, "player")])
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_d))
                self.assertEqual((game.session.misses, game.session.score), (0, 0))
                self.assertIsNone(game.poses["player"][0])
                self.assertFalse(game.splashes)
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_a))
                self.assertEqual(game.session.hits, 1)
                game.session.advance(2.2)
                self.assertEqual(game.session.misses, 1)
                game.ghost_tapping = False
                game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_d))
                self.assertEqual(game.session.misses, 2)
                self.assertEqual(game.player_miss[0], 3)
        finally:
            game.stop_music()

    def test_opponent_poses_and_three_health_states_use_the_new_art(self):
        import pygame
        from unittest.mock import patch
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((1280, 720), pygame.SRCALPHA)
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        for lane, state in ((None, "idle"), (0, "left"), (1, "down"), (2, "up"), (3, "right")):
            self.assertEqual(len(painter.sprites["opponent", state]), 1)
            canvas.fill((0, 0, 0, 0))
            painter.character("opponent", 300, 600, 0.5, lane)
            self.assertEqual(canvas.get_bounding_rect().bottom, 600)
        for who in ("opponent", "player"):
            for health, state in ((0, "losing"), (0.25, "losing"), (0.251, "near_losing"),
                                  (0.499, "near_losing"), (0.5, "normal"), (1, "normal")):
                with patch("rapfriends.visuals.pg.transform.smoothscale", wraps=pygame.transform.smoothscale) as scale:
                    painter.health_icon(who, 500, 637, health, 0.5)
                    self.assertIs(scale.call_args.args[0], painter.icons[who, state])
        with patch.object(painter, "health_icon") as icon:
            painter.health_bar(0.8, 0.5)
            self.assertAlmostEqual(icon.call_args_list[0].args[3], 0.2)
            self.assertAlmostEqual(icon.call_args_list[1].args[3], 0.8)

    def test_empty_press_uses_miss_frames_and_never_singing_or_splash(self):
        import pygame
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            game.state, game.song_time = "play", 1.0
            game.session = Session([Note(10, 1, "player")])
            game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
            self.assertEqual(game.player_miss[0], 0)
            self.assertEqual(game.session.misses, 1)
            self.assertEqual(game.poses["player"][0], None)
            self.assertFalse(game.splashes)
            for state in ("miss_left", "miss_down", "miss_up", "miss_right"):
                self.assertEqual(len(game.draw.sprites["player", state]), 2)
            game.draw.character("player", 600, 600, 0, lane=0, miss=True)
            self.assertEqual(game.draw.animation_state["player"][0], "miss_left")
        finally:
            game.stop_music()

    def test_gameplay_hud_has_only_timer_health_score_and_key_labels(self):
        from unittest.mock import patch
        from main import Game
        game = Game(testing=True)
        try:
            game.start()
            game.song_time = 12.8
            with patch.object(game.draw, "text", wraps=game.draw.text) as text, patch.object(game.draw, "hud_text", wraps=game.draw.hud_text) as hud:
                game.render()
            plain = [str(c.args[0]) for c in text.call_args_list]
            outlined = [str(c.args[0]) for c in hud.call_args_list]
            self.assertTrue(any(v.startswith("0:12 /") for v in outlined))
            self.assertTrue(any(v.startswith("Score:") for v in outlined))
            self.assertFalse(any("BYTE" in v or "NOVA" in v or "BPM" in v or "HEADACHE" in v for v in plain + outlined))
        finally:
            game.stop_music()

    def test_speed_is_saved_without_changing_chart_times(self):
        import pygame
        import json
        from main import Game
        game = Game(testing=True)
        try:
            game.start()
            times = [(n.time, n.length) for n in game.session.notes]
            with tempfile.TemporaryDirectory() as folder:
                game.save_path = Path(folder) / "progress.json"
                game.adjust_scroll_speed(0.5)
                self.assertEqual(game.scroll_speed, 2.3)
                self.assertEqual(json.loads(game.save_path.read_text())["scroll_speed"], 2.3)
                self.assertEqual(times, [(n.time, n.length) for n in game.session.notes])
                self.assertAlmostEqual(game.note_speed, 782)
                game.adjust_scroll_speed(99)
                self.assertEqual(game.scroll_speed, 4.0)
        finally:
            game.stop_music()

    def test_held_keys_do_not_expire_or_auto_hit_repeated_notes(self):
        import pygame
        from main import Game
        from rapfriends.model import Session, Note
        game = Game(testing=True)
        try:
            game.state = "play"
            game.session = Session([Note(1, 0, "player", length=0.5), Note(2, 0, "player")])
            game.origin, game.duration, game.music_started = 100, 999, True
            game.song_time = 1
            game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a))
            self.assertTrue(game.session.notes[0].hit)
            self.assertEqual(len(game.splashes), 1)
            game.song_time = 2
            game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, repeat=True))
            self.assertFalse(game.session.notes[1].hit)
            game.update(160)
            self.assertEqual(game.held_lanes, {0})
            self.assertLessEqual(game.poses["player"][1], game.song_time)
            game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d))
            self.assertEqual(game.held_lanes, {0, 3})
            game.event(pygame.event.Event(pygame.KEYUP, key=pygame.K_a))
            self.assertEqual(game.held_lanes, {3})
            game.pause()
            self.assertFalse(game.held_lanes)
        finally:
            game.stop_music()

    def test_crowd_bounces_but_empty_stage_is_stable_and_splash_expires(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((1280, 720), pygame.SRCALPHA)
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        self.assertIsNotNone(painter.crowd_layer)
        images = {}
        for crowd in ("crowd", "empty"):
            frames = []
            for beat in (0, 0.5):
                painter.stage(beat, audience=crowd)
                frames.append(pygame.image.tobytes(canvas, "RGB"))
            images[crowd] = frames
        self.assertNotEqual(*images["crowd"])
        self.assertEqual(*images["empty"])
        for age, visible in ((0.05, True), (0.4, False)):
            canvas.fill((0, 0, 0, 0))
            painter.note_splash(640, 125, 0, age)
            self.assertEqual(canvas.get_bounding_rect().width > 0, visible)
    def test_rebinding_is_saved_reloaded_and_used_for_gameplay(self):
        import pygame
        from unittest.mock import patch
        from main import Game
        game = Game(testing=True)
        try:
            with tempfile.TemporaryDirectory() as folder:
                game.save_path = Path(folder) / "progress.json"
                game.state = "controls"
                game.begin_binding(0, 0)
                game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_z))
                self.assertFalse(game.capturing_key)
                self.assertEqual(game.keymap[pygame.K_z], 0)
                game.start()
                note = next(n for n in game.session.notes if n.side == "player" and n.lane == 0)
                game.song_time = note.time
                game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_z))
                self.assertTrue(note.hit)
                self.assertIn(0, game.held_lanes)
                game.event(pygame.event.Event(pygame.KEYUP, key=pygame.K_z))
                self.assertNotIn(0, game.held_lanes)
                with patch("main.data_directory", return_value=Path(folder)):
                    restored = Game(testing=False)
                self.assertEqual(restored.bindings, game.bindings)
                restored.stop_music()
        finally:
            game.stop_music()

    def test_character_bounces_down_on_beat_with_feet_planted(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((400, 400), pygame.SRCALPHA)
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        for who in ("player", "opponent"):
            bounds = []
            for beat in (0, 0.5, 1):
                canvas.fill((0, 0, 0, 0))
                painter.character(who, 200, 380, beat)
                bounds.append(canvas.get_bounding_rect())
            if who == "opponent":
                self.assertGreater(bounds[0].top, bounds[1].top)
            else:
                self.assertEqual(bounds[0].top, bounds[1].top)
            self.assertEqual(bounds[0].top, bounds[2].top)
            self.assertEqual({b.bottom for b in bounds}, {380})

    def test_artist_stages_and_all_player_poses_are_available(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((1280, 720))
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        self.assertEqual(set(painter.park_stages), {"crowd", "empty"})
        for state in ("idle", "left", "down", "up", "right"):
            self.assertIn(("player", state), painter.sprites)
            frames = painter.sprites["player", state]
            self.assertEqual(len(frames), 1 if state == "idle" else 2)
            if state == "idle":
                continue
            self.assertNotEqual(pygame.image.tobytes(frames[0], "RGBA"),
                                pygame.image.tobytes(frames[1], "RGBA"))
            self.assertEqual(frames[0].get_bounding_rect().bottom,
                             frames[1].get_bounding_rect().bottom)
        images = []
        for audience in ("crowd", "empty"):
            painter.stage(0, audience=audience)
            images.append(pygame.image.tobytes(canvas, "RGB"))
            self.assertEqual(canvas.get_at((640, 710)), painter.park_stages[audience].get_at((640, 710)))
        self.assertNotEqual(images[0], images[1])

    def test_c_switches_audience_without_affecting_play_and_saves_choice(self):
        import pygame
        import json
        from main import Game
        game = Game(testing=True)
        try:
            with tempfile.TemporaryDirectory() as folder:
                game.save_path = Path(folder) / "progress.json"
                game.state = "play"
                game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c))
                self.assertEqual(game.audience, "empty")
                self.assertEqual(game.state, "play")
                self.assertEqual(json.loads(game.save_path.read_text())["audience"], "empty")
                game.event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_c))
                self.assertEqual(game.audience, "crowd")
        finally:
            game.stop_music()

    def test_both_health_icons_pop_on_the_beat_and_relax_between_beats(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((128, 128), pygame.SRCALPHA)
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        for who, health in (("opponent", 0.8), ("player", 0.1), ("player", 0.8)):
            widths = []
            for beat in (0, 0.5, 1):
                canvas.fill((0, 0, 0, 0))
                painter.health_icon(who, 64, 64, health, beat)
                widths.append(canvas.get_bounding_rect().width)
            self.assertGreater(widths[0], widths[1])
            self.assertEqual(widths[0], widths[2])

    def test_left_and_right_arrowheads_match_the_controls(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((96, 96))
        with tempfile.TemporaryDirectory() as folder:
            painter = Painter(canvas, Path(folder))
        color = (212, 246, 98)
        for lane, head_x, stem_x in ((0, 43, 53), (3, 53, 43)):
            canvas.fill((0, 0, 0))
            painter.arrow(48, 48, lane, color)
            self.assertEqual(tuple(canvas.get_at((head_x, 63)))[:3], color)
            self.assertEqual(tuple(canvas.get_at((stem_x, 63)))[:3], (0, 0, 0))

    def test_artist_skin_rotation_transparency_and_palette(self):
        import pygame
        from rapfriends.visuals import Painter, LANES
        painter = Painter(pygame.Surface((128, 128)), Path(__file__).resolve().parents[1])
        self.assertEqual(set(painter.arrow_images), set(range(4)))
        for lane, art in painter.arrow_images.items():
            w, h = art.get_size()
            self.assertEqual(w > h, lane in (0, 3))
            center = art.get_at((w // 2, h // 2))
            for value, expected in zip(center[:3], LANES[lane]):
                self.assertLess(abs(value - expected), 35)
            painter.s.fill((0, 0, 0))
            painter.arrow(64, 64, lane, LANES[lane])
            self.assertEqual(tuple(painter.s.get_at((37, 37)))[:3], (0, 0, 0))
        self.assertIn(("player", "losing"), painter.icons)
        painter.health_icon("player", 64, 64, 0.1, 0)

    def test_background_key_preserves_enclosed_black_details(self):
        import pygame
        from rapfriends.visuals import Painter
        with tempfile.TemporaryDirectory() as folder:
            image = pygame.Surface((40, 40), pygame.SRCALPHA)
            image.fill((0, 0, 0, 255))
            pygame.draw.rect(image, (220, 120, 100, 255), (5, 5, 30, 30))
            pygame.draw.circle(image, (0, 0, 0, 255), (20, 20), 4)
            path = Path(folder) / "icon.jpg"
            pygame.image.save(image, str(path))
            art = Painter.load_art(path, None, {"background": "edge-black", "black_threshold": 22})
            self.assertLess(art.get_width(), 40)
            center = art.get_at((art.get_width() // 2, art.get_height() // 2))
            self.assertEqual(center.a, 255)
            self.assertLess(max(center[:3]), 20)

    def test_character_uses_frame_folder_and_static_pose_fallback(self):
        import pygame
        from rapfriends.visuals import Painter
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            idle = root / "assets/characters/opponent/idle"
            idle.mkdir(parents=True)
            for number, color in ((1, (255, 0, 0, 255)), (2, (0, 255, 0, 255))):
                frame = pygame.Surface((64, 64), pygame.SRCALPHA)
                frame.fill(color)
                pygame.image.save(frame, str(idle / f"{number:02d}.png"))
            canvas = pygame.Surface((320, 320))
            painter = Painter(canvas, root)
            painter.character("opponent", 160, 299, 0)
            red = canvas.get_at((160, 200))
            self.assertGreater(red.r, 240)
            self.assertLess(max(red.g, red.b), 5)
            painter.character("opponent", 160, 299, 0.3)
            green = canvas.get_at((160, 200))
            self.assertGreater(green.g, 240)
            self.assertLess(max(green.r, green.b), 5)
            painter.character("opponent", 160, 299, 0.4, lane=0)
            self.assertEqual(len(painter.sprites["opponent", "idle"]), 2)
