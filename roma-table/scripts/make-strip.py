#!/usr/bin/env python3
"""Join the four tabletop plates into one continuous surface for the camera.

    python3 scripts/make-strip.py

The film is a single 28-second move, so the camera needs a continuous strip
rather than four separate photographs. Each plate was generated on the same dark
teak with the same low left-raking light; this script matches their level and
colour, joins them with a feathered overlap, and places a soft dark line at each
join so the seam reads as a plank joint instead of an error.

One caveat worth knowing if the plates are ever regenerated: `pan-b` comes with
a hot window reflection and a dark frame edge in its left 165 px. It has to be
cropped off, or the join produces a bright vertical band across the wood.
"""
import os

import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
IMG = os.path.join(ROOT, 'public', 'img')

W, H = 1408, 768
OVER = 70        # width of the feathered overlap between plates
SEAM_MARGIN = 165  # burnt-in light leak on the left of pan-b

# Where each plate begins, expressed as a crop of its left edge.
CROPS = {'a': 0, 'b': SEAM_MARGIN, 'c': 0, 'd': 0}


def load(key: str) -> Image.Image:
    im = Image.open(os.path.join(IMG, f'pan-{key}.jpg')).convert('RGB')
    crop = CROPS[key]
    if crop:
        im = im.crop((crop, 0, im.size[0], im.size[1]))
    return im.resize((W, H), Image.LANCZOS)


def match(im: Image.Image, ref: np.ndarray) -> Image.Image:
    """Match a plate's level and colour to the first plate.

    Bare wood is the darkest large region in every plate, so the darkest 40% of
    pixels is a stable proxy for 'the table' and can be used to balance them
    without touching the food.
    """
    a = np.asarray(im, dtype=np.float32)
    r = ref.reshape(-1, 3)
    m = r.mean(1)
    ref_dark = r[m < np.percentile(m, 40)].mean(0)

    y = a.reshape(-1, 3)
    m2 = y.mean(1)
    dark = y[m2 < np.percentile(m2, 40)].mean(0)

    gain = np.clip(ref_dark / np.maximum(dark, 1e-3), 0.7, 1.4)
    return Image.fromarray(np.clip(a * gain, 0, 255).astype(np.uint8))


def join(left: Image.Image, right: Image.Image) -> Image.Image:
    lw, lh = left.size
    rw = right.size[0]
    out = Image.new('RGB', (lw + rw - OVER, lh))
    out.paste(left, (0, 0))
    t = np.arange(OVER) / (OVER - 1)
    t = t * t * (3 - 2 * t)  # smoothstep
    row = np.concatenate([t * 255, np.full(rw - OVER, 255.0)])
    mask = Image.fromarray(row.astype(np.uint8)[None, :].repeat(lh, axis=0), mode='L')
    out.paste(right, (lw - OVER, 0), mask)
    return out


def main() -> None:
    plates = [load(k) for k in 'abcd']
    ref = np.asarray(plates[0], dtype=np.float32)
    plates = [plates[0]] + [match(p, ref) for p in plates[1:]]

    strip = plates[0]
    seams = []
    for p in plates[1:]:
        seams.append(strip.size[0] - OVER // 2)
        strip = join(strip, p)

    a = np.asarray(strip, dtype=np.float32)

    # plank joint: a soft, narrow dark line at each seam
    for sx in seams:
        for dx in range(-7, 8):
            a[:, sx + dx] *= 1 - np.exp(-(dx ** 2) / 18.0) * 0.42

    # one grade across the whole strip, so the joins stop being findable
    a = a * 0.96 * np.array([1.03, 0.99, 0.93], np.float32) + 7
    strip = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    strip = strip.filter(ImageFilter.UnsharpMask(radius=2, percent=45, threshold=3))

    out = os.path.join(IMG, 'table-strip.jpg')
    strip.save(out, quality=92)
    print(f'strip {strip.size[0]}x{strip.size[1]}  {os.path.getsize(out) // 1024} KB')
    print(f'seams at {seams}')
    print('remember to update STRIP_W in src/timeline.ts if the size changed')


if __name__ == '__main__':
    main()
