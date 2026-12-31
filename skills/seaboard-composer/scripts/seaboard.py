"""Seaboard Composer. Render a score or work with a local MPE instrument."""

import argparse
import csv
import json
from pathlib import Path

import midi_io
import mido
import numpy as np
import soundfile as sf
from gear import browse, match
from surface import MODELS, Clock, Panel, check, label
from voices import PATCHES, ROOT, render


def save(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def audition(name, tone):
    grand = MODELS[match(name)["rig"]][3] == "grand"
    return {
        "model": name,
        **(
            {"octave": -2}
            if tone == "jbass"
            else {"octave": -1}
            if tone in ("tenor", "archtop")
            else {}
        ),
        "tone": tone,
        "bpm": 96,
        "room": 0.19,
        "tail": 1.7,
        "notes": [
            [0, "E4", 0.59, 0.51],
            [0.75, "A4", 0.42, 0.67],
            {
                "at": 1.25,
                "note": "B4",
                "dur": 2.96,
                "strike": 0.65,
                "lift": 0.32,
                "press": [[0, 0.28], [0.44, 0.87], [1, 0.06]],
                "glide": [[0, 0], [0.23, 0], [0.46, -2], [1, -2]],
                **({} if grand else {"slide": [[0, 0.25], [0.54, 0.95], [1, 0.14]]}),
                "vibrato": [24, 5, 0.47],
            },
            {
                "at": 1.5,
                "note": "E4",
                "dur": 2.5,
                "strike": 0.47,
                "glide": [[0, 0], [0.3, 0], [0.5, 1], [1, 1]],
                "press": [[0, 0.51], [1, 0.09]],
            },
        ],
    }


def compile_score(s):
    clock = Clock(s)
    tracks = s.get("tracks", [{}])
    check(0 < len(tracks) <= 128, "Use between 1 and 128 tracks")
    return [Panel(s | tr, clock) for tr in tracks]


def write_score(s, path, base, mp3=False, stems=False, rate=44100, midi_only=False):
    panels = compile_score(s)

    def target(ext):
        return path.parent / (path.name + ext)

    path.parent.mkdir(parents=True, exist_ok=True)
    if not midi_only:
        mix, parts = render(panels, s, base, rate)
        sf.write(target(".wav"), mix, rate, subtype="PCM_24")
        if mp3:
            sf.write(
                target(".mp3"),
                mix,
                rate,
                bitrate_mode="VARIABLE",
                compression_level=0.16,
            )
        if stems:
            for i, part in enumerate(parts):
                dest = target("-fx.wav" if i == len(panels) else f"-{i + 1:02d}.wav")
                with sf.SoundFile(dest, "w", rate, 2, subtype="FLOAT") as file:
                    file.write(part)
                    if len(part) < len(mix):
                        file.write(np.zeros((len(mix) - len(part), 2)))
        print(
            f"{path} | {len(mix) / rate:.2f} s | {20 * np.log10(np.max(abs(mix))):.2f} dBFS | {sum(len(p.notes) for p in panels)} notes"
        )
    midi_io.export(panels, target(".mid"))
    with target(".csv").open("w", newline="", encoding="utf-8-sig") as f:
        out = csv.writer(f)
        out.writerow(
            [
                "port",
                "model",
                "channel",
                "note",
                "on_s",
                "off_s",
                "hold_s",
                "strike",
                "lift",
                "min_st",
                "max_st",
                "max_press",
                "max_slide",
            ]
        )
        for port, panel in enumerate(panels, 1):
            for n in panel.notes:
                out.writerow(
                    [
                        port,
                        panel.id,
                        n.channel + 1,
                        label(n.pitch),
                        *[
                            round(float(x), 5)
                            for x in [
                                n.start,
                                n.end,
                                n.hold,
                                n.strike,
                                n.lift,
                                min(n.glide),
                                max(n.glide),
                                max(n.press),
                                max(n.slide) if not panel.grand else 0,
                            ]
                        ],
                    ]
                )
    copy = json.loads(json.dumps(s))
    for row in [copy, *copy.get("tracks", [])]:
        for field in ["bank", "profile"]:
            if row.get(field) and (base / row[field]).is_file():
                row[field] = str((base / row[field]).resolve())
    save(target(".json"), copy)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    for name in ["models", "tones", "demo", "ports", "probe", "chords", "companions"]:
        group.add_argument("--" + name, action="store_true")
    for name in [
        "score",
        "ensemble",
        "import-mpe",
        "play",
        "calibrate",
        "make-bank",
        "learn-probe",
    ]:
        group.add_argument("--" + name, type=Path)
    group.add_argument("--list-composers", dest="companions", action="store_true")
    group.add_argument("--catalog", nargs="?", const="", metavar="SEARCH")
    group.add_argument("--compare", type=Path, nargs=2, metavar=("REFERENCE", "LOCAL"))
    group.add_argument("--rig", metavar="PROFILE")
    group.add_argument("--audition", choices=PATCHES)
    group.add_argument("--record", metavar="INPUT_PORT")
    p.add_argument("--device", help="Output port for --play")
    p.add_argument("--seconds", type=float, default=30)
    p.add_argument("--model")
    p.add_argument("--tone", choices=PATCHES)
    p.add_argument("--profile")
    p.add_argument("--bank", type=Path)
    p.add_argument("--out", type=Path, default=Path("output/seaboard"))
    p.add_argument("--rate", type=int, choices=[44100, 48000, 96000], default=44100)
    for opt in ["mp3", "stems", "midi-only"]:
        p.add_argument("--" + opt, action="store_true")
    p.add_argument(
        "--composer-dir",
        metavar="[NAME=]PATH",
        action="append",
        default=[],
        help="Trusted skill root, checkout or directory of composer repositories. Repeatable.",
    )
    p.add_argument(
        "--export-parts",
        action="store_true",
        help="Expand ensemble JSON without rendering",
    )
    a = p.parse_args()
    loaded = None
    if a.score:
        loaded = json.loads(a.score.read_text(encoding="utf-8-sig"))
        if any(key in loaded for key in ("parts", "ensemble", "stylophone")):
            a.ensemble = a.score
    if a.ensemble or a.companions:
        from band import dispatch

        return dispatch(a)
    check(not a.export_parts, "Use --export-parts with --ensemble")
    if a.chords:
        from gear import CHORDS

        for key, intervals in CHORDS.items():
            print(key, *intervals)
        return print("triad 1 3 5 (scale degrees)\nseventh 1 3 5 7 (scale degrees)")
    if a.compare:
        from comparison import compare

        target = a.out.parent / (a.out.name + "-comparison.json")
        check(
            target.resolve() not in [v.resolve() for v in a.compare],
            "Choose a different output name",
        )
        report = compare(*a.compare)
        save(target, report)
        print(json.dumps(report, indent=2))
        return
    if a.catalog is not None:
        import sys

        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        found = list(browse(a.catalog, a.model))
        check(found, "No catalog matches")
        for r in found:
            print(
                f"{r['id']} | {r['name']} | {r['group']} | {r['mode']} | {r['detail']} | {r['source']}"
            )
        return
    if a.rig:
        check(not a.model, "Use --rig or --model")
        item = match(a.rig)
        score = audition(item["id"], a.tone or "silk")
        if "airwave" in item.get("gear", []):
            score["air"] = {
                "raiseR": [[0, 0], [2, 1], [4, 0.15]],
                "tiltL": [[0, 0.1], [3, 1]],
                "glideR": [[0, 0], [3, 0.5]],
            }
        if "loop-block" in item.get("gear", []):
            score["loop"] = {"beats": 5, "count": 2}
        return write_score(
            score, a.out, Path.cwd(), a.mp3, a.stems, a.rate, a.midi_only
        )
    if a.models:
        for key, (name, size, left, family) in MODELS.items():
            print(
                f"{key:14} {size:2}  {label(left):3}  {'4D' if family == 'grand' else '5D'}  {name}"
            )
        return
    if a.tones:
        return print(*PATCHES, sep="\n")
    if a.ports:
        return print("In", mido.get_input_names(), "Out", mido.get_output_names())
    if a.record:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        return midi_io.record(a.record, a.seconds, a.out.with_suffix(".mid"))
    if a.play:
        check(a.device, "Specify --device from --ports")
        return midi_io.play(a.play, a.device)
    if a.probe or a.learn_probe:
        from calibration import learn, probe

        if a.probe:
            return write_score(probe(), a.out, Path.cwd(), midi_only=True)
        check(not a.out.with_suffix(".json").exists(), "Use a fresh probe prefix")
        return save(a.out.with_suffix(".json"), learn(a.learn_probe, a.out))
    if a.calibrate or a.make_bank:
        from calibration import analyze, scan

        return save(
            a.out.with_suffix(".json"),
            analyze(a.calibrate) if a.calibrate else scan(a.make_bank),
        )
    base = Path.cwd()
    if a.import_mpe:
        s = midi_io.import_mpe(a.import_mpe, match(a.model or "rise-2")["rig"])
    elif a.audition:
        s = audition(a.model or "rise-2", a.audition)
    else:
        source = a.score or ROOT / "assets" / "mare.json"
        base = source.resolve().parent
        s = (
            loaded
            if loaded is not None
            else json.loads(source.read_text(encoding="utf-8-sig"))
        )
        check(
            source.resolve() != (a.out.parent / (a.out.name + ".json")).resolve(),
            "Choose a new output prefix to preserve the score",
        )
    for row in s.get("tracks", [s]):
        if a.model:
            row["model"] = a.model
        if a.tone:
            row["tone"] = a.tone
        if a.profile:
            row["profile"] = (
                str(Path(a.profile).resolve())
                if Path(a.profile).is_file()
                else a.profile
            )
        if a.bank:
            row["bank"] = str(a.bank.resolve()) if a.bank.is_file() else str(a.bank)
    write_score(s, a.out, base, a.mp3, a.stems, a.rate, a.midi_only)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as e:
        raise SystemExit(f"Seaboard: {e}")
