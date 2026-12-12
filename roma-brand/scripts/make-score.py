#!/usr/bin/env python3
"""Synthesise the brand film's score — sine maths only, no samples, no licensing.

This cut is music-led: the edit is locked to the beat grid, so the BPM here is
the source of truth for every shot length in src/timeline.ts.

  * 100 BPM, 4/4  ->  beat = 0.6 s = 18 frames @ 30 fps, bar = 2.4 s = 72 frames
  * 9 bars = 21.6 s plus a 1.2 s tail = 22.8 s
  * Am - F - C - G, keys stabs on the off-beat, 8th-note shaker, sub bass
  * arrangement: intro (bar 1-2) -> groove (3-6) -> lift (7-8) -> resolve (9)

    python3 scripts/make-score.py
"""
import os
import wave

import numpy as np

BPM = 100
BEAT = 60.0 / BPM
BAR = BEAT * 4
BARS = 9
TAIL = 1.2
DURATION = BARS * BAR + TAIL
RATE = 24000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'audio', 'score.wav')

# i - VI - III - VII in A minor, voiced for stabs
CHORDS = [
    [220.00, 261.63, 329.63],  # Am
    [174.61, 220.00, 261.63],  # F
    [196.00, 246.94, 329.63],  # C/G voicing
    [196.00, 246.94, 293.66],  # G
]
ROOTS = [55.00, 43.65, 65.41, 49.00]  # A1, F1, C2, G1 sub bass

# A-minor pentatonic hook, one entry per 8th note; None = rest.
# Sparse in the intro, full in the groove, lifted in the last two bars.
N = None
MELODY = [
    [440.00, N, N, N, 523.25, N, N, N],
    [N, N, 659.25, N, N, N, 587.33, N],
    [440.00, N, 523.25, 659.25, 587.33, N, 523.25, 440.00],
    [440.00, N, 523.25, 659.25, 783.99, N, 659.25, 523.25],
    [440.00, N, 523.25, 659.25, 587.33, N, 523.25, 440.00],
    [392.00, N, 523.25, 659.25, 783.99, N, 659.25, 523.25],
    [659.25, N, 783.99, 880.00, 783.99, N, 659.25, 587.33],
    [659.25, N, 783.99, 880.00, 1046.50, N, 880.00, 783.99],
    [880.00, N, N, N, N, N, N, N],
]


def adsr(n: int, a: float, d: float, s: float, r: float, sustain_level: float = 0.6) -> np.ndarray:
    """Simple ADSR envelope, sample-counted from seconds."""
    a_n, d_n, r_n = int(a * RATE), int(d * RATE), int(r * RATE)
    s_n = max(0, n - a_n - d_n - r_n)
    env = np.concatenate([
        np.linspace(0, 1, max(1, a_n)),
        np.linspace(1, sustain_level, max(1, d_n)),
        np.full(s_n, sustain_level),
        np.linspace(sustain_level, 0, max(1, r_n)),
    ])
    return env[:n] if len(env) >= n else np.pad(env, (0, n - len(env)))


def add(mix: np.ndarray, start: int, sig: np.ndarray, gain: float) -> None:
    end = min(len(mix), start + len(sig))
    if start < len(mix):
        mix[start:end] += sig[: end - start] * gain


def kick(n: int) -> np.ndarray:
    t = np.arange(n) / RATE
    # pitch drop 120 -> 45 Hz gives the thump without a sample
    freq = 120 * np.exp(-t * 32) + 45
    return np.sin(2 * np.pi * np.cumsum(freq) / RATE) * np.exp(-t * 15)


def hat(n: int, seed: int, decay: float = 90) -> np.ndarray:
    t = np.arange(n) / RATE
    noise = np.random.default_rng(seed).standard_normal(n)
    return noise * np.exp(-t * decay) * 0.5


def bass(freq: float, n: int) -> np.ndarray:
    t = np.arange(n) / RATE
    wave_ = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    return wave_ * adsr(n, 0.01, 0.12, 0.05, 0.15, 0.75)


def lead(freq: float, n: int) -> np.ndarray:
    """Soft plucked lead — carries the hook and puts energy where phone
    speakers actually reproduce (500 Hz - 2 kHz)."""
    t = np.arange(n) / RATE
    # triangle-ish tone: fundamental plus quiet odd harmonics, fast decay
    sig = (
        np.sin(2 * np.pi * freq * t)
        + 0.28 * np.sin(2 * np.pi * freq * 3 * t)
        + 0.10 * np.sin(2 * np.pi * freq * 5 * t)
    )
    return sig * np.exp(-t * 5.5) * adsr(n, 0.006, 0.05, 0.05, 0.1, 0.5)


def pad(freqs: list[float], n: int) -> np.ndarray:
    """Sustained bed — fills the space between stabs so the groove has no holes."""
    t = np.arange(n) / RATE
    sig = np.zeros(n)
    for f in freqs:
        for detune in (0.995, 1.005):
            sig += np.sin(2 * np.pi * f * detune * t) / (2 * len(freqs))
    # slow swell, held through the bar, released at the end
    env = np.minimum(1, t / 0.25) * np.minimum(1, (t[-1] - t) / 0.3 + 0.15)
    return sig * env


def lowpass(x: np.ndarray, cutoff: float) -> np.ndarray:
    alpha = 1 - np.exp(-2 * np.pi * cutoff / RATE)
    out = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        out[i] = acc
    return out


def stab(freqs: list[float], n: int) -> np.ndarray:
    t = np.arange(n) / RATE
    sig = np.zeros(n)
    for f in freqs:
        for detune in (0.997, 1.0, 1.003):
            sig += np.sin(2 * np.pi * f * detune * t) / (3 * len(freqs))
    return sig * adsr(n, 0.004, 0.18, 0.05, 0.22, 0.35)


def main() -> None:
    total = int(DURATION * RATE)
    mix = np.zeros(total)

    # ---- drums + bass: every bar, arrangement by section -------------------
    for bar in range(BARS):
        bar_at = int(bar * BAR * RATE)
        intro = bar < 2
        lift = bar >= 6

        # sustained pad under the whole bar — the groove never drops to silence
        add(mix, bar_at, pad(CHORDS[bar % len(CHORDS)], int(BAR * RATE)), 0.33 if intro else 0.24)

        for beat in range(4):
            at = bar_at + int(beat * BEAT * RATE)
            # four-on-the-floor kick except during the intro
            if not intro or beat == 0:
                add(mix, at, kick(int(0.38 * RATE)), 0.85 if not intro else 0.5)

            # off-beat chord stab
            chord = CHORDS[bar % len(CHORDS)]
            add(mix, at + int(BEAT / 2 * RATE), stab(chord, int(0.45 * RATE)), 0.5 if intro else 0.75)

            # bass: one octave up from the old sub so phone speakers reproduce it
            if beat % 2 == 0:
                add(mix, at, bass(ROOTS[bar % len(ROOTS)] * 2, int(0.7 * RATE)), 0.5)
            if lift and beat == 3:
                add(mix, at + int(BEAT / 2 * RATE), bass(ROOTS[bar % len(ROOTS)] * 3, int(0.3 * RATE)), 0.34)

            # 16th-note shaker — the off-16ths sit low, keeping motion without holes
            for sixteenth in range(4):
                sh = at + int((sixteenth * BEAT / 4) * RATE)
                accent = 1.0 if sixteenth % 2 == 0 else 0.45
                add(
                    mix,
                    sh,
                    hat(int(0.07 * RATE), bar * 16 + beat * 4 + sixteenth, decay=110),
                    (0.3 if not intro else 0.14) * accent,
                )

        # hook: one note per 8th, written so accents fall on the beat grid
        for eighth, freq in enumerate(MELODY[bar]):
            if freq is None:
                continue
            note_at = bar_at + int(eighth * (BEAT / 2) * RATE)
            length = int((BEAT * 0.9) * RATE) if eighth % 2 == 0 else int((BEAT * 0.45) * RATE)
            add(mix, note_at, lead(freq, length), 0.30 if intro else 0.40)

        # crash/riser into the last bar
        if bar == BARS - 2:
            t = np.arange(int(BAR * RATE)) / RATE
            riser = np.random.default_rng(99).standard_normal(len(t)) * (t / t[-1]) ** 2
            add(mix, bar_at, riser, 0.18)

    # ---- resolve: the last bar holds the tonic through the end card --------
    # The picture holds on the logo for TAIL seconds after the final downbeat,
    # so the score has to still be sounding there — a silent end card reads as
    # a broken render, not a pause.
    last_bar = int((BARS - 1) * BAR * RATE)
    hold = int((BAR + TAIL) * RATE)
    add(mix, last_bar, pad(CHORDS[0], hold), 0.5)

    # slow-decaying tonic chord, struck on the final downbeat and left to ring
    strike = int(BAR * RATE)  # downbeat of the last bar
    ring = np.arange(int((TAIL + 1.4) * RATE)) / RATE
    for detune, gain in ((0.998, 0.5), (1.0, 0.7), (1.004, 0.5)):
        for k, f in enumerate(CHORDS[0]):
            add(
                mix,
                last_bar,
                np.sin(2 * np.pi * f * detune * 2 * ring) * np.exp(-ring * 1.1) / (k + 2),
                gain * 0.22,
            )
    add(mix, strike, kick(int(0.5 * RATE)), 1.0)
    add(mix, strike, stab(CHORDS[0], int(0.9 * RATE)), 0.9)
    add(mix, strike, bass(ROOTS[0] * 2, int(1.4 * RATE)), 0.8)

    # ---- gentle master: tame the noise top-end, soft clip, fade, normalise --
    mix = lowpass(mix, 7000)
    mix = np.tanh(mix * 1.15)
    fade_out = int(0.28 * RATE)
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)
    # start on the very first kick: 30 ms de-click ramp only
    ramp = int(0.03 * RATE)
    mix[:ramp] *= np.linspace(0, 1, ramp)

    rms = np.sqrt((mix ** 2).mean())
    mix *= (10 ** (-13 / 20)) / max(rms, 1e-9)  # -13 dBFS: it is the hero, not a bed
    peak = np.abs(mix).max()
    if peak > 0.9:
        mix *= 0.9 / peak

    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    beats = DURATION / BEAT
    print(f'wrote {OUT}')
    print(f'  {DURATION:.2f}s · {BARS} bars @ {BPM} BPM · {beats:.1f} beats · beat={BEAT:.2f}s')
    print(f'  peak {peak:.2f} · rms {rms:.3f}')


if __name__ == '__main__':
    main()
