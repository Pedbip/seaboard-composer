"""Measure single sustained notes against their stated pitch. Reject unrelated recordings."""

import re

import numpy as np
import soundfile as sf
from surface import check, label, note
from voices import load_json


def scan(folder):
    rows = []
    for f in sorted(folder.rglob("*")):
        if f.suffix.lower() not in (".wav", ".flac", ".aif", ".aiff"):
            continue
        key = re.search(r"(?<![a-zA-Z0-9])([A-Ga-g][b#]?-?\d)(?!\d)", f.stem)
        if key:
            rows.append({"file": str(f.resolve()), "root": label(note(key[1]))})
    check(rows, "Name isolated files with pitch, e.g. C4.wav")
    return {"samples": rows}


def measure(f, key):
    with sf.SoundFile(f) as src:
        rate = src.samplerate
        x = src.read(rate * 4, always_2d=True).mean(1)
    check(
        len(x) >= 0.42 * rate and np.max(abs(x)) > 1e-6,
        f"Short or silent reference {f}",
    )
    size = int(rate * 0.01)
    env = np.sqrt(np.mean(x[: len(x) // size * size].reshape(-1, size) ** 2, axis=1))
    end = min(len(env), 120)
    ref = np.percentile(env[:end], 90)
    start = int(np.argmax(env >= 0.08 * ref))
    peak = int(np.argmax(env >= 0.82 * ref))
    attack = max(0.008, (peak - start) * size / rate)
    step = min(int(rate * 0.32), int((len(x) - start * size) * 0.55))
    check(step > rate * 0.1, "Insufficient sustain")
    left = min(start * size + int(rate * 0.27), len(x) - step)
    right = min(len(x) - step, left + int(1.2 * rate))
    segments = np.stack(
        [x[i : i + step] for i in np.linspace(left, right, 5, dtype=int)]
    )
    fft = 2 ** int(np.ceil(np.log2(rate)))
    spec = np.mean(np.abs(np.fft.rfft(segments * np.hanning(step), fft)) ** 2, axis=0)
    hz = np.fft.rfftfreq(fft, 1 / rate)
    nominal = 440 * 2 ** ((key - 69) / 12)
    # Search jointly across partials so that a strong second harmonic does not shift the octave.
    candidates = nominal * 2 ** (np.arange(-85, 86) / 1200)
    score = sum(
        np.interp(candidates * k, hz, spec, right=0) ** 0.5 / k**0.55
        for k in range(1, 10)
    )
    f0 = candidates[np.argmax(score)]
    powers = []
    for i in range(1, 17):
        center = i * f0
        width = min(0.42 * f0, max(6, center * 0.025))
        lo, hi = np.searchsorted(hz, [center - width, center + width])
        powers.append(np.sum(spec[lo:hi]))
    energy = sum(powers)
    return {
        "root": label(key),
        "hz": round(float(f0), 4),
        "attack": round(attack, 4),
        "coverage": round(float(energy / max(1e-15, spec.sum())), 4),
        "partials": np.round(
            np.sqrt(np.array(powers) / max(energy, 1e-15)), 6
        ).tolist(),
    }


def fit(rows):
    def avg(items):
        weights = np.sqrt(np.mean(np.square([r["partials"] for r in items]), axis=0))
        return {
            "attack": round(float(np.median([r["attack"] for r in items])), 4),
            "partials": weights.round(6).tolist(),
        }

    anchors = []
    for key in sorted({note(r["root"]) for r in rows}):
        items = [r for r in rows if note(r["root"]) == key]
        anchors.append(dict(key=key, **avg(items)))
    return dict(**avg(rows), anchors=anchors, measurements=rows)


def analyze(bank):
    rows = []
    for r in load_json(bank)["samples"]:
        x = measure(bank.parent / r["file"], note(r["root"]))
        check(x["coverage"] >= 0.45, f"Check pitch and sustain of {r['file']}")
        rows.append(x)
    check(rows, "Empty bank")
    return fit(rows)


def probe():
    """Isolated cells on the common 24-key register, one dimension per axis."""
    from itertools import product

    cells = product([48, 55, 62, 69], [0.3, 0.85], [0.25, 0.8], [0.2, 0.8])
    return {
        "bpm": 60,
        "model": "rise-2",
        "room": 0,
        "tone": "reed",
        "tail": 1,
        "notes": [
            {
                "at": 3 * i,
                "note": key,
                "dur": 2,
                "strike": strike,
                "press": press,
                "slide": slide,
                "lift": 0.5,
            }
            for i, (key, strike, press, slide) in enumerate(cells)
        ],
    }


def learn(wav, output):
    """Split a dry bounce of the test MIDI, validating pitch and response before saving."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    target = output.parent / (output.name + "-samples")
    check(not target.exists(), "Use a fresh probe prefix")
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with TemporaryDirectory(dir=output.parent) as temp, sf.SoundFile(wav) as src:
        rate = src.samplerate
        check(
            len(src) >= 94.99 * rate, "Expected a full 95 s probe starting at time zero"
        )
        for i, e in enumerate(probe()["notes"]):
            src.seek(e["at"] * rate)
            x = src.read(2 * rate, always_2d=True)
            f = Path(temp) / f"{i:02d}-{label(e['note'])}.flac"
            check(np.max(abs(x)) < 1, f"Clipping in cell {i}")
            sf.write(f, x, rate, subtype="PCM_24")
            row = measure(f, e["note"])
            check(
                row["coverage"] > 0.45,
                f"Unexpected spectrum at {e['at']} s. Use an isolated pitched preset.",
            )
            rows.append(
                {
                    "file": target.name + "/" + f.name,
                    "root": row["root"],
                    "hz": row["hz"],
                    "loop": [0.65, 1.82],
                    "low": 0 if e["strike"] < 0.5 else 0.575,
                    "high": np.nextafter(0.575, 0.0) if e["strike"] < 0.5 else 1,
                    "press": e["press"],
                    "slide": e["slide"],
                    "attack": row["attack"],
                    "coverage": row["coverage"],
                }
            )
        target.mkdir()
        for item in Path(temp).glob("*.flac"):
            item.rename(target / item.name)
    return {"samples": rows, "grid": True}
