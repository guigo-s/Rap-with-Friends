import math
import time
import pygame as pg

from rapfriends.config import PLAYER_X, OPPONENT_X, RECEPTOR_Y
from rapfriends.audio import LOBBY_BPM
from rapfriends.feedback import judgement_style
from rapfriends.idioma import nome_tecla
from rapfriends.visuals import INK, PAPER, MUTED, CORAL, LIME, CYAN, PURPLE, LANES


def menu(jogo, t):
    d = jogo.draw
    d.menu_backdrop()
    beat = jogo.lobby_beat(t)
    pulse = math.exp(-8 * (beat % 1))
    d.funk_text("RAP WITH", 50, (255, 255, 255), (218, 78), angle=7, role="logo", max_width=400)
    d.funk_text("FRIENDS", 61, (255, 105, 180), (238, 145), angle=7, role="logo", max_width=430)
    focus = jogo.smooth_ui("main-focus", jogo.selected, t)
    mouse = jogo.to_canvas(pg.mouse.get_pos())
    for i, label in enumerate(("JOGAR", "OPÇÕES")):
        selected = i == jogo.selected
        y = round(325 + i * 164 - focus * 26)
        size = 106 if selected else 79
        size += round(pulse * 3) if selected else 0
        rect = d.funk_text(label, size, (255, 255, 255) if selected else (245, 118, 185),
                           (640, y), angle=-3 if selected else 1)
        if rect.collidepoint(mouse) and jogo.hovered_button != (jogo.state, i):
            jogo.selected = i
        jogo.buttons.append((rect.inflate(36, 18), lambda i=i: jogo.menu_action(i)))
    d.text("ENTER selecionar   /   SETAS navegar   /   ESC sair", 18, INK, (35, 665), bold=True)
    d.text("RAP WITH FRIENDS  •  F11 tela inteira  •  M som", 16, INK, (35, 696))



def songs(jogo, t):
    d = jogo.draw
    d.menu_backdrop(pink=True)
    d.funk_text("JOGAR", 55, (255, 255, 255), (170, 66), angle=-4)
    focus = jogo.smooth_ui("extra-list" if jogo.extra_mode else "song-list", jogo.song_index, t)
    for i, song in enumerate(jogo.catalog):
        offset = i - focus
        y = round(344 + offset * 112)
        if y < 145 or y > 615:
            continue
        selected = i == jogo.song_index
        x = round(355 + abs(offset) * 27)
        rect = d.funk_text(song["title"].upper(), 57 if selected else 43,
                           (255, 255, 255) if selected else (191, 106, 151),
                           (x, y), angle=-3 if selected else 0, max_width=650)
        jogo.buttons.append((rect, lambda i=i: jogo.choose_song(i)))
        if selected:
            d.hud_text(">", 38, (255, 255, 255), (rect.left - 30, y))
    pg.draw.polygon(jogo.canvas, INK, [(760, 14), (1280, 14), (1280, 89), (735, 89)])
    d.text(f"RECORDE: {jogo.records.get(jogo.record_key, 0):06d}", 23, (255, 255, 255), (1250, 50), "midright", True)
    difficulty = d.funk_text(f"< {jogo.mode_name} >" if not jogo.extra_mode or "variants" in jogo.song else jogo.mode_name,
                              31, (255, 255, 255), (1005, 124))
    if not jogo.extra_mode or "variants" in jogo.song:
        jogo.buttons.append((difficulty.inflate(30, 20), jogo.change_difficulty))
    label = jogo.song.get("group", "FNF NORMAL" if jogo.easy else "FNF DIFÍCIL")
    d.text(label, 18, INK, (1005, 166), "center", True)
    d.stage_character("player", 1000, 581, jogo.lobby_beat(t))
    audience = "COM PLATEIA" if jogo.audience == "crowd" else "SEM PLATEIA"
    stage_rect = d.text(f"{audience} [C]", 18, INK, (1005, 611), "center", True)
    jogo.buttons.append((stage_rect.inflate(18, 16), jogo.toggle_audience))
    d.text(jogo.notice[:100] or ("TOCANDO PRÉVIA  •  ESPAÇO parar" if jogo.previewing else "ESPAÇO ouvir a faixa"), 18, INK, (40, 652), bold=True)
    d.text("CIMA/BAIXO faixa   /   ESQ./DIR. dificuldade   /   ENTER jogar   /   ESC voltar", 18, INK, (35, 696), bold=True)



def extras(jogo, t):
    songs(jogo, t)



def help(jogo, t=0):
    d = jogo.draw
    d.menu_backdrop(pink=True)
    d.lettering("OPÇÕES", 60, PAPER, (640, 75), -3)
    rows = [("CONTROLES", "ALTERAR TECLAS"),
            ("VELOCIDADE", f"< {jogo.scroll_speed:.1f}x >"),
            ("SINCRONIA", f"< {jogo.offset:+d} ms >"),
            ("TELA CHEIA", "LIGADO" if jogo.fullscreen else "DESLIGADO"),
            ("SOM", "DESLIGADO" if jogo.muted else "LIGADO"),
            ("PLATEIA", "LIGADO" if jogo.audience == "crowd" else "DESLIGADO"),
            ("IGNORAR TECLAS VAZIAS", "LIGADO" if jogo.ghost_tapping else "DESLIGADO")]
    for i, (label, value) in enumerate(rows):
        y = 178 + i * 67
        active = jogo.option_selected == i
        if active:
            d.selection((180, y - 30, 920, 60))
        rect = d.funk_text(label, 35 if active else 30, PAPER if active else (205, 125, 167), (400, y), -2 if active else 0, max_width=490)
        d.text(value, 25, INK, (820, y), "center", True)
        jogo.buttons.append((rect.union(pg.Rect(690, y - 26, 400, 52)), lambda i=i: jogo.activate_option(i)))
    d.text("SETAS escolher / ajustar   •   ENTER abrir / alternar   •   ESC voltar", 19, INK, (640, 666), "center", True)
    hint = "Ignorar teclas vazias: apertar sem nota não penaliza. Notas perdidas continuam contando." if jogo.option_selected == 6 else "Velocidade: espaçamento das notas. Sincronia: ajuste do áudio em milissegundos."
    d.text(hint, 17, INK, (640, 703), "center")



def controls_screen(jogo, t=0):
    d = jogo.draw
    d.menu_backdrop(pink=True)
    d.lettering("CONTROLES", 58, PAPER, (640, 70), -3)
    d.text("Duas teclas por direção. ENTER ou clique para trocar.", 22, INK, (640, 143), "center", True)
    d.text("PRINCIPAL", 19, INK, (735, 201), "center", True)
    d.text("ALTERNATIVA", 19, INK, (1030, 201), "center", True)
    for lane, label in enumerate(("ESQUERDA", "BAIXO", "CIMA", "DIREITA")):
        y = 268 + lane * 82
        d.lettering(label, 36, PAPER, (320, y), -2)
        for slot in range(2):
            selected = jogo.binding_row == lane and jogo.binding_slot == slot
            rect = pg.Rect(600 + slot * 295, y - 28, 270, 56)
            d.panel(rect, (255, 255, 255) if selected else (210, 145, 183), 5, INK)
            value = "PRESSIONE..." if jogo.capturing_key and selected else nome_tecla(jogo.bindings[lane][slot])
            d.text(value, 22, INK, rect.center, "center", True)
            if not jogo.capturing_key:
                jogo.buttons.append((rect, lambda lane=lane, slot=slot: jogo.begin_binding(lane, slot)))
    if not jogo.capturing_key:
        rect = d.text("RESTAURAR PADRÃO [BACKSPACE]", 20, INK, (640, 601), "center", True)
        jogo.buttons.append((rect.inflate(20, 15), jogo.reset_bindings))
    d.text(jogo.notice[:105], 18, INK, (640, 644), "center", True)
    d.text("SETAS navegar   /   ENTER trocar   /   ESC cancelar ou voltar", 18, INK, (640, 696), "center")



def play(jogo, t=0):
    d, session, t = jogo.draw, jogo.session, jogo.song_time
    beat = max(0, t) * jogo.meta["bpm"] / 60
    d.stage(beat, jogo.song["id"], jogo.audience)
    d.stage_finish()
    for who, x in (("opponent", 296), ("player", 980)):
        d.ground_shadow(who, x, 624)
        lane, until = jogo.poses[who]
        miss_lane, miss_until = jogo.player_miss
        if who == "player" and t < miss_until:
            d.stage_character(who, x, 624, beat, miss_lane, miss=True)
        else:
            d.stage_character(who, x, 624, beat, lane if t < until else None)
    speed = jogo.note_speed
    old_clip = jogo.canvas.get_clip()
    jogo.canvas.set_clip(pg.Rect(100, 70, 1080, 552))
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
            pg.draw.line(jogo.canvas, INK, (x, head_y), (x, tail_y), 18)
            pg.draw.line(jogo.canvas, color, (x, head_y), (x, tail_y), 10)
            highlight = tuple(min(255, c + 55) for c in color)
            pg.draw.line(jogo.canvas, highlight, (x - 2, head_y), (x - 2, tail_y), 3)
            pg.draw.circle(jogo.canvas, color, (x, int(tail_y)), 7)
        if not note.resolved:
            d.arrow(x, y, note.lane, color, 1.65)
    jogo.canvas.set_clip(old_clip)
    for side, positions, flashes in (("opponent", OPPONENT_X, jogo.opponent_flash), ("player", PLAYER_X, jogo.flash)):
        for lane, x in enumerate(positions):
            held = side == "player" and lane in jogo.held_lanes
            lit = held or flashes[lane] > t
            if lit:
                d.receptor_glow(x, RECEPTOR_Y, lane)
            d.arrow(x, RECEPTOR_Y, lane, LANES[lane] if lit else (157, 173, 186), 1.85 if held else 1.8, not lit)
            if side == "player":
                d.text(jogo.key_label(lane), 13, PAPER, (x, 188), "center", True)
    for side, lane, timestamp in jogo.splashes:
        x = (PLAYER_X if side == "player" else OPPONENT_X)[lane]
        d.note_splash(x, RECEPTOR_Y, lane, t - timestamp)
    if t < 0:
        count = max(1, math.ceil(-t / (60 / jogo.meta["bpm"])))
        d.text(str(count), 105, LIME, (640, 272), "center", True)
    elif t < 0.45:
        d.text("VAI!", 72, LIME, (640, 268), "center", True)
    elif session.feedback_until > t:
        age = t - (session.feedback_until - 0.55)
        color, jump, size, angle = judgement_style(session.feedback, age)
        d.lettering(session.feedback, size, color, (640, 250 + jump), angle)
        if session.combo >= 2:
            d.text(f"{session.combo:03d} SEQUÊNCIA", 23, color, (640, 292 + jump), "center", True)
    elapsed = max(0, min(int(t), int(jogo.duration)))
    total = int(jogo.duration)
    d.hud_text(f"{elapsed // 60}:{elapsed % 60:02d} / {total // 60}:{total % 60:02d}", 24, PAPER, (640, 32))
    d.health_bar(session.health, beat)
    d.hud_text(f"Pontos: {session.score:06d}   |   Erros: {session.misses}   |   Acerto: {session.accuracy:.2f}%", 22, PAPER, (640, 700), display=True)
    if jogo.muted or not jogo.audio_ok:
        d.text("SEM SOM [M]" if jogo.audio_ok else "SEM DISPOSITIVO DE ÁUDIO", 14, CORAL, (640, 610), "center")



def pause_overlay(jogo, t=0):
    overlay = pg.Surface((1280, 720), pg.SRCALPHA)
    overlay.fill((0, 0, 0, 175))
    jogo.canvas.blit(overlay, (0, 0))
    d = jogo.draw
    d.hud_text(jogo.meta["title"], 25, PAPER, (1235, 40), "topright")
    d.hud_text(jogo.mode_name, 20, PAPER, (1235, 78), "topright")
    for i, label in enumerate(("CONTINUAR", "REINICIAR MÚSICA", "VOLTAR À SELEÇÃO")):
        selected = i == jogo.pause_selected
        rect = d.funk_text(label, 66 if selected else 50, (255, 255, 255) if selected else (125, 125, 135),
                           (490, 250 + i * 124), angle=-3 if selected else 0, max_width=840)
        jogo.buttons.append((rect, (jogo.pause, jogo.start, jogo.return_to_play)[i]))
    d.text("SETAS escolher   /   ENTER confirmar   /   ESC continuar", 18, PAPER, (640, 683), "center")



def gameover(jogo, t=0):
    d = jogo.draw
    age = max(0, time.perf_counter() - jogo.screen_started)
    fall = 1 - (1 - min(1, age / 0.6)) ** 3
    jogo.canvas.fill((0, 0, 0))
    if d.death_art:
        jogo.canvas.blit(d.death_art, d.death_art.get_rect(midbottom=(640, round(465 + 115 * fall))))
    else:
        d.character("player", 640, 580, 0, 0, miss=True)
    for side in (-1, 1):
        points = [(-2, -8), (-13, -18), (-27, -13), (-31, -1), (-27, 10), (-3, 31), (2, 12), (-6, 1)]
        cx, cy = 640 + side * (3 + 12 * fall), 102 + 16 * fall
        pg.draw.polygon(jogo.canvas, (255, 79, 128), [(cx - side * px, cy + py) for px, py in points])
    if age >= 0.65:
        pulse = round(3 * math.sin(age * math.tau * 0.7))
        retry = d.funk_text("TENTAR DE NOVO?", 73 + pulse, (102, 218, 255), (640, 628), angle=-3)
        jogo.buttons.append((retry.inflate(35, 14), jogo.start))
        back = d.text("ESC voltar à seleção", 18, (151, 168, 190), (640, 698), "center")
        jogo.buttons.append((back.inflate(24, 12), jogo.return_to_play))



def result(jogo, t=0):
    d, s = jogo.draw, jogo.session
    age = max(0, time.perf_counter() - jogo.screen_started)
    reveal = 1 - (1 - min(1, age / 0.8)) ** 3
    grade = "S" if s.accuracy >= 95 else "A" if s.accuracy >= 85 else "B" if s.accuracy >= 70 else "C" if s.accuracy >= 50 else "D"
    jogo.canvas.fill((245, 91, 176))
    pg.draw.polygon(jogo.canvas, (254, 214, 54), [(690, 0), (1280, 0), (1280, 720), (460, 720)])
    for i in range(7):
        y = round(-120 + i * 140 + (age * 26) % 140)
        d.lettering("RAP WITH FRIENDS", 50, (238, 157, 50), (1000, y), -12)
    pg.draw.polygon(jogo.canvas, INK, [(0, 0), (835, 0), (798, 66), (0, 66)])
    d.text(f"{jogo.meta['title'].upper()}  /  {jogo.mode_name}", 24, (255, 255, 255), (28, 31), "midleft", True)
    d.funk_text("RESULTADOS", 76, (255, 255, 255), (303, 124), angle=-5)
    d.funk_text(grade, 185, (255, 255, 255), (955, 165), angle=-9)
    d.stage_character("player", 970, 605, age * LOBBY_BPM / 60)
    d.funk_text("PONTUAÇÃO", 36, (255, 255, 255), (180, 233), angle=-4)
    d.hud_text(f"{round(s.score * reveal):07d}", 70, (255, 255, 255), (300, 312), display=True)
    for i, (label, value) in enumerate((("ACERTOS", str(s.hits)), ("ERROS", str(s.misses)),
                                       ("MAIOR SEQUÊNCIA", f"{s.max_combo}x"), ("PRECISÃO", f"{s.accuracy:.2f}%"))):
        y = 397 + i * 43
        d.hud_text(label, 22, (255, 255, 255), (60, y), "midleft")
        d.hud_text(value, 25, (255, 255, 255), (540, y), "midright")
    badge = "SEM ERROS!" if s.misses == 0 and s.hits else "MÚSICA CONCLUÍDA!"
    d.funk_text(badge, 30, (255, 255, 255), (985, 647), angle=-4)
    if jogo.new_record:
        d.funk_text("NOVO RECORDE!", 27, (255, 255, 255), (440, 226), angle=7)
    for i, label in enumerate(("VOLTAR A JOGAR", "REPETIR")):
        selected = i == jogo.result_selected
        rect = d.funk_text(label, 35 if selected else 27, (255, 255, 255) if selected else (202, 90, 151),
                           (300, 600 + i * 59), angle=-3 if selected else 0)
        jogo.buttons.append((rect, jogo.result_action if i == 0 else jogo.start))
    d.text("SETAS escolher  /  ENTER confirmar  /  R repetir", 17, INK, (1250, 696), "midright", True)



TELAS = {
    "menu": menu,
    "songs": songs,
    "extras": extras,
    "help": help,
    "controls": controls_screen,
    "play": play,
    "gameover": gameover,
    "result": result,
}
