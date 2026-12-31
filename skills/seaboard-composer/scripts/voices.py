"""Original voices and optional local multisamples. No Equator assets required."""

import json
import expression
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from surface import check, note, read

ROOT = Path(__file__).resolve().parents[1]
# attack (s), decay (s), sustain, release (s), partial gains, detune cents, breath, inharmonicity
PATCHES = {
    "silk": (
        0.085,
        0.9,
        0.84,
        0.47,
        [1, 0.58, 0.28, 0.17, 0.16, 0.10, 0.073, 0.05, 0.04, 0.03, 0.021, 0.015],
        5,
        0.028,
        0,
    ),
    "cello": (
        0.045,
        0.4,
        0.88,
        0.31,
        [
            1,
            0.8,
            0.45,
            0.56,
            0.26,
            0.14,
            0.17,
            0.12,
            0.10,
            0.07,
            0.055,
            0.043,
            0.04,
            0.03,
        ],
        1,
        0.057,
        0,
    ),
    "violin": (
        0.057,
        0.3,
        0.92,
        0.27,
        [
            0.84,
            0.76,
            0.74,
            0.35,
            0.4,
            0.32,
            0.17,
            0.23,
            0.095,
            0.073,
            0.055,
            0.061,
            0.044,
            0.04,
        ],
        2,
        0.05,
        0,
    ),
    "flute": (0.053, 0.39, 0.86, 0.24, [1, 0.16, 0.083, 0.04, 0.025, 0.01], 0, 0.12, 0),
    "reed": (
        0.024,
        0.25,
        0.82,
        0.18,
        [1, 0.09, 0.75, 0.095, 0.38, 0.048, 0.17, 0.012, 0.055, 0.01, 0.032],
        0,
        0.045,
        0,
    ),
    "brass": (
        0.034,
        0.33,
        0.77,
        0.28,
        [0.85, 0.84, 0.63, 0.35, 0.25, 0.16, 0.08, 0.061, 0.052, 0.04, 0.03],
        3,
        0.03,
        0,
    ),
    "choir": (
        0.27,
        0.72,
        0.9,
        0.92,
        [
            1,
            0.8,
            0.4,
            0.3,
            0.21,
            0.15,
            0.12,
            0.08,
            0.06,
            0.05,
            0.04,
            0.03,
            0.02,
            0.018,
            0.016,
            0.014,
        ],
        9,
        0.033,
        0,
    ),
    "tide": (
        0.32,
        1.7,
        0.8,
        1.56,
        [1, 0.31, 0.24, 0.16, 0.09, 0.076, 0.064, 0.04, 0.025, 0.016],
        12,
        0.017,
        0,
    ),
    "velvet": (
        0.008,
        0.73,
        0.21,
        0.48,
        [1, 0.28, 0.12, 0.15, 0.025, 0.026, 0.012, 0.011],
        4,
        0.006,
        0.00013,
    ),
    "felt": (
        0.004,
        0.92,
        0.08,
        0.38,
        [1, 0.54, 0.21, 0.2, 0.15, 0.067, 0.052, 0.031, 0.02, 0.02, 0.016],
        1,
        0.04,
        0.00008,
    ),
    "glass": (
        0.004,
        0.72,
        0.067,
        1.1,
        [1, 0.41, 0.23, 0.19, 0.16, 0.09, 0.03],
        4,
        0.007,
        0.019,
    ),
    "kalimba": (
        0.002,
        0.32,
        0.019,
        0.25,
        [1, 0.05, 0.23, 0.14, 0.04, 0.014],
        0,
        0.057,
        0.042,
    ),
    "pluck": (
        0.002,
        0.29,
        0.041,
        0.19,
        [1, 0.6, 0.46, 0.29, 0.06, 0.2, 0.18, 0.13, 0.084, 0.038, 0.045, 0.03],
        0,
        0.065,
        0.00016,
    ),
    "ember": (
        0.012,
        0.42,
        0.7,
        0.26,
        [
            1,
            0.5,
            0.33,
            0.25,
            0.2,
            0.17,
            0.14,
            0.125,
            0.11,
            0.1,
            0.09,
            0.08,
            0.077,
            0.07,
            0.067,
            0.062,
        ],
        7,
        0.009,
        0,
    ),
    "sub": (
        0.007,
        0.32,
        0.74,
        0.17,
        [1, 0.23, 0.13, 0.08, 0.043, 0.023, 0.021],
        0,
        0.004,
        0,
    ),
    "theremin": (0.037, 0.38, 0.93, 0.29, [1, 0.095, 0.075, 0.032, 0.014], 0, 0.002, 0),
}


# Public-domain references for instruments also heard in Seaboard demonstrations.
PATCHES.update(
    {
        "tenor": (
            0.045,
            0.4,
            0.83,
            0.19,
            [1, 0.56, 0.55, 0.24, 0.27, 0.2, 0.12, 0.08, 0.05, 0.03, 0.02, 0.02],
            0,
            0.05,
            0,
        ),
        "archtop": (
            0.004,
            0.84,
            0.14,
            0.26,
            [1, 0.51, 0.33, 0.24, 0.085, 0.07, 0.05, 0.04, 0.032, 0.025, 0.021],
            0,
            0.009,
            0.000008,
        ),
        "jbass": (
            0.005,
            1.14,
            0.18,
            0.19,
            [1, 0.45, 0.25, 0.17, 0.09, 0.07, 0.06, 0.04, 0.03, 0.03, 0.02],
            0,
            0.004,
            0.000025,
        ),
    }
)
PATCHES["accordion"] = (
    0.042, 0.16, 0.91, 0.135,
    [1, 0.67, 0.55, 0.21, 0.30, 0.18, 0.14, 0.11, 0.15, 0.07, 0.05, 0.05],
    10, 0.032, 0,
)
MEASURED = ("violin", "cello", "brass", "reed", "flute", "tenor", "archtop", "jbass")


@lru_cache(maxsize=16)
def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


@lru_cache(maxsize=24)
def audio(path):
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    check(len(y) > 16 and np.isfinite(y).all(), "Invalid sample")
    return y.mean(axis=1), sr


def bank_path(name, base):
    builtin = ROOT / "assets" / "banks" / (name + ".json")
    return builtin if name in MEASURED else base / name


def sample(bank, n, freq, sr, index, brightness, press, slide):
    bank = Path(bank)
    items = load_json(bank)["samples"]
    candidates = [
        row for row in items if row.get("low", 0) <= n.strike <= row.get("high", 1)
    ]
    check(candidates, "No layer for Strike")
    dist = min(abs(note(r["root"]) - n.pitch) for r in candidates)
    choices = [r for r in candidates if abs(note(r["root"]) - n.pitch) == dist]
    if load_json(bank).get("grid"):
        # Interpolate four captures for the same root and Strike layer.
        root = choices[0]["root"]
        a = np.clip((press - 0.25) / 0.55, 0, 1)
        b = np.clip((slide - 0.2) / 0.6, 0, 1)
        out = 0
        for r in choices:
            if r["root"] != root:
                continue
            w = (a if r["press"] > 0.5 else 1 - a) * (b if r["slide"] > 0.5 else 1 - b)
            if np.any(w):
                out += np.sqrt(w) * take(bank, r, freq, sr, 1.0)
        return out
    return take(bank, choices[index % len(choices)], freq, sr, brightness)


def take(bank, r, freq, sr, brightness):
    y, rate = audio(bank.parent / r["file"])
    base = r.get("hz", 440 * 2 ** ((note(r["root"]) - 69) / 12))
    x = np.cumsum(freq * (rate / sr / base))
    x -= x[0]

    def lookup(at):
        return np.interp(at, np.arange(len(y)), y, right=0)

    if "loop" in r:
        start, end = np.array(r["loop"]) * rate
        check(0 <= start < end < len(y), "Invalid sample loop")
        fade = min(0.025 * rate, (end - start) * 0.2)
        wrapped = np.where(x >= end, start + fade + (x - end) % (end - start - fade), x)
        mix = np.clip((wrapped - end + fade) / fade, 0, 1)
        wave = lookup(wrapped) * (1 - mix) + lookup(wrapped - end + fade + start) * mix
    else:
        wave = lookup(x)
    dark = signal.sosfilt(signal.butter(2, 1200, fs=sr, output="sos"), wave)
    return (dark + (wave - dark) * brightness) * r.get("gain", 1)


def interpolate_profile(profile, pitch, strike):
    rows = profile.get("measurements", [])
    if not rows or "layer" not in rows[0]:
        anchors = profile.get("anchors", [])
        if not anchors:
            return profile
        rows = [dict(r, root=r["key"], layer=2) for r in anchors]
    roots = sorted({note(r["root"]) for r in rows})
    vectors = []
    for root in roots:
        items = [r for r in rows if note(r["root"]) == root]
        layers = sorted({r["layer"] for r in items})
        values = np.array(
            [
                np.mean(
                    [
                        [
                            r["attack"],
                            *r["partials"],
                            *(r["envelope"] if profile.get("measuredEnvelope") else []),
                        ]
                        for r in items
                        if r["layer"] == v
                    ],
                    axis=0,
                )
                for v in layers
            ]
        )
        vectors.append(
            [np.interp(strike, np.array(layers) * 0.3, column) for column in values.T]
        )
    fit = np.array([np.interp(pitch, roots, col) for col in np.array(vectors).T])
    # Between roots, reduce overemphasis on a single instrument resonance.
    dist = abs(np.array(roots) - pitch)
    blend = min(0.6, dist.min() * 0.2)
    smooth = np.average(vectors, axis=0, weights=np.exp(-dist / 7))
    fit = (1 - blend) * fit + blend * smooth
    if profile.get("measuredEnvelope"):
        return {"attack": fit[0], "partials": fit[1:17], "envelope": fit[17:]}
    return {"attack": fit[0], "partials": fit[1:]}


def synth(patch, profile, n, t, freq, sr, bright, rng, spread):
    _attack, decay, sustain, _release, weights, detune, air, stretch = PATCHES[patch]
    if profile:
        weights = profile["partials"]
        air *= 0.6
    phase = np.cumsum(freq) * (2 * np.pi / sr)
    wave = np.zeros_like(t)
    for i, gain in enumerate(weights, 1):
        ratio = i * np.sqrt(1 + stretch * (i * i - 1))
        if ratio * freq.min() >= sr * 0.48:
            break
        partial = phase * ratio + rng.uniform(-0.36, 0.36)
        osc = np.sin(partial)
        if detune and i <= 5:
            offset = phase * ratio * (2 ** (detune / 1200) - 1)
            osc += (
                spread
                * 0.35
                * (np.sin(partial + offset) + np.sin(partial - offset * 0.91))
            )
        amp = gain * np.clip((0.48 - ratio * freq / sr) * 15, 0, 1)
        if i > 1:
            if profile and "envelope" in profile:
                # Preserve measured harmonic ratios around neutral Slide and Press.
                amp *= np.power(0.62 + 0.59 * bright, (i - 1) ** 0.64)
            else:
                amp *= np.power(0.37 + 0.76 * bright, (i - 1) ** 0.64)
            if sustain < 0.4:
                if profile and "envelope" in profile:
                    amp *= np.exp(-np.maximum(0, t - 0.8) * (i - 1) * 0.041 / decay)
                else:
                    amp *= np.exp(-t * (i - 1) * 0.27 / decay)
        if patch == "choir":
            f = ratio * freq
            amp *= (
                0.33
                + 1.7 * np.exp(-(((f - (410 + 470 * bright)) / 190) ** 2))
                + 2.4 * np.exp(-(((f - 1240 - 730 * bright) / 330) ** 2))
            )
        wave += amp * osc
    noise = signal.sosfilt(
        signal.butter(2, [780, 5500], btype="bandpass", fs=sr, output="sos"),
        rng.normal(size=len(t)),
    )
    wave += (
        noise
        * air
        * (np.exp(-t / 0.036) * 2 + (0.37 if sustain > 0.4 else 0.02))
        * bright
    )
    out = wave / np.linalg.norm(weights)
    if profile and "envelope" in profile:
        # Balance the independent acoustic profiles against their measured takes.
        # String transients include broadband energy above the 16th partial.
        if patch == "jbass":
            out += 0.24 * noise * np.exp(-t / 0.028) * bright
        elif patch == "archtop":
            out += 0.029 * noise * np.exp(-t / 0.015) * bright
        elif patch == "tenor":
            out = signal.sosfilt(signal.butter(1, 2400, fs=sr, output="sos"), out)
        out *= {"tenor": 1.48, "archtop": 1.05, "jbass": 0.81}.get(patch, 1.0)
    return out


def percussion(n, t, sr, bright, index):
    rng = np.random.default_rng(251 + index)
    noise = rng.normal(size=len(t))
    high = signal.sosfilt(
        signal.butter(2, 4900, fs=sr, btype="high", output="sos"), noise
    )
    position = n.pitch
    if position == 36:
        return np.sin(2 * np.pi * (48 * t + 2.8 * (1 - np.exp(-t / 0.024)))) * np.exp(
            -8 * t
        ) + 0.08 * noise * np.exp(-160 * t)
    if position in (38, 39, 37):
        return (
            0.58 * noise + 0.45 * np.sin(2 * np.pi * 185 * t) * np.exp(-25 * t)
        ) * np.exp(-17 * t)
    if position in (42, 46, 49, 51, 54):
        return (
            high
            * (0.25 + 0.5 * bright)
            * np.exp(-t / (0.05 if position == 42 else 0.24))
        )
    f = 88 * 2 ** ((position - 41) / 12)
    return (
        np.sin(2 * np.pi * (f * t + 1 - np.exp(-t / 0.03)))
        + 0.2 * noise * np.exp(-40 * t)
    ) * np.exp(-10 * t)


def voice(panel, n, sr, index, base):
    c = panel.c
    patch = c.get("tone", "silk")
    for b, name in c.get("sounds", []):
        if panel.clock.at(b) <= n.start:
            patch = name
    check(patch in PATCHES, f"Unknown tone {patch}")
    profile = None
    selector = c.get(
        "profile",
        patch if patch in MEASURED else None,
    )
    if selector:
        path = ROOT / "assets" / "profiles" / (selector + ".json")
        profile = interpolate_profile(
            load_json(path if path.is_file() else base / selector), n.pitch, n.strike
        )
    attack, decay, sustain, release = PATCHES[patch][:4]
    if profile:
        attack = (
            min(profile["attack"] * 1.65, 0.44, (n.end - n.start) * 0.65)
            if "bank" not in c
            else 0.007
        )
    if c.get("drums"):
        attack, decay, sustain, release = 0.001, 0.2, 1, 0.23
    attack, decay, sustain, release = c.get("adsr", [attack, decay, sustain, release])
    check(
        0 < attack <= 10
        and 0 < decay <= 20
        and 0 <= sustain <= 1
        and 0 < release <= 15,
        "Invalid ADSR",
    )
    attack *= 1.4 - 0.65 * n.strike
    release *= 1.58 - 1.18 * n.lift
    length = n.hold - n.start
    t = np.arange(round(sr * (length + 2 * release))) / sr
    at = t + n.start
    beats = panel.clock.beat(at)

    def ctrl(key, default):
        num = panel.mapping[key] if isinstance(key, str) else key
        if num not in panel.moves:
            return default
        return read(panel.moves[num], beats, num in (64, 66, 67))

    def lane(x):
        return np.interp(at, n.t, x)

    press = lane(n.press)
    slide = lane(n.slide)
    freq = c.get("a4", 440) * 2 ** (
        (n.pitch - 69 + lane(n.glide) + c.get("cents", 0) / 100) / 12
    )
    bright = np.clip(
        0.12
        + 0.62 * slide
        + 0.19 * press
        + 0.13 * n.strike
        + 0.35 * (ctrl("y", 0.5) - 0.5)
        + 0.45 * (ctrl("fader1", 0.5) - 0.5),
        0,
        1,
    )
    airgain, airpan = 1, 0
    if c.get("air"):

        def both(num):
            return np.maximum(ctrl(num, 0.0), ctrl(num + 1, 0.0))

        airgain = (
            (1 - ctrl(21, 0))
            * (1 + 0.95 * both(26))
            * (1 + 0.17 * both(30) * np.sin(2 * np.pi * 5 * t))
        )
        airpan = 0.85 * (ctrl(25, 0) - ctrl(24, 0))
        bright = np.clip(bright + 0.48 * both(22), 0, 1)
        freq *= 2 ** ((0.25 * both(28) * np.sin(2 * np.pi * 5.6 * t)) / 12)
    expressive = (
        c.get("response", "expressive") == "expressive"
        and not c.get("drums") and "profile" not in c
        and c.get("sampleMix", 1 if "bank" in c else 0) < 1
    )
    pressure_gain = 0.13 + 1.15 * press
    if expressive:
        bright, pressure_gain = expression.touch(patch, bright, press, n.strike, t)
    env = (1 - np.exp(-4 * t / attack)) * (
        sustain + (1 - sustain) * np.exp(-np.maximum(0, t - attack) / decay)
    )
    if profile and "envelope" in profile and "adsr" not in c and not c.get("drums"):
        envelope = profile["envelope"]
        times = 0.025 + 0.05 * np.arange(len(envelope))
        shape = np.interp(t, times, envelope)
        if patch in ("archtop", "jbass"):
            shape *= np.exp(-np.maximum(0, t - times[-1]) / 1.7)
        # The take already carries its measured attack and decay.
        blend = c.get("sampleMix", 1 if "bank" in c else 0)
        env = (1 - blend) * shape + blend
    env *= np.exp(-5 * np.maximum(0, t - length) / release)
    env *= np.minimum(1, t / 0.002) * np.clip((t[-1] - t) / 0.008, 0, 1)
    amp = (
        env
        * (0.12 + 0.88 * n.strike**0.8)
        * pressure_gain
        * ctrl(11, 1)
        * ctrl(7, 1)
        * (1 - 0.38 * ctrl(67, 0))
        * (0.5 + ctrl("fader3", 0.5))
    )
    mix = c.get("sampleMix", 1 if "bank" in c else 0)
    check(
        0 <= mix <= 1 and ("bank" in c or mix == 0), "Missing bank or invalid sampleMix"
    )
    wave = 0
    if c.get("drums"):
        wave = percussion(n, t, sr, bright, index)
    elif mix < 1:
        wave = synth(
            patch,
            profile,
            n,
            t,
            freq,
            sr,
            bright,
            np.random.default_rng(7919 + index),
            ctrl("fader2", 0.5) * 1.5,
        )
        if expressive:
            if patch == "silk":
                # Correlated layers share one pitch trajectory and note envelope.
                cross = expression.smooth(slide, 0.48, 0.96)
                if np.any(cross):
                    brass = synth(
                        "brass", None, n, t, freq, sr,
                        np.clip(0.73 * bright + 0.29 * press, 0, 1),
                        np.random.default_rng(12107 + index), 0.0,
                    )
                    wave = wave * (1 - cross) + brass * cross * 1.15
                airpan += np.clip((n.pitch - 60) * 0.012, -0.33, 0.33)
            else:
                wave = expression.color(
                    wave, patch, n, freq, sr, t, beats, slide, length
                )
        wave *= 1 - mix
    if mix:
        wave += mix * sample(
            bank_path(c["bank"], base), n, freq, sr, index, bright, press, slide
        )
    pan = np.clip(airpan + c.get("pan", 0) + (ctrl("x", 0.5) - 0.5) * 1.6, -1, 1)
    theta = (pan + 1) * np.pi / 4
    out = amp * wave * c.get("gain", 1) * airgain
    return np.column_stack([out * np.cos(theta), out * np.sin(theta)])


def fx(dry, sr, c):
    room = c.get("room", 0.23)
    length = c.get("tail", 3.2)
    wet = np.zeros((len(dry) + int(sr * length), 2))
    rng = np.random.default_rng(97)
    if room:
        t = np.arange(int(sr * length)) / sr
        for j in range(2):
            h = (
                rng.normal(size=len(t))
                * np.exp(-7 * t / length)
                * (1 - np.exp(-t / 0.021))
            )
            h = signal.sosfilt(
                signal.butter(2, [160, 6800], fs=sr, btype="bandpass", output="sos"), h
            )
            h[: int(0.024 * sr)] = 0
            h /= np.linalg.norm(h)
            a = signal.fftconvolve(0.72 * dry[:, j] + 0.28 * dry[:, 1 - j], h)
            wet[: len(a), j] += a * room
    delay = c.get("delay", 0)
    if delay:
        for k in range(1, 7):
            start = round(k * sr * delay)
            size = min(len(dry), len(wet) - start)
            if size > 0:
                wet[start : start + size] += dry[:size, :: -1 if k % 2 else 1] * (
                    0.36**k
                )
    wet[-int(sr * 0.04) :] *= np.linspace(1, 0, int(sr * 0.04))[:, None]
    return wet


def render(panels, score, base, sr):
    check(
        0.25 <= score.get("tail", 3.2) <= 20
        and 0 <= score.get("room", 0.23) <= 2
        and 0 <= score.get("delay", 0) <= 3,
        "Invalid room, delay or tail",
    )
    parts = []
    for panel in panels:
        chunks = [
            (round(n.start * sr), voice(panel, n, sr, i, base))
            for i, n in enumerate(panel.notes)
        ]
        part = np.zeros((max(start + len(data) for start, data in chunks), 2))
        for start, data in chunks:
            part[start : start + len(data)] += data
        parts.append(part)
    dry = np.zeros((max(map(len, parts)), 2))
    for part in parts:
        dry[: len(part)] += part
    wet = fx(dry, sr, score)
    mix = wet.copy()
    mix[: len(dry)] += dry
    peak = np.max(abs(mix))
    check(np.isfinite(peak) and peak > 1e-8, "Silent or invalid render")
    level = score.get("level", 0.8)
    check(0 < level <= 0.95, "Level must be >0 and <=0.95")
    factor = (
        level / max(peak, *[np.max(abs(x)) for x in parts + [wet]])
        if score.get("normalize", True)
        else level
    )
    check(peak * factor < 1, "Clipping, reduce level")
    return mix * factor, [part * factor for part in parts] + [wet * factor]
