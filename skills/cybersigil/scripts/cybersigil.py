"""Cybersigil drawing kit: skeleton, then small shapes, then broken linework.

Needs numpy, opencv-python-headless and contourpy.
Units are pixels, y points down, angles are radians (0 = right, pi/2 = down).

    s = Sigil(600, 900, seed=3)
    axis = s.line(300, 450, DOWN, 400, 400, 16)    # 1 skeleton
    s.dress(axis)                                  # 2 small shapes
    ink = s.ink()                                  # 3 linework
    ink.svg("sigil.svg"); ink.png("sigil.png")
"""
import base64
import math
import random
import warnings

import contourpy
import cv2
import numpy as np

PI = math.pi
RIGHT, DOWN, LEFT, UP = 0.0, PI / 2, PI, -PI / 2
BLACK, BONE = "#050505", "#efeeea"


def _resample(points, step, widths=None):
    P = np.asarray(points, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.linspace(0, d[-1], max(2, int(d[-1] / step)))
    out = np.stack([np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])], 1)
    return out if widths is None else (out, np.interp(q, d, np.asarray(widths, float)))


def _noise(n, step, r):
    v = np.array([r.uniform(-1, 1) for _ in range(int(n / step) + 4)])
    x = np.arange(n) / step
    i = x.astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    return v[i] * (1 - f) + v[i + 1] * f


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


class Ink:
    """A sheet of ink. `mask` is 255 where there is ink; `scale` is pixels per unit."""

    def __init__(self, w, h, scale=2.0, seed=1):
        self.w, self.h, self.scale = w, h, scale
        self.mask = np.zeros((round(h * scale), round(w * scale)), np.uint8)
        self.r = random.Random(seed)
        self.bleed = False  # True when the drawing is meant to run off the sheet

    # ---- marks
    def fill(self, points, value=255):
        P = np.round(np.asarray(points, float) * self.scale * 16).astype(np.int32)
        cv2.fillPoly(self.mask, [P], value, cv2.LINE_AA, 4)

    def stroke(self, points, widths, value=255):
        """Variable-width line. `widths` is one number or one per point."""
        P = np.asarray(points, float)
        if len(P) < 2:
            return
        d = np.gradient(P, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1)
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        w = np.broadcast_to(np.asarray(widths, float), (len(P),))[:, None] / 2
        L, R = P + n * w, P - n * w
        for i in range(len(P) - 1):  # separate quads leave no holes on tight curls
            self.fill([L[i], L[i + 1], R[i + 1], R[i]], value)

    def dot(self, x, y, radius):
        k = self.scale * 16
        cv2.circle(self.mask, (int(x * k), int(y * k)), max(1, int(radius * k)), 255, -1, cv2.LINE_AA, 4)

    def whip(self, x, y, angle, length, width, curl=0.0, hair=0.5, n=14, power=1.2):
        """A flick that starts heavy and thins to a hair."""
        P, W = [], []
        for i in range(n + 1):
            t = i / n
            P.append((x, y))
            W.append(width * (1 - t) ** power + hair * (1 - t ** 6))
            x += math.cos(angle) * length / n
            y += math.sin(angle) * length / n
            angle += curl / n
        self.stroke(P, W)

    def suggest(self, points, passes=3, loose=5.0, weight=1.1, whole=0.6):
        """Light, searching strokes around a path that never quite draw it.

        Each pass covers only part of the way, drifts off it, presses unevenly and overshoots.
        `whole` is how much of the path a pass covers: 0.3 is a hint, 0.9 nearly an outline.
        """
        P, r = _resample(points, 4), self.r
        n = len(P)
        if n < 6:
            return
        d = np.gradient(P, axis=0)
        N = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
        for _ in range(passes):
            off, tilt, i = r.gauss(0, loose * 0.6), r.gauss(0, loose * 0.7), r.randint(0, max(1, int(n * 0.25)))
            drift = _noise(n, 26, r) * loose * 0.5 + off + tilt * np.linspace(-1, 1, n)
            Q = P + N * drift[:, None]
            press = weight * np.clip(0.75 + 0.6 * _noise(n, 17, r), 0.25, 1.6)
            while i < n - 5:
                j = min(n, i + max(6, int(n * whole * r.uniform(0.25, 0.8))))
                e = np.sin(np.linspace(0.12, 1, j - i) * PI) ** 0.6
                self.stroke(Q[i:j], np.maximum(press[i:j] * e, 0.35))
                if r.random() < 0.5 and j - i > 3:
                    v = Q[j - 1] - Q[j - 3]
                    self.whip(*Q[j - 1], math.atan2(v[1], v[0]), r.uniform(10, 34), weight * 0.6, r.uniform(-0.15, 0.15), 0.35)
                i = j + max(2, int(n * (1 - whole) * r.uniform(0.15, 0.6)))

    # ---- effects on finished ink
    def ghost(self, a, b, away=16, past=60):
        """A low-pressure line beside the one from a to b, on finished ink: thin, broken, and running past the corners like a ruler that slipped."""
        r, a, b = self.r, np.array(a, float), np.array(b, float)
        u = (b - a) / np.hypot(*(b - a))
        n = np.array([-u[1], u[0]])
        p, q = a + n * away - u * past * r.uniform(0.5, 1.2), b + n * (away + r.uniform(-7, 7)) + u * past * r.uniform(0.5, 1.2)
        L, t = float(np.hypot(*(q - p))), 0.0
        while t < L:
            m = min(L, t + r.uniform(0.16, 0.42) * L)
            P = [tuple(p + (q - p) * x / L + n * 0.9 * math.sin(x / 37 + away)) for x in np.linspace(t, m, 24)]
            self.stroke(P, np.sin(np.linspace(0.1, PI - 0.1, 24)) ** 0.5 * r.uniform(0.8, 1.35))
            t = m + r.uniform(10, 46)

    def star(self, x, y, drop=120, size=16):
        """A drooping star on a dotted thread, on finished ink. A prop, not a curtain: one or two in a drawing."""
        r, v = self.r, y
        while v < y + drop - size * 1.7:
            self.dot(x + r.uniform(-0.4, 0.4), v, r.uniform(0.8, 1.15))
            v += r.uniform(5.5, 8)
        arms = ((1.5, -PI / 2), (0.17, -PI / 4), (0.72, 0), (0.17, PI / 4), (2.7, PI / 2), (0.17, 3 * PI / 4), (0.72, PI), (0.17, -3 * PI / 4))
        self.fill([(x + math.cos(a) * size * k, y + drop + math.sin(a) * size * k) for k, a in arms])

    def dust(self, box, angle=DOWN, amount=1.0, spread=34):
        """Let the ink inside box (x0, y0, x1, y1) crumble and drift along `angle`.

        It is whole at the edge it starts from and gone at the far edge.
        """
        x0, y0, x1, y1 = box
        k, c, s = self.scale, math.cos(angle), math.sin(angle)
        rng = np.random.default_rng(self.r.randrange(1 << 30))
        H, W = self.mask.shape
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / k
        inside = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
        corners = [px * c + py * s for px in (x0, x1) for py in (y0, y1)]
        a, b = min(corners), max(corners)
        f = np.clip((X * c + Y * s - a) / (b - a), 0, 1)
        grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 1.3 * k)
        grain /= grain.std()
        ys, xs = np.where((self.mask > 127) & inside)
        self.mask[inside & (grain < -2.4 + f * 7)] = 0
        if not len(ys):
            return
        for j in rng.choice(len(ys), int((b - a) * amount)):
            px, py = xs[j] / k, ys[j] / k
            t = float(np.clip((px * c + py * s - a) / (b - a), 0, 1))
            side, on = rng.normal(0, 3 + t * spread), rng.normal(0, 8) + t * 16
            if rng.random() < 1 - t * 0.45:
                self.dot(px + c * on - s * side, py + s * on + c * side, max(0.6, 2.7 * (1 - t) * rng.uniform(0.5, 1.15)))

    def shatter(self, a, b, shift=(26, 10), turn=0.12, gap=14):
        """Snap the ink along the line a-b and knock the half on its right aside.

        "Right" is as seen walking from a to b on screen. Swap a and b for the other half.
        """
        k = self.scale
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        H, W = self.mask.shape
        Y, X = np.mgrid[0:H, 0:W].astype(np.float32) / k
        along = (X - a[0]) * d[0] + (Y - a[1]) * d[1]
        across = -(X - a[0]) * d[1] + (Y - a[1]) * d[0]
        n = int(max(W, H) / k * 3)
        edge = _noise(n, 9, self.r) * 9 + _noise(n, 31, self.r) * 7
        across = across - edge[np.clip(along + n // 2, 0, n - 1).astype(int)].astype(np.float32)
        far = np.where(across > gap / 2, self.mask, 0).astype(np.uint8)
        self.mask[across > -gap / 2] = 0
        m = (a + b) / 2 * k
        M = cv2.getRotationMatrix2D((float(m[0]), float(m[1])), -math.degrees(turn), 1)
        M[:, 2] += np.array(shift) * k
        self.mask = np.maximum(self.mask, cv2.warpAffine(far, M, (W, H), flags=cv2.INTER_LINEAR))

    # ---- output
    def cut_off(self, margin=1.0):
        """The sides where ink runs into the edge of the sheet and gets sliced: left, right, top, bottom."""
        m, k = self.mask > 127, max(1, int(margin * self.scale))
        sides = {"left": m[:, :k], "right": m[:, -k:], "top": m[:k], "bottom": m[-k:]}
        return [name for name, strip in sides.items() if strip.any()]

    def _check(self):
        sides = [] if self.bleed else self.cut_off()
        if sides:
            warnings.warn(f"the drawing is cut off at the {', '.join(sides)}: use a bigger sheet and move everything in, "
                          "or set ink.bleed = True if that is intended", stacklevel=3)

    def crop(self, x0, y0, x1, y1):
        """A new Ink holding just that box."""
        k = self.scale
        out = Ink(x1 - x0, y1 - y0, k, 1)
        out.bleed = True
        out.mask = self.mask[round(y0 * k):round(y1 * k), round(x0 * k):round(x1 * k)].copy()
        return out

    def data_uri(self, ink=BONE, detail=0.18):
        """The SVG as a url(...) value for CSS."""
        return 'url("data:image/svg+xml;base64,' + base64.b64encode(self.svg(ink=ink, detail=detail).encode()).decode() + '")'

    def png(self, path, ink=BONE, paper=BLACK, size=None):
        """Flat picture. paper=None gives a transparent background. size=(w, h) in pixels."""
        self._check()
        m = self.mask if size is None else cv2.resize(self.mask, size, interpolation=cv2.INTER_AREA)
        i = np.array(_rgb(ink)[::-1], np.float32)
        if paper is None:
            out = np.dstack([np.broadcast_to(i.astype(np.uint8), (*m.shape, 3)), m])
        else:
            p, a = np.array(_rgb(paper)[::-1], np.float32), (m[..., None] / 255).astype(np.float32)
            out = np.round(p * (1 - a) + i * a).astype(np.uint8)
        cv2.imwrite(str(path), out)

    def path(self, detail=0.18):
        """SVG path data in tenths of a unit. Lower `detail` follows the ink more closely."""
        k, out = self.scale, []
        m = cv2.copyMakeBorder(self.mask, 1, 1, 1, 1, cv2.BORDER_CONSTANT)
        for C in contourpy.contour_generator(z=m).lines(127.5):
            P = cv2.approxPolyDP((C.astype(np.float32) - 0.5) / k, detail, True)[:, 0]
            if len(P) < 3 or abs(cv2.contourArea(P)) < 0.35:
                continue
            Q = np.round(P * 10).astype(int)
            D = np.diff(Q, axis=0)
            D = D[np.any(D != 0, axis=1)]
            out.append("M%d %dl" % tuple(Q[0]) + " ".join("%d %d" % tuple(v) for v in D).replace(" -", "-") + "z")
        return "".join(out)

    def svg(self, path=None, ink=BONE, paper=None, detail=0.18):
        """One flat vector shape. Returns the markup and writes it when `path` is given."""
        self._check()
        w, h = self.w, self.h
        bg = f'<rect width="{w * 10}" height="{h * 10}" fill="{paper}"/>' if paper else ""
        text = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w * 10} {h * 10}" width="{w}" height="{h}">{bg}'
                f'<path fill="{ink}" fill-rule="evenodd" d="{self.path(detail)}"/></svg>')
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
        return text


class Sigil:
    """The form under the ink. Strokes melt into each other where they cross.

    `melt` is how far that webbing reaches: 2 for small work, 2.7 normally, 4 for heavy joints.
    """

    def __init__(self, w, h, seed=1, melt=2.7):
        self.w, self.h, self.melt, self.seed = w, h, melt, seed
        self.r = random.Random(seed)
        self.field = np.zeros((h, w), np.float32)
        self.tips, self.guides, self.chains = [], [], []

    def add(self, points, widths):
        """Any stroke at all: points plus one width per point. Everything below uses this."""
        P, R = _resample(points, 1.6, np.asarray(widths, float) / 2)
        reach = 20
        x0, y0 = np.maximum(np.floor(P.min(0) - reach - R.max()), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(P.max(0) + reach + R.max()), (self.w, self.h)).astype(int)
        if x1 <= x0 or y1 <= y0:
            return
        D = np.full((y1 - y0, x1 - x0), 99.0, np.float32)
        for c in range(0, len(P), 16):
            q, rr = P[c:c + 17], R[c:c + 17]
            pad = reach + rr.max()
            a0, b0 = np.maximum(np.floor(q.min(0) - pad), (x0, y0)).astype(int)
            a1, b1 = np.minimum(np.ceil(q.max(0) + pad), (x1, y1)).astype(int)
            if a1 <= a0 or b1 <= b0:
                continue
            X, Y = np.arange(a0, a1)[None, :, None], np.arange(b0, b1)[:, None, None]
            d = (np.sqrt((X - q[:, 0]) ** 2 + (Y - q[:, 1]) ** 2) - rr).min(2)
            view = D[b0 - y0:b1 - y0, a0 - x0:a1 - x0]
            np.minimum(view, d, out=view)
        self.field[y0:y1, x0:x1] += np.exp(-D / self.melt)

    def _tip(self, P, length):
        for e, i in ((P[0], P[min(3, len(P) - 1)]), (P[-1], P[max(-4, -len(P))])):
            self.tips.append((e[0], e[1], math.atan2(e[1] - i[1], e[0] - i[0]), length))

    # ---- step 1: skeleton
    def line(self, x, y, angle, back, forward, width, overshoot=0.3):
        """A needle through (x, y), fattest there. Returns its points.

        `overshoot` leaves a fading construction line past each end; 0 for none.
        """
        L = back + forward
        n = max(16, int(L / 7))
        bow = self.r.uniform(-0.012, 0.012) * L  # nothing drawn by hand is quite straight
        c, q = math.cos(angle), math.sin(angle)
        P, W = [], []
        for t in np.linspace(0, 1, n):
            d = -back + L * t
            o = bow * math.sin(PI * t)
            e = t * L / max(back, 1) if d < 0 else (1 - t) * L / max(forward, 1)
            P.append((x + c * d - q * o, y + q * d + c * o))
            W.append(width * min(1, max(0, e)) ** 0.62 + 0.2)
        self.add(P, W)
        self.tips += [(*P[0], angle + PI, back * 0.2 + 8), (*P[-1], angle, forward * 0.2 + 8)]
        if overshoot:
            f = 1 + overshoot
            self.guides += [(P[0], (x - c * back * f, y - q * back * f)), (P[-1], (x + c * forward * f, y + q * forward * f))]
        return P

    def arc(self, cx, cy, radius, start, end, width, drift=0.12, squash=0.94):
        """An imperfect part of a circle. `drift` opens it into a spiral. Returns its points."""
        n = max(12, int(abs(end - start) * radius / 7))
        ph, tilt = self.r.uniform(0, 6), self.r.uniform(-0.2, 0.2)
        P, W = [], []
        for i in range(n + 1):
            t = i / n
            a = start + (end - start) * t
            q = radius * (1 + drift * (t - 0.5) + 0.018 * math.sin(t * 5 + ph))
            x, y = q * math.cos(a), q * math.sin(a) * squash
            P.append((cx + x * math.cos(tilt) - y * math.sin(tilt), cy + x * math.sin(tilt) + y * math.cos(tilt)))
            W.append(width * max(0, math.sin(PI * t ** 0.9)) ** 0.7 * (1 + 0.25 * math.sin(t * 13 + ph)) + 0.2)
        self.add(P, W)
        self._tip(P, 26)
        return P

    def curve(self, points, width, taper=0.75):
        """A smooth stroke through a few control points, for letters, stems and odd shapes."""
        C = np.asarray(points, float)
        C = np.vstack([2 * C[0] - C[1], C, 2 * C[-1] - C[-2]])
        P = []
        for i in range(1, len(C) - 2):
            for t in np.linspace(0, 1, 24, endpoint=False):
                a, b, c, d = C[i - 1:i + 3]
                P.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
        P = [tuple(p) for p in _resample(np.vstack([P, C[-2]]), 6)]
        T, ph = np.linspace(0, 1, len(P)), self.r.uniform(0, 6)
        self.add(P, [width * max(0, math.sin(PI * t)) ** taper * (1 + 0.2 * math.sin(t * 11 + ph)) + 0.2 for t in T])
        self._tip(P, 22)
        return P

    def bow(self, a, b, bend, width, wobble=0.012, ends=0.45):
        """A part of a circle from point a to point b: the easy way to make an outline meet up.

        `bend` is how far it bulges, as a share of its length: 0.1 is gentle, 0.5 a half circle.
        Positive bulges to the right as you look from a to b on screen, negative to the left.
        `ends` 0 gives it needle points, for strokes that stand alone or run past what they cross.
        """
        a, b = np.array(a, float), np.array(b, float)
        d, L = b - a, float(np.hypot(*(b - a)))
        side = np.array([-d[1], d[0]]) / L
        n, ph = max(12, int(L * (1 + abs(bend)) / 7)), self.r.uniform(0, 6)
        half = 2 * math.atan(2 * abs(bend)) if bend else 0
        P, W = [], []
        for t in np.linspace(0, 1, n):
            if half > 1e-3:
                R, f = L / (2 * math.sin(half)), (2 * t - 1) * half
                x, y = L / 2 + R * math.sin(f), R * (math.cos(f) - math.cos(half)) * (1 if bend > 0 else -1)
            else:
                x, y = L * t, 0
            y += L * wobble * math.sin(t * 9 + ph) * math.sin(PI * t)
            P.append(tuple(a + d / L * x + side * y))
            W.append(width * (ends + (1 - ends) * math.sin(PI * t) ** (1 if ends else 0.6)) * (1 + 0.2 * math.sin(t * 13 + ph)) + 0.2)
        self.add(P, W)
        if ends < 0.2:
            self._tip(P, 12 + L * 0.06)
        return P

    def sway(self, a, b, first=1.9, second=-1.2, width=9, turn=0.4, curl=0.6):
        """An S: one stroke from a to b that bends one way, changes its mind and bends the other way. It never forks.

        `first` and `second` are how far each half turns, in radians. Opposite signs make an S, and unequal sizes make it look drawn:
        about 1 is a lazy sweep, 2 a half circle, 3 or more a hook. `turn` is where along the stroke it changes, 0 to 1.
        `curl` winds the start and end tighter than the middle, as a wrist does. Returns its points, for dress() and drops().
        """
        a, b, n = np.array(a, float), np.array(b, float), 160
        t = np.linspace(0, 1, n)
        k = np.where(t < turn, first / turn * (1 + curl * (1 - 2 * t / turn)), second / (1 - turn) * (1 + curl * (2 * (t - turn) / (1 - turn) - 1)))
        soft = max(3, int(n * 0.14)) | 1                             # the change of mind is gradual
        k = np.convolve(np.pad(k, soft // 2, "edge"), np.ones(soft) / soft, "valid")
        h = np.cumsum(k) / n + 0.05 * np.sin(t * 8 + self.r.uniform(0, 6))
        P = np.vstack([[0, 0], np.cumsum(np.c_[np.cos(h), np.sin(h)][1:], 0)])
        u, v = P[-1], b - a
        if np.hypot(*u) < n * 0.08:
            raise ValueError("this S curls back onto its own start: use smaller turns")
        z = complex(*v) / complex(*u)                                # turn and scale it so it ends exactly on b
        P = a + np.c_[P[:, 0] * z.real - P[:, 1] * z.imag, P[:, 0] * z.imag + P[:, 1] * z.real]
        P, ph = _resample(P, 6), self.r.uniform(0, 6)
        t = np.linspace(0, 1, len(P))
        self.add(P, width * np.sin(PI * t ** 0.85).clip(0) ** 0.7 * (1 + 0.22 * np.sin(t * 12 + ph)) + 0.2)
        P = [tuple(q) for q in P]
        self._tip(P, 26)
        return P

    def bar(self, a, b, width=12, over=22, ends=0.0):
        """A straight member of something built, from a to b. It runs `over` past both corners and is only just not ruler-straight."""
        a, b = np.array(a, float), np.array(b, float)
        u = (b - a) / np.hypot(*(b - a))
        return self.bow(tuple(a - u * over), tuple(b + u * over), self.r.uniform(-0.004, 0.004), width, wobble=0.0012, ends=ends)

    def flare(self, p, angle, radius, side=1, sweep=2.9, width=10, grow=0.5, hook=0):
        """A half circle that peels off a line at p: it leaves in the line's own direction, then turns to one side and opens.

        This is where something straight gets its flow. Start it mid-way or at a joint, so the line
        carries on past it. On the very tip it reads as part of the structure. Use a few, all of different sizes.
        """
        n = 70
        t = np.linspace(0, 1, n)
        h = angle + side * sweep * t ** 0.92 + 0.03 * np.sin(t * 9 + self.r.uniform(0, 6))
        step = radius * sweep * (1 + grow * (t - 0.5)) / n
        P = np.array(p, float) + np.c_[np.cumsum(np.cos(h) * step), np.cumsum(np.sin(h) * step)]
        self.add(P, width * (1 - t ** 1.6) ** 0.8 * np.clip(0.45 + t * 4, 0, 1) + 0.3)
        P = [tuple(q) for q in P]
        self._tip(P, 22)
        if hook:
            i = int(n * 0.6)
            self.hook(*P[i], h[i] - side * 1.2, hook, 5.5, -side)
        return P

    def blade(self, a, b, belly, width=5, lean=0.0):
        """A thorn-shaped leaf from a to b: two bows that never match. For feathers, petals, horns and claws.

        `belly` is how fat it is, as a share of its length. `lean` bends the whole blade.
        """
        u = self.r.uniform
        near = self.bow(a, b, lean + belly * u(0.4, 0.7), width, ends=0.15)
        k = u(0.8, 1.04)  # one side stops short or runs on
        self.bow(a, (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k), lean - belly * u(0.3, 0.6), width * u(0.7, 1.1), ends=0.1)
        return near

    # ---- step 2: small shapes
    def hook(self, x, y, angle, size, width=7, side=1, turn=4.4):
        """A curl that leaves (x, y) at `angle` and winds to one side (1 or -1)."""
        n = max(16, int(size * 1.2))
        P, W = [], []
        for i in range(n + 1):
            t = i / n
            P.append((x, y))
            bead = 2.4 * math.exp(-((t - 0.86) / 0.09) ** 2) if size > 17 else 0
            W.append(width * (0.25 + 0.75 * (1 - t) ** 1.6) * (1 - t ** 9) + bead + 0.3)
            x += math.cos(angle) * size * 3 / n
            y += math.sin(angle) * size * 3 / n
            angle += side * turn * (0.12 + 1.76 * t) / n
        self.add(P, W)

    def diamond(self, x, y, angle, length, width):
        """A four-pointed spark."""
        T = np.linspace(-1, 1, 14)
        for a, l, w in ((angle, length, width), (angle + PI / 2, length * 0.42, width * 0.8)):
            self.add([(x + math.cos(a) * l * t, y + math.sin(a) * l * t) for t in T], [w * (1 - abs(t)) ** 1.2 + 0.2 for t in T])

    def cross(self, x, y, angle, length, width=8):
        """A crossbar with uneven arms and little ticks on them."""
        u = self.r.uniform
        self.line(x, y, angle, length * u(0.8, 1.25), length * u(0.8, 1.25), width, 0.4)
        for m in (-1, 1):
            if self.r.random() < 0.75:
                d = length * u(0.45, 0.8) * m
                self.line(x + math.cos(angle) * d, y + math.sin(angle) * d, angle + PI / 2, length * u(0.1, 0.24), length * u(0.1, 0.24), width * 0.6, 0.2)

    def dress(self, points, every=58, size=(12, 32), width=7, sides=(1, -1), skip=0.08, end=0.92):
        """Hooks growing from a stroke, uneven in size and spacing. `points` is what line/arc/curve return."""
        r, P = self.r, np.asarray(points, float)
        S = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        d = S[-1] * skip + r.uniform(0, every)
        while d < S[-1] * end:
            i = min(int(np.searchsorted(S, d)), len(P) - 2)
            v = P[i + 1] - P[max(0, i - 1)]
            h, side, z = math.atan2(v[1], v[0]), r.choice(sides), r.uniform(*size)
            back = r.random() < 0.5
            s = -side if back else side
            self.hook(*P[i], h + (PI if back else 0) + s * r.uniform(0.5, 0.95), z, width * r.uniform(0.8, 1.15), s * r.choice([1, 1, -1]), r.uniform(3.2, 5.6))
            if r.random() < 0.4:
                self.hook(*P[i], h + (0 if back else PI) - s * r.uniform(0.5, 0.9), z * 0.62, width * 0.8, -s, 4.4)
            d += every * r.uniform(0.5, 1.7)

    def drops(self, points, count=9, length=130, start=0.1, end=0.9, angle=DOWN, width=5.2):
        """Thin needles and dotted chains hanging off a stroke at uneven lengths."""
        r = self.r
        for i in range(count):
            f = start + (end - start) * (i + r.uniform(-0.2, 0.2)) / max(1, count - 1)
            x, y = points[int(min(0.99, max(0, f)) * len(points))]
            l = length * r.uniform(0.35, 1.25)
            c, q = math.cos(angle), math.sin(angle)
            if r.random() < 0.22:
                self.chains.append((x + c * 8, y + q * 8, angle, l * 1.1))
                continue
            self.line(x, y, angle, r.uniform(6, 30), l, width, 0.25)
            if r.random() < 0.38:
                self.diamond(x + c * l * 0.72, y + q * l * 0.72, angle, r.uniform(9, 15), 7)

    def mirror(self, cx=None):
        """Reflect everything drawn so far across x = cx (default: the middle).

        Call it before ink(): the form becomes symmetric while the pen stays uneven.
        """
        cx = self.w / 2 if cx is None else cx
        M = np.float32([[-1, 0, 2 * cx - 1], [0, 1, 0]])
        flipped = cv2.warpAffine(self.field, M, (self.w, self.h), flags=cv2.INTER_NEAREST)
        self.field = np.maximum(self.field, flipped)
        f = lambda x: 2 * cx - x
        self.tips += [(f(x), y, PI - a, l) for x, y, a, l in self.tips]
        self.guides += [((f(a[0]), a[1]), (f(b[0]), b[1])) for a, b in self.guides]
        self.chains += [(f(x), y, PI - a, l) for x, y, a, l in self.chains]

    def solid(self, scale=2.0, grow=0.0):
        """The filled silhouette, with no pen work, as an Ink. For anything shown under about 48 pixels.

        `grow` fattens the form a little so needles survive at 16 or 24 pixels.
        """
        I = Ink(self.w, self.h, scale, self.seed)
        F = np.log(np.maximum(self.field, 1e-9)) * self.melt + grow
        F = cv2.resize(cv2.GaussianBlur(F, (0, 0), 0.6), (I.mask.shape[1], I.mask.shape[0]), interpolation=cv2.INTER_CUBIC)
        I.mask = (np.clip(F * scale * 0.7 + 0.5, 0, 1) * 255).astype(np.uint8)
        return I

    # ---- step 3: linework
    def ink(self, scale=2.0, weight=1.0, gaps=1.0, light=(-0.55, -0.83), sheet=None):
        """Trace the form with a pen that presses unevenly, lifts, skips and trails dots.

        weight  line thickness        gaps  how often and how long the pen lifts
        light   where light comes from; lines facing away from it are heavier
        sheet   draw onto an existing Ink instead of a new one
        """
        r, I = self.r, sheet or Ink(self.w, self.h, scale, self.seed)
        F = cv2.GaussianBlur(np.log(np.maximum(self.field, 1e-9)) * self.melt, (0, 0), 0.9)  # above 0 is inside
        G = contourpy.contour_generator(z=F)
        light = np.array(light, float)

        def sample(P):
            q = np.clip(P.round().astype(int), 0, [self.w - 1, self.h - 1])
            return np.median(F[q[:, 1], q[:, 0]])

        for C in G.lines(0.0):
            Q = _resample(C, 1.5)
            n = len(Q)
            if n < 8:
                continue
            g = np.gradient(cv2.GaussianBlur(Q.astype(np.float32)[None], (0, 0), 1.6)[0], axis=0)
            h = np.arctan2(g[:, 1], g[:, 0])
            out = np.stack([-np.sin(h), np.cos(h)], 1)
            side = 1
            if sample(Q + out * 2) > sample(Q):
                out, side = -out, -1
            shade = np.clip(-(out @ light), 0, 1)
            bend = np.abs(np.convolve(np.angle(np.exp(1j * np.diff(h, append=h[-1]))), np.ones(9), "same"))[:n]
            Q = Q + out * (_noise(n, 9, r) * 0.75 + _noise(n, 34, r))[:, None]
            press = 1.05 + 0.55 * _noise(n, 22, r)
            i = r.randint(0, 12)
            while i < n:
                j = min(n - 1, i + int(r.triangular(12, 120, 38)))
                while j < n - 1 and bend[j] > 0.8:  # never lift the pen on a point
                    j += 1
                if j - i > 4:
                    t = np.linspace(0, 1, j - i)
                    ends = np.minimum(1, np.minimum(t, 1 - t) * (j - i) / 7)
                    I.stroke(Q[i:j], np.maximum(press[i:j] * (0.95 + 2.5 * shade[i:j] ** 1.6) * weight * (0.35 + 0.65 * ends), 0.55))
                    if r.random() < 0.42 and bend[j - 1] < 0.5:  # a flick off the form as the pen lifts
                        I.whip(*Q[j - 1], h[j - 1] + side * r.uniform(0.15, 0.5), r.uniform(6, 17), 2.6 * weight, r.uniform(-0.6, 0.6), n=10, power=1)
                gap = max(1, int(r.triangular(2, 17, 5) * gaps))
                q = j + 2
                while gap > 6 and q < min(n - 5, j + gap):  # dots carry on where the line stopped
                    l = r.choice([1, 1, 2, 3])
                    I.stroke(Q[q:q + l + 1] + out[q] * r.uniform(-1.6, 1.8), r.uniform(0.9, 1.9))
                    q += l + r.randint(2, 5)
                i = j + gap

        # broken flecks inside the thick parts
        for level, chance, wide in ((2.6, 0.36, 1.9), (4.6, 0.3, 1.3), (8.0, 0.5, 2.6), (12.0, 0.5, 2.2)):
            for C in G.lines(level):
                Q = _resample(C, 1.5)
                n, i = len(Q), r.randint(0, 15)
                while i < n - 3:
                    j = min(n - 1, i + int(r.triangular(1, 34, 5)))
                    m = j - i + 1
                    if m > 1 and r.random() < chance:
                        v = wide * weight * r.uniform(0.6, 1.1)
                        I.stroke(Q[i:j + 1], [v * math.sin(PI * (k + 0.6) / (m + 0.2)) + 0.45 for k in range(m)])
                    i = j + r.randint(4, 22)

        for x, y, a, l in self.tips:
            I.whip(x - math.cos(a) * 4, y - math.sin(a) * 4, a, l, 3.0 * weight, r.uniform(-0.03, 0.03))
        for x, y, a, l in self.chains:
            d = 0
            while d < l:
                px, py = x + math.cos(a) * d + r.uniform(-0.7, 0.7), y + math.sin(a) * d
                if r.random() < 0.2:
                    I.stroke([(px + 3.4 * math.cos(t), py + 3.4 * math.sin(t)) for t in np.linspace(0, 6.1, 14)], 1.2)
                    d += 11
                else:
                    I.dot(px, py, 0.9)
                    d += r.uniform(5, 7.5)
        for a, b in self.guides:  # construction lines, breaking up as they go
            a, b = np.array(a, float), np.array(b, float)
            L, d = float(np.hypot(*(b - a))), 0
            while d < L:
                l = r.uniform(6, 34) * (1 - d / L) + 1.2
                I.stroke([a + (b - a) * d / L, a + (b - a) * min(1, (d + l) / L)], [1.15, 0.8])
                d += l + r.uniform(3, 9) * (1 + d / L)
        return I
