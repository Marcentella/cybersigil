"""An animal in its own art style, dots or a clean silhouette, with a sigil growing out of it.

The animal and the sigil are two different drawings that share a page. The animal is only dots (or one solid shape),
the sigil is only the kit's broken line, and they meet in two or three places.

From a photo of a real animal:

    cat = Photo("cat.jpg", [(412, 220), (455, 260), ...])   # a rough outline, read off the picture yourself
    tone = cat.tone(dark=[left_eye, right_eye, nostril, mouth], pale=[muzzle, tongue], patches=[(brow, 0.6)], folds=[jaw])
    cat.preview(tone, "tone.png")                           # look before drawing: dark means more dots
    s = Sigil(1100, 1600, 5); ...; ink = s.ink()            # the sigil first
    clear(ink, cat.on_sheet(ink, x, y, scale))              # make room for the animal
    stipple(ink, tone, x, y, scale)                         # then the animal
    fade(ink, [(700, 400), (760, 470), ...])                # dots thin out along the line that takes over

For a true likeness of the whole coat instead of only its markings, on black or pale paper:

    tone = cat.portrait("black", dark=[eye, eye2], noses=[nose], white=teeth)     # the light is measured, see exposure()
    stipple(ink, tone, x, y, scale, size=(0.5, 1.22), air=7); fangs(ink, teeth, x, y, scale)
    ink.png("cat.png", ink=BONE, paper=BLACK)               # "black" needs pale ink on dark paper, "pale" the other way round

All shapes given to Photo, tone and portrait are lists of points in the photo's own pixels.

Run: python dotwork.py [output folder]  for one invented cat: dots with a light, medium and heavy sigil, and a silhouette.
"""
import math
import random
import sys
from pathlib import Path

import cv2
import numpy as np

from cybersigil import *
from cybersigil import _resample
from levels import smooth


def _step(v, a, b):
    q = np.clip((v - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def _shape(size, points, soft=0.0):
    """A filled polygon as an array from 0 to 1, with a soft edge if asked."""
    m = np.zeros(size, np.uint8)
    cv2.fillPoly(m, [np.round(np.asarray(points, float)).astype(np.int32)], 255, cv2.LINE_AA)
    return (cv2.GaussianBlur(m, (0, 0), soft) if soft else m).astype(np.float32) / 255


class Photo:
    """A real animal, cut out of its photo. `outline` is a rough polygon around it; the exact edge is found from there.

    keep   polygons that must stay in, such as a pale ear the cut-out loses against a pale wall
    drop   polygons that must go, such as a hand resting on the animal
    `mask` is the result, 1 inside. Always look at it: preview() shows it beside the tone.
    """

    def __init__(self, path, outline, keep=(), drop=()):
        img = cv2.imread(str(path), cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError(f"can't open {path} as a picture")
        self.img, (h, w) = img, img.shape[:2]
        k = min(1.0, 900 / max(h, w))
        small = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        rough = (_shape(small.shape[:2], np.asarray(outline, float) * k) > 0.5).astype(np.uint8)
        u = max(3, int(math.sqrt(rough.sum()) * 0.055))
        disc = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n | 1, n | 1))
        g = np.full(rough.shape, cv2.GC_BGD, np.uint8)
        g[cv2.dilate(rough, disc(u)) > 0] = cv2.GC_PR_BGD
        g[rough > 0] = cv2.GC_PR_FGD
        g[cv2.erode(rough, disc(int(u * 1.2))) > 0] = cv2.GC_FGD
        cv2.grabCut(small, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        m = ((g == 1) | (g == 3)).astype(np.uint8)
        m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, disc(u // 3)), cv2.MORPH_CLOSE, disc(u // 3)) & cv2.dilate(rough, disc(u // 2))
        n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        if n > 1:
            m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
        m = cv2.GaussianBlur(cv2.resize(m * 255, (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 2.5 / k)
        m = (m > 127).astype(np.uint8)
        for P in keep:
            m |= (_shape(m.shape, P) > 0.5).astype(np.uint8)
        for P in drop:
            m[_shape(m.shape, P) > 0.5] = 0
        self.mask, self.unit = m, math.sqrt(float(m.sum())) / 1100   # unit: every radius below follows the animal's size

    def _inside(self, x, radius):
        """A blur that never looks past the edge of the animal, so the room can't leak in."""
        w, f = self.mask.astype(np.float32), min(1.0, 4 / max(radius, 1e-3))
        a, b = (cv2.GaussianBlur(cv2.resize(q, None, fx=f, fy=f, interpolation=cv2.INTER_AREA), (0, 0), max(radius * f, 0.3)) for q in (x * w, w))
        return cv2.resize(a / (b + 1e-3), (x.shape[1], x.shape[0]))

    def coat_map(self, out="coat.png"):
        """Fur or shadow? Saves three pictures side by side: the cut-out, the same with the light taken out, and what looks like shade in red.

        In the middle one, colour that is still there is coat. Red areas are deep, narrow and colourless: creases between legs, under the
        chin or behind an arm. tone() already fades those. If red covers a real marking, bring it back with `patches`.
        If a shadow is still visible in the middle picture, name it in `shade`.
        """
        lab = cv2.cvtColor(cv2.bilateralFilter(self.img, 9, 34, 9), cv2.COLOR_BGR2LAB).astype(np.float32)
        L = np.log(lab[..., 0] / 255 + 0.03)
        flat = L - 0.85 * (self._inside(L, 60 * self.unit) - self._inside(L, 420 * self.unit))
        even = lab.copy()
        even[..., 0] = np.clip((np.exp(flat) - 0.03) * 255 * 1.15, 0, 255)
        for c in (1, 2):
            even[..., c] = np.clip(128 + (lab[..., c] - 128) * 1.8, 0, 255)
        even = cv2.cvtColor(even.astype(np.uint8), cv2.COLOR_LAB2BGR)
        red = self.img.astype(np.float32) * 0.45 + 130
        k = self._crease(L)[..., None]
        red = red * (1 - k) + np.array([40, 30, 220], np.float32) * k
        P = np.hstack([np.where(self.mask[..., None] > 0, a, 90).astype(np.uint8) for a in (self.img, even, red)])
        s = 900 / self.img.shape[0]
        cv2.imwrite(str(out), cv2.resize(P, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))

    def _crease(self, L):
        """0 to 1: where the photo is much darker than what lies on both sides of it. A stripe is a little darker, a crease is several times darker."""
        u = self.unit
        near = self._inside(L, 4 * u)
        f = min(1.0, 260 / max(L.shape))
        low = cv2.resize(near, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        m = cv2.resize(self.mask, (low.shape[1], low.shape[0]), interpolation=cv2.INTER_NEAREST)
        n = max(3, int(150 * u * f)) | 1
        low = np.where(m > 0, low, low[m > 0].min())                  # the background never counts as a bright side
        closed = cv2.morphologyEx(low, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)))
        deep = cv2.resize(_step(closed - low, 0.48, 1.0).astype(np.float32), (L.shape[1], L.shape[0]))
        return cv2.GaussianBlur(deep, (0, 0), 6 * u) * self.mask

    def tone(self, dark=(), pale=(), patches=(), folds=(), shade=(), warm=0.4, coat=0.0, fur=1.25, hairs=2.3, gaps=0.0, edge=1.0, seed=2):
        """How many dots go where, 0 to 1. Dots are the coat and the features. They are never the light in the room.

        dark     eyes, nostrils, the open mouth: the only parts that come close to black
        pale     parts that must stay paper, such as a white muzzle or a tongue
        patches  (polygon, strength 0 to 1) for real markings, outlined by eye. The only reliable way to draw grey or black patches
                 on a pale animal, because grey fur and grey shadow look the same to a computer
        folds    paths where fur parts, such as under the jaw or between toes
        warm     how much orange, brown or cream counts as coat. 0 for grey, black or white animals
        coat     how much plain darkness counts as coat. 0.4 when most of the animal is dark. 0 for a pale one, patches included
        fur, hairs   stripes and tufts, and single hairs
        shade    areas that are only shadow, such as under the chin or between two legs. They become a hint. See coat_map()
        gaps     deep shade, on purpose. Leave it at 0 unless two parts of the body can't be told apart
        edge     crumbs along the edge that let the eye close the shape. 0 for none. It is never an outline
        """
        u, size, M = self.unit, self.mask.shape, self.mask
        lab = cv2.cvtColor(cv2.bilateralFilter(self.img, 9, 34, 9), cv2.COLOR_BGR2LAB).astype(np.float32)
        L, hue = np.log(lab[..., 0] / 255 + 0.03), lab[..., 2] - 128
        far, mid, near = self._inside(L, 230 * u), self._inside(L, 70 * u), self._inside(L, 11 * u)
        T = warm * _step(self._inside(hue, 7 * u) - self._inside(hue, 260 * u), -1.5, 9)
        T += coat * _step(far - near, 0.0, 0.9)
        T += fur * np.clip(mid - near - 0.05, 0, 0.5) + hairs * np.clip(self._inside(L, 16 * u) - self._inside(L, 3.5 * u) - 0.02, 0, 0.3)
        T *= 1 - 0.85 * self._crease(L)
        for P in shade:
            T *= 1 - 0.8 * _shape(size, P, 12 * u)
        T += gaps * _step(far - L, 0.75, 1.7)
        for P in pale:
            T *= 1 - 0.7 * _shape(size, P, 9 * u)
        grain = np.clip(0.75 + 0.9 * (self._inside(L, 90 * u) - self._inside(L, 5 * u)), 0.35, 1.25)
        for P, v in patches:                                         # the photo's own texture, only inside the patch
            T = np.maximum(T, v * grain * _shape(size, P, 9 * u))
        r = np.random.default_rng(seed)
        for P in folds:                                              # short pulls of fur instead of a line
            z, Q = np.zeros(size, np.uint8), np.array(smooth(P))
            for i in range(0, len(Q), max(1, len(Q) // 34)):
                v = Q[min(i + 2, len(Q) - 1)] - Q[max(i - 2, 0)]
                a, l = math.atan2(v[1], v[0]) + PI / 2 + r.normal(0, 0.25), 55 * u * r.uniform(0.5, 1.3)
                a = a if math.sin(a) > 0 else a + PI                 # fur falls
                p = Q[i] + r.normal(0, 6 * u, 2)
                cv2.line(z, (int(p[0]), int(p[1])), (int(p[0] + math.cos(a) * l), int(p[1] + math.sin(a) * l)), 255, max(1, int(8 * u)))
            T = np.maximum(T, 0.3 * cv2.GaussianBlur(z, (0, 0), 3 * u) / 255)
        T = _soft_edges(T, M, u, edge, r)
        for P in pale:
            T *= 1 - 0.5 * _shape(size, P, 5 * u)
        for P in dark:
            T = np.maximum(T, 0.97 * _shape(size, P, 3 * u))
        return np.clip((T - 0.055) / 0.945, 0, 1) ** 0.8 * M

    def preview(self, tone, out="tone.png"):
        """The tone beside the cut-out. For looking at, not for delivering."""
        a = cv2.cvtColor((255 * (1 - tone)).astype(np.uint8), cv2.COLOR_GRAY2BGR)
        b = np.where(self.mask[..., None] > 0, self.img, 90)
        k = 900 / max(a.shape[:2])
        cv2.imwrite(str(out), cv2.resize(np.hstack([a, b.astype(np.uint8)]), None, fx=k, fy=k, interpolation=cv2.INTER_AREA))

    def exposure(self):
        """What the light in this photo does to the animal. portrait() corrects from these numbers, so a good photo is left alone.

        dark, middle, light, spread   how dark, average and light the fur is, 0 to 1, and the distance between the extremes
        side      0 to 1: how much of the light and shade is one slope from one side to the other. Above 0.25 it is lit from the side,
                  and half of the animal would come out as a shadow
        locks     how strongly single locks of fur stand out already. About 0.05 is soft or blurred, 0.15 crisp, 0.3 harsh
        burnt, lost   share of the fur with no detail left in it, in white and in black
        """
        g = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        on, u = self.mask > 0, self.unit
        lo, mid, hi = (float(v) for v in np.percentile(g[on], (3, 50, 97)))
        L = np.log(g + 0.03)
        soft = self._inside(L, 12 * u)
        y, x = np.nonzero(on)
        step = max(1, len(x) // 20000)
        x, y, v = x[::step].astype(float), y[::step].astype(float), soft[on][::step]
        A = np.c_[x - x.mean(), y - y.mean(), np.ones(len(x))]
        rest = v - A @ np.linalg.lstsq(A, v, rcond=None)[0]
        return {"dark": lo, "middle": mid, "light": hi, "spread": hi - lo, "side": float(1 - rest.var() / (v.var() + 1e-9)),
                "locks": float((self._inside(L, 2 * u) - soft)[on].std()), "burnt": float((g[on] > 0.965).mean()), "lost": float((g[on] < 0.035).mean())}

    def portrait(self, paper="black", dark=(), white=(), noses=(), sun=None, contrast=None, lift=0.5, detail=None):
        """A true likeness in dots, for black paper or pale paper. Returns a tone for stipple(), like tone().

        On black paper the dots are the light fur, so draw the sheet with pale ink. On pale paper they are the dark fur.
        tone() draws only markings and leaves the rest empty. This draws the whole coat.

        dark      eyes and the inside of the mouth. They stay black on either paper
        white     teeth and claws. They stay white on either paper. Draw them again afterwards with fangs()
        noses     a black nose. On black paper it keeps a faint rim, or it would vanish
        sun       how much of the light and shade to take out, 0 to 1
        contrast  local contrast to add, 0 to 4
        detail    how strongly single locks of fur stand out, 0 to 2
        lift      how far a very dark or very pale animal is pulled towards the middle. 0 keeps it as dark or pale as it was

        Leave sun, contrast and detail at None and they are measured with exposure(). Always look at the result: a big dark marking on one
        side can pass for side light. If a marking has faded, lower sun. If half the animal is a shadow, raise it.
        """
        if paper not in ("black", "pale"):
            raise ValueError("paper is black or pale")
        u, M, e = self.unit, self.mask, self.exposure()              # measured, never assumed
        sun = float(np.interp(e["side"], (0.12, 0.35), (0.2, 0.85))) if sun is None else sun
        contrast = float(np.interp(e["spread"], (0.3, 0.5, 0.7, 0.8), (3.0, 1.8, 0.6, 0.0))) if contrast is None else contrast
        detail = float(np.clip(0.13 / (e["locks"] + 0.01), 0.35, 1.4)) if detail is None else detail
        g = cv2.cvtColor(self.img, cv2.COLOR_BGR2GRAY).astype(np.float32)
        L = np.log(g / 255 + 0.03)                                   # light multiplies, so it is divided out
        broad = self._inside(L, float(np.interp(sun, (0.2, 0.85), (170, 75))) * u)
        g = np.clip((np.exp(L - sun * (broad - float(broad[M > 0].mean()))) - 0.03) * 255, 0, 400)
        if contrast > 0:
            flat = np.where(M > 0, g, self._inside(g, 12 * u))       # so the room behind it has no say
            c = cv2.createCLAHE(1 + contrast, (6, 6)).apply(np.clip(flat, 0, 255).astype(np.uint8)).astype(np.float32)
            g = g + (c - g) * min(0.6, 0.2 + contrast * 0.15)
        near = self._inside(g, 2.2 * u)
        lo, hi = np.percentile(near[M > 0], (2, 98))
        v = (g - lo) / max(hi - lo, 70)
        mid = float(np.clip(np.median(v[M > 0]), 0.05, 0.95))
        goal = float(np.clip(lift * 0.45 + (1 - lift) * e["middle"], 0.2, 0.68))
        v = np.clip(v, 0, 1) ** float(np.clip(math.log(goal) / math.log(mid), 0.5, 2.0))
        v = np.clip(v + detail * (0.75 * (v - self._inside(v, 4 * u)) + 0.5 * (v - self._inside(v, 16 * u))), 0, 1)
        if paper == "black":
            T = np.interp(v, (0, 0.2, 0.4, 0.6, 0.8, 1), (0, 0.04, 0.15, 0.36, 0.66, 0.97))
        else:
            T = np.interp(1 - v, (0, 0.2, 0.4, 0.6, 0.8, 1), (0, 0.03, 0.12, 0.32, 0.62, 0.95))
            D = cv2.distanceTransform(cv2.copyMakeBorder(M, 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1] / u
            T = np.maximum(T, 0.07 * np.exp(-D / 14))                # a few crumbs where pale fur meets pale paper
        T = T.astype(np.float32) * cv2.GaussianBlur(M.astype(np.float32), (0, 0), max(0.6, 1.2 * u))
        size = M.shape
        for P in noses:
            z = _shape(size, P)
            D = cv2.distanceTransform((z > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / u
            T = T * (1 - z) + z * ((0.14 + 0.36 * np.exp(-D / 6) + 0.3 * T) if paper == "black" else np.maximum(T, 0.8 - 0.35 * v))
        for P in dark:
            z = _shape(size, P, 2 * u)
            T = T * (1 - np.minimum(1, 1.15 * z)) if paper == "black" else np.maximum(T, 0.97 * z)
        for P in white:
            z = _shape(size, P, 0.8 * u)
            T = np.maximum(T, 0.97 * z) if paper == "black" else T * (1 - z)
        return np.clip(T, 0, 1).astype(np.float32)

    def on_sheet(self, ink, x, y, scale):
        """The cut-out placed on a sheet, for clear() and silhouette(). x, y is where the photo's corner goes."""
        return _place(self.mask * 255, ink, x, y, scale)


def _soft_edges(T, M, u, edge, r):
    """Tone gives out before the edge, nothing but features goes near black, and a few crumbs stay on the rim."""
    pad = cv2.copyMakeBorder(M, 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    D = cv2.distanceTransform(pad, cv2.DIST_L2, 5)[1:-1, 1:-1] / u
    h, w = M.shape
    cell = max(4, int(34 * u))
    lost = cv2.GaussianBlur(r.standard_normal((h // cell + 8, w // cell + 8)).astype(np.float32), (0, 0), 3)
    lost = _step(cv2.resize(lost / lost.std(), (w, h), interpolation=cv2.INTER_CUBIC), -1.0, 0.7)
    T = T * ((1 - np.exp(-((D / 13) ** 1.4))) * 0.8 + 0.2 * lost)
    T = np.where(T > 0.34, 0.34 + (T - 0.34) * 0.5, T)
    gy, gx = np.gradient(cv2.GaussianBlur(M.astype(np.float32), (0, 0), 26 * u))
    under = np.clip((gx * 0.62 - gy * 0.78) / (np.hypot(gx, gy) + 1e-5), 0, 1) ** 1.3
    return T + edge * (0.17 * under * np.exp(-D / 42) * (0.2 + 0.8 * lost) + 0.13 * (1 - under) * np.exp(-D / 12) * (0.3 + 0.7 * lost)) * (M > 0)


def _place(img, ink, x, y, scale):
    k = ink.scale
    M = np.float32([[scale * k, 0, x * k], [0, scale * k, y * k]])
    return cv2.warpAffine(img, M, ink.mask.shape[::-1], flags=cv2.INTER_AREA if scale * k < 1 else cv2.INTER_LINEAR)


def clear(ink, shape, gap=8):
    """Take the sigil out from under the animal, plus a little air. `shape` is from on_sheet() or outline_mask()."""
    n = int(gap * ink.scale) | 1
    ink.mask[cv2.dilate(shape, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))) > 100] = 0


def outline_mask(ink, *outlines):
    """A mask on the sheet from outlines in drawing units."""
    m = np.zeros_like(ink.mask)
    for P in outlines:
        cv2.fillPoly(m, [np.round(np.asarray(P, float) * ink.scale).astype(np.int32)], 255, cv2.LINE_AA)
    return m


def stipple(ink, tone, x=0, y=0, scale=1.0, size=(0.66, 1.42), air=15.0, seed=3):
    """Dots on finished ink: more and larger where the tone is dark, none at all where it is light.

    x, y, scale place the tone on the sheet. `size` is the smallest and largest dot radius, `air` how far apart they sit in light parts.
    """
    k = ink.scale
    t = np.clip(_place(tone.astype(np.float32), ink, x, y, scale), 0, 1)
    ys, xs = np.where(t > 0.004)
    if not len(ys):
        return
    x0, y0, w, h = xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1
    r, n = np.random.default_rng(seed), int(w * h * 0.95)
    taken = np.zeros((h + 80, w + 80), np.uint8)
    X, Y, U = r.uniform(0, w - 1, n), r.uniform(0, h - 1, n), r.random(n)
    C = t[y0 + Y.astype(int), x0 + X.astype(int)]
    ok = (C > 0.004) & (U < np.minimum(1, C / 0.13) ** 1.6)
    for a, b, c in zip(X[ok], Y[ok], C[ok]):
        i, j = int(a) + 40, int(b) + 40
        if taken[j, i]:
            continue
        rad = size[0] + (size[1] - size[0]) * c ** 1.2
        cv2.circle(taken, (i, j), int(round((rad * 2 + 1.3 + air * (1 - c) ** 3.4) * k / 2)), 255, -1)
        ink.dot((x0 + a) / k, (y0 + b) / k, rad)


def fangs(ink, teeth, x=0, y=0, scale=1.0, value=255, seed=6):
    """Teeth and claws as small shapes, never outlined: points stay sharp, the other corners are eased. Outline each one yourself, dots are too coarse for them.

    On black paper use value=255. On pale paper use value=0: they stay paper, and a few loose dots hint at the edge.
    """
    r = random.Random(seed)
    for q in teeth:
        q, out = np.asarray(q, float), []
        for i in range(len(q)):
            a, b, c = q[i - 1], q[i], q[(i + 1) % len(q)]
            n, m = (a - b) / (np.hypot(*(a - b)) + 1e-9), (c - b) / (np.hypot(*(c - b)) + 1e-9)
            f = 0.06 if np.dot(n, m) > 0.45 else 0.3
            out += [(1 - t) ** 2 * (b + (a - b) * f) + 2 * t * (1 - t) * b + t * t * (b + (c - b) * f) for t in np.linspace(0, 1, 6)]
        out = [(x + u * scale, y + v * scale) for u, v in out]
        ink.fill(out, value)
        if value:
            continue
        P = _resample(np.array(out + out[:1]), 0.5)                  # white on pale paper: a few loose dots along it
        mid, i = P.mean(0), r.uniform(0, 4)
        while i < len(P):
            d = P[int(i)] - mid
            if r.random() < 0.72:
                q = P[int(i)] + d / (np.hypot(*d) + 1e-9) * r.uniform(-0.2, 0.7)
                ink.dot(q[0], q[1], r.uniform(0.42, 0.66))
            i += r.uniform(4.2, 8.5)


def fade(ink, points, start=1.4, end=0.6, loose=4.0, seed=4):
    """Dots that crowd into a line and thin out along it: how a tail or a back turns into the sigil. End it where the line begins."""
    r, P = random.Random(seed), _resample(smooth(points), 1.0)
    i = 0.0
    while i < len(P):
        f = i / len(P)
        x, y = P[int(i)]
        ink.dot(x + r.gauss(0, loose * (1 - f) + 0.5), y + r.gauss(0, loose * (1 - f) * 0.6 + 0.3), start + (end - start) * f)
        i += 1.4 + 6 * f * r.uniform(0.6, 1.3)


def whisker(ink, x, y, angle, length, bend=0.2, seed=1):
    """A whisker is a single row of dots, never a stroke."""
    r, d = random.Random(seed), 0.0
    while d < length:
        f = d / length
        ink.dot(x + r.gauss(0, 0.3), y + r.gauss(0, 0.3), 1.0 - 0.4 * f)
        s = 3.4 + 2.6 * f + r.uniform(-0.4, 0.6)
        x, y, d = x + math.cos(angle + bend * f) * s, y + math.sin(angle + bend * f) * s, d + s


def silhouette(ink, shape, smoothing=4.0):
    """One clean, solid shape. Carve only what is needed with cut() and carve(): eyes, nose, mouth, where the legs part."""
    m = cv2.GaussianBlur(shape, (0, 0), smoothing * ink.scale).astype(np.float32)
    ink.mask = np.maximum(ink.mask, np.clip((m - 127) * 4 * smoothing + 127, 0, 255).astype(np.uint8))


def cut(ink, points, width=6, heavy=0.5):
    """A tapered stroke of paper through a silhouette. `heavy` is where along it the stroke is widest."""
    P = smooth(points)
    ink.stroke(P, np.sin(np.linspace(0, 1, len(P)) ** (math.log(0.5) / math.log(heavy)) * PI).clip(0) ** 0.75 * width + 0.3, 0)


def carve(ink, points, value=0):
    """A closed shape of paper, such as an eye or an open mouth. value=255 puts ink back, for a pupil or a tongue."""
    ink.fill(smooth(points, True), value)


# ---- an invented cat to look at: no photo, only a shape and a few stripes
CAT = [(332, 437), (346, 422), (348, 400), (345, 378), (351, 361), (367, 375), (388, 396), (391, 366), (402, 338), (422, 354), (446, 397), (470, 434), (502, 472), (556, 506), (605, 550), (640, 612),
       (660, 698), (673, 801), (674, 875), (660, 930), (624, 968), (541, 974), (451, 972), (435, 960), (402, 973), (364, 970), (359, 952), (388, 934), (402, 883), (402, 789), (388, 702), (367, 631),
       (361, 571), (381, 532), (394, 520), (370, 518), (332, 519), (312, 509), (306, 501), (314, 476)]
_TAIL = [(625, 938), (686, 963), (731, 1028), (737, 1118), (690, 1196), (611, 1243), (548, 1308), (527, 1398), (522, 1504)]
_BACK = [(682, 826), (676, 742), (649, 656), (611, 582), (587, 490), (604, 387), (672, 302), (781, 275), (889, 345), (947, 479), (934, 636), (858, 770), (781, 842)]
_STRIPES = [[(649, 636), (603, 656), (566, 692)], [(659, 709), (615, 717), (577, 746)], [(670, 793), (625, 788), (591, 806)], [(671, 873), (625, 858), (591, 869)], [(607, 553), (575, 569), (548, 600)],
            [(398, 765), (423, 761), (443, 770)], [(401, 832), (423, 826), (441, 835)], [(452, 411), (433, 428), (423, 451)], [(470, 443), (447, 459), (440, 482)]]
_HAUNCH, _LEG, _EYE = [(559, 717), (504, 757), (475, 826), (475, 899), (495, 943)], [(452, 739), (448, 826), (434, 905), (432, 955)], [(331, 477), (345, 482), (363, 477)]
AMOUNTS = ("light", "medium", "heavy")


def _tail(share):
    P = _resample(smooth(_TAIL), 4)
    t = np.linspace(0, 1, len(P))
    n = int(len(P) * share)
    return P[:n], ((30 * (1 - t) ** 1.15 + 1.2) * np.clip(t * 9 + 0.55, 0, 1))[:n]


def _setting(s, amount, o, tail_from=0.55):
    """The sigil around the cat. More always means more construction: needles, half circles, crosses and drops. Never thicker or solid strokes."""
    k, r = AMOUNTS.index(amount), s.r
    line, arc = (lambda x, y, *a: s.line(*o(x, y), *a)), (lambda x, y, *a: s.arc(*o(x, y), *a))
    def rays(P, cx, cy, marks):                                      # needles through an arc, no two alike
        for f, out, back, w in marks:
            x, y = P[int(f * len(P))]
            c = o(cx, cy)
            s.line(x, y, math.atan2(y - c[1], x - c[0]), back, out, w, 0.15)
    r.seed(11)
    line(505, 760, DOWN, 520, 560, 11, 0.1)
    line(480, 983, 0.012, 340, 400, 12, 0.2)
    c = arc(492, 1118, 158, 1.6, 4.5, 9, 0.22, 0.9)
    arc(512, 232, 54, -2.7, 1.3, 6, 0.3)
    e = arc(270, 905, 205, 1.05, 3.75, 9, 0.3, 0.86)
    for p, a, z, m in ((c[len(c) // 3], 2.2, 30, 1), (c[int(len(c) * 0.7)], 0.4, 20, 1), (e[int(len(e) * 0.42)], 1.2, 34, -1), (e[int(len(e) * 0.8)], 2.9, 16, 1)):
        s.hook(*p, a, z, 5.5, m)
    g = np.array(smooth([o(*p) for p in _BACK[4:]]))                  # the line that leaves the back
    s.add(g, 9 * np.sin(np.linspace(0.03, 0.99, len(g)) * PI) ** 0.7 + 0.4)
    G = lambda f: g[int(len(g) * f)]
    for f, a, z, m in ((0.36, 2.3, 34, 1), (0.44, 2.4, 15, -1), (0.76, -2.0, 22, -1)):
        s.hook(*G(f), a, z, 5.5, m)
    s.cross(*o(505, 1235), RIGHT, 46, 7)
    s.diamond(*o(505, 170), DOWN, 26, 8)
    Q = np.array([o(*p) for p in smooth(_TAIL)])                      # and the tail, once it stops being a tail
    n = int(len(Q) * tail_from)
    s.add(Q[n:], np.linspace(7, 1, len(Q) - n))
    for f, a, z, m in ((0.66, 2.6, 30, 1), (0.8, 0.3, 24, -1), (0.57, 0.6, 34, 1)):
        s.hook(*Q[int(len(Q) * f)], a, z, 5, m)
    s.drops([o(x, 986) for x in range(640, 850, 6)], 3, 110, 0.25, 0.9, width=4)
    if k > 0:
        r.seed(32)
        p = s.sway(o(120, 900) if k < 2 else o(70, 900), o(70, 40) if k < 2 else o(-110, 10), 1.5, -2.3, 13, 0.58)       # up the left side, then away from the face: an S, not another part of a circle
        s.dress(p, 210, (12, 46), 7)
        rays(p, 455, 560, ((0.36, 120, 60, 7),))
        q = arc(640, 1010, 300, -0.35, 1.55, 12, 0.25)
        s.dress(q, 150, (10, 36), 6)
        s.sway(o(815, 880), o(660, 1520), 1.7, -2.1, 10, 0.52)       # an S that goes down with the tail, leans in and peels away
        line(505, 40, DOWN, 190, 150, 10, 0.2)
        s.cross(*o(505, 20), RIGHT, 96, 8)
        arc(505, 20, 58, -0.4, 3.3, 7, 0.15)
        for x, y, z, a, b in ((62, 690, 66, 0.3, 5.2), (150, 742, 37, 2, 6.9), (96, 792, 24, -1, 4), (20, 612, 30, 1, 6.2)):
            arc(x, y, z, a, b, 6, 0.12)                               # circles that touch
        s.drops(c, 6, 190, 0.35, 0.95, width=5)
        s.drops(q, 6, 170, 0.55, 0.98, width=5)
        s.bow(tuple(G(0.6)), tuple(G(0.6) + (120, 104)), 0.24, 9, ends=0)
        s.bow(tuple(G(0.2)), tuple(G(0.2) + (66, -150)), -0.2, 9, ends=0)
        s.cross(*o(250, 1187), 1.27, 40, 6)
    if k > 1:
        r.seed(43)
        a, b = arc(470, 560, 700, 2.35, 3.55, 12, 0.05), arc(590, 640, 640, -0.95, 0.62, 12, 0.06)   # unequal parts of two big circles
        rays(a, 470, 560, ((0.16, 40, 95, 7), (0.47, 110, 210, 9), (0.71, 30, 60, 6)))
        rays(b, 590, 640, ((0.3, 70, 150, 8), (0.52, 36, 70, 6), (0.83, 60, 235, 9)))
        for p, h, z, m in ((a[int(0.31 * len(a))], 2.0, 44, 1), (a[int(0.6 * len(a))], 0.2, 24, -1), (b[int(0.42 * len(b))], 2.8, 50, -1), (b[int(0.68 * len(b))], 0.4, 20, 1)):
            s.hook(*p, h, z, 6, m)
        s.cross(*a[int(0.86 * len(a))], 0.9, 52, 7)
        s.drops(b[int(len(b) * 0.7):], 4, 170, 0.1, 0.95, width=5)
        halo = arc(400, 418, 196, 2.35, 5.35, 9, 0.08)
        rays(halo, 400, 418, tuple((f, l, 14, 6) for f, l in ((0.1, 60), (0.2, 150), (0.31, 85), (0.4, 215), (0.53, 110), (0.61, 64), (0.74, 175), (0.87, 96))))
        line(505, 1420, DOWN, 220, 300, 14, 0.1)
        s.cross(*o(505, 1405), RIGHT, 205, 11)
        s.dress(arc(505, 1405, 104, -2.9, 2.6, 10, 0.2), 120, (10, 30), 6)
        for x, l, w in ((322, 96, 5), (352, 250, 8), (412, 330, 8), (566, 190, 6), (590, 300, 8), (668, 130, 5)):
            line(x, 1408, DOWN + r.uniform(-0.015, 0.015), 16, l, w, 0.2)
        line(250, 1190, -1.02, 360, 250, 9, 0.15)
        line(860, 1080, -1.95, 330, 300, 9, 0.15)


def cat(style="dots", amount="light", seed=11):
    """An invented seated cat in dots or as a silhouette, inside a light, medium or heavy sigil."""
    if style not in ("dots", "silhouette") or amount not in AMOUNTS:
        raise ValueError("style is dots or silhouette, amount is light, medium or heavy")
    (w, h), (dx, dy) = {"light": ((1100, 1780), (90, 110)), "medium": ((1440, 1880), (270, 250)), "heavy": ((1960, 2140), (540, 260))}[amount]
    o = lambda x, y: (x + dx, y + dy)
    at = lambda P: [o(*p) for p in P]
    s = Sigil(w, h, seed, melt=2.4)
    _setting(s, amount, o)
    ink = s.ink(gaps=0.8, weight=0.85)
    body = outline_mask(ink, at(smooth(CAT, True)))
    tail = Ink(w, h, ink.scale)
    P, W = _tail(0.72 if style == "dots" else 0.62)
    tail.stroke(at(P), W)
    short = Ink(w, h, ink.scale)
    P5, W5 = _tail(0.55)
    short.stroke(at(P5), W5 + 6)
    clear(ink, np.maximum(body, short.mask), 8)
    shape = np.maximum(body, tail.mask)
    if style == "silhouette":
        silhouette(ink, body, 1.5)
        ink.mask = np.maximum(ink.mask, tail.mask)
        for P, z, m in ((_HAUNCH, 8, 0.5), (_LEG, 7, 0.5), (_EYE, 6, 0.5), ([(409, 352), (420, 372), (424, 398)], 5, 0.5), ([(540, 560), (560, 590), (570, 626)], 4, 0.35), ([(585, 880), (600, 905), (604, 935)], 4, 0.4)):
            cut(ink, at(P), z, m)
        fade(ink, at([(626, 612)] + _BACK[3:7]), 2.4, 0.7, 1.5)
        return ink
    X = np.mgrid[0:shape.shape[0], 0:shape.shape[1]][1] / ink.scale - dx
    back = np.clip((X - 420) / 250, 0, 1)
    inside = (shape > 127).astype(np.uint8)
    soft = Ink(w, h, ink.scale)
    needle = lambda P, z: soft.stroke(at(smooth(P)), np.sin(np.linspace(0.05, PI - 0.05, len(smooth(P)))) ** 0.7 * z)
    for P in _STRIPES:
        needle(P, 19)
    T = 0.8 * cv2.GaussianBlur(soft.mask, (0, 0), 6 * ink.scale / 2).astype(np.float32) / 255 + 0.12 * back
    soft.mask[:] = 0
    needle(_HAUNCH, 9)
    needle(_LEG, 6)
    T = np.maximum(T, 0.6 * cv2.GaussianBlur(soft.mask, (0, 0), 4).astype(np.float32) / 255)
    T = _soft_edges(np.maximum(T, 0.5 * (tail.mask > 127)), inside, 0.9, 1.6, np.random.default_rng(seed))
    soft.mask[:] = 0
    needle(_EYE, 5)
    T = np.maximum(T * inside, soft.mask.astype(np.float32) / 255)
    stipple(ink, np.clip((T - 0.055) / 0.945, 0, 1) ** 0.8, 0, 0, 1 / ink.scale)
    fade(ink, at([(640, 640), (626, 612)] + _BACK[3:7]), 1.6, 0.7, 5)
    return ink


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for style, amount in (("dots", "light"), ("dots", "medium"), ("dots", "heavy"), ("silhouette", "light")):
        ink = cat(style, amount)
        ink.svg(out / f"cat-{style}-{amount}.svg", ink=BLACK)
        ink.png(out / f"cat-{style}-{amount}.png", ink="#12100e", paper="#ece8dc")
