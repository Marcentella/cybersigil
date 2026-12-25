"""An animal at the bones and dressed levels: construction first, then bones, then one pen over everything.

    s = Sigil(1100, 1400, 7, melt=2.3)
    s.arc(...); s.curve(...)              # 1 half circles and curves that run through the joints, never around the body
    head = skull(s, marks); chain(s, neck); ribs(s, ...); bone(s, a, b); paw(s, wrist, toes)      # 2 bones
    ink = s.ink(gaps=0.72, weight=0.85)   # 3 linework
    hollow(ink, head)                     # dark sockets, last

There is no step 4. Don't sketch the animal's outline afterwards: if the pieces float, add a half circle through two joints.

    marks = dict(crown=(540, 235), cheeks=((385, 448), (742, 412)), nose=(566, 452),
                 ears=[((392, 360), (352, 215), (470, 262)), ((722, 330), (728, 180), (622, 245))])

crown is the top of the head, cheeks its widest points (left, right on screen), nose the tip, and ears are (outer base, tip, inner base).
Read them off the photo yourself (see reference.py). The tilt and the squeezed far side come along by themselves.

Run: python skeleton.py [output folder]  for one seated cat, bones and dressed.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

from cybersigil import *
from levels import smooth


def pull(s, points, width, peak=0.4):
    """One long stroke that swells early and thins for the rest of its way. Returns its points."""
    P = np.array(smooth(points))
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    t = d / d[-1]
    up, down = np.sin(np.clip(t / peak, 0, 1) * PI / 2) ** 0.8, np.clip(np.cos(np.clip((t - peak) / (1 - peak), 0, 1) * PI / 2), 0, 1) ** 1.25
    s.add(P, np.where(t < peak, up, down) * width + 0.35)
    return P


def head_frame(marks):
    """Turns head coordinates into sheet positions. x: 0 is the middle, 0.5 a cheek. y: 0 the crown, 0.66 the nose."""
    top, nose = np.array(marks["crown"], float), np.array(marks["nose"], float)
    a, b = (np.array(p, float) for p in marks["cheeks"])
    down = (nose - top) / (np.hypot(*(nose - top)) + 1e-9)
    side = np.array([-down[1], down[0]])
    side = side if np.dot(side, b - a) > 0 else -side
    wide = float(np.hypot(*(b - a)))
    tall = max(np.hypot(*(nose - top)) / 0.66, wide * 0.86)
    half = np.array([abs(np.dot(a - nose, side)), abs(np.dot(b - nose, side))])
    half = half.mean() * (half / half.mean()) ** 0.7 * 2
    return lambda x, y, m: tuple(nose + down * (y - 0.66) * tall + side * m * x * half[0 if m < 0 else 1]), wide


def skull(s, marks, pen=1.0):
    """A calm cat skull: brow and cheekbone in one pull each, a short round muzzle, two small fangs, and no jaw.

    A jaw full of teeth is what makes a skull frightening. Leaving it out is what keeps this one gentle.
    Returns what hollow() needs.
    """
    f, wide = head_frame(marks)
    for m in (-1, 1):
        for P, w, peak in (
            ([(0.045, 0.67), (0.078, 0.53), (0.088, 0.40), (0.145, 0.295), (0.24, 0.245), (0.325, 0.17), (0.345, 0.06)], 0.018, 0.3),   # brow
            ([(0.095, 0.76), (0.2, 0.685), (0.335, 0.64), (0.435, 0.52), (0.455, 0.35), (0.478, 0.235)], 0.019, 0.42),                 # cheekbone
            ([(0.30, 0.225), (0.385, 0.31), (0.405, 0.44), (0.35, 0.56)], 0.013, 0.45),                                                # back of the socket
            ([(0.095, 0.56), (0.15, 0.635), (0.24, 0.655), (0.32, 0.61)], 0.012, 0.45),                                                # its floor
            ([(0.105, 0.70), (0.142, 0.765), (0.135, 0.835), (0.075, 0.862), (0.012, 0.83), (-0.004, 0.775)], 0.015, 0.45),            # muzzle
            ([(0.088, 0.845), (0.094, 0.885), (0.08, 0.935)], 0.017, 0.45)):                                                           # one fang
            pull(s, [f(x, y, m) for x, y in P], max(w * wide, 2.2) * pen, peak)
    return f, wide


def hollow(ink, head):
    """Dark, empty sockets and the nose hole, on finished ink. No pupils, no rings inside: both turn into staring eyes."""
    f, wide = head
    r = ink.r
    for m in (-1, 1):
        P = np.array([f(0.243 + 0.128 * math.cos(a) + 0.012 * math.sin(2 * a), 0.452 + 0.15 * math.sin(a), m) for a in np.linspace(0, 2 * PI, 60)])
        c = P.mean(0)
        ink.fill(c + (P - c) * 0.93)
        for _ in range(46):                                           # frayed where the bone starts
            i, n = r.randint(0, 59), r.randint(4, 10)
            ink.stroke(c + (P[np.arange(i, i + n) % 60] - c) * r.uniform(0.92, 1.03), np.sin(np.linspace(0.05, PI - 0.05, n)) * wide / 190 + 0.3)
        for _ in range(15):                                           # a little light raked across the floor, all one way
            x = c + (P[r.randint(8, 24)] - c) * r.uniform(0.45, 0.86)
            a, n = r.gauss(0.35, 0.08), wide / 430 * r.uniform(8, 24)
            u = np.array([math.cos(a), math.sin(a)])
            ink.stroke([x - u * n / 2, x - u * n / 6, x + u * n / 6, x + u * n / 2], [0.2, 1.5, 1.3, 0.2], 0)
        ink.fill(smooth([f(x, y, m) for x, y in ((-0.002, 0.735), (0.03, 0.708), (0.044, 0.68), (0.026, 0.654), (-0.002, 0.666))], True))


def ears(s, marks, width=7):
    """Two open strokes an ear. Ears aren't bone, so they come from the marks and not from the skull. Keep them thin."""
    for k, (base, tip, inner) in enumerate(marks.get("ears", [])):
        m = -1 if k == 0 else 1
        s.bow(base, tip, 0.08 * -m, width, ends=0.05)
        s.bow(inner, tip, -0.06 * -m, width * 0.7, ends=0.05)


def chain(s, points, count=9, size=26, seed=3, spike=0.8):
    """Vertebrae: uneven little crossbars on a thread, for a neck, back or tail. spike 0 leaves the thorns off."""
    r, P = random.Random(seed), pull(s, points, 3.2, 0.5)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for i in range(count):
        t = (i + 0.5 + r.uniform(-0.14, 0.14)) / count
        j = min(len(P) - 2, max(1, int(np.searchsorted(d, t * d[-1]))))
        v = P[j + 1] - P[j - 1]
        h, z = math.atan2(v[1], v[0]), size * (1 - 0.5 * t) * r.uniform(0.8, 1.2)
        s.line(*P[j], h + PI / 2 + r.uniform(-0.12, 0.12), z * 0.55, z * 0.55, z * 0.42, 0)
        if spike:
            s.line(*P[j], h - PI / 2 + 0.35, 0, z * r.uniform(0.8, 1.5) * spike, z * 0.28, 0.05)
    return P


def bone(s, a, b, width=11, bend=0.05):
    """A limb bone with a small open joint at each end."""
    s.bow(a, b, bend, width, ends=0.35)
    h = math.atan2(b[1] - a[1], b[0] - a[0])
    for p, o in ((a, PI), (b, 0)):
        s.arc(p[0], p[1], width * 0.95, h + o - 1.7, h + o + 1.9, width * 0.38, 0.2)


def ribs(s, top, bottom, width, left=4, right=3):
    """A deep, narrow keel, as cats have. Wide flat ribs read as a person's chest. The sides never match."""
    (x0, y0), (x1, y1) = top, bottom
    tall, r = y1 - y0, s.r
    s.bow(top, bottom, 0.03, 7, ends=0.1)
    for m, n in ((-1, left), (1, right)):
        for i in range(n):
            t = (i + 0.35 + (0.25 if m > 0 else 0)) / (n + 1.4) + r.uniform(-0.015, 0.015)
            x, y = x0 + (x1 - x0) * t + m * 4, y0 + tall * t
            w = width * (0.62 + 0.75 * math.sin(PI * min(1, 0.2 + t))) * r.uniform(0.92, 1.08) / 2
            s.bow((x, y), (x + m * w, y + tall * r.uniform(0.33, 0.42)), -m * r.uniform(0.27, 0.36), 6.2, ends=0.1)


def paw(s, wrist, toes, width=9, claw=26, gap=19):
    """Long bones side by side, short toes and small curved claws. Bones that fan out from one point read as a human hand."""
    a0, T = np.array(wrist, float), np.array(toes, float)
    d0 = T.mean(0) - a0
    u = np.array([-d0[1], d0[0]]) / (np.hypot(*d0) + 1e-9)
    u = u if np.dot(u, T[-1] - T[0]) > 0 else -u
    for k, b in enumerate(T):
        q = k - (len(T) - 1) / 2
        a, m1 = a0 + u * q * gap, 1 if q > 0 else -1
        m = a * 0.36 + b * 0.64 + u * q * 2
        d = (b - m) / (np.hypot(*(b - m)) + 1e-9)
        s.bow(tuple(a), tuple(m), -0.03 * q, width, ends=0.45)
        s.arc(*(m + d * width * 0.8), width * 0.85, 0, 5.2, width * 0.4, 0.1)
        s.bow(tuple(m + d * width * 1.9), tuple(b), 0.16 * m1, width * 0.8, ends=0.3)
        s.hook(*b, math.atan2(d[1], d[0]), claw * s.r.uniform(0.42, 0.55), width * 0.55, -m1, 1.5)


MARKS = dict(crown=(540, 235), cheeks=((385, 448), (742, 412)), nose=(566, 452),
             ears=[((392, 360), (352, 215), (470, 262)), ((722, 330), (728, 180), (622, 245))])


def cat(level="bones", seed=7):
    """A seated cat with one paw up. Dressed is the same bones and the same half circles, with more sigil on the joints."""
    if level not in ("bones", "dressed"):
        raise ValueError("level must be bones or dressed")
    rich = level == "dressed"
    s, r = Sigil(1180, 1500, seed, melt=2.3), random.Random(seed)
    A = lambda x, y, *a: s.arc(x, y, *a)
    # 1 construction: unequal half circles and one long curve, each passing through joints
    bowl = A(575, 520, 218, 0.3, 2.9, 10, 0.07, 0.9)                  # shoulder to shoulder, across the ribs
    A(438, 842, 74, 1.1, 4.5, 8, 0.22)                                # the elbow turns inside this one
    A(585, 1100, 170, 3.5, 5.95, 9, 0.1)                             # over the hips
    long = s.curve([(905, 812), (1010, 760), (1032, 620), (930, 560), (848, 690)], 8)    # tail tip to the raised wrist
    s.line(575, 1150, DOWN, 30, 170, 8, 0.12)
    A(575, 1262, 42, 0.1, 3.1, 6, 0.2)
    s.hook(*bowl[int(len(bowl) * 0.84)], 2.4, 20, 5, -1)
    s.hook(*long[int(len(long) * 0.36)], -0.4, 30, 6, 1)
    s.line(*long[int(len(long) * 0.6)], -0.9, 30, 58, 6, 0.12)
    # 2 bones
    head = skull(s, MARKS)
    ears(s, MARKS, 6)
    chain(s, [(568, 540), (582, 588), (576, 634), (572, 672)], 4, 30, 5, 0)
    ribs(s, (572, 676), (580, 930), 138)
    for m, x in ((-1, 508), (1, 640)):                                # narrow shoulder blades, leaning in
        s.bow((x, 610), (x + m * 48, 736), -0.16 * m, 9, ends=0.1)
        s.bow((x, 610), (x + m * 10, 732), 0.12 * m, 6, ends=0)
    bone(s, (462, 752), (438, 868), 12, 0.06)
    bone(s, (440, 884), (468, 1056), 10, -0.04)
    bone(s, (456, 896), (484, 1050), 6, -0.02)
    paw(s, (478, 1076), [(436, 1150), (464, 1172), (496, 1172), (522, 1148)], 8, 24, 13)
    bone(s, (690, 748), (768, 846), 12, -0.07)
    bone(s, (782, 838), (852, 716), 10, 0.05)
    bone(s, (796, 850), (866, 726), 6, 0.04)
    paw(s, (866, 700), [(832, 622), (862, 604), (896, 610), (922, 636)], 8, 24, 15)
    bone(s, (640, 950), (752, 1040), 12, -0.12)                       # one hind leg is enough
    bone(s, (748, 1056), (662, 1150), 9, -0.05)
    chain(s, [(690, 1128), (790, 1172), (905, 1146), (972, 1040), (958, 910), (905, 812)], 11, 28, 3, 0.8)
    if rich:                                                          # 3 only dressed: the sigil leaves from the joints
        halo = A(552, 420, 285, 2.95, 5.55, 10, 0.05)
        for f, l in ((0.08, 54), (0.22, 104), (0.37, 46), (0.55, 84), (0.7, 50), (0.86, 100)):
            x, y = halo[int(f * len(halo))]
            s.line(x, y, math.atan2(y - 420, x - 552), 14, l, 6, 0.12)
        lift = s.bow((512, 640), (262, 498), 0.24, 8, ends=0)         # what rises off the shoulder blades: long, thin, unequal
        s.hook(*lift[int(len(lift) * 0.6)], 2.2, 25, 5.5, -1)
        s.bow((505, 688), (330, 626), 0.2, 6, ends=0)
        for p, a, z, m in (((438, 876), 2.7, 32, 1), ((776, 850), 0.5, 36, 1), ((752, 1046), 0.2, 26, 1), ((966, 960), 0.4, 24, 1)):
            s.hook(*p, a, z, 6.5, m)
        for x, y, l, w in ((512, 872, 84, 5), (536, 900, 140, 5), (640, 886, 70, 4)):
            s.line(x, y, DOWN + r.uniform(-0.03, 0.03), 8, l, w, 0.15)
        side = A(272, 940, 88, 1.3, 4.6, 8, 0.2)
        s.hook(*side[len(side) // 2], 0.7, 24, 5, 1)
        A(226, 806, 25, 0.4, 5.6, 5, 0.1)
        s.line(*side[int(len(side) * 0.62)], 0.1, 26, 62, 6, 0.12)
        s.line(575, 1206, 0.01, 400, 420, 10, 0.1)                    # the ledge it sits on
        for x, l, w in ((236, 120, 6), (296, 58, 4), (372, 164, 7), (748, 74, 5), (858, 150, 6), (934, 66, 4)):
            s.line(x, 1206, DOWN, 12, l, w, 0.15)
        s.cross(575, 1262, 0, 56, 7)
        s.chains += [(330, 1216, DOWN, 118), (896, 1216, DOWN, 126)]
    # one pen over all of it, and no outline
    ink = s.ink(gaps=0.72, weight=0.88)
    hollow(ink, head)
    return ink


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for level in ("bones", "dressed"):
        ink = cat(level)
        ink.svg(out / f"cat-{level}.svg", ink=BLACK)
        ink.png(out / f"cat-{level}.png", ink="#12100e", paper="#ece8dc")
