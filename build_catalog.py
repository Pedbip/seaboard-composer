"""Build the offline listening guide using the skill environment."""

import base64
import io
import json
import sys
from pathlib import Path

import soundfile as sf

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "skills/seaboard-composer/scripts"))
from gear import CHORDS
from seaboard import MODELS, PATCHES, audition, compile_score, render


def encode(data):
    return base64.b64encode(data).decode("ascii")


def preview(s):
    audio, _ = render(compile_score(s), s, root, 44100)
    f = io.BytesIO()
    sf.write(f, audio, 44100, format="MP3", compression_level=0.28)
    return encode(f.getvalue())


sounds = {}
for tone, patch in PATCHES.items():
    s = audition("rise-2", tone)

    sounds[tone] = {
        "demo": preview(s),
        "partials": patch[4],
        "attack": patch[0],
        "release": patch[3],
    }
    bank = root / "skills/seaboard-composer/assets/banks" / (tone + ".json")
    if bank.exists():
        sounds[tone]["bank"] = preview(dict(s, bank=str(bank)))
template = (root / "player.html.in").read_text(encoding="utf-8")
(root / "Seaboard.html").write_text(
    template.replace("__AIRMP3__", encode((root / "previews/airwave.mp3").read_bytes()))
    .replace(
        "__CATALOG__",
        (root / "skills/seaboard-composer/assets/catalog.json").read_text(
            encoding="utf8"
        ),
    )
    .replace("__BEFORE__", encode((root / "previews/gestos-antes.mp3").read_bytes()))
    .replace("__AFTER__", encode((root / "previews/gestos-depois.mp3").read_bytes()))
    .replace("__HARBOR__", encode((root / "previews/harbor.mp3").read_bytes()))
    .replace(
        "__CHORDS__",
        json.dumps(CHORDS | {"triad": CHORDS["maj"], "seventh": CHORDS["maj7"]}),
    )
    .replace("__MODELS__", json.dumps(MODELS))
    .replace("__SOUNDS__", json.dumps(sounds))
    .replace("__DEMO__", encode((root / "previews/mare.mp3").read_bytes())),
    encoding="utf-8",
)
