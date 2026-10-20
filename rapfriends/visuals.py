"""Desenhos originais provisórios; PNGs da equipa podem substituí-los."""
import math
import pygame as pg

INK = (20, 23, 34)
PAPER = (245, 241, 224)
MUTED = (162, 166, 177)
CORAL = (255, 109, 95)
LIME = (212, 246, 98)
CYAN = (111, 218, 230)
PURPLE = (185, 159, 248)
LANES = (PURPLE, CYAN, LIME, CORAL)


class Painter:
    def __init__(self, surface, root):
        self.s = surface
        self.fonts = {}
        self.sprites = {}
        for who in ("player", "opponent"):
            for state in ("idle", "left", "down", "up", "right"):
                path = root / "assets" / "characters" / who / f"{state}.png"
                if path.exists():
                    sprite = pg.image.load(str(path)).convert_alpha()
                    sprite = pg.transform.smoothscale_by(sprite, min(245 / sprite.get_width(), 270 / sprite.get_height()))
                    self.sprites[who, state] = sprite

    def text(self, value, size, color, pos, anchor="topleft", bold=False):
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = pg.font.SysFont("segoeui,dejavusans,arial", size, bold=bold)
        image = self.fonts[key].render(str(value), True, color)
        rect = image.get_rect(**{anchor: pos})
        self.s.blit(image, rect)
        return rect

    def panel(self, rect, color, radius=18, border=None):
        pg.draw.rect(self.s, color, rect, border_radius=radius)
        if border:
            pg.draw.rect(self.s, border, rect, 1, border_radius=radius)

    def arrow(self, x, y, lane, color, scale=1.0, outline=False):
        points = [(-10, 23), (10, 23), (10, 0), (23, 0), (0, -24), (-23, 0), (-10, 0)]
        angle = (math.pi / 2, math.pi, 0, -math.pi / 2)[lane]
        c, s = math.cos(angle), math.sin(angle)
        vertices = [(round(x + (px * c - py * s) * scale), round(y + (px * s + py * c) * scale)) for px, py in points]
        pg.draw.polygon(self.s, color, vertices, 3 if outline else 0)
        if not outline:
            pg.draw.polygon(self.s, INK, vertices, 2)

    def background(self, t):
        self.s.fill(INK)
        for x in range(0, 1280, 48):
            for y in range(0, 720, 48):
                pg.draw.circle(self.s, (37, 40, 51), (x, y), 1)
        pg.draw.line(self.s, (43, 46, 57), (0, 666), (1280, 666))

    def character(self, who, x, y, beat, lane=None):
        bob = int(math.sin(beat * math.tau) * 5)
        state = ("left", "down", "up", "right")[lane] if lane is not None else "idle"
        sprite = self.sprites.get((who, state), self.sprites.get((who, "idle")))
        if sprite:
            self.s.blit(sprite, sprite.get_rect(midbottom=(x, y + bob)))
            return
        # Original mascots: a speaker robot and a student with headphones.
        pg.draw.ellipse(self.s, (11, 13, 20), (x - 78, y - 10, 156, 23))
        y += bob
        lean = (-9, 0, 0, 9)[lane] if lane is not None else 0
        color = CORAL if who == "opponent" else LIME
        for dx in (-30, 30):
            pg.draw.line(self.s, (67, 72, 94), (x + dx, y - 60), (x + dx * 1.2, y - 14), 19)
            self.panel((x + dx * 1.2 - 17, y - 24, 43, 20), PAPER, 6)
        self.panel((x - 55 + lean, y - 146, 110, 96), color, 24)
        pg.draw.line(self.s, INK, (x + lean, y - 126), (x + lean, y - 82), 4)
        for dx in (-1, 1):
            pg.draw.line(self.s, color, (x + dx * 48 + lean, y - 129), (x + dx * 78 + lean, y - 91 if dx == -1 else y - 155), 18)
        hx = x + lean
        if who == "opponent":
            self.panel((hx - 57, y - 246, 114, 100), PAPER, 21)
            self.panel((hx - 44, y - 230, 88, 50), INK, 12)
            for dx in (-23, 23):
                pg.draw.line(self.s, CYAN, (hx + dx - 7, y - 210), (hx + dx + 7, y - 210), 5)
            pg.draw.line(self.s, INK, (hx - 15, y - 162), (hx + 15, y - 162), 4)
            pg.draw.line(self.s, CORAL, (hx, y - 246), (hx + 9, y - 266), 5)
            pg.draw.circle(self.s, CORAL, (hx + 9, y - 268), 7)
        else:
            pg.draw.circle(self.s, (181, 118, 85), (hx, y - 196), 51)
            pg.draw.arc(self.s, PURPLE, (hx - 57, y - 260, 114, 116), 0, math.pi, 12)
            self.panel((hx - 58, y - 219, 18, 41), PURPLE, 8)
            self.panel((hx + 40, y - 219, 18, 41), PURPLE, 8)
            pg.draw.polygon(self.s, INK, [(hx - 44, y - 216), (hx - 35, y - 247), (hx + 26, y - 250), (hx + 47, y - 216), (hx + 10, y - 225), (hx - 13, y - 209)])
            for dx in (-18, 18):
                pg.draw.circle(self.s, INK, (hx + dx, y - 197), 4)
            pg.draw.arc(self.s, INK, (hx - 14, y - 191, 28, 20), math.pi, math.tau, 3)
        # Handheld microphone.
        pg.draw.line(self.s, PAPER, (hx + 77, y - 153), (hx + 87, y - 179), 8)
        pg.draw.circle(self.s, (57, 61, 77), (hx + 89, y - 185), 14)
        pg.draw.line(self.s, MUTED, (hx + 79, y - 189), (hx + 97, y - 182), 2)
