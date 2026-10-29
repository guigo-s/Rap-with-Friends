import hashlib
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from rapfriends.model import load_chart
from tools.import_fnf import convert
from tools.prepare_weeks import TRACKS

ROOT = Path(__file__).resolve().parents[1]


class WeekTests(unittest.TestCase):
    def test_regular_catalog_contains_the_two_full_weeks_and_no_demo(self):
        catalog = json.loads((ROOT / 'charts/catalog.json').read_text())
        self.assertEqual([s['id'] for s in catalog], ['headache', 'nerves', 'release'] + [s['id'] for s in TRACKS])
        self.assertFalse((ROOT / 'assets/demo.wav').exists())
        self.assertFalse((ROOT / 'charts/primeiro_encontro.json').exists())

    def test_normal_and_hard_source_notes_stems_and_sustains_are_preserved(self):
        catalog = {s['id']: s for s in json.loads((ROOT / 'charts/catalog.json').read_text())}
        for entry in TRACKS:
            for mode, original in (('easy', 'normal'), ('normal', 'hard')):
                meta, notes, duration = load_chart(ROOT / 'charts' / catalog[entry['id']][mode], mode == 'easy')
                source = (ROOT / meta['source_file']).read_text(encoding='utf-8')
                self.assertEqual(hashlib.sha256(source.encode()).hexdigest(), meta['source_sha256'])
                self.assertEqual(meta['source_difficulty'], original)
                expected = convert(json.loads(source), entry['id'], duration, mode)
                self.assertEqual(meta['notes'], expected['notes'])
                self.assertEqual(len(notes), len(expected['notes']))
                self.assertEqual({n.side for n in notes}, {'player', 'opponent'})
                with (ROOT / 'assets' / meta['audio']).open('rb') as audio:
                    header = audio.read(27)
                    self.assertEqual(header[:4], b'OggS')
                    audio.read(header[26])
                    self.assertEqual(audio.read(7), b'\x01vorbis')

    def test_desktop_shortcut_uses_a_valid_multisize_player_icon(self):
        import struct
        icon = (ROOT / 'assets/ui/game.ico').read_bytes()
        reserved, kind, count = struct.unpack_from('<HHH', icon)
        self.assertEqual((reserved, kind), (0, 1))
        sizes = {icon[6 + i * 16] or 256 for i in range(count)}
        self.assertTrue({16, 32, 48, 256} <= sizes)
        script = (ROOT / 'tools/windows.ps1').read_text()
        self.assertIn('$shortcut.IconLocation', script)
        self.assertIn('assets\\ui\\game.ico', script)


@unittest.skipUnless(importlib.util.find_spec('pygame'), 'Pygame necessário')
class PortugueseInterfaceTests(unittest.TestCase):
    def test_interface_labels_are_portuguese_and_render_correctly(self):
        import pygame as pg
        from main import Game
        from tools.export_previews import prepare
        game = Game(testing=True)
        labels = []
        try:
            with patch.object(game.draw, 'funk_text', wraps=game.draw.funk_text) as lettering, patch.object(game.draw, 'text', wraps=game.draw.text) as text, patch.object(game.draw, 'hud_text', wraps=game.draw.hud_text) as hud:
                for state in ('menu', 'songs', 'help', 'controls'):
                    game.state = state
                    game.render()
                game.start();game.pause();game.render();game.pause()
                game.die();game.screen_started -= 1;game.render()
                prepare(game, 'headache', 0)
                prepare(game, 'headache', game.duration - 0.01)
                game.finish();game.render()
                for mock in (lettering, text, hud):
                    labels += [str(call.args[0]) for call in mock.call_args_list]
            for expected in ('JOGAR', 'OPÇÕES', 'CONTROLES', 'VELOCIDADE', 'IGNORAR TECLAS VAZIAS', 'CONTINUAR', 'TENTAR DE NOVO?', 'RESULTADOS', 'PONTUAÇÃO'):
                self.assertIn(expected, labels)
            for old in ('PLAY', 'OPTIONS', 'CONTROLS', 'RESUME', 'RETRY?', 'RESULTS', 'PERSONAL BEST', 'SCORE'):
                self.assertNotIn(old, labels)
            self.assertEqual(game.key_label(0), 'A / ESQ.')
            self.assertEqual(pg.display.get_caption()[0], 'Rap with Friends')
        finally:
            game.stop_music()
