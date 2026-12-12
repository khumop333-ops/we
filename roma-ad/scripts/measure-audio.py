#!/usr/bin/env python3
"""Measure narration WAV lengths + leading/trailing silence -> src/audio.json.

The ad's timeline, captions and reveals are all derived from these numbers, so
re-recording narration only requires re-running this script.

    python3 scripts/measure-audio.py
"""
import glob
import json
import os
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC_AUDIO = os.path.join(HERE, '..', 'public', 'audio')
OUT = os.path.join(HERE, '..', 'src', 'audio.json')


def measure(path: str) -> dict:
    with wave.open(path) as w:
        rate = w.getframerate()
        n = w.getnframes()
        samples = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768

    win = int(rate * 0.02)  # 20 ms RMS windows
    k = len(samples) // win
    energy = np.sqrt((samples[: k * win].reshape(k, win) ** 2).mean(axis=1))
    threshold = max(float(energy.max()) * 0.02, 0.004)
    voiced = np.where(energy > threshold)[0]
    if len(voiced) == 0:  # silent clip — never crash the build
        return {'dur': round(n / rate, 3), 'lead': 0.0, 'tail': 0.0}
    return {
        'dur': round(n / rate, 3),
        'lead': round(float(voiced[0]) * 0.02, 3),
        'tail': round(float(k - 1 - voiced[-1]) * 0.02, 3),
    }


def main() -> None:
    files = sorted(glob.glob(os.path.join(PUBLIC_AUDIO, 'clip-*.wav')))
    if not files:
        raise SystemExit(f'no narration WAVs in {PUBLIC_AUDIO}')
    data = {os.path.splitext(os.path.basename(f))[0]: measure(f) for f in files}
    with open(OUT, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, indent=2)
        fh.write('\n')
    total = sum(v['dur'] for v in data.values())
    print(json.dumps(data, indent=2))
    print(f'wrote {OUT} — {len(data)} clips, {total:.2f}s of narration')


if __name__ == '__main__':
    main()
