"""Render actual gameplay snapshots and a silent HUD animation for sharing."""
import argparse
import base64
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from main import Game, pg


def prepare(game, song_id, timestamp, health=None):
    game.song_index = next(i for i, song in enumerate(game.catalog) if song["id"] == song_id)
    game.easy = False
    game.start()
    if game.state != "play":
        raise RuntimeError(game.notice)
    origin = game.origin
    game.update(origin)
    game.pressed_keys = {pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT}
    keys = (pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT)
    for note in game.session.notes:
        if note.time > timestamp:
            break
        if note.side == "player":
            game.update(origin + note.time)
            game.event(pg.event.Event(pg.KEYDOWN, key=keys[note.lane]))
    game.update(origin + timestamp)
    if health is not None:
        game.session.health = health
    game.render()
    return origin


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pillow-dir", type=Path)
    parser.add_argument("--emit-base64", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    game = Game(testing=True)
    exported = []
    try:
        for screen, story, filename in (("menu", False, "menu.png"), ("songs", False, "freeplay.png"), ("songs", True, "story-mode.png"), ("help", False, "options.png"), ("controls", False, "controls.png")):
            game.state, game.story_mode = screen, story
            game.render()
            path = args.output / filename
            pg.image.save(game.canvas, str(path))
            exported.append(path)
        game.story_mode = False
        prepare(game, "headache", 0, 0.8)
        prepare(game, "headache", game.duration - 0.01, 0.8)
        game.finish()
        game.screen_started -= 1.5
        game.render()
        path = args.output / "victory.png"
        pg.image.save(game.canvas, str(path))
        exported.append(path)
        game.start()
        game.song_time = 12.8
        game.pause()
        game.render()
        path = args.output / "pause.png"
        pg.image.save(game.canvas, str(path))
        exported.append(path)
        game.start()
        origin = game.origin
        game.update(origin)
        for note in game.session.notes:
            game.update(origin + note.time + 0.16)
            if game.state == "gameover":
                break
        if game.state != "gameover":
            raise RuntimeError("A simulação sem acertos deveria terminar em game over.")
        game.screen_started -= 1.5
        game.render()
        path = args.output / "gameover.png"
        pg.image.save(game.canvas, str(path))
        exported.append(path)
        for song_id, timestamp, health in (("headache", 44.2, 0.65), ("nerves", 33.7, 0.18), ("release", 67.2, 0.8)):
            prepare(game, song_id, timestamp, health)
            path = args.output / f"gameplay-{song_id}.png"
            pg.image.save(game.canvas, str(path))
            exported.append(path)
        game.audience = "empty"
        prepare(game, "headache", 44.2, 0.65)
        path = args.output / "gameplay-sem-plateia.png"
        pg.image.save(game.canvas, str(path))
        exported.append(path)
        game.audience = "crowd"
        game.session.wrong_press(game.song_time)
        game.trigger_miss_pose(0)
        game.render()
        path = args.output / "miss-preview.png"
        pg.image.save(game.canvas, str(path))
        exported.append(path)
        game.player_miss = (None, -100)
        if args.pillow_dir:
            sys.path.insert(0, str(args.pillow_dir))
            from PIL import Image
            origin = prepare(game, "headache", 44, 0.18)
            frames = []
            for index in range(10):
                game.update(origin + 44 + index * 0.05)
                game.session.health = 0.18
                game.render()
                hud = game.canvas.subsurface(pg.Rect(200, 570, 880, 150))
                frames.append(Image.frombytes("RGB", hud.get_size(), pg.image.tobytes(hud, "RGB")))
            path = args.output / "health-pulse.gif"
            frames[0].save(path, save_all=True, append_images=frames[1:], duration=50, loop=0, disposal=2)
            exported.append(path)
            bounce_frames = []
            for index in range(12):
                beat = index / 12
                game.draw.stage(beat, audience="empty")
                game.draw.stage_character("player", 980, 624, beat)
                area = game.canvas.subsurface(pg.Rect(750, 220, 500, 410))
                bounce_frames.append(Image.frombytes("RGB", area.get_size(), pg.image.tobytes(area, "RGB")))
            path = args.output / "character-bounce.gif"
            bounce_frames[0].save(path, save_all=True, append_images=bounce_frames[1:], duration=[40,40,40,40,40,50]*2, loop=0, disposal=2)
            exported.append(path)
            effect_frames = []
            game.audience = "crowd"
            origin = prepare(game, "headache", 44, 0.65)
            for index in range(15):
                game.update(origin + 44 + index / 30)
                game.session.feedback = ("PERFEITO", "BOA", "QUASE")[(index // 5) % 3]
                age = (index % 5) / 30
                game.session.feedback_until = game.song_time - age + 0.55
                game.splashes = [("player", (index // 5) % 4, game.song_time - age)]
                game.render()
                image = Image.frombytes("RGB", game.canvas.get_size(), pg.image.tobytes(game.canvas, "RGB"))
                effect_frames.append(image.resize((512, 288)))
            contact = Image.new("RGB", (512, 288 * len(effect_frames)))
            for index, frame in enumerate(effect_frames):
                contact.paste(frame, (0, index * 288))
            palette = contact.quantize(colors=128)
            effect_frames = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in effect_frames]
            path = args.output / "hit-effects.gif"
            effect_frames[0].save(path, save_all=True, append_images=effect_frames[1:], duration=[30,30,40]*5, loop=0, disposal=2)
            exported.append(path)
            for who, crop_rect in (("opponent", pg.Rect(60, 175, 480, 480)), ("player", pg.Rect(760, 175, 480, 480))):
                motion_frames = []
                origin = prepare(game, "headache", 44.2, 0.65)
                previous = 44.2
                keys = (pg.K_LEFT, pg.K_DOWN, pg.K_UP, pg.K_RIGHT)
                for index in range(48):
                    timestamp = 44.2 + index * 0.05
                    for note in game.session.notes:
                        if note.side == "player" and not note.resolved and previous < note.time <= timestamp:
                            game.update(origin + note.time)
                            game.event(pg.event.Event(pg.KEYDOWN, key=keys[note.lane]))
                    game.update(origin + timestamp)
                    game.render()
                    crop = game.canvas.subsurface(crop_rect)
                    motion_frames.append(Image.frombytes("RGB", crop.get_size(), pg.image.tobytes(crop, "RGB")).resize((320, 320)))
                    previous = timestamp
                contact = Image.new("RGB", (320 * 12, 320 * 4))
                for index, frame in enumerate(motion_frames):
                    contact.paste(frame, ((index % 12) * 320, (index // 12) * 320))
                palette = contact.quantize(colors=128)
                motion_frames = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in motion_frames]
                path = args.output / f"{who}-motion.gif"
                motion_frames[0].save(path, save_all=True, append_images=motion_frames[1:], duration=50, loop=0, disposal=2)
                exported.append(path)
        for path in exported:
            print(f"Preview: {path.name} ({path.stat().st_size} bytes)")
            if args.emit_base64:
                # Keep CI logs small enough for the GitHub connector to read.
                if path.name not in ("hit-effects.gif", "gameplay-headache.png", "player-motion.gif", "victory.png", "gameover.png"):
                    continue
                data = base64.b64encode(path.read_bytes()).decode("ascii")
                chunks = [data[i:i + 7000] for i in range(0, len(data), 7000)]
                for index, chunk in enumerate(chunks):
                    print(f"RWF_PREVIEW|{path.name}|{index}|{len(chunks)}|{chunk}")
    finally:
        game.stop_music()
        pg.quit()


if __name__ == "__main__":
    main()
