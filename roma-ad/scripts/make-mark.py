#!/usr/bin/env python3
"""Key the ROMA mark off its black studio background -> public/img/roma-mark.png.

Source: pta-eats/public/roma-logo.jpg (the live site's logo). The original is
the badge on a near-black field, so luminance becomes alpha; the result is a
transparent PNG that composites on any brand surface.

    python3 scripts/make-mark.py [path/to/roma-logo.jpg]
"""
import sys

import numpy as np
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else 'roma-logo.jpg'
OUT = 'public/img/roma-mark.png'
# Badge bounds in the 1024x1024 source (measured; 8px margin added).
BOX = (246, 137, 779, 882)
FLOOR, SPAN = 14.0, 40.0


def main() -> None:
    src = Image.open(SRC).convert('RGB')
    rgb = np.asarray(src).astype(np.float32)
    alpha = np.clip((rgb.max(axis=2) - FLOOR) / SPAN, 0, 1)

    x0, y0, x1, y1 = BOX
    crop, ac = rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1]
    h, w = ac.shape

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(crop, 0, 255).astype(np.uint8)
    rgba[..., 3] = (ac * 255).astype(np.uint8)
    mark = Image.fromarray(rgba, 'RGBA')

    side = max(w, h) + 24
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.paste(mark, ((side - w) // 2, (side - h) // 2))
    canvas.resize((768, 768), Image.LANCZOS).save(OUT)
    print(f'wrote {OUT} (768x768 RGBA)')


if __name__ == '__main__':
    main()
