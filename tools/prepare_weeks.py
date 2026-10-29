import concurrent.futures
import json
from tools.prepare_bonus import ROOT, prepare

KAPI = ("Zyflx/FNF-VS-Kapi-V1-Source", "b8cba51ccfaf531a0ba499183425fcb192780fb2")
TABI = ("FirePlayz132/FnfVsTabi", "31f8d17860de95ac3f41ab3c1f524020c2393bda")


def track(song_id, title, group, artist, repo, prefix, extension):
    return dict(id=song_id, title=title, group=group, artist=artist, repo=repo,
                collection="weeks", week=group,
                charts={"easy": f"{prefix}/{song_id}/{song_id}.json",
                        "normal": f"{prefix}/{song_id}/{song_id}-hard.json"},
                audio=f"assets/songs/{song_id}", extension=extension)


TRACKS = [
    track(song_id, title, "KAPI", "PaperKitty / Arcade Showdown team", KAPI, "assets/preload/data", "ogg")
    for song_id, title in (("wocky", "Wocky"), ("beathoven", "Beathoven"), ("hairball", "Hairball"), ("nyaw", "Nyaw"))
] + [
    track(song_id, title, "TABI", "Tenzubushi / Vs. Tabi team", TABI, "assets/data", "mp3")
    for song_id, title in (("my-battle", "My Battle"), ("last-chance", "Last Chance"), ("genocide", "Genocide"))
]


def build():
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        songs = list(pool.map(prepare, TRACKS))
    path = ROOT / "charts/catalog.json"
    catalog = [song for song in json.loads(path.read_text()) if song["id"] in ("headache", "nerves", "release")]
    path.write_text(json.dumps(catalog + songs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
