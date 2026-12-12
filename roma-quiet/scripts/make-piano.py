#!/usr/bin/env python3
"""Synthesise a quiet, human-sounding piano bed — the opposite of roma-brand's score.

Design brief for this cut: nothing electronic. No kick drum, no shaker, no
synth stabs. A felted upright in 3/4 at 76 BPM, played with rubato-ish
velocity variation, plus a soft wooden tick on beat one and a faint room tone.
That is what gives the piece its "analogue, un-hurried" feel while staying
100% licence-free.

  * 76 BPM in 3/4 -> beat = 0.789 s, bar = 2.368 s
  * 10 bars + a 1.5 s ring-out ~= 25.2 s
  * Dm9 - Bbmaj7 - Fmaj9 - Am7, broken chords in the right hand

    python3 scripts/make-piano.py
"""
import os
import wave

import numpy as np

BPM = 76
BEAT = 60.0 / BPM
BAR = BEAT * 3
BARS = 10
TAIL = 1.5
DURATION = BARS * BAR + TAIL
RATE = 24000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio', 'piano.wav')

# Dm9, Bbmaj7, Fmaj9, Am7 - voiced low and close, all four share a warm centre
CHORDS = [
    [146.83, 220.00, 261.63, 329.63, 349.23],  # D3 A3 C4 E4 F4
    [116.54, 174.61, 220.00, 293.66],          # Bb2 F3 A3 D4
    [174.61, 220.00, 261.63, 329.63, 392.00],  # F3 A3 C4 E4 G4
    [110.00, 164.81, 196.00, 261.63],          # A2 E3 G3 C4
]
# right-hand melody, one entry per beat (3 per bar); None = let it ring
MELODY = [
    [440.00, None, 392.00],
    [349.23, None, None],
    [523.25, None, 440.00],
    [392.00, None, None],
    [440.00, None, 523.25],
    [587.33, None, 523.25],
    [440.00, None, 392.00],
    [349.23, None, None],
    [392.00, None, 440.00],
    [349.23, None, None],
]


def piano_note(freq: float, seconds: float, velocity: float = 1.0) -> np.ndarray:
    """Felted-piano approximation: fast attack, two-stage decay, slight detune
    between the paired strings, and a soft body resonance."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    # hammer noise: 4 ms of filtered noise gives the attack its wood
    noise = np.random.default_rng(int(freq * 7) % 9999).standard_normal(n) * np.exp(-t * 260)
    sig = np.zeros(n)
    for mult, gain, decay in ((1.0, 1.0, 1.15), (2.0, 0.32, 2.2), (3.0, 0.12, 3.6), (4.01, 0.06, 5.2)):
        sig += gain * np.sin(2 * np.pi * freq * mult * t) * np.exp(-t * decay)
    sig += 0.05 * noise
    # two slightly detuned strings = the "felted" chorus
    sig += 0.4 * np.sin(2 * np.pi * freq * 1.0009 * t) * np.exp(-t * 1.15)
    attack = np.minimum(1, t / 0.008)
    release = np.minimum(1, (t[-1] - t) / 0.05 + 0.05)
    return sig * attack * release * velocity * 0.28


def wooden_tick(velocity: float = 1.0) -> np.ndarray:
    """Soft block tick on beat one — the only percussion in the piece."""
    n = int(0.19 * RATE)
    t = np.arange(n) / RATE
    noise = np.random.default_rng(23).standard_normal(n)
    body = np.sin(2 * np.pi * 320 * t) * np.exp(-t * 46) + 0.4 * np.sin(2 * np.pi * 780 * t) * np.exp(-t * 70)
    return (0.55 * body + 0.45 * noise * np.exp(-t * 120)) * velocity * 0.09


def add(mix: np.ndarray, start: int, sig: np.ndarray, gain: float = 1.0) -> None:
    end = min(len(mix), start + len(sig))
    if start < len(mix):
        mix[start:end] += sig[: end - start] * gain


def main() -> None:
    total = int(DURATION * RATE)
    mix = np.zeros(total)

    for bar in range(BARS):
        bar_at = int(bar * BAR * RATE)
        chord = CHORDS[bar % len(CHORDS)]

        # left hand: root on one, then the fifth - long, quiet, held
        add(mix, bar_at, piano_note(chord[0], BAR * 1.35, 0.85))
        add(mix, bar_at + int(BEAT * RATE), piano_note(chord[1], BEAT * 2.0, 0.5))
        if bar % 2 == 1:
            add(mix, bar_at + int(BEAT * 2 * RATE), piano_note(chord[2], BEAT * 1.6, 0.42))

        # right hand: the broken figure, human velocity variation per note
        for beat, freq in enumerate(MELODY[bar]):
            if freq is None:
                continue
            at = bar_at + int(beat * BEAT * RATE)
            # deterministic velocity shimmer so repeats are never machine-even
            vel = 0.55 + 0.3 * ((bar * 3 + beat) % 3) / 2
            add(mix, at, piano_note(freq, BEAT * 2.4, vel))

        # one wooden tick per bar, on beat one
        add(mix, bar_at, wooden_tick(0.9 if bar % 2 == 0 else 0.6))

    # ---- final bar: resolve onto D, let it ring through the logo ------------
    last = int((BARS - 1) * BAR * RATE)
    ring = int((TAIL + 1.2) * RATE)
    for mult, gain in ((1.0, 1.0), (2.0, 0.35), (3.0, 0.14)):
        add(mix, last, piano_note(146.83 * mult, ring / RATE, gain))
    add(mix, last, piano_note(293.66, ring / RATE, 0.4))   # D4
    add(mix, last, piano_note(440.00, ring / RATE, 0.28))  # A4

    # ---- room: faint noise floor + short reverb tail ------------------------
    rng = np.random.default_rng(7)
    room = rng.standard_normal(total) * 0.0035
    mix = mix + room

    # cheap one-pole "reverb": a few delayed, decaying copies
    for delay_ms, gain in ((37, 0.20), (71, 0.13), (113, 0.08), (167, 0.05)):
        d = int(delay_ms / 1000 * RATE)
        mix[d:] += mix[:-d] * gain

    # ---- master -------------------------------------------------------------
    ramp = int(0.6 * RATE)  # slow fade-in, no hard start
    mix[:ramp] *= np.linspace(0, 1, ramp)
    fade = int(0.7 * RATE)
    mix[-fade:] *= np.linspace(1, 0, fade)

    rms = np.sqrt((mix ** 2).mean())
    mix *= (10 ** (-20 / 20)) / max(rms, 1e-9)  # -20 dBFS: quiet is the point
    peak = np.abs(mix).max()
    if peak > 0.7:
        mix *= 0.7 / peak

    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    print(f'wrote {OUT}')
    print(f'  {DURATION:.2f}s · {BARS} bars @ {BPM} BPM in 3/4 · bar={BAR:.3f}s')
    print(f'  peak {peak:.2f} · rms {rms:.3f} (-20 dBFS target)')


if __name__ == '__main__':
    main()
