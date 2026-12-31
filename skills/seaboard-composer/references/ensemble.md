# Compose with nine libraries

Use [Lantern Harbor](../assets/harbor.json) as a working arrangement. Its ten parts use all nine native renderers, including separate Stylophone lead and cross synth tracks. Replace the material for a new cue. Choose only the players needed. A duet works without the other seven libraries.

## Plan the arrangement

1. Choose a fixed BPM and a bar count. Agree on meter and concert pitch. Use 4/4 and A4 = 440 Hz across the nine unless the selected scores support the same alternative. Use one part per independently mixed source. For a tempo change render constant-tempo sections separately and align them in a DAW.
2. Assign bass and pulse first, then chord support, then one lead at a time. Alternate held Seaboard notes with short stylus answers. Keep percussion transients clear of speech. Leave release time.
3. Run `--companions`. Read each selected folder's SKILL.md, references/score.md and relevant model guides. Preserve that engine's playable ranges, panel rules, score keys, presets and samples. For Stylophone read references/controls.md. For a new instrument version check its supplied example before changing controls.
4. Write a conductor JSON with `bpm`, optional `meter` in quarter notes, optional `harmony` and a `parts` list. Keep the original conductor. Its followers recalculate when harmony changes. The expanded export freezes the generated events.
5. Render and check timing, clipping, stem alignment, note count and instrument roles. Deliver the conductor, mix, MIDI, routing and requested stems. A port-aware DAW can play mix.mid. Otherwise use the individual files with their part offsets.

## Instruments and native events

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

## Stylophone synth for any source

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

## Omnichord-style guest map

Keep an ordinary Seaboard score at the root and add an ensemble object with one key per guest. Use `composer` for the engine ID, `gainDb` for the trim and `score` for its native music. Put Stylophone voices in `stylophone.tracks`. A track with `followPart` becomes a separate synth stem. Point it to `seaboard` or a guest ID. Omit bars for that follower. A fixed `triggerNote` turns a drum rhythm into a pitched line. Set `triggerGate` in beats, default 0.25. Coincident pitches collapse into one attack. Gates shorten before repeated notes. Keep written stylus bars on a separate track.

See [Stone Steps](../assets/crossing.json) for a Seaboard keyboard with hand percussion triggering cross and the keyboard triggering pluck. This is a Seaboard-led arrangement. Omnichord harp bars belong inside a guest score. Use the corresponding native CLI when another instrument leads the session.

~~~sh
python compose.py --score skills/seaboard-composer/assets/crossing.json --out output/stone-steps --mp3 --stems
python compose.py --companions --composer-dir stylophone=../stylophone-composer
~~~

Both --score and --ensemble accept an arrangement. The parts format accepts composer, gainDb and followPart as aliases for engine, db and double. For generated Stylophone parts use `"synth":{"voice":"pad","attack":0.3}` to choose a different sound. The seven synth choices are cross for bright modulated attacks, pad for a slow chord bed, sub for a low pulse, arp for cycling chord tones, pluck for short decays, saw for sustained edges and blip for sharp accents. Additional controls pass to Stylophone's native validator. Use one synth per part for independent timing and mix. Set part db to balance separately normalized voices. Do not nest a second ensemble inside a guest.

## Render and exchange

~~~sh
python compose.py --companions
python compose.py --ensemble skills/seaboard-composer/assets/harbor.json --export-parts --out output/scores
python compose.py --ensemble skills/seaboard-composer/assets/harbor.json --composer-dir ../instruments --out output/harbor --stems --mp3 --rate 48000
~~~

Standalone skill users replace python compose.py with their interpreter and scripts/seaboard.py. Use --composer-dir NAME=PATH to pin one explicit installation without fallback. The optional unnamed --composer-dir accepts a trusted skill folder, a repository or a directory of repositories. Repeat it for separate paths. Explicit locations take priority over sibling skills, personal skills and plugin caches. Use absolute paths for external sample resources. Scores cannot specify executable paths. Each companion runs in a separate process with the current Python interpreter, except Chiptune which uses Node on PATH. Install each selected engine's requirements. No automatic downloads occur. If an engine is missing, use --export-parts to save written and harmony-generated JSON for later. MIDI doubling requires a rendered source.

Use 1–64 parts. The optional lowercase id defaults to the engine ID. Repeat an engine with distinct IDs. Set score to an object or a JSON path relative to the conductor. Native scores inherit BPM. Explicit bpm and meter must agree. Set at as a nonnegative offset in beats, db from −90 to +18, pan from −1 to 1. Meter counts quarter notes and controls generated bars and the master signature. Set matching pattern lengths and meter in native scores. Global tuning, swing and arrangement edits remain explicit in the individual parts.

Use a new output directory. mix.wav is 24-bit stereo. --mp3 adds a listening copy. --stems gives aligned floating-point stems with a common gain, including each part's native effects. The mixer resamples as needed, retains the longest tail and caps mix and stem peaks at 0.78. expanded.json contains the native score objects. part-*.json, MIDI, tabs and CSV are on the original part timeline. mix.mid has 960 ticks per quarter and separate ports, with conductor offsets applied. routing.json identifies the ports. Audio gain and pan apply to the mix and stems. Preserve native MIDI when moving CC automation or interpreting percussion.

For development run scripts/check_band.py with the same --composer-dir arguments. It renders the nine libraries and tests each source against its synth double, then checks ports, 48 kHz stems and decoded MP3 peaks.
