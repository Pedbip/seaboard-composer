"""Offline regressions for panel limits, MIDI, rendering and calibration."""

import sys
import unittest
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from calibration import analyze, scan
from midi_io import import_mpe, stream
from seaboard import audition, save, write_score
from surface import MODELS, Clock, Panel, model, note
from voices import PATCHES, ROOT, load_json, voice

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "output/test")
OUT.mkdir(exist_ok=True, parents=True)


def panel(notes=None, **kw):
    s = dict(notes=notes or [[0, "E4", 1]], **kw)
    return Panel(s, Clock(s))


def events(p, kind):
    return [m for m in stream(p, 0) if m.type == kind]


class Surface(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(model("Tiny Seabord"), "block-m")
        self.assertEqual(model("ROLI Seaboard 2"), "rise-2")
        self.assertEqual(model("Seaboard M"), "block-m")
        for key, (_, size, left, family) in MODELS.items():
            p = panel([[0, left, 1], [0, left + size - 1, 1]], model=key)
            self.assertEqual(p.size, size)
            self.assertEqual(
                any(m.control == 74 for m in events(p, "control_change")),
                family != "grand",
            )
            with self.assertRaises(ValueError):
                panel([[0, left + size, 1]], model=key)

    def test_rejections(self):
        for kw in [
            {"model": "block", "controls": {"x": 1}},
            {
                "model": "grand-stage",
                "notes": [{"at": 0, "dur": 1, "note": 60, "slide": 0.35}],
            },
            {"model": "rise-2", "units": 2},
            {"mode": "mpe", "pressure": "poly"},
            {"model": "block", "units": 5},
            {"notes": [[0, 61, 0]]},
            {"notes": [{"at": 0, "dur": 1, "note": 60, "glide": 5}], "bend": 2},
            {"notes": [[0, [60, 63], 1]], "members": 1},
        ]:
            with self.assertRaises(ValueError):
                panel(**kw)

    def test_zones(self):
        self.assertEqual(panel(model="block", units=4).size, 96)
        self.assertEqual(panel(**{"global": 16}).notes[0].channel, 14)
        self.assertEqual(panel(mode="multi", channels=[5, 6]).notes[0].channel, 4)
        self.assertEqual(
            len(events(panel(mode="single", pressure="poly"), "polytouch")), 1
        )
        self.assertFalse(events(panel(mode="piano"), "pitchwheel"))
        p = panel([[0, [60, 64, 67], 1]], members=2, overflow="share")
        self.assertEqual([n.channel for n in p.notes], [1, 2, 1])

    def test_transpose(self):
        p = panel([[0, 60, 1], [1, 60, 1]], transpose=-2, octave=[[0, -1], [1, 1]])
        self.assertEqual([n.pitch for n in p.notes], [46, 70])
        self.assertEqual(note("Bb4"), 70)

    def test_legato(self):
        p = panel([[0, [60, 61], 1]])
        self.assertEqual(len(p.notes), 1)
        self.assertAlmostEqual(p.notes[0].glide[0], 0.5)
        self.assertEqual(len(panel([[0, [60, 61], 1]], semitoneLegato=False).notes), 2)
        self.assertEqual(
            len(
                panel(
                    [[0, [60, 61], 1]], semitoneLegato=False, model="grand-stage"
                ).notes
            ),
            1,
        )
        p = panel([[0, 60, 1], [0.6, 67, 1]], model="block", glideLock=True)
        self.assertEqual(len(p.notes), 1)
        self.assertEqual(p.notes[0].glide[-1], 7)

    def test_ribbons(self):
        for side, count in [("upper", 13), ("lower", 8)]:
            n = [{"at": 0, "note": "C3", "dur": 3, "ribbon": [side, "C4"]}]
            self.assertEqual(len(panel(n, mode="piano").notes), count)
            self.assertAlmostEqual(panel(n).notes[0].glide[-1], 12)

    def test_pedal(self):
        p = panel(controls={"pedal": [[0.1, 1], [2, 0]]}, bpm=60)
        self.assertEqual(p.notes[0].hold, 2)
        self.assertEqual(p.notes[0].end, 1)
        p = panel(
            [[0, 60, 1], [0.7, 64, 1]],
            model="grand-stage",
            controls={"pedal2": [[0.5, 1], [3, 0]]},
            bpm=60,
        )
        self.assertEqual([n.hold for n in p.notes], [3, 1.7])

    def test_tracking(self):
        notes = [
            {"note": k, "at": 0, "dur": 1, "glide": i, "press": 0.2 + i / 10}
            for i, k in enumerate((60, 64))
        ]
        p = panel(notes, mode="single", glideTracking="high", pressTracking="low")
        self.assertEqual(p.notes[0].glide[0], 1)
        self.assertEqual(p.notes[1].press[0], 0.2)

    def test_controls(self):
        p = panel(
            controls={"x": 0.6, "y": 0.7, "fader1": 0.7, "fader2": 0.3, "fader3": 0.65},
            programs=[[0, 130, 6]],
        )
        self.assertTrue(
            {107, 109, 111, 113, 114, 0, 32}
            <= {m.control for m in events(p, "control_change")}
        )
        self.assertEqual(events(p, "program_change")[0].program, 6)
        p = panel(
            [{"at": 0, "note": 60, "dur": 1, "glide": 0.4}],
            controls={"fader1": 0},
            faderMode="expression",
        )
        self.assertEqual(p.notes[0].glide[0], 0)

    def test_clock(self):
        clock = Clock({"tempoMap": [[0, 60], [1, 120]]})
        self.assertEqual(clock.at(3), 2)
        self.assertEqual(clock.beat(2), 3)

    def test_mpe(self):
        notes = [
            {
                "at": 0,
                "note": 60,
                "dur": 1,
                "glide": 12,
                "press": 0.7,
                "strike": 0.5,
                "slide": 0.3,
                "lift": 0.9,
            },
            {"at": 0, "note": 67, "dur": 1, "glide": -12},
        ]
        p = panel(notes)
        self.assertEqual([m.pitch for m in events(p, "pitchwheel")], [2048, -2048])
        self.assertEqual([m.channel for m in events(p, "note_on")], [1, 2])
        self.assertEqual(events(p, "note_off")[0].velocity, 114)
        self.assertEqual(events(p, "note_on")[0].velocity, 64)
        self.assertEqual(events(p, "aftertouch")[0].value, 89)
        self.assertEqual(
            next(m.value for m in events(p, "control_change") if m.control == 74), 38
        )
        write_score({"notes": notes}, OUT / "mpe", OUT, midi_only=True)
        obj = import_mpe(OUT / "mpe.mid", "rise-2")
        self.assertEqual(obj["notes"][0]["glide"][0][1], 12)
        self.assertEqual(obj["notes"][1]["glide"][0][1], -12)
        self.assertEqual(mido.MidiFile(OUT / "mpe.mid").ticks_per_beat, 960)


class Ecosystem(unittest.TestCase):
    def test_catalog_variants(self):
        from gear import CATALOG, browse, match

        self.assertEqual(len(CATALOG), len({r["id"] for r in CATALOG}))
        self.assertEqual(len(list(browse("sound pack"))), 40)
        for row in CATALOG:
            self.assertTrue(row["source"].startswith("https://"))
            self.assertTrue(set(row["models"]) <= set(MODELS))
            if "rig" not in row:
                continue
            self.assertEqual(match(row["name"])["id"], row["id"])
            p = panel(model=row["id"])
            self.assertEqual(p.size, MODELS[row["rig"]][1] * row.get("units", 1))
            self.assertEqual(p.id, row["rig"])
        self.assertEqual(match("Seaboard M x2 + Airwave")["units"], 2)

    def test_grand_slots(self):
        with self.assertRaises(ValueError):
            panel(model="grand-studio", controls={"pedal3": 0.2})
        p = panel(
            model="grand-stage",
            controls={"pedal3": 0.2},
            soundDial=[[0, "A01"], [2, "D12"]],
            slots={"D12": "glass"},
        )
        self.assertEqual(p.programs, [[0, 0, 0], [2, 3, 11]])
        self.assertEqual(p.c["sounds"], [[2, "glass"]])

    def test_air(self):
        from gear import AIR

        spec = {
            "model": "seaboard-m-airwave-bundle",
            "air": {k: 0.2 for k in AIR if k != "grasp"},
            "notes": [[0, "C4", 1]],
        }
        spec["air"].update(graspL=0.3, graspR=[[0, 0.2], [2, 0.9]])
        p = panel(**spec)
        self.assertEqual(set(p.moves), set(range(21, 32)))
        self.assertEqual(p.moves[21][1][-1], 1)
        self.assertEqual(len(p.moves[21][0]), 3)
        write_score(spec, OUT / "air", OUT, midi_only=True)
        s = import_mpe(OUT / "air.mid", "block-m")
        self.assertEqual(set(s["air"]), set(AIR))
        self.assertEqual(s["air"]["grasp"][-1][1], 1)
        with self.assertRaises(ValueError):
            panel(model="grand-stage", air={"tiltR": 0.23})

    def test_block_grid(self):
        with self.assertRaises(ValueError):
            panel(model="rise-49", gear=["touch-block"])
        p = panel(
            [{"at": 0.13, "pad": [0, 1], "dur": 0.3}],
            model="songmaker",
            lightpad={"mode": "drums"},
            loop={"count": 3, "beats": 4},
            quantize=0.25,
        )
        self.assertEqual([n.pitch for n in p.notes], [38, 38, 38])
        self.assertAlmostEqual(p.clock.beat(p.notes[0].start), 0.25)
        self.assertGreater(np.std(voice(p, p.notes[0], 44100, 0, OUT)), 0.001)
        p = panel(model="block", touch={"press": 0.2, "glide": 0.8})
        self.assertEqual(p.notes[0].press[0], 1)

    def test_live(self):
        p = panel(
            [[0, 60, 1]],
            model="songmaker-studio",
            scale={"mode": "major"},
            chords={"type": "triad"},
            arp=[
                {"step": 0.25, "order": "bounce"},
                {"step": 0.5, "order": "down"},
                {"step": 1},
            ],
        )
        self.assertEqual(len(p.notes), 7)
        self.assertEqual({n.pitch for n in p.notes}, {60, 64, 67})
        with self.assertRaises(ValueError):
            panel(model="block", arp=[{}] * 4)
        with self.assertRaises(ValueError):
            panel(model="rise-2", gear=["snapcase-m-original"])


class Harmony(unittest.TestCase):
    def test_fixed_dictionary(self):
        from gear import CHORDS

        guide = (ROOT / "references/chords.md").read_text("utf8")
        self.assertEqual(len(CHORDS), 26)
        for name, steps in CHORDS.items():
            with self.subTest(name=name):
                self.assertIn(f"| {name} | {' '.join(map(str, steps))} |", guide)
                p = panel(
                    [{"at": 0, "note": "C4", "dur": 1, "chord": name}],
                    semitoneLegato=False,
                )
                self.assertEqual([n.pitch - 60 for n in p.notes], steps)
                self.assertEqual(len({n.channel for n in p.notes}), len(steps))

    def test_diatonic(self):
        from gear import SCALES

        for mode, steps in SCALES.items():
            for quality, count in [("triad", 3), ("seventh", 4)]:
                p = panel(
                    [[0, 60, 1]],
                    scale={"mode": mode},
                    chords={"type": quality},
                    semitoneLegato=False,
                )
                self.assertEqual(
                    [n.pitch - 60 for n in p.notes],
                    [
                        steps[i % len(steps)] + 12 * (i // len(steps))
                        for i in range(0, count * 2, 2)
                    ],
                )
        p = panel([[0, 62, 1]], scale={"mode": "major"}, chords={"type": "seventh"})
        self.assertEqual([n.pitch for n in p.notes], [62, 65, 69, 72])

    def test_inversions(self):
        p = panel(
            [
                {
                    "at": 0,
                    "note": "C4",
                    "dur": 1,
                    "chord": {"type": "maj", "inversion": 1},
                },
                {"at": 1, "note": "D4", "dur": 1, "chord": "min"},
            ],
            chords={"bass": True},
        )
        self.assertEqual([n.pitch for n in p.notes], [48, 64, 67, 72, 50, 62, 65, 69])
        for override in [
            {"inversion": 3},
            {"inversion": 1, "adaptive": True},
            {"typ": "min"},
        ]:
            with self.assertRaises(ValueError):
                panel([[0, 60, 1]], chords=override)
        with self.assertRaises(ValueError):
            panel([[0, 60, 1]], model="block", glideLock=True, chords={"type": "min"})

    def test_adaptive_keeps_surface(self):
        p = panel(
            [[0, 48, 1], [1, 50, 1]],
            model="block",
            chords={"type": "maj", "adaptive": True},
        )
        self.assertEqual(len(p.notes), 6)
        self.assertTrue(all(p.left <= n.pitch < p.left + p.size for n in p.notes))


class Band(unittest.TestCase):
    def test_followers(self):
        from band import expand

        spec = {
            "bpm": 90,
            "harmony": [["D3", "min"], ["G3", "7"]],
            "parts": [
                {"engine": "seaboard", "follow": "chord"},
                {"engine": "stylophone", "follow": "pulse"},
            ],
        }
        a, b = expand(spec, OUT)
        self.assertEqual(a["score"]["notes"][0][1], [50, 53, 57])
        synth = b["score"]["tracks"][0]
        self.assertEqual(synth["voice"], "cross")
        self.assertEqual(len(synth["bars"][0]), 6)
        self.assertNotIn("score", spec["parts"][0])
        self.assertEqual(synth["bars"][1][2][1], [65])

    def test_guest_map(self):
        from band import SYNTHS, arrangement, expand, synth_track

        score = load_json(ROOT / "assets/crossing.json")
        parts = expand(arrangement(score), OUT)
        self.assertEqual(
            [p["id"] for p in parts], ["seaboard", "hands", "synth-1", "synth-2"]
        )
        self.assertEqual(parts[1]["db"], -8)
        self.assertEqual(parts[2]["double"], "hands")
        self.assertEqual(parts[2]["triggerNote"], 40)
        self.assertEqual(parts[3]["synth"]["voice"], "pluck")
        for v in SYNTHS:
            tr = synth_track({"bars": [[]], "sample": "bright-pink"}, {"voice": v})
            self.assertEqual(tr["voice"], v)
            self.assertEqual("sample" in tr, v == "cross")

    def test_explicit_location(self):
        import tempfile

        from band import find

        with tempfile.TemporaryDirectory() as d:
            folder = Path(d) / "skills/stylophone-composer"
            (folder / "scripts").mkdir(parents=True)
            (folder / "SKILL.md").touch()
            (folder / "scripts/stylo.py").touch()
            self.assertEqual(find("stylophone", ["stylophone=" + d]), folder.resolve())
            self.assertIsNone(find("stylophone", ["stylophone=" + d + "/bad"]))

    def test_drum_trigger(self):
        import tempfile

        from band import double

        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "rhythm.mid"
            midi = mido.MidiFile(ticks_per_beat=480)
            tr = midi.add_track()
            for key, t in [(36, 0), (42, 0), (38, 60)]:
                tr.append(mido.Message("note_on", note=key, time=t))
            midi.save(file)
            events = double(file, 100, 4, "D2", 0.25)["bars"][0]
            self.assertEqual([e[1] for e in events], [38, 38])
            self.assertEqual([e[2] for e in events], [0.125, 0.25])

    def test_missing_or_ambiguous(self):
        from band import expand

        part = {"engine": "seaboard"}
        for bad in [
            {"engine": "other"},
            dict(part, id="../escape"),
            dict(part, score={"bpm": 130}),
            dict(part, score={"tempoMap": [[0, 90]]}),
            dict(part, follow="root"),
            {"engine": "stylophone", "double": "later"},
        ]:
            with self.assertRaises(ValueError):
                expand({"bpm": 90, "parts": [bad]}, OUT)
        with self.assertRaises(ValueError):
            expand({"bpm": 90, "parts": [part, part]}, OUT)

    def test_native_ensemble(self):
        import tempfile
        from argparse import Namespace

        from band import dispatch

        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "demo.json"
            out = Path(tmp) / "result"
            save(
                src,
                {
                    "bpm": 120,
                    "parts": [
                        {
                            "id": k,
                            "engine": "seaboard",
                            "at": i,
                            "score": {
                                "notes": [[0, 60 + i, 0.4]],
                                "tone": "pluck",
                                "tail": 0.4,
                            },
                        }
                        for i, k in enumerate(["a", "b"])
                    ],
                },
            )
            options = Namespace(
                ensemble=src,
                out=out,
                composer_dir=[],
                rate=44100,
                mp3=False,
                stems=True,
                companions=False,
                export_parts=False,
                midi_only=False,
                bank=None,
                tone=None,
                profile=None,
                model=None,
            )
            dispatch(options)
            song = mido.MidiFile(out / "mix.mid")
            self.assertEqual(
                [
                    [m.port for m in tr if m.type == "midi_port"]
                    for tr in song.tracks[1:]
                ],
                [[0], [1]],
            )
            for i, tr in enumerate(song.tracks[1:]):
                tick = 0
                for msg in tr:
                    tick += msg.time
                    if msg.type == "note_on":
                        self.assertEqual(tick, i * 960)
                        break
            a = sf.read(out / "stem-a.wav")[0]
            b = sf.read(out / "stem-b.wav")[0]
            self.assertTrue(np.all(b[:22050] == 0))
            self.assertLess(abs(a + b - sf.read(out / "mix.wav")[0]).max(), 1e-6)
            with self.assertRaises(ValueError):
                dispatch(options)

    def test_portable_export(self):
        import tempfile
        from argparse import Namespace

        from band import TOOLS, dispatch

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "scores"
            dispatch(
                Namespace(
                    ensemble=ROOT / "assets/harbor.json",
                    out=out,
                    composer_dir=[],
                    mp3=False,
                    stems=False,
                    companions=False,
                    export_parts=True,
                    midi_only=False,
                    bank=None,
                    tone=None,
                    profile=None,
                    model=None,
                )
            )
            spec = load_json(out / "expanded.json")
            self.assertEqual({p["engine"] for p in spec["parts"]}, set(TOOLS))
            self.assertEqual(len(list(out.glob("part-*.json"))), 10)
            self.assertFalse((out / "mix.wav").exists())


class Audio(unittest.TestCase):
    def gesture(self, tone, mode="expressive", **kw):
        n = {
            "at": 0,
            "dur": 1,
            "note": 69,
            "strike": 0.8,
            "press": 0.6,
            "slide": 0.5,
            "lift": 0.9,
        }
        p = panel([n | kw], tone=tone, bpm=60, response=mode)
        return voice(p, p.notes[0], 44100, 0, OUT).mean(axis=1)

    def high_ratio(self, x, start, end):
        part = x[round(44100 * start) : round(44100 * end)]
        spec = abs(np.fft.rfft(part * np.hanning(len(part)))) ** 2
        freqs = np.fft.rfftfreq(len(part), 1 / 44100)
        return spec[freqs > 1100].sum() / spec.sum()

    def test_response(self):
        with self.assertRaises(ValueError):
            panel(response="expresive")
        for tone in ["brass", "cello", "archtop", "tenor", "jbass"]:
            np.testing.assert_array_equal(
                self.gesture(tone), self.gesture(tone, "classic")
            )

    def test_harmonics(self):
        for tone, controls, start, end in [
            ("pluck", {"strike": 1}, 0, 0.045),
            ("velvet", {"strike": 1}, 0, 0.09),
            ("silk", {"slide": 1}, 0.3, 0.8),
            ("ember", {"press": 1}, 0.3, 0.8),
            ("glass", {"lift": 1}, 1.01, 1.08),
        ]:
            with self.subTest(tone=tone):
                old, new = [
                    self.high_ratio(self.gesture(tone, mode, **controls), start, end)
                    for mode in ("classic", "expressive")
                ]
                self.assertGreater(new, old * 1.1)

    def test_pulses(self):
        # Detect two pulses per beat in the amplitude envelope.
        def modulation(x):
            t = np.arange(len(x)) / 44100
            amp = abs(x[22050:44100])
            return abs(amp @ np.exp(4j * np.pi * t[22050:44100])) / amp.sum()

        old = modulation(self.gesture("tide", "classic", slide=1))
        new = modulation(self.gesture("tide", slide=1))
        self.assertGreater(new, old + 0.15)
        self.assertGreater(new, modulation(self.gesture("tide", slide=0.5)) + 0.15)

    def test_bellows(self):
        self.assertEqual(abs(self.gesture("accordion", press=0)).max(), 0)
        self.assertGreater(
            np.std(self.gesture("accordion", press=0.8)),
            2 * np.std(self.gesture("accordion", press=0.2)),
        )

    def test_bend_pitch(self):
        x = self.gesture("ember", glide=[[0, 0], [0.25, 0], [0.5, 12], [1, 12]])
        for offset, expected in [(0, 440), (26000, 880)]:
            chunk = x[offset : offset + 11025]
            peak = np.argmax(abs(np.fft.rfft(chunk * np.hanning(len(chunk))))) * 4
            self.assertAlmostEqual(peak, expected, delta=5)

    def test_voices(self):
        for tone in PATCHES:
            p = panel(tone=tone)
            a = voice(p, p.notes[0], 44100, 0, OUT)
            self.assertTrue(
                np.isfinite(a).all() and np.std(a) > 0.001 and abs(a[-1]).max() < 1e-6
            )

    def test_audio(self):
        s = audition("block-m", "flute")
        write_score(s, OUT / "mix", OUT, True, True)
        x, rate = sf.read(OUT / "mix.wav")
        y, _ = sf.read(OUT / "mix.mp3")
        self.assertLess(abs(len(x) - len(y)), 1000)
        self.assertAlmostEqual(abs(x).max(), 0.8, places=5)
        self.assertLess(abs(x[-rate // 20 :]).max(), 0.0005)
        parts = sum(sf.read(OUT / f"mix-{k}.wav")[0] for k in ["01", "fx"])
        self.assertLess(abs(parts - x).max(), 1e-6)

    def test_sampler(self):
        folder = OUT / "samples"
        folder.mkdir(exist_ok=True)
        sr = 44100
        sf.write(
            folder / "A4.wav", 0.3 * np.sin(2 * np.pi * 440 * np.arange(sr) / sr), sr
        )
        data = scan(folder)
        data["samples"][0]["loop"] = [0.15, 0.75]
        save(OUT / "bank.json", data)
        fit = analyze(OUT / "bank.json")
        self.assertAlmostEqual(fit["measurements"][0]["hz"], 440, places=1)
        p = panel([[0, "A4", 4]], tone="flute", bank="bank.json")
        a = voice(p, p.notes[0], sr, 0, OUT)
        self.assertGreater(np.std(a[sr : sr * 2]), 0.01)

    def test_bundled_banks(self):
        files = set()
        for kind in (
            "violin",
            "brass",
            "reed",
            "flute",
            "cello",
            "tenor",
            "archtop",
            "jbass",
        ):
            folder = ROOT / "assets" / "banks"
            bank = load_json(folder / (kind + ".json"))
            for r in bank["samples"]:
                path = folder / r["file"]
                info = sf.info(path)
                if kind in ("archtop", "jbass"):
                    self.assertNotIn("loop", r)
                    self.assertGreater(info.duration, 3)
                else:
                    self.assertLess(r["loop"][1], info.duration)
                self.assertGreater(r["hz"], 0)
                files.add(path)
            p = panel(tone=kind, bank=kind)
            sound = voice(p, p.notes[0], 44100, 0, OUT)
            self.assertTrue(np.isfinite(sound).all() and np.std(sound) > 0.001)
        self.assertEqual(len(files), 282)

    def test_probe(self):
        from tempfile import TemporaryDirectory

        from calibration import learn, probe

        with TemporaryDirectory(dir=OUT) as temp:
            root = Path(temp)
            rate = 16000
            signal = np.zeros(96 * rate)
            for e in probe()["notes"]:
                offset = e["at"] * rate
                hz = 440 * 2 ** ((e["note"] - 69) / 12)
                signal[offset : offset + 2 * rate] = 0.35 * np.sin(
                    2 * np.pi * hz * np.arange(rate * 2) / rate
                )
            sf.write(root / "reference.wav", signal, rate)
            result = learn(root / "reference.wav", root / "grid")
            self.assertEqual(len(result["samples"]), 32)
            save(root / "grid.json", result)
            p = panel(tone="reed", bank="grid.json")
            self.assertGreater(np.std(voice(p, p.notes[0], 44100, 0, root)), 0.001)

    def test_compare(self):
        from comparison import compare

        a = OUT / "control.wav"
        b = OUT / "delayed.wav"
        sr = 44100
        t = np.arange(2 * sr) / sr
        x = np.sin(2 * np.pi * 392 * t) * np.exp(-12 * (t - 0.85) ** 2) * 0.43
        sf.write(a, x, sr, subtype="FLOAT")
        sf.write(b, np.r_[np.zeros(sr // 10), x * 0.5], sr, subtype="FLOAT")
        report = compare(a, b)
        self.assertEqual(report["localDelayMs"], 100)
        self.assertAlmostEqual(report["levelAdjustmentForLocalDb"], 6.02, places=1)
        self.assertGreater(report["envelopeCosine"], 0.999)

    def test_open_notes(self):
        from voices import interpolate_profile

        for name in ("tenor", "archtop", "jbass"):
            profile = load_json(ROOT / "assets" / "profiles" / (name + ".json"))
            fit = interpolate_profile(profile, 58, 0.5)
            self.assertEqual(len(fit["partials"]), 16)
            self.assertEqual(len(fit["envelope"]), 65)
            self.assertTrue(np.all(np.isfinite(fit["envelope"])))

    def test_profiles(self):
        rows = [
            r
            for f in (ROOT / "assets" / "profiles").glob("*.json")
            for r in load_json(f)["measurements"]
        ]
        self.assertEqual(len(rows), 282)
        self.assertTrue(all(r["coverage"] > 0.7 for r in rows))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
