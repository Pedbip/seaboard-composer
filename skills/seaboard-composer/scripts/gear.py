"""Catalog, presets and performance helpers for the modular ROLI ecosystem."""

import json
import re
import unicodedata
from pathlib import Path

import numpy as np
from surface import MODELS, check, curve, integer, model, note, read

CATALOG = json.loads(
    (Path(__file__).resolve().parents[1] / "assets" / "catalog.json").read_text(
        encoding="utf-8"
    )
)
INDEX = {r["id"]: r for r in CATALOG}
AIR = {
    "grasp": 21,
    "slideL": 22,
    "slideR": 23,
    "glideL": 24,
    "glideR": 25,
    "raiseL": 26,
    "raiseR": 27,
    "tiltL": 28,
    "tiltR": 29,
    "flexL": 30,
    "flexR": 31,
}
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "pentatonic": [0, 2, 4, 7, 9],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
    "harmonic-minor": [0, 2, 3, 5, 7, 8, 11],
    "minor-pentatonic": [0, 3, 5, 7, 10],
    "blues": [0, 3, 5, 6, 7, 10],
    "chromatic": list(range(12)),
}
CHORDS = {
    "maj": [0, 4, 7],
    "min": [0, 3, 7],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    "dim": [0, 3, 6],
    "7": [0, 4, 7, 10],
    "m7": [0, 3, 7, 10],
    "maj7": [0, 4, 7, 11],
    "power": [0, 7],
    "aug": [0, 4, 8],
    "6": [0, 4, 7, 9],
    "m6": [0, 3, 7, 9],
    "dim7": [0, 3, 6, 9],
    "m7b5": [0, 3, 6, 10],
    "mMaj7": [0, 3, 7, 11],
    "7sus4": [0, 5, 7, 10],
    "add9": [0, 4, 7, 14],
    "madd9": [0, 3, 7, 14],
    "9": [0, 4, 7, 10, 14],
    "m9": [0, 3, 7, 10, 14],
    "maj9": [0, 4, 7, 11, 14],
    "11": [0, 4, 7, 10, 14, 17],
    "m11": [0, 3, 7, 10, 14, 17],
    "13": [0, 4, 7, 10, 14, 17, 21],
    "7b9": [0, 4, 7, 10, 13],
    "7#9": [0, 4, 7, 10, 15],
}
DRUMS = [36, 38, 42, 46, 41, 45, 48, 50, 39, 37, 49, 51, 54, 56, 60, 64]


def clean(text):
    return re.sub(
        "[^a-z0-9]",
        "",
        unicodedata.normalize("NFKD", text.casefold().replace("×", "x")),
    )


def match(name):
    key = clean(name).removeprefix("roli")
    for r in CATALOG:
        if "rig" in r and key in [
            clean(r["name"]),
            clean(r["id"]),
            clean(r["name"]).removesuffix("bundle"),
            clean(r["id"]).removesuffix("bundle"),
            clean(r["name"]) + "bundle",
        ]:
            return r
    return INDEX[model(name)]


def browse(query="", profile=None):
    key = match(profile)["rig"] if profile else None
    for r in CATALOG:
        if key and key not in r["models"]:
            continue
        if clean(query) in clean(
            " ".join(r[k] for k in ("id", "group", "name", "detail", "mode"))
        ):
            yield r


def air_controls(air):
    check(set(air) <= set(AIR) | {"graspL", "graspR"}, "Unknown dimension of Air")
    air = air.copy()
    if "graspL" in air or "graspR" in air:
        check("grasp" not in air, "Choose combined or separate grasp")
        hands = [curve(air.pop(k, 0)) for k in ("graspL", "graspR")]
        x = np.unique(np.concatenate([h[0] for h in hands]))
        v = sum(read(h, x) for h in hands)
        extra = []
        for i in range(1, len(x)):
            if (v[i] - 1) * (v[i - 1] - 1) < 0:
                extra.append(
                    x[i - 1] + (1 - v[i - 1]) * (x[i] - x[i - 1]) / (v[i] - v[i - 1])
                )
        times = np.unique(np.r_[x, extra])
        air["grasp"] = np.column_stack(
            (times, np.minimum(1, np.interp(times, x, v)))
        ).tolist()
    return {"cc" + str(AIR[k]): v for k, v in air.items()}


def harmony(c, events):
    scale = c.get("scale", {})
    root = note(scale.get("root", "C4"))
    mode = scale.get("mode", "major")
    check(mode in SCALES, "Unknown scale")
    keys = [n for n in range(128) if (n - root) % 12 in SCALES[mode]]
    defaults = c.get("chords", {})
    check(isinstance(defaults, dict), "chords must be an object")
    layers = c.get("arp", [])
    check(
        isinstance(layers, list) and len(layers) <= 3,
        "Use up to three arpeggiator layers",
    )
    prev = None
    for event in events:
        if isinstance(event, list):
            at, p, d, *v = event
            check(len(v) <= 1, "Use [at,pitch,duration,strike?]")
            event = {"at": at, "note": p, "dur": d, "strike": v[0] if v else 0.72}
        e = event.copy()
        check(e["dur"] > 0, "Duration must be positive")
        if "pad" in e:
            pad = c.get("lightpad", {})
            row, col = e.pop("pad")
            integer(row, 0, 3)
            integer(col, 0, 3)
            check("note" not in e and pad, "Pad requires lightpad and replaces note")
            e["note"] = (
                DRUMS[row * 4 + col]
                if pad.get("mode") == "drums"
                else note(pad.get("root", 48)) + row * pad.get("stride", 4) + col
            )
        if c.get("quantize"):
            grid = c["quantize"]
            check(grid > 0, "Quantize grid must be positive")
            e["at"] = round(e["at"] / grid) * grid
        p = e["note"]
        pitches = [note(q) for q in (p if isinstance(p, list) else [p])]
        if scale:
            pitches = list(
                dict.fromkeys(min(keys, key=lambda k: abs(k - q)) for q in pitches)
            )
        override = e.pop("chord", None)
        if isinstance(override, str):
            override = {"type": override}
        check(
            override is None or isinstance(override, dict),
            "chord must be a quality or object",
        )
        chords = defaults | (override or {})
        check(
            set(chords) <= {"type", "adaptive", "bass", "inversion"},
            "Unknown chord control",
        )
        if chords:
            check(len(pitches) == 1, "Smart chords take one input key")
            q = pitches[0]
            typ = chords.get("type", "triad")
            if typ in ("triad", "seventh"):
                check(q in keys, "Input outside scale. Set scale explicitly.")
                i = keys.index(q)
                offsets = [0, 2, 4] if typ == "triad" else [0, 2, 4, 6]
                check(i + offsets[-1] < len(keys), "Chord exceeds MIDI range")
                pitches = [keys[i + k] for k in offsets]
            else:
                check(typ in CHORDS, "Unknown chord")
                pitches = [q + i for i in CHORDS[typ]]
            inversion = integer(chords.get("inversion", 0), 0, len(pitches) - 1)
            check(
                not (inversion and chords.get("adaptive")),
                "Choose fixed inversion or adaptive voicing",
            )
            for _ in range(inversion):
                pitches = sorted([*pitches[1:], pitches[0] + 12])
            if chords.get("adaptive") and prev:
                options = [
                    sorted({n - 12 if i >= j else n for i, n in enumerate(pitches)})
                    for j in range(1, len(pitches) + 1)
                ]
                size, base = MODELS[c["model"]][1:3]
                units = c.get("units", 1)
                left = note(c.get("left", max(0, base - 12 * (units - 1))))
                valid = [
                    v
                    for v in options
                    if len(v) == len(pitches)
                    and v[0] >= left
                    and v[-1] < left + units * size
                ]
                pitches = min(
                    valid or options,
                    key=lambda x: sum(abs(a - b) for a, b in zip(x, prev)),
                )
            prev = pitches
            if chords.get("bass"):
                pitches = sorted(set(pitches + [q - 12]))
        if not layers:
            yield dict(e, note=pitches)
            continue
        for layer in layers:
            step = layer.get("step", 0.5)
            gate = layer.get("gate", 0.8)
            order = layer.get("order", "up")
            check(
                0.025 <= step <= 16
                and 0 < gate <= 1
                and order in ("up", "down", "bounce", "asPlayed"),
                "Invalid arpeggiator layer",
            )
            seq = pitches[:] if order == "asPlayed" else sorted(pitches)
            if order == "down":
                seq.reverse()
            if order == "bounce":
                seq += seq[-2:0:-1]
            shift = integer(layer.get("octave", 0), -4, 4) * 12
            offset = layer.get("offset", 0)
            check(offset >= 0, "Negative arp offset")
            for j, t in enumerate(np.arange(offset, e["dur"], step)):
                n = dict(
                    e,
                    at=float(e["at"] + t),
                    dur=float(min(step * gate, e["dur"] - t)),
                    note=seq[j % len(seq)] + shift,
                )
                if n["dur"] < 0.003:
                    continue
                n["strike"] = float(
                    np.clip(e.get("strike", 0.72) * layer.get("gain", 1), 0, 1)
                )
                for axis in ("glide", "slide", "press"):
                    if isinstance(e.get(axis), list):
                        lane = (
                            curve(e[axis], -96, 96)
                            if axis == "glide"
                            else curve(e[axis])
                        )
                        left = t / e["dur"]
                        right = (t + n["dur"]) / e["dur"]
                        times = np.r_[
                            left, lane[0][(lane[0] > left) & (lane[0] < right)], right
                        ]
                        n[axis] = np.column_stack(
                            ((times - left) / (right - left), read(lane, times))
                        ).tolist()
                yield n


def prepare(c):
    c = c.copy()
    spec = match(c.get("model", "rise-2"))
    key = c["model"] = spec["rig"]
    family = MODELS[key][3]
    if spec.get("units", 1) > 1:
        check(
            c.get("units", spec["units"]) == spec["units"],
            "Bundle specifies the module count",
        )
        c["units"] = spec["units"]
    gear = set(c.get("gear", [])) | set(spec.get("gear", []))
    if c.get("air") or "airPedal" in c:
        gear.add("airwave")
    if "touch" in c:
        gear.add("touch-block")
    if "lightpad" in c:
        gear.add("lightpad-m")
    for id in gear:
        check(
            id in INDEX and key in INDEX[id]["models"] and "rig" not in INDEX[id],
            f"Check accessory {id} for {key}",
        )
    c["gear"] = sorted(gear)
    controls = c.get("controls", {}).copy()
    if key == "grand-studio":
        check("pedal3" not in controls, "GRAND Studio has two pedal jacks")
    if "airPedal" in c:
        check("cc64" not in controls, "Duplicate sustain")
        controls["cc64"] = c["airPedal"]
    curves = air_controls(c.get("air", {}))
    check(not curves.keys() & controls.keys(), "Duplicate Airwave CC")
    c["controls"] = controls | curves
    if "touch" in c:
        touch = c["touch"].copy()
        for k in ("glideLock", "semitoneLegato", "mode"):
            if k in touch:
                c[k] = touch.pop(k)
        c["sensitivity"] = c.get("sensitivity", {}) | touch
    if "soundDial" in c:
        check(
            family == "grand" and "programs" not in c,
            "Use a GRAND SoundDial or programs",
        )
        c["programs"] = []
        sounds = []
        for b, slot in c["soundDial"]:
            check(re.fullmatch("[A-D](0[1-9]|1[0-2])", slot), "Use A01 to D12")
            c["programs"].append([b, ord(slot[0]) - 65, int(slot[1:]) - 1])
            if slot in c.get("slots", {}):
                sounds.append([b, c["slots"][slot]])
        if sounds:
            c["sounds"] = sorted([*c.get("sounds", []), *sounds])
    check(
        c.get("lightpad", {}).get("mode", "notes") in ("notes", "drums"),
        "Invalid Lightpad mode",
    )
    if c.get("lightpad", {}).get("mode") == "drums":
        check(
            all(
                isinstance(e, dict) and "pad" in e and "chord" not in e
                for e in c["notes"]
            ),
            "Keep the drum grid on its own track",
        )
        check(
            not any(k in c for k in ("arp", "scale", "chords", "bank")),
            "Use the dedicated drum map",
        )
        c.setdefault("semitoneLegato", False)
        c["drums"] = True
    if c.get("chords") or any(isinstance(e, dict) and "chord" in e for e in c["notes"]):
        check(
            not c.get("glideLock") or c.get("arp"),
            "Glide Lock is monophonic. Arpeggiate the chord or release the lock.",
        )
    if any(
        k in c for k in ("arp", "chords", "scale", "quantize", "loop", "lightpad")
    ) or any(isinstance(e, dict) and "chord" in e for e in c["notes"]):
        events = list(harmony(c, c["notes"]))
        loop = c.get("loop")
        if loop:
            beats = loop["beats"]
            count = integer(loop["count"], 1, 128)
            check(
                beats > 0 and all(0 <= e["at"] < beats for e in events),
                "Attacks must fit inside loop",
            )
            events = [
                dict(e, at=e["at"] + beats * i) for i in range(count) for e in events
            ]
        c["notes"] = events
    return c
