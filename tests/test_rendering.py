import importlib.util
from pathlib import Path
import unittest
import tempfile


@unittest.skipUnless(importlib.util.find_spec("pygame"), "Pygame necessário para testar o desenho")
class ArrowRenderingTests(unittest.TestCase):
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
            self.assertGreater(bounds[0].top, bounds[1].top)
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
            idle = root / "assets/characters/player/idle"
            idle.mkdir(parents=True)
            for number, color in ((1, (255, 0, 0, 255)), (2, (0, 255, 0, 255))):
                frame = pygame.Surface((64, 64), pygame.SRCALPHA)
                frame.fill(color)
                pygame.image.save(frame, str(idle / f"{number:02d}.png"))
            canvas = pygame.Surface((320, 320))
            painter = Painter(canvas, root)
            painter.character("player", 160, 299, 0)
            red = canvas.get_at((160, 200))
            self.assertGreater(red.r, 240)
            self.assertLess(max(red.g, red.b), 5)
            painter.character("player", 160, 299, 0.3)
            green = canvas.get_at((160, 200))
            self.assertGreater(green.g, 240)
            self.assertLess(max(green.r, green.b), 5)
            painter.character("player", 160, 299, 0.4, lane=0)
            self.assertEqual(len(painter.sprites["player", "idle"]), 2)
