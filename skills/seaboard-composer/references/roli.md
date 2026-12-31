# Independent instruments and external references

The [Seaboard 2](https://roli.com/us/manuals/seaboard-2) controls a sound source. Some GRAND versions also have onboard synthesis. Check the actual sound source before comparing audio. [ROLI identifies](https://support.roli.com/en/support/solutions/articles/36000028424-guitar-and-saxophone-sounds-in-demo-videos) SWAM sax, Kontakt Jazz Guitar and Scarbee Pop Bass through Guitar Rig in particular demonstrations. Our CC0 instruments come from separate recording projects.

| Voice | Source | Pitches | Layers | Recordings | Initial error | Adjusted error |
|---|---|---:|---:|---:|---:|---:|
| tenor | [Tenor Saxophone. VCSL](https://github.com/sgossner/VCSL) | 23 | 2 | 46 | 0.5019 | 0.4479 |
| archtop | [Karoryfer Shinyguitar](https://github.com/sfzinstruments/karoryfer.shinyguitar) | 17 | 3 | 51 | 0.4471 | 0.3675 |
| jbass | [Karoryfer Growlybass](https://github.com/sfzinstruments/karoryfer.growlybass) | 14 | 4 | 56 | 0.5523 | 0.2860 |

The [manifest](../assets/banks/open-sources.json) identifies the revision, file and source for each recording. The tenor uses non-vibrato takes, with crossfaded loops up to 3.3 seconds. The strings use direct electric signals with natural decays up to 5.5 seconds. With C4 = 60, the guitar follows its file labels. Measurement shifted sax labels up 12 semitones and bass down 12. Error uses [the internal spectral procedure](calibration.md).

~~~sh
python compose.py --audition tenor --bank tenor --out output/sax --mp3
python compose.py --audition archtop --bank archtop --out output/guitar --mp3
python compose.py --audition jbass --bank jbass --out output/bass --mp3
python compose.py --score skills/seaboard-composer/assets/trio.json --out output/trio --mp3 --stems
~~~

## Compare an authorized performance

[OneSound](https://roli.com/blog/equator2-onesound-series-sculpt-your-sound-in-minutes) and [ROLI's arrangement guide](https://roli.com/blog/building-an-ambient-track-in-equator2) describe external presets. No Equator2 recordings are distributed here. Check the [ROLI terms](https://roli.com/us/legal/terms-of-service) for the instrument you use. Reserve bank extraction for your own or explicitly authorized material.

Render the same performance through your licensed instrument and the local synth. For the [trio](../assets/trio.json) use 88 BPM, one numbered MIDI per instrument, MPE global channel 1, members 2–16, member bend ±48 and global bend ±2. See the [Equator2 manual, page 31](https://assets.roli.com/equator2/support/manual/Equator2_User_Manual.pdf#page=31). Record the version, preset and macro values. Preserve leading silence in the reference WAV or FLAC.

~~~sh
python compose.py --compare reference.wav output/trio.wav --out output/trio
~~~

Compare 1–600 seconds of the same music, preferably one instrument at a time. The first file is the reference. The JSON report aligns envelopes in 10 ms steps within ±1 second. A positive delay means local audio starts later. A positive level adjustment means raise local gain. Band differences are local minus reference in dB. Effects and mixing influence the result. The command creates no bank or audio extracts.
