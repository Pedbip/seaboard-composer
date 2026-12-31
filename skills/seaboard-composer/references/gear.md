# Catalog, accessories and performance tools

Search [the offline inventory](../assets/catalog.json) with `--catalog`, optionally filtered by `--model`. The 131 entries cover 22 playable layouts, controllers, pedals, accessories, connections, features, software and 40 sound pack listings. Profile selects a playable layout. Gestures identifies controls with local mappings. Physical and External entries describe hardware and separate products. Some associations require an adapter or DAW. Each entry has a source URL. Availability and regional bundles can change.

~~~sh
python compose.py --catalog "pedal" --model grand-studio
python compose.py --catalog "Sound Pack"
python compose.py --rig "Seaboard M x2 + Airwave" --out output/pair --mp3
python compose.py --score skills/seaboard-composer/assets/airwave.json --out output/air --mp3 --stems
~~~

Choose a configuration ID or name in `model`. For compatibility checks add `"gear":["touch-block","loop-block","snapcase-38"]` to an original BLOCK track. Declaring gear records the setup. The score fields below activate it. Production tools such as chords and arpeggios can also run without the accessory.

## Additional layouts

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

## Airwave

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

## BLOCKS and Studio

- **Touch Block** accepts the five sensitivity axes plus mode, glideLock and semitoneLegato. Try `"touch":{"press":0.8,"glide":0.9,"glideLock":false}`.
- **Loop Block** repeats note events and their internal curves with `"loop":{"beats":4,"count":3}`. All attacks must fit in the first loop. Use `"quantize":0.25` to round attacks. Pedal, Airwave and macro curves stay on the global timeline. Use --record for live MIDI.
- **Live Block** maps scales, Smart Chords, arpeggiation and voice changes to scale, chords, arp and sounds. The [dictionary](chords.md) covers each chord and voicing option.
- **Arpeggiator** supports up to three layers. Set step and offset in beats, gate as a fraction of the step, gain as a strike multiplier and octave from −4 to 4. Choose up, down, bounce or asPlayed. Finger curves follow their original position in the gesture. Example `"arp":[{"step":0.5,"gate":0.75,"order":"bounce"},{"step":1,"order":"down","offset":0.25,"gain":0.6}]`.
- **Lightpad** maps a 4 by 4 grid. Set `"lightpad":{"mode":"notes","root":"C3","stride":4}`. Use `{"at":0,"pad":[1,2],"dur":0.5}` for row 1, column 2, both zero-based. A dedicated `"lightpad":{"mode":"drums"}` track uses rows 36/38/42/46, 41/45/48/50, 39/37/49/51 and 54/56/60/64. Use pad events alone, without scales, chords, arpeggios or banks. Drum sounds are local synthesis.

## GRAND SoundDial

Use `"soundDial":[[0,"A01"],[8,"B04"]],"slots":{"A01":"sub","B04":"cello"}`. Slots A01 to D12 follow a historic four-bank convention. MIDI banks and programs count from zero. Choose `programs` for a custom map. Local voices require explicit assignments. See the [GRAND manual, page 25](https://www.allfordj.ru/upload/iblock/46d/rukovodstvo_polzovatelya_roli_grand_stage.pdf#page=25).

## External equipment

Check [instruments](https://roli.com/us/product/collection/create/instruments), [bundles](https://roli.com/us/product/collection/create/bundles), [accessories](https://roli.com/us/product/collection/create/accessories), [software](https://roli.com/us/product/collection/create/software), [Studio](https://roli.com/us/product/roli-studio) and [sound packs](https://roli.com/us/product/collection/create/sounds). Listings describe compatibility only. Camera drivers, firmware, LED programs, mechanical key guides, DAW transport, physical connectors, official effects and licensed factory sounds remain external. The inventory cannot guarantee every retired SKU or regional offer.
