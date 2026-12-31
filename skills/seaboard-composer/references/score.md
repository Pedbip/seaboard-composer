# Seaboard performance manual

[Chord dictionary](chords.md) · [Controllers and bundles](gear.md) · [Ensemble arrangements](ensemble.md) · [Sound and calibration](calibration.md)

## Keyboard and clock

Choose a surface with `model`. The default is rise-2. The editor places C4 at MIDI 60. Run `--models` for the leftmost key and count. Use `left` to place a different physical window. For BLOCK or BLOCK M, `units` combines one to four modules. The original BLOCK uses the same editor convention. Module seams and physical pairing are outside the model.

Write notes and the entire Glide path inside the physical surface first. Then use `octave` from −4 to 4 or a step sequence such as [[0,0],[8,1]], and `transpose` in semitones. The shifted result must fit MIDI 0–127. This shared editor range can differ from the octave buttons on a particular revision.

A score contains `notes` or 1–128 `tracks`. Tracks inherit root settings and replace entire fields when overriding them. One beat is a quarter note. The default tempo is 84 BPM. A single-instrument score accepts `tempoMap` as increasing [beat,BPM] pairs starting at zero, 10–400 BPM. An ensemble uses a fixed BPM.

Use [start,pitch,duration,optional strike] or an object with `at`, `note` and `dur`. A pitch accepts MIDI numbers, note names with a sharp or flat and octave, or a list of simultaneous pitches. Global control points are [beat,value]. A finger curve uses [fraction of note duration,value] from 0 to 1. Write points in increasing order. Values interpolate linearly and hold outside the first and last point.

## Five dimensions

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

## Physical controls

- RISE uses `controls` keys x, y, fader1, fader2, fader3 and pedal. The local defaults are CC113, 114, 107, 109, 111 and 64. XY adjusts pan and brightness. In `faderMode` midi the three sliders control local brightness, detune spread and gain and emit CC. In expression they adjust Glide, Slide and Press sensitivity. Use separate tracks for mode changes.
- GRAND Studio takes pedal and pedal2. Stage and Limited First Edition add pedal3. CC64 sustains, CC66 captures held keys when pressed, and CC67 softens the sound. End sustain and sostenuto below 0.5. List reversed pedals in `inverted`. Change assignments with `ccMap`. Map a continuous pedal to CC11 for expression.
- Use `programs` with [beat,bank 0–16383,program 0–127] for external bank and program selection, including the M side button. Use `"sounds":[[0,"silk"],[8,"glass"]]` for local changes on subsequent attacks. An explicit sample bank remains active. See [SoundDial](gear.md#grand-sounddial).
- Every track accepts external CC, including cc64 on BLOCK. CC7 and CC11 affect local volume. For example, `"controls":{"cc11":[[0,0.25],[2,0.91],[4,0.43]]}`. Avoid duplicate assignments.

## MIDI routing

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

## Voices and mix

Use `--tones` for the full list. The default response is `expressive`. Select `"response":"classic"` on the score or a track to reproduce the 1.2 behavior of the original 19 voices. This changes audio only. Full sample playback, custom profiles and drums preserve their own responses. The [gesture map](demos.md) explains the local design.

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

## Scope and official sources

Read the [Seaboard M](https://roli.com/eu/product/seaboard-m), [Seaboard 2](https://roli.com/us/manuals/seaboard-2), [GRAND specifications](https://support.roli.com/en/support/solutions/articles/36000027928-measurements-of-the-seaboard-grand), [Dashboard](https://roli.com/us/manuals/dashboard), [adjacent semitones](https://support.roli.com/en/support/solutions/articles/36000027663-i-can-t-play-adjacent-semitones-minor-seconds-), [ribbons](https://support.roli.com/en/support/solutions/articles/36000098219-types-of-glissando-possible-with-seaboards), [Glide Lock](https://support.roli.com/en/support/solutions/articles/36000061193-blocks-only-play-one-note-at-a-time) and [XY mapping](https://support.roli.com/en/support/solutions/articles/36000019137-expert-sleepers-using-the-seaboard-rise-grand-with-the-expert-sleepers-fh-1) guides. Curves, modulation and prioritization are independent implementations. No physical sensor, firmware or tactile bench tests have been performed.
