"""Orchestrate trusted Composer installations without importing their modules."""

import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from gear import CHORDS
from scipy.signal import resample_poly
from surface import check, integer, note

HERE = Path(__file__).resolve().parents[1]
TOOLS = {
    "seaboard": "seaboard.py",
    "stylophone": "stylo.py",
    "omnichord": "omni.py",
    "handpan": "handpan.py",
    "handmusic": "handmusic.py",
    "theremin": "theremin.py",
    "kaossilator": "kaossilator.py",
    "chiptune": "chip.cjs",
    "liven-ambient": "liven.py",
}
SYNTHS = ("cross", "pad", "sub", "arp", "pluck", "saw", "blip")
PPQ = 960


def find(engine, roots):
    if engine == "seaboard":
        return HERE
    name = engine + "-composer"
    codex = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))

    explicit = {}
    paths = []
    for arg in roots:
        key, sep, value = str(arg).partition("=")
        if sep:
            check(
                key in TOOLS and key not in explicit and value,
                "Use one NAME=PATH per composer",
            )
            explicit[key] = Path(value).expanduser()
        else:
            paths.append(Path(arg).expanduser())

    def locations():
        if engine in explicit:
            path = explicit[engine]
            yield from (
                path,
                path / "skills" / name,
                path / name / "skills" / name,
                path / name,
            )
            return
        for r in paths:
            yield from (r, r / name, r / "skills" / name, r / name / "skills" / name)
        yield HERE.parent / name
        for home in [codex, claude, Path.home() / ".agents"]:
            yield home / "skills" / name
            cache = home / "plugins" / "cache"

            def version(path):
                return tuple(int(v) for v in re.findall(r"\d+", path.parents[1].name))

            yield from sorted(
                cache.glob(f"*/{name}/*/skills/{name}"), key=version, reverse=True
            )

    for folder in locations():
        if (folder / "scripts" / TOOLS[engine]).is_file() and (
            folder / "SKILL.md"
        ).is_file():
            return folder.resolve()
    return None


def save(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
    )


def progression(spec, engine, score, follow):
    check(
        engine in ("stylophone", "seaboard"),
        "Harmony followers use stylophone or seaboard",
    )
    check(follow in ("root", "chord", "pulse"), "Use root, chord or pulse")
    meter = integer(spec.get("meter", 4), 1, 12)
    check(spec.get("harmony"), "Supply harmony as [[root,quality],...]")
    bars = []
    notes = []
    for i, (key, quality) in enumerate(spec["harmony"]):
        check(quality in CHORDS, f"Unknown harmony quality {quality}")
        root = note(key)
        chord = [note(root + k) for k in CHORDS[quality]]
        seq = [(0, chord if follow == "chord" else [root], meter * 0.91)]
        if follow == "pulse":
            seq = [
                (j * 0.5, [root if j % 4 != 3 else chord[-1]], 0.32)
                for j in range(2 * meter)
                if j % 4 != 2
            ]
        bars.append([[t, keys, d, 0.72] for t, keys, d in seq])
        notes.extend([[i * meter + t, keys, d, 0.72] for t, keys, d in seq])
    if engine == "seaboard":
        check(
            "notes" not in score and "tracks" not in score,
            "Follower generates Seaboard notes",
        )
        score["notes"] = notes
    else:
        check(
            "bars" not in score and "voice" not in score,
            "Use tracks for other Stylophone voices",
        )
        score.setdefault("tracks", []).append(
            {"name": "Harmony", "voice": "cross", "sample": "bright-pink", "bars": bars}
        )


def arrangement(data):
    """Allow a native Seaboard lead plus an Omnichord-style guest map."""
    if "parts" in data:
        return data
    root = data.copy()
    guests = root.pop("ensemble", {})
    sty = root.pop("stylophone", None)
    chart = root.pop("harmony", [])
    meter = root.pop("meter", 4)
    parts = []
    if "tracks" in root or "notes" in root:
        parts.append({"engine": "seaboard", "score": root})
    check(isinstance(guests, dict), "ensemble must be a map of IDs to native parts")
    for key, part in guests.items():
        check(
            not ({"id", "engine"} & set(part)),
            "Use the guest key as ID and composer for its engine",
        )
        parts.append(
            {
                "id": key,
                "engine": part.get("composer", key),
                **{k: v for k, v in part.items() if k != "composer"},
            }
        )
    if sty is not None:
        remaining = []
        for i, track in enumerate(sty.get("tracks", [])):
            if "followPart" not in track:
                remaining.append(track)
                continue
            sub = track.copy()
            src = sub.pop("followPart")
            opts = {k: sub.pop(k) for k in ("triggerNote", "triggerGate") if k in sub}
            parts.append(
                {
                    "engine": "stylophone",
                    "id": f"synth-{i + 1}",
                    "double": src,
                    "synth": sub,
                    "score": {k: v for k, v in sty.items() if k != "tracks"},
                    **opts,
                }
            )
        if remaining or "tracks" not in sty:
            parts.append(
                {
                    "engine": "stylophone",
                    "score": dict(sty, tracks=remaining) if remaining else sty,
                }
            )
    return {
        "title": root.get("title", "Ensemble"),
        "bpm": root.get("bpm", 84),
        "meter": meter,
        "harmony": chart,
        "parts": parts,
    }


def synth_track(track, options):
    check(
        isinstance(options, dict) and "bars" not in options,
        "Supply synth options without bars",
    )
    voice = options.get("voice", "cross")
    check(voice in SYNTHS, "Choose a Stylophone synth voice")
    if voice != "cross":
        track.pop("sample", None)
    return track | options


def expand(spec, base):
    check(
        isinstance(spec, dict)
        and isinstance(spec.get("parts"), list)
        and 1 <= len(spec["parts"]) <= 64,
        "Use 1 to 64 parts",
    )
    check(
        set(spec) <= {"title", "bpm", "meter", "harmony", "parts"},
        "Unknown ensemble setting",
    )
    bpm = spec["bpm"]
    check(20 <= bpm <= 300, "Use one fixed ensemble BPM between 20 and 300")
    meter = integer(spec.get("meter", 4), 1, 12)
    seen = set()
    result = []
    for original in spec["parts"]:
        item = original.copy()
        for alias, key in [
            ("composer", "engine"),
            ("gainDb", "db"),
            ("followPart", "double"),
        ]:
            if alias in item:
                check(key not in item, f"Choose {alias} or {key}")
                item[key] = item.pop(alias)
        check(
            set(item)
            <= {
                "id",
                "engine",
                "score",
                "follow",
                "at",
                "db",
                "pan",
                "double",
                "synth",
                "triggerNote",
                "triggerGate",
            },
            "Unknown part setting",
        )
        engine = item["engine"]
        check(engine in TOOLS, f"Unknown engine {engine}")
        tag = item.get("id", engine)
        check(
            re.fullmatch("[a-z][a-z0-9_-]{0,39}", tag) and tag not in seen,
            "Use unique lowercase part IDs",
        )
        seen.add(tag)
        start = item.get("at", 0)
        check(
            0 <= start <= bpm * 10
            and -90 <= item.get("db", 0) <= 18
            and -1 <= item.get("pan", 0) <= 1,
            "Check offset, gain or pan",
        )
        score = item.get("score", {})
        directory = base
        if isinstance(score, str):
            path = (base / score).resolve()
            directory = path.parent
            score = json.loads(path.read_text(encoding="utf-8-sig"))
        check(isinstance(score, dict), "Part score must be a JSON object or filename")
        score = json.loads(json.dumps(score))
        check(
            not any(k in score for k in ("tempoMap", "tempo", "tempoChanges")),
            "Use a fixed BPM without a native tempo map",
        )
        check(
            score.get("bpm", bpm) == bpm and score.get("meter", meter) == meter,
            "Match the ensemble BPM and meter or omit them",
        )
        check(
            not (engine == "chiptune" and score.get("speed", 1) != 1),
            "Chiptune speed must be 1 for a shared clock",
        )
        check(
            not (
                engine in ("handpan", "omnichord")
                and any(
                    isinstance(b, dict) and set(b) & {"bpm", "endBpm"}
                    for b in score.get("bars", [])
                )
            ),
            "Use constant BPM within native bars",
        )
        score["bpm"] = bpm
        if engine in ("stylophone", "omnichord"):
            score["meter"] = meter
        if "synth" in item:
            check(
                engine == "stylophone" and ("double" in item or "follow" in item),
                "Set synth on a Stylophone follower",
            )
        check(
            not ({"triggerGate", "triggerNote"} & set(item)) or "double" in item,
            "Trigger controls need a MIDI source",
        )
        if "follow" in item:
            progression(spec, engine, score, item["follow"])
            if engine == "stylophone":
                score["tracks"][-1] = synth_track(
                    score["tracks"][-1], item.pop("synth", {})
                )
        if "double" in item:
            check(
                engine == "stylophone"
                and item["double"] in seen - {tag}
                and not ("follow" in item or "tracks" in score or "bars" in score),
                "Double an earlier part with a separate Stylophone synth",
            )
        if engine == "seaboard":
            for row in [score, *score.get("tracks", [])]:
                for key in ("bank", "profile"):
                    if row.get(key) and (directory / row[key]).is_file():
                        row[key] = str((directory / row[key]).resolve())
        result.append(dict(item, id=tag, score=score))
    return result


def run(folder, engine, score, work):
    src = work / "input.json"
    save(src, score)
    script = folder / "scripts" / TOOLS[engine]
    target = work / "take"
    if engine == "chiptune":
        node = shutil.which("node")
        check(node, "Install Node.js 18+ for Chiptune")
        command = [node, script, "render", src, target]
        wav, mid = target / "mix.wav", target / "notas.mid"
    else:
        command = [sys.executable, "-B", script, "--score", src, "--out", target]
        wav, mid = target.with_suffix(".wav"), target.with_suffix(".mid")
    process = subprocess.run(
        command,
        check=False,
        cwd=work,
        capture_output=True,
        text=True,
        encoding="utf8",
        errors="replace",
        env=dict(os.environ, PYTHONUTF8="1"),
    )
    check(
        process.returncode == 0,
        f"{engine}: {(process.stderr or process.stdout)[-1600:]}",
    )
    check(
        wav.exists() and mid.exists(),
        f"{engine} failed to produce WAV and MIDI in {work}",
    )
    return wav, mid


def events(file, track, bpm):
    # Each native file may use a different PPQ. Require a constant shared clock.
    ticks = 0
    port = 0
    for msg in track:
        ticks += msg.time
        if msg.type == "set_tempo":
            check(
                abs(msg.tempo - mido.bpm2tempo(bpm)) <= 2,
                "Native MIDI tempo differs from the conductor",
            )
        elif msg.type == "midi_port":
            port = msg.port
        elif not msg.is_meta:
            yield port, ticks / file.ticks_per_beat, msg


def double(mid, bpm, meter, trigger=None, gate=0.25):
    """Quantize note attacks to 1/960 beat and give each one a synth gate."""
    check(1 / PPQ <= gate <= meter, "triggerGate must fit in a bar")
    length = round(gate * PPQ)
    fixed = note(trigger) if trigger is not None else None
    attacks = {}
    file = mido.MidiFile(mid)
    for track in file.tracks:
        for _, beat, msg in events(file, track, bpm):
            if msg.type == "note_on" and msg.velocity:
                tick = round(beat * PPQ)
                attacks.setdefault(msg.note if fixed is None else fixed, {})[tick] = (
                    msg.velocity
                )
    check(attacks, "No notes to double")
    lines = []
    for pitch, points in attacks.items():
        ticks = sorted(points)
        for start, end in zip(ticks, ticks[1:] + [ticks[-1] + length]):
            lines.append((start, pitch, min(end - start, length), points[start]))
    bars = [
        [] for _ in range(math.ceil(max(t + d for t, _, d, _ in lines) / (meter * PPQ)))
    ]
    for t, key, d, level in sorted(lines):
        bar, within = divmod(t, PPQ * meter)
        bars[bar].append([within / PPQ, key, d / PPQ, level / 127])
    return {
        "voice": "cross",
        "sample": "bright-pink",
        "name": "Attack double",
        "bars": bars,
    }


def merge(mid, part, bpm, ports, master):
    source = mido.MidiFile(mid)
    offset = round(part.get("at", 0) * PPQ)
    for tr in source.tracks:
        out = None
        prev_port = None
        last = 0
        for native, beat, msg in events(source, tr, bpm):
            key = (part["id"], native)
            port = ports.setdefault(key, len(ports))
            check(port < 128, "Use fewer MIDI ports")
            if out is None:
                out = master.add_track()
                out.name = part["id"]
            if prev_port != port:
                out.append(mido.MetaMessage("midi_port", port=port))
                prev_port = port
            tick = offset + round(beat * PPQ)
            out.append(msg.copy(time=tick - last))
            last = tick


def stereo(path, sr, part):
    audio, rate = sf.read(path, always_2d=True)
    check(
        audio.shape[1] in (1, 2) and np.isfinite(audio).all(),
        "Expected mono or stereo audio",
    )
    if rate != sr:
        g = math.gcd(rate, sr)
        audio = resample_poly(audio, sr // g, rate // g, axis=0)
    pan = part.get("pan", 0)
    return audio * np.sqrt([1 - pan, 1 + pan]) * 10 ** (part.get("db", 0) / 20)


def dispatch(a):
    if a.companions:
        for engine in TOOLS:
            print(engine, find(engine, a.composer_dir) or "missing", sep=" | ")
        return
    check(
        not any((a.midi_only, a.model, a.bank, a.profile, a.tone)),
        "Set native options inside each ensemble part",
    )
    spec = arrangement(json.loads(a.ensemble.read_text(encoding="utf-8-sig")))
    parts = expand(spec, a.ensemble.resolve().parent)
    bpm = spec["bpm"]
    out = a.out.resolve()
    check(not out.exists(), "Ensemble --out must be a new directory")
    engines = {p["engine"] for p in parts}
    roots = {k: find(k, a.composer_dir) for k in engines}
    missing = sorted(k for k, v in roots.items() if not v)
    if a.export_parts:
        check(not a.mp3 and not a.stems, "Part export only writes JSON")
        check(
            not any("double" in p for p in parts),
            "MIDI doubling requires rendered parts",
        )
    else:
        check(
            not missing,
            "Missing companions: "
            + ", ".join(missing)
            + ". Use --composer-dir or --export-parts",
        )
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        deliver = root / "deliver"
        deliver.mkdir()
        master = mido.MidiFile(type=1, ticks_per_beat=PPQ)
        conductor = master.add_track()
        conductor.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(bpm)))
        conductor.append(
            mido.MetaMessage(
                "time_signature", numerator=spec.get("meter", 4), denominator=4
            )
        )
        ports = {}
        mix = np.zeros((0, 2))
        peak = 0
        stems = []
        native = {}
        for part in parts:
            tag = part["id"]
            engine = part["engine"]
            work = root / ("part-" + tag)
            work.mkdir()
            if "double" in part:
                src = part.pop("double")
                part["score"]["tracks"] = [
                    synth_track(
                        double(
                            native[src],
                            bpm,
                            spec.get("meter", 4),
                            part.pop("triggerNote", None),
                            part.pop("triggerGate", 0.25),
                        ),
                        part.pop("synth", {}),
                    )
                ]
                part["at"] = next(
                    p.get("at", 0) for p in parts if p["id"] == src
                ) + part.get("at", 0)
            part.pop("follow", None)
            save(deliver / f"part-{tag}.json", part["score"])
            if a.export_parts:
                continue
            print("Rendering", tag, flush=True)
            wav, mid = run(roots[engine], engine, part["score"], work)
            native[tag] = mid
            shutil.copyfile(mid, deliver / f"part-{tag}.mid")
            for f in work.glob("take-*.mid"):
                shutil.copyfile(f, deliver / f"part-{tag}.port{f.name[5:]}")
            if (work / "take.tabs.txt").exists():
                shutil.copyfile(
                    work / "take.tabs.txt", deliver / f"part-{tag}.tabs.txt"
                )
            for f in work.glob("take*.csv"):
                shutil.copyfile(f, deliver / f"part-{tag}{f.name[4:]}")
            merge(mid, part, bpm, ports, master)
            x = stereo(wav, a.rate, part)
            offset = round(part.get("at", 0) * 60 * a.rate / bpm)
            end = offset + len(x)
            if end > len(mix):
                mix = np.pad(mix, ((0, end - len(mix)), (0, 0)))
            mix[offset:end] += x
            peak = max(peak, float(abs(x).max()))
            if a.stems:
                stems.append((tag, offset, x))
        save(deliver / "expanded.json", dict(spec, parts=parts))
        if not a.export_parts:
            peak = max(peak, float(abs(mix).max()))
            check(peak > 1e-8 and np.isfinite(peak), "Invalid ensemble peak")
            gain = 0.78 / peak
            master.save(deliver / "mix.mid")
            sf.write(deliver / "mix.wav", mix * gain, a.rate, subtype="PCM_24")
            if a.mp3:
                sf.write(
                    deliver / "mix.mp3", mix * gain, a.rate, compression_level=0.15
                )
            for tag, offset, x in stems:
                with sf.SoundFile(
                    deliver / f"stem-{tag}.wav", "w", a.rate, 2, subtype="FLOAT"
                ) as f:
                    f.write(np.zeros((offset, 2)))
                    f.write(x * gain)
                    f.write(np.zeros((len(mix) - offset - len(x), 2)))
            save(
                deliver / "routing.json",
                {
                    "bpm": bpm,
                    "rate": a.rate,
                    "frames": len(mix),
                    "gain": gain,
                    "ports": [
                        {"part": k, "native": p, "port": v}
                        for (k, p), v in ports.items()
                    ],
                },
            )
            print(
                f"{len(parts)} parts | {len(mix) / a.rate:.2f} s | {len(ports)} MIDI ports"
            )
        deliver.rename(out)
