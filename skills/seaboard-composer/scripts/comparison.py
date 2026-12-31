"""Compare two bounces of one performance. Only aggregate mix metrics leave memory."""

from math import gcd

import numpy as np
import soundfile as sf
from scipy import signal
from surface import check

RATE = 24000
HOP = 240
BANDS = [40, 80, 160, 320, 640, 1280, 2560, 5120, 10240]


def features(path):
    with sf.SoundFile(path) as file:
        check(
            1 <= file.frames / file.samplerate <= 600,
            "Use matched performances of 1 to 600 seconds",
        )
        x = file.read(always_2d=True, dtype="float32")
        sr = file.samplerate
    check(np.isfinite(x).all() and abs(x).max() > 0.0001, "Silent or damaged recording")
    div = gcd(RATE, sr)
    x = signal.resample_poly(x, RATE // div, sr // div, axis=0)
    env = np.sqrt(
        np.mean(
            np.square(x[: len(x) // HOP * HOP].reshape(-1, HOP * x.shape[1])), axis=1
        )
    )
    energy = np.zeros(len(BANDS) - 1)
    for i in range(x.shape[1]):
        f, power = signal.welch(x[:, i], RATE, nperseg=4096)
        energy += np.histogram(f, bins=BANDS, weights=power.astype(float))[0]
    check(energy.sum() > 1e-10, "No usable signal between 40 and 10240 Hz")
    return env, energy / energy.sum()


def compare(reference, local):
    ref, a = features(reference)
    test, b = features(local)
    check(
        abs(len(ref) - len(test)) <= max(400, min(len(ref), len(test)) * 0.15),
        "Use the same performance and start point",
    )
    lags = signal.correlation_lags(len(test), len(ref))
    corr = signal.correlate(test - test.mean(), ref - ref.mean())
    valid = abs(lags) <= min(100, min(len(test), len(ref)) // 3)
    delay = int(lags[valid][np.argmax(corr[valid])])
    test, ref = test[max(0, delay) :], ref[max(0, -delay) :]
    size = min(len(test), len(ref))
    test, ref = test[:size], ref[:size]

    def db(x):
        return 20 * np.log10(np.maximum(1.0e-10, x))

    def rms(x):
        return np.sqrt(np.mean(np.square(x)))

    gain = float(db(rms(ref)) - db(rms(test)))
    test = test * 10 ** (gain / 20)
    active = ref > 0.015 * ref.max()
    matched = signal.correlate(ref, test, mode="valid")[0] / (
        np.linalg.norm(ref) * np.linalg.norm(test) + 1.0e-14
    )
    return {
        "reference": reference.name,
        "local": local.name,
        "localDelayMs": delay * 10,
        "levelAdjustmentForLocalDb": round(gain, 2),
        "envelopeCosine": round(float(matched), 4),
        "medianEnvelopeDifferenceDb": round(
            float(np.median(abs(db(test[active]) - db(ref[active])))), 2
        ),
        "relativeEnergyLocalMinusReferenceDb": {
            f"{lo}-{hi}Hz": round(float(v), 2)
            for lo, hi, v in zip(
                BANDS[:-1], BANDS[1:], 10 * np.log10((b + 1e-8) / (a + 1e-8))
            )
        },
        "warning": "Check timeline and preset" if matched < 0.65 else None,
    }
