"""One subject at four levels, all grown from the same few lines.

    sign    a handful of needles and bows. A sigil first; the subject is only felt
    bones   its inner skeleton in lines, held together by half circles that run through the joints
    dressed the bones grown into the full sigil: thorns, blades, rings and drops, still nothing but line
    literal its true shape, drawn open with the same broken pen, still caught in a sigil

    crow("bones").svg("crow.svg")

Run: python levels.py [output folder]  for a cross, a lily and a crow at every level.
"""
import math
import sys
from pathlib import Path

import numpy as np

from creature import _lock, _pen, bloom, fluff, flow, marking, tufts, veined

from cybersigil import *

LEVELS = ("sign", "bones", "dressed", "literal")


def _step(level):
    if level not in LEVELS:
        raise ValueError("level must be one of: " + ", ".join(LEVELS))
    return LEVELS.index(level)


def smooth(points, closed=False, n=14):
    """A soft curve through a few points, for outlines you only want to suggest."""
    P = np.asarray(points, float)
    P = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        out += [tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in np.linspace(0, 1, n, endpoint=False)]
    return out if closed else out + [tuple(P[-2])]


def cross(level="bones", seed=3):
    """Two lines. Everything else is the hand trying to find the cross around them."""
    k, s = _step(level), Sigil(800, 1100, seed)
    if k == 3:
        raise ValueError("a cross is already literal: use dressed")
    if k < 2:  # nothing here is straight, and no stroke is trusted alone
        s.bow((388, 120), (418, 900), (0.03, 0.045)[k], 10, 0.01, 0)
        s.bow((168, 408), (640, 366), (-0.05, -0.07)[k], 9, 0.014, 0)
    if k == 1:
        s.bow((432, 190), (376, 800), -0.055, 6, 0.012, 0)
        s.bow((226, 352), (596, 412), 0.085, 6, 0.012, 0)
        s.arc(404, 392, 74, -2.5, 1.7, 7, 0.35)
        s.hook(418, 640, 0.5, 26, 6, -1)
        s.hook(246, 392, -1.9, 22, 6, 1)
    if k == 2:
        s.line(400, 380, DOWN + 0.01, 250, 470, 20, 0.12)
        s.line(400, 380, 0.015, 225, 225, 16, 0.15)
        ring = s.arc(400, 380, 125, -2.7, 3.2, 13, 0.08)
        s.dress(ring, 44, (12, 32), 7)
        for x, y, a in ((400, 175, 0), (215, 380, DOWN), (585, 380, DOWN), (400, 760, 0)):
            s.line(x, y, a, 46, 46, 9, 0.1)
            s.diamond(x, y, a, 22, 10)
        s.drops(ring, 7, 110, 0.55, 0.95)
    ink = s.ink(weight=1.0, gaps=(1.5, 1.3, 1)[k])
    if k < 2:
        o, u = (0.3, 0.5)[k], ink.r.uniform
        for path in ([(352, 150), (386, 235), (374, 345), (300, 352), (190, 334)], [(452, 138), (420, 250), (440, 340), (520, 352), (618, 320)],
                     [(206, 446), (310, 412), (378, 440), (392, 610), (352, 870)], [(612, 426), (500, 410), (430, 446), (424, 640), (470, 862)]):
            ink.suggest(smooth([(x + u(-9, 9), y + u(-9, 9)) for x, y in path]), 1 + 2 * k, 10, 1.1, o)
    return ink


def _petal(cx, cy, angle, length, width, curl, wobble):
    """A petal that turns over: its spine and its two edges, which don't agree."""
    x, y, h, n, spine, edges = cx, cy, angle, 26, [], ([], [])
    for i in range(n + 1):
        t = i / n
        spine.append((x, y))
        full = math.sin(PI * min(1, t ** 0.85 * 1.0)) ** 0.8 * width
        for e, m, q in ((edges[0], 1, 1.0), (edges[1], -1, 0.72)):
            o = m * full * q * (1 + 0.16 * math.sin(t * 9 + wobble * (2 + m)))
            e.append((x - math.sin(h) * o, y + math.cos(h) * o * 0.92))
        x, y, h = x + math.cos(h) * length / n, y + math.sin(h) * length / n, h + curl * (0.2 + 2.4 * t * t) / n
    return spine, edges


def lily(level="bones", seed=6):
    """Seen from the side and past its best: petals curl back, none the same, one half missing."""
    k, s, cx, cy = _step(level), Sigil(1000, 1200, seed), 480, 480
    if k == 3:  # true flowers on a stem that is still a sigil
        stem = s.curve([(520, 330), (560, 560), (490, 800), (520, 1090)], 15, 0.5)
        s.dress(stem, 80, (14, 36), 8)
        s.curve([(500, 760), (400, 690), (330, 640), (290, 590)], 9)
        s.line(520, 330, -0.35, 330, 330, 9, 0.15)
        s.line(520, 600, 0.06, 150, 240, 9, 0.2)
        arch = s.arc(520, 400, 300, -2.9, 0.5, 12, 0.1)
        s.dress(arch, 66, (14, 34), 7)
        s.blade((508, 930), (770, 800), 0.24, 7, -0.14)
        s.cross(512, 940, 0.05, 60, 8)
        s.drops(arch, 5, 120, 0.82, 0.98)
        ink = s.ink()
        bloom(ink, 540, 400, 200, 0.35, 0.86)
        bloom(ink, 285, 600, 116, 1.1, 0.78)
        return ink
    petals = [(-1.72, 330, 50, -0.7), (-0.92, 345, 58, 1.0), (-2.45, 340, 56, -1.3), (-0.18, 300, 44, 1.7), (-3.05, 285, 42, -1.9), (-1.25, 235, 34, 0.4)]
    shapes = [_petal(cx, cy, a, l, w, c, 1.7 * i) for i, (a, l, w, c) in enumerate(petals)]
    pick = lambda P, *f: [P[int(q * (len(P) - 1))] for q in f]
    stem = s.curve([(cx, cy - 6), (cx + 16, 660), (cx - 22, 860), (cx + 10, 1080)], (9, 10, 14)[k], 0.5)
    if k == 0:
        for i in (1, 2, 4):
            s.curve(pick(shapes[i][1][i % 2], 0, 0.3, 0.6, 0.85, 1), 9)
        s.bow((cx - 6, 800), (cx + 165, 690), -0.3, 8, ends=0)
    else:
        for i, (spine, _) in enumerate(shapes):
            s.curve(pick(spine, 0, 0.35, 0.7, 0.92), 7 if k == 1 else 6)
        s.blade((cx - 8, 820), (cx + 190, 690), 0.3, 7, -0.16)
        s.hook(cx - 20, 880, 2.7, 40, 7, 1)
    if k == 2:
        s.dress(stem, 74, (12, 32), 7)
        for i, (spine, edges) in enumerate(shapes):
            for m, e in enumerate(edges):
                if (i, m) != (3, 1):
                    s.curve(pick(e, 0, 0.2, 0.42, 0.64, 0.84, 1), 9 if m == 0 else 7, 0.6)
            (x0, y0), (x, y) = spine[-3], spine[-1]
            a, side = math.atan2(y - y0, x - x0), 1 if petals[i][3] > 0 else -1
            s.hook(x, y, a, 30 + 5 * i % 17, 7, side, 5)
            if i < 5:  # veins leave the spine and run past the edge
                for t, v in ((0.38, 0.55), (0.6, -0.5)):
                    q = spine[int(t * 26)]
                    h = math.atan2(spine[int(t * 26) + 2][1] - q[1], spine[int(t * 26) + 2][0] - q[0])
                    s.line(*q, h + v, 6, s.r.uniform(48, 96), 5, 0.15)
        s.drops(shapes[4][1][1], 5, 105, 0.35, 0.9)
        s.drops(shapes[3][1][0], 4, 90, 0.4, 0.9)
        s.cross(cx - 4, 700, 0.08, 52, 8)
    for i, (a, l) in enumerate(((-2.0, 190), (-1.55, 230), (-1.15, 205), (-0.7, 170))[: 4 if k else 2]):
        end = (cx + math.cos(a) * l, cy + math.sin(a) * l)
        s.bow((cx, cy), end, 0.1 * (1 if i % 2 else -1), 5, ends=0)
        if k:
            s.diamond(*end, a + 1.2, 17, 8)
    ink = s.ink(weight=1.0, gaps=(1.4, 1.3, 1)[k])
    if k < 2:
        for i, (spine, edges) in enumerate(shapes):
            for m, e in enumerate(edges):
                if k or (i + m) % 3 == 0:
                    ink.suggest(e, 1 + k, 9, 1.05, (0.3, 0.45)[k])
    return ink


def _true_crow(s, legs, quill, lie, away):
    """The real bird, drawn the way the lily is: long lines along the form, gathering at one dark shoulder."""
    for x, y, a, l in ((560, 505, 0.36, 560), (745, 240, -0.62, 290), (735, 465, 0.3, 320)):  # bones run past the feathers
        s.line(x, y, a, 60, l, 8, 0.1)
    ring = s.arc(650, 600, 345, 0.95, 3.75, 13, 0.1)
    s.dress(ring, 64, (14, 34), 8)
    s.drops(ring, 8, 110, 0.05, 0.6)
    for L in legs:
        for a, b, w in zip(L, L[1:], (13, 12, 9)):
            s.bow(a, b, 0.05, w)
        x, y = L[-1]
        for a, l in ((2.95, 74), (2.45, 66), (0.2, 50)):
            s.line(x, y, a, 8, l, 9, 0.05)
    ink = s.ink()
    r = ink.r
    for i in range(6):  # tail
        t = i / 5
        veined(ink, 845, 690 - 40 * t, 0.62 - 0.46 * t, 325 - 40 * abs(t - 0.4), 46, 0.06, 7, 4)
    for x, y, a in ((872, 668, 2.05), (842, 668, 2.2)):  # thighs
        veined(ink, x, y, a, 165, 84, 0.25, 9, 3.5)
    for i in range(10):  # wing, from the fingertip in
        t = 1 - i / 9
        veined(ink, *quill(t), lie(t), (235 + 135 * math.sin(PI * (0.2 + 0.6 * t))) * r.uniform(0.92, 1.05), 50, 0.12, 7, 5)
    for i in range(8):
        t = 0.96 - i / 8
        veined(ink, *quill(max(0, t)), lie(t) + 0.06, r.uniform(120, 170), 40, 0.12, 6, 5.5)

    top = smooth([(352, 414), (386, 386), (438, 384), (484, 420), (540, 482), (620, 526), (740, 560), (850, 610), (900, 652)])
    belly = smooth([(356, 474), (400, 498), (430, 548), (468, 622), (540, 700), (640, 748), (760, 746), (850, 706), (900, 664)])
    ink.fill(top + belly[::-1], 0)
    front = smooth([(560, 600), (590, 548), (650, 492), (690, 452), (636, 400), (622, 340), (676, 280), (744, 226)])
    rear = smooth([(740, 640), (770, 560), (790, 500), (786, 452), (742, 400), (700, 350), (730, 300), (776, 246)])
    flow(ink, top, belly, (0.58, 0.15), 40, 5.5, 0.2, 0.45)
    for i in range(9):  # loose feathers break up the flank
        t = r.uniform(0.32, 0.86)
        a, b = top[int(t * (len(top) - 1))], belly[int(t * (len(belly) - 1))]
        f = r.uniform(0.45, 0.85)
        veined(ink, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 0.75 - 0.5 * t + r.uniform(-0.1, 0.1), r.uniform(80, 125), 30, 0.15, 5, 3)
    ink.fill(front + rear[::-1], 0)
    flow(ink, front, rear, (0.22, 0.55), 30, 6.5, 0.3, 0.2)
    for row, (n, lift, l) in enumerate(((7, 12, 165), (7, -22, 135), (6, -58, 105), (4, -92, 78))):  # shoulder feathers climb into the wing
        for i in range(n):
            t = ((i * 3) % n + r.uniform(-0.2, 0.2)) / (n - 1)
            x = 574 + 14 * row + (166 - 20 * row) * t
            veined(ink, x, 592 + lift + 30 * t + r.uniform(-12, 12), 0.8 - 0.5 * t - 0.06 * row + r.uniform(-0.12, 0.12), l * r.uniform(0.85, 1.2), 38 - 3 * row, 0.14, 6, 4.2)
    _pen(ink, top[:int(len(top) * 0.62)], 2.0)
    _pen(ink, belly, 3.0)
    _pen(ink, front[14:], 2.6)
    _pen(ink, rear[40:], 1.6)
    for i in range(15):  # shaggy throat, in long locks
        t = i / 14
        _lock(ink, 386 + 74 * t + r.uniform(-5, 5), 480 + 120 * t, 1.75 - 0.35 * t + r.uniform(-0.15, 0.15), r.uniform(52, 94), r.uniform(3, 5), -0.35)

    tip = (214, 506)
    ridge, mouth, jaw = smooth([(366, 404), (322, 402), (270, 424), (234, 462), tip]), smooth([tip, (250, 482), (310, 474), (372, 472)]), smooth([(372, 474), (326, 494), (282, 500), (246, 492)])
    ink.fill(ridge + mouth, 0)
    ink.fill(jaw + smooth([(246, 492), (310, 480), (372, 474)]), 0)
    flow(ink, ridge[::-1], mouth, (0.95, 0.8), 13, 3.2, 0.45)
    flow(ink, smooth([(246, 492), (310, 480), (372, 474)]), jaw[::-1], (0.95, 0.4), 6, 2.4, 0.4)
    for P, w in ((ridge, 2.8), (mouth, 2.6), (jaw, 2.0)):
        _pen(ink, P, w)
    for i in range(20):  # bristles sweep forward over the beak
        t = r.random()
        _lock(ink, 398 + r.uniform(-10, 24), 398 + 66 * t, PI - 0.1 + 0.25 * t + r.uniform(-0.1, 0.1), r.uniform(40, 90), 2.6, 0.2 - 0.4 * t)
    x, y = 408, 432  # no eyeball and no lids: a dark seed with needles through it
    ink.fill([(x + 17 * math.cos(t), y + 15 * math.sin(t)) for t in np.linspace(0, 2 * PI, 26)], 0)
    ink.dot(x, y, 9.5)
    for a, l in ((0.35, 46), (PI + 0.1, 30), (-1.2, 24), (1.9, 26)):
        ink.whip(x + 6 * math.cos(a), y + 6 * math.sin(a), a, l, 4, 0.15)
    ink.fill([(x - 6, y - 3), (x - 3, y - 6), (x - 1, y - 3)], 0)
    return ink


def crow(level="bones", seed=4):
    """A small dinosaur leaning into a call: wedge skull, spine, ribs, folded legs, a wing of needles."""
    k, s = _step(level), Sigil(1300, 1300, seed)
    skull, hip, shoulder = (398, 440), (850, 655), (610, 560)
    elbow, wrist, finger = (735, 465), (640, 345), (745, 240)
    legs = [[hip, (765, 770), (865, 880), (815, 1010)], [(872, 668), (835, 785), (955, 870), (925, 1010)]]
    breast = smooth([(505, 535), (540, 655), (640, 745), (760, 750), (850, 690)])
    back = smooth([(440, 415), (500, 470), (590, 520), (720, 560), (860, 625)])
    throat = smooth([(405, 482), (450, 540), (500, 590), (545, 665)])
    quill = lambda t: ((elbow[0] + (wrist[0] - elbow[0]) * t * 2, elbow[1] + (wrist[1] - elbow[1]) * t * 2) if t < 0.5 else
                       (wrist[0] + (finger[0] - wrist[0]) * (t * 2 - 1), wrist[1] + (finger[1] - wrist[1]) * (t * 2 - 1)))
    lie = lambda t: 0.3 - 0.9 * t
    away = lambda p, a, l: (p[0] + math.cos(a) * l, p[1] + math.sin(a) * l)

    if k == 3:
        return _true_crow(s, legs, quill, lie, away)
    if k == 0:
        s.line(560, 505, 0.36, 60, 620, 11, 0.06)                     # spine and tail are one needle
        s.bow((585, 515), (185, 492), 0.22, 12)                       # neck, skull and beak are one bow
        s.line(300, 478, PI - 0.16, 120, 70, 7, 0)                    # the lower beak
        s.bow((505, 520), (850, 640), -0.34, 9)                       # breast
        for t, l in ((0.1, 260), (0.55, 330), (1.0, 330)):            # the wing is three strokes
            s.line(*quill(t), lie(t), 60, l, 8, 0.12)
        s.bow(shoulder, wrist, 0.18, 9)
        s.line(830, 650, 1.95, 20, 190, 8, 0)
        s.line(766, 815, 1.1, 24, 190, 8, 0.15)
        s.diamond(386, 450, 0.3, 17, 8)
        s.hook(612, 520, -2.2, 34, 7, 1)
        s.cross(1015, 668, DOWN + 0.36, 34, 6)
    else:
        s.bow((452, 432), (172, 498), 0.24, 15, ends=0.1)             # skull into beak, one heavy hooked bow
        s.bow((420, 470), (196, 486), 0.05, 7, ends=0)                # the mouth
        s.bow((424, 482), (236, 512), -0.1, 9, ends=0)                # lower beak
        s.arc(*skull, 46, -1.2, 2.3, 10, 0.05)
        neck = s.curve([(436, 452), (478, 520), (530, 540), (600, 545)], 13)
        spine = s.bow((590, 545), hip, -0.09, 15)
        s.dress(spine, 52, (13, 32), 7, sides=(-1,))                  # thorns stand along the back
        keel = s.bow((520, 552), (842, 668), 0.36, 9)                 # breastbone
        s.drops(keel, (6, 9)[k - 1], (95, 120)[k - 1], 0.2, (0.7, 0.8)[k - 1])
        s.cross(*hip, 0.3, 40, 7)
        s.line(*shoulder, 2.2, 60, 105, 8, 0.2)
        for x, y, a, z, side in ((*elbow, 0.5, 34, 1), (*wrist, 2.7, 40, 1), (*finger, -1.9, 30, -1), (478, 520, 2.6, 30, 1)):
            s.hook(x, y, a, z, 7, side)
        if k == 1:
            s.arc(392, 440, 20, 0.4, 5.4, 6, 0.3)
        s.diamond(*elbow, 0.6, 24, 11)
        s.diamond(*wrist, -0.7, 22, 10)
        for i in range(6):                                            # ribs
            t = 0.08 + i * 0.14
            x, y = 590 + 260 * t, 543 + 110 * t
            s.bow((x, y), (x - 34 + 14 * i, y + 145 - 14 * i), 0.2, 6)
        s.bow(shoulder, elbow, 0.12, 13)                              # arm
        s.bow(elbow, wrist, 0.1, 11)
        s.bow(elbow, (wrist[0] + 14, wrist[1] + 6), -0.1, 7)
        s.bow(wrist, finger, -0.08, 9)
        for L in legs:
            for a, b, w in zip(L, L[1:], (13, 10, 7)):
                s.bow(a, b, 0.05, w)
            x, y = L[-1]
            for a, l in ((2.95, 74), (2.5, 62), (0.25, 48)):
                s.line(x, y, a, 8, l, 6, 0.1)
            for x, y in L[1:3]:
                s.hook(x, y, 0.3, 14, 5, 1)
        n = 9
        for i in range(n):                                            # a needle for every feather
            t = i / (n - 1)
            l = 225 + 130 * math.sin(PI * (0.2 + 0.6 * t))
            if k == 1:
                s.line(*quill(t), lie(t), 16, l, 6, 0.1)
            else:                                                     # ...grown into a blade
                l *= s.r.uniform(0.86, 1.08)
                s.blade(quill(t), away(quill(t), lie(t), l), 0.13, 5.5, -0.05 + 0.03 * (i % 3))
                if i % 2:
                    s.hook(*away(quill(t), lie(t), l * 0.97), lie(t) + 0.2, 22, 5.5, 1, 5)
        for i, (a, l) in enumerate(((0.16, 285), (0.3, 325), (0.44, 325), (0.58, 285))):
            if k == 1:
                s.line(858, 655, a, 18, l, 7, 0.1)
            else:
                s.blade((862, 657), away((862, 657), a, l), 0.12, 6, 0.03 * (i - 1))
    if k == 2:
        s.arc(392, 440, 23, 0.4, 5.6, 6, 0.3)                         # the eye is a bare ring of bone, never an eye
        for i in range(7):                                            # the shaggy throat is thorns
            x, y = throat[int(len(throat) * (0.08 + i * 0.13))]
            s.blade((x + 10, y - 6), away((x, y), 1.75 - 0.09 * i, s.r.uniform(48, 92)), 0.16, 5, 0.12)
        for i in range(6):                                            # covert blades over the arm
            t = 0.04 + i * 0.16
            s.blade(quill(t), away(quill(t), lie(t) + 0.22, s.r.uniform(85, 130)), 0.24, 5.5, 0.05)
        s.dress(neck, 40, (14, 30), 7, sides=(-1,))
        s.blade((835, 640), (742, 800), 0.34, 8, 0.05)                # thighs
        s.blade((890, 660), (826, 812), 0.32, 8, 0.05)
        ring = s.arc(690, 640, 78, -0.6, 4.9, 9, 0.35)                # a sigil where the heart would be
        s.dress(ring, 40, (10, 24), 6)
        s.line(690, 640, 1.9, 60, 60, 7, 0.1)
        for x, y, a, l in ((446, 420, -0.12, 84), (456, 446, 0.12, 96), (462, 474, 0.42, 78)):  # hackles, swept back
            s.blade((x, y), away((x, y), a, l), 0.18, 5.5, 0.08)
        s.line(372, 416, PI - 0.3, 30, 120, 5, 0.1)                   # a ridge down the beak
    if k:
        # construction: unequal half circles through shoulder, hip and wrist. They hold the bones together, so no outline is needed
        s.arc(735, 470, 212, 0.42, 2.7, 10, 0.08)
        s.arc(688, 392, 118, 2.2, 4.9, 8, 0.15)
        big = s.arc(850, 800, 178, -1.2, 1.5, 9, 0.12)
        s.hook(*big[int(len(big) * 0.6)], 1.6, 28, 6, 1)
    ink = s.ink(weight=(1.0, 1.0, 1.05)[k], gaps=(1.3, 1.1, 1)[k])
    if k == 0:                                                        # only a sign gets a few faint, searching strokes
        for path in (back, throat, breast, smooth([(462, 420), (400, 378), (300, 384), (212, 436), (160, 504)]), smooth([(860, 625), (1010, 660), (1190, 730)]),
                     smooth([finger, (880, 130), (1010, 62)]), smooth([(1010, 62), (1125, 240), (1120, 470), (1010, 590), (880, 610)])):
            ink.suggest(path, 1, 8, 1.1, 0.3)
    return ink


def cat_face(level="literal", seed=2):
    """How to draw a living face with fur in line: soft edges, open paper, needle eyes. For bones or dressed, see skeleton.py."""
    if level != "literal":
        raise ValueError("cat_face is literal only: use cat() from skeleton.py for bones and dressed")
    s, cx = Sigil(1100, 1060, seed), 550
    ears = [[(382, 400), (322, 178), (508, 318)], [(596, 316), (790, 192), (724, 408)]]
    eyes = [[(406, 474), (444, 480), (482, 494), (516, 518)], [(588, 518), (620, 495), (660, 481), (700, 472)]]
    crown = s.arc(cx, 450, 390, -2.35, -0.8, 12, 0.04)
    s.dress(crown, 74, (14, 34), 7)
    s.line(cx, 160, DOWN, 90, 90, 8, 0.1)
    ink = s.ink()
    r = ink.r
    for a, b, c in ears:
        E = smooth([a, ((a[0] + b[0]) / 2 - (14 if b[0] < cx else -4), (a[1] + b[1]) / 2), b, ((b[0] + c[0]) / 2 + (4 if b[0] < cx else 14), (b[1] + c[1]) / 2 - 10), c])
        ink.fill(E, 0)
        ink.suggest(E, 3, 2, 2.2, 0.85)
        for i in range(20):                                           # hair inside, from the base to the tip
            t = (i + 0.5) / 20
            x, y = a[0] + 16 + (c[0] - a[0] - 32) * t, a[1] - 14 + (c[1] - a[1]) * t
            w = (b[0] - x, b[1] - y)
            _lock(ink, x, y, math.atan2(w[1], w[0]), math.hypot(*w) * r.uniform(0.4, 0.85), r.uniform(1.5, 3.4), r.uniform(-0.15, 0.15))
    out = lambda x, y: math.atan2(y - 570, x - cx)                    # fur grows away from the nose
    for path in ([(470, 420), (452, 372), (470, 318), (512, 296), (500, 350), (494, 412)], [(424, 446), (392, 408), (398, 352), (432, 330), (440, 388), (450, 436)],
                 [(606, 412), (604, 352), (592, 298), (636, 316), (654, 368), (632, 420)], [(652, 436), (664, 384), (674, 330), (710, 356), (712, 410), (680, 446)],
                 [(370, 520), (420, 540), (444, 566), (436, 612), (412, 580), (372, 556)], [(736, 520), (690, 542), (664, 570), (672, 614), (696, 582), (734, 556)]):
        marking(ink, smooth(path, True), out, 30, 3.6)
    tufts(ink, smooth([(366, 420), (352, 520), (372, 610), (420, 690), (490, 740)]), 50, 1, 20, 0.6, 2.8, 0.92)
    tufts(ink, smooth([(738, 420), (752, 520), (730, 612), (684, 690), (612, 740)]), 50, -1, 20, 0.6, 2.8, 0.92)
    tufts(ink, smooth([(546, 290), (580, 296), (610, 306)]), 26, -1, 14, 0.9, 2, 0.9)
    tufts(ink, smooth([(544, 290), (520, 296), (490, 308)]), 26, 1, 14, 0.9, 2, 0.9)
    tufts(ink, smooth([(492, 738), (548, 762), (612, 738)]), 58, 1, 18, 1.2, 2.6, 0.9)
    fluff(ink, [(404, 650, 26, 6), (700, 650, 26, 6), (cx, 380, 20, 6), (cx, 700, 34, 7)], out, 28, 1.9)
    for e in eyes:                                                    # clear paper around one dark needle
        P = smooth(e)
        ink.fill([(x, y + 13) for x, y in P] + [(x, y - 11) for x, y in P[::-1]], 0)
        ink.stroke(P, [0.5 + 15 * math.sin(PI * (i + 0.5) / len(P)) ** 0.8 for i in range(len(P))])
    nose = smooth([(520, 590), (550, 582), (582, 590), (564, 612), (550, 620), (538, 612)], True)
    ink.fill(nose, 0)
    ink.suggest(nose, 2, 1.2, 2.4, 0.9)
    for i in range(10):
        _lock(ink, 527 + 5.2 * i, 588, 1.57 + (4.5 - i) * 0.12, r.uniform(14, 26), 2.6, 0)
    ink.whip(550, 620, 1.57, 28, 3.6)
    ink.suggest(smooth([(550, 646), (530, 668), (502, 672), (476, 660)]), 2, 1.4, 2.4, 0.9)
    ink.suggest(smooth([(550, 646), (572, 668), (600, 672), (626, 658)]), 2, 1.4, 2.4, 0.9)
    for m in (-1, 1):
        for i in range(5):
            x, y = cx + m * (50 + r.uniform(0, 24)), 624 + 10 * i
            ink.dot(x, y, 1.7)
            ink.whip(x, y, (0 if m > 0 else PI) + m * (-0.24 + 0.13 * i), r.uniform(200, 290), 2.5, m * r.uniform(0.1, 0.32), 0.4, 30, 0.8)
    return ink


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for draw, levels in ((cross, LEVELS[:3]), (lily, LEVELS), (crow, LEVELS), (cat_face, LEVELS[3:])):
        for level in levels:
            ink = draw(level)
            ink.svg(out / f"{draw.__name__}-{level}.svg", ink=BLACK)
            ink.png(out / f"{draw.__name__}-{level}.png", ink="#12100e", paper="#ece8dc")
