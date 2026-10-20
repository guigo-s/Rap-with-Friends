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
LANE_X = (696, 838, 980, 1122)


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
        self.muted = False
        self.offset = 0
        self.records = {}
        self.save_path = None if testing else data_directory() / "progress.json"
        if self.save_path and self.save_path.exists():
            try:
                saved = json.loads(self.save_path.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    self.offset = max(-250, min(250, int(saved.get("offset", 0))))
                    self.records = {k: max(0, int(v)) for k, v in saved.get("records", {}).items()}
            except (OSError, ValueError, TypeError, AttributeError):
                pass
        self.song_time = -2.0
        self.session = None
        self.flash = [-100.0] * 4
        self.poses = {"player": (None, -100), "opponent": (None, -100)}
        self.music_started = False
        self.buttons = []
        self.notice = ""

    @property
    def mode_name(self):
        return "FÁCIL" if self.easy else "NORMAL"

    def save(self):
        if self.save_path:
            try:
                temp = self.save_path.with_suffix(".tmp")
                temp.write_text(json.dumps({"offset": self.offset, "records": self.records}), encoding="utf-8")
                temp.replace(self.save_path)
            except OSError:
                self.notice = "Não foi possível guardar o recorde."

    def start(self):
        self.meta, notes, self.duration = load_chart(ROOT / "charts" / "primeiro_encontro.json", self.easy)
        self.session = Session(notes)
        audio_name = self.meta.get("audio", "demo.wav")
        # Music stays beside the source; generated demo can be cached in user data.
        audio = ROOT / "assets" / audio_name
        if audio_name == "demo.wav" and not audio.exists():
            audio = (ROOT / "assets" if self.testing else data_directory()) / "demo.wav"
            if not audio.exists():
                generate_demo(audio, self.meta["bpm"], self.meta["beats"])
        self.notice = ""
        if self.audio_ok:
            try:
                pg.mixer.music.load(str(audio))
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
            except (pg.error, OSError):
                self.audio_ok = False
        self.origin = time.perf_counter() + 3 * 60 / self.meta["bpm"]
        self.music_started = False
        self.song_time = -3 * 60 / self.meta["bpm"]
        self.flash = [-100.0] * 4
        self.poses = {"player": (None, -100), "opponent": (None, -100)}
        self.state = "play"

    def stop_music(self):
        if self.audio_ok:
            pg.mixer.music.stop()

    def pause(self):
        if self.state == "play":
            self.paused_at = time.perf_counter()
            self.state = "pause"
            if self.audio_ok and self.music_started:
                pg.mixer.music.pause()
        elif self.state == "pause":
            self.origin += time.perf_counter() - self.paused_at
            if self.audio_ok and self.music_started:
                pg.mixer.music.unpause()
            self.state = "play"

    def finish(self):
        self.stop_music()
        self.session.advance(self.duration + 1)
        key = "easy" if self.easy else "normal"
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
            self.poses["opponent"] = (note.lane, self.song_time + 0.22)
        if raw >= self.duration + 0.4:
            self.finish()

    def menu_action(self, index):
        if index == 0:
            self.start()
        elif index == 1:
            self.state = "help"
        elif index == 2:
            self.running = False

    def event(self, event):
        if event.type == pg.QUIT:
            self.running = False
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
        self.draw.text("RWF / DEMO 01", 15, MUTED, (1232, 687), "midright", True)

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
        d.text("01 / PRIMEIRO ENCONTRO", 18, PAPER, (630, 119), bold=True)
        d.text("112 BPM   /   HIP-HOP ELETRÓNICO", 15, MUTED, (630, 153))
        for i in range(15):
            height = 20 + int(abs(math.sin(t * 2 + i * 0.9)) * 82)
            d.panel((641 + i * 37, 370 - height, 22, height), (47, 54, 60), 5)
        pg.draw.ellipse(self.canvas, (22, 26, 35), (636, 483, 552, 58))
        d.character("opponent", 770, 514, t * 112 / 60)
        d.character("player", 1043, 514, t * 112 / 60 + 0.15)
        d.text("BYTE", 19, CORAL, (770, 550), "center", True)
        d.text("VS", 24, PAPER, (907, 398), "center", True)
        d.text("NOVA", 19, LIME, (1043, 550), "center", True)
        key = "easy" if self.easy else "normal"
        d.text(f"O TEU RECORDE   {self.records.get(key, 0):06d}", 16, MUTED, (914, 599), "center")
        self.footer("ENTER escolher   /   SETAS navegar   /   F11 ecrã inteiro   /   M som")

    def help(self):
        d = self.draw
        d.text("ENTRA NO RITMO.", 55, PAPER, (62, 55), bold=True)
        d.text("Acerta na direção quando a seta chegar ao contorno no topo.", 23, MUTED, (65, 132))
        for lane, label in enumerate(("ESQUERDA / A", "BAIXO / S", "CIMA / W", "DIREITA / D")):
            x = 200 + lane * 290
            d.panel((x - 118, 199, 238, 168), (34, 38, 50), 18)
            d.arrow(x, 257, lane, LANES[lane], 1.3)
            d.text(label, 18, PAPER, (x, 329), "center", True)
        instructions = ["01   As setas sobem. Carrega uma vez por nota; não precisas de manter a tecla.",
                        "02   Perfeito: até 45 ms. Boa: até 90 ms. Quase: até 150 ms.",
                        "03   Acumula combos! Os erros quebram o combo, mas a música continua.",
                        "04   ESC ou P pausa. No menu, esquerda/direita muda a dificuldade."]
        for i, text in enumerate(instructions):
            d.text(text, 21, PAPER if i % 2 == 0 else MUTED, (74, 399 + i * 40))
        d.text(f"AJUSTE DE ÁUDIO   {self.offset:+d} ms    [ - / + ]", 20, CYAN, (74, 585), bold=True)
        d.text("Aumenta se os teus acertos aparecem como adiantados; diminui se aparecem atrasados.", 16, MUTED, (74, 619))
        self.footer("ENTER ou ESC voltar   /   Recomenda-se jogar com auscultadores com fio")

    def play(self):
        d, s, t = self.draw, self.session, self.song_time
        beat = max(0, t) * self.meta["bpm"] / 60
        d.text("RAP WITH FRIENDS", 23, LIME, (48, 30), bold=True)
        d.text(self.meta["title"].upper(), 32, PAPER, (48, 72), bold=True)
        d.text(f"{self.mode_name}   /   {self.meta['bpm']} BPM", 17, MUTED, (49, 119))
        d.text("ENERGIA", 12, MUTED, (49, 148))
        d.panel((120, 151, 420, 7), (51, 56, 68), 3)
        if s.health > 0:
            d.panel((120, 151, max(7, int(420 * s.health)), 7), LIME if s.health > 0.25 else CORAL, 3)
        d.text(f"{s.score:06d}", 40, PAPER, (1230, 27), "topright", True)
        d.text("PONTOS", 14, MUTED, (1230, 81), "topright")
        d.panel((48, 174, 492, 441), (31, 35, 46), 22)
        d.text("COMUNIDADE EM PALCO", 15, MUTED, (75, 198), bold=True)
        for i in range(10):
            h = int(16 + abs(math.sin(beat * math.pi + i)) * 80)
            d.panel((73 + i * 45, 378 - h, 24, h), (45, 50, 63), 4)
        for who, x, name, color in (("opponent", 160, "BYTE", CORAL), ("player", 397, "NOVA", LIME)):
            lane, until = self.poses[who]
            d.character(who, x, 562, beat, lane if t < until else None)
            d.text(name, 18, color, (x, 587), "center", True)
        d.text("VS", 20, PAPER, (278, 410), "center", True)
        if self.session.feedback_until > t >= 0:
            d.text(s.feedback, 29, LIME if s.feedback != "CONTINUA!" else CORAL, (294, 250), "center", True)
        if s.combo >= 2:
            d.text(f"{s.combo}x", 40, PAPER, (294, 295), "center", True)
        d.panel((596, 155, 636, 460), (27, 30, 41), 22)
        d.text("O TEU LADO", 14, MUTED, (914, 175), "center", True)
        for lane, x in enumerate(LANE_X):
            d.panel((x - 54, 211, 108, 352), (33, 37, 49), 10)
            d.arrow(x, 240, lane, LANES[lane] if self.flash[lane] > t else (94, 101, 122), 1.25, self.flash[lane] <= t)
            d.text(("A / ←", "S / ↓", "W / ↑", "D / →")[lane], 17, LANES[lane], (x, 585), "center", True)
        old_clip = self.canvas.get_clip()
        self.canvas.set_clip(pg.Rect(610, 203, 606, 363))
        speed = 245 if self.easy else 320
        for note in s.notes:
            if note.side == "player" and not note.resolved:
                y = 240 + (note.time - t) * speed
                if 206 <= y <= 595:
                    d.arrow(LANE_X[note.lane], y, note.lane, LANES[note.lane], 1.05)
        self.canvas.set_clip(old_clip)
        if t < 0:
            count = max(1, math.ceil(-t / (60 / self.meta["bpm"])))
            d.panel((824, 336, 180, 105), INK, 16)
            d.text(str(count), 70, LIME, (914, 388), "center", True)
        elif t < 0.45:
            d.text("VAI!", 62, LIME, (914, 392), "center", True)
        d.panel((48, 635, 1184, 8), (51, 56, 68), 4)
        progress = max(0, min(1, t / self.duration))
        if progress > 0:
            d.panel((48, 635, max(8, int(1184 * progress)), 8), LIME, 4)
        remaining = max(0, math.ceil(self.duration - max(t, 0)))
        self.footer(f"PRECISÃO {s.accuracy:05.1f}%   /   COMBO {s.combo}   /   FALHAS {s.misses}   /   {remaining:02d}s   /   ESC pausa")
        if self.muted or not self.audio_ok:
            d.text("SOM DESLIGADO [M]" if self.audio_ok else "SEM DISPOSITIVO DE ÁUDIO", 14, CORAL, (598, 120))
        elif s.last_delta is not None and s.feedback_until > t:
            d.text(f"{s.last_delta:+.0f} ms", 16, MUTED, (598, 120))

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
        d.text("Cada tentativa conta. Partilha o palco com os teus amigos.", 22, MUTED, (72, 137))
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
    """Runs a complete perfect battle plus menu/pause/restart flows, no real wait."""
    game.render()
    game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
    assert game.state == "play"
    game.pause()
    assert game.state == "pause"
    game.render()
    game.pause()
    assert game.state == "play"
    game.audio_ok = False
    origin = game.origin
    game.update(origin)
    for note in game.session.notes:
        if note.side == "player":
            game.update(origin + note.time)
            game.event(pg.event.Event(pg.KEYDOWN, key=(pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT)[note.lane]))
    game.update(origin + game.duration + 1)
    assert game.state == "result"
    assert game.session.misses == 0
    assert game.session.accuracy == 100
    game.render()
    game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_ESCAPE))
    game.event(pg.event.Event(pg.KEYDOWN, key=pg.K_RIGHT))
    game.start()
    game.update(game.origin)
    game.update(game.origin + game.duration + 1)
    assert game.state == "result" and game.session.hits == 0 and game.session.misses > 0
    game.render()
    print("Smoke test OK: batalha perfeita, batalha sem acertos, pausa, menu e dificuldade.")


def main():
    parser = argparse.ArgumentParser(description="Rap with Friends")
    parser.add_argument("--smoke-test", action="store_true")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--screen", choices=("menu", "play", "help", "result"), default="menu")
    args = parser.parse_args()
    game = Game(testing=args.smoke_test or args.screenshot is not None)
    if args.smoke_test:
        smoke_test(game)
    if args.screenshot:
        if args.screen in ("play", "result"):
            game.start()
            if args.screen == "result":
                game.finish()
            else:
                game.song_time = 6.3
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
