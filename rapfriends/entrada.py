import time
import pygame as pg

from rapfriends.config import RESERVED_KEYS
from rapfriends.controls import rebind


def processar_evento(jogo, event):
    if event.type == pg.QUIT:
        jogo.running = False
        return
    if jogo.ui_transition:
        return
    if event.type == pg.MOUSEWHEEL and jogo.state in ("songs", "extras"):
        jogo.select_song(jogo.song_index - event.y)
        jogo.ui_feedback()
        return
    if event.type == pg.KEYUP:
        jogo.pressed_keys.discard(event.key)
        return
    if event.type == pg.WINDOWFOCUSLOST and jogo.state == "play":
        jogo.pause()
        return
    if event.type == pg.WINDOWFOCUSLOST:
        jogo.menu_sequence.reset()
    if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
        jogo.menu_sequence.reset()
        x, y = jogo.to_canvas(event.pos)
        for rect, action in jogo.buttons:
            if rect.collidepoint(x, y):
                jogo.ui_feedback(True)
                jogo.click_feedback = (rect.copy(), time.perf_counter())
                jogo.activate_ui(action)
                break
        return
    if event.type != pg.KEYDOWN:
        return
    key = event.key
    if jogo.state == "menu":
        direction = {pg.K_UP: "up", pg.K_DOWN: "down", pg.K_LEFT: "left", pg.K_RIGHT: "right"}.get(key)
        if jogo.menu_sequence.feed(direction, getattr(event, "repeat", False)):
            jogo.open_extras()
            return
    else:
        jogo.menu_sequence.reset()
    if jogo.state not in ("play", "pause") and not jogo.capturing_key and key in (pg.K_UP, pg.K_DOWN, pg.K_LEFT, pg.K_RIGHT, pg.K_RETURN):
        jogo.ui_feedback(key == pg.K_RETURN)
    if jogo.state == "controls" and jogo.capturing_key:
        if key == pg.K_ESCAPE:
            jogo.capturing_key = False
            jogo.notice = "Troca cancelada."
        elif rebind(jogo.bindings, jogo.binding_row, jogo.binding_slot, key, RESERVED_KEYS):
            jogo.capturing_key = False
            jogo.pressed_keys.clear()
            jogo.notice = "Tecla salva. Se já estava em uso, as duas teclas foram trocadas."
            jogo.save()
        else:
            jogo.notice = "Tecla reservada ao menu ou a atalhos. Escolhe outra; ESC cancela."
        return
    if jogo.state == "controls":
        if key == pg.K_ESCAPE:
            jogo.state = "help"
        elif key == pg.K_UP:
            jogo.binding_row = (jogo.binding_row - 1) % 4
        elif key == pg.K_DOWN:
            jogo.binding_row = (jogo.binding_row + 1) % 4
        elif key in (pg.K_LEFT, pg.K_RIGHT):
            jogo.binding_slot = 1 - jogo.binding_slot
        elif key == pg.K_RETURN:
            jogo.capturing_key = True
            jogo.notice = "Pressiona a nova tecla; ESC cancela."
        elif key == pg.K_BACKSPACE:
            jogo.reset_bindings()
        return
    if key == pg.K_F11:
        jogo.fullscreen = not jogo.fullscreen
        jogo.window = pg.display.set_mode((0, 0), pg.FULLSCREEN) if jogo.fullscreen else pg.display.set_mode((1280, 720), pg.RESIZABLE)
        jogo.save()
    elif key == pg.K_c:
        jogo.toggle_audience()
    elif key == pg.K_m:
        jogo.muted = not jogo.muted
        if jogo.audio_ok:
            pg.mixer.music.set_volume(0 if jogo.muted else 0.7)
        if jogo.ending_channel:
            jogo.ending_channel.set_volume(0 if jogo.muted else 1)
        jogo.save()
    elif jogo.state == "menu":
        if key in (pg.K_UP, pg.K_w):
            jogo.selected = (jogo.selected - 1) % 2
        elif key in (pg.K_DOWN, pg.K_s):
            jogo.selected = (jogo.selected + 1) % 2
        elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
            jogo.easy = not jogo.easy
        elif key in (pg.K_RETURN, pg.K_SPACE):
            jogo.activate_ui(lambda: jogo.menu_action(jogo.selected))
        elif key == pg.K_ESCAPE:
            jogo.running = False
    elif jogo.state in ("songs", "extras"):
        if key in (pg.K_UP, pg.K_w):
            jogo.select_song(jogo.song_index - 1)
        elif key in (pg.K_DOWN, pg.K_s):
            jogo.select_song(jogo.song_index + 1)
        elif key in (pg.K_LEFT, pg.K_RIGHT, pg.K_a, pg.K_d):
            if not jogo.extra_mode or "variants" in jogo.song:
                jogo.stop_music()
                jogo.easy = not jogo.easy
        elif key == pg.K_SPACE:
            jogo.toggle_preview()
        elif key == pg.K_RETURN:
            jogo.activate_ui(jogo.start)
        elif key == pg.K_ESCAPE:
            jogo.activate_ui(jogo.enter_menu)
    elif jogo.state == "help":
        if key == pg.K_ESCAPE:
            jogo.enter_menu()
        elif key in (pg.K_UP, pg.K_DOWN):
            jogo.option_selected = (jogo.option_selected + (1 if key == pg.K_DOWN else -1)) % 7
        elif key == pg.K_RETURN:
            jogo.activate_option(jogo.option_selected)
        elif key in (pg.K_LEFT, pg.K_RIGHT):
            if jogo.option_selected == 1:
                jogo.adjust_scroll_speed(0.1 if key == pg.K_RIGHT else -0.1)
            elif jogo.option_selected == 2:
                jogo.offset = max(-250, min(250, jogo.offset + (10 if key == pg.K_RIGHT else -10)))
                jogo.save()
            else:
                jogo.activate_option(jogo.option_selected)
        elif key in (pg.K_EQUALS, pg.K_KP_PLUS, pg.K_PLUS):
            jogo.offset = min(250, jogo.offset + 10)
            jogo.save()
        elif key in (pg.K_MINUS, pg.K_KP_MINUS):
            jogo.offset = max(-250, jogo.offset - 10)
            jogo.save()
    elif jogo.state == "play":
        if key in (pg.K_ESCAPE, pg.K_p):
            jogo.pause()
        elif key in jogo.keymap:
            jogo.pressed_keys.add(key)
            lane = jogo.keymap[key]
            jogo.last_held_lane = lane
            if getattr(event, "repeat", False) or jogo.song_time < 0:
                return
            jogo.flash[lane] = jogo.song_time + 0.12
            if jogo.session.hit(lane, jogo.song_time):
                jogo.player_miss = (None, -100)
                jogo.splash("player", lane)
                jogo.poses["player"] = (lane, jogo.song_time + 0.22)
                jogo.draw.animation_state.pop("player", None)
            elif not jogo.ghost_tapping and not any(n.side == "player" and n.lane == lane and n.hit and n.length and not n.hold_broken and not n.hold_done and jogo.song_time <= n.time + n.length for n in jogo.session.notes):
                jogo.session.wrong_press(jogo.song_time)
                jogo.trigger_miss_pose(lane)
                if jogo.session.health <= 0:
                    jogo.die()
    elif jogo.state == "pause":
        if key in (pg.K_ESCAPE, pg.K_p):
            jogo.pause()
        elif key in (pg.K_UP, pg.K_DOWN, pg.K_w, pg.K_s):
            jogo.pause_selected = (jogo.pause_selected + (1 if key in (pg.K_DOWN, pg.K_s) else -1)) % 3
            jogo.ui_feedback()
        elif key in (pg.K_RETURN, pg.K_SPACE):
            jogo.ui_feedback(True)
            jogo.activate_ui((jogo.pause, jogo.start, jogo.return_to_play)[jogo.pause_selected])
        elif key == pg.K_r:
            jogo.activate_ui(jogo.start)
        elif key == pg.K_BACKSPACE:
            jogo.activate_ui(jogo.return_to_play)
    elif jogo.state == "gameover":
        if key == pg.K_ESCAPE:
            jogo.activate_ui(jogo.return_to_play)
        elif time.perf_counter() - jogo.screen_started < 0.65:
            return
        elif key in (pg.K_RETURN, pg.K_SPACE, pg.K_r):
            jogo.ui_feedback(True)
            jogo.activate_ui(jogo.start)
    elif jogo.state == "result":
        if key in (pg.K_UP, pg.K_DOWN, pg.K_w, pg.K_s):
            jogo.result_selected = 1 - jogo.result_selected
        elif key == pg.K_r:
            jogo.activate_ui(jogo.start)
        elif key in (pg.K_RETURN, pg.K_SPACE):
            jogo.activate_ui(jogo.result_action if jogo.result_selected == 0 else jogo.start)
        elif key == pg.K_ESCAPE:
            jogo.activate_ui(jogo.return_to_play)

