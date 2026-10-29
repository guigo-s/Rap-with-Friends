import pygame as pg


DIFICULDADES = {"FNF HARD": "FNF DIFÍCIL", "FNF NORMAL": "FNF NORMAL", "CLASSIC 4K": "CLÁSSICO 4K", "EXPERT 4K": "ESPECIALISTA 4K"}
NOMES_TECLAS = {"left": "ESQ.", "down": "BAIXO", "up": "CIMA", "right": "DIR.", "space": "ESPAÇO", "return": "ENTER", "home": "INÍCIO", "end": "FIM", "page up": "PÁG. ACIMA", "page down": "PÁG. ABAIXO", "left alt": "ALT ESQ.", "right alt": "ALT DIR.", "left shift": "SHIFT ESQ.", "right shift": "SHIFT DIR.", "left ctrl": "CTRL ESQ.", "right ctrl": "CTRL DIR."}


def traduzir_dificuldade(nome):
    return DIFICULDADES.get(nome, nome)


def nome_tecla(tecla):
    nome = pg.key.name(tecla)
    return NOMES_TECLAS.get(nome, nome.upper())
