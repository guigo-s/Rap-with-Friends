"""Desenhos originais provisórios; PNGs da equipa podem substituí-los."""
import math
import json
import pygame as pg
from rapfriends.beat import metronome_motion
from rapfriends.motion import OpponentMotion

INK = (20, 23, 34)
PAPER = (245, 241, 224)
MUTED = (162, 166, 177)
CORAL = (255, 109, 95)
LIME = (212, 246, 98)
CYAN = (111, 218, 230)
PURPLE = (185, 159, 248)
LANES = ((255, 247, 205), (216, 208, 255), (72, 245, 218), (255, 111, 185))
HEALTH_RED = (255, 0, 0)
HEALTH_GREEN = (102, 255, 51)
HEALTH_ICON_SIZE = 92


class Painter:
    def __init__(self, surface, root):
        self.s = surface
        self.font_root = root / "assets" / "fonts"
        self.fonts = {}
        self.letter_cache = {}
        self.sprites = {}
        self.stages = {}
        self.park_stages = {}
        self.crowd_layer = None
        for audience in ("crowd", "empty"):
            path = root / "assets" / "stages" / f"park-{audience}.jpg"
            if path.exists():
                source = pg.image.load(str(path))
                # Fill the screen without stretching; retain the foreground lawn.
                scale = max(1280 / source.get_width(), 720 / source.get_height())
                art = pg.transform.smoothscale(source, (round(source.get_width() * scale), round(source.get_height() * scale)))
                back = pg.Surface((1280, 720))
                back.blit(art, art.get_rect(midbottom=(640, 720)))
                self.park_stages[audience] = back
        if {"crowd", "empty"} <= self.park_stages.keys():
            crowd, empty = self.park_stages["crowd"], self.park_stages["empty"]
            delta = crowd.copy()
            delta.blit(empty, (0, 0), special_flags=pg.BLEND_RGB_SUB)
            reverse = empty.copy()
            reverse.blit(crowd, (0, 0), special_flags=pg.BLEND_RGB_SUB)
            delta.blit(reverse, (0, 0), special_flags=pg.BLEND_RGB_MAX)
            changed = pg.mask.from_threshold(delta, (0, 0, 0), (25, 25, 25))
            changed.invert()
            mask = pg.Mask((1280, 720))
            for component in changed.connected_components(2000):
                mask.draw(component, (0, 0))
            expanded = pg.Mask(mask.get_size())
            for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
                expanded.draw(mask, (dx, dy))
            layer = pg.Surface((1280, 720), pg.SRCALPHA)
            layer.blit(crowd, (0, 0))
            alpha = expanded.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(255, 255, 255, 0))
            layer.blit(alpha, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
            bounds = layer.get_bounding_rect()
            if bounds.width and bounds.height:
                self.crowd_layer = (layer.subsurface(bounds).copy(), bounds)
        self.arrow_images = {}
        self.arrow_cache = {}
        self.fx_cache = {}
        self.icons = {}
        self.animation_state = {}
        self.opponent_motion = OpponentMotion()
        self.player_motion = OpponentMotion(idle_bounce=False)
        self.death_art = None
        death_path = root / "assets/characters/player/death.png"
        if death_path.exists():
            art = self.load_art(death_path, None, {})
            factor = min(430 / art.get_width(), 390 / art.get_height())
            self.death_art = pg.transform.smoothscale(art, (round(art.get_width() * factor), round(art.get_height() * factor)))
        skin_path = root / "assets" / "ui" / "skin.json"
        if skin_path.exists():
            skin = json.loads(skin_path.read_text(encoding="utf-8"))
            folder = skin_path.parent
            for lane, entry in enumerate(skin.get("arrows", [])[:4]):
                art = self.load_art(folder / entry["file"], entry.get("crop"), skin)
                self.arrow_images[lane] = pg.transform.rotate(art, entry.get("rotation", 0))
            for who, states in skin.get("icons", {}).items():
                for state, entry in states.items():
                    self.icons[who, state] = self.load_art(folder / entry["file"], entry.get("crop"), skin)
        for who in ("player", "opponent"):
            for state in ("idle", "left", "down", "up", "right", "miss_left", "miss_down", "miss_up", "miss_right"):
                folder = root / "assets" / "characters" / who
                frames = sorted((folder / state).glob("*.png"))
                if not frames and (folder / f"{state}.png").exists():
                    frames = [folder / f"{state}.png"]
                if who == "player" and state == "idle":
                    frames = frames[:1]
                loaded = []
                for path in frames:
                    sprite = pg.image.load(str(path))
                    sprite = pg.transform.smoothscale_by(sprite, min(280 / sprite.get_width(), 300 / sprite.get_height()))
                    loaded.append(sprite)
                if loaded:
                    self.sprites[who, state] = loaded

    @staticmethod
    def load_art(path, crop, skin):
        """Prepare a render texture; the artist's original file stays untouched."""
        source = pg.image.load(str(path))
        if crop:
            source = source.subsurface(pg.Rect(crop)).copy()
        art = pg.Surface(source.get_size(), pg.SRCALPHA)
        art.blit(source, (0, 0))
        if path.suffix.lower() in (".jpg", ".jpeg") and skin.get("background") == "edge-black":
            threshold = int(skin.get("black_threshold", 22))
            near_black = pg.mask.from_threshold(art, (0, 0, 0, 255), (threshold, threshold, threshold, 255))
            background = pg.Mask(art.get_size())
            w, h = art.get_size()
            # Edge-connected background only: black eyes and interior lines survive.
            for point in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
                if near_black.get_at(point) and not background.get_at(point):
                    background.draw(near_black.connected_component(point), (0, 0))
            alpha = background.to_surface(setcolor=(255, 255, 255, 0), unsetcolor=(255, 255, 255, 255))
            art.blit(alpha, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
        bounds = art.get_bounding_rect(min_alpha=1)
        return art.subsurface(bounds).copy() if bounds.width and bounds.height else art

    def font(self, size, bold=False, display=False):
        key = (size, bold, display)
        if key not in self.fonts:
            filename = "NotoSansDisplay-Bold.ttf" if display else "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"
            path = self.font_root / filename
            self.fonts[key] = pg.font.Font(str(path), size) if path.exists() else pg.font.SysFont("verdana,dejavusans,arial", size, bold=bold)
        return self.fonts[key]

    def art_font(self, size, role="menu", value=""):
        filename = "STREET demo.otf" if role == "logo" else "Onstreet.ttf"
        key = ("art", size, filename)
        if key not in self.fonts:
            path = self.font_root / filename
            try:
                self.fonts[key] = pg.font.Font(str(path), size) if path.exists() else self.font(size, True, True)
            except (pg.error, OSError):
                self.fonts[key] = self.font(size, True, True)
        font = self.fonts[key]
        # The free Street demo has only 30 glyphs. Never show missing-glyph boxes.
        if (any(ord(c) > 126 or ord(c) < 32 for c in value)
                or (role == "logo" and any(c != " " and not ("A" <= c <= "Z") for c in value))
                or any(metric is None for metric in font.metrics(value))):
            return self.font(size, True, True)
        return font

    def text(self, value, size, color, pos, anchor="topleft", bold=False):
        image = self.font(size, bold).render(str(value), True, color)
        rect = image.get_rect(**{anchor: pos})
        self.s.blit(image, rect)
        return rect

    def hud_text(self, value, size, color, pos, anchor="center", display=False):
        font = self.font(size, True, display)
        face = font.render(str(value), True, color)
        edge = font.render(str(value), True, (15, 13, 22))
        rect = face.get_rect(**{anchor: pos})
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1)):
            self.s.blit(edge, rect.move(dx, dy))
        self.s.blit(face, rect)
        return rect

    def menu_backdrop(self, pink=False):
        key = "menu-pink" if pink else "menu-yellow"
        if key not in self.stages:
            back = pg.Surface((1280, 720))
            if self.park_stages:
                back.blit(pg.transform.grayscale(self.park_stages["empty"]), (0, 0))
                back.fill((245, 118, 185) if pink else (250, 208, 58), special_flags=pg.BLEND_RGB_MULT)
                veil = pg.Surface((1280, 720), pg.SRCALPHA)
                veil.fill((245, 118, 185, 170) if pink else (250, 208, 58, 185))
                back.blit(veil, (0, 0))
            else:
                back.fill((225, 111, 170) if pink else (245, 199, 48))
            accents = pg.Surface((1280, 720), pg.SRCALPHA)
            for x in range(-720, 1500, 240):
                pg.draw.polygon(accents, (255, 255, 255, 16), [(x, 0), (x + 70, 0), (x + 790, 720), (x + 720, 720)])
            back.blit(accents, (0, 0))
            self.stages[key] = back
        self.s.blit(self.stages[key], (0, 0))

    def lettering(self, value, size, color, pos, angle=0):
        key = (value, size, color, angle)
        if key not in self.letter_cache:
            font = self.art_font(size, "menu", value)
            face = font.render(value, True, color)
            edge = font.render(value, True, (12, 10, 17))
            tile = pg.Surface((face.get_width() + 20, face.get_height() + 20), pg.SRCALPHA)
            tile.blit(edge, (14, 16))
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):
                tile.blit(edge, (10 + dx, 10 + dy))
            tile.blit(face, (10, 10))
            self.letter_cache[key] = pg.transform.rotate(tile, angle)
        tile = self.letter_cache[key]
        rect = tile.get_rect(center=pos)
        self.s.blit(tile, rect)
        return rect

    def funk_text(self, value, size, color, pos, angle=0, role="menu", max_width=1150):
        """Chunky, hand-set menu lettering; body text keeps the readable Noto font."""
        key = ("funk", value, size, color, angle, role, max_width)
        if key not in self.letter_cache:
            font = self.art_font(size, role, value)
            widths = [font.size(c)[0] for c in value]
            tile = pg.Surface((sum(widths) + 44, max(round(size * 1.9), font.get_height()) + 55), pg.SRCALPHA)
            x = 22
            for i, (char, width) in enumerate(zip(value, widths)):
                face = font.render(char, True, color)
                edge = font.render(char, True, (10, 8, 15))
                glyph = pg.Surface((face.get_width() + 24, face.get_height() + 24), pg.SRCALPHA)
                for dx in range(-6, 7, 2):
                    for dy in range(-6, 7, 2):
                        glyph.blit(edge, (12 + dx, 12 + dy))
                glyph.blit(face, (12, 12))
                glyph = pg.transform.rotate(glyph, (-5, 3, -2, 5, -3)[i % 5])
                tile.blit(glyph, (x - 12, 18 + (0, 3, -2, 2)[i % 4]))
                x += width
            bounds = tile.get_bounding_rect()
            tile = pg.transform.rotate(tile.subsurface(bounds).copy(), angle)
            if tile.get_width() > max_width:
                factor = max_width / tile.get_width()
                tile = pg.transform.smoothscale(tile, (max_width, max(1, round(tile.get_height() * factor))))
            self.letter_cache[key] = tile
        tile = self.letter_cache[key]
        rect = tile.get_rect(center=pos)
        self.s.blit(tile, rect)
        return rect

    def panel(self, rect, color, radius=18, border=None):
        pg.draw.rect(self.s, color, rect, border_radius=radius)
        if border:
            pg.draw.rect(self.s, border, rect, 1, border_radius=radius)

    def arrow(self, x, y, lane, color, scale=1.0, outline=False):
        if lane in self.arrow_images:
            size = max(8, round(56 * scale))
            key = (lane, size, outline)
            if key not in self.arrow_cache:
                source = self.arrow_images[lane]
                factor = (size - 4) / max(source.get_size())
                art = pg.transform.smoothscale(source, (max(1, round(source.get_width() * factor)), max(1, round(source.get_height() * factor))))
                tile = pg.Surface((size, size), pg.SRCALPHA)
                if outline:
                    art = pg.transform.grayscale(art)
                    art.fill((180, 183, 193, 255), special_flags=pg.BLEND_RGBA_MULT)
                position = art.get_rect(center=(size // 2, size // 2))
                silhouette = pg.mask.from_surface(art, 48).to_surface(setcolor=(12, 10, 20, 255), unsetcolor=(0, 0, 0, 0))
                for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)):
                    tile.blit(silhouette, position.move(dx, dy))
                tile.blit(art, position)
                self.arrow_cache[key] = tile
            tile = self.arrow_cache[key]
            self.s.blit(tile, tile.get_rect(center=(round(x), round(y))))
            return
        points = [(-10, 23), (10, 23), (10, 0), (23, 0), (0, -24), (-23, 0), (-10, 0)]
        angle = (-math.pi / 2, math.pi, 0, math.pi / 2)[lane]
        c, s = math.cos(angle), math.sin(angle)
        vertices = [(round(x + (px * c - py * s) * scale), round(y + (px * s + py * c) * scale)) for px, py in points]
        pg.draw.polygon(self.s, (12, 10, 20), vertices)
        pg.draw.polygon(self.s, color, vertices, 3 if outline else 0)
        pg.draw.polygon(self.s, (12, 10, 20), vertices, 3)

    def stage_finish(self):
        if "vignette" not in self.fx_cache:
            small = pg.Surface((80, 45), pg.SRCALPHA)
            for y in range(45):
                for x in range(80):
                    edge = max(abs((x - 39.5) / 39.5), abs((y - 22) / 22))
                    small.set_at((x, y), (12, 11, 24, round(42 * edge ** 4)))
            self.fx_cache["vignette"] = pg.transform.smoothscale(small, (1280, 720))
        self.s.blit(self.fx_cache["vignette"], (0, 0))

    def ground_shadow(self, who, x, y):
        key = ("shadow", who)
        if key not in self.fx_cache:
            width = 254 if who == "opponent" else 206
            small = pg.Surface((width // 3, 16), pg.SRCALPHA)
            for inset in range(6):
                rect = small.get_rect().inflate(-inset * 5, -inset * 2)
                pg.draw.ellipse(small, (12, 13, 24, 8 + inset * 6), rect)
            self.fx_cache[key] = pg.transform.smoothscale(small, (width, 48))
        art = self.fx_cache[key]
        self.s.blit(art, art.get_rect(center=(x, y - 2)))

    def receptor_glow(self, x, y, lane):
        if lane not in self.arrow_images:
            return
        key = ("receptor-glow", lane)
        if key not in self.fx_cache:
            source = self.arrow_images[lane]
            factor = 100 / max(source.get_size())
            shape = pg.transform.smoothscale(source, (max(1, round(source.get_width() * factor)), max(1, round(source.get_height() * factor))))
            color = (*LANES[lane], 70)
            silhouette = pg.mask.from_surface(shape).to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
            tile = pg.Surface((140, 140), pg.SRCALPHA)
            tile.blit(silhouette, silhouette.get_rect(center=(70, 70)))
            self.fx_cache[key] = pg.transform.smoothscale(pg.transform.smoothscale(tile, (20, 20)), (140, 140))
        art = self.fx_cache[key]
        self.s.blit(art, art.get_rect(center=(round(x), round(y))))

    def selection(self, rect):
        rect = pg.Rect(rect)
        key = ("selection", rect.size)
        if key not in self.fx_cache:
            tile = pg.Surface(rect.size, pg.SRCALPHA)
            pg.draw.rect(tile, (255, 255, 255, 48), tile.get_rect(), border_radius=12)
            pg.draw.rect(tile, (255, 255, 255, 110), tile.get_rect(), 2, border_radius=12)
            self.fx_cache[key] = tile
        self.s.blit(self.fx_cache[key], rect)

    def health_icon(self, who, x, y, health, beat):
        # A sharp pop on the downbeat, then a smooth return during that beat.
        pulse = math.exp(-10 * (beat - math.floor(beat)))
        scale = 1 + 0.2 * pulse
        y -= round(3 * pulse)
        state = "normal"
        if health <= 0.25:
            state = "losing"
        elif health < 0.5:
            state = "near_losing"
        art = self.icons.get((who, state), self.icons.get((who, "normal")))
        if art:
            size = round(HEALTH_ICON_SIZE * scale)
            # Match visible height across both characters, preserving face shape.
            factor = size / art.get_height()
            scaled = pg.transform.smoothscale(art, (max(1, round(art.get_width() * factor)), size))
            self.s.blit(scaled, scaled.get_rect(center=(round(x), round(y))))
        else:
            color = LIME if who == "player" else CORAL
            pg.draw.circle(self.s, INK, (x, y), round(40 * scale))
            pg.draw.circle(self.s, color, (x, y), round(34 * scale))
            for dx in (-5, 5):
                pg.draw.circle(self.s, INK, (x + round(dx * 2 * scale), y - round(6 * scale)), 3)
            pg.draw.line(self.s, INK, (x - round(10 * scale), y + round(12 * scale)), (x + round(10 * scale), y + round(12 * scale)), 3)

    def note_splash(self, x, y, lane, age):
        if not 0 <= age < 0.32:
            return
        phase = age / 0.32
        tile = pg.Surface((220, 220), pg.SRCALPHA)
        color = (*LANES[lane], round(255 * (1 - phase) ** 0.6))
        for i in range(10):
            angle = i * math.tau / 10 + lane * 0.4
            distance = 23 + phase * (56 + i % 3 * 9)
            cx, cy = 110 + math.cos(angle) * distance, 110 + math.sin(angle) * distance
            length = (19 + i % 3 * 7) * (1 - phase * 0.7)
            width = 5 * (1 - phase * 0.7)
            dx, dy = math.cos(angle), math.sin(angle)
            points = [(cx + dx * length, cy + dy * length), (cx - dy * width, cy + dx * width),
                      (cx - dx * length * 0.3, cy - dy * length * 0.3), (cx + dy * width, cy - dx * width)]
            pg.draw.polygon(tile, color, points)
            if i % 3 == 0:
                radius = 7 * (1 - phase)
                star = [(cx, cy - radius), (cx + 2, cy - 2), (cx + radius, cy),
                        (cx + 2, cy + 2), (cx, cy + radius), (cx - 2, cy + 2),
                        (cx - radius, cy), (cx - 2, cy - 2)]
                pg.draw.polygon(tile, (255, 255, 255, color[3]), star)
            if i % 2 == 0:
                pg.draw.line(tile, (255, 255, 255, color[3]), (cx, cy), (cx + dx * length * 0.5, cy + dy * length * 0.5), 2)
        self.s.blit(tile, (round(x - 110), round(y - 110)))

    def health_bar(self, health, beat):
        """Square black frame and the reference's red/lime tug-of-war fill."""
        health = max(0.0, min(1.0, health))
        frame = pg.Rect(330, 628, 620, 28)
        fill = frame.inflate(-12, -12)
        pg.draw.rect(self.s, (0, 0, 0), frame)
        pg.draw.rect(self.s, HEALTH_RED, fill)
        green_width = round(fill.width * health)
        boundary = fill.right - green_width
        if green_width:
            pg.draw.rect(self.s, HEALTH_GREEN, (boundary, fill.y, green_width, fill.height))
        # Keep the enlarged heads visible even at either end of the bar.
        anchor = max(fill.left, min(fill.right, boundary))
        self.health_icon("opponent", anchor - 64, 637, 1 - health, beat)
        self.health_icon("player", anchor + 64, 637, health, beat)

    def background(self, t):
        self.s.fill(INK)
        for x in range(0, 1280, 48):
            for y in range(0, 720, 48):
                pg.draw.circle(self.s, (37, 40, 51), (x, y), 1)
        pg.draw.line(self.s, (43, 46, 57), (0, 666), (1280, 666))

    def stage(self, beat, theme="headache", audience="crowd"):
        """Original alley stage: city, brick wall, neon, speakers and perspective floor."""
        if audience in self.park_stages:
            if audience == "crowd" and self.crowd_layer:
                self.s.blit(self.park_stages["empty"], (0, 0))
                layer, bounds = self.crowd_layer
                pulse, tilt = metronome_motion(beat)
                scale = 1 - 0.035 * pulse
                bounced = pg.transform.smoothscale(layer, (bounds.width, max(1, round(bounds.height * scale))))
                # Slight lean alternates left/right on successive downbeats.
                shifted = pg.Surface(layer.get_size(), pg.SRCALPHA)
                baseline = bounds.height
                shear = math.tan(math.radians(tilt * 0.45))
                for row in range(0, bounced.get_height(), 5):
                    band = bounced.subsurface((0, row, bounds.width, min(5, bounced.get_height() - row)))
                    shifted.blit(band, (round((baseline - row) * shear), row + baseline - bounced.get_height()))
                self.s.blit(shifted, bounds)
            else:
                self.s.blit(self.park_stages[audience], (0, 0))
            return
        if theme not in self.stages:
            back = pg.Surface((1280, 720))
            for y in range(720):
                v = y / 720
                color = (int(20 + 14 * v), int(30 + 18 * v), int(44 + 14 * v))
                pg.draw.line(back, color, (0, y), (1280, y))
            for i in range(18):
                x = i * 80 - 25
                height = 100 + (i * 71) % 160
                pg.draw.rect(back, (18, 27, 37), (x, 355 - height, 70, height))
                for wy in range(370 - height, 340, 27):
                    for wx in range(x + 12, x + 65, 20):
                        if (wx + wy) % 5:
                            pg.draw.rect(back, (54, 86, 91), (wx, wy, 7, 11))
            pg.draw.rect(back, (39, 55, 62), (0, 307, 1280, 231))
            for row, y in enumerate(range(307, 538, 35)):
                pg.draw.line(back, (27, 42, 49), (0, y), (1280, y), 3)
                for x in range(-90 + (row % 2) * 60, 1280, 120):
                    pg.draw.line(back, (27, 42, 49), (x, y), (x, y + 35), 3)
            # Wall piping and an illuminated sign; no borrowed game assets.
            pg.draw.lines(back, (18, 32, 39), False, [(50, 180), (50, 470), (200, 470), (200, 532)], 18)
            pg.draw.lines(back, (73, 95, 101), False, [(50, 180), (50, 470), (200, 470), (200, 532)], 5)
            pg.draw.rect(back, (15, 24, 33), (833, 281, 350, 85), border_radius=8)
            pg.draw.rect(back, (76, 165, 170), (838, 286, 340, 75), 3, border_radius=8)
            pg.draw.rect(back, (23, 29, 39), (0, 535, 1280, 185))
            for y in (548, 575, 615, 672):
                pg.draw.line(back, (52, 63, 74), (0, y), (1280, y), 2)
            for x in range(-800, 2200, 180):
                pg.draw.line(back, (48, 57, 70), (640 + (x - 640) * 0.18, 535), (x, 720), 2)
            # A lamp silhouette at the far left.
            pg.draw.line(back, (12, 20, 28), (104, 286), (104, 542), 10)
            pg.draw.rect(back, (107, 177, 178), (75, 275, 61, 12), border_radius=5)
            self.stages[theme] = back
        self.s.blit(self.stages[theme], (0, 0))
        self.text("RAP WITH FRIENDS", 23, (118, 220, 213), (1008, 323), "center", True)
        self.text("DEPOIS DA AULA", 35, (54, 91, 103), (320, 385), "center", True)
        # Animated fog and speaker cones follow the beat.
        fog = pg.Surface((1280, 720), pg.SRCALPHA)
        for i in range(5):
            x = (i * 340 + beat * 10) % 1700 - 320
            pg.draw.ellipse(fog, (110, 183, 181, 12 if theme != "release" else 25), (x, 470 + i % 2 * 25, 430, 130))
        self.s.blit(fog, (0, 0))
        for x, y, w, h in ((552, 460, 176, 154), (570, 363, 140, 91)):
            self.panel((x + 5, y + 7, w, h), (10, 15, 22), 6)
            self.panel((x, y, w, h), (32, 35, 44), 6, (78, 81, 92))
            for cy in ((y + 45, y + 111) if h > 100 else (y + 45,)):
                radius = 27 if h > 100 else 30
                pg.draw.circle(self.s, (10, 13, 19), (x + w // 2, cy), radius + 5)
                pg.draw.circle(self.s, (72, 76, 89), (x + w // 2, cy), radius, 3)
                pg.draw.circle(self.s, (34, 43, 57), (x + w // 2, cy), int(13 + abs(math.sin(beat * math.pi)) * 6))

    def stage_character(self, who, x, y, beat, lane=None, miss=False):
        target = self.s
        sprite = pg.Surface((320, 310), pg.SRCALPHA)
        self.s = sprite
        try:
            self.character(who, 160, 299, beat, lane, miss)
        finally:
            self.s = target
        scale = 1.25 if who == "opponent" else 1.0
        scaled = pg.transform.smoothscale(sprite, (round(432 * scale), round(419 * scale)))
        # Anchor the visible feet rather than the transparent canvas padding.
        bottom = scaled.get_bounding_rect().bottom
        target.blit(scaled, (round(x - scaled.get_width() / 2), round(y - bottom)))

    @staticmethod
    def bounce_scale(beat):
        return 1 - 0.065 * metronome_motion(beat)[0]

    def character(self, who, x, y, beat, lane=None, miss=False):
        target = self.s
        frame = pg.Surface((320, 320), pg.SRCALPHA)
        self.s = frame
        try:
            self._character_frame(who, 160, 300, beat, lane, miss)
        finally:
            self.s = target
        idle = lane is None and not miss
        moving_character = not miss and (who, "idle") in self.sprites and not (who == "player" and idle)
        if moving_character:
            motion = self.player_motion if who == "player" else self.opponent_motion
            stretch, tilt = motion.sample(beat, lane)
            height = round(320 * stretch)
        else:
            if who == "player" and idle:
                self.player_motion.sample(beat, None)
            height = round(320 * self.bounce_scale(beat)) if idle else 320
        bounced = pg.transform.smoothscale(frame, (320, height))
        if idle or moving_character:
            # Lean only the upper strips; the shoe/ground anchor stays fixed.
            if not moving_character:
                _, tilt = metronome_motion(beat)
            leaned = pg.Surface(bounced.get_size(), pg.SRCALPHA)
            shear = math.tan(math.radians(tilt))
            for row in range(0, height, 4):
                band = bounced.subsurface((0, row, 320, min(4, height - row)))
                leaned.blit(band, (round((height - row) * shear), row))
            bounced = leaned
        bottom = bounced.get_bounding_rect().bottom
        target.blit(bounced, (round(x - 160), round(y - bottom)))

    def _character_frame(self, who, x, y, beat, lane=None, miss=False):
        bob = 0
        state = ("left", "down", "up", "right")[lane] if lane is not None else "idle"
        if miss:
            state = "miss_" + state
        actual = state if (who, state) in self.sprites else "idle"
        frames = self.sprites.get((who, actual))
        if frames:
            previous, start = self.animation_state.get(who, (None, beat))
            if previous != actual or beat < start:
                start = beat
            self.animation_state[who] = (actual, start)
            elapsed = max(0, beat - start)
            # Both normal and miss poses use the same short two-frame cadence.
            index = min(len(frames) - 1, int(elapsed * 4)) if miss else int(elapsed * 4) % len(frames)
            sprite = frames[index]
            # Transparent padding must not lift the feet off the ground.
            padding = sprite.get_height() - sprite.get_bounding_rect().bottom
            self.s.blit(sprite, sprite.get_rect(midbottom=(x, y + bob + padding)))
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
