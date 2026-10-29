import pygame as pg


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


