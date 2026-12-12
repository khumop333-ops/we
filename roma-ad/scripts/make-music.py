#!/usr/bin/env python3
"""Synthesise a calm, on-brand music bed (no samples, no licensing).

Everything here is generated from sine maths, so the bed is licence-free and
deterministic. Design notes:
  * 92 BPM, Am7 -> Fmaj7 -> Cmaj7 -> G6 (warm, optimistic, not hyped)
  * soft marimba-style plucks on a pentatonic figure, low-passed
  * pad sustains under the voice, bell topper every 4 bars
  * gentle 2-bar fade in, 1.2s fade out; -18 dBFS-ish so narration sits on top

    python3 scripts/make-music.py
"""
import os
import wave

import numpy as np

RATE = 24000
BPM = 92
BEAT = 60.0 / BPM
BAR = BEAT * 4
DURATION = 34.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio', 'music.wav')

# Am7, Fmaj7, Cmaj7, G6 — voiced close so the pad moves smoothly
CHORDS = [
    [220.00, 261.63, 329.63, 392.00],
    [174.61, 220.00, 261.63, 329.63],
    [130.81, 164.81, 196.00, 246.94],
    [196.00, 246.94, 293.66, 329.63],
]
PENTA = [440.00, 523.25, 587.33, 659.25, 783.99, 880.00]


def env(n: int, attack: float, decay: float) -> np.ndarray:
    a = max(1, int(attack * RATE))
    d = max(1, n - a)
    return np.concatenate([np.linspace(0, 1, a), np.exp(-np.linspace(0, decay, d))])[:n]


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    """One-pole low-pass — cheap, and enough to keep sines from sounding piercing."""
    alpha = 1 - np.exp(-2 * np.pi * cutoff / RATE)
    out = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        out[i] = acc
    return out


def main() -> None:
    n = int(DURATION * RATE)
    t = np.arange(n) / RATE
    mix = np.zeros(n)

    # --- pad: sustained triads, slow attack, cross-faded per bar -------------
    bars = int(np.ceil(DURATION / BAR))
    for b in range(bars):
        chord = CHORDS[b % len(CHORDS)]
        start = int(b * BAR * RATE)
        stop = min(n, int((b + 1.2) * BAR * RATE))
        if start >= n:
            break
        seg = np.zeros(stop - start)
        tt = np.arange(stop - start) / RATE
        for f in chord:
            # two detuned sines per note = chorus warmth
            seg += np.sin(2 * np.pi * f * tt) * 0.5
            seg += 0.35 * np.sin(2 * np.pi * (f * 1.003) * tt)
        seg *= np.minimum(1, tt / 0.9) * np.minimum(1, (tt[-1] - tt) / 0.9 + 0.2)
        mix[start:stop] += seg * 0.05

    # --- marimba plucks: pentatonic figure, one note per half beat -----------
    step = BEAT / 2
    figure = [0, 2, 4, 3, 1, 2, 5, 4]
    k = 0
    pos = 0.0
    while pos < DURATION - 0.4:
        note = PENTA[figure[k % len(figure)]]
        start = int(pos * RATE)
        length = int(0.55 * RATE)
        tt = np.arange(min(length, n - start)) / RATE
        # marimba = fundamental + a fast-decaying octave partial
        tone = np.sin(2 * np.pi * note * tt) * np.exp(-tt * 6.5)
        tone += 0.3 * np.sin(2 * np.pi * note * 2 * tt) * np.exp(-tt * 14)
        mix[start:start + len(tone)] += tone * 0.055 * (0.6 if k % 4 else 1.0)
        k += 1
        pos += step * (2 if k % 8 == 0 else 1)  # breathe every bar

    # --- bell topper every 4 bars -------------------------------------------
    for b in range(0, bars, 4):
        start = int(b * BAR * RATE)
        if start >= n:
            break
        tt = np.arange(min(int(2.2 * RATE), n - start)) / RATE
        bell = sum(
            np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt * 2.2) / (i + 1)
            for i, f in enumerate(CHORDS[b % len(CHORDS)][:3])
        )
        mix[start:start + len(bell)] += bell * 0.05

    # --- soft kick + shaker for pulse (very low level) ----------------------
    beat_i = 0
    while beat_i * BEAT < DURATION:
        start = int(beat_i * BEAT * RATE)
        tt = np.arange(min(int(0.16 * RATE), n - start)) / RATE
        if beat_i % 4 == 0:
            kick = np.sin(2 * np.pi * (58 - 26 * tt / 0.16) * tt) * np.exp(-tt * 22)
            mix[start:start + len(kick)] += kick * 0.10
        else:
            shaker = (np.random.default_rng(beat_i).standard_normal(len(tt))) * np.exp(-tt * 55)
            mix[start:start + len(shaker)] += shaker * 0.012
        beat_i += 1

    mix = lowpass(mix, 5200)

    # --- master fades + normalise to a polite -17 dBFS RMS ------------------
    fade_in = int(1.6 * RATE)
    fade_out = int(1.6 * RATE)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)
    rms = np.sqrt((mix ** 2).mean())
    mix *= (10 ** (-17 / 20)) / max(rms, 1e-9)
    peak = np.abs(mix).max()
    if peak > 0.7:
        mix *= 0.7 / peak

    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    print(f'wrote {OUT} — {DURATION:.1f}s, peak {peak:.2f}, rms {rms:.3f}')


if __name__ == '__main__':
    main()
