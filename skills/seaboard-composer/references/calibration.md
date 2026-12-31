# Sound banks and calibration

The [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) contributes 129 sustained CC0 notes. Credit Versilian Studios, Sam Gossner, Simon Dalzell / Ivy Audio and Elan Hickler. See the [source revision](https://github.com/sgossner/VSCO-2-CE/tree/52ceb8232052f43e60090dbdccc6eff7d0252ac2) and [file manifest](../assets/banks/sources.json). Another [153 notes](roli.md) bring the total to 282.

The VSCO extracts use mono 16-bit FLAC, up to 3.25 seconds, with level adjustment, release fades and loop points. Original violin labels place middle C at C4, the other four at C3. Spectral checks informed the octave mapping. The sampler follows Glide, crossfades loops, selects layers by Strike and alternates available takes.

| Voice | Source | Files | Pitches | Median attack | Initial error | Adjusted error |
|---|---|---:|---:|---:|---:|---:|
| cello | cello section | 27 | 13 | 270 ms | 0.4202 | 0.4194 |
| violin | solo violin | 30 | 15 | 225 ms | 0.5123 | 0.4647 |
| flute | flute without vibrato | 19 | 10 | 70 ms | 0.2414 | 0.1834 |
| reed | clarinet | 33 | 11 | 100 ms | 0.6126 | 0.3724 |
| brass | trumpet | 20 | 10 | 50 ms | 0.4497 | 0.2493 |

The [profiles](../assets/profiles/) estimate attack with a 10 ms RMS window. Five spectral windows of up to 320 ms estimate fundamental and 16 partials. Interpolation uses pitch and velocity. In [internal validation](validation.json), each test pitch and its layers were held out together. Error is mean Euclidean distance between normalized partial amplitudes. Lower is better. The cello change was small. These results describe the local spectrum, with no independent perceptual test or hardware measurement.

## Playback

~~~sh
python compose.py --audition reed --out output/synthetic --mp3
python compose.py --audition reed --bank reed --out output/recorded --mp3
~~~

The eight measured voices automatically use profiles when synthesized. Set `"profile":null` to bypass them. For a blend use `"tone":"flute","bank":"flute","sampleMix":0.65`. A profile can also be a JSON path. Use a separate track for each bank.

## Measure an authorized instrument

Use only material authorized for creating banks. For a licensed external preset such as Equator2, prefer [performance comparison](roli.md) without extracting notes.

1. Run `python compose.py --probe --out output/probe` or use previews/calibracao.mid in the checkout.
2. Load one MPE instrument. Use a dry, sustained tone without arpeggiator, delay, reverb or compression. The grid plays four pitches, two strikes, two pressure values and two vertical positions, giving 32 notes of two seconds spaced three seconds apart.
3. Export a 96-second WAV at 60 BPM from zero. Preserve initial silence and avoid clipping.
4. Create the bank and audition its four Press by Slide values per layer.

~~~sh
python compose.py --learn-probe authorized.wav --out output/bank
python compose.py --audition silk --bank output/bank.json --out output/audition --mp3
~~~

Lift is fixed and Glide is neutral during measurement. Subsequent playback applies local pitch and release. The reader has been tested with synthetic signals. Sensor calibration would require known physical pressure and velocity measurements.

## Isolated notes

Name WAV, FLAC or AIFF files by pitch, such as C4.wav and A4_loud.wav. Scan isolated notes only. Set low and high layer limits from 0 to 1, optional loop times in seconds and gain. Nonlooped samples stop at their end.

~~~sh
python compose.py --make-bank my-notes --out output/local
python compose.py --calibrate output/local.json --out output/profile
python compose.py --audition flute --profile output/profile.json --out output/adjusted --mp3
~~~

Custom profiles average spectra by pitch. Use banks for layer-specific playback. Bank and profile paths resolve relative to the native Seaboard score. Sample paths resolve relative to the bank manifest. Scanned local manifests can contain absolute paths. Keep them private.
