from pathlib import Path
import pygame as pg

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BINDINGS = [[pg.K_a, pg.K_LEFT], [pg.K_s, pg.K_DOWN], [pg.K_w, pg.K_UP], [pg.K_d, pg.K_RIGHT]]
RESERVED_KEYS = {pg.K_ESCAPE, pg.K_RETURN, pg.K_KP_ENTER, pg.K_BACKSPACE, pg.K_F11, pg.K_c, pg.K_m, pg.K_p}
PLAYER_X = (790, 900, 1010, 1120)
OPPONENT_X = (160, 270, 380, 490)
RECEPTOR_Y = 125
