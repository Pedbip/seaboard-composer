# Seaboard Composer 1.3.0

**An AI agent skill for composing original music with ROLI Seaboard gestures.** Describe a performance to Codex or Claude Code. The agent writes an editable JSON score with independent pitch, pressure and timbre curves for each finger. Python renders stereo WAV, MP3 and MPE MIDI locally.

[Português](README.pt-BR.md) · [Listen to the 26-second demo](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/gestos-depois.mp3) · [Download the offline guide](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/Seaboard.html) · [Keyboard profiles](#keyboard-profiles) · [Sample credits](#sound-sources)

> Write a 20-second cue for the first light after a storm. Hold a low D while the upper voice bends up three semitones. Let the strings turn into brass as the sun appears. Save the score, audio and MIDI.

The engine runs offline after dependency installation. You can compose without a keyboard, a DAW or a ROLI account. Your agent may need its own connection. The project includes eight base keyboard profiles, 22 playable configurations, 20 voices and 282 CC0 recordings.

## Install

Choose one method per agent. This repository hosts the `pedbip-seaboard` marketplace with one plugin and one skill. Python 3.10 or newer is required for rendering.

[Codex marketplace](#codex-marketplace) · [Claude Code marketplace](#claude-code-marketplace) · [Skills CLI](#skills-cli) · [Manual ZIP](#manual-zip) · [Git and Python](#git-and-python)

### Codex marketplace

In a terminal with Codex plugin support, run the following commands. Start a new session after installation.

~~~sh
codex plugin marketplace add Pedbip/seaboard-composer
codex plugin add seaboard-composer@pedbip-seaboard
codex plugin list --marketplace pedbip-seaboard
~~~

### Claude Code marketplace

In Claude Code chat, run each command separately.

~~~text
/plugin marketplace add Pedbip/seaboard-composer
/plugin install seaboard-composer@pedbip-seaboard
/reload-plugins
~~~

### Skills CLI

With Node.js installed, choose the command for your agent.

~~~sh
npx skills add Pedbip/seaboard-composer --skill seaboard-composer -a codex
npx skills add Pedbip/seaboard-composer --skill seaboard-composer -a claude-code
~~~

### Manual ZIP

Download the [standalone skill ZIP](https://github.com/Pedbip/seaboard-composer/releases/download/v1.3.0/seaboard-composer-v1.3.0.zip). Extract the `seaboard-composer` folder into one of these locations.

| Agent | Current project | All projects |
|---|---|---|
| Codex | `.agents/skills/` | `~/.codex/skills/` or `$CODEX_HOME/skills/` |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |

Check that the installed folder contains `SKILL.md`, `scripts/`, `references/`, `agents/` and `assets/`. Restart the agent.

### First render

After installing the plugin or standalone skill, open your music project and ask your agent to run this check.

> Use Seaboard Composer. Find the installed skill, create a Python 3.10+ virtual environment in this project and install scripts/requirements.txt from the skill. Run scripts/seaboard.py with the bundled assets/gestos.json score, --mp3 and a new output prefix under output/. Check the audio and MIDI, then give me the files.

Expect about 26 seconds of audio. Keep renders outside the plugin folder.

### Git and Python

For the full project with previews, the offline guide and tests, run these commands.

~~~sh
git clone https://github.com/Pedbip/seaboard-composer.git
cd seaboard-composer
python setup.py --agent both --test
python compose.py --score skills/seaboard-composer/assets/gestos.json --out output/gestures --mp3
~~~

The installer creates a local environment and registers project skills for both agents. Choose `--agent codex` or `--agent claude` for one agent. Add `--user` for a personal installation. Use `python setup.py` for the engine alone. To update a checkout, run `git pull --ff-only` and `python setup.py --test`. The installer preserves differing skill copies.

## Hear the five gestures

Open the downloaded [Seaboard.html](Seaboard.html) in a browser and switch between A and B while the same 23 notes play. The two renders share a MIDI performance and are matched to −18 LUFS. The guide and detailed references are in Portuguese.

[Classic MP3](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/gestos-antes.mp3) · [Expressive MP3](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/gestos-depois.mp3) · [Editable score](skills/seaboard-composer/assets/gestos.json) · [Measurements](skills/seaboard-composer/references/demos.md)

| Time | Voice | Listen for |
|---|---|---|
| 0:00 | `pluck` | Strike brings out the pick attack. |
| 0:04 | `tide` | Slide introduces a pulse in time with the score. |
| 0:08 | `silk` | Slide moves from strings to brass during a sustained chord. |
| 0:12 | `ember` | Press brightens the lead while Glide bends its pitch. |
| 0:16 | `glass` | Lift excites a brief resonance on release. |
| 0:20 | `velvet` | A firmer strike brings out the electric piano tine. |

Use `"response":"classic"` for the original 1.2 response. The default is `expressive`. Try `accordion` with a long pressure swell to control the bellows.

## Keyboard profiles

| Model ID | Surface | Keys | Controls |
|---|---|---:|---|
| block | Seaboard BLOCK | 24 | 5D, octaves, Glide Lock |
| block-m | BLOCK M / Seaboard M | 24 | 5D, modular layouts, programs |
| rise-25 | RISE 25 | 25 | 5D, three faders, XY, pedal |
| rise-49 | RISE 49 | 49 | 5D, three faders, XY, pedal |
| rise-2 | RISE 2 / Seaboard 2 | 49 | 5D, three faders, XY, pedal |
| grand-studio | GRAND Studio | 37 | 4D, SoundDial, two pedals |
| grand-stage | GRAND Stage | 61 | 4D, SoundDial, three pedals |
| grand-lfe | GRAND Limited First Edition | 88 | 4D, SoundDial, three pedals |

The default profile is RISE 2. GRAND omits Slide. “Tiny Seaboard” is a local alias for BLOCK M. The [catalog](skills/seaboard-composer/references/gear.md) distinguishes playable layouts, hardware accessories and external software.

~~~sh
python compose.py --models
python compose.py --tones
python compose.py --catalog "Airwave"
python compose.py --rig "Seaboard M x2 + Airwave" --out output/air --mp3
~~~

## Write a score

Save the following as `phrase.json`. The upper finger slides up three semitones while the lower one falls by two. Each gesture uses pairs of note fraction and value. Onset and duration are in beats.

~~~json
{
  "model":"rise-2", "tone":"cello", "bpm":78,
  "notes":[
    {"at":0,"note":"E4","dur":3,"strike":0.63,"lift":0.36,
     "glide":[[0,0],[0.6,0],[1,3]],"slide":[[0,0.2],[1,0.86]],
     "press":[[0,0.18],[0.5,0.87],[1,0.1]],"vibrato":[19,5.2,0.21]},
    {"at":0.12,"note":"A3","dur":2.8,"glide":[[0,0],[1,-2]],"press":0.4}
  ]
}
~~~

~~~sh
python compose.py --score phrase.json --out output/phrase --mp3 --stems
~~~

Use a new output prefix for each revision. The engine exports 24-bit stereo WAV, a gesture CSV, MIDI and editable JSON. Use `--rate 48000` for video or `--midi-only` for an external instrument. If a DAW combines MIDI ports, load each numbered MIDI file into a separate MPE instrument.

## More performances

| Piece | Audio | Score |
|---|---|---|
| Maré de vidro | [Full mix](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/mare.mp3) | [Multiple tracks](skills/seaboard-composer/assets/mare.json) |
| Correntes de ar | [Full mix](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/airwave.mp3) | [Airwave, Lightpad and GRAND](skills/seaboard-composer/assets/airwave.json) |
| Depois da chuva | [Recorded instruments](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/trio.mp3) · [Synthesis](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/trio-sintese.mp3) | [Sax, guitar and bass](skills/seaboard-composer/assets/trio.json) |

## Sound sources

Synthesis is the default. Set both `tone` and `bank` to `violin`, `cello`, `flute`, `reed`, `brass`, `tenor`, `archtop` or `jbass` to play the corresponding recordings. Use `sampleMix` between 0 and 1 to blend them.

The 282 CC0 recordings come from [VSCO 2 Community Edition](skills/seaboard-composer/references/calibration.md), [VCSL and Karoryfer](skills/seaboard-composer/references/roli.md). The source manifests identify the individual files and revisions. The CC0 designation applies to those recordings.

This independent project models gestures and MIDI behavior in software. It does not include ROLI software, Equator2 presets or audio from YouTube. Gesture mappings draw on published descriptions of ROLI demonstrations. The measurements compare local renders and independent instrument recordings. Acoustic equivalence to Equator2 and hardware sensor response have not been established.

[Score and controls](skills/seaboard-composer/references/score.md) · [Skill instructions](skills/seaboard-composer/SKILL.md) · [Tests](skills/seaboard-composer/scripts/verify.py) · [Omnichord Composer](https://github.com/Pedbip/omnichord-composer)
