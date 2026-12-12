#!/usr/bin/env python3
"""Fourth cut, fourth temperature: the score is *acoustic*, not synthesised felt.

The first two cuts were electronic (kick/synth), the third was a felted piano.
This one is marimba + nylon-string guitar, played bright and slightly forward.
90 BPM is chosen for a boring but useful reason: 90/60*30 = 45 frames per beat
exactly, so every hit can be placed on an integer frame with no drift.

The arpeggio G-B-D-E is a Gmaj6; over a D pedal it reads as D6/9, which is the
warm-open sound you want under food without sounding like a jingle.
"""
import numpy as np, wave, struct, os

SR = 44_100
BPM = 90
BEAT = 60.0 / BPM            # 0.6667 s = exactly 20 frames at 30 fps
BAR = 4 * BEAT
TOTAL = 31.5

buf = np.zeros(int(TOTAL * SR) + SR, dtype=np.float32)
rng = np.random.default_rng(20261212)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    n = len(sig)
    if i + n > len(buf):
        n = len(buf) - i
    buf[i:i + n] += sig[:n] * gain


def marimba(freq, dur=1.6, vel=1.0):
    """Bar-percussion: fundamental + a strong 4th partial that dies fast.
    That fast-decaying partial is what the ear reads as 'mallet', not 'sine'."""
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 5.2)
    tone = (np.sin(2 * np.pi * freq * t) * 1.0
            + np.sin(2 * np.pi * freq * 4.0 * t) * 0.30 * np.exp(-t * 22)
            + np.sin(2 * np.pi * freq * 10.0 * t) * 0.09 * np.exp(-t * 40))
    click = rng.normal(0, 1, len(t)) * np.exp(-t * 320) * 0.05
    a = min(0.004 * SR, len(t))
    env[:int(a)] *= np.linspace(0, 1, int(a))
    return (tone * env + click) * 0.30 * vel


def guitar(freq, dur=2.4, vel=1.0):
    """Nylon string: slightly inharmonic, soft attack, long even decay."""
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 2.4) * (1 - np.exp(-t * 260))
    s = np.zeros(len(t))
    for k, (mult, amp) in enumerate([(1, 1.0), (2, .42), (3, .26), (4, .13), (5, .07)], 1):
        s += np.sin(2 * np.pi * freq * mult * (1 + 0.0004 * k) * t) * amp
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 140) * 0.03   # finger noise
    return s * env * 0.20 * vel


def shaker(vel=1.0, dur=0.13):
    t = np.arange(int(dur * SR)) / SR
    n = rng.normal(0, 1, len(t))
    # crude band-pass: difference of one-poles gives a papery hiss, not white noise
    hp = np.diff(n, prepend=0)
    env = np.exp(-t * 46) * (1 - np.exp(-t * 700))
    return hp * env * 0.058 * vel


def bass(freq, dur=0.9, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * 3.1) * (1 - np.exp(-t * 190))
    s = np.sin(2 * np.pi * freq * t) + 0.30 * np.sin(4 * np.pi * freq * t)
    return s * env * 0.22 * vel


def reverb(x, decay=1.7, mix=0.26):
    """Convolution with decaying noise — cheap, but the tail is dense and
    irregular, which is what makes a small room feel real."""
    n = int(decay * SR)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 5.0)
    ir[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir /= np.abs(ir).sum() ** 0.5
    wet = np.convolve(x, ir, mode="full")[:len(x)]
    return (1 - mix) * x + mix * wet


# --- harmony: two bars D6/9, one bar Bm7, one bar Gmaj7, resolved to D ---
# 0-indexed beat starts
PROG = [
    (0,  73.42), (8,  73.42),   # D2 pedal
    (16, 61.74),                # B1 under Bm7
    (24, 49.00),                # G1
    (32, 73.42), (36, 73.42),   # D2 home, held to the end
]
for beat, f in PROG:
    add(bass(f, 2.0, 1.0), beat * BEAT)

# marimba arpeggio, one note per beat, climbing and falling over the progression
ARP = [
    (0,  587.33), (1, 739.99), (2, 880.00), (3, 987.77),    # D5 F#5 A5 B5
    (4,  880.00), (5, 739.99), (6, 587.33), (7, 739.99),
    (8,  587.33), (9, 739.99), (10, 880.00), (11, 1174.66),
    (12, 880.00), (13, 739.99), (14, 587.33), (15, 493.88),
    (16, 493.88), (17, 587.33), (18, 739.99), (19, 493.88),  # Bm7
    (20, 587.33), (21, 739.99), (22, 493.88), (23, 369.99),
    (24, 392.00), (25, 493.88), (26, 587.33), (27, 783.99),  # Gmaj7
    (28, 587.33), (29, 493.88), (30, 392.00), (31, 293.66),
    (32, 587.33), (33, 739.99), (34, 880.00), (35, 987.77),  # home, open
    (36, 880.00), (37, 739.99), (38, 880.00),                # settle, not stop
]
for beat, f in ARP:
    vel = 0.95 if beat % 4 == 0 else 0.72
    add(marimba(f, 1.7, vel), beat * BEAT)

# nylon guitar: soft chord on each bar's downbeat, letting it ring under the bars
CHORDS = {0: [146.83, 220.00, 293.66, 369.99],
          16: [123.47, 185.00, 246.94, 293.66],
          24: [98.00, 146.83, 196.00, 246.94],
          32: [146.83, 220.00, 293.66, 369.99],
          36: [146.83, 220.00, 293.66, 369.99],
          38: [146.83, 220.00, 293.66, 369.99]}
for bar, notes in CHORDS.items():
    for k, f in enumerate(notes):
        add(guitar(f, 2.8, 0.85 - k * 0.08), bar * BEAT + k * 0.012)

# shaker on the off-beats: light, brushed, keeps a pulse without a drum kit
for beat in range(40):
    if beat % 2 == 1:
        add(shaker(0.85), beat * BEAT, 0.9)
    else:
        add(shaker(0.5, 0.09), beat * BEAT + BEAT * 0.5, 0.7)

# --- the resolve: keep the texture alive to the cut ------------------------
# These instruments decay exponentially by nature, so a single held chord is
# silent long before a 28.8 s picture ends. The arrangement therefore keeps
# *playing* to the cut instead of stopping early: marimba notes carry through
# the last frames, with a final chord placed late enough to still be ringing.
RESOLVE_BEATS = [
    (38, 587.33, 0.60), (39, 739.99, 0.52), (40, 880.00, 0.56),
    (41, 739.99, 0.48), (42, 587.33, 0.58), (43, 440.00, 0.44),
]
for beat, f, vel in RESOLVE_BEATS:
    add(marimba(f, 2.6, vel), beat * BEAT)

# final chord at 27.3 s: still audible at 28.8 s, gone by the fade
for k, f in enumerate([73.42, 110.00, 146.83, 220.00, 293.66]):   # D2 A2 D3 A3 D4
    add(guitar(f, 5.0, 0.70 - k * 0.06), 41 * BEAT + k * 0.014)
add(bass(73.42, 3.0, 0.80), 41 * BEAT)

# --- space and level -------------------------------------------------------
buf = reverb(buf, decay=1.7, mix=0.24)

# one-pole low-pass: a room eats the top end, and a bright mix reads as 'advert'
lp_a = np.exp(-2 * np.pi * 5200 / SR)
lp = np.zeros_like(buf)
z = 0.0
for i in range(len(buf)):
    z = (1 - lp_a) * buf[i] + lp_a * z
    lp[i] = z
buf = lp

# gentle low roll-off so the bass doesn't fight the mix
alpha = np.exp(-2 * np.pi * 32 / SR)
hp = np.zeros_like(buf)
prev_in = prev_out = 0.0
for i in range(len(buf)):
    prev_out = alpha * (prev_out + buf[i] - prev_in)
    prev_in = buf[i]
    hp[i] = prev_out
buf = hp

# fade the tail so the final chord rings instead of being chopped. The cut is
# at 28.8 s, so the fade is placed after that.
tail = int(1.6 * SR)
buf[-tail:] *= np.linspace(1, 0, tail) ** 2.2
fade_in = int(0.06 * SR)
buf[:fade_in] *= np.linspace(0, 1, fade_in)

# normalise to a comfortable bed for a voice to sit over
buf /= np.max(np.abs(buf)) + 1e-9
buf *= 0.80

peak = np.max(np.abs(buf))
rms = np.sqrt(np.mean(buf ** 2))
print(f"peak {peak:.3f} ({20*np.log10(peak):.1f} dBFS)")
print(f"rms  {rms:.4f} ({20*np.log10(rms):.1f} dBFS)")
print(f"len  {len(buf)/SR:.2f}s")

out = "public/audio/score.wav"
os.makedirs(os.path.dirname(out), exist_ok=True)
with wave.open(out, "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(b"".join(struct.pack("<h", int(v * 32767)) for v in buf))
print("wrote", out, os.path.getsize(out) // 1024, "KB")
