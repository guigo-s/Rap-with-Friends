"""Rebuild bundled extra tracks from pinned sources. Requires ffmpeg/ffprobe."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request
import zipfile

from tools.import_fnf import convert

ROOT = Path(__file__).resolve().parents[1]
TRICKY = ("FirePlayz132/FnfVsTricky", "249debe8d0beedde235e64d434b76a4407f12991")
ZARDY = ("0AceSpades0/FnfZardyEngine", "2daff64fae4d0a40a93940ed31c0e6581d9fb020")
MARIO = ("Meloomazy/Marios-Madness-Psych-Folder-Port", "43991b4dffbaa413a2b35e3d7a95d05cecc0e95f")
MARIO_CNE = ("Tsaku53/Mario-Madness-V2-Codename-port", "1d0b7703dfa39c78e1da05a547808c2b17956dd1")
PIBBY = ("Pibby-Apocalypse/Pibby-Apocalypse-Demo", "2117a35f3b45e676602ba67b7f4dce8ca70d0e55")
HIT_SINGLE = ("supremebabyman/silly-billy-fnf", "d9976359ea6ecf7bc74a2a0b80e8a90c9ed40cd2")
FLY_ARCHIVE_SHA256 = "be7a29defb3b3c32cd30c05dfebddc031ab2806b82300c5a027019557f76a264"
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
    dict(id="come-along-with-me", title="Come Along With Me", artist="Awe / Pibby: Apocalypse team", group="PIBBY: APOCALYPSE", repo=PIBBY,
         charts={"normal": "assets/preload/data/Come-Along-With-Me/Come-Along-With-Me.json"},
         audio="assets/songs/Come-Along-With-Me", extension="ogg", label="ORIGINAL"),
    dict(id="silly-billy", title="Silly Billy", artist="Churgney Gurgney, Ironik, duccly, SPACENAUTICA, honkish / Hit Single", group="HIT SINGLE", repo=HIT_SINGLE,
         charts={"normal": "assets/data/silly-billy/silly-billy.json"},
         audio="assets/songs/silly-billy", extension="mp3", label="ORIGINAL"),
    dict(id="fly-of-beelzebub", title="Fly of Beelzebub", artist="DM DOKURO / Calamity; chart MCXopjesh, T0a5t3r", group="CALAMITY", format="osu4k", bpm=180,
         archive="https://dl.sayobot.cn/beatmaps/download/novideo/2130847", archive_sha256=FLY_ARCHIVE_SHA256,
         source_url="https://osu.ppy.sh/beatmapsets/2130847",
         charts={"easy": "DM Dokuro - Fly Of Beelzebub (MCXopjesh) [Classic].osu", "normal": "DM Dokuro - Fly Of Beelzebub (MCXopjesh) [Expert].osu"},
         audio_member="FlyOfBeelzebub.mp3", variants={"easy": "CLASSIC 4K", "normal": "EXPERT 4K"}),
]


def osu_sections(content):
    """Preserve 4K head times/holds; mirror the melody on the opponent lanes.

    The chart author published these former FNF charts as osu!mania. No timing
    quantization or automatic thinning is applied, including in Classic mode.
    """
    section = ""
    fields = {}
    notes = []
    for raw in content.splitlines():
        line = raw.strip()
        if not line or line.startswith("//"):
            continue
        if line.startswith("["):
            section = line
        elif section in ("[General]", "[Difficulty]") and ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip()
        elif section == "[HitObjects]":
            row = line.split(",")
            stamp, flags = int(row[2]), int(row[3])
            end = int(row[5].split(":", 1)[0]) if flags & 128 else stamp
            if stamp < 0 or not 0 <= int(row[0]) <= 512 or end < stamp:
                raise ValueError("Invalid osu!mania note")
            notes.append([stamp, min(3, int(row[0]) // 128), end - stamp])
    if fields.get("Mode") != "3" or fields.get("CircleSize") != "4":
        raise ValueError("Only four-key osu!mania maps are supported")
    return [{"mustHitSection": side, "sectionNotes": notes} for side in (True, False)]


def convert_track(data, entry, duration, difficulty="normal"):
    if entry.get("format") == "osu4k":
        data = {"song": {"bpm": entry["bpm"], "song": entry["title"], "notes": osu_sections(data)}}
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
    result.update(title=entry["title"], audio=f"music/{entry.get('collection', 'bonus')}/{entry['id']}.ogg", preserve_all_notes=True,
                  chart_credit=entry["artist"], chart_source=entry.get("source_url") or f"https://github.com/{entry['repo'][0]}/tree/{entry['repo'][1]}")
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


def prepare_osu(entry):
    cache = Path(tempfile.gettempdir()) / "rwf-extra-source" / entry["id"]
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / "charts.osz"
    if not archive.exists():
        with urllib.request.urlopen(entry["archive"], timeout=90) as response:
            archive.write_bytes(response.read())
    if hashlib.sha256(archive.read_bytes()).hexdigest() != entry["archive_sha256"]:
        raise ValueError("The Fly of Beelzebub source archive changed; review it before rebuilding")
    destination = ROOT / "assets/music/bonus" / f"{entry['id']}.ogg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as source:
        audio = cache / "source.mp3"
        audio.write_bytes(source.read(entry["audio_member"]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio), "-vn", "-ac", "1", "-ar", "22050", "-c:a", "libvorbis", "-q:a", "5", str(destination)], check=True)
        duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(destination)], text=True))
        catalog = {key: entry[key] for key in ("id", "title", "artist", "group", "variants")}
        for mode, member in entry["charts"].items():
            raw = source.read(member).decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
            relative_source = f"charts/source-bonus/{entry['id']}/{mode}.osu"
            path = ROOT / relative_source
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(raw, encoding="utf-8")
            result = convert_track(raw, entry, duration, mode)
            result.update(source_file=relative_source, source_sha256=hashlib.sha256(raw.encode()).hexdigest())
            relative = f"bonus/{entry['id']}{'-easy' if mode == 'easy' else ''}.json"
            (ROOT / "charts" / relative).write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
            catalog[mode], catalog["bpm"] = relative, result["bpm"]
            print(entry["id"], mode, len(result["notes"]), f"{duration:.2f}s", flush=True)
    return catalog


def prepare(entry):
    if entry.get("format") == "osu4k":
        return prepare_osu(entry)
    collection = entry.get("collection", "bonus")
    cache = Path(tempfile.gettempdir()) / "rwf-extra-source" / entry["repo"][1] / entry["id"]
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        audio = list(pool.map(lambda part: download(entry, f"{entry['audio']}/{part}.{entry['extension']}", cache / f"{part}.{entry['extension']}"), ("Inst", "Voices")))
    destination = ROOT / f"assets/music/{collection}" / f"{entry['id']}.ogg"
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(audio[0]), "-i", str(audio[1]),
                    "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=longest:normalize=1",
                    "-vn", "-ac", "1", "-ar", "22050", "-c:a", "libvorbis", "-q:a", "5", str(destination)], check=True)
    duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(destination)], text=True))
    catalog = {key: entry[key] for key in ("id", "title", "artist", "group")}
    for key in ("label", "variants", "week"):
        if key in entry:
            catalog[key] = entry[key]
    for mode, remote in entry["charts"].items():
        cached = download(entry, remote, cache / Path(remote).name)
        content = cached.read_text(encoding="utf-8-sig").rstrip("\0")
        source = ROOT / f"charts/source-{collection}" / entry["id"] / Path(remote).name
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text(content, encoding="utf-8")
        result = convert_track(json.loads(content), entry, duration, mode)
        result.update(source_file=source.relative_to(ROOT).as_posix(), source_sha256=hashlib.sha256(content.encode()).hexdigest())
        if collection == "weeks":
            result["source_difficulty"] = "normal" if mode == "easy" else "hard"
        relative = f"{collection}/{entry['id']}{'-easy' if mode == 'easy' else ''}.json"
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
