"""Rebuild bundled extra tracks from pinned sources. Requires ffmpeg/ffprobe."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request

from tools.import_fnf import convert

ROOT = Path(__file__).resolve().parents[1]
TRICKY = ("FirePlayz132/FnfVsTricky", "249debe8d0beedde235e64d434b76a4407f12991")
ZARDY = ("0AceSpades0/FnfZardyEngine", "2daff64fae4d0a40a93940ed31c0e6581d9fb020")
MARIO = ("Meloomazy/Marios-Madness-Psych-Folder-Port", "43991b4dffbaa413a2b35e3d7a95d05cecc0e95f")
MARIO_CNE = ("Tsaku53/Mario-Madness-V2-Codename-port", "1d0b7703dfa39c78e1da05a547808c2b17956dd1")
TRACKS = [
    dict(id="madness", title="Madness", artist="Rozebud / Tricky", group="TRICKY", repo=TRICKY,
         charts={"easy": "assets/data/madness/madness.json", "normal": "assets/data/madness/madness-hard.json"},
         audio="assets/songs/madness", extension="mp3", variants={"easy": "FNF NORMAL", "normal": "FNF HARD"}),
    dict(id="expurgation", title="Expurgation", artist="JADS / Tricky", group="TRICKY", repo=TRICKY,
         charts={"normal": "assets/data/expurgation/expurgation-hard.json"}, audio="assets/songs/expurgation", extension="mp3", label="FNF HARD"),
    dict(id="foolhardy", title="Foolhardy", artist="Rozebud / Vs. Zardy", group="ZARDY", repo=ZARDY,
         charts={"normal": "assets/preload/data/foolhardy/foolhardy.json"}, audio="assets/songs/foolhardy", extension="ogg", label="ORIGINAL"),
    dict(id="powerdown", title="Powerdown", artist="Mario's Madness V2 team", group="MARIO'S MADNESS V2", repo=MARIO,
         charts={"normal": "data/powerdown/powerdown.json"}, audio="songs/powerdown", extension="ogg", label="ORIGINAL"),
    dict(id="its-a-me", title="It's-a-Me", artist="Mario's Madness V2 team", group="MARIO'S MADNESS V2", repo=MARIO_CNE,
         charts={"normal": "songs/its-a-me/charts/hard.json"}, audio="songs/its-a-me/song", extension="ogg", label="FNF HARD", bpm=160),
]


def convert_track(data, entry, duration, difficulty="normal"):
    if "strumLines" in data:
        # Codename stores absolute milliseconds in independent strum lines.
        sections = []
        types = ["normal"] + data.get("noteTypes", [])
        for line in data["strumLines"]:
            if line["type"] not in (0, 1):
                continue  # Spectator/girlfriend notes are not a battle lane.
            notes = []
            for note in line["notes"]:
                kind = note.get("type", 0)
                name = types[kind].lower() if 0 <= kind < len(types) else ""
                if any(word in name for word in ("veneno", "hurt", "death")):
                    continue
                notes.append([note["time"], note["id"], note.get("sLen", 0)])
            sections.append({"mustHitSection": line["type"] == 1, "sectionNotes": notes})
        data = {"song": {"bpm": entry["bpm"], "song": entry["title"], "notes": sections}}
    result = convert(data, entry["id"], duration, difficulty)
    result.update(title=entry["title"], audio=f"music/bonus/{entry['id']}.ogg", preserve_all_notes=True,
                  chart_credit=entry["artist"], chart_source=f"https://github.com/{entry['repo'][0]}/tree/{entry['repo'][1]}")
    # Legacy Tricky indices >=8 are burning/death notes, not singable notes.
    return result


def download(entry, remote, destination):
    if destination.exists():
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    repo, revision = entry["repo"]
    url = f"https://raw.githubusercontent.com/{repo}/{revision}/{remote}"
    with urllib.request.urlopen(url, timeout=90) as response:
        data = response.read()
    temporary = destination.with_suffix(destination.suffix + ".part")
    temporary.write_bytes(data)
    temporary.replace(destination)
    return destination


def prepare(entry):
    cache = Path(tempfile.gettempdir()) / "rwf-extra-source" / entry["repo"][1] / entry["id"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        audio = list(pool.map(lambda part: download(entry, f"{entry['audio']}/{part}.{entry['extension']}", cache / f"{part}.{entry['extension']}"), ("Inst", "Voices")))
    destination = ROOT / "assets/music/bonus" / f"{entry['id']}.ogg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio[0]), "-i", str(audio[1]),
                    "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=longest:normalize=1",
                    "-vn", "-ac", "1", "-ar", "22050", "-c:a", "libvorbis", "-q:a", "5", str(destination)], check=True)
    duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(destination)], text=True))
    catalog = {key: entry[key] for key in ("id", "title", "artist", "group")}
    for key in ("label", "variants"):
        if key in entry:
            catalog[key] = entry[key]
    for mode, remote in entry["charts"].items():
        cached = download(entry, remote, cache / Path(remote).name)
        content = cached.read_text(encoding="utf-8-sig").rstrip("\0")
        source = ROOT / "charts/source-bonus" / entry["id"] / Path(remote).name
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(content, encoding="utf-8")
        result = convert_track(json.loads(content), entry, duration, mode)
        result.update(source_file=source.relative_to(ROOT).as_posix(), source_sha256=hashlib.sha256(content.encode()).hexdigest())
        relative = f"bonus/{entry['id']}{'-easy' if mode == 'easy' else ''}.json"
        chart = ROOT / "charts" / relative
        chart.parent.mkdir(parents=True, exist_ok=True)
        chart.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        catalog[mode] = relative
        catalog["bpm"] = result["bpm"]
        print(entry["id"], mode, len(result["notes"]), f"{duration:.2f}s", flush=True)
    catalog.setdefault("easy", catalog["normal"])
    return catalog


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        catalog = list(pool.map(prepare, TRACKS))
    (ROOT / "charts/bonus-catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
