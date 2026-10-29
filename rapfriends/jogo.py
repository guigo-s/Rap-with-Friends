import json
import math
import os
from pathlib import Path
import time

import pygame as pg

from rapfriends import telas
from rapfriends.entrada import processar_evento
from rapfriends.config import ROOT, DEFAULT_BINDINGS, RESERVED_KEYS
from rapfriends.audio import feedback_pcm, ending_pcm, LOBBY_BPM
from rapfriends.model import Session, load_chart
from rapfriends.controls import validate_bindings
from rapfriends.idioma import nome_tecla, traduzir_dificuldade
from rapfriends.unlock import SequenceInput
from rapfriends.visuals import Painter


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
        pg.display.set_caption("Rap with Friends")
        pg.display.set_icon(pg.image.load(str(ROOT / "assets/ui/player-normal.png")))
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
            return traduzir_dificuldade(self.song.get("label") or self.song["variants"]["easy" if self.easy else "normal"])
        return "FÁCIL" if self.easy else "NORMAL"

    @property
    def song(self):
        return self.catalog[self.song_index]

    @property
    def record_key(self):
        mode = "easy" if self.easy else "normal"
        return f"{self.song['id']}:{mode}:fnf-v2"

    @property
    def held_lanes(self):
        return {self.keymap[key] for key in self.pressed_keys if key in self.keymap}

    @property
    def keymap(self):
        return {key: lane for lane, row in enumerate(self.bindings) for key in row}

    def key_label(self, lane):
        return " / ".join(nome_tecla(key) for key in self.bindings[lane])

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
        audio = ROOT / "assets" / self.meta["audio"]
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
        audio = ROOT / "assets" / meta["audio"]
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
        processar_evento(self, event)

    def to_canvas(self, pos):
        width, height = self.window.get_size()
        ratio = min(width / 1280, height / 720)
        return ((pos[0] - (width - 1280 * ratio) / 2) / ratio,
                (pos[1] - (height - 720 * ratio) / 2) / ratio)


    def choose_song(self, index):
        if self.song_index == index:
            self.start()
        else:
            self.select_song(index)


    def change_difficulty(self):
        self.stop_music()
        self.easy = not self.easy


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



    def result_action(self):
        self.return_to_play()

    def render(self):
        self.buttons = []
        t = time.perf_counter()
        self.draw.background(t)
        if self.state == "pause":
            telas.play(self, t)
            telas.pause_overlay(self, t)
        else:
            tela = telas.TELAS.get(self.state)
            if tela:
                tela(self, t)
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


