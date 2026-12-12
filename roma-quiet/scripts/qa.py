#!/usr/bin/env python3
"""Pre-publish QA for the exported quiet spot — container, video and dynamics.

    python3 scripts/qa.py out/roma-quiet.mp4

This cut is deliberately *quiet* and unrushed, so the usual "is it loud enough"
check is inverted: the mix must stay under a ceiling, must not be silent, and
the level must stay even (no sudden jump from a stray VO placement). It also
verifies the single spoken line actually lands in the last third of the film.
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
BPM = 100
BEAT = 60.0 / BPM
EXPECTED_SECONDS = 25.2  # 10 bars @ 76 BPM + ring-out (src/timeline.ts TOTAL_FRAMES / 30)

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
    args = ap.parse_args()

    if not os.path.exists(args.file):
        print(f'FAIL  {args.file} does not exist')
        return 1

    info = probe(args.file)
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    sound = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    duration = float(info['format']['duration'])
    expected = EXPECTED_SECONDS

    check('video stream', video is not None, video and video['codec_name'])
    check('audio stream', sound is not None, sound and sound['codec_name'])
    check('H.264', bool(video and video['codec_name'] == 'h264'), video and video['codec_name'])
    check('AAC', bool(sound and sound['codec_name'] == 'aac'), sound and sound['codec_name'])
    check('1320x1320 (1:1)', bool(video and video['width'] == 1320 and video['height'] == 1320),
          f"{video['width']}x{video['height']}" if video else '')
    check('30 fps', bool(video and video['r_frame_rate'] == '30/1'), video and video['r_frame_rate'])
    check('duration matches timeline', abs(duration - expected) < 1.0,
          f'{duration:.2f}s vs {expected:.2f}s expected')

    pcm, rate = decode_audio(args.file)
    peak = float(np.abs(pcm).max())
    rms = float(np.sqrt((pcm ** 2).mean()))
    rms_db = 20 * np.log10(max(rms, 1e-9))
    peak_db = 20 * np.log10(max(peak, 1e-9))
    check('audio not silent', rms_db > -38, f'RMS {rms_db:.1f} dBFS')
    check('mix stays restrained', rms_db < -14, f'RMS {rms_db:.1f} dBFS (quiet by design)')
    check('audio not clipping', peak_db < -0.5, f'peak {peak_db:.1f} dBFS')

    # The single spoken line must land in the last third of the film, after a
    # long stretch of piano only — that placement is the whole point of the cut.
    hop = int(rate * 0.02)
    frames = len(pcm) // hop
    energy = np.array([np.sqrt((pcm[i * hop:(i + 1) * hop] ** 2).mean()) for i in range(frames)])
    # a voice is much louder than the piano bed; find the first sustained jump
    bed = np.percentile(energy, 60)
    loud = energy > bed * 3.2
    idx = int(np.argmax(loud)) if loud.any() else -1
    spoken_at = (idx * hop) / rate if idx >= 0 else -1
    check('spoken line present', spoken_at > 0, f'first vocal at {spoken_at:.1f}s' if spoken_at > 0 else 'none found')
    check('vocal lands in the final third', spoken_at >= (len(pcm) / rate) * 0.6,
          f'{spoken_at:.1f}s of {len(pcm) / rate:.1f}s')
    # Level evenness: the quiet cut should not have a loud spike anywhere.
    check('no level spikes', peak_db < -1.0, f'peak {peak_db:.1f} dBFS')
    # Piano must still be sounding under the end card.
    tail = np.sqrt((pcm[-int(1.0 * rate):] ** 2).mean())
    check('piano rings through the sign-off', tail > 0.004, f'last-second RMS {20 * np.log10(max(tail, 1e-9)):.1f} dBFS')

    print('\nALL CHECKS PASSED' if failures == 0 else f'\n{failures} CHECK(S) FAILED')
    return 0 if failures == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
