"""Fur, feathers, hatching and eyes, for moths, birds, beasts and anything else with a body.

These draw on finished ink, after s.ink(): the sigil is the skeleton and wings, these are the living parts.

    ink = s.ink()
    fringe(ink, edge, 26, side=-1)              # hatching along a wing edge
    furry(ink, 500, 430, 40, 70)                # a dark, hairy body
    feather(ink, [(490, 380), (430, 200)], 26)  # an antenna or a plume

Run: python creature.py [output folder]  for a finished moth and raven.
"""
import math
import random
import sys
from pathlib import Path

import cv2
import numpy as np

from cybersigil import *
from cybersigil import _resample


def flip(points, cx):
    """Points reflected across x = cx. A `side` flips with them: use -side on the other half."""
    return [(2 * cx - x, y) for x, y in points]


def _hair(ink, x, y, angle, length, width, curl):
    ink.whip(x, y, angle, length, width, curl, hair=0.35, n=8, power=1.1)


def _lock(ink, x, y, angle, length, width, curl):
    """A hair that is thin at both ends."""
    P = []
    for i in range(14):
        P.append((x, y))
        x, y, angle = x + math.cos(angle) * length / 13, y + math.sin(angle) * length / 13, angle + curl / 13
    ink.stroke(P, [0.3 + width * math.sin(PI * ((i + 0.3) / 14) ** 0.7) for i in range(14)])


def tufts(ink, points, length=34, side=1, every=20, lean=0.55, weight=2.4, whole=0.8):
    """A furry edge made of clumps of hair, with gaps, instead of an outline. For pale or fluffy animals.

    Follow the way the fur lies, from head to tail. `side` 1 lets the tips point out to the right of the path on
    screen, -1 to the left. `whole` is how much of the edge gets any fur: the rest is left for the eye to close.
    """
    r, P = ink.r, _resample(points, 2)
    n, d = len(P), 0.0
    wet = _patches(r, n + 40, 40)
    while d < n * 2 - 6:
        i = min(n - 2, int(d / 2))
        v = P[min(n - 1, i + 4)] - P[max(0, i - 4)]
        h, big = math.atan2(v[1], v[0]), r.uniform(0.55, 1.25) * (1 + 0.35 * wet[i])
        if r.random() < whole:
            a, l = h + side * lean * r.uniform(0.6, 1.35), length * big
            tip = P[i] + l * np.array([math.cos(a), math.sin(a)])
            for q in range(r.choice((2, 3, 3, 4))):  # hairs of one clump lean into a shared tip
                k = min(n - 1, max(0, i + int(r.uniform(-0.35, 0.3) * every)))
                b = P[k] - side * r.uniform(0, 5) * np.array([-math.sin(h), math.cos(h)])
                e = tip + np.array([r.gauss(0, l * 0.07), r.gauss(0, l * 0.07)])
                w = e - b
                _lock(ink, *b, math.atan2(w[1], w[0]) - side * 0.22, float(np.hypot(*w)) * r.uniform(0.75, 1.08), weight * r.uniform(0.6, 1.25), side * 0.44)
        d += every * big * r.uniform(0.6, 1.3)


def fluff(ink, spots, lie, length=26, weight=1.8):
    """A few loose clumps inside a pale body, where it turns or folds. `spots` are (x, y, radius, count).

    `lie` is an angle or a function (x, y) -> angle. Leave most of the body empty.
    """
    r, at = ink.r, lie if callable(lie) else (lambda x, y: lie)
    for x, y, radius, count in spots:
        for _ in range(count):
            t, f = r.uniform(0, 2 * PI), radius * math.sqrt(r.random())
            u, v = x + f * math.cos(t), y + f * math.sin(t)
            a = at(u, v) + r.gauss(0, 0.14)
            for q in range(r.choice((1, 2, 3))):
                _lock(ink, u + r.uniform(-5, 5), v + r.uniform(-4, 4), a + r.uniform(-0.2, 0.2), length * r.uniform(0.5, 1.25), weight * r.uniform(0.5, 1.2), r.uniform(-0.5, 0.5))


def marking(ink, outline, lie, length=24, weight=3.4):
    """A dark patch in the fur: only hairs, dense in the middle, and running out into the pale coat around it."""
    r, at = ink.r, lie if callable(lie) else (lambda x, y: lie)
    P = np.asarray(outline, np.float32).reshape(-1, 1, 2)
    (x0, y0), (x1, y1) = P.min(0)[0], P.max(0)[0]
    deep = max(cv2.pointPolygonTest(P, (float(x), float(y)), True) for x in np.linspace(x0, x1, 14) for y in np.linspace(y0, y1, 14))
    for _ in range(int(cv2.contourArea(P) * 0.075)):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        inside = cv2.pointPolygonTest(P, (x, y), True)
        if inside < 0 or r.random() > 0.35 + 1.1 * inside / max(deep, 1):
            continue
        _lock(ink, x, y, at(x, y) + r.gauss(0, 0.13), length * r.uniform(0.6, 1.4), weight * (0.55 + 0.6 * min(1, inside / max(deep, 1))) * r.uniform(0.7, 1.2), r.uniform(-0.35, 0.35))


def fringe(ink, points, length=24, side=1, every=4.5, width=2.4, lean=0.25, start=0.0, end=1.0, long_ones=0.12):
    """Hairs standing on one side of a stroke: shading on a wing, a mane, a torn edge.

    `side` 1 is to the right as you follow the points on screen, -1 to the left. Hairs are shorter at both ends.
    """
    r, P = ink.r, _resample(points, every)
    n = len(P)
    for i in range(max(1, int(n * start)), min(n - 1, int(n * end))):
        d = P[i + 1] - P[i - 1]
        t = (i / n - start) / max(end - start, 1e-6)
        swell = 0.35 + 0.65 * math.sin(PI * min(1, max(0, t))) ** 0.6
        l = length * swell * r.uniform(0.45, 1.0) * (1.7 if r.random() < long_ones else 1)
        a = math.atan2(d[1], d[0]) + side * (PI / 2 - lean) + r.uniform(-0.16, 0.16)
        _hair(ink, P[i][0] + r.uniform(-1, 1), P[i][1] + r.uniform(-1, 1), a, l, width * r.uniform(0.7, 1.2), r.uniform(-0.3, 0.3))


def feather(ink, points, length=24, every=4.5, width=5, barb=1.7, sweep=0.95):
    """A curved shaft with barbs on both sides, longest in the middle. Two points or more, root first."""
    P = np.asarray(points, float)
    if len(P) > 2:
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        q, k = np.linspace(0, t[-1], 60), min(3, len(P) - 1)
        P = np.stack([np.polyval(np.polyfit(t, P[:, j], k), q) for j in (0, 1)], 1)
    P = _resample(P, every)
    n, r = len(P), ink.r
    ink.stroke(P, [width * (1 - i / n) ** 0.8 + 1 for i in range(n)])
    for i in range(2, n - 1):
        d = P[i + 1] - P[i - 1]
        h, t = math.atan2(d[1], d[0]), i / n
        l = length * math.sin(PI * (0.08 + 0.87 * t)) ** 0.7
        for side in (1, -1):
            _hair(ink, *P[i], h + side * (sweep + r.uniform(-0.1, 0.1)), l * r.uniform(0.85, 1.08), barb, -side * 0.35)


def furry(ink, cx, cy, rx, ry, angle=0.0, hair=16, light=0.5):
    """A dark oval body with a ragged coat, and strokes of light combed out of it. `light` 0 leaves it black."""
    r, c, q = ink.r, math.cos(angle), math.sin(angle)
    at = lambda u, v: (cx + u * c - v * q, cy + u * q + v * c)
    ink.fill([at(rx * math.cos(t), ry * math.sin(t)) for t in np.linspace(0, 2 * PI, 60, endpoint=False)])
    for i in range(int((rx + ry) * 1.6)):
        t = r.uniform(0, 2 * PI)
        x, y = at(rx * 0.94 * math.cos(t), ry * 0.94 * math.sin(t))
        _hair(ink, x, y, math.atan2(math.sin(t) / ry, math.cos(t) / rx) + angle + r.uniform(-0.35, 0.35), hair * r.uniform(0.5, 1.25), 3.2, r.uniform(-0.5, 0.5))
    for i in range(int(rx * ry * 0.05 * light)):
        t, f = r.uniform(0, 2 * PI), math.sqrt(r.random()) * 0.8
        x, y = at(rx * f * math.cos(t), ry * f * math.sin(t))
        l, a = r.uniform(5, 12), PI / 2 + angle + r.uniform(-0.25, 0.25) + math.cos(t) * -0.3
        ink.stroke([(x, y), (x + math.cos(a) * l / 2, y + math.sin(a) * l / 2), (x + math.cos(a) * l, y + math.sin(a) * l)], [0.4, r.uniform(1.1, 2), 0.3], 0)


def _patches(r, n, step):
    """Uneven weather along a stroke, about -1 to 1: where the pen was full and where it ran dry."""
    v = [r.gauss(0, 0.6) for _ in range(int(n / step) + 3)]
    return [v[int(i / step)] * (1 - i / step % 1) + v[int(i / step) + 1] * (i / step % 1) for i in range(n)]


def coat(ink, outline, flow, hair=20, light=0.5, nib=2.6):
    """A dark body of any outline, built from pen strokes that follow `flow`, so nothing about it is clean.

    `flow` is an angle, or a function (x, y) -> angle, for the way feathers or fur lie.
    `light` 0 is nearly solid, 1 is thin and scratchy.
    """
    r, at = ink.r, flow if callable(flow) else (lambda x, y: flow)
    P = np.asarray(outline, float)
    if P[0].tolist() != P[-1].tolist():
        P = np.vstack([P, P[:1]])
    P = _resample(P, 3)
    ink.fill(P)
    x0, y0 = P.min(0)
    x1, y1 = P.max(0)
    poly = P.astype(np.float32).reshape(-1, 1, 2)
    grid = np.random.default_rng(r.randrange(1 << 30)).standard_normal((int((y1 - y0) / 34) + 3, int((x1 - x0) / 24) + 3)).astype(np.float32)
    dry = cv2.resize(grid, (int(x1 - x0) + 2, int(y1 - y0) + 2), interpolation=cv2.INTER_CUBIC)
    for i in range(int(cv2.contourArea(poly) * 0.02 * (0.4 + light))):  # combed light, in patches, never in rows
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        inside, wet = cv2.pointPolygonTest(poly, (x, y), True), dry[int(y - y0), int(x - x0)]
        if inside < 5 or wet < 0.55 - light:
            continue
        a, l = at(x, y) + r.gauss(0, 0.13), r.uniform(5, 15) * (1 + 0.5 * wet)
        b, w, n = r.uniform(-0.35, 0.35), r.uniform(0.7, 1.9), 6
        Q = [(x + math.cos(a + b * t) * l * t, y + math.sin(a + b * t) * l * t) for t in np.linspace(0, 1, n)]
        ink.stroke(Q, [0.3 + w * math.sin(PI * (j + 0.4) / n) for j in range(n)], 0)
    wet, n = _patches(r, len(P), 9), len(P)
    for i in range(n - 1):  # the edge is only hair: long where it follows the flow, short where it can't
        d = P[(i + 1) % n] - P[i - 1]
        out = math.atan2(d[1], d[0]) - PI / 2
        if cv2.pointPolygonTest(poly, tuple(float(v) for v in P[i] + 4 * np.array([math.cos(out), math.sin(out)])), False) > 0:
            out += PI
        f = at(*P[i])
        turn = math.atan2(math.sin(f - out), math.cos(f - out))
        a = out + max(-1.25, min(1.25, turn)) + r.gauss(0, 0.12)
        l = hair * (0.4 + 0.6 * max(0, math.cos(turn))) * r.uniform(0.4, 1.25) * (1 + 0.5 * wet[i])
        if r.random() < 0.05:  # a feather out of place
            a, l = a + r.uniform(-0.5, 0.5), l * 1.7
        x, y = P[i] - 5 * np.array([math.cos(a), math.sin(a)])
        _hair(ink, x, y, a, l + 5, nib * r.uniform(0.7, 1.3), r.uniform(-0.4, 0.4))


def plume(ink, x, y, angle, length, width, bend=0.12, side=1, dark=0.75):
    """A flight feather, root first, made of barbs: one vane dark, one open. Draw the far ones first.

    `side` 1 puts the wide, open vane on the right looking from the root to the tip. It covers what is under it.
    """
    r, n = ink.r, max(24, int(length / 2.3))
    mid, h, st = [], angle - bend / 2, length / n
    for i in range(n + 1):
        mid.append((x, y, h))
        x, y, h = x + math.cos(h) * st, y + math.sin(h) * st, h + bend / n
    shape = lambda t: min(1, (t / 0.16) ** 0.8) * max(0, 1 - t ** 5) ** 0.75
    at = lambda i, o: (mid[i][0] - math.sin(mid[i][2]) * o, mid[i][1] + math.cos(mid[i][2]) * o)
    wide, thin = width * 0.6 * side, -width * 0.4 * side
    rag = {v: _patches(r, n + 1, 5) for v in (wide, thin)}
    edge = {v: [at(i, v * shape(i / n) * (1 + 0.07 * rag[v][i])) for i in range(n + 1)] for v in (wide, thin)}
    ink.fill(edge[wide] + edge[thin][::-1], 0)
    splits = {v: [(r.uniform(0.3, 0.9), r.uniform(0.02, 0.05)) for _ in range(r.choice((1, 2, 2, 3)))] for v in (wide, thin)}
    for v, fill in ((thin, 0.95), (wide, dark)):
        wet = _patches(r, n + 1, 7)
        for i in range(int(n * 0.03), n):
            t = i / n
            if any(abs(t - a) < b * r.uniform(0.3, 1) for a, b in splits[v]) or r.random() > fill + 0.25 * wet[i] + (0.25 if t < 0.35 else 0):
                continue
            reach = shape(t) * abs(v) * (r.uniform(0.86, 1.06) if r.random() < 0.6 + 0.4 * fill else r.uniform(0.3, 0.8))
            s, a = math.copysign(1, v), 0.62 + r.gauss(0, 0.05)
            _hair(ink, *at(i, s * 0.8), mid[i][2] + s * a, reach / math.sin(a), (3.4 if v == thin else 1.5 + 1.7 * dark) * r.uniform(0.7, 1.25), -s * 0.3)
    for v in (wide, thin):  # an outline that comes and goes
        i = r.randint(0, 8)
        while i < n - 3:
            j = min(n, i + r.randint(6, 26))
            ink.stroke(edge[v][i:j + 1], [0.4 + r.uniform(1.0, 1.9) * math.sin(PI * (q + 0.5) / (j - i + 1)) for q in range(j - i + 1)])
            i = j + r.randint(2, 11)
    i = 0
    while i < n - 2:  # the shaft: light, scratched, broken
        j = min(n - 1, i + r.randint(8, 30))
        ink.stroke([at(q, r.uniform(-0.35, 0.35)) for q in range(i, j + 1)], [max(0.5, 2.6 * (1 - q / n)) * r.uniform(0.7, 1.1) for q in range(i, j + 1)], 0)
        i = j + r.randint(1, 5)
    ink.whip(*at(n, 0), mid[n][2], length * 0.05, 2, 0)


def fan(ink, roots, angles, lengths, width, count, **plume_options):
    """A row of flight feathers for a wing or a tail. Each of roots, angles and lengths is a (first, last) pair."""
    r = ink.r
    for i in range(count):
        t = i / max(1, count - 1)
        mix = lambda p: p[0] + (p[1] - p[0]) * t
        x, y = (roots[0][k] + (roots[1][k] - roots[0][k]) * t for k in (0, 1))
        plume(ink, x, y, mix(angles) + r.uniform(-0.03, 0.03), mix(lengths) * r.uniform(0.94, 1.06), width * r.uniform(0.92, 1.08), **plume_options)


def bird_eye(ink, x, y, radius, angle=0.0):
    """A dark, wet eye set in a scratchy ring, with one off-centre glint."""
    r = ink.r
    spot = lambda k: [(x + radius * k * math.cos(t) * r.uniform(0.95, 1.05), y + radius * k * 0.92 * math.sin(t) * r.uniform(0.95, 1.05)) for t in np.linspace(0, 2 * PI, 26, endpoint=False)]
    for i in range(9):  # wrinkles of bare skin
        a = angle + r.uniform(0, 2 * PI)
        ink.stroke([(x + math.cos(a + q * 0.24) * radius * 1.75, y + math.sin(a + q * 0.24) * radius * 1.6) for q in range(4)], [0.3, 1.1, 1.0, 0.3], 0)
    ink.fill(spot(1.22), 0)
    for i in range(int(radius * 1.5)):  # lashes break the ring up
        a = r.uniform(0, 2 * PI)
        _hair(ink, x + math.cos(a) * radius * 1.5, y + math.sin(a) * radius * 1.4, a + PI + r.uniform(-0.5, 0.5), radius * r.uniform(0.3, 0.6), radius * 0.2, 0)
    ink.fill(spot(1.0))
    gx, gy = x - radius * 0.32, y - radius * 0.34
    ink.fill([(gx + radius * 0.24 * math.cos(t), gy + radius * 0.18 * math.sin(t)) for t in np.linspace(0, 2 * PI, 14)], 0)
    ink.stroke([(x + radius * 0.62 * math.cos(t), y + radius * 0.6 * math.sin(t)) for t in np.linspace(0.5, 1.7, 8)], [0.3, 0.8, 1, 1.1, 1, 0.9, 0.6, 0.3], 0)


def foot(ink, x, y, size=60, spread=1.0, angle=DOWN):
    """A gripping foot: knuckled toes in broken strokes, ending in needles. (x, y) is the ankle."""
    r = ink.r
    for a, l in ((-0.75, 0.9), (0.62, 0.95), (-0.08, 1.1)):
        h, px, py, knots = angle + a * spread, x, y, []
        for k in range(4):
            knots.append((px, py))
            px, py, h = px + math.cos(h) * size * l * 0.2, py + math.sin(h) * size * l * 0.2, h - a * spread * 0.28
        w = size * 0.17
        for k in range(3):
            (ax, ay), (bx, by) = knots[k], knots[k + 1]
            d = math.atan2(by - ay, bx - ax)
            nx, ny, v = -math.sin(d), math.cos(d), w * (1 - k * 0.14)
            ink.fill([(ax + nx * v / 2, ay + ny * v / 2), ((ax + bx) / 2 + nx * v * 0.38, (ay + by) / 2 + ny * v * 0.38), (bx + nx * v / 2, by + ny * v / 2),
                      (bx - nx * v / 2, by - ny * v / 2), ((ax + bx) / 2 - nx * v * 0.38, (ay + by) / 2 - ny * v * 0.38), (ax - nx * v / 2, ay - ny * v / 2)])
            for q in (0.2, 0.5, 0.8):  # scales, none of them whole
                qx, qy, u = ax + (bx - ax) * (q + r.uniform(-0.08, 0.08)), ay + (by - ay) * q, v * r.uniform(0.15, 0.42)
                ink.stroke([(qx + nx * u, qy + ny * u), (qx + math.cos(d) * 1.6, qy + math.sin(d) * 1.6), (qx - nx * u * r.uniform(0.2, 1), qy - ny * u)], [0.3, r.uniform(0.9, 1.5), 0.3], 0)
            for m in (1, -1):
                _hair(ink, ax + nx * m * v * 0.45, ay + ny * m * v * 0.45, d + m * r.uniform(0.1, 0.5), size * r.uniform(0.08, 0.17), 1.6, 0)
        d = math.atan2(knots[3][1] - knots[2][1], knots[3][0] - knots[2][0])
        ink.whip(*knots[3], d, size * 0.55 * l, w * 0.95, -a * 1.1 or 0.2, hair=0.4, n=18, power=0.9)


def segments(ink, x, y, length, width, count=7, angle=DOWN, gap=3.2):
    """A tapering banded tail, each band with a ragged lower edge."""
    r, c, q, step = ink.r, math.cos(angle), math.sin(angle), length / count
    at = lambda d, o: (x + c * d - q * o, y + q * d + c * o)
    w = lambda f: width / 2 * max(0.04, (1 - f ** 1.8)) * (0.86 + 0.14 * math.sin(PI * f))
    for i in range(count):
        a, b = i * step + gap / 2, (i + 1) * step - gap / 2
        ink.fill([at(a, -w(i / count)), at(a, w(i / count)), at(b, w((i + 0.8) / count)), at(b, -w((i + 0.8) / count))])
        edge = w((i + 0.8) / count)
        for o in np.arange(-edge, edge, 3.0):
            _hair(ink, *at(b - 2, o), angle + r.uniform(-0.2, 0.2), r.uniform(3, 7), 2.2, 0)


def eye(ink, x, y, radius, slit=True):
    """An eye spot: broken rings around a dark centre. Everything under it is cleared first."""
    r, ring = ink.r, lambda k, a, b: [(x + radius * k * math.cos(t), y + radius * k * math.sin(t)) for t in np.linspace(a, b, max(8, int(radius * k)))]
    ink.fill(ring(1.0, 0, 2 * PI), 0)
    for k, w in ((1.0, 2.6), (0.72, 1.8)):
        a = r.uniform(0, 6)
        while a < 12.2 and a < 6.2 + r.uniform(0, 0.4):
            b = a + r.uniform(1.0, 2.4)
            P = ring(k, a, b)
            ink.stroke(P, [w * (0.5 + 0.8 * math.sin(PI * (i + 0.5) / len(P))) for i in range(len(P))])
            a = b + r.uniform(0.08, 0.25)
        P = ring(k, a, a + 2.6)
        ink.stroke(P, [w * (0.4 + 0.8 * math.sin(PI * (i + 0.5) / len(P))) for i in range(len(P))])
    ink.dot(x, y, radius * 0.48)
    if slit:
        h = radius * 0.34
        ink.fill([(x, y - h), (x + h * 0.32, y), (x, y + h), (x - h * 0.32, y)], 0)


def behind(front, back, strength=0.4, clear=14):
    """Set one Ink back behind another, thinned out around the front drawing. Same size and scale.

    Returns a new Ink with grey in it, so save it as a PNG. For SVG, stack two files and use opacity.
    """
    k = max(3, int(clear * front.scale)) | 1
    near = cv2.GaussianBlur(cv2.dilate(front.mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), clear * front.scale / 5) / 255.0
    out = Ink(front.w, front.h, front.scale)
    under = np.zeros_like(front.mask)
    h, w = min(under.shape[0], back.mask.shape[0]), min(under.shape[1], back.mask.shape[1])
    under[:h, :w] = back.mask[:h, :w]
    out.mask = np.maximum(front.mask, (under * strength * (1 - near)).astype(np.uint8))
    return out


def _pen(ink, points, width):
    """An outline drawn in short, swelling strokes with lifts between them."""
    r, n, i = ink.r, len(points), 0
    while i < n - 2:
        j = min(n - 1, i + r.randint(6, 24))
        m = j - i + 1
        ink.stroke(points[i:j + 1], [width * (0.45 + 0.9 * math.sin(PI * (q + 0.5) / m)) for q in range(m)])
        i = j + (1 if r.random() < 0.55 else r.randint(0, 2))


def veined(ink, x, y, angle, length, width, bend=0.1, veins=9, heart=3.2, ruffle=1.0):
    """An open leaf shape, root first, with long veins that are heavy at the root and fade out along it.

    For feathers, leaves, fins, ears and petals. It covers what is under it, so draw the far ones first.
    """
    r, n, mid, h = ink.r, 60, [], angle - bend / 2
    for i in range(n + 1):
        mid.append((x, y, h))
        x, y, h = x + math.cos(h) * length / n, y + math.sin(h) * length / n, h + bend / n
    ph = r.uniform(0, 6)
    side = lambda t, m: width * (0.56 if m > 0 else 0.44) * min(1, (t / 0.3) ** 0.7) * max(0, 1 - t ** 3.4) ** 0.8 * (1 + ruffle * (0.07 * math.sin(t * 15 + ph + m) + 0.04 * math.sin(t * 29 + ph)))
    at = lambda i, o: (mid[i][0] - math.sin(mid[i][2]) * o, mid[i][1] + math.cos(mid[i][2]) * o)
    edge = {m: [at(i, m * side(i / n, m)) for i in range(n + 1)] for m in (1, -1)}
    ink.fill(edge[1] + edge[-1][::-1], 0)
    _pen(ink, edge[-1], 1.5)
    _pen(ink, edge[1], 2.3)
    ink.stroke([at(i, 0) for i in range(n + 1)], [heart * (1 - i / n) ** 1.5 + 0.8 for i in range(n + 1)])
    for v in range(veins):
        f = -0.84 + 1.68 * v / max(1, veins - 1) + r.uniform(-0.06, 0.06)
        a, b = r.randint(0, 4), int(n * (r.uniform(0.25, 0.55) if v % 2 else r.uniform(0.55, 0.92)))
        ink.stroke([at(i, f * side(i / n, 1 if f > 0 else -1)) for i in range(a, b)], [heart * 0.9 * (1 - (i - a) / (b - a)) ** 1.9 + 0.6 for i in range(a, b)])
    ink.whip(*at(n, 0), mid[n][2], length * 0.07, 2, 0)


def flow(ink, one, other, heart, lines=30, weight=3.4, reach=0.28, spread=0.0, faint=0.55):
    """Long lines that run between two outlines and swell where they pass a dark heart.

    `one` and `other` are point lists running the same way, such as a back and a belly.
    `heart` is (along, across), each 0 to 1. `reach` is how far its darkness spreads.
    """
    r, n = ink.r, 90
    A, B = (np.asarray(p, float)[np.linspace(0, len(p) - 1, n).astype(int)] for p in (one, other))
    A, B = (np.stack([np.convolve(np.pad(P[:, j], 3, "edge"), np.ones(7) / 7, "valid") for j in (0, 1)], 1) for P in (A, B))
    for q in range(lines):
        f = min(0.97, max(0.03, (q + r.uniform(0.1, 0.9)) / lines))
        long_one = r.random() < 0.45
        c = heart[0] + r.gauss(0, 0.05 if long_one else 0.28)
        l = r.uniform(0.3, 0.62) if long_one else r.uniform(0.1, 0.28)
        i, j = max(0, int((c - l) * n)), min(n, int((c + l * r.uniform(0.7, 1.2)) * n))
        if j - i < 8:
            continue
        P, W, z = [], [], r.uniform(0, 6)
        for k in range(i, j):
            t, e = k / n, (k - i + 0.5) / (j - i)
            g = f + 0.025 * math.sin(t * 9 + z) + spread * (t - heart[0]) * (f - heart[1])
            P.append(tuple(A[k] + (B[k] - A[k]) * min(0.99, max(0.01, g))))
            near = math.exp(-(((t - heart[0]) / reach) ** 2 + ((g - heart[1]) / 0.4) ** 2) * 1.6)
            W.append((faint + weight * near) * math.sin(PI * e) ** 0.5 + 0.25)
        ink.stroke(P, W)


def bloom(ink, x, y, radius, turn=0.0, squash=0.86):
    """A true lily: ruffled, veined petals drawn open, dark only at the heart. It covers what is under it.

    The model for anything literal: the real shape, the broken pen, and white left inside the forms.
    """
    r, R = ink.r, radius

    def put(px, py, a):
        return x + px * math.cos(a) - py * math.sin(a), y + (px * math.sin(a) + py * math.cos(a)) * squash

    for i in range(6):  # narrow leaves behind
        a, l, c, n = turn + i * 1.05 + 0.5 + r.uniform(-0.15, 0.15), R * r.uniform(1.15, 1.6), r.uniform(-0.5, 0.5), 50
        px, py, up, down, mid = x + math.cos(a) * R * 0.2, y + math.sin(a) * R * 0.2 * squash, [], [], []
        for j in range(n + 1):
            t = j / n
            w = R * 0.055 * max(0, math.sin(PI * t ** 0.8)) ** 0.9 * (1 + 0.12 * math.sin(t * 11))
            up.append((px - math.sin(a) * w, py + math.cos(a) * w))
            down.append((px + math.sin(a) * w, py - math.cos(a) * w))
            mid.append((px, py))
            px, py, a = px + math.cos(a) * l / n, py + math.sin(a) * l / n, a + c / n
        ink.fill(up + down[::-1], 0)
        _pen(ink, up, 1.5)
        _pen(ink, down, 2.3)
        ink.stroke(mid, [R * 0.03 * math.sin(PI * min(1, 0.25 + j / n)) ** 2 + 0.5 for j in range(n + 1)])
    for q, i in enumerate((1, 3, 5, 0, 2, 4)):  # back petals, then front
        front, a = q > 2, turn + i * PI / 3 + r.uniform(-0.14, 0.14)
        l, b = R * (0.96 if front else 1.04) * r.uniform(0.84, 1.14), R * (0.335 if front else 0.25) * r.uniform(0.88, 1.1)
        bend, n, ph = r.uniform(-0.38, 0.38), 60, r.uniform(0, 6)
        T = np.linspace(0.03, 1, n)
        ctr = [(l * t, bend * l * t * t) for t in T]
        shape = lambda t: t ** 0.75 * max(0, 1 - t ** 3.1) ** 0.95 / 0.64
        ruffle = lambda t, z: 1 + (0.085 * math.sin(t * 17 + z) + 0.05 * math.sin(t * 31 + z * 2)) * min(1, t * 2)
        wide = {-1: [b * shape(t) * ruffle(t, ph) for t in T], 1: [b * shape(t) * ruffle(t, ph + 2) for t in T]}
        edge = {m: [put(c[0], c[1] + m * w, a) for c, w in zip(ctr, wide[m])] for m in (-1, 1)}
        ink.fill(edge[-1] + edge[1][::-1], 0)
        _pen(ink, edge[-1], 1.6)
        _pen(ink, edge[1], 2.5)
        turnover = 1 if bend > 0 else -1
        ink.stroke([put(l * (1 + 0.1 * t), bend * l * (1 + 0.2 * t) + l * 0.07 * t * t * turnover, a) for t in np.linspace(0, 1, 14)], [2.6 * (1 - j / 14) + 0.6 for j in range(14)])
        ink.stroke([put(*c, a) for c in ctr], [R * 0.02 * (1 - j / n) ** 2 + 0.8 for j in range(n)])
        for v in range(13):  # veins, long and short in turn
            f = -0.86 + 1.72 * v / 12 + r.uniform(-0.05, 0.05)
            e = int(n * (r.uniform(0.2, 0.5) if v % 2 else r.uniform(0.5, 0.92)))
            w = wide[1 if f > 0 else -1]
            ink.stroke([put(ctr[j][0], ctr[j][1] + abs(f) * w[j] * (1 if f > 0 else -1), a) for j in range(1, e)], [R * 0.023 * (1 - j / e) ** 2.2 + 0.65 for j in range(1, e)])
        for v in range(13):
            j = int(r.uniform(0.28, 0.62) * n)
            ink.dot(*put(ctr[j][0], ctr[j][1] + r.uniform(-0.6, 0.6) * wide[1][j], a), r.uniform(0.8, 1.7))
    for i in range(6):  # stamens
        a, px, py, c, P = turn + 0.5 + i * 1.02, x, y, r.uniform(-0.7, 0.7), []
        l = R * r.uniform(0.42, 0.6)
        for j in range(41):
            P.append((px, py))
            px, py, a = px + math.cos(a) * l / 40, py + math.sin(a) * l / 40, a + c / 40
        ink.stroke(P, [R * 0.026 * (1 - j / 40) ** 0.6 + 1.6 for j in range(41)])
        T = np.linspace(-R * 0.06, R * 0.06, 12)
        ink.stroke([(px + math.cos(a + 1.4) * t, py + math.sin(a + 1.4) * t) for t in T], [R * 0.05 * math.sin(PI * (j + 0.5) / 12) for j in range(12)])


def moth(seed=7):
    """Wings are bows and needles that cross. Fur, feathers and eyes come after the ink."""
    s, cx = Sigil(1000, 1000, seed), 500
    lead = s.bow((512, 425), (915, 215), -0.10, 13)
    outer = s.bow((915, 215), (775, 560), 0.13, 11)
    s.bow((775, 560), (512, 492), 0.05, 9)
    hind = s.bow((765, 545), (690, 800), -0.24, 11)
    inner = s.bow((512, 520), (690, 800), 0.10, 9)
    s.line(690, 800, 1.25, 60, 95, 10, 0.2)
    for a, back, l, w in ((-0.36, 20, 330, 8), (-0.05, 20, 330, 7), (0.13, 20, 270, 6)):  # veins cross the edge
        s.line(520, 458, a, back, l, w, 0.12)
    for a, l in ((0.42, 265), (0.78, 270)):
        s.line(518, 520, a, 16, l, 6, 0.12)
    s.dress(lead, 90, (16, 30), 7, sides=(-1,), skip=0.3)
    s.hook(915, 215, 0.4, 24, 7, 1)
    s.hook(768, 640, 0.2, 26, 7, -1)
    s.line(cx, 300, DOWN, 215, 120, 12, 0.08)
    s.arc(cx + 2, 150, 66, 0.15, PI / 2, 13, 0.05)
    s.line(cx, 850, DOWN, 90, 110, 10, 0.08)
    s.cross(cx, 850, RIGHT, 44, 7)
    s.mirror()
    ink = s.ink(weight=1.05)
    for f, k in ((lambda p: p, 1), (lambda p: flip(p, cx), -1)):  # each half gets its own hairs
        fringe(ink, f(outer), 40, k)
        fringe(ink, f(lead), 17, k, start=0.25)
        fringe(ink, f(hind), 30, k)
        feather(ink, f([(512, 385), (548, 320), (600, 262), (628, 185)]), 25)
        for x, y, r in ((742, 362, 38), (660, 640, 25)):
            eye(ink, *f([(x, y)])[0], r, r > 30)
    segments(ink, cx, 520, 215, 66)
    furry(ink, cx, 460, 38, 68)
    furry(ink, cx, 392, 19, 17, hair=8, light=0)
    return ink


def raven(seed=5):
    """Side view, on a perch. A ring and needles behind; the bird itself is nothing but strokes."""
    s = Sigil(1100, 1240, seed)
    ring = s.arc(560, 500, 345, -2.5, 2.35, 17, 0.05)
    s.dress(ring, 74, (14, 38), 8)
    for a, l in ((-2.15, 105), (-1.57, 95), (-1.0, 105), (-0.45, 80), (0.1, 70)):
        s.line(560 + 345 * math.cos(a), 500 + 330 * math.sin(a), a, 45, l, 9, 0.15)
    perch = s.line(560, 905, 0.004, 395, 395, 20, 0.08)
    s.dress(perch, 96, (14, 34), 8)
    s.cross(250, 905, DOWN, 62, 9)
    s.cross(880, 905, DOWN, 48, 8)
    ink = s.ink(weight=1.1)
    r = ink.r

    fan(ink, ((650, 800), (722, 770)), (1.42, 0.98), (300, 285), 50, 6, dark=0.8, bend=0.05)  # tail first, it is furthest back
    lie = lambda x, y: 1.12 + 0.25 * math.sin(y / 90) if y > 430 else 0.75 + max(0, y - 250) / 330
    body = [(300, 292), (322, 238), (372, 206), (430, 212), (476, 252), (508, 322), (572, 396), (654, 496), (716, 620), (748, 742), (738, 822),
            (668, 836), (590, 826), (520, 790), (440, 716), (388, 622), (362, 520), (352, 440), (322, 380), (304, 336)]
    knots = np.vstack([body, body[:1]]).astype(float)
    k = np.linspace(0, 1, 200, endpoint=False) * len(body)
    smooth = []
    for v in k:  # a closed curve through the outline
        i, t = int(v), v % 1
        a, b, c, d = (knots[(i + o) % len(body)] for o in (-1, 0, 1, 2))
        smooth.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    for x in (548, 628):  # thighs and shanks
        coat(ink, [(x - 34, 770), (x + 40, 765), (x + 22, 852), (x + 2, 874), (x - 16, 850)], DOWN, 14, 0.4)
        ink.fill([(x - 5, 846), (x + 11, 846), (x + 9, 890), (x - 3, 890)])
    coat(ink, smooth, lie, 27, 0.75)
    for i in range(34):  # shaggy throat
        t = r.random()
        _hair(ink, 318 + 42 * t + r.uniform(0, 24), 366 + 140 * t, 1.75 + r.uniform(-0.25, 0.25), r.uniform(26, 52), 4.2, r.uniform(-0.5, 0.2))
    fan(ink, ((690, 640), (520, 560)), (1.02, 1.30), (330, 215), 52, 8, dark=0.72, bend=0.08)  # long wing feathers
    fan(ink, ((672, 566), (470, 500)), (1.02, 1.34), (190, 135), 40, 8, dark=0.85, bend=0.1)  # coverts over their roots
    coat(ink, [(440, 440), (520, 402), (600, 450), (690, 560), (676, 606), (600, 590), (510, 568), (446, 520)], lambda x, y: 0.95, 30, 0.7)

    top, tip = [(338, 246), (270, 252), (206, 280), (160, 326), (146, 362)], (146, 362)
    upper = top + [(176, 340), (232, 326), (316, 322)]
    lower = [(312, 330), (236, 336), (186, 348), (206, 360), (258, 366), (318, 362)]
    for part in (upper, lower):
        ink.fill(part)
        P = _resample(part, 5)
        for i in range(1, len(P) - 1):  # the edge wavers and the pen skips
            if r.random() < 0.5:
                d = P[i + 1] - P[i - 1]
                ink.stroke([P[i] - d * 1.2, P[i] + d * 0.2, P[i] + d * r.uniform(1, 2)], [0.4, r.uniform(1.4, 3), 0.4])
    for i in range(26):  # light scraped along the beak
        t = r.uniform(0.05, 0.8)
        x, y = 325 - 150 * t, 262 + 42 * t * t + r.uniform(0, 34) * (1 - t)
        l, a = r.uniform(9, 34), PI - 0.1 - 0.75 * t + r.uniform(-0.06, 0.06)
        ink.stroke([(x, y), (x + math.cos(a) * l / 2, y - math.sin(a) * -l / 2), (x + math.cos(a) * l, y + math.sin(a) * l)], [0.3, r.uniform(0.6, 1.5), 0.3], 0)
    for i in range(24):  # bristles over the nostril
        _hair(ink, 344 + r.uniform(-12, 14), 256 + r.uniform(0, 34), PI + r.uniform(-0.22, 0.12), r.uniform(26, 58), 2.6, r.uniform(-0.3, 0.3))
    bird_eye(ink, 372, 272, 15)
    for x in (550, 632):
        foot(ink, x, 884, 70)
    return ink


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, ink in {"moth": moth(), "raven": raven()}.items():
        ink.svg(out / f"{name}.svg", ink=BLACK)
        ink.png(out / f"{name}.png", ink="#12100e", paper="#ece8dc")
