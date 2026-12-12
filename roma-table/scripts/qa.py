#!/usr/bin/env python3
"""Pre-publish QA for the exported tabletop film — container, video, dynamics.

    python3 scripts/qa.py out/roma-table.mp4

This cut differs from the others in three ways worth checking explicitly:

* it is the only 16:9 film in the set, so the aspect check matters;
* it has exactly *two* spoken lines, at fixed frames, and the score carries the
  rest — so we check both land where the timeline says;
* it is one continuous camera move, so the picture must never go black in the
  middle: a hole there would mean a camera position escaped the strip.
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
EXPECTED_SECONDS = 28.8  # 864 frames
# Scheduled placement in src/Film.tsx. Each line must land close enough to its
# on-screen text that the words and the voice feel like one gesture; a full
# second apart reads as a mistake.
VO = (
    ('vo-1', 69 / FPS, 'Everything on this table started somewhere else.'),
    ('vo-2', 636 / FPS, "All that's left is to sit down."),
)
VO_TOLERANCE = 0.25  # seconds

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


def decode_audio(path: str):
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, 'a.wav')
        subprocess.run(
            [FFMPEG, '-v', 'error', '-y', '-i', path, '-vn', '-ac', '1', '-ar', '24000',
             '-f', 'wav', wav],
            capture_output=True, env=env(), check=True,
        )
        with wave.open(wav) as w:
            rate = w.getframerate()
            data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return data, rate


def frame_luma(path: str, at: float) -> float:
    """Mean luma of one frame.

    The bundled compositor ffmpeg is trimmed — no rawvideo muxer and no
    rawvideo decoder — so this writes a PNG and decodes it with PIL instead.
    """
    from PIL import Image

    with tempfile.TemporaryDirectory() as tmp:
        png = os.path.join(tmp, 'f.png')
        subprocess.run(
            [FFMPEG, '-v', 'error', '-y', '-i', path, '-ss', str(at), '-frames:v', '1',
             '-vf', 'scale=64:36', '-f', 'image2', png],
            capture_output=True, env=env(), check=True,
        )
        if not os.path.exists(png):
            return -1.0
        return float(np.asarray(Image.open(png).convert('L'), dtype=np.float32).mean())


def locate_voice(film: np.ndarray, ref_path: str, expected: float, window=2.0):
    """Find where a voice line actually sits, by correlating against its own wav.

    Loudness thresholds do not work on this film: the marimba and guitar sit
    within a couple of dB of the voice, so an energy detector fires on the
    score instead of the narration. Normalised cross-correlation against the
    reference recording is unambiguous.
    """
    with wave.open(ref_path) as w:
        rate = w.getframerate()
        ref = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # trim to the spoken part so the silence does not drag the correlation
    idx = np.where(np.abs(ref) > 10 ** (-40 / 20))[0]
    ref = ref[idx[0]:idx[-1] + 1]
    ref = ref - ref.mean()
    ref /= np.linalg.norm(ref) + 1e-12

    # The generated wavs open with 250-310 ms of silence, and src/Film.tsx trims
    # exactly that much with trimBefore — so the file start is *already* the
    # moment of speech and the lead-in must not be added back. Adding it was a
    # bug that made two correctly-timed lines look 300 ms late.
    lead = 0.0

    lo = max(0, int((expected - window) * rate))
    hi = min(len(film) - len(ref), int((expected + window) * rate))
    best_c, best_t = -2.0, -1.0
    for off in range(lo, hi, 4):
        seg = film[off:off + len(ref)].copy()
        seg -= seg.mean()
        n = np.linalg.norm(seg)
        if n < 1e-9:
            continue
        c = float(np.dot(seg, ref) / n)
        if c > best_c:
            best_c, best_t = c, off / rate
    return best_t, best_c, idx[0] / rate


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('file', nargs='?', default=os.path.join(ROOT, 'out', 'roma-table.mp4'))
    args = ap.parse_args()

    if not os.path.exists(args.file):
        print(f'FAIL  {args.file} does not exist')
        return 1

    info = probe(args.file)
    video = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    sound = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    duration = float(info['format']['duration'])

    check('video stream', video is not None, video and video['codec_name'])
    check('audio stream', sound is not None, sound and sound['codec_name'])
    check('H.264', bool(video and video['codec_name'] == 'h264'), video and video['codec_name'])
    check('AAC', bool(sound and sound['codec_name'] == 'aac'), sound and sound['codec_name'])
    check('1920x1080 (16:9)', bool(video and video['width'] == 1920 and video['height'] == 1080),
          f"{video['width']}x{video['height']}" if video else '')
    check('30 fps', bool(video and video['r_frame_rate'] == '30/1'), video and video['r_frame_rate'])
    check('duration matches timeline', abs(duration - EXPECTED_SECONDS) < 1.0,
          f'{duration:.2f}s vs {EXPECTED_SECONDS:.2f}s expected')

    pcm, rate = decode_audio(args.file)
    peak = float(np.abs(pcm).max())
    rms = float(np.sqrt((pcm ** 2).mean()))
    rms_db = 20 * np.log10(max(rms, 1e-9))
    peak_db = 20 * np.log10(max(peak, 1e-9))
    check('audio not silent', rms_db > -38, f'RMS {rms_db:.1f} dBFS')
    check('mix not squashed', rms_db < -14, f'RMS {rms_db:.1f} dBFS')
    check('audio not clipping', peak_db < -0.5, f'peak {peak_db:.1f} dBFS')

    # Both spoken lines must be present, and close to their on-screen text.
    for name, expected, text in VO:
        ref = os.path.join(ROOT, 'public', 'audio', f'{name}.wav')
        if not os.path.exists(ref):
            check(f'{name} reference exists', False, ref)
            continue
        at, corr, lead = locate_voice(pcm, ref, expected)
        check(f'"{text[:34]}..." is present', corr > 0.3,
              f'r={corr:.2f}, speech at {at:.2f}s')
        check(f'  and lands on its text ({expected:.2f}s)', abs(at - expected) <= VO_TOLERANCE,
              f'speaks at {at:.2f}s vs {expected:.2f}s ({1000 * (at - expected):+.0f} ms)')

    # Picture must be lit all the way through: no black hole from a camera
    # position that ran off the end of the strip.
    samples = [duration * f for f in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85, 0.95)]
    lumas = [(t, frame_luma(args.file, t)) for t in samples]
    check('picture never goes black', all(v > 6 for _, v in lumas),
          ', '.join(f'{t:.1f}s={v:.0f}' for t, v in lumas))

    tail = np.sqrt((pcm[-int(1.0 * rate):] ** 2).mean())
    check('score rings through the sign-off', tail > 0.004,
          f'last-second RMS {20 * np.log10(max(tail, 1e-9)):.1f} dBFS')

    print('\nALL CHECKS PASSED' if failures == 0 else f'\n{failures} CHECK(S) FAILED')
    return 0 if failures == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
