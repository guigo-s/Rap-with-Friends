import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
# O Python portátil do Windows pode omitir a pasta do jogo do caminho de importação.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
try:
    import pygame as pg
except ImportError:
    print("Falta o Pygame. Execute CONFIGURAR.bat.")
    raise SystemExit(1)

from rapfriends.jogo import Game
from tools.smoke_test import smoke_test


def main():
    parser = argparse.ArgumentParser(description="Rap with Friends")
    parser.add_argument("--smoke-test", action="store_true")
    parser.add_argument("--screenshot", type=Path)
    parser.add_argument("--screen", choices=("menu", "songs", "play", "pause", "help", "controls", "result", "gameover"), default="menu")
    parser.add_argument("--song", choices=[song["id"] for song in json.loads((ROOT / "charts/catalog.json").read_text())], default="headache")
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
