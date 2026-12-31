# Seaboard Composer 2.0.0

**An AI agent skill for composing original music with ROLI Seaboard gestures.** Describe a performance to Codex or Claude Code. The agent writes an editable JSON score with independent pitch, pressure and timbre curves for each finger. Python renders stereo WAV, MP3 and MPE MIDI locally.

[Hear all nine libraries](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/harbor.mp3) · [Listen to the 26-second demo](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/gestos-depois.mp3) · [Download the offline guide](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/Seaboard.html) · [Keyboard profiles](#keyboard-profiles) · [Sample credits](#sound-sources)

> Write a 20-second cue for the first light after a storm. Hold a low D while the upper voice bends up three semitones. Let the strings turn into brass as the sun appears. Save the score, audio and MIDI.

The engine runs offline after dependency installation. You can compose without a keyboard, a DAW or a ROLI account. Your agent may need its own connection. The project includes eight base keyboard profiles, 22 playable configurations, 20 voices and 282 CC0 recordings.

## New in version 2

Seaboard Composer can now coordinate **all nine Composer libraries**. Write one arrangement, give each player a native score, and let the Stylophone cross synth follow a chord chart or double the attacks of any part. The Seaboard engine can still run on its own.

[Arrange a band](#arrange-a-band) · [Chord dictionary](#chord-dictionary) · [Five dimensions](#five-dimensions) · [MIDI routing](#midi-routing) · [Airwave](#airwave) · [BLOCKS](#blocks-and-studio) · [Voices](#voices-and-mix)

> Write an eight-bar piece in E minor. Start with Seaboard and handpan. Bring in a Stylophone cross pulse, Omnichord strums and quiet body percussion. Let the theremin take the last phrase. Save the native scores and a mix with aligned stems.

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

Download the [standalone skill ZIP](https://github.com/Pedbip/seaboard-composer/releases/download/v2.0.0/seaboard-composer-v2.0.0.zip). Extract the `seaboard-composer` folder into one of these locations.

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

The installer creates a local environment and registers project skills for both agents. Choose `--agent codex` or `--agent claude` for one agent. Add `--user` for a personal installation. Use `python setup.py` for the engine alone. To update a checkout, run `git pull --ff-only` and `python setup.py --test`. The installer upgrades an unmodified 1.3.0 skill and preserves customized copies. Update marketplace installations through the same marketplace. Avoid installing both a plugin and a standalone copy for one agent.

## Arrange a band

[Listen to Lantern Harbor](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/harbor.mp3) · [Edit the arrangement](skills/seaboard-composer/assets/harbor.json) · [Download the MIDI](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/harbor.mid)

[Stone Steps](https://raw.githubusercontent.com/Pedbip/seaboard-composer/main/previews/crossing.mp3) · [Hand percussion and two synth followers](skills/seaboard-composer/assets/crossing.json)

The 23-second arrangement uses ten performances. The Seaboard melody opens above handpan, LIVEN and the Stylophone cross synth. Omnichord and body percussion enter on the second bar. Chiptune and Kaossilator answer from opposite sides of the mix. Theremin takes over in bar five and the stylus replies. Each part uses the corresponding library.

### Companion marketplaces

Install only the companions you plan to use. All nine are needed for the complete example. For each row, use the repository and marketplace names below. This project supplies Seaboard Composer and the coordinator. Each companion ships separately.

| Repository | Marketplace | Version used in the example |
|---|---|---|
| [Pedbip/seaboard-composer](https://github.com/Pedbip/seaboard-composer) | pedbip-seaboard | 2.0.0 |
| [Pedbip/stylophone-composer](https://github.com/Pedbip/stylophone-composer) | pedbip-stylophone | 1.1.0 |
| [Pedbip/omnichord-composer](https://github.com/Pedbip/omnichord-composer) | pedbip-omnichord | 4.1.0 |
| [Pedbip/handpan-composer](https://github.com/Pedbip/handpan-composer) | pedbip-handpan | 2.0.0 |
| [Pedbip/liven-ambient-composer](https://github.com/Pedbip/liven-ambient-composer) | pedbip-liven | 1.2.1 |
| [Pedbip/kaossilator-composer](https://github.com/Pedbip/kaossilator-composer) | pedbip-kaossilator | 1.4.0 |
| [Pedbip/chiptune-composer](https://github.com/Pedbip/chiptune-composer) | pedbip-chiptune | 1.0.0 |
| [Pedbip/handmusic-composer](https://github.com/Pedbip/handmusic-composer) | pedbip-handmusic | 2.0.0 |
| [Pedbip/theremin-composer](https://github.com/Pedbip/theremin-composer) | pedbip-theremin | 1.0.0 |

The original preview used the versions above. The nine-engine test also passed with Stylophone 1.2.0, Omnichord 4.2.0, Chiptune 1.1.0 and Kaossilator 1.5.0.

For example, install the Stylophone partner with these Codex commands.

~~~sh
codex plugin marketplace add Pedbip/stylophone-composer
codex plugin add stylophone-composer@pedbip-stylophone
~~~

In Claude Code use the same repository and plugin names.

~~~text
/plugin marketplace add Pedbip/stylophone-composer
/plugin install stylophone-composer@pedbip-stylophone
/reload-plugins
~~~

For Git installations, put companion checkouts in one trusted directory and supply that directory with --composer-dir. For mixed installations, repeat --composer-dir with individual repositories or skill paths. Run --companions first. If all required skills are discovered, omit --composer-dir. Python dependencies for the tested companions are covered by the Seaboard environment. Chiptune also needs Node.js 18 or newer.

### Plan the arrangement

1. Choose a fixed BPM and a bar count. Agree on meter and concert pitch. Use 4/4 and A4 = 440 Hz across the nine unless the selected scores support the same alternative. Use one part per independently mixed source. For a tempo change render constant-tempo sections separately and align them in a DAW.
2. Assign bass and pulse first, then chord support, then one lead at a time. Alternate held Seaboard notes with short stylus answers. Keep percussion transients clear of speech. Leave release time.
3. Run `--companions`. Read each selected folder's SKILL.md, references/score.md and relevant model guides. Preserve that engine's playable ranges, panel rules, score keys, presets and samples. For Stylophone read references/controls.md. For a new instrument version check its supplied example before changing controls.
4. Write a conductor JSON with `bpm`, optional `meter` in quarter notes, optional `harmony` and a `parts` list. Keep the original conductor. Its followers recalculate when harmony changes. The expanded export freezes the generated events.
5. Render and check timing, clipping, stem alignment, note count and instrument roles. Deliver the conductor, mix, MIDI, routing and requested stems. A port-aware DAW can play mix.mid. Otherwise use the individual files with their part offsets.

### Instruments and native events

| Engine ID | Part to write | Timing and playing constraints |
|---|---|---|
| seaboard | notes with independent Press, Slide and Glide, or fixed chord qualities | [beat,pitch,duration,strike]. Use MPE for independent fingers. GRAND omits Slide. |
| stylophone | Monophonic lead, classic or bass with tabs, plus cross, pad, sub or arpeggio synth tracks | tracks[].bars contains [beat,key,length,level]. Bright Pink lead uses A4–E6. Use note names for stylus pitches. Use chords or steps for synths. |
| omnichord | Choose a panel and mode. Set a chord per bar, rhythm and strumplate sweeps | Each sweep uses [beat,first index,count,span,strength]. Check --models and keep panelOnly enabled unless creative mode is requested. |
| handpan | Choose handpan or tongue, a scale, tone and playing side. Leave room for ringing | Track bars contain [beat,field or pitch,velocity,technique]. Check the instrument layout before using a numbered field. |
| liven-ambient | Write drone, pad, atmos and noise in layers. Give motion to a slow control | Notes use [step,pitch,length,level]. Steps begin at 1. Set step to 1 for one step per quarter and steps to the length of the pattern. |
| kaossilator | Choose one of 100 KO-1 program models and a scale and key. Sequence one XY contact per track | Events have at, dur, x and y, or xy points in elapsed beats. Read assets/panel.json for the program's Y axis and gate behavior. |
| chiptune | Pick an engine patch ID, profile and compact answering line. Use Node.js 18+ | [start,duration,pitch,velocity,bend] puts duration second. Use speed 1. The native CLI emits mix.wav and notas.mid. |
| handmusic | Use hand and body recordings for percussion. body_only selects the recorded body palette | Track bars use [beat,sound ID,strength]. @passo = step, @estalo = snap, @palma = clap, @coxa = thigh. An empty bar is a rest. |
| theremin | Write one continuous pitch and volume phrase at a time. Close the volume gesture before a leap | Set at, dur, pitch and volume. Curve times are fractions of the phrase. A compact event uses [beat,pitch,length,level]. |

Each part passes a full native score to its companion. Its internal tracks can use that engine's other instruments. The table describes starting points. Native validators remain authoritative. A mix uses each engine's rendered WAV, so timbre survives effects and instrument-specific synthesis.

### Stylophone synth for any source

~~~json
{
  "bpm":96, "meter":4, "harmony":[["D3","min"],["G3","7"]],
  "parts":[
    {"id":"keys","engine":"seaboard","follow":"chord","score":{"tone":"velvet"}},
    {"id":"bass","engine":"stylophone","follow":"pulse","db":-8,"score":{"echo":0}},
    {"id":"taps","engine":"stylophone","double":"keys","at":0.25,"db":-13}
  ]
}
~~~

- `follow` accepts root, chord or pulse. Write one [root, fixed quality] per bar. The root follower sustains the root. Chord sustains the full stack. Pulse uses short half-beat gates, leaves every third step empty in groups of four and answers on the highest chord tone. Seaboard writes note lists. Stylophone appends a native Bright Pink cross track, and can retain other written tracks. The other engines use their own scores. Changing harmony updates followers only.
- `double` on a Stylophone part reads the Note On events of an earlier part from any engine. It collapses simultaneous unisons, transfers MIDI pitch, velocity and attack position, and plays the real Bright Pink cross engine with a gate up to a quarter of a beat. An optional at adds a delay relative to the source. Bends and controller curves remain in the original part. Drum key numbers become pitches. Prefer a harmony pulse for tuned accompaniment to unpitched percussion.
- For independent synth figures, author a native Stylophone score with `tracks` and `voice:"cross"`. Use a separate part for each independently mixed synth. The lead and cross share a library and have different playing rules.

### Omnichord-style guest map

Keep an ordinary Seaboard score at the root and add an ensemble object with one key per guest. Use `composer` for the engine ID, `gainDb` for the trim and `score` for its native music. Put Stylophone voices in `stylophone.tracks`. A track with `followPart` becomes a separate synth stem. Point it to `seaboard` or a guest ID. Omit bars for that follower. A fixed `triggerNote` turns a drum rhythm into a pitched line. Set `triggerGate` in beats, default 0.25. Coincident pitches collapse into one attack. Gates shorten before repeated notes. Keep written stylus bars on a separate track.

See [Stone Steps](skills/seaboard-composer/assets/crossing.json) for a Seaboard keyboard with hand percussion triggering cross and the keyboard triggering pluck. This is a Seaboard-led arrangement. Omnichord harp bars belong inside a guest score. Use the corresponding native CLI when another instrument leads the session.

~~~sh
python compose.py --score skills/seaboard-composer/assets/crossing.json --out output/stone-steps --mp3 --stems
python compose.py --companions --composer-dir stylophone=../stylophone-composer
~~~

Both --score and --ensemble accept an arrangement. The parts format accepts composer, gainDb and followPart as aliases for engine, db and double. For generated Stylophone parts use `"synth":{"voice":"pad","attack":0.3}` to choose a different sound. The seven synth choices are cross for bright modulated attacks, pad for a slow chord bed, sub for a low pulse, arp for cycling chord tones, pluck for short decays, saw for sustained edges and blip for sharp accents. Additional controls pass to Stylophone's native validator. Use one synth per part for independent timing and mix. Set part db to balance separately normalized voices. Do not nest a second ensemble inside a guest.

### Render and exchange

~~~sh
python compose.py --companions
python compose.py --ensemble skills/seaboard-composer/assets/harbor.json --export-parts --out output/scores
python compose.py --ensemble skills/seaboard-composer/assets/harbor.json --composer-dir ../instruments --out output/harbor --stems --mp3 --rate 48000
~~~

Standalone skill users replace python compose.py with their interpreter and scripts/seaboard.py. Use --composer-dir NAME=PATH to pin one explicit installation without fallback. The optional unnamed --composer-dir accepts a trusted skill folder, a repository or a directory of repositories. Repeat it for separate paths. Explicit locations take priority over sibling skills, personal skills and plugin caches. Use absolute paths for external sample resources. Scores cannot specify executable paths. Each companion runs in a separate process with the current Python interpreter, except Chiptune which uses Node on PATH. Install each selected engine's requirements. No automatic downloads occur. If an engine is missing, use --export-parts to save written and harmony-generated JSON for later. MIDI doubling requires a rendered source.

Use 1–64 parts. The optional lowercase id defaults to the engine ID. Repeat an engine with distinct IDs. Set score to an object or a JSON path relative to the conductor. Native scores inherit BPM. Explicit bpm and meter must agree. Set at as a nonnegative offset in beats, db from −90 to +18, pan from −1 to 1. Meter counts quarter notes and controls generated bars and the master signature. Set matching pattern lengths and meter in native scores. Global tuning, swing and arrangement edits remain explicit in the individual parts.

Use a new output directory. mix.wav is 24-bit stereo. --mp3 adds a listening copy. --stems gives aligned floating-point stems with a common gain, including each part's native effects. The mixer resamples as needed, retains the longest tail and caps mix and stem peaks at 0.78. expanded.json contains the native score objects. part-*.json, MIDI, tabs and CSV are on the original part timeline. mix.mid has 960 ticks per quarter and separate ports, with conductor offsets applied. routing.json identifies the ports. Audio gain and pan apply to the mix and stems. Preserve native MIDI when moving CC automation or interpreting percussion.

For development run scripts/check_band.py with the same --composer-dir arguments. It renders the nine libraries and tests each source against its synth double, then checks ports, 48 kHz stems and decoded MP3 peaks.

## Hear the five gestures

Open the downloaded [Seaboard.html](Seaboard.html) in a browser and switch between A and B while the same 23 notes play. The two renders share a MIDI performance and are matched to −18 LUFS. The English offline guide includes a playable chord explorer and a filterable equipment catalog.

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

## Chord dictionary

A Seaboard is a continuous keyboard. A chord is several simultaneous finger contacts. Any combination fitting its physical range can be written as a note list. The 26 fixed qualities and two scale-based generators below are Composer shortcuts. They also work on a single-key trigger before arpeggiation.

### Chord formulas

Each number is a semitone distance above the root. The example starts at C4. Accidentals show harmonic spelling. In JSON use MIDI numbers or single sharps and flats.

| Type | Semitones | Notes on C | How it works |
|---|---|---|---|
| maj | 0 4 7 | C E G | A major third establishes a major tonic. |
| min | 0 3 7 | C Eb G | A lowered third establishes a minor tonic. |
| power | 0 7 | C G | An open fifth leaves the third to another voice. |
| dim | 0 3 6 | C Eb Gb | Two stacked minor thirds create tension. |
| aug | 0 4 8 | C E G# | Raise the fifth to approach A by a half step. |
| sus2 | 0 2 7 | C D G | Replace the third with a second, then resolve D to E. |
| sus4 | 0 5 7 | C F G | Replace the third with a fourth, then move F down to E. |
| 6 | 0 4 7 9 | C E G A | Add the sixth to a major triad for a gentle ending. |
| m6 | 0 3 7 9 | C Eb G A | A natural sixth brightens the minor triad. |
| 7 | 0 4 7 10 | C E G Bb | E and Bb pull toward F and A in an F-major resolution. |
| m7 | 0 3 7 10 | C Eb G Bb | A minor triad with a minor seventh works as ii in Bb. |
| maj7 | 0 4 7 11 | C E G B | A leading tone colors the major tonic. |
| dim7 | 0 3 6 9 | C Eb Gb Bbb | Four equal minor-third steps around the octave. Bbb sounds as A. |
| m7b5 | 0 3 6 10 | C Eb Gb Bb | Half-diminished, often ii before F7 in Bb minor. |
| mMaj7 | 0 3 7 11 | C Eb G B | The major seventh adds a leading tone over minor harmony. |
| 7sus4 | 0 5 7 10 | C F G Bb | Resolve F to E to reveal the dominant seventh. |
| add9 | 0 4 7 14 | C E G D | Add high D to major while leaving out the seventh. |
| madd9 | 0 3 7 14 | C Eb G D | Add high D over the minor triad. |
| 9 | 0 4 7 10 14 | C E G Bb D | Extend the dominant seventh by a ninth. |
| m9 | 0 3 7 10 14 | C Eb G Bb D | A ninth above minor seventh leaves a melodic top note. |
| maj9 | 0 4 7 11 14 | C E G B D | Add a ninth above the major seventh. |
| 11 | 0 4 7 10 14 17 | C E G Bb D F | Full dominant stack. Separate the third and eleventh in the voicing. |
| m11 | 0 3 7 10 14 17 | C Eb G Bb D F | The fourth above a minor ninth supports a suspended melody. |
| 13 | 0 4 7 10 14 17 21 | C E G Bb D F A | Full dominant stack through the sixth in the next octave. Reserve seven channels. |
| 7b9 | 0 4 7 10 13 | C E G Bb Db | Lower the ninth for a half-step resolution to C. |
| 7#9 | 0 4 7 10 15 | C E G Bb D# | The raised ninth adds a minor-third color above a major third. |
| triad | degrees 1 3 5 | C E G | Stack alternate scale members. D in C major produces D F A. |
| seventh | degrees 1 3 5 7 | C E G B | Add one more alternate member. G in C major produces G B D F. |

### Voicing and playing

Use `"notes":[[0,["C4","E4","G4"],2]]` for a written voicing. For independent bends or different pressure curves, give each finger its own event at the same time. Use `"chords":{"type":"triad"}` on the track for one input root per event, or set `chord` on individual notes. A per-note object overrides the corresponding track defaults.

~~~json
{
  "model":"rise-2","tone":"velvet","bpm":86,"semitoneLegato":false,
  "notes":[
    {"at":0,"note":"D4","chord":"m7","dur":1.85},
    {"at":2,"note":"G3","chord":{"type":"7","inversion":1},"dur":1.8},
    {"at":4,"note":"C4","chord":{"type":"maj9","bass":true},"dur":3.5}
  ]
}
~~~

- `inversion` lifts the lowest note by an octave for each step. 0 means root position. A C-major first inversion gives E4 G4 C5. The largest allowed value is one less than the number of chord tones.
- `adaptive:true` chooses a voicing close to the preceding chord by lowering upper voices. Use it separately from fixed inversion. Keep events in chronological order. `bass:true` adds the root one octave lower after voicing.
- `"scale":{"root":"C4","mode":"major"}` snaps input pitches to the nearest scale member, with ties going down. Fixed formulas keep their intervals after snapping. With no explicit scale, triad and seventh use C major and require a scale root note from that collection.
- Supported scales are major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic-minor, pentatonic (major), minor-pentatonic, blues and chromatic. Scale chords count alternate members of the selected collection, even on five-note scales.
- Check the lowest bass and highest extension on the physical surface before octave shifting. Set `semitoneLegato:false` for adjacent fingers on a 5D surface. GRAND always joins neighboring keys. Move one note to another octave or use a written spread voicing. Glide Lock is monophonic. Release it for chords or arpeggiate them.
- A named chord shares its root event's curves. Keep enough MPE members for every overlapping voice, including other arpeggio layers. For longer stacks on a narrow BLOCK, omit a fifth with a written note list, spread across modules, or change register on another track.

## Playing the Seaboard

### Keyboard and clock

Choose a surface with `model`. The default is rise-2. The editor places C4 at MIDI 60. Run `--models` for the leftmost key and count. Use `left` to place a different physical window. For BLOCK or BLOCK M, `units` combines one to four modules. The original BLOCK uses the same editor convention. Module seams and physical pairing are outside the model.

Write notes and the entire Glide path inside the physical surface first. Then use `octave` from −4 to 4 or a step sequence such as [[0,0],[8,1]], and `transpose` in semitones. The shifted result must fit MIDI 0–127. This shared editor range can differ from the octave buttons on a particular revision.

A score contains `notes` or 1–128 `tracks`. Tracks inherit root settings and replace entire fields when overriding them. One beat is a quarter note. The default tempo is 84 BPM. A single-instrument score accepts `tempoMap` as increasing [beat,BPM] pairs starting at zero, 10–400 BPM. An ensemble uses a fixed BPM.

Use [start,pitch,duration,optional strike] or an object with `at`, `note` and `dur`. A pitch accepts MIDI numbers, note names with a sharp or flat and octave, or a list of simultaneous pitches. Global control points are [beat,value]. A finger curve uses [fraction of note duration,value] from 0 to 1. Write points in increasing order. Values interpolate linearly and hold outside the first and last point.

### Five dimensions

| Field | Physical action and value | Local sound | MIDI |
|---|---|---|---|
| strike | Speed of the initial touch, 0–1 | Changes onset, sample layer and initial level | Note On velocity |
| press | Weight after contact, scalar or curve 0–1 | Sustains, swells and changes brightness | Channel pressure or poly pressure |
| glide | Sideways movement, signed semitone offset or curve | Bends pitch continuously | 14-bit pitch bend |
| slide | Vertical position, scalar or curve 0–1 | Changes harmonic balance or voice blend | CC74 or slideCC |
| lift | Release speed, 0–1 | Higher values shorten the tail and excite glass resonance | Note Off velocity |

Use `"vibrato":[22,5.4,0.32]` for 22 cents at 5.4 Hz beginning 32% into the note. Use `"ribbon":["upper","G4"]` or `lower` instead of glide. With Glide enabled, the ribbon bends continuously. With Glide at zero at onset, upper rearticulates chromatic notes and lower plays natural notes.

`sensitivity` accepts strike, glide, slide, press and lift from 0 to 1 or global curves. GRAND accepts only glide sensitivity. Lower values compress attack and release dynamics, reduce the motion needed for Press and Slide, and pull bends toward semitones. `slideMode` absolute starts at the written position. Relative starts at the center and measures displacement from the first value. Multi defaults to relative, the others to absolute.

At full Glide, overlapping adjacent keys can become one pressure-weighted note. Set `semitoneLegato` false for independent minor seconds on 5D surfaces. GRAND always joins adjacent contacts. Spread those notes across octaves or use separate performances. BLOCK `glideLock` joins overlapping notes monophonically with up to 85 ms of portamento. Release the lock before playing a simultaneous chord.

### Physical controls

- RISE uses `controls` keys x, y, fader1, fader2, fader3 and pedal. The local defaults are CC113, 114, 107, 109, 111 and 64. XY adjusts pan and brightness. In `faderMode` midi the three sliders control local brightness, detune spread and gain and emit CC. In expression they adjust Glide, Slide and Press sensitivity. Use separate tracks for mode changes.
- GRAND Studio takes pedal and pedal2. Stage and Limited First Edition add pedal3. CC64 sustains, CC66 captures held keys when pressed, and CC67 softens the sound. End sustain and sostenuto below 0.5. List reversed pedals in `inverted`. Change assignments with `ccMap`. Map a continuous pedal to CC11 for expression.
- Use `programs` with [beat,bank 0–16383,program 0–127] for external bank and program selection, including the M side button. Use `"sounds":[[0,"silk"],[8,"glass"]]` for local changes on subsequent attacks. An explicit sample bank remains active. See [SoundDial](skills/seaboard-composer/references/gear.md#grand-sounddial).
- Every track accepts external CC, including cc64 on BLOCK. CC7 and CC11 affect local volume. For example, `"controls":{"cc11":[[0,0.25],[2,0.91],[4,0.43]]}`. Avoid duplicate assignments.

### MIDI routing

| mode | Routing |
|---|---|
| mpe | Global manager 1 or 16, with 1–15 contiguous members. RPN 6 configures the zone, RPN 0 sets pitch range. Keep one channel per finger. |
| multi | No MPE zone. Set channels to [first,last] from 1–16. Common controls are repeated across channels. |
| single | One global channel. Simultaneous notes share continuous controls. |
| piano | One channel with attack and release velocities and no continuous finger modulation. |

Set `bend` to 2 or multiples of 12 through 96. Default ±48 semitones per finger. Set the receiving instrument to the same value. The MPE manager range is ±2. Choose `pressure` channel or, outside MPE, poly. Set `glideTracking`, `slideTracking` and `pressTracking` to last, high, low or off. Slide inherits Glide priority by default. Poly pressure addresses individual keys. Channel overflow fails by default. With `"overflow":"share"`, overlapping notes share channels and follow tracking priority. Duplicate active pitches on one channel are invalid. MIDI uses 960 ticks per beat and gesture sampling is about 100 Hz.

~~~sh
python compose.py --ports
python compose.py --record "Input name" --seconds 30 --out output/performance
python compose.py --import-mpe output/performance.mid --model rise-49 --tone silk --out output/strings --mp3
python compose.py --play output/strings.mid --device "Output name"
~~~

Connect the device through the operating system. Only play to physical ports at the user's request. Keep the original capture. Import one MIDI port at a time with one active note per channel. Import reconstructs note velocities, bend, CC74, channel pressure, tempo, banks, programs and common controls. Channels can be reassigned. Physical octave positions, arbitrary CCs, effects, configuration and SysEx may be lost.

### Voices and mix

Use `--tones` for the full list. The default response is `expressive`. Select `"response":"classic"` on the score or a track to reproduce the 1.2 behavior of the original 19 voices. This changes audio only. Full sample playback, custom profiles and drums preserve their own responses. The [gesture map](skills/seaboard-composer/references/demos.md) explains the local design.

| Voice | Playing technique |
|---|---|
| silk | Raise Slide through 0.48–0.96 to move from strings to brass. Pitch also sets a small stereo spread. |
| cello, violin | Bow with slow pressure changes and add delayed vibrato. |
| flute, reed, brass | Shape a breath with pressure and leave gaps between phrases. Reed models clarinet, brass models trumpet. |
| choir | Move Slide slowly to change the vowel-like resonances. |
| tide | Slide above 0.52 introduces two pulses per quarter note. |
| velvet, felt | Use Strike for electric piano tine or a softer felt piano attack. |
| glass, kalimba | Fast Lift adds glass resonance. Short taps suit kalimba. |
| pluck, archtop, jbass | Use Strike for picked attacks, then a small bend or a measured guitar or bass bank. |
| ember, sub | Open the lead spectrum with pressure. Keep the sub in a separate low register. |
| theremin | Link notes with a long Glide. Use Theremin Composer for its full continuous-phrase model. |
| tenor | Shape saxophone breath, then introduce vibrato. |
| accordion | Pressure drives the bellows. At zero pressure the expressive reeds fall silent. |

`adsr` is [attack seconds,decay seconds,sustain 0–1,release seconds]. `pan` ranges from −1 to 1, `gain` is linear. `a4` and `cents` affect local audio. Root settings include `room` for reverb return, `tail` in seconds, `delay` in seconds for alternating echoes, `normalize` for peak scaling and `level` for output amplitude. For dynamic comparisons disable normalization and reduce level until unclipped. The browser key surface is a simplified audition. Render exported JSON with Python for full response.

### Scope and official sources

Read the [Seaboard M](https://roli.com/eu/product/seaboard-m), [Seaboard 2](https://roli.com/us/manuals/seaboard-2), [GRAND specifications](https://support.roli.com/en/support/solutions/articles/36000027928-measurements-of-the-seaboard-grand), [Dashboard](https://roli.com/us/manuals/dashboard), [adjacent semitones](https://support.roli.com/en/support/solutions/articles/36000027663-i-can-t-play-adjacent-semitones-minor-seconds-), [ribbons](https://support.roli.com/en/support/solutions/articles/36000098219-types-of-glissando-possible-with-seaboards), [Glide Lock](https://support.roli.com/en/support/solutions/articles/36000061193-blocks-only-play-one-note-at-a-time) and [XY mapping](https://support.roli.com/en/support/solutions/articles/36000019137-expert-sleepers-using-the-seaboard-rise-grand-with-the-expert-sleepers-fh-1) guides. Curves, modulation and prioritization are independent implementations. No physical sensor, firmware or tactile bench tests have been performed.

## Equipment and accessories

Search [the offline inventory](skills/seaboard-composer/assets/catalog.json) with `--catalog`, optionally filtered by `--model`. The 131 entries cover 22 playable layouts, controllers, pedals, accessories, connections, features, software and 40 sound pack listings. Profile selects a playable layout. Gestures identifies controls with local mappings. Physical and External entries describe hardware and separate products. Some associations require an adapter or DAW. Each entry has a source URL. Availability and regional bundles can change.

~~~sh
python compose.py --catalog "pedal" --model grand-studio
python compose.py --catalog "Sound Pack"
python compose.py --rig "Seaboard M x2 + Airwave" --out output/pair --mp3
python compose.py --score skills/seaboard-composer/assets/airwave.json --out output/air --mp3 --stems
~~~

Choose a configuration ID or name in `model`. For compatibility checks add `"gear":["touch-block","loop-block","snapcase-38"]` to an original BLOCK track. Declaring gear records the setup. The score fields below activate it. Production tools such as chords and arpeggios can also run without the accessory.

### Additional layouts

| ID | Layout |
|---|---|
| block-studio | BLOCK Studio Edition |
| rise-2-blue, rise-2-black | Platinum Blue and Ebony Black |
| seaboard-m-refurbished, seaboard-2-refurbished | Refurbished editions |
| seaboard-m-x2-bundle | Two M modules, 48 keys |
| seaboard-m-airwave-bundle, seaboard-m-x2-airwave-bundle | One or two M modules and Airwave |
| seaboard-2-airwave-bundle | Seaboard 2 and Airwave |
| seaboard-m-x3, seaboard-m-x4 | Three or four M modules, 72 or 96 keys |
| songmaker, songmaker-studio, songmaker-garageband | Original, Studio and GarageBand Songmaker kits |

### Airwave

Write `air` with constant values 0–1 or global [beat,value] points. For example, `"air":{"raiseR":[[0,0],[2,0.78],[4,0]],"tiltL":0.15}`. Open the Airwave panel before recording in the browser. Its sliders write the right hand and combined Grasp. Render in Python for full modulation. Camera capture requires compatible hardware and separate software.

| Gesture | Fields | MIDI CC | Local response |
|---|---|---|---|
| Grasp | grasp or graspL and graspR | 21 | Reduces volume to silence at 1 |
| Slide | slideL and slideR | 22, 23 | Brighter spectrum |
| Glide | glideL and glideR | 24, 25 | Stereo movement |
| Raise | raiseL and raiseR | 26, 27 | Volume swell |
| Tilt | tiltL and tiltR | 28, 29 | Pitch vibrato |
| Flex | flexL and flexR | 30, 31 | Amplitude tremolo |

L and R identify the hands. Grasp sums them and caps at 1. Glide uses the difference. The other local controls take the larger value. The MIDI retains separate controls except for combined Grasp. Reserve CC21–31 for Airwave. Use `airPedal` for sustain. A front magnetic adapter links compatible M units, while RISE and the original BLOCK use the host. Consult the [Airwave manual](https://roli.com/us/manuals/airwave).

### BLOCKS and Studio

- **Touch Block** accepts the five sensitivity axes plus mode, glideLock and semitoneLegato. Try `"touch":{"press":0.8,"glide":0.9,"glideLock":false}`.
- **Loop Block** repeats note events and their internal curves with `"loop":{"beats":4,"count":3}`. All attacks must fit in the first loop. Use `"quantize":0.25` to round attacks. Pedal, Airwave and macro curves stay on the global timeline. Use --record for live MIDI.
- **Live Block** maps scales, Smart Chords, arpeggiation and voice changes to scale, chords, arp and sounds. The [dictionary](skills/seaboard-composer/references/chords.md) covers each chord and voicing option.
- **Arpeggiator** supports up to three layers. Set step and offset in beats, gate as a fraction of the step, gain as a strike multiplier and octave from −4 to 4. Choose up, down, bounce or asPlayed. Finger curves follow their original position in the gesture. Example `"arp":[{"step":0.5,"gate":0.75,"order":"bounce"},{"step":1,"order":"down","offset":0.25,"gain":0.6}]`.
- **Lightpad** maps a 4 by 4 grid. Set `"lightpad":{"mode":"notes","root":"C3","stride":4}`. Use `{"at":0,"pad":[1,2],"dur":0.5}` for row 1, column 2, both zero-based. A dedicated `"lightpad":{"mode":"drums"}` track uses rows 36/38/42/46, 41/45/48/50, 39/37/49/51 and 54/56/60/64. Use pad events alone, without scales, chords, arpeggios or banks. Drum sounds are local synthesis.

### GRAND SoundDial

Use `"soundDial":[[0,"A01"],[8,"B04"]],"slots":{"A01":"sub","B04":"cello"}`. Slots A01 to D12 follow a historic four-bank convention. MIDI banks and programs count from zero. Choose `programs` for a custom map. Local voices require explicit assignments. See the [GRAND manual, page 25](https://www.allfordj.ru/upload/iblock/46d/rukovodstvo_polzovatelya_roli_grand_stage.pdf#page=25).

### External equipment

Check [instruments](https://roli.com/us/product/collection/create/instruments), [bundles](https://roli.com/us/product/collection/create/bundles), [accessories](https://roli.com/us/product/collection/create/accessories), [software](https://roli.com/us/product/collection/create/software), [Studio](https://roli.com/us/product/roli-studio) and [sound packs](https://roli.com/us/product/collection/create/sounds). Listings describe compatibility only. Camera drivers, firmware, LED programs, mechanical key guides, DAW transport, physical connectors, official effects and licensed factory sounds remain external. The inventory cannot guarantee every retired SKU or regional offer.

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

[Score and controls](skills/seaboard-composer/references/score.md) · [Skill instructions](skills/seaboard-composer/SKILL.md) · [Tests](skills/seaboard-composer/scripts/verify.py) · [Integration test](skills/seaboard-composer/scripts/check_band.py) · [Omnichord Composer](https://github.com/Pedbip/omnichord-composer)
