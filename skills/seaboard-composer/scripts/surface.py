"""Compile physical touches to time-aligned expression lanes, independently of sound."""

import re
from dataclasses import dataclass

import numpy as np

# Key count and suggested left edge in MIDI numbers. Origins are editable.
MODELS = {
    "block": ("Seaboard BLOCK", 24, 48, "block"),
    "block-m": ("Seaboard BLOCK M / Seaboard M", 24, 48, "block"),
    "rise-25": ("Seaboard RISE 25", 25, 48, "rise"),
    "rise-49": ("Seaboard RISE 49", 49, 36, "rise"),
    "rise-2": ("Seaboard RISE 2 / Seaboard 2", 49, 36, "rise"),
    "grand-studio": ("Seaboard GRAND Studio", 37, 48, "grand"),
    "grand-stage": ("Seaboard GRAND Stage", 61, 36, "grand"),
    "grand-lfe": ("Seaboard GRAND Limited First Edition", 88, 21, "grand"),
}
ALIASES = {
    "m": "block-m",
    "tiny": "block-m",
    "tinyblock": "block",
    "tinyrise2": "rise-2",
    "rise2tiny": "rise-2",
    "grandlimited": "grand-lfe",
    "grandstudio37": "grand-studio",
    "grandstage61": "grand-stage",
    "blockstudioedition": "block",
    "songmakerkitgaragebandedition": "block",
    "mini": "block-m",
    "2": "rise-2",
    "grand37": "grand-studio",
    "grand61": "grand-stage",
    "grand88": "grand-lfe",
    "grandlimitedfirstedition": "grand-lfe",
    "songmakerkit": "block",
    "block24": "block",
    "blockm24": "block-m",
    "rise249": "rise-2",
}
ALIASES.update({k.replace("-", ""): k for k in MODELS})
CC = {
    "x": 113,
    "y": 114,
    "fader1": 107,
    "fader2": 109,
    "fader3": 111,
    "pedal": 64,
    "pedal2": 66,
    "pedal3": 67,
}
PPQ = 960


def model(name):
    key = (
        re.sub("[^a-z0-9]", "", name.lower().replace("seabord", "seaboard"))
        .replace("roli", "")
        .replace("seaboard", "")
    )
    if key not in ALIASES:
        raise ValueError(f"Choose a specific model: {list(MODELS)}")
    return ALIASES[key]


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def integer(value, lo, hi):
    check(
        type(value) is int and lo <= value <= hi,
        f"Expected integer {lo}..{hi}, got {value}",
    )
    return value


def note(x):
    if isinstance(x, str):
        m = re.fullmatch(r"([A-Ga-g])([b#]?)(-?\d+)", x)
        check(m, f"Invalid pitch {x}")
        x = (
            12 * (1 + int(m[3]))
            + [0, 2, 4, 5, 7, 9, 11]["CDEFGAB".index(m[1].upper())]
            + {"b": -1, "#": 1, "": 0}[m[2]]
        )
    return integer(x, 0, 127)


def label(n):
    return ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"][
        n % 12
    ] + str(n // 12 - 1)


def curve(v, lo=0, hi=1):
    a = np.array(v if isinstance(v, list) else [[0, v]], dtype=float)
    check(
        a.ndim == 2
        and a.shape[1] == 2
        and len(a) > 0
        and np.isfinite(a).all()
        and a[0, 0] >= 0
        and np.all(np.diff(a[:, 0]) > 0)
        and np.all((a[:, 1] >= lo) & (a[:, 1] <= hi)),
        f"Invalid curve {v}, expected increasing times and {lo}..{hi}",
    )
    return a.T


def read(c, x, step=False):
    t, y = c
    if step:
        return y[np.maximum(0, np.searchsorted(t, x, side="right") - 1)]
    return np.interp(x, t, y)


class Clock:
    def __init__(self, s):
        self.pos, self.bpm = curve(s.get("tempoMap", s.get("bpm", 84)), 10, 400)
        check(self.pos[0] == 0, "tempoMap must start at beat 0")
        self.sec = np.r_[0, np.cumsum(np.diff(self.pos) * 60 / self.bpm[:-1])]

    def at(self, b):
        i = np.searchsorted(self.pos, b, "right") - 1
        return self.sec[i] + (b - self.pos[i]) * 60 / self.bpm[i]

    def beat(self, s):
        i = np.searchsorted(self.sec, s, "right") - 1
        return self.pos[i] + (s - self.sec[i]) * self.bpm[i] / 60


@dataclass
class Touch:
    pitch: int
    t: np.ndarray
    strike: float
    lift: float
    glide: np.ndarray
    press: np.ndarray
    slide: np.ndarray
    channel: int = 0
    hold: float = 0

    @property
    def start(self):
        return self.t[0]

    @property
    def end(self):
        return self.t[-1]


def expand(e):
    if isinstance(e, list):
        at, p, d, *extra = e
        check(len(extra) <= 1, "Use [beat,pitch,duration,optional strike]")
        e = {"at": at, "note": p, "dur": d, "strike": extra[0] if extra else 0.72}
    check(
        set(e)
        <= {
            "at",
            "note",
            "dur",
            "strike",
            "press",
            "glide",
            "slide",
            "lift",
            "vibrato",
            "ribbon",
        },
        f"Unknown note field in {e.keys()}",
    )
    for p in e["note"] if isinstance(e["note"], list) else [e["note"]]:
        yield dict(e, note=p)


def steps(e):
    """Discrete glissando when Glide is off. The lower ribbon skips accidentals."""
    source = note(e["note"])
    end = note(e["ribbon"][1])
    delta = 1 if end >= source else -1
    pitches = [
        n
        for n in range(source, end + delta, delta)
        if e["ribbon"][0] == "upper" or n % 12 in [0, 2, 4, 5, 7, 9, 11]
    ]
    check(pitches, "No naturals in lower ribbon range")
    d = e["dur"] / len(pitches)
    for i, n in enumerate(pitches):
        yield dict(
            {k: v for k, v in e.items() if k != "ribbon"},
            at=e["at"] + i * d,
            note=n,
            dur=d,
        )


class Panel:
    def __init__(self, c, clock):
        from gear import prepare

        c = prepare(c)
        check(c.get("response", "expressive") in ("classic", "expressive"),
              "response must be classic or expressive")
        self.c = c
        self.clock = clock
        self.id = model(c.get("model", "rise-2"))
        _, size, base, self.family = MODELS[self.id]
        units = integer(c.get("units", 1), 1, 4 if self.family == "block" else 1)
        self.size = size * units
        self.left = note(c.get("left", max(0, base - 12 * (units - 1))))
        check(self.left + self.size <= 128, "Move left edge down")
        if c.get("drums"):
            self.size, self.left = 29, 36
        self.grand = self.family == "grand"
        self.mode = c.get("mode", "mpe")
        check(self.mode in ("mpe", "single", "multi", "piano"), "Invalid mode")
        self.bend = c.get("bend", 48)
        check(self.bend in (2, 12, 24, 36, 48, 60, 72, 84, 96), "Invalid bend range")
        self.master = integer(c.get("global", 1), 1, 16) - 1
        if self.mode == "mpe":
            check(self.master in (0, 15), "MPE managers use channel 1 or 16")
            self.pool = [
                self.master + i * (1 if self.master == 0 else -1)
                for i in range(1, integer(c.get("members", 15), 1, 15) + 1)
            ]
        elif self.mode == "multi":
            a, b = c.get("channels", [1, 16])
            self.pool = list(range(integer(a, 1, 16) - 1, integer(b, a, 16)))
        else:
            self.pool = [self.master]
        self.poly = c.get("pressure", "channel") == "poly"
        check(
            c.get("pressure", "channel") in ("poly", "channel")
            and not (self.poly and self.mode == "mpe"),
            "Use channel pressure for MPE",
        )
        self.slideMode = c.get(
            "slideMode", "relative" if self.mode == "multi" else "absolute"
        )
        check(self.slideMode in ("relative", "absolute"), "Invalid slideMode")
        self.sens = {k: curve(v) for k, v in c.get("sensitivity", {}).items()}
        check(
            self.sens.keys()
            <= set(
                ["glide"]
                if self.grand
                else ["strike", "glide", "slide", "press", "lift"]
            ),
            "Unsupported sensitivity on this panel",
        )
        self.mapping = CC | c.get("ccMap", {})
        integer(c.get("slideCC", 74), 0, 119)
        check(set(self.mapping) <= set(CC), "Unknown CC mapping")
        check(c.get("overflow", "error") in ("error", "share"), "Invalid overflow")
        check(300 <= c.get("a4", 440) <= 500, "Invalid tuning")
        check(
            -1 <= c.get("pan", 0) <= 1 and 0 <= c.get("gain", 1) <= 10,
            "Invalid pan or gain",
        )
        check(c.get("faderMode", "midi") in ("midi", "expression"), "Invalid faderMode")
        self.lanes = {}
        self.moves = {}
        for k, v in c.get("controls", {}).items():
            if k.startswith("cc") and k[2:].isdigit():
                self.mapping[k] = int(k[2:])
            check(k in self.mapping, f"Unknown control {k}")
            if k in ("x", "y", "fader1", "fader2", "fader3"):
                check(self.family == "rise", f"{k} is on RISE only")
            if k.startswith("pedal"):
                check(
                    self.grand or (k == "pedal" and self.family == "rise"),
                    "Use external cc64 on BLOCK",
                )
            if k.startswith("fader") and c.get("faderMode") == "expression":
                axis = ["glide", "slide", "press"][int(k[-1]) - 1]
                check(axis not in self.sens, "Duplicate expression fader")
                self.sens[axis] = curve(v)
                continue
            self.lanes[k] = curve(v)
            if self.lanes[k][0, 0] > 0:
                self.lanes[k] = np.column_stack(([0, 0], self.lanes[k]))
            number = integer(self.mapping[k], 0, 119)
            check(number not in self.moves, "Conflicting CC assignments")
            if k.startswith("pedal") and k in c.get("inverted", []):
                self.lanes[k][1] = 1 - self.lanes[k][1]
            self.moves[number] = self.lanes[k]
        self.octave = curve(c.get("octave", 0), -4, 4)
        check(np.all(self.octave[1] % 1 == 0), "Use whole octaves")
        self.transpose = integer(c.get("transpose", 0), -127, 127)
        self.programs = c.get("programs", [])
        for beat, bank, program in self.programs:
            check(beat >= 0, "Invalid program time")
            integer(bank, 0, 16383)
            integer(program, 0, 127)
        self.notes = []
        for event in c["notes"]:
            for e in expand(event):
                if "ribbon" in e:
                    side, target = e["ribbon"]
                    check(
                        side in ("upper", "lower") and "glide" not in e,
                        "Specify upper/lower ribbon instead of glide",
                    )
                    if self.mode == "piano" or self.sensitivity("glide", e["at"]) == 0:
                        self.notes.extend(self.touch(n) for n in steps(e))
                        continue
                    e["glide"] = [[0, 0], [0.96, note(target) - note(e["note"])]]
                self.notes.append(self.touch(e))
        check(self.notes, "No notes")
        self.notes.sort(key=lambda n: n.start)
        if c.get("glideLock", False):
            check(
                self.family == "block" and self.mode != "piano",
                "Glide Lock is for expressive BLOCK performances",
            )
            self.lock()
        else:
            self.combine()
        self.route()
        self.pedals()

    def sensitivity(self, k, b):
        return read(self.sens[k], b) if k in self.sens else 1.0

    def touch(self, e):
        b, d = e["at"], e["dur"]
        check(
            np.isfinite(b + d) and b >= 0 and d * PPQ >= 2, "Invalid onset or duration"
        )
        p = note(e["note"])
        shift = int(read(self.octave, b, True)) * 12 + self.transpose
        check(
            self.left <= p < self.left + self.size,
            f"{label(p)} outside {self.id} ({label(self.left)}..{label(self.left + self.size - 1)}). Set left or units.",
        )
        if self.grand:
            check("slide" not in e, "GRAND has no Slide")
        a, z = self.clock.at(b), self.clock.at(b + d)
        lanes = {
            k: curve(
                e.get(k, default), -96 if k == "glide" else 0, 96 if k == "glide" else 1
            )
            for k, default in [("glide", 0), ("press", 0.56), ("slide", 0.5)]
        }
        check(
            all(x[-1] <= 1 for x, y in lanes.values()),
            "Note curve positions are fractions 0..1",
        )
        t = np.unique(
            np.r_[
                np.linspace(a, z, int(np.ceil((z - a) * 100)) + 1),
                self.clock.at(b + d * np.concatenate([x for x, y in lanes.values()])),
            ]
        )
        beat = self.clock.beat(t)
        pos = (beat - b) / d

        def gain(k):
            return self.sensitivity(k, beat)

        def velocity(k, at, default):
            v = e.get(k, default)
            check(0 <= v <= 1, "Strike and Lift in 0..1")
            return v ** self.sensitivity(k, at)

        g = read(lanes["glide"], pos)
        check(
            np.min(p + g) >= self.left - 0.5
            and np.max(p + g) < self.left + self.size - 0.5,
            "Glide leaves keywave surface",
        )
        depth, rate, delay = e.get("vibrato", [0, 5, 0])
        check(
            0 <= depth <= 300 and 0 < rate <= 25 and 0 <= delay <= 1,
            "Vibrato = [cents, Hz, start fraction]",
        )
        vt = t - self.clock.at(b + d * delay)
        g += depth / 100 * np.sin(2 * np.pi * rate * vt) * np.clip(vt * 12, 0, 1)
        f = gain("glide")
        g = np.where(f == 0, 0, np.rint(g) + (g - np.rint(g)) * f)
        check(
            np.max(abs(g)) <= self.bend or self.mode == "piano",
            "Glide exceeds bend range",
        )
        s = read(lanes["slide"], pos)
        s = np.clip(
            (s[0] if self.slideMode == "absolute" else 0.5)
            + (s - s[0]) / np.maximum(0.01, gain("slide")),
            0,
            1,
        )
        pressure = np.clip(
            read(lanes["press"], pos) / np.maximum(0.01, gain("press")), 0, 1
        )
        if self.mode == "piano":
            g[:] = 0
            pressure[:] = 0.5
            s[:] = 0.5
        return Touch(
            note(p + shift),
            t,
            velocity("strike", b, 0.72),
            velocity("lift", b + d, 0.45),
            g,
            pressure,
            s,
        )

    def lock(self):
        out = []
        for n in self.notes:
            if not out or out[-1].end < n.start - 1e-7:
                out.append(n)
                continue
            prev = out[-1]
            keep = prev.t < n.start
            start = prev.pitch + np.interp(n.start, prev.t, prev.glide)
            alpha = np.clip((n.t - n.start) / min(0.085, n.end - n.start), 0, 1)
            prev.glide = np.r_[
                prev.glide[keep],
                (start - prev.pitch) * (1 - alpha)
                + (n.pitch - prev.pitch + n.glide) * alpha,
            ]
            check(np.max(abs(prev.glide)) <= self.bend, "Glide Lock exceeds bend range")
            prev.press = np.r_[prev.press[keep], n.press]
            prev.slide = np.r_[prev.slide[keep], n.slide]
            prev.t = np.r_[prev.t[keep], n.t]
            prev.lift = n.lift
        self.notes = out

    def combine(self):
        # Two neighbouring fingers act as one pressure-weighted contact.
        out = []
        for n in self.notes:
            legato = self.c.get(
                "semitoneLegato",
                self.sensitivity("glide", self.clock.beat(n.start)) == 1,
            )
            if self.grand or (legato and self.mode != "piano"):
                prev = next(
                    (
                        p
                        for p in reversed(out)
                        if p.end > n.start and abs(p.pitch - n.pitch) == 1
                    ),
                    None,
                )
                if prev:
                    t = np.unique(np.r_[prev.t, n.t])

                    def lane(q, k, t=t):
                        return np.interp(t, q.t, getattr(q, k))

                    a = lane(prev, "press") * (t <= prev.end)
                    b = lane(n, "press") * (t >= n.start)
                    w = np.divide(
                        b, a + b, out=(t > prev.end).astype(float), where=(a + b) > 0
                    )
                    prev.glide = (
                        lane(prev, "glide") * (1 - w)
                        + (n.pitch - prev.pitch + lane(n, "glide")) * w
                    )
                    check(
                        np.max(abs(prev.glide)) <= self.bend,
                        "Legato exceeds bend range",
                    )
                    prev.slide = lane(prev, "slide") * (1 - w) + lane(n, "slide") * w
                    prev.press = np.maximum(a, b)
                    if n.end >= prev.end:
                        prev.lift = n.lift
                    prev.t = t
                    continue
            out.append(n)
        self.notes = out

    def route(self):
        groups = {ch: [] for ch in self.pool}
        last = {ch: -1 for ch in self.pool}
        for n in self.notes:
            ch = min(self.pool, key=last.get)
            if (
                last[ch] > n.start + 1e-8
                and self.mode not in ("single", "piano")
                and self.c.get("overflow", "error") != "share"
            ):
                raise ValueError(
                    "No free member channel. Increase members or explicitly use overflow=share."
                )
            check(
                not any(
                    q.pitch == n.pitch and q.end > n.start + 1e-8 for q in groups[ch]
                ),
                "Duplicate active key on one channel",
            )
            last[ch] = max(n.end, last[ch])
            n.channel = ch
            groups[ch].append(n)
        for group in groups.values():
            # Resolve tracking only among simultaneously held keys on the same channel.
            cluster = []
            end = -1
            for q in group:
                if q.start >= end - 1e-8 and cluster:
                    self.track(cluster)
                    cluster = []
                cluster.append(q)
                end = max(end, q.end)
            if cluster:
                self.track(cluster)

    def track(self, group):
        for axis in ("glide", "slide", "press"):
            if self.poly and axis == "press":
                continue
            rule = self.c.get(
                axis + "Tracking",
                self.c.get("glideTracking", "last") if axis == "slide" else "last",
            )
            check(rule in ("last", "high", "low", "off"), "Invalid tracking priority")
            if rule == "off":
                for n in group:
                    getattr(n, axis)[:] = 0 if axis == "glide" else 0.5
                continue
            if len(group) == 1:
                continue
            order = (
                group
                if rule == "last"
                else sorted(group, key=lambda n: n.pitch, reverse=rule == "low")
            )
            copies = []
            for n in group:
                v = getattr(n, axis).copy()
                for q in order:
                    mask = (n.t >= q.start) & (n.t < q.end)
                    v[mask] = np.interp(n.t[mask], q.t, getattr(q, axis))
                copies.append(v)
            for n, v in zip(group, copies):
                setattr(n, axis, v)

    def pedals(self):
        for n in self.notes:
            n.hold = n.end
            for number in (64, 66):
                if number not in self.moves:
                    continue
                beats, values = self.moves[number]
                check(values[-1] < 0.5, "End sustain and sostenuto with pedal up")
                down = None
                for b, v in zip(beats, values):
                    at = self.clock.at(b)
                    if v >= 0.5 and down is None:
                        down = at
                    if v < 0.5 and down is not None:
                        if down <= n.end < at and (number == 64 or down >= n.start):
                            n.hold = max(n.hold, at)
                        down = None
