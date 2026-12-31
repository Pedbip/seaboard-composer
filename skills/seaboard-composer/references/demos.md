# Expressive response and evidence

[Six gestures](../assets/gestos.json) is an original 23-note performance. Chapter descriptions and preset credits from ROLI's YouTube demonstrations informed the mappings. The demonstration audio was neither heard nor analyzed during this calibration. All curves, rates, thresholds and synthesis are independent choices.

| Local time | Voice | Published reference | Gesture |
|---|---|---|---|
| 0:00 | pluck | [BLOCK M](https://www.youtube.com/watch?v=jktUwzxoXaI) · Big Steel String Guitar | Compare two strikes on one pitch. Extra pick brightness decays with a 65 ms time constant. |
| 0:04 | tide | [BLOCK M](https://www.youtube.com/watch?v=jktUwzxoXaI&t=29s) · Analog Chase Pulsation | Slide introduces tempo-synced pulses. |
| 0:08 | silk | [RISE 2](https://www.youtube.com/watch?v=mPeWdxrCsLg&t=300s) · Strings – Slide to Brass | Swell with Press while Slide changes the layer blend. |
| 0:12 | ember | [Density Polyscar](https://www.youtube.com/watch?v=jktUwzxoXaI&t=44s) and [Juno Synth Pop](https://www.youtube.com/watch?v=jktUwzxoXaI&t=70s) | Press changes harmonic balance while Glide preserves continuous pitch. |
| 0:16 | glass | [Ice Keys](https://www.youtube.com/watch?v=jktUwzxoXaI&t=90s) | The faster release rings briefly. Sustain delays the ring until damping. |
| 0:20 | velvet | [Smoky Rhodes](https://www.youtube.com/watch?v=s0cC3MocTek&t=908s) | Strong attacks add a metallic tine transient. |

The [accordion credit](https://www.youtube.com/watch?v=ac51qKyCYk8&t=252s) and [performance description](https://roli.com/blog/see-the-new-all-black-seaboard-rise-2-keyboard-in-action) suggested a bellows gesture. Try a sustained note with pressure rising from 0.12 to 0.9 and returning. Other design references include [filter and pulse control](https://roli.com/blog/best-house-presets-in-equator2) and [orchestral seating by pitch](https://roli.com/blog/how-we-made-the-stunning-sounds-of-orchestral-ensembles).

## Local validation

The classic and expressive previews run 26.03 seconds at −18 LUFS with identical MIDI. The classic WAV matched version 1.2 byte for byte in the original A/B test. The table shows the fraction of energy above 1100 Hz for dry A4 at 44.1 kHz. A Hann window starts at the specified time from onset. The note lasts one second with Strike 0.8, Press 0.6, Slide 0.5 and Lift 0.9 unless overridden.

| Voice and input | Window | Classic | Expressive |
|---|---|---:|---:|
| pluck · Strike 1 | 0–45 ms | 14.58% | 22.16% |
| silk · Slide 1 | 300–800 ms | 21.15% | 32.28% |
| ember · Press 1 | 300–800 ms | 10.22% | 23.29% |
| glass · Lift 1 | 1010–1080 ms | 0.39% | 17.40% |
| velvet · Strike 1 | 0–90 ms | 1.51% | 6.44% |

These measurements show the local effect of a gesture. They do not measure resemblance to Equator2. See [external comparison](roli.md).
