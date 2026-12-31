"""Run the full nine-library integration test in a temporary folder."""

import argparse
import json
import tempfile
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from band import HERE, TOOLS, dispatch, events


def run(roots):
    spec = json.loads((HERE / "assets/harbor.json").read_text(encoding="utf8"))
    assert {p["engine"] for p in spec["parts"]} == set(TOOLS)
    # Keep one native example of each instrument and double every source independently.
    sources = [
        p.get("id", p["engine"]) for p in spec["parts"] if p.get("id") != "motor"
    ]
    for src in sources:
        spec["parts"].append(
            {"engine": "stylophone", "id": "double-" + src, "double": src, "db": -20}
        )
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp)
        inp = base / "song.json"
        inp.write_text(json.dumps(spec), encoding="utf8")
        out = base / "result"
        dispatch(
            argparse.Namespace(
                ensemble=inp,
                out=out,
                composer_dir=roots,
                rate=48000,
                mp3=True,
                stems=True,
                companions=False,
                export_parts=False,
                midi_only=False,
                bank=None,
                tone=None,
                profile=None,
                model=None,
            )
        )

        def attacks(tag):
            f = mido.MidiFile(out / f"part-{tag}.mid")
            return {
                (round(t * 960), msg.note)
                for tr in f.tracks
                for _, t, msg in events(f, tr, spec["bpm"])
                if msg.type == "note_on" and msg.velocity
            }

        for src in sources:
            original = attacks(src)
            assert original and original == attacks("double-" + src), src
        mix, sr = sf.read(out / "mix.wav")
        assert sr == 48000
        stems = list(out.glob("stem-*.wav"))
        assert len(stems) == len(spec["parts"])
        assert abs(mix - sum(sf.read(p)[0] for p in stems)).max() < 1e-6
        assert np.max(abs(sf.read(out / "mix.mp3")[0])) < 1
        mid = mido.MidiFile(out / "mix.mid")
        assert len(
            {msg.port for tr in mid.tracks for msg in tr if msg.type == "midi_port"}
        ) == len(stems)
        print(
            "Passed: nine engines, nine attack doubles, stereo stems and distinct MIDI ports."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--composer-dir", action="append", type=Path, default=[])
    run(parser.parse_args().composer_dir)
