"""Original per-note mappings. See references/demos.md for listening cues."""

import numpy as np


def smooth(x, low, high):
    f = np.clip((x - low) / (high - low), 0, 1)
    return f * f * (3 - 2 * f)


def touch(patch, bright, press, strike, t):
    gain = 0.13 + 1.15 * press
    if patch in ("pluck", "velvet"):
        # Preserve the initial strike even when pressure starts near zero.
        transient = np.exp(-t / (0.065 if patch == "pluck" else 0.155))
        bright = bright - 0.11 + (0.63 * strike - 0.22) * transient
        gain = gain + (0.78 - gain) * transient * 0.78
    elif patch in ("ember", "accordion", "silk", "tide"):
        gain = 0.035 + 1.18 * press**0.72
        if patch == "ember":
            bright = bright + 0.77 * (press - 0.55)
        elif patch == "accordion":
            gain = press**0.78 * 1.23
            bright = bright + 0.43 * (press - 0.48)
    return np.clip(bright, 0, 1), gain


def color(wave, patch, n, freq, sr, t, beats, slide, length):
    if patch == "tide":
        # Two pulses per beat. Leave the center of the keywave steady.
        depth = 0.82 * smooth(slide, 0.52, 0.98)
        return wave * (1 - depth * np.sin(2 * np.pi * beats)**2)
    if patch not in ("glass", "velvet"):
        return wave
    if patch == "glass":
        # Ring only once damping starts, including under sustain.
        u = np.maximum(t - length, 0)
        strength = 0.78 * n.lift**2 * (-np.expm1(-u / 0.004)) * np.exp(-u / 0.18)
        ratio = 3.013
    else:
        strength = 0.39 * n.strike**2 * np.exp(-t / 0.17)
        ratio = 4.015
    phase = np.cumsum(freq) * (ratio * 2 * np.pi / sr)
    fade = np.clip((0.48 - ratio * freq / sr) * 15, 0, 1)
    return wave + np.sin(phase) * strength * fade
