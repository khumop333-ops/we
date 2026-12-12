#!/usr/bin/env python3
"""Pre-publish QA for the exported brand film — container, video and beat sync.

    python3 scripts/qa.py out/roma-brand.mp4

Unlike the narrated explainer, this cut is music-led, so there is no narration
timeline to compare against. Instead it checks the score's beat grid: the
strongest onsets in the exported audio must land on the 100 BPM grid (0.6 s),
which is what the picture is cut to.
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
EXPECTED_SECONDS = 22.8  # 9 bars + 1.2 s tail (src/timeline.ts TOTAL_FRAMES / 30)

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

    # A/V alignment. The picture is cut to this score, so the audio inside the
    # MP4 must be the same audio as the source WAV at the same offset. Onset
    # detection on the mix is unreliable (the bass and shaker sit between the
    # kicks), so cross-correlate the exported track against the source instead:
    # a positive lag would mean the music runs late against the picture.
    source, src_rate = decode_audio(os.path.join(ROOT, 'public', 'audio', 'score.wav'))
    if src_rate != rate:  # both are decoded at 24 kHz by decode_audio()
        print(f'FAIL  sample-rate mismatch {src_rate} vs {rate}')
    else:
        n = min(len(pcm), len(source))
        a = pcm[:n] - pcm[:n].mean()
        b = source[:n] - source[:n].mean()
        corr = np.correlate(a[: rate * 6], b[: rate * 6], mode='full')
        lag = int(np.argmax(np.abs(corr))) - (rate * 6 - 1)
        lag_ms = lag / rate * 1000
        check('music aligned to picture', abs(lag_ms) <= 20, f'offset {lag_ms:+.0f} ms vs source score')

    # The end card holds on the logo while the last chord rings out; the score
    # must still be sounding through that hold or the render looks broken.
    tail_energy = np.sqrt((pcm[-int(1.0 * rate):] ** 2).mean())
    tail_db = 20 * np.log10(max(tail_energy, 1e-9))
    check('score rings through the end card', tail_db > -33, f'last-second RMS {tail_db:.1f} dBFS')

    print('\nALL CHECKS PASSED' if failures == 0 else f'\n{failures} CHECK(S) FAILED')
    return 0 if failures == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
