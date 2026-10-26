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

from rapfriends.audio import generate_demo, feedback_pcm, ending_pcm, LOBBY_BPM
from rapfriends.model import Session, load_chart
from rapfriends.controls import validate_bindings, rebind
from rapfriends.feedback import judgement_style
from rapfriends.unlock import SequenceInput
from rapfriends.visuals import Painter, INK, PAPER, MUTED, CORAL, LIME, CYAN, PURPLE, LANES

KEYS = {pg.K_LEFT: 0, pg.K_a: 0, pg.K_DOWN: 1, pg.K_s: 1,
        pg.K_UP: 2, pg.K_w: 2, pg.K_RIGHT: 3, pg.K_d: 3}
DEFAULT_BINDINGS = [[pg.K_a, pg.K_LEFT], [pg.K_s, pg.K_DOWN], [pg.K_w, pg.K_UP], [pg.K_d, pg.K_RIGHT]]
RESERVED_KEYS = {pg.K_ESCAPE, pg.K_RETURN, pg.K_KP_ENTER, pg.K_BACKSPACE, pg.K_F11, pg.K_c, pg.K_m, pg.K_p}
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
        self.pause_selected = 0
        self.result_selected = 0
        self.ui_positions = {}
        self.ui_transition = None
        self.previewing = False
        self.easy = True
        self.catalog = json.loads((ROOT / "charts" / "catalog.json").read_text(encoding="utf-8"))
        self.regular_catalog = self.catalog
        self.extra_catalog = json.loads((ROOT / "charts" / "bonus-catalog.json").read_text(encoding="utf-8"))
        self.extra_mode = False
        self.menu_sequence = SequenceInput()
        self.song_index = 0
        self.muted = False
        self.offset = 0
        self.scroll_speed = 1.8
        self.ghost_tapping = False
        self.splashes = []
        self.last_held_lane = 0
        self.player_miss = (None, -100.0)
        self.lobby_started = time.perf_counter()
        self.lobby_channel = None
        self.lobby_sound = None
        self.ui_sounds = {}
        self.hovered_button = None
        self.click_feedback = None
        self.bindings = [row[:] for row in DEFAULT_BINDINGS]
        self.binding_row = self.binding_slot = self.option_selected = 0
        self.capturing_key = False
        self.audience = "crowd"
        self.records = {}
        self.save_path = None if testing else data_directory() / "progress.json"
        if self.save_path and self.save_path.exists():
            try:
                saved = json.loads(self.save_path.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    self.bindings = validate_bindings(saved.get("bindings"), DEFAULT_BINDINGS, RESERVED_KEYS)
                    self.muted = saved.get("muted") is True
                    self.ghost_tapping = saved.get("ghost_tapping") is True
                    if saved.get("fullscreen") is True and not testing:
                        self.fullscreen = True
                        self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN)
                    if saved.get("audience") in ("crowd", "empty"):
                        self.audience = saved["audience"]
                    self.offset = max(-250, min(250, int(saved.get("offset", 0))))
                    speed = float(saved.get("scroll_speed", 1.8))
                    if math.isfinite(speed):
                        self.scroll_speed = max(0.5, min(4.0, speed))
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
        self.screen_started = time.perf_counter()
        self.ending_channel = None
        self.ending_loop_started = False
        if self.audio_ok:
            rate, _, channels = pg.mixer.get_init()
            self.ui_sounds = {kind: pg.mixer.Sound(buffer=feedback_pcm(rate, channels, kind == "confirm")) for kind in ("hover", "confirm")}
            for kind in ("death", "gameover", "victory"):
                self.ui_sounds[kind] = pg.mixer.Sound(buffer=ending_pcm(kind, rate, channels))
                self.ui_sounds[kind].set_volume(0.45)
            lobby = ROOT / "assets/music/lobby.ogg"
            if lobby.exists():
                try:
                    self.lobby_sound = pg.mixer.Sound(str(lobby))
                    self.lobby_sound.set_volume(0.5)
                except pg.error:
                    pass

    @property
    def note_speed(self):
        return 340 * self.scroll_speed

    def adjust_scroll_speed(self, change):
        self.scroll_speed = round(max(0.5, min(4.0, self.scroll_speed + change)), 1)
        self.save()

    def update_lobby(self):
        if not self.lobby_sound or self.testing:
            return
        if self.previewing:
            return
        if self.state == "result" and time.perf_counter() - self.screen_started < 1.1:
            return
        if self.state in ("menu", "songs", "extras", "help", "controls", "result"):
            if self.lobby_channel is None or not self.lobby_channel.get_busy():
                self.lobby_channel = self.lobby_sound.play(loops=-1)
                self.lobby_started = time.perf_counter()
            if self.lobby_channel:
                self.lobby_channel.set_volume(0 if self.muted else 1)
        elif self.lobby_channel:
            self.lobby_channel.stop()
            self.lobby_channel = None

    def lobby_beat(self, now):
        return max(0, now - self.lobby_started) * LOBBY_BPM / 60

    def splash(self, side, lane):
        self.splashes.append((side, lane, self.song_time))
        self.splashes = self.splashes[-64:]

    def trigger_miss_pose(self, lane):
        self.player_miss = (lane, self.song_time + 0.34)
        self.poses["player"] = (None, -100)
        self.draw.animation_state.pop("player", None)

    def ui_feedback(self, confirm=False):
        if not self.testing and not self.muted:
            sound = self.ui_sounds.get("confirm" if confirm else "hover")
            if sound:
                sound.play()

    def interactive_buttons(self, now):
        mouse = self.to_canvas(pg.mouse.get_pos())
        hovered = None
        for index, (rect, _) in enumerate(self.buttons):
            if rect.collidepoint(mouse):
                hovered = (self.state, index)
                pg.draw.line(self.canvas, (255, 255, 255), (rect.left, rect.bottom + 3), (rect.right, rect.bottom + 3), 4)
                break
        if hovered != self.hovered_button and hovered is not None:
            self.ui_feedback()
        self.hovered_button = hovered
        if self.click_feedback:
            rect, timestamp = self.click_feedback
            if now - timestamp < 0.14:
                pg.draw.rect(self.canvas, (255, 255, 255), rect.inflate(10, 10), 3, border_radius=6)
            else:
                self.click_feedback = None

    @property
    def mode_name(self):
        if self.extra_mode:
            return self.song.get("label") or self.song["variants"]["easy" if self.easy else "normal"]
        return "FÁCIL" if self.easy else "NORMAL"

    @property
    def song(self):
        return self.catalog[self.song_index]

    @property
    def record_key(self):
        mode = "easy" if self.easy else "normal"
        return mode if self.song["id"] == "demo" else f"{self.song['id']}:{mode}:fnf-v2"

    @property
    def held_lanes(self):
        return {self.keymap[key] for key in self.pressed_keys if key in self.keymap}

    @property
    def keymap(self):
        return {key: lane for lane, row in enumerate(self.bindings) for key in row}

    def key_label(self, lane):
        return " / ".join(pg.key.name(key).upper() for key in self.bindings[lane])

    def save(self):
        if self.save_path:
            try:
                temp = self.save_path.with_suffix(".tmp")
                temp.write_text(json.dumps({"offset": self.offset, "records": self.records, "audience": self.audience, "bindings": self.bindings, "muted": self.muted, "fullscreen": self.fullscreen, "scroll_speed": self.scroll_speed, "ghost_tapping": self.ghost_tapping}), encoding="utf-8")
                temp.replace(self.save_path)
            except OSError:
                self.notice = "Não foi possível guardar o recorde."

    def start(self):
        self.stop_music()
        if self.lobby_channel:
            self.lobby_channel.stop()
            self.lobby_channel = None
        self.splashes.clear()
        self.player_miss = (None, -100.0)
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
            self.state = "extras" if self.extra_mode else "songs"
            return
        if self.audio_ok:
            try:
                pg.mixer.music.load(str(audio))
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
            except (pg.error, OSError) as error:
                self.notice = f"Não foi possível abrir a música: {error}"
                self.state = "extras" if self.extra_mode else "songs"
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
        self.previewing = False
        if self.audio_ok:
            pg.mixer.music.stop()
        if self.ending_channel:
            self.ending_channel.stop()
            self.ending_channel = None

    def play_ending_sound(self, kind, loops=0):
        if self.audio_ok and not self.testing:
            self.ending_channel = self.ui_sounds[kind].play(loops=loops)
            if self.ending_channel:
                self.ending_channel.set_volume(0 if self.muted else 1)

    def die(self):
        if self.state == "gameover":
            return
        self.stop_music()
        self.pressed_keys.clear()
        self.new_record = False
        self.screen_started = time.perf_counter()
        self.ending_loop_started = False
        self.state = "gameover"
        self.play_ending_sound("death")

    def pause(self):
        if self.state == "play":
            self.pressed_keys.clear()
            self.pause_selected = 0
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
        if self.session.health <= 0:
            self.die()
            return
        key = self.record_key
        self.new_record = self.session.score > self.records.get(key, 0)
        self.records[key] = max(self.records.get(key, 0), self.session.score)
        self.save()
        self.result_selected = 0
        self.state = "result"
        self.screen_started = time.perf_counter()
        self.play_ending_sound("victory")

    def update(self, now=None):
        if self.ui_transition:
            action, started = self.ui_transition
            if time.perf_counter() - started >= 0.24:
                self.ui_transition = None
                action()
            else:
                return
        if self.previewing and self.audio_ok and not pg.mixer.music.get_busy():
            self.previewing = False
        self.update_lobby()
        if self.state == "gameover":
            if not self.ending_loop_started and time.perf_counter() - self.screen_started >= 0.8:
                self.play_ending_sound("gameover", loops=-1)
                self.ending_loop_started = True
            return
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
            self.splash("opponent", note.lane)
            until = max(self.song_time + 0.22, note.time + note.length)
            self.poses["opponent"] = (note.lane, until)
            self.opponent_flash[note.lane] = max(self.song_time + 0.12, note.time + note.length)
        if self.session.last_missed_lanes:
            self.trigger_miss_pose(self.session.last_missed_lanes[-1])
        if self.song_time >= self.hold_grace:
            broken = self.session.advance_holds(self.song_time, self.held_lanes)
            if broken:
                self.trigger_miss_pose(broken[-1])
        for note in self.session.notes:
            if note.side == "player" and note.hit and note.length and not note.hold_done and not note.hold_broken:
                self.poses["player"] = (note.lane, self.song_time + 0.12)
                self.flash[note.lane] = self.song_time + 0.08
        self.splashes = [s for s in self.splashes if 0 <= self.song_time - s[2] < 0.32]
        if self.session.health <= 0:
            self.die()
            return
        if raw >= self.duration + 0.4:
            self.finish()

    def enter_menu(self):
        self.stop_music()
        self.catalog = self.regular_catalog
        self.extra_mode = False
        self.song_index = 0
        self.menu_sequence.reset()
        self.state = "menu"

    def open_extras(self):
        self.catalog = self.extra_catalog
        self.extra_mode = True
        self.song_index = 0
        self.notice = ""
        self.menu_sequence.reset()
        self.state = "extras"
        self.ui_feedback(True)

    def menu_action(self, index):
        if index == 0:
            self.catalog = self.regular_catalog
            self.extra_mode = False
            self.song_index = min(self.song_index, len(self.catalog) - 1)
            self.state = "songs"
        elif index == 1:
            self.state = "help"
        self.menu_sequence.reset()

    def return_to_play(self):
        self.stop_music()
        self.pressed_keys.clear()
        self.menu_sequence.reset()
        self.state = "extras" if self.extra_mode else "songs"

    def activate_ui(self, action):
        """Confirm feedback and a short, nonblocking fade before leaving a screen."""
        if self.testing:
            action()
        elif self.ui_transition is None:
            self.ui_transition = (action, time.perf_counter())

    def smooth_ui(self, key, target, now):
        value, previous = self.ui_positions.get(key, (target, now))
        value += (target - value) * -math.expm1(-14 * max(0, min(0.1, now - previous)))
        self.ui_positions[key] = (value, now)
        return value

    def select_song(self, index):
        self.stop_music()
        self.song_index = index % len(self.catalog)

    def toggle_preview(self):
        if self.previewing:
            self.stop_music()
            return
        meta, _, _ = load_chart(ROOT / "charts" / self.song["easy" if self.easy else "normal"], self.easy)
        audio = ROOT / "assets" / meta.get("audio", "demo.wav")
        if not audio.exists():
            self.notice = "Prévia indisponível. ENTER inicia a faixa."
            return
        if self.audio_ok:
            try:
                pg.mixer.music.load(str(audio))
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
                pg.mixer.music.play()
                self.previewing = True
                if self.lobby_channel:
                    self.lobby_channel.stop()
                    self.lobby_channel = None
            except (pg.error, OSError):
                self.notice = "Não foi possível abrir a prévia."

    def toggle_audience(self):
        self.audience = "empty" if self.audience == "crowd" else "crowd"
        self.save()

    def event(self, event):
        if event.type == pg.QUIT:
            self.running = False
            return
        if self.ui_transition:
            return
        if event.type == pg.MOUSEWHEEL and self.state in ("songs", "extras"):
            self.select_song(self.song_index - event.y)
            self.ui_feedback()
            return
        if event.type == pg.KEYUP:
            self.pressed_keys.discard(event.key)
            return
        if event.type == pg.WINDOWFOCUSLOST and self.state == "play":
            self.pause()
            return
        if event.type == pg.WINDOWFOCUSLOST:
            self.menu_sequence.reset()
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            self.menu_sequence.reset()
            x, y = self.to_canvas(event.pos)
            for rect, action in self.buttons:
                if rect.collidepoint(x, y):
                    self.ui_feedback(True)
                    self.click_feedback = (rect.copy(), time.perf_counter())
                    self.activate_ui(action)
                    break
            return
        if event.type != pg.KEYDOWN:
            return
        key = event.key
        if self.state == "menu":
            direction = {pg.K_UP: "up", pg.K_DOWN: "down", pg.K_LEFT: "left", pg.K_RIGHT: "right"}.get(key)
            if self.menu_sequence.feed(direction, getattr(event, "repeat", False)):
                self.open_extras()
                return
        else:
            self.menu_sequence.reset()
        if self.state not in ("play", "pause") and not self.capturing_key and key in (pg.K_UP, pg.K_DOWN, pg.K_LEFT, pg.K_RIGHT, pg.K_RETURN):
            self.ui_feedback(key == pg.K_RETURN)
        if self.state == "controls" and self.capturing_key:
            if key == pg.K_ESCAPE:
                self.capturing_key = False
                self.notice = "Troca cancelada."
            elif rebind(self.bindings, self.binding_row, self.binding_slot, key, RESERVED_KEYS):
                self.capturing_key = False
                self.pressed_keys.clear()
                self.notice = "Tecla salva. Se já estava em uso, as duas teclas foram trocadas."
                self.save()
            else:
                self.notice = "Tecla reservada ao menu ou a atalhos. Escolhe outra; ESC cancela."
            return
        if self.state == "controls":
            if key == pg.K_ESCAPE:
                self.state = "help"
            elif key == pg.K_UP:
                self.binding_row = (self.binding_row - 1) % 4
            elif key == pg.K_DOWN:
                self.binding_row = (self.binding_row + 1) % 4
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                self.binding_slot = 1 - self.binding_slot
            elif key == pg.K_RETURN:
                self.capturing_key = True
                self.notice = "Pressiona a nova tecla; ESC cancela."
            elif key == pg.K_BACKSPACE:
                self.reset_bindings()
            return
        if key == pg.K_F11:
            self.fullscreen = not self.fullscreen
            self.window = pg.display.set_mode((0, 0), pg.FULLSCREEN) if self.fullscreen else pg.display.set_mode((1280, 720), pg.RESIZABLE)
            self.save()
        elif key == pg.K_c:
            self.toggle_audience()
        elif key == pg.K_m:
            self.muted = not self.muted
            if self.audio_ok:
                pg.mixer.music.set_volume(0 if self.muted else 0.7)
            if self.ending_channel:
                self.ending_channel.set_volume(0 if self.muted else 1)
            self.save()
        elif self.state == "menu":
            if key in (pg.K_UP, pg.K_w):
                self.selected = (self.selected - 1) % 2
            elif key in (pg.K_DOWN, pg.K_s):
                self.selected = (self.selected + 1) % 2
            elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
                self.easy = not self.easy
            elif key in (pg.K_RETURN, pg.K_SPACE):
                self.activate_ui(lambda: self.menu_action(self.selected))
            elif key == pg.K_ESCAPE:
                self.running = False
        elif self.state in ("songs", "extras"):
            if key in (pg.K_UP, pg.K_w):
                self.select_song(self.song_index - 1)
            elif key in (pg.K_DOWN, pg.K_s):
                self.select_song(self.song_index + 1)
            elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
                if not self.extra_mode or "variants" in self.song:
                    self.stop_music()
                    self.easy = not self.easy
            elif key == pg.K_SPACE:
                self.toggle_preview()
            elif key == pg.K_RETURN:
                self.activate_ui(self.start)
            elif key == pg.K_ESCAPE:
                self.activate_ui(self.enter_menu)
        elif self.state == "help":
            if key == pg.K_ESCAPE:
                self.enter_menu()
            elif key in (pg.K_UP, pg.K_DOWN):
                self.option_selected = (self.option_selected + (1 if key == pg.K_DOWN else -1)) % 7
            elif key == pg.K_RETURN:
                self.activate_option(self.option_selected)
            elif key in (pg.K_LEFT, pg.K_RIGHT):
                if self.option_selected == 1:
                    self.adjust_scroll_speed(0.1 if key == pg.K_RIGHT else -0.1)
                elif self.option_selected == 2:
                    self.offset = max(-250, min(250, self.offset + (10 if key == pg.K_RIGHT else -10)))
                    self.save()
                else:
                    self.activate_option(self.option_selected)
            elif key in (pg.K_EQUALS, pg.K_KP_PLUS, pg.K_PLUS):
                self.offset = min(250, self.offset + 10)
                self.save()
            elif key in (pg.K_MINUS, pg.K_KP_MINUS):
                self.offset = max(-250, self.offset - 10)
                self.save()
        elif self.state == "play":
            if key in (pg.K_ESCAPE, pg.K_p):
                self.pause()
            elif key in self.keymap:
                self.pressed_keys.add(key)
                lane = self.keymap[key]
                self.last_held_lane = lane
                if getattr(event, "repeat", False) or self.song_time < 0:
                    return
                self.flash[lane] = self.song_time + 0.12
                if self.session.hit(lane, self.song_time):
                    self.player_miss = (None, -100)
                    self.splash("player", lane)
                    self.poses["player"] = (lane, self.song_time + 0.22)
                    self.draw.animation_state.pop("player", None)
                elif not self.ghost_tapping and not any(n.side == "player" and n.lane == lane and n.hit and n.length and not n.hold_broken and not n.hold_done and self.song_time <= n.time + n.length for n in self.session.notes):
                    self.session.wrong_press(self.song_time)
                    self.trigger_miss_pose(lane)
                    if self.session.health <= 0:
                        self.die()
        elif self.state == "pause":
            if key in (pg.K_ESCAPE, pg.K_p):
                self.pause()
            elif key in (pg.K_UP, pg.K_DOWN, pg.K_w, pg.K_s):
                self.pause_selected = (self.pause_selected + (1 if key in (pg.K_DOWN, pg.K_s) else -1)) % 3
                self.ui_feedback()
            elif key in (pg.K_RETURN, pg.K_SPACE):
                self.ui_feedback(True)
                self.activate_ui((self.pause, self.start, self.return_to_play)[self.pause_selected])
            elif key == pg.K_r:
                self.activate_ui(self.start)
            elif key == pg.K_BACKSPACE:
                self.activate_ui(self.return_to_play)
        elif self.state == "gameover":
            if key == pg.K_ESCAPE:
                self.activate_ui(self.return_to_play)
            elif time.perf_counter() - self.screen_started < 0.65:
                return
            elif key in (pg.K_RETURN, pg.K_SPACE, pg.K_r):
                self.ui_feedback(True)
                self.activate_ui(self.start)
        elif self.state == "result":
            if key in (pg.K_UP, pg.K_DOWN, pg.K_w, pg.K_s):
                self.result_selected = 1 - self.result_selected
            elif key == pg.K_r:
                self.activate_ui(self.start)
            elif key in (pg.K_RETURN, pg.K_SPACE):
                self.activate_ui(self.result_action if self.result_selected == 0 else self.start)
            elif key == pg.K_ESCAPE:
                self.activate_ui(self.return_to_play)

    def to_canvas(self, pos):
        width, height = self.window.get_size()
        ratio = min(width / 1280, height / 720)
        return ((pos[0] - (width - 1280 * ratio) / 2) / ratio,
                (pos[1] - (height - 720 * ratio) / 2) / ratio)

    def menu(self, t):
        d = self.draw
        d.menu_backdrop()
        beat = self.lobby_beat(t)
        pulse = math.exp(-8 * (beat % 1))
        d.funk_text("RAP WITH", 50, (255, 255, 255), (218, 78), angle=7, role="logo", max_width=400)
        d.funk_text("FRIENDS", 61, (255, 105, 180), (238, 145), angle=7, role="logo", max_width=430)
        focus = self.smooth_ui("main-focus", self.selected, t)
        mouse = self.to_canvas(pg.mouse.get_pos())
        for i, label in enumerate(("PLAY", "OPTIONS")):
            selected = i == self.selected
            y = round(325 + i * 164 - focus * 26)
            size = 106 if selected else 79
            size += round(pulse * 3) if selected else 0
            rect = d.funk_text(label, size, (255, 255, 255) if selected else (245, 118, 185),
                               (640, y), angle=-3 if selected else 1)
            if rect.collidepoint(mouse) and self.hovered_button != (self.state, i):
                self.selected = i
            self.buttons.append((rect.inflate(36, 18), lambda i=i: self.menu_action(i)))
        d.text("ENTER selecionar   /   SETAS navegar   /   ESC sair", 18, INK, (35, 665), bold=True)
        d.text("RAP WITH FRIENDS  •  F11 tela inteira  •  M som", 16, INK, (35, 696))

    def choose_song(self, index):
        if self.song_index == index:
            self.start()
        else:
            self.select_song(index)

    def songs(self, t):
        d = self.draw
        d.menu_backdrop(pink=True)
        d.funk_text("PLAY", 55, (255, 255, 255), (170, 66), angle=-4)
        # Alphabet-style freeplay list: the selected song stays at the focus.
        focus = self.smooth_ui("extra-list" if self.extra_mode else "song-list", self.song_index, t)
        for i, song in enumerate(self.catalog):
            offset = i - focus
            y = round(344 + offset * 112)
            if y < 145 or y > 615:
                continue
            selected = i == self.song_index
            x = round(355 + abs(offset) * 27)
            rect = d.funk_text(song["title"].upper(), 57 if selected else 43,
                               (255, 255, 255) if selected else (191, 106, 151),
                               (x, y), angle=-3 if selected else 0, max_width=650)
            self.buttons.append((rect, lambda i=i: self.choose_song(i)))
            if selected:
                d.hud_text(">", 38, (255, 255, 255), (rect.left - 30, y))
        pg.draw.polygon(self.canvas, INK, [(760, 14), (1280, 14), (1280, 89), (735, 89)])
        d.text(f"PERSONAL BEST: {self.records.get(self.record_key, 0):06d}", 23, (255, 255, 255), (1250, 50), "midright", True)
        difficulty = d.funk_text(f"< {self.mode_name} >" if not self.extra_mode or "variants" in self.song else self.mode_name,
                                  31, (255, 255, 255), (1005, 124))
        if not self.extra_mode or "variants" in self.song:
            self.buttons.append((difficulty.inflate(30, 20), self.change_difficulty))
        label = self.song.get("group", "FNF NORMAL" if self.easy else "FNF HARD")
        d.text(label, 18, INK, (1005, 166), "center", True)
        d.stage_character("player", 1000, 581, self.lobby_beat(t))
        audience = "COM PLATEIA" if self.audience == "crowd" else "SEM PLATEIA"
        stage_rect = d.text(f"{audience} [C]", 18, INK, (1005, 611), "center", True)
        self.buttons.append((stage_rect.inflate(18, 16), self.toggle_audience))
        d.text(self.notice[:100] or ("TOCANDO PRÉVIA  •  ESPAÇO parar" if self.previewing else "ESPAÇO ouvir a faixa"), 18, INK, (40, 652), bold=True)
        d.text("CIMA/BAIXO faixa   /   ESQ./DIR. dificuldade   /   ENTER jogar   /   ESC voltar", 18, INK, (35, 696), bold=True)

    def change_difficulty(self):
        self.stop_music()
        self.easy = not self.easy

    def extras(self, t):
        self.songs(t)

    def reset_bindings(self):
        self.bindings = [row[:] for row in DEFAULT_BINDINGS]
        self.capturing_key = False
        self.pressed_keys.clear()
        self.notice = "Controles padrão restaurados."
        self.save()

    def begin_binding(self, lane, slot):
        self.binding_row, self.binding_slot = lane, slot
        self.capturing_key = True
        self.notice = "Pressiona a nova tecla; ESC cancela."

    def activate_option(self, index):
        if index == 0:
            self.state = "controls"
            self.notice = ""
        elif index == 1:
            self.adjust_scroll_speed(0.1)
        elif index == 2:
            self.offset = min(250, self.offset + 10)
            self.save()
        elif index == 3:
            self.event(pg.event.Event(pg.KEYDOWN, key=pg.K_F11))
        elif index == 4:
            self.event(pg.event.Event(pg.KEYDOWN, key=pg.K_m))
        elif index == 5:
            self.toggle_audience()
        elif index == 6:
            self.ghost_tapping = not self.ghost_tapping
            self.save()

    def help(self):
        d = self.draw
        d.menu_backdrop(pink=True)
        d.lettering("OPTIONS", 60, PAPER, (640, 75), -3)
        rows = [("CONTROLS", "ALTERAR TECLAS"),
                ("SCROLL SPEED", f"< {self.scroll_speed:.1f}x >"),
                ("NOTE OFFSET", f"< {self.offset:+d} ms >"),
                ("FULLSCREEN", "ON" if self.fullscreen else "OFF"),
                ("SOUND", "OFF" if self.muted else "ON"),
                ("CROWD", "ON" if self.audience == "crowd" else "OFF"),
                ("GHOST TAPPING", "ON" if self.ghost_tapping else "OFF")]
        for i, (label, value) in enumerate(rows):
            y = 178 + i * 67
            active = self.option_selected == i
            if active:
                d.selection((180, y - 30, 920, 60))
            rect = d.lettering(label, 39 if active else 34, PAPER if active else (205, 125, 167), (400, y), -2 if active else 0)
            d.text(value, 25, INK, (820, y), "center", True)
            self.buttons.append((rect.union(pg.Rect(690, y - 26, 400, 52)), lambda i=i: self.activate_option(i)))
        d.text("SETAS escolher / ajustar   •   ENTER abrir / alternar   •   ESC voltar", 19, INK, (640, 666), "center", True)
        hint = "Ghost Tapping: teclas vazias não penalizam. Notas perdidas continuam contando." if self.option_selected == 6 else "Scroll Speed: espaçamento das notas. Offset: ajuste de áudio em ms."
        d.text(hint, 17, INK, (640, 703), "center")

    def controls_screen(self):
        d = self.draw
        d.menu_backdrop(pink=True)
        d.lettering("CONTROLS", 58, PAPER, (640, 70), -3)
        d.text("Duas teclas por direção. ENTER ou clique para trocar.", 22, INK, (640, 143), "center", True)
        d.text("PRINCIPAL", 19, INK, (735, 201), "center", True)
        d.text("ALTERNATIVA", 19, INK, (1030, 201), "center", True)
        for lane, label in enumerate(("LEFT", "DOWN", "UP", "RIGHT")):
            y = 268 + lane * 82
            d.lettering(label, 36, PAPER, (320, y), -2)
            for slot in range(2):
                selected = self.binding_row == lane and self.binding_slot == slot
                rect = pg.Rect(600 + slot * 295, y - 28, 270, 56)
                d.panel(rect, (255, 255, 255) if selected else (210, 145, 183), 5, INK)
                value = "PRESSIONE..." if self.capturing_key and selected else pg.key.name(self.bindings[lane][slot]).upper()
                d.text(value, 22, INK, rect.center, "center", True)
                if not self.capturing_key:
                    self.buttons.append((rect, lambda lane=lane, slot=slot: self.begin_binding(lane, slot)))
        if not self.capturing_key:
            rect = d.text("RESTAURAR PADRÃO [BACKSPACE]", 20, INK, (640, 601), "center", True)
            self.buttons.append((rect.inflate(20, 15), self.reset_bindings))
        d.text(self.notice[:105], 18, INK, (640, 644), "center", True)
        d.text("SETAS navegar   /   ENTER trocar   /   ESC cancelar ou voltar", 18, INK, (640, 696), "center")

    def play(self):
        d, session, t = self.draw, self.session, self.song_time
        beat = max(0, t) * self.meta["bpm"] / 60
        d.stage(beat, self.song["id"], self.audience)
        d.stage_finish()
        for who, x in (("opponent", 296), ("player", 980)):
            d.ground_shadow(who, x, 624)
            lane, until = self.poses[who]
            miss_lane, miss_until = self.player_miss
            if who == "player" and t < miss_until:
                d.stage_character(who, x, 624, beat, miss_lane, miss=True)
            else:
                d.stage_character(who, x, 624, beat, lane if t < until else None)
        speed = self.note_speed
        old_clip = self.canvas.get_clip()
        self.canvas.set_clip(pg.Rect(100, 70, 1080, 552))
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
                highlight = tuple(min(255, c + 55) for c in color)
                pg.draw.line(self.canvas, highlight, (x - 2, head_y), (x - 2, tail_y), 3)
                pg.draw.circle(self.canvas, color, (x, int(tail_y)), 7)
            if not note.resolved:
                d.arrow(x, y, note.lane, color, 1.65)
        self.canvas.set_clip(old_clip)
        for side, positions, flashes in (("opponent", OPPONENT_X, self.opponent_flash), ("player", PLAYER_X, self.flash)):
            for lane, x in enumerate(positions):
                held = side == "player" and lane in self.held_lanes
                lit = held or flashes[lane] > t
                if lit:
                    d.receptor_glow(x, RECEPTOR_Y, lane)
                d.arrow(x, RECEPTOR_Y, lane, LANES[lane] if lit else (157, 173, 186), 1.85 if held else 1.8, not lit)
                if side == "player":
                    d.text(self.key_label(lane), 13, PAPER, (x, 188), "center", True)
        for side, lane, timestamp in self.splashes:
            x = (PLAYER_X if side == "player" else OPPONENT_X)[lane]
            d.note_splash(x, RECEPTOR_Y, lane, t - timestamp)
        if t < 0:
            count = max(1, math.ceil(-t / (60 / self.meta["bpm"])))
            d.text(str(count), 105, LIME, (640, 272), "center", True)
        elif t < 0.45:
            d.text("VAI!", 72, LIME, (640, 268), "center", True)
        elif session.feedback_until > t:
            age = t - (session.feedback_until - 0.55)
            color, jump, size, angle = judgement_style(session.feedback, age)
            d.lettering(session.feedback, size, color, (640, 250 + jump), angle)
            if session.combo >= 2:
                d.text(f"{session.combo:03d} COMBO", 23, color, (640, 292 + jump), "center", True)
        elapsed = max(0, min(int(t), int(self.duration)))
        total = int(self.duration)
        d.hud_text(f"{elapsed // 60}:{elapsed % 60:02d} / {total // 60}:{total % 60:02d}", 24, PAPER, (640, 32))
        d.health_bar(session.health, beat)
        d.hud_text(f"Score: {session.score:06d}   |   Erros: {session.misses}   |   Acerto: {session.accuracy:.2f}%", 22, PAPER, (640, 700), display=True)
        if self.muted or not self.audio_ok:
            d.text("SEM SOM [M]" if self.audio_ok else "SEM DISPOSITIVO DE ÁUDIO", 14, CORAL, (640, 610), "center")

    def pause_overlay(self):
        overlay = pg.Surface((1280, 720), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        self.canvas.blit(overlay, (0, 0))
        d = self.draw
        d.hud_text(self.meta["title"], 25, PAPER, (1235, 40), "topright")
        d.hud_text(self.mode_name, 20, PAPER, (1235, 78), "topright")
        for i, label in enumerate(("RESUME", "RESTART SONG", "EXIT TO PLAY")):
            selected = i == self.pause_selected
            rect = d.funk_text(label, 66 if selected else 50, (255, 255, 255) if selected else (125, 125, 135),
                               (490, 250 + i * 124), angle=-3 if selected else 0, max_width=840)
            self.buttons.append((rect, (self.pause, self.start, self.return_to_play)[i]))
        d.text("SETAS escolher   /   ENTER confirmar   /   ESC continuar", 18, PAPER, (640, 683), "center")

    def gameover(self):
        d = self.draw
        age = max(0, time.perf_counter() - self.screen_started)
        fall = 1 - (1 - min(1, age / 0.6)) ** 3
        self.canvas.fill((0, 0, 0))
        if d.death_art:
            self.canvas.blit(d.death_art, d.death_art.get_rect(midbottom=(640, round(465 + 115 * fall))))
        else:
            d.character("player", 640, 580, 0, 0, miss=True)
        for side in (-1, 1):
            points = [(-2, -8), (-13, -18), (-27, -13), (-31, -1), (-27, 10), (-3, 31), (2, 12), (-6, 1)]
            cx, cy = 640 + side * (3 + 12 * fall), 102 + 16 * fall
            pg.draw.polygon(self.canvas, (255, 79, 128), [(cx - side * px, cy + py) for px, py in points])
        if age >= 0.65:
            pulse = round(3 * math.sin(age * math.tau * 0.7))
            retry = d.funk_text("RETRY?", 73 + pulse, (102, 218, 255), (640, 628), angle=-3)
            self.buttons.append((retry.inflate(35, 14), self.start))
            back = d.text("ESC voltar ao Play", 18, (151, 168, 190), (640, 698), "center")
            self.buttons.append((back.inflate(24, 12), self.return_to_play))

    def result(self):
        d, s = self.draw, self.session
        age = max(0, time.perf_counter() - self.screen_started)
        reveal = 1 - (1 - min(1, age / 0.8)) ** 3
        grade = "S" if s.accuracy >= 95 else "A" if s.accuracy >= 85 else "B" if s.accuracy >= 70 else "C" if s.accuracy >= 50 else "D"
        self.canvas.fill((245, 91, 176))
        pg.draw.polygon(self.canvas, (254, 214, 54), [(690, 0), (1280, 0), (1280, 720), (460, 720)])
        # Scrolling typography echoes the official results' angled backdrop.
        for i in range(7):
            y = round(-120 + i * 140 + (age * 26) % 140)
            d.lettering("RAP WITH FRIENDS", 50, (238, 157, 50), (1000, y), -12)
        pg.draw.polygon(self.canvas, INK, [(0, 0), (835, 0), (798, 66), (0, 66)])
        d.text(f"{self.meta['title'].upper()}  /  {self.mode_name}", 24, (255, 255, 255), (28, 31), "midleft", True)
        d.funk_text("RESULTS", 76, (255, 255, 255), (303, 124), angle=-5)
        d.funk_text(grade, 185, (255, 255, 255), (955, 165), angle=-9)
        d.stage_character("player", 970, 605, age * LOBBY_BPM / 60)
        d.funk_text("SCORE", 36, (255, 255, 255), (180, 233), angle=-4)
        d.hud_text(f"{round(s.score * reveal):07d}", 70, (255, 255, 255), (300, 312), display=True)
        for i, (label, value) in enumerate((("ACERTOS", str(s.hits)), ("ERROS", str(s.misses)),
                                           ("MELHOR COMBO", f"{s.max_combo}x"), ("PRECISÃO", f"{s.accuracy:.2f}%"))):
            y = 397 + i * 43
            d.hud_text(label, 22, (255, 255, 255), (60, y), "midleft")
            d.hud_text(value, 25, (255, 255, 255), (540, y), "midright")
        badge = "FULL COMBO!" if s.misses == 0 and s.hits else "SONG CLEAR!"
        d.funk_text(badge, 30, (255, 255, 255), (985, 647), angle=-4)
        if self.new_record:
            d.funk_text("NEW BEST!", 27, (255, 255, 255), (440, 226), angle=7)
        for i, label in enumerate(("BACK TO PLAY", "REPLAY")):
            selected = i == self.result_selected
            rect = d.funk_text(label, 35 if selected else 27, (255, 255, 255) if selected else (202, 90, 151),
                               (300, 600 + i * 59), angle=-3 if selected else 0)
            self.buttons.append((rect, self.result_action if i == 0 else self.start))
        d.text("SETAS escolher  /  ENTER confirmar  /  R repetir", 17, INK, (1250, 696), "midright", True)

    def result_action(self):
        self.return_to_play()

    def render(self):
        self.buttons = []
        t = time.perf_counter()
        self.draw.background(t)
        if self.state == "menu":
            self.menu(t)
        elif self.state == "songs":
            self.songs(t)
        elif self.state == "extras":
            self.extras(t)
        elif self.state == "help":
            self.help()
        elif self.state == "controls":
            self.controls_screen()
        elif self.state in ("play", "pause"):
            self.play()
            if self.state == "pause":
                self.pause_overlay()
        elif self.state == "result":
            self.result()
        elif self.state == "gameover":
            self.gameover()
        self.interactive_buttons(t)
        if self.ui_transition:
            age = max(0, t - self.ui_transition[1])
            fade = pg.Surface((1280, 720), pg.SRCALPHA)
            fade.fill((230, 45, 155, round(180 * min(1, age / 0.24))))
            self.canvas.blit(fade, (0, 0))
            pg.draw.rect(self.canvas, (0, 0, 0), (0, 0, round(1280 * (age / 0.24) ** 2), 720))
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
            assert game.state == "gameover" and game.session.hits == 0 and game.session.misses > 0
            game.screen_started -= 1
            game.render()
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
    parser.add_argument("--screen", choices=("menu", "songs", "play", "pause", "help", "controls", "result", "gameover"), default="menu")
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
        if args.screen in ("play", "pause", "result", "gameover"):
            game.start()
            if args.screen == "result":
                for note in game.session.notes:
                    game.session.advance(note.time)
                    game.session.advance_holds(note.time, set(range(4)))
                    if note.side == "player":
                        game.session.hit(note.lane, note.time)
                game.session.advance_holds(game.duration, set(range(4)))
                game.finish()
                game.screen_started -= 1.5
            elif args.screen == "gameover":
                game.session.health = 0
                game.die()
                game.screen_started -= 1.5
            else:
                game.song_time = 12.8
                game.session.health = max(0.0, min(1.0, args.preview_health))
                if args.screen == "pause":
                    game.pause()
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
