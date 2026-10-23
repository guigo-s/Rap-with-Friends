"""Executar com: python main.py"""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import time

# Embedded CPython uses an isolated ._pth file and can omit this directory.
# Always resolve the game's own modules relative to this file, not the CWD.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
try:
    import pygame as pg
except ImportError:
    print("Falta o Pygame. Execute: python -m pip install -r requirements.txt")
    raise SystemExit(1)

from rapfriends.audio import generate_demo
from rapfriends.model import Session, load_chart
from rapfriends.visuals import Painter, INK, PAPER, MUTED, CORAL, LIME, CYAN, PURPLE, LANES

KEYS = {pg.K_LEFT: 0, pg.K_a: 0, pg.K_DOWN: 1, pg.K_s: 1,
        pg.K_UP: 2, pg.K_w: 2, pg.K_RIGHT: 3, pg.K_d: 3}
PLAYER_X = (790, 900, 1010, 1120)
OPPONENT_X = (160, 270, 380, 490)
LANE_X = PLAYER_X
RECEPTOR_Y = 125


def data_directory():
    if os.environ.get("RWF_DATA_DIR"):
        folder = Path(os.environ["RWF_DATA_DIR"])
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    base = Path(os.environ.get("LOCALAPPDATA") or (Path.home() / ".local" / "share"))
    folder = base / "RapWithFriends"
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        folder = ROOT / ".userdata"
        folder.mkdir(exist_ok=True)
    return folder


class Game:
    def __init__(self, testing=False):
        self.testing = testing
        pg.mixer.pre_init(22050, -16, 1, 512)
        pg.init()
        self.audio_ok = pg.mixer.get_init() is not None
        self.window = pg.display.set_mode((1280, 720), pg.RESIZABLE)
        pg.display.set_caption("Rap with Friends | Demo escolar")
        self.canvas = pg.Surface((1280, 720))
        self.draw = Painter(self.canvas, ROOT)
        self.clock = pg.time.Clock()
        self.running = True
        self.fullscreen = False
        self.state = "menu"
        self.selected = 0
        self.easy = True
        self.catalog = json.loads((ROOT / "charts" / "catalog.json").read_text(encoding="utf-8"))
        self.song_index = 0
        self.muted = False
        self.offset = 0
        self.audience = "crowd"
        self.records = {}
        self.save_path = None if testing else data_directory() / "progress.json"
        if self.save_path and self.save_path.exists():
            try:
                saved = json.loads(self.save_path.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    if saved.get("audience") in ("crowd", "empty"):
                        self.audience = saved["audience"]
                    self.offset = max(-250, min(250, int(saved.get("offset", 0))))
                    self.records = {k: max(0, int(v)) for k, v in saved.get("records", {}).items()}
            except (OSError, ValueError, TypeError, AttributeError):
                pass
        self.song_time = -2.0
        self.session = None
        self.flash = [-100.0] * 4
        self.opponent_flash = [-100.0] * 4
        self.pressed_keys = set()
        self.hold_grace = -100.0
        self.poses = {"player": (None, -100), "opponent": (None, -100)}
        self.music_started = False
        self.buttons = []
        self.notice = ""

    @property
    def mode_name(self):
        return "FÁCIL" if self.easy else "NORMAL"

    @property
    def song(self):
        return self.catalog[self.song_index]

    @property
    def record_key(self):
        mode = "easy" if self.easy else "normal"
        return mode if self.song["id"] == "demo" else f"{self.song['id']}:{mode}"

    @property
    def held_lanes(self):
        return {KEYS[key] for key in self.pressed_keys if key in KEYS}

    def save(self):
        if self.save_path:
            try:
                temp = self.save_path.with_suffix(".tmp")
                temp.write_text(json.dumps({"offset": self.offset, "records": self.records, "audience": self.audience}), encoding="utf-8")
                temp.replace(self.save_path)
            except OSError:
                self.notice = "Não foi possível guardar o recorde."

    def start(self):
        self.meta, notes, self.duration = load_chart(ROOT / "charts" / self.song["easy" if self.easy else "normal"], self.easy)
        self.session = Session(notes)
        audio_name = self.meta.get("audio", "demo.wav")
        # Music stays beside the source; generated demo can be cached in user data.
        audio = ROOT / "assets" / audio_name
        if audio_name == "demo.wav" and not audio.exists():
            audio = (ROOT / "assets" if self.testing else data_directory()) / "demo.wav"
            if not audio.exists():
                generate_demo(audio, self.meta["bpm"], self.meta["beats"])
        self.notice = ""
        if not audio.exists():
            self.notice = f"Falta a música {audio_name}. Executa ATUALIZAR.bat."
            self.state = "songs"
            return
        if self.audio_ok:
            try:
                pg.mixer.music.load(str(audio))
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
            except (pg.error, OSError) as error:
                self.notice = f"Não foi possível abrir a música: {error}"
                self.state = "songs"
                return
        self.origin = time.perf_counter() + 3 * 60 / self.meta["bpm"]
        self.music_started = False
        self.song_time = -3 * 60 / self.meta["bpm"]
        self.flash = [-100.0] * 4
        self.opponent_flash = [-100.0] * 4
        self.pressed_keys.clear()
        self.hold_grace = -100.0
        self.poses = {"player": (None, -100), "opponent": (None, -100)}
        self.state = "play"

    def stop_music(self):
        if self.audio_ok:
            pg.mixer.music.stop()

    def pause(self):
        if self.state == "play":
            self.pressed_keys.clear()
            self.paused_at = time.perf_counter()
            self.state = "pause"
            if self.audio_ok and self.music_started:
                pg.mixer.music.pause()
        elif self.state == "pause":
            self.origin += time.perf_counter() - self.paused_at
            if self.audio_ok and self.music_started:
                pg.mixer.music.unpause()
            self.state = "play"
            self.hold_grace = self.song_time + 0.2

    def finish(self):
        self.stop_music()
        self.session.advance(self.duration + 1)
        key = self.record_key
        self.new_record = self.session.score > self.records.get(key, 0)
        self.records[key] = max(self.records.get(key, 0), self.session.score)
        self.save()
        self.state = "result"

    def update(self, now=None):
        if self.state != "play":
            return
        now = time.perf_counter() if now is None else now
        raw = now - self.origin
        if raw >= 0 and not self.music_started:
            if self.audio_ok:
                pg.mixer.music.play()
            # Align the clock to the actual launch after the countdown.
            self.origin = now
            raw = 0
            self.music_started = True
        self.song_time = raw + self.offset / 1000
        for note in self.session.advance(self.song_time):
            until = max(self.song_time + 0.22, note.time + note.length)
            self.poses["opponent"] = (note.lane, until)
            self.opponent_flash[note.lane] = max(self.song_time + 0.12, note.time + note.length)
        if self.song_time >= self.hold_grace:
            self.session.advance_holds(self.song_time, self.held_lanes)
        for note in self.session.notes:
            if note.side == "player" and note.hit and note.length and not note.hold_done and not note.hold_broken:
                self.poses["player"] = (note.lane, self.song_time + 0.12)
                self.flash[note.lane] = self.song_time + 0.08
        if raw >= self.duration + 0.4:
            self.finish()

    def menu_action(self, index):
        if index == 0:
            self.state = "songs"
        elif index == 1:
            self.state = "help"
        elif index == 2:
            self.running = False

    def toggle_audience(self):
        self.audience = "empty" if self.audience == "crowd" else "crowd"
        self.save()

    def event(self, event):
        if event.type == pg.QUIT:
            self.running = False
            return
        if event.type == pg.KEYUP:
            self.pressed_keys.discard(event.key)
            return
        if event.type == pg.WINDOWFOCUSLOST and self.state == "play":
            self.pause()
            return
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            x, y = self.to_canvas(event.pos)
            for rect, action in self.buttons:
                if rect.collidepoint(x, y):
                    action()
                    break
            return
        if event.type != pg.KEYDOWN:
            return
        key = event.key
        if key == pg.K_F11:
            self.fullscreen = not self.fullscreen
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN) if self.fullscreen else pg.display.set_mode((1280, 720), pg.RESIZABLE)
        elif key == pg.K_c:
            self.toggle_audience()
        elif key == pg.K_m:
            self.muted = not self.muted
            if self.audio_ok:
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
        elif self.state == "menu":
            if key in (pg.K_UP, pg.K_w):
                self.selected = (self.selected - 1) % 3
            elif key in (pg.K_DOWN, pg.K_s):
                self.selected = (self.selected + 1) % 3
            elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
                self.easy = not self.easy
            elif key in (pg.K_RETURN, pg.K_SPACE):
                self.menu_action(self.selected)
            elif key == pg.K_ESCAPE:
                self.running = False
        elif self.state == "songs":
            if key in (pg.K_UP, pg.K_w):
                self.song_index = (self.song_index - 1) % len(self.catalog)
            elif key in (pg.K_DOWN, pg.K_s):
                self.song_index = (self.song_index + 1) % len(self.catalog)
            elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
                self.easy = not self.easy
            elif key in (pg.K_RETURN, pg.K_SPACE):
                self.start()
            elif key == pg.K_ESCAPE:
                self.state = "menu"
        elif self.state == "help":
            if key in (pg.K_ESCAPE, pg.K_RETURN):
                self.state = "menu"
            elif key in (pg.K_EQUALS, pg.K_KP_PLUS, pg.K_PLUS):
                self.offset = min(250, self.offset + 10)
                self.save()
            elif key in (pg.K_MINUS, pg.K_KP_MINUS):
                self.offset = max(-250, self.offset - 10)
                self.save()
        elif self.state == "play":
            if key in (pg.K_ESCAPE, pg.K_p):
                self.pause()
            elif key in KEYS and self.song_time >= 0:
                self.pressed_keys.add(key)
                lane = KEYS[key]
                self.flash[lane] = self.song_time + 0.12
                if self.session.hit(lane, self.song_time):
                    self.poses["player"] = (lane, self.song_time + 0.22)
        elif self.state == "pause":
            if key in (pg.K_ESCAPE, pg.K_p, pg.K_RETURN, pg.K_SPACE):
                self.pause()
            elif key == pg.K_r:
                self.stop_music()
                self.start()
            elif key == pg.K_BACKSPACE:
                self.stop_music()
                self.state = "menu"
        elif self.state == "result":
            if key in (pg.K_RETURN, pg.K_r, pg.K_SPACE):
                self.start()
            elif key == pg.K_ESCAPE:
                self.state = "menu"

    def to_canvas(self, pos):
        width, height = self.window.get_size()
        ratio = min(width / 1280, height / 720)
        return ((pos[0] - (width - 1280 * ratio) / 2) / ratio,
                (pos[1] - (height - 720 * ratio) / 2) / ratio)

    def button(self, label, rect, action, selected=False):
        d = self.draw
        mouse = self.to_canvas(pg.mouse.get_pos())
        rect = pg.Rect(rect)
        active = selected or rect.collidepoint(mouse)
        d.panel(rect, LIME if active else (34, 38, 50), 12)
        d.text(label, 22, INK if active else PAPER, (rect.x + 22, rect.centery), "midleft", True)
        d.text(">", 24, INK if active else MUTED, (rect.right - 20, rect.centery), "midright", True)
        self.buttons.append((rect, action))

    def footer(self, text):
        self.draw.text(text, 16, MUTED, (48, 687), "midleft")
        self.draw.text("RWF / PYTHON", 15, MUTED, (1232, 687), "midright", True)

    def menu(self, t):
        d = self.draw
        d.panel((48, 40, 252, 32), CORAL, 7)
        d.text("FEITO PARA A NOSSA ESCOLA", 14, INK, (174, 56), "center", True)
        d.text("RAP WITH", 78, PAPER, (46, 110), bold=True)
        d.text("FRIENDS", 92, LIME, (43, 193), bold=True)
        d.text("O teu ritmo. A nossa comunidade.", 23, PAPER, (50, 319))
        d.text("Uma batalha musical feita em Python.", 19, MUTED, (50, 357))
        for i, label in enumerate(("JOGAR", "COMO JOGAR", "SAIR")):
            self.button(label, (50, 410 + i * 65, 410, 52), lambda i=i: self.menu_action(i), self.selected == i)
        rect = pg.Rect(50, 612, 410, 33)
        d.text(f"<   {self.mode_name}   >", 18, CYAN, rect.center, "center", True)
        self.buttons.append((rect, lambda: setattr(self, "easy", not self.easy)))
        d.panel((598, 88, 634, 548), (32, 36, 47), 28, (62, 66, 78))
        d.text("GARCELLO / 3 MÚSICAS + DEMO", 18, PAPER, (630, 119), bold=True)
        d.text("HEADACHE   /   NERVES   /   RELEASE", 15, MUTED, (630, 153))
        for i in range(15):
            height = 20 + int(abs(math.sin(t * 2 + i * 0.9)) * 82)
            d.panel((641 + i * 37, 370 - height, 22, height), (47, 54, 60), 5)
        pg.draw.ellipse(self.canvas, (22, 26, 35), (636, 483, 552, 58))
        d.character("opponent", 770, 514, t * 112 / 60)
        d.character("player", 1043, 514, t * 112 / 60 + 0.15)
        d.text("BYTE", 19, CORAL, (770, 550), "center", True)
        d.text("VS", 24, PAPER, (907, 398), "center", True)
        d.text("NOVA", 19, LIME, (1043, 550), "center", True)
        d.text("DOIS LADOS. UM PALCO. O TEU RITMO.", 16, MUTED, (914, 599), "center")
        self.footer("ENTER escolher   /   SETAS navegar   /   F11 ecrã inteiro   /   M som")

    def choose_song(self, index):
        self.song_index = index
        self.start()

    def songs(self, t):
        d = self.draw
        d.text("ESCOLHE A TUA FAIXA", 43, PAPER, (56, 47), bold=True)
        d.text("Garcello / Smoke 'Em Out Struggle", 22, CYAN, (60, 112))
        d.text("Música: atsuover  ·  Mod: atsuover e Rageminer", 17, MUTED, (60, 151))
        for i, song in enumerate(self.catalog):
            y = 219 + i * 86
            selected = i == self.song_index
            self.button(f"{i + 1:02d}   {song['title'].upper()}", (60, y, 600, 70), lambda i=i: self.choose_song(i), selected)
            d.text(f"{song['bpm']} BPM", 16, INK if selected else MUTED, (585, y + 36), "midright")
        d.panel((733, 214, 485, 351), (31, 39, 50), 22)
        d.text(self.song["week"], 19, CYAN, (975, 247), "center", True)
        d.character("opponent", 857, 526, t * self.song["bpm"] / 60)
        d.character("player", 1088, 526, t * self.song["bpm"] / 60)
        d.text("VS", 26, PAPER, (975, 386), "center", True)
        rect = pg.Rect(740, 585, 474, 48)
        d.text(f"<   {self.mode_name}   >", 24, LIME, rect.center, "center", True)
        self.buttons.append((rect, lambda: setattr(self, "easy", not self.easy)))
        d.text(f"RECORDE {self.records.get(self.record_key, 0):06d}", 16, MUTED, (60, 595))
        self.button("CENÁRIO: " + ("COM PLATEIA" if self.audience == "crowd" else "SEM PLATEIA") + " [C]", (740, 642, 474, 32), self.toggle_audience)
        if self.notice:
            d.text(self.notice[:100], 16, CORAL, (60, 642))
        self.footer("CIMA/BAIXO música   /   ESQ./DIR. dificuldade   /   ENTER jogar   /   ESC menu")

    def help(self):
        d = self.draw
        d.text("ENTRA NO RITMO.", 55, PAPER, (62, 55), bold=True)
        d.text("Acerta na direção quando a seta chegar ao contorno no topo.", 23, MUTED, (65, 132))
        for lane, label in enumerate(("ESQUERDA / A", "BAIXO / S", "CIMA / W", "DIREITA / D")):
            x = 200 + lane * 290
            d.panel((x - 118, 199, 238, 168), (34, 38, 50), 18)
            d.arrow(x, 257, lane, LANES[lane], 1.3)
            d.text(label, 18, PAPER, (x, 329), "center", True)
        instructions = ["01   Joga as setas da DIREITA. As da ESQUERDA são automáticas, do adversário.",
                        "02   Perfeito: até 45 ms. Boa: até 90 ms. Quase: até 150 ms.",
                        "03   Notas com cauda: mantém a tecla até ao fim. Os erros quebram o combo.",
                        "04   ESC ou P pausa. C alterna o cenário com/sem plateia."]
        for i, text in enumerate(instructions):
            d.text(text, 21, PAPER if i % 2 == 0 else MUTED, (74, 399 + i * 40))
        d.text(f"AJUSTE DE ÁUDIO   {self.offset:+d} ms    [ - / + ]", 20, CYAN, (74, 585), bold=True)
        d.text("Aumenta se os teus acertos aparecem como adiantados; diminui se aparecem atrasados.", 16, MUTED, (74, 619))
        self.footer("ENTER ou ESC voltar   /   Recomenda-se jogar com auscultadores com fio")

    def play(self):
        d, session, t = self.draw, self.session, self.song_time
        beat = max(0, t) * self.meta["bpm"] / 60
        d.stage(beat, self.song["id"], self.audience)
        for who, x in (("opponent", 296), ("player", 980)):
            lane, until = self.poses[who]
            d.stage_character(who, x, 624, beat, lane if t < until else None)
        # Transparent note fields leave the stage and both performers visible.
        shade = pg.Surface((1280, 720), pg.SRCALPHA)
        pg.draw.rect(shade, (9, 12, 20, 65), (105, 84, 440, 537), border_radius=16)
        pg.draw.rect(shade, (9, 12, 20, 65), (735, 84, 440, 537), border_radius=16)
        self.canvas.blit(shade, (0, 0))
        d.text("ADVERSÁRIO / BYTE", 15, PAPER, (325, 83), "center", True)
        d.text("TU / NOVA", 15, LIME, (955, 83), "center", True)
        speed = 250 if self.easy else 340
        old_clip = self.canvas.get_clip()
        self.canvas.set_clip(pg.Rect(100, 96, 1080, 526))
        for note in session.notes:
            end = note.time + note.length
            sustaining = note.resolved and note.length and not note.hold_broken and end >= t and (note.side == "opponent" or note.hit)
            if note.resolved and not sustaining:
                continue
            x = (PLAYER_X if note.side == "player" else OPPONENT_X)[note.lane]
            y = RECEPTOR_Y + (note.time - t) * speed
            head_y = max(RECEPTOR_Y, y) if sustaining else y
            tail_y = RECEPTOR_Y + (end - t) * speed
            if tail_y < 70 or head_y > 660:
                continue
            color = LANES[note.lane]
            if note.length and tail_y > head_y:
                pg.draw.line(self.canvas, INK, (x, head_y), (x, tail_y), 18)
                pg.draw.line(self.canvas, color, (x, head_y), (x, tail_y), 10)
                pg.draw.circle(self.canvas, color, (x, int(tail_y)), 7)
            if not note.resolved:
                d.arrow(x, y, note.lane, color, 1.15)
        self.canvas.set_clip(old_clip)
        for side, positions, flashes in (("opponent", OPPONENT_X, self.opponent_flash), ("player", PLAYER_X, self.flash)):
            for lane, x in enumerate(positions):
                lit = flashes[lane] > t
                if lit:
                    pg.draw.circle(self.canvas, LANES[lane], (x, RECEPTOR_Y), 37, 2)
                d.arrow(x, RECEPTOR_Y, lane, LANES[lane] if lit else (157, 173, 186), 1.35, not lit)
                if side == "player":
                    d.text(("A / ←", "S / ↓", "W / ↑", "D / →")[lane], 15, PAPER, (x, 169), "center", True)
        if t < 0:
            count = max(1, math.ceil(-t / (60 / self.meta["bpm"])))
            d.text(str(count), 105, LIME, (640, 272), "center", True)
        elif t < 0.45:
            d.text("VAI!", 72, LIME, (640, 268), "center", True)
        elif session.feedback_until > t:
            color = CORAL if session.feedback in ("CONTINUA!", "SEGURA A TECLA!") else LIME
            d.panel((481, 220, 318, 83), (16, 24, 34), 16)
            d.text(session.feedback, 25, color, (640, 247), "center", True)
            if session.combo >= 2:
                d.text(f"{session.combo}x COMBO", 20, PAPER, (640, 281), "center", True)
        # Song header, progress and the classic two-sided health bar.
        d.panel((0, 0, 1280, 62), (12, 19, 29), 0)
        d.text(self.meta["title"].upper(), 26, PAPER, (35, 14), bold=True)
        d.text(f"{self.mode_name} / {self.meta['bpm']:g} BPM", 16, MUTED, (640, 28), "center")
        remaining = max(0, math.ceil(self.duration - max(t, 0)))
        d.text(f"{remaining // 60}:{remaining % 60:02d}  /  ESC pausa", 18, PAPER, (1245, 28), "midright")
        pg.draw.rect(self.canvas, (47, 66, 73), (0, 60, 1280, 4))
        progress = max(0, min(1, t / self.duration))
        pg.draw.rect(self.canvas, LIME, (0, 60, int(1280 * progress), 4))
        d.panel((0, 627, 1280, 93), (12, 19, 29), 0)
        d.text("BYTE", 15, CORAL, (215, 642), "midright", True)
        d.text("NOVA", 15, LIME, (1065, 642), "midleft", True)
        d.health_bar(session.health, beat)
        d.text(f"PONTOS {session.score:06d}   /   COMBO {session.combo}   /   PRECISÃO {session.accuracy:05.1f}%   /   FALHAS {session.misses}", 20, PAPER, (640, 705), "center", True)
        if self.muted or not self.audio_ok:
            d.text("SEM SOM [M]" if self.audio_ok else "SEM DISPOSITIVO DE ÁUDIO", 14, CORAL, (640, 610), "center")

    def pause_overlay(self):
        overlay = pg.Surface((1280, 720), pg.SRCALPHA)
        overlay.fill((10, 12, 20, 220))
        self.canvas.blit(overlay, (0, 0))
        d = self.draw
        d.text("PAUSA", 68, PAPER, (640, 242), "center", True)
        d.text("Respira. O palco espera por ti.", 24, MUTED, (640, 317), "center")
        self.button("CONTINUAR", (430, 370, 420, 56), self.pause, True)
        d.text("R recomeçar   /   BACKSPACE voltar ao menu", 18, MUTED, (640, 469), "center")

    def result(self):
        d, s = self.draw, self.session
        grade = "S" if s.accuracy >= 95 else "A" if s.accuracy >= 85 else "B" if s.accuracy >= 70 else "C" if s.accuracy >= 50 else "D"
        d.text("BATALHA TERMINADA!", 48, PAPER, (70, 65), bold=True)
        d.text(f"{self.meta['title']} / {self.mode_name} — partilha o palco com os teus amigos.", 22, MUTED, (72, 137))
        d.panel((70, 206, 310, 355), LIME, 24)
        d.text("O TEU RITMO", 18, INK, (225, 245), "center", True)
        d.text(grade, 172, INK, (225, 383), "center", True)
        d.text(f"{s.accuracy:.1f}% PRECISÃO", 22, INK, (225, 517), "center", True)
        for i, (label, value) in enumerate((("PONTUAÇÃO", f"{s.score:06d}"), ("MELHOR COMBO", f"{s.max_combo}x"), ("ACERTOS / FALHAS", f"{s.hits} / {s.misses}"))):
            y = 218 + i * 110
            d.text(label, 16, MUTED, (435, y), bold=True)
            d.text(value, 42, PAPER, (435, y + 26), bold=True)
        d.character("player", 1080, 526, time.perf_counter() * 112 / 60)
        if self.new_record:
            d.text("NOVO RECORDE!", 22, CORAL, (935, 224), bold=True)
        self.button("JOGAR OUTRA VEZ", (435, 571, 380, 56), self.start, True)
        self.button("MENU", (840, 571, 320, 56), lambda: setattr(self, "state", "menu"))
        self.footer(self.notice or "ENTER repetir   /   ESC menu   /   Feito com código, arte e colaboração")

    def render(self):
        self.buttons = []
        t = time.perf_counter()
        self.draw.background(t)
        if self.state == "menu":
            self.menu(t)
        elif self.state == "songs":
            self.songs(t)
        elif self.state == "help":
            self.help()
        elif self.state in ("play", "pause"):
            self.play()
            if self.state == "pause":
                self.pause_overlay()
        elif self.state == "result":
            self.result()
        width, height = self.window.get_size()
        ratio = min(width / 1280, height / 720)
        size = (max(1, int(1280 * ratio)), max(1, int(720 * ratio)))
        self.window.fill((8, 10, 16))
        self.window.blit(pg.transform.smoothscale(self.canvas, size), ((width - size[0]) // 2, (height - size[1]) // 2))
        pg.display.flip()

    def run(self):
        while self.running:
            self.update()
            for event in pg.event.get():
                self.event(event)
            self.render()
            self.clock.tick(120)
        self.save()
        pg.quit()


def smoke_test(game):
    """Exercise every song and difficulty using the actual renderer and audio decoder."""
    game.render()
    game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
    assert game.state == "songs"
    game.render()
    total = 0
    for song_index in range(len(game.catalog)):
        for easy in (True, False):
            game.song_index, game.easy = song_index, easy
            game.start()
            assert game.state == "play", game.notice
            game.pause()
            assert game.state == "pause"
            game.render()
            game.pause()
            origin = game.origin
            game.update(origin)
            game.pressed_keys = {pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT}
            for note in game.session.notes:
                if note.side == "player":
                    game.update(origin + note.time)
                    game.event(pg.event.Event(pg.KEYDOWN, key=(pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT)[note.lane]))
            game.update(origin + game.duration + 1)
            assert game.state == "result"
            assert game.session.misses == 0, (game.song["id"], game.session.misses)
            assert game.session.accuracy == 100
            assert all(n.hold_done for n in game.session.notes if n.side == "player" and n.length)
            game.render()
            game.start()
            game.update(game.origin)
            game.update(game.origin + game.duration + 1)
            assert game.state == "result" and game.session.hits == 0 and game.session.misses > 0
            total += 2
    game.state = "songs"
    game.render()
    game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
    assert game.state == "menu"
    print(f"Smoke test OK: {total} batalhas, todas as músicas/dificuldades, sustains, pausa e seleção.")


def main():
    parser = argparse.ArgumentParser(description="Rap with Friends")
    parser.add_argument("--smoke-test", action="store_true")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--screen", choices=("menu", "songs", "play", "help", "result"), default="menu")
    parser.add_argument("--song", choices=("headache", "nerves", "release", "demo"), default="headache")
    parser.add_argument("--preview-health", type=float, default=0.6, help="Energia apenas para capturas de desenvolvimento")
    parser.add_argument("--stage", choices=("crowd", "empty"), default="crowd", help="Cenário para capturas de desenvolvimento")
    args = parser.parse_args()
    game = Game(testing=args.smoke_test or args.screenshot is not None)
    if args.screenshot:
        game.audience = args.stage
    game.song_index = next(i for i, song in enumerate(game.catalog) if song["id"] == args.song)
    if args.smoke_test:
        smoke_test(game)
    if args.screenshot:
        if args.screen in ("play", "result"):
            game.start()
            if args.screen == "result":
                game.finish()
            else:
                game.song_time = 12.8
                game.session.health = max(0.0, min(1.0, args.preview_health))
        else:
            game.state = args.screen
        game.render()
        pg.image.save(game.canvas, str(args.screenshot))
        print(f"Captura guardada: {args.screenshot}")
    if args.smoke_test or args.screenshot:
        pg.quit()
    else:
        game.run()


if __name__ == "__main__":
    main()
