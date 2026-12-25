"""Handwriting that looks like a page from someone's notebook.

    manuscript("the street is quiet tonight").svg("note.svg")   # your words, readable
    manuscript(words="lorem", lines=9).svg("lorem.svg")         # Latin filler
    manuscript(words="scribble", lines=14, mirror=True)         # texture, not language

Each word is one pen movement, so letters join and no two are the same.
Run: python manuscript.py [output folder]
"""
import random
import sys
import unicodedata
from pathlib import Path

import cv2
import numpy as np

from cybersigil import BONE, Ink, _noise

# What the pen passes through for each letter: (x, height), where 1 is the top of an "a". Then its width.
LETTERS = {
    'a': ([(.55, .86), (.2, .74), (.07, .34), (.25, .02), (.5, .3), (.64, .86), (.6, .3), (.74, .03)], .98),
    'b': ([(.22, .9), (.42, 1.9), (.29, 2.1), (.17, 1.4), (.15, .3), (.32, 0), (.56, .22), (.54, .7), (.44, .72)], .8),
    'c': ([(.26, .84), (.5, .9), (.54, .7), (.4, .9), (.14, .74), (.06, .36), (.2, .01), (.5, .1)], .78),
    'd': ([(.56, .8), (.2, .7), (.07, .3), (.27, .02), (.53, .4), (.76, 2.0), (.63, .6), (.7, .04)], .95),
    'e': ([(.1, .25), (.4, .58), (.34, .92), (.15, .7), (.12, .2), (.36, 0)], .68),
    'f': ([(.16, .5), (.46, 1.7), (.36, 2.05), (.22, 1.6), (.12, 0), (.02, -.9), (.18, -1.0), (.3, -.4), (.28, .05)], .66),
    'g': ([(.55, .86), (.2, .74), (.08, .35), (.27, .04), (.5, .35), (.63, .86), (.52, 0), (.28, -.95), (.02, -.85), (.25, -.25)], .95),
    'h': ([(.18, .8), (.4, 1.9), (.28, 2.1), (.16, 1.3), (.08, .02), (.2, .55), (.44, .86), (.54, .5), (.55, .04)], .84),
    'i': ([(.16, .5), (.28, .9), (.22, .3), (.34, .02)], .56),
    'k': ([(.18, .8), (.4, 1.9), (.28, 2.1), (.16, 1.3), (.08, .02), (.2, .5), (.48, .86), (.42, .52), (.22, .42), (.5, .04)], .8),
    'l': ([(.22, .9), (.42, 1.9), (.3, 2.12), (.18, 1.4), (.18, .3), (.34, 0)], .56),
    'm': ([(.1, .6), (.22, .88), (.19, .02), (.3, .6), (.49, .86), (.55, .4), (.52, .02), (.64, .6), (.84, .86), (.9, .4), (.92, .03)], 1.2),
    'n': ([(.1, .6), (.22, .88), (.19, .02), (.3, .6), (.5, .86), (.57, .4), (.6, .03)], .88),
    'o': ([(.45, .86), (.15, .66), (.09, .2), (.34, 0), (.6, .35), (.5, .8), (.46, .66), (.62, .62)], .84),
    'p': ([(.14, .6), (.24, .95), (.1, -.95), (.2, .5), (.46, .86), (.6, .42), (.4, .02), (.27, .12)], .8),
    'q': ([(.55, .86), (.2, .74), (.08, .35), (.27, .04), (.5, .35), (.63, .86), (.5, -.9), (.66, -.6)], .92),
    'r': ([(.12, .66), (.2, .98), (.34, .8), (.5, .78), (.44, .3), (.54, .03)], .74),
    's': ([(.18, .4), (.38, .98), (.5, .42), (.36, 0), (.12, .1), (.34, .05)], .68),
    't': ([(.18, .8), (.34, 1.55), (.25, .6), (.3, .04)], .54),
    'u': ([(.12, .5), (.22, .88), (.17, .25), (.34, .02), (.56, .35), (.66, .88), (.62, .3), (.74, .03)], .96),
    'v': ([(.1, .6), (.2, .86), (.3, .05), (.52, .5), (.55, .84), (.66, .7)], .8),
    'w': ([(.1, .5), (.2, .88), (.2, .1), (.4, .08), (.52, .7), (.54, .1), (.74, .1), (.84, .84), (.94, .68)], 1.06),
    'x': ([(.1, .6), (.24, .84), (.4, .1), (.56, .02)], .74),
    'y': ([(.12, .5), (.22, .88), (.18, .25), (.34, .04), (.55, .4), (.66, .88), (.52, -.1), (.26, -.95), (.04, -.8), (.28, -.2)], .92),
    'z': ([(.1, .75), (.44, .84), (.14, .05), (.38, -.1), (.2, -.9), (.05, -.6)], .7),
    'j': ([(.16, .5), (.3, .9), (.26, 0), (.08, -.95), (-.14, -.8), (.14, -.2), (.36, .1)], .56),
    '0': ([(.5, 1.5), (.2, 1.3), (.1, .5), (.3, 0), (.56, .4), (.58, 1.2), (.42, 1.52)], .86),
    '1': ([(.1, 1.1), (.34, 1.55), (.28, .8), (.24, .02)], .56),
    '2': ([(.1, 1.2), (.34, 1.52), (.52, 1.15), (.3, .5), (.08, .04), (.3, .1), (.62, .04)], .84),
    '3': ([(.12, 1.35), (.38, 1.52), (.46, 1.1), (.24, .82), (.52, .55), (.36, .02), (.06, .14)], .78),
    '4': ([(.32, 1.5), (.08, .62), (.34, .56), (.66, .62)], .84),
    '5': ([(.52, 1.5), (.22, 1.42), (.16, .86), (.46, .84), (.5, .3), (.26, 0), (.04, .14)], .78),
    '6': ([(.5, 1.5), (.18, 1.0), (.1, .3), (.32, 0), (.54, .35), (.36, .68), (.14, .4)], .8),
    '7': ([(.08, 1.38), (.3, 1.44), (.6, 1.46), (.36, .8), (.22, .02)], .8),
    '8': ([(.5, 1.3), (.3, 1.52), (.16, 1.15), (.46, .6), (.36, .02), (.1, .3), (.34, .8), (.52, 1.28)], .8),
    '9': ([(.5, 1.2), (.28, 1.5), (.12, 1.1), (.34, .8), (.52, 1.25), (.46, .6), (.3, .02)], .78),
}
CAPITALS = {  # the rest are enlarged small letters
    "I": ([(.42, 1.8), (.3, 1.0), (.2, .04)], .74),
    "T": ([(.5, 1.75), (.42, 1.0), (.26, .06), (.04, .14), (.24, .2), (.5, .05)], .8),
}
CROSS_4 = [(.44, 1.05), (.42, .5), (.4, .02)]
STRAIGHT = {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2026": "..."}
MARKS = {  # punctuation as (strokes, width); a one-point stroke is a dot
    ".": ([[(.1, .04)]], .3), ",": ([[(.14, .1), (.12, -.12), (.0, -.34)]], .3), ":": ([[(.12, .1)], [(.18, .7)]], .34),
    ";": ([[(.14, .1), (.12, -.12), (.0, -.34)], [(.18, .7)]], .34), "!": ([[(.3, 1.8), (.2, 1.0), (.14, .5)], [(.08, .04)]], .4),
    "?": ([[(.06, 1.4), (.3, 1.75), (.46, 1.35), (.22, .9), (.2, .5)], [(.14, .04)]], .6), "-": ([[(.0, .5), (.3, .54), (.55, .52)]], .7),
    "'": ([[(.1, 1.8), (.05, 1.45)]], .2), '"': ([[(.1, 1.8), (.05, 1.45)], [(.3, 1.8), (.25, 1.45)]], .4),
    "(": ([[(.34, 1.8), (.08, .8), (.2, -.3)]], .4), ")": ([[(.1, 1.8), (.3, .8), (.0, -.3)]], .4),
    "\u00bf": ([[(.5, .3), (.24, -.35), (.04, .1), (.26, .6), (.3, .85)], [(.36, 1.2)]], .6), "\u00a1": ([[(.1, -.4), (.18, .3), (.24, .7)], [(.3, 1.1)]], .4),
}
ACCENTS = {"\u0301": [(.0, 1.25), (.22, 1.6)], "\u0300": [(.2, 1.25), (.0, 1.6)], "\u0302": [(-.08, 1.25), (.1, 1.55), (.28, 1.25)],
           "\u0303": [(-.12, 1.3), (.04, 1.5), (.2, 1.32), (.38, 1.52)], "\u0327": [(.05, -.02), (.12, -.25), (-.05, -.4)]}
LOREM = ("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua "
         "ut enim ad minim veniam quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat duis aute irure "
         "dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur excepteur sint occaecat cupidatat "
         "non proident sunt in culpa qui officia deserunt mollit anim id est laborum").split()


def _clean(text):
    for a, b in STRAIGHT.items():
        text = text.replace(a, b)
    return unicodedata.normalize("NFD", text)


def missing(text):
    """The characters this hand can't write. Check it before drawing somebody's words."""
    known = set(LETTERS) | set(MARKS) | set(ACCENTS) | {"\u0308"}
    return sorted({c for c in _clean(text).lower() if not c.isspace() and c not in known})


def _spline(P, n=9):
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t, out = np.linspace(0, 1, n, endpoint=False)[:, None], []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-1:]])


class Hand:
    """Somebody's handwriting. `loose` is wobble, `slant` lean, `stretch` width, `link` the space between letters."""

    def __init__(self, seed=5, size=9.0, stretch=1.35, slant=0.7, loose=0.05, link=0.32):
        self.r, self.size, self.stretch, self.slant, self.loose, self.link = random.Random(seed), size, stretch, slant, loose, link

    def word(self, word):
        """One word as pen strokes in letter units, and how far it moves the pen along."""
        r, strokes, P, x, tall = self.r, [], [], 0.0, self.r.uniform(.92, 1.08)
        loose = lambda: self.loose * (1.5 if r.random() < .2 else 1)

        def lift():
            nonlocal P
            if P:
                P.append((P[-1][0] + r.uniform(.05, .3), .24 + r.uniform(-.1, .2)))
                strokes.append(P)
            P = []

        last = 0.0
        for ch in _clean(word):
            low = ch.lower()
            if ch in MARKS:
                lift()
                shapes, w = MARKS[ch]
                strokes += [[(x + px, py) for px, py in s] for s in shapes]
                x += w + self.link * .5
            elif ch in ACCENTS:
                strokes.append([(last + px, py + r.uniform(-.05, .05)) for px, py in ACCENTS[ch]])
            elif ch == "\u0308":
                strokes += [[(last - .08, 1.4)], [(last + .22, 1.42)]]
            elif low in LETTERS:
                special = ch in CAPITALS
                shape, w = CAPITALS[ch] if special else LETTERS[low]
                big = 1 if special else 1.5 if ch != low and max(p[1] for p in shape) < 1.3 else 1.12 if ch != low else 1
                k, v, z = r.uniform(.9, 1.14) * (1 + (big - 1) * .7), r.uniform(.9, 1.08) * tall * big, loose()
                if ch.isdigit() or ch != low:
                    lift()
                if ch == low and not P and not ch.isdigit():
                    P = [(x - .24, .14 + r.uniform(-.05, .08))]
                P += [(x + px * k + r.gauss(0, z), py * v + r.gauss(0, z)) for px, py in shape]
                if ch in "ij":
                    strokes.append([(x + .42 + r.uniform(-.06, .14), 1.42 + r.uniform(-.08, .14))])
                if ch == "I":
                    lift()
                    strokes += [[(x + .12, 1.76), (x + .42, 1.82), (x + .8, 1.8)], [(x - .1, .02), (x + .2, .05), (x + .56, .08)]]
                if ch == "T":
                    lift()
                    strokes.append([(x - .15, 1.62), (x + .1, 1.84), (x + .6, 1.76), (x + 1.15, 1.92)])
                elif low == "t":
                    y = 1.12 * (big if big > 1.2 else 1)
                    strokes.append([(x + r.uniform(-.3, -.1), y + r.uniform(-.08, .06)), (x + .35, y + .06), (x + r.uniform(.65, 1.1), y + r.uniform(.02, .2))])
                if low == "x":
                    strokes.append([(x + .56 * k, .86 * v), (x + .3 * k, .4 * v), (x + .04, 0)])
                if ch == "4":
                    strokes.append([(x + px, py) for px, py in CROSS_4])
                last = x + w * k * .42
                x += w * k + self.link * r.uniform(.6, 1.25)
                if ch.isdigit():
                    strokes.append(P)
                    P = []
        lift()
        return strokes, x + .1

    def write(self, ink, text, x, y, width=None, weight=1.1, tilt=0.0, gap=1.1):
        """Write on an Ink sheet, y being the baseline. Stops at `width` and returns the words that didn't fit."""
        r, words, k = self.r, text.split(), self.size * self.stretch
        start, phase = x, r.uniform(0, 6)
        for i, w in enumerate(words):
            strokes, advance = self.word(w)
            if width and x > start and x + advance * k > start + width:
                return words[i:]
            drop = r.uniform(-.1, .1)
            for s in strokes:
                S = [(x + (px * self.stretch + py * self.slant) * self.size,
                      y - (py + drop + .06 * np.sin(px * .8 + phase)) * self.size + tilt * (x - start + px * self.size)) for px, py in s]
                if len(S) == 1:
                    ink.dot(*S[0], weight * .8)
                    continue
                C = _spline(S) if len(S) > 2 else np.linspace(S[0], S[1], 8)
                d = np.gradient(C, axis=0)
                down, n = np.clip(d[:, 1] / (np.hypot(*d.T) + 1e-6), -.2, 1), len(C)
                ends = np.minimum(1, np.minimum(np.arange(n) + 1.5, n - np.arange(n)) / 6)
                ink.stroke(C, weight * (.62 + .62 * np.maximum(down, 0) + .2 * _noise(n, 13, r)) * (.4 + .6 * ends))
            x += (advance + gap * r.uniform(.75, 1.35)) * k
        return []


def _scribble_word(r):
    return "".join(r.choice("nmrwvcsltdhbgpyf") + (r.choice("aeiou") if r.random() < .72 else "") for _ in range(r.choice([1, 2, 2, 3, 3, 4, 5])))


def strike(ink, x, y, length, r):
    """A word crossed out in a hurry."""
    for i in range(3):
        ink.stroke(_spline([(x + length * t, y + i * 3 + r.uniform(-4, 4)) for t in np.linspace(0, 1, 7)]), 1.05)


def wear(ink, seed=1, amount=0.3, grit=0.0):
    """A dry nib and old paper: the line starves in places, with specks near the writing if `grit` is above 0."""
    g, (h, w), k = np.random.default_rng(seed), ink.mask.shape, ink.scale / 3
    fine = cv2.GaussianBlur(g.standard_normal((h, w)).astype(np.float32), (0, 0), 1.5 * k)
    step = max(4, int(24 * k))
    broad = cv2.GaussianBlur(cv2.resize(g.standard_normal((h // step + 2, w // step + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC), (0, 0), 6 * k)
    ink.mask[(fine / fine.std() * .75 + broad / broad.std() * .8) > 2.5 - amount] = 0
    if grit:
        near = cv2.GaussianBlur((ink.mask > 127).astype(np.float32), (0, 0), 26 * k)
        for y, x in zip(*np.where(g.random((h, w)) < near / max(near.max(), 1e-6) * grit)):
            ink.dot(x / ink.scale, y / ink.scale, float(g.choice([.3, .3, .5, .9])))


def manuscript(text=None, words=None, width=640, lines=12, size=9.0, seed=5, weight=1.1, leading=4.6,
               mirror=False, struck=0, worn=0.3, grit=0.0006, scale=3):
    """A page of handwriting on an Ink sheet that is as tall as it needs to be.

    words   "own" writes `text`, wrapped to the width and keeping its line breaks
            "lorem" writes Latin filler
            "scribble" writes marks with the rhythm of language and no meaning
    lines   how many lines of filler (ignored for your own text)
    mirror  flip it like writing seen through the back of the page. Nobody will read it easily
    struck  how many places to cross out. Leave at 0 for text that has to be read
    """
    words = words or ("own" if text else "scribble")
    if words not in ("own", "lorem", "scribble"):
        raise ValueError('words must be "own", "lorem" or "scribble"')
    r, step, margin = random.Random(seed), size * leading, size * 2.6
    own = words == "own"
    if own:
        if not (text or "").strip():
            raise ValueError("own words need some text")
        if missing(text):
            raise ValueError("this hand has no shape for: " + " ".join(missing(text)))
    hand = Hand(seed, size, loose=.035 if own else .05 if words == "lorem" else .12, slant=.6 if own else .75, stretch=1.45 if own else 1.38)
    if own:
        queue = [p.split() for p in text.strip().split("\n")]
        rows = sum(max(1, int(len(" ".join(p)) * size * 1.75 / (width - 2 * margin)) + 2) for p in queue)
    else:
        rows, at = lines, r.randrange(len(LOREM)) if seed % 2 else 0
    ink = Ink(width, int(rows * step + margin * 2 + size * 2), scale, seed)
    y, used = margin + size * 1.8, []

    def row(text, left, room):
        nonlocal y
        hand.size = size * r.uniform(.96, 1.04) if own else size * r.uniform(.93, 1.08)
        rest = hand.write(ink, text, left, y, room, weight, r.uniform(-.012, .006) if own else r.uniform(-.03, .01), 1.25 if own else 1.0)
        used.append((left, y))
        y += step
        return rest

    if own:
        for p in queue:
            if not p:
                y += step * .7
            while p:
                p = row(" ".join(p), margin + r.uniform(0, size * .8), width - 2 * margin - size)
    else:
        for i in range(rows):
            left = margin + r.uniform(0, size * 5)
            if words == "lorem":
                t = [LOREM[(at + j) % len(LOREM)] for j in range(40)]
                at += 40 - len(row(" ".join(t), left, width - left - margin))
            else:
                row(" ".join(_scribble_word(r) for _ in range(30)), left, (width - left - margin) * r.uniform(.6, 1))
    for left, base in r.sample(used, min(struck, len(used))):
        strike(ink, left + r.uniform(0, width * .35), base - size * .8, r.uniform(80, 130) * size / 9, r)
    bottom = min(ink.h, int(y - step + size * 2.4 + margin * .5))
    ink = ink.crop(0, 0, width, bottom)
    wear(ink, seed, worn * (.35 if own else 1), 0 if own else grit)
    if mirror:
        ink.mask = ink.mask[:, ::-1].copy()
    return ink


SAMPLE = "The street is quiet tonight. Somebody was singing two floors down, and I didn\u2019t close the door. It was enough to know.\n\n\u00bfMa\u00f1ana? Quiz\u00e1s a las 7:45, jugo y pan."

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, page in {"own": manuscript(SAMPLE, size=12), "lorem": manuscript(words="lorem", lines=9), "scribble": manuscript(words="scribble", lines=12, struck=2, mirror=True)}.items():
        page.svg(out / f"manuscript-{name}.svg", ink=BONE)
        page.png(out / f"manuscript-{name}.png")
