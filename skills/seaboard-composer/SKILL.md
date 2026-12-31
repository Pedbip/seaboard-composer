---
name: seaboard-composer
description: Compose, edit, play and render original ROLI Seaboard BLOCK, BLOCK M, Seaboard M, Tiny Seaboard, RISE 25, RISE 49, RISE 2, Seaboard 2 and GRAND performances. Use local Python for polyphonic 5D touch curves, MPE MIDI, per-note bends, vibrato, Airwave, Lightpad, BLOCKS, Smart Chords, accessories, multisamples, calibration, JSON, stereo WAV, MP3 and stems.
---

# Seaboard Composer

Use [the model and score guide](references/score.md) to choose the hardware profile. Respect explicit model, tone, range, tempo, samples and output preferences. Default to rise-2, silk and MPE. Tiny Seaboard is an informal alias for block-m. GRAND is 4D. Do not add Slide or an XY pad to GRAND. Distinguish an emulated touch, a sampled instrument and a real external preset.

Use [the catalog and accessory guide](references/gear.md) for Songmaker, Airwave, Lightpad, Touch, Live or Loop Block, software, instrument editions and compatibility. Run --catalog with an optional search phrase and --model to filter the inventory. Choose a playable configuration with --rig or use its ID as model. Treat external sound packs as metadata only. See [the Airwave performance](assets/airwave.json).

For Equator2-style gestures see [the demo map and evidence limits](references/demos.md) and [the six listening examples](assets/gestos.json). Use expressive response by default. Select classic for 1.2 playback. Use silk for strings into brass, tide for rhythmic Slide, pluck for picked attacks, ember for pressure-driven brightness, glass for Lift resonance, velvet for electric piano or accordion for bellows. These mappings are original synthesis. Do not claim an acoustic match to the external presets.

Create an editable JSON score. For a sustained lead vary pressure before adding pitch motion. Try one delayed vibrato and a slower change of brightness. Offset neighbouring fingers and give each a distinct pitch trajectory. Keep bends inside the playing surface. Let the last release breathe. For counterpoint on one sound, use simultaneous fingers in one track. Separate instruments get independent MIDI ports.

Use [Maré de vidro](assets/mare.json) as a working multitrack example. The caller's working directory controls where output is written. If the checkout is available, run python compose.py from its root after python setup.py. From a standalone skill, set up a local Python 3.10+ virtual environment, install scripts/requirements.txt into it and invoke scripts/seaboard.py with that interpreter. No external samples are required.

~~~sh
python scripts/seaboard.py --models
python scripts/seaboard.py --tones
python scripts/seaboard.py --score score.json --out output/cue --mp3 --stems
python scripts/seaboard.py --audition violin --model block-m --bank violin --out output/test --mp3
~~~

For acoustic tenor saxophone, archtop guitar and electric bass, see [the CC0 sources and performance comparison](references/roli.md). Choose tenor, archtop or jbass for both tone and bank to play recordings. These are independent instruments. Use --compare for two authorized bounces of the same musical performance. See [the trio](assets/trio.json).

Consult [calibration](references/calibration.md) for sample selection and hardware probes. Never describe the local voices as Equator presets. Use a fresh prefix. Verify duration, decoded peak, ending, per-note channels, pitch range and correct MIDI routing before delivery. Include audio, JSON and MIDI. For multitrack MIDI, mention the numbered files for hosts that combine ports. Do not transmit to a physical output unless requested.
