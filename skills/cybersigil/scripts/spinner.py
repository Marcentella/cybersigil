"""A thorny loading spinner as one self-contained SVG.

    open("spinner.svg", "w").write(spinner(40))

Under 48 pixels it draws a solid silhouette with fewer thorns, because broken lines turn grey there.
Run: python spinner.py [output folder]
"""
import math
import random
import sys
from pathlib import Path

import cv2
import numpy as np

from cybersigil import *


def _radii(mask, scale, c):
    y, x = np.where(mask > 127)
    d = np.hypot(x / scale - c, y / scale - c)
    return float(d.min()), float(d.max())


def spinner(size=64, seed=4, color=BONE, seconds=1.8, label="Loading"):
    """SVG text for a spinner shown at `size` pixels. Set the CSS variable --sigil to recolour it."""
    small, pen = size < 48, 1.5 if size >= 130 else 2.4
    W, c, r = 560, 280, random.Random(seed)
    ring = Sigil(W, W, seed, melt=1.8 if small else 2.4)
    n, R, sweep = 90, 172, 4.9
    P = [(c + R * math.cos(-0.6 + sweep * t), c + R * math.sin(-0.6 + sweep * t)) for t in np.linspace(0, 1, n)]
    ring.add(P, [(27 if small else 24 if pen > 2 else 17) * (0.06 + t ** 0.75 * (1 - t ** 9)) for t in np.linspace(0, 1, n)])
    count = 6 if small else 8 if pen > 2 else 11
    for i in range(count):  # thorns lean back against the turn
        t = (i + 0.6 + r.uniform(-0.2, 0.2)) / count
        a = -0.6 + sweep * t
        ring.line(c + R * math.cos(a), c + R * math.sin(a), a - r.uniform(0.35, 0.75), 22, (44 if small else 34) + 34 * t * r.uniform(0.6, 1), 15 if small else 12 if pen > 2 else 9, 0)
    if not small:
        ring.dress(P, 70, (10, 22), 6, skip=0.2)
    star = Sigil(W, W, seed + 1, melt=1.8)
    for a, l, w in ((-1.2, 104, 26 if small else 20), (-1.2 + PI / 2, 50, 21 if small else 15)):
        star.line(c, c, a, l, l, w, 0)
    if small:
        ring.tips, star.tips = [], []
    A, B = (ring.solid(2, 1.0), star.solid(2, 1.0)) if small else (ring.ink(weight=pen, gaps=0.5), star.ink(weight=pen, gaps=0.4))
    k = c * 2
    hole, reach, outside = _radii(A.mask, 2, c)[0], _radii(B.mask, 2, c)[1], _radii(A.mask, 2, c)[1]
    if reach > hole - 10:  # the star must clear the ring at every angle
        M = cv2.getRotationMatrix2D((k, k), 0, (hole - 10) / reach)
        B.mask = cv2.warpAffine(B.mask, M, B.mask.shape[::-1], flags=cv2.INTER_AREA)
    m = outside + 6
    detail = 0.6 if small else 0.25
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{(c - m) * 10:.0f} {(c - m) * 10:.0f} {m * 20:.0f} {m * 20:.0f}" width="{size}" height="{size}" role="img" aria-label="{label}"><style>'
            f'.cs-a,.cs-b{{fill:var(--sigil,{color});fill-rule:evenodd;transform-origin:{c * 10}px {c * 10}px;animation:cs-turn {seconds}s linear infinite}}'
            f'.cs-b{{animation-duration:{seconds * 3}s;animation-direction:reverse}}@keyframes cs-turn{{to{{transform:rotate(360deg)}}}}@keyframes cs-fade{{to{{opacity:.4}}}}'
            f'@media (prefers-reduced-motion:reduce){{.cs-a,.cs-b{{animation:cs-fade 1.6s ease-in-out infinite alternate}}}}</style>'
            f'<path class="cs-a" d="{A.path(detail)}"/><path class="cs-b" d="{B.path(detail)}"/></svg>')


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for size in (32, 64, 160):
        (out / f"spinner-{size}.svg").write_text(spinner(size), encoding="utf-8")
