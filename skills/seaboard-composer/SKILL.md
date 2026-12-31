---
name: seaboard-composer
description: Compose, edit and render ROLI Seaboard performances with independent 5D gestures, Smart Chords, Airwave, BLOCKS, MPE, WAV, MP3 and stems. Explain Seaboard BLOCK, BLOCK M, Seaboard M, Tiny Seaboard, RISE 25/49/2, Seaboard 2 and GRAND. Arrange any combination of Handpan, LIVEN Ambient, Kaossilator, Chiptune, HandMusic, Seaboard, Theremin, Omnichord and Stylophone Composer. Use the native Stylophone cross synth for accompaniment or MIDI attack doubling.
---

# Seaboard Composer 2.0.0

## Choose the instrument

For a playing question, name the exact model, explain the gesture and show its score equivalent. Consult the [keyboard and MIDI manual](references/score.md) and [equipment guide](references/gear.md). Use `--models`, `--catalog`, `--chords` and `--tones` to verify the local inventory. Choose a rig with `--rig` or its ID in model. Respect requested range, tuning, tempo, timbre and technique. Default to rise-2, silk and MPE. Tiny Seaboard is an informal alias for block-m. GRAND has four dimensions, no Slide or XY, and joins neighboring semitones. Small BLOCK layouts can span one to four units. Keep panel constraints enabled. Explain any physically impossible request and offer a playable voicing.

Use the [chord dictionary](references/chords.md) for all fixed and scale-based voicings, interval formulas, inversions, bass and voice leading. Write a simultaneous pitch list for shared curves. For independent pressure, attacks, pitch and releases write one event per finger. Count overlapping voices and check the whole Glide path. On a 5D surface use semitoneLegato false for independent minor seconds. A single pitch can trigger a chord with the per-event chord property. Arpeggiate dense voicings when space or channels run out.

## Compose and edit

Identify duration, mood, scene changes, lead register, room for dialogue and delivery formats. Choose useful defaults for unspecified details. Write original notes and save an editable score. A new seed alone does not create a new piece. Keep the original when revising. Vary pressure before pitch on sustained tones, delay vibrato and avoid identical curves across fingers. Let the final release finish. Use [Glass Tide](assets/mare.json) for multitrack routing, [Air Currents](assets/airwave.json) for accessories and [Six Gestures](assets/gestos.json) for response.

Choose silk for strings moving to brass, tide for rhythmic Slide, ember for pressure-controlled brightness, pluck for picked transients, velvet for electric piano, glass for Lift resonance and accordion for pressure-driven bellows. Default to expressive. Use classic for version 1.2 playback. See [gesture references and limits](references/demos.md). Separate controller behavior, local synthesis, independent recordings and external presets. Never promise tactile identity or an acoustic match to Equator2.

## Combine instruments

For a duet, multiple libraries, rhythmic doubling or any Stylophone synth request, read [the ensemble guide](references/ensemble.md) and inspect [Lantern Harbor](assets/harbor.json). Run `--companions`. Read the selected companion's own SKILL.md and score references from the resolved location. Use the native engines. Preserve specific presets and panel checks. Use only the libraries the arrangement needs.

- Use Handpan for ringing field patterns, HandMusic for claps and footsteps, Chiptune for short pitched replies and Kaossilator for XY gestures. Keep their native event order and IDs.
- Use Omnichord for strums and rhythm, LIVEN Ambient for slow layers, Theremin for connected melody and Seaboard for independent finger expression. Let one lead yield to another.
- For a bass pulse, chord bed or root line write a harmony chart and a Stylophone part with follow set to pulse, chord or root. For any source's attacks add a separate Stylophone part with double set to the earlier part ID. This uses the installed cross synth. Use dedicated written tracks for independent stylus leads, other synths or custom sequences.
- Use [Stone Steps](assets/crossing.json) to add an Omnichord-style ensemble map to a native Seaboard score. Set followPart to the source ID. For percussion set triggerNote and triggerGate explicitly. Choose cross, pad, sub, arp, pluck, saw or blip for the synth. Pin a specific companion with --composer-dir NAME=PATH.
- Keep one fixed ensemble BPM and compatible meters. Match register and tuning in the native scores. Preserve the original conductor and the expanded take. If an engine is missing, locate the trusted checkout with --composer-dir or export editable written scores with --export-parts. Name any missing dependency. Do not silently substitute another instrument.

## Render and deliver

From a checkout, run python setup.py once and use python compose.py. From an installed skill, use a Python 3.10+ environment in the project, install scripts/requirements.txt there, and invoke the installed scripts/seaboard.py by absolute path. Chiptune requires Node.js 18+. Use a fresh output prefix for solo work and a fresh directory for an ensemble.

~~~sh
python scripts/seaboard.py --score assets/gestos.json --out output/gestures --mp3 --stems
python scripts/seaboard.py --audition violin --model block-m --bank violin --out output/violin --mp3
python scripts/seaboard.py --companions
python scripts/seaboard.py --ensemble assets/harbor.json --out output/harbor --mp3 --stems
~~~

Read [calibration](references/calibration.md) for samples and probes and [the acoustic trio](references/roli.md) for tenor, archtop and jbass. To play recordings set tone and bank to the same measured voice. Compare only authorized renders of the same material. Keep personal recordings outside the package. Do not send to a physical output without a request.

Verify decoded peak, duration, ending, edit points, stem sum, note counts and MIDI channels. Deliver audio, editable JSON and MIDI. Include routing and separate parts for multi-instrument projects. Explain part offsets and MIDI ports for hosts that merge channels. Distinguish tested renderers from untested hardware or unavailable software.
