import importlib.util
from pathlib import Path
import unittest


@unittest.skipUnless(importlib.util.find_spec("pygame"), "Pygame necessário para testar o desenho")
class ArrowRenderingTests(unittest.TestCase):
    def test_left_and_right_arrowheads_match_the_controls(self):
        import pygame
        from rapfriends.visuals import Painter
        canvas = pygame.Surface((96, 96))
        painter = Painter(canvas, Path(__file__).resolve().parents[1])
        color = (212, 246, 98)
        for lane, head_x, stem_x in ((0, 43, 53), (3, 53, 43)):
            canvas.fill((0, 0, 0))
            painter.arrow(48, 48, lane, color)
            self.assertEqual(tuple(canvas.get_at((head_x, 63)))[:3], color)
            self.assertEqual(tuple(canvas.get_at((stem_x, 63)))[:3], (0, 0, 0))
