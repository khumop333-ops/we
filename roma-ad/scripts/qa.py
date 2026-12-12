#!/usr/bin/env python3
"""Pre-publish QA for the exported ad — container, video and audio.

    python3 scripts/qa.py out/roma-ad.mp4 [--ids 1,2,3,4,5,6]

Exits non-zero on any FAIL, so it can gate a release. The bundled Remotion
ffmpeg is trimmed (no volumedetect filter), so loudness and silence are
measured from decoded PCM with numpy instead of ffmpeg filters.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
FFMPEG_DIR = os.path.join(ROOT, 'node_modules', '@remotion', 'compositor-linux-x64-gnu')
FFMPEG = os.path.join(FFMPEG_DIR, 'ffmpeg')
FFPROBE = os.path.join(FFMPEG_DIR, 'ffprobe')
FPS = 30
PRE_ROLL, GAP, OUTRO = 24, 8, 112  # master defaults

failures = 0


def check(name: str, ok: bool, detail: str = '') -> None:
    global failures
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f' — {detail}' if detail else ''))
    if not ok:
        failures += 1


def env() -> dict:
    return {**os.environ, 'LD_LIBRARY_PATH': FFMPEG_DIR}


def probe(path: str) -> dict:
    out = subprocess.run(
        [FFPROBE, '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path],
        capture_output=True, text=True, env=env(), check=True,
    )
    return json.loads(out.stdout)


def expected_duration(ids: list[int], pre_roll: int, gap: int, outro: int) -> float:
    """Mirror of src/timeline.ts buildTimeline — narration + pre-roll + outro."""
    with open(os.path.join(ROOT, 'src', 'audio.json'), encoding='utf-8') as fh:
        audio = json.load(fh)
    cursor = pre_roll
    for i in ids:
        a = audio[f'clip-{i}']
        spoken = round((a['dur'] - a['lead'] - a['tail']) * FPS)
        cursor = cursor + round(a['lead'] * FPS) + spoken + round(a['tail'] * FPS) + gap
    return (cursor + outro) / FPS


def decode_audio(path: str) -> tuple[np.ndarray, int]:
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, 'a.wav')
        subprocess.run(
            [FFMPEG, '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '24000', '-f', 'wav', wav],
            capture_output=True, env=env(), check=True,
        )
        with wave.open(wav) as w:
            rate = w.getframerate()
            data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return data, rate


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?', default=os.path.join(ROOT, 'out', 'roma-ad.mp4'))
    ap.add_argument('--ids', default='1,2,3,4,5,6', help='narration clip ids in this cut')
    ap.add_argument('--pre-roll', type=int, default=PRE_ROLL)
    ap.add_argument('--gap', type=int, default=GAP)
    ap.add_argument('--outro', type=int, default=OUTRO)
    args = ap.parse_args()
    ids = [int(x) for x in args.ids.split(',') if x.strip()]

    if not os.path.exists(args.file):
        print(f'FAIL  {args.file} does not exist')
        return 1

    info = probe(args.file)
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    sound = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    duration = float(info['format']['duration'])
    expected = expected_duration(ids, args.pre_roll, args.gap, args.outro)

    check('video stream', video is not None, video and video['codec_name'])
    check('audio stream', sound is not None, sound and sound['codec_name'])
    check('H.264', bool(video and video['codec_name'] == 'h264'), video and video['codec_name'])
    check('AAC', bool(sound and sound['codec_name'] == 'aac'), sound and sound['codec_name'])
    check('1080x1920 (9:16)', bool(video and video['width'] == 1080 and video['height'] == 1920),
          f"{video['width']}x{video['height']}" if video else '')
    check('30 fps', bool(video and video['r_frame_rate'] == '30/1'), video and video['r_frame_rate'])
    check('duration matches timeline', abs(duration - expected) < 0.7,
          f'{duration:.2f}s vs {expected:.2f}s expected')

    pcm, rate = decode_audio(args.file)
    peak = float(np.abs(pcm).max())
    rms = float(np.sqrt((pcm ** 2).mean()))
    rms_db = 20 * np.log10(max(rms, 1e-9))
    peak_db = 20 * np.log10(max(peak, 1e-9))
    check('audio not silent', rms_db > -40, f'RMS {rms_db:.1f} dBFS')
    check('audio not clipping', peak_db < -0.5, f'peak {peak_db:.1f} dBFS')

    # Longest run of near-silence *between voiced audio* (20 ms windows).
    # Scoped that way so the designed end-card hold is not counted as dead air.
    win = int(rate * 0.02)
    k = len(pcm) // win
    energy = np.sqrt((pcm[: k * win].reshape(k, win) ** 2).mean(axis=1))
    quiet = energy < 0.002
    voiced = np.where(~quiet)[0]
    longest = run = 0
    if len(voiced):
        for q in quiet[voiced[0]: voiced[-1] + 1]:
            run = run + 1 if q else 0
            longest = max(longest, run)
    check('no dead air > 1.5s', longest * 0.02 <= 1.5, f'{longest * 0.02:.2f}s longest gap mid-ad')
    tail = (len(pcm) / rate) - (voiced[-1] * 0.02 if len(voiced) else 0)
    check('end-card hold <= 3s', tail <= 3.0, f'{tail:.2f}s after last sound')

    print('\nALL CHECKS PASSED' if failures == 0 else f'\n{failures} CHECK(S) FAILED')
    return 0 if failures == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
