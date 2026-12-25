"""A living face in line, for a cat or a similar animal at any angle, built through points read off a picture.

For the literal level only. Bones and dressed use the skull in skeleton.py, and a real pet usually looks best in dots (dotwork.py).

    marks = dict(crown=(660, 440), cheeks=((450, 690), (985, 670)), chin=(772, 850), nose=(738, 592),
                 ears=[((445, 590), (390, 415), (522, 495)), ((788, 440), (866, 338), (872, 485))],
                 eyes=[((530, 566), (636, 575), 0.6), ((857, 518), (785, 530), 0.8)],
                 mouth=((672, 790), (832, 742)), gape=0.8, tongue=True, markings=[[(640, 520), (600, 480), (610, 455)]])

    likeness(s, marks); ink = s.ink(); features(ink, marks)

Every point comes from the picture (see reference.py), so the tilt and the open mouth come along by themselves.

    crown, chin   top of the head and tip of the lower jaw        cheeks   widest points, (left, right) on screen
    nose          the tip                                         ears     (outer base, tip, inner base) for each
    eyes          (outer corner, inner corner, how open 0 to 1)   mouth    its corners, (left, right)
    gape          0 shut, 1 wide open                             markings  a few points along each real dark patch
    beard, whiskers   how many a side, 3 and 3 if left out

Run: python face.py [output folder]  for one cat shouting and one asleep.
"""
import math
import sys
from pathlib import Path

import numpy as np

from cybersigil import *
from levels import smooth

V = lambda p: np.array(p, float)


def _size(m):
    a, b = V(m["cheeks"][0]), V(m["cheeks"][1])
    return float(np.hypot(*(b - a)))


def likeness(s, m):
    """The living face in needles and bows: dome, cheeks, ears, muzzle, mouth, whiskers and beard."""
    top, nose, chin, W = V(m["crown"]), V(m["nose"]), V(m["chin"]), _size(m)
    L, R = V(m["cheeks"][0]), V(m["cheeks"][1])
    pen, u = W / 45, s.r.uniform
    down = (nose - top) / (np.hypot(*(nose - top)) + 1e-9)
    side = np.array([-down[1], down[0]]) * (1 if np.dot(np.array([-down[1], down[0]]), R - L) > 0 else -1)

    # the dome rises over the brow and is not one stroke: the halves pass each other at the crown
    for cheek, m1 in ((L, -1), (R, 1)):
        rim = cheek * 0.42 + top * 0.58 - down * W * 0.1 + side * m1 * W * 0.13
        s.curve([cheek, cheek * 0.8 + rim * 0.2 + side * m1 * W * 0.03, rim, top, top - side * m1 * W * 0.09 + down * W * 0.015], pen * 1.25, 0.5)
        jaw = chin + side * m1 * W * 0.13 - down * W * 0.03
        hinge = cheek * 0.62 + jaw * 0.38 + side * m1 * W * 0.035
        s.curve([cheek - down * W * 0.03, cheek * 0.85 + hinge * 0.15 + side * m1 * W * 0.02, hinge, hinge * 0.4 + jaw * 0.6], pen, 0.5)
        s.bow(tuple(cheek + down * W * 0.05), tuple(nose * 0.7 + cheek * 0.3 + down * W * 0.02), -0.16 * m1, pen * 0.8, ends=0)
    a = math.atan2(down[1], down[0])
    s.line(*top, a, W * 0.3, float(np.hypot(*(nose - top))) * 0.93, pen * 0.95, 0.12)

    for base, tip, inner in m.get("ears", []):
        base, tip, inner = V(base), V(tip), V(inner)
        p, q = tip - base, inner - base
        turn = 1 if p[0] * q[1] - p[1] * q[0] > 0 else -1
        s.bow(tuple(base), tuple(tip), -0.08 * turn, pen * 0.95, ends=0.1)
        s.bow(tuple(inner), tuple(tip + (base - tip) * 0.06), 0.07 * turn, pen * 0.85, ends=0.1)
        mid = (base + inner) / 2
        s.line(*mid, math.atan2(*(tip - mid)[::-1]), 0, float(np.hypot(*(tip - mid))) * 0.62, pen * 0.7, 0)

    # nose: a short bar and two nostril hooks, never a filled triangle
    n = W * 0.075
    s.bow(tuple(nose - side * n), tuple(nose + side * n), 0.16, pen * 0.75, ends=0)
    for m1 in (-1, 1):
        x, y = nose + side * m1 * n * 0.95
        s.hook(x, y, a - m1 * 0.35, W * 0.036, pen * 0.6, m1, 3.6)

    (l, r), gape = (V(p) for p in m["mouth"]), m.get("gape", 0)
    lip = nose + down * W * 0.115
    s.line(*nose, a, 0, W * 0.11, pen * 0.6, 0)
    for corner, m1 in ((l, -1), (r, 1)):  # the upper lip hangs in two bows and runs past the corners
        s.bow(tuple(lip), tuple(corner + side * m1 * W * 0.03 - down * W * 0.012 * (1 - gape)), (0.3 if gape > 0.25 else 0.18) * m1, pen * 0.85, ends=0)
    if gape > 0.25:  # an open mouth is a jaw swinging from its corners
        low = chin - down * W * 0.05
        for corner, m1 in ((l, -1), (r, 1)):  # two halves that cross at the chin, like the bones they are
            s.curve([corner - down * W * 0.035 + side * m1 * W * 0.012, corner * 0.5 + low * 0.5 + side * m1 * W * 0.012, low * 0.9 + corner * 0.1 + down * W * 0.004, low - side * m1 * W * 0.045 + down * W * 0.012], pen * 0.95, 0.5)
        if m.get("tongue"):
            root = lip * 0.55 + low * 0.45
            s.bow(tuple(root - side * W * 0.05), tuple(low - side * W * 0.005 - down * W * 0.03), 0.24, pen * 0.5, ends=0)
            s.bow(tuple(root + side * W * 0.05), tuple(low + side * W * 0.012 - down * W * 0.03), -0.24, pen * 0.5, ends=0)
            s.line(*root, a, W * 0.02, float(np.hypot(*(low - root))) * 0.6, pen * 0.45, 0)
    else:
        s.bow(tuple(chin - side * W * 0.11 - down * W * 0.04), tuple(chin + side * W * 0.11 - down * W * 0.04), 0.2, pen * 0.7, ends=0)

    for m1 in (-1, 1):
        for i in range(m.get("whiskers", 3)):
            x, y = nose + down * W * (0.05 + 0.028 * i) + side * m1 * W * 0.17
            s.line(x, y, math.atan2(*(side * m1)[::-1]) + m1 * (-0.17 + 0.15 * i), W * 0.015, W * (0.5 - 0.035 * i) * u(0.92, 1.08), pen * 0.45, 0.12)
        k = m.get("beard", 3)
        cheek = L if m1 < 0 else R
        for i in range(k):
            t = 0.42 + 0.4 * i / max(1, k - 1)
            p = cheek * (1 - t) + (chin + side * m1 * W * 0.12) * t + side * m1 * W * 0.03
            d = a - m1 * (0.62 - 0.4 * i / max(1, k - 1))
            l1 = W * (0.24 - 0.045 * i) * u(0.9, 1.1)
            s.blade(tuple(p), (p[0] + math.cos(d) * l1, p[1] + math.sin(d) * l1), 0.16, pen * 0.55, 0.08 * m1)


def features(ink, m):
    """Eyes and markings for a likeness, on finished ink."""
    W = _size(m)
    for outer, inner, wide in m["eyes"]:
        o, i = V(outer), V(inner)
        d = i - o
        l = float(np.hypot(*d))
        d /= l
        n = np.array([-d[1], d[0]])
        n = n if np.dot(n, V(m["chin"]) - V(m["crown"])) > 0 else -n  # towards the chin
        c = (o + i) / 2
        if wide < 0.3:  # shut or squinting: one dark needle
            P = smooth([tuple(o - d * l * 0.06), tuple(c - n * l * 0.06), tuple(i + d * l * 0.08 + n * l * 0.05)])
            ink.stroke(P, [0.5 + W * 0.03 * math.sin(PI * (q + 0.5) / len(P)) ** 0.8 for q in range(len(P))])
            continue
        # open: a brow that weighs on it, a broken socket below, and an upright thorn for a pupil
        h = l * (0.16 + 0.24 * wide)
        brow = smooth([tuple(o - d * l * 0.3 - n * h * 0.25), tuple(o + d * l * 0.12 - n * h * 0.95), tuple(c + d * l * 0.05 - n * h * 1.12), tuple(i + d * l * 0.2 + n * h * 0.55)])
        ink.fill(brow + [tuple(c + n * h * 1.15)], 0)
        ink.stroke(brow, [0.6 + W * 0.021 * math.sin(PI * ((q + 0.5) / len(brow)) ** 0.8) ** 1.1 for q in range(len(brow))])
        ink.suggest(smooth([tuple(o + n * h * 0.1), tuple(o + d * l * 0.28 + n * h * 0.95), tuple(i - d * l * 0.25 + n * h * 1.0), tuple(i + n * h * 0.35)]), 2, W * 0.004, W * 0.0042, 0.6)
        pupil = [tuple(c - n * h * (1.0 - 1.95 * t)) for t in np.linspace(0, 1, 22)]
        ink.stroke(pupil, [0.5 + l * (0.17 - 0.05 * wide) * math.sin(PI * (q + 0.5) / 22) ** 1.3 for q in range(22)])
    for path in m.get("markings", []):  # solid thorns, heavy where they start
        P = smooth(path)
        ink.stroke(P, [0.5 + W * 0.034 * math.sin(PI * ((q + 0.4) / len(P)) ** 0.72) for q in range(len(P))])


SHOUTING = dict(crown=(560, 330), cheeks=((330, 590), (800, 560)), chin=(598, 830), nose=(580, 545),
                ears=[((335, 470), (270, 250), (440, 375)), ((690, 350), (800, 190), (785, 450))],
                eyes=[((400, 490), (500, 512), 0.7), ((740, 470), (650, 498), 0.7)], mouth=((490, 690), (690, 676)), gape=0.9, tongue=True,
                markings=[[(520, 440), (500, 400), (512, 362)], [(470, 446), (446, 416), (450, 388)], [(610, 432), (622, 392), (610, 356)]])
ASLEEP = dict(crown=(530, 370), cheeks=((330, 610), (790, 640)), chin=(548, 800), nose=(545, 640),
              ears=[((335, 500), (300, 270), (450, 392)), ((640, 398), (800, 290), (780, 520))],
              eyes=[((400, 566), (490, 590), 0), ((705, 580), (610, 596), 0)], mouth=((470, 724), (628, 730)), gape=0,
              markings=[[(640, 500), (618, 462), (626, 426)], [(686, 520), (670, 484), (682, 452)]])

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, m in {"shouting": SHOUTING, "asleep": ASLEEP}.items():
        s = Sigil(1120, 1080, 4)
        likeness(s, m)
        ink = s.ink()
        features(ink, m)
        ink.svg(out / f"likeness-{name}.svg", ink=BLACK)
        ink.png(out / f"likeness-{name}.png", ink="#12100e", paper="#ece8dc")
