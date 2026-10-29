"""Navigation regressions for Play, keyboard pause, preview audio and transitions."""
import importlib.util
from unittest import TestCase, skipUnless
from unittest.mock import patch


@skipUnless(importlib.util.find_spec('pygame'), 'Pygame necessário')
class InterfaceTests(TestCase):
    def setUp(self):
        import pygame as pg
        from main import Game
        self.pg = pg
        self.game = Game(testing=True)

    def tearDown(self):
        self.game.stop_music()

    def key(self, key):
        self.game.event(self.pg.event.Event(self.pg.KEYDOWN, key=key))

    def test_menu_contains_only_play_and_options_and_wraps(self):
        g, pg = self.game, self.pg
        g.render()
        self.assertEqual(len(g.buttons), 2)
        self.key(pg.K_UP)
        self.assertEqual(g.selected, 1)
        self.key(pg.K_RETURN)
        self.assertEqual(g.state, 'help')
        self.key(pg.K_ESCAPE)
        g.selected = 0
        self.key(pg.K_RETURN)
        self.assertEqual(g.state, 'songs')
        self.assertIs(g.catalog, g.regular_catalog)

    def test_list_can_reach_and_start_last_song_without_auto_start(self):
        g, pg = self.game, self.pg
        g.menu_action(0)
        self.key(pg.K_UP)
        self.assertEqual(g.song_index, len(g.catalog) - 1)
        self.assertEqual(g.state, 'songs')
        g.render()
        self.key(pg.K_RETURN)
        self.assertEqual(g.state, 'play')
        self.assertEqual(g.song['id'], 'genocide')

    def test_mouse_selects_then_starts_and_scroll_wheel_navigates(self):
        g, pg = self.game, self.pg
        g.menu_action(0)
        g.choose_song(1)
        self.assertEqual(g.state, 'songs')
        g.choose_song(1)
        self.assertEqual(g.state, 'play')
        g.return_to_play()
        g.event(pg.event.Event(pg.MOUSEWHEEL, y=-1))
        self.assertEqual(g.song_index, 2)
        self.assertEqual(g.state, 'songs')

    def test_pause_keyboard_restart_and_exit_preserve_selected_catalog(self):
        g, pg = self.game, self.pg
        g.open_extras()
        g.song_index = 3
        g.start()
        self.key(pg.K_ESCAPE)
        self.key(pg.K_DOWN)
        self.key(pg.K_RETURN)
        self.assertEqual(g.state, 'play')
        self.assertEqual(g.song['id'], 'powerdown')
        self.key(pg.K_ESCAPE)
        self.key(pg.K_UP)
        self.key(pg.K_RETURN)
        self.assertEqual(g.state, 'extras')
        self.assertEqual(g.song_index, 3)
        self.assertFalse(g.pressed_keys)

    def test_preview_mutes_lobby_and_navigation_stops_track(self):
        g, pg = self.game, self.pg
        g.menu_action(0)
        self.key(pg.K_SPACE)
        self.assertTrue(g.previewing)
        self.assertTrue(pg.mixer.music.get_busy())
        self.assertEqual(g.state, 'songs')
        self.key(pg.K_DOWN)
        self.assertFalse(g.previewing)
        self.assertFalse(pg.mixer.music.get_busy())
        self.assertEqual(g.song_index, 1)
        self.key(pg.K_SPACE)
        self.key(pg.K_RETURN)
        self.assertFalse(g.previewing)
        self.assertEqual(g.state, 'play')

    def test_confirm_transition_is_nonblocking_and_runs_once(self):
        g, pg = self.game, self.pg
        g.testing = False
        g.audio_ok = False
        calls = []
        with patch('rapfriends.jogo.time.perf_counter', return_value=10):
            g.activate_ui(lambda: calls.append('done'))
            self.key(pg.K_DOWN)
            g.update()
            self.assertEqual(g.selected, 0)
            self.assertFalse(calls)
            g.render()
        with patch('rapfriends.jogo.time.perf_counter', return_value=10.25):
            g.update()
            g.update()
        self.assertEqual(calls, ['done'])
        self.assertIsNone(g.ui_transition)

    def test_demo_fonts_fall_back_for_accents_and_missing_logo_glyphs(self):
        d = self.game.draw
        self.assertIs(d.art_font(40, 'menu', 'FÁCIL'), d.font(40, True, True))
        self.assertIs(d.art_font(40, 'logo', 'SCORE 100!'), d.font(40, True, True))
        self.assertIsNot(d.art_font(40, 'menu', 'PLAY'), d.font(40, True, True))
        self.assertIsNot(d.art_font(40, 'logo', 'FRIENDS'), d.font(40, True, True))
