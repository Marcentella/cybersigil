"""Built things, from a cross up: a table, a window over a table, a city lamp.

    s = Sigil(1300, 1500, 3, melt=2.2)
    s.bar((170, 560), (1130, 560), 17); s.bar((650, 470), (650, 1150), 10)     # 1 the cross: two lines
    s.bar(...)                                                                 # 2 the rest of the structure, straight
    joints(...)                                                                # 3 curves that ease one line into another, an S through a crossing, a cross at each end
    ink = s.ink(gaps=0.75, weight=0.92)
    ink.ghost((170, 560), (1130, 560), -22); ink.star(420, 610, 210)           # 4 low-pressure lines, a drooping star or two

Run: python built.py [output folder]
"""

import sys
from pathlib import Path

from cybersigil import *


class _Sheet:
    """A Sigil that also keeps the ghost lines and stars, which can only go on once the ink is dry."""

    def __init__(self, w, h, seed):
        self.s, self.after = Sigil(w, h, seed, melt=2.2), []
        self.flare = self.s.flare

    def bar(self, a, b, width, over=22, ends=0.0):
        self.s.bar(a, b, width, over, ends)
        return self

    def ghost(self, *a):
        self.after.append(("ghost", a))

    def star(self, *a):
        self.after.append(("star", a))

    def done(self):
        ink = self.s.ink(gaps=0.75, weight=0.92)
        for name, a in self.after:
            getattr(ink, name)(*a)
        return ink


def table():
    t = _Sheet(1560, 1500, 3)
    s = t.s
    t.bar((300, 560), (1260, 560), 17, 40).bar((340, 596), (1222, 598), 8, 14)
    t.bar((420, 560), (392, 1290), 14, 26).bar((1140, 560), (1170, 1290), 13, 26)
    t.bar((406, 1040), (1156, 1036), 9, 34).bar((780, 470), (780, 1150), 10, 30)
    s.cross(780, 1040, 0, 46, 8)
    s.diamond(780, 560, DOWN, 46, 13)
    for x in (392, 1170):
        s.line(x, 1306, 0.0, 40, 44, 9, 0.1)
    for a, b, d in (
        ((300, 560), (1260, 560), -22),
        ((300, 560), (1260, 560), -34),
        ((420, 560), (392, 1290), 24),
        ((1140, 560), (1170, 1290), -24),
        ((406, 1040), (1156, 1036), 19),
        ((780, 470), (780, 1150), -15),
    ):
        t.ghost(a, b, d, 80)
    for x, l, z in ((946, 190, 17),):
        t.star(x, 610, l, z)
    joints(t, 780, 560, 2.2, fall=218, flip=-1)
    return t.done()


def panes(t, x0, x1, y0, y1, apex, n=5):
    s = t.s
    m = (x0 + x1) / 2
    t.bar((x0, y1), (x0, y0), 13, 18).bar((x1, y1), (x1, y0), 12, 18)
    s.bow((x0, y0 + 4), (m - 3, apex), -0.15, 13, ends=0.08)
    s.bow((x1, y0), (m + 3, apex - 4), 0.155, 12, ends=0.08)
    t.bar((m, apex - 60), (m, y1), 9, 40)
    for i in range(n):
        y = y0 + (y1 - y0) * i / n
        t.bar((x0, y), (x1, y + 2), 8 if i else 10, 12)
    q = (x1 - x0) / 4
    t.bar((m - q, y0 - 10), (m - q, y1), 5.5, 0).bar((m + q, y0 - 10), (m + q, y1), 5.5, 0)
    t.bar((x0 - 50, y1), (x1 + 50, y1 + 2), 15, 24)


# Curves that belong to the joints, in units of one half table width: (0, 0) is where the middle post meets the top.
# Each easing curve carries one line into the next, the long S goes through the crossing below, and the small ones grow off them.
EASE = [  # points, width, which joint they are measured from: middle top, left leg, right leg, crossing
    ([(-1, -78), (-4, -52), (-12, -31), (-21, -15), (-40, -7)], 10, "top"),
    ([(3, -32), (8, -20), (18, -13), (36, -10)], 8, "top"),
    ([(0, -72), (3, -88), (15, -95), (27, -93), (31, -84)], 7.5, "top"),
    ([(0, 50), (6, 36), (20, 25), (37, 21), (50, 28), (55, 44)], 9, "top"),
    ([(0, 74), (2, 60), (8, 45), (21, 34), (43, 26), (68, 20)], 11, "left"),
    ([(18, 36), (36, 30), (53, 31), (64, 40), (63, 52), (51, 56)], 7.5, "left"),
    ([(4, 62), (8, 42), (16, 25), (30, 17), (46, 19), (56, 30), (57, 43)], 10, "right"),
    ([(66, 28), (61, 44), (68, 60), (82, 74)], 7, "right"),
    ([(-20, -78), (-3, -76), (15, -66), (28, -48), (29, -30), (19, -14), (0, 1), (-12, 13), (-14, 27), (-6, 39), (8, 45)], 13, "cross"),
    ([(28, -86), (23, -72), (25, -58), (41, -46)], 7, "cross"),
    ([(-29, -4), (-15, -10), (-8, -21)], 6.5, "cross"),
    ([(-40, -2), (-23, -5), (-12, -17), (-7, -35), (-11, -55), (-19, -71), (-23, -86), (-15, -99)], 10.5, "low"),
    ([(-42, -62), (-33, -69), (-19, -69)], 6.5, "low"),
]


def joints(t, x, y, k, half=162, fall=127, lean=5, flip=1, reach=236):
    """The curves of EASE at the joints of a table. x, y is the middle of its top, half and fall the size of its frame, in the same units as EASE. flip=-1 mirrors it."""
    at = {"top": (0, 0), "left": (-half, 0), "right": (half, 0), "cross": (0, fall), "low": (half + lean, fall)}
    for points, width, joint in EASE:
        a, b = at[joint]
        t.s.curve([(x + flip * (a + u) * k, y + (b + v) * k) for u, v in points], width, 0.55)
    # outward: a cross at each end of the top, uneven, so the table reaches past its own legs
    for u, up, down, bar, left, right, w in ((-reach, 69, 56, -40, 44, 54, 10), (reach - 4, 53, 47, -17, 24, 74, 9)):
        t.s.line(x + flip * u * k, y, DOWN, up * k, down * k, w, 0.2)
        t.s.line(x + flip * u * k, y + bar * k, RIGHT, (left if flip > 0 else right) * k, (right if flip > 0 else left) * k, w * 0.8, 0.2)
    for points, width in (([(-31, 28), (-15, 23), (-4, 12), (0, -2)], 8), ([(2 * reach + 10, -31), (2 * reach + 1, -37), (2 * reach - 1, -52), (2 * reach + 6, -66), (2 * reach + 20, -72), (2 * reach + 37, -71)], 9)):
        t.s.curve([(x + flip * (u - reach) * k, y + v * k) for u, v in points], width, 0.5)


def window():
    t = _Sheet(1300, 2040, 8)
    s = t.s
    panes(t, 420, 880, 610, 1130, 300)
    s.cross(650, 214, 0, 36, 7)
    s.arc(650, 440, 62, -0.9, 3.9, 8, 0.06)
    s.diamond(650, 440, DOWN, 40, 11)
    t.bar((230, 1440), (1070, 1440), 16, 36).bar((268, 1472), (1034, 1474), 7, 10).bar((330, 1440), (306, 1830), 13, 22).bar(
        (970, 1440), (996, 1830), 12, 22
    ).bar((318, 1690), (984, 1688), 8, 28).bar((650, 1132), (650, 1760), 8, 20)
    s.cross(650, 1690, 0, 34, 7)
    for a, b, d in (
        ((420, 1130), (420, 610), -22),
        ((880, 1130), (880, 610), 22),
        ((370, 1130), (930, 1132), 20),
        ((230, 1440), (1070, 1440), -20),
        ((330, 1440), (306, 1830), 22),
        ((970, 1440), (996, 1830), -22),
        ((650, 260), (650, 1130), 12),
    ):
        t.ghost(a, b, d, 80)
    for x, y, l, z in ((478, 1146, 150, 16), (836, 1146, 92, 12)):
        t.star(x, y, l, z)
    t.flare((408, 1130), PI, 112, -1, 3.2, 11, 0.5, 28)
    t.flare((900, 1132), 0, 50, 1, 2.7, 8.5, 0.4)
    t.flare((404, 610), PI, 84, 1, 3.3, 8.5, 0.5)
    joints(t, 650, 1440, 1.95)
    return t.done()


def lantern(t, x, y, h=250):
    s = t.s
    a, b = 74, 46
    t.bar((x - a - 14, y + 66), (x + a + 14, y + 66), 11, 14).bar((x - a, y + 66), (x - 26, y + 12), 8, 4).bar((x + a, y + 66), (x + 26, y + 12), 8, 4).bar(
        (x - 28, y + 12), (x + 28, y + 12), 8, 6
    ).bar((x, y - 34), (x, y + 12), 7, 0)
    t.bar((x - a + 4, y + 70), (x - b, y + h), 9, 4).bar((x + a - 4, y + 70), (x + b, y + h), 8.5, 4).bar((x - 24, y + 72), (x - 15, y + h), 4.5, 0).bar(
        (x + 24, y + 72), (x + 15, y + h), 4.5, 0
    ).bar((x - b - 10, y + h), (x + b + 10, y + h), 10, 10).bar((x - b + 10, y + h + 16), (x + b - 10, y + h + 16), 6, 4)
    s.diamond(x, y + h + 40, DOWN, 34, 9)


def lamp():
    t = _Sheet(1300, 2040, 5)
    s = t.s
    X = 650
    t.bar((X, 260), (X, 1760), 12, 50).bar((X - 26, 640), (X - 34, 1560), 10, 0, 0.1).bar((X + 26, 640), (X + 34, 1560), 10, 0, 0.1)
    t.bar((330, 470), (970, 470), 14, 46).bar((372, 498), (928, 498), 6, 0)
    s.arc(X, 470, 150, 0.0, 1.45, 8, 0.04)
    s.arc(X, 470, 158, 1.75, PI, 8, 0.04)
    for y, w in ((620, 50), (646, 42), (1010, 46), (1034, 46), (1560, 62), (1590, 76)):
        t.bar((X - w, y), (X + w, y), 9, 8)
    t.bar((X - 62, 1594), (X - 84, 1740), 12, 6, 0.2).bar((X + 62, 1594), (X + 84, 1740), 12, 6, 0.2).bar((X - 130, 1744), (X + 130, 1744), 14, 16).bar(
        (X - 166, 1790), (X + 166, 1790), 14, 18
    ).bar((X - 130, 1744), (X - 150, 1790), 8, 0).bar((X + 130, 1744), (X + 150, 1790), 8, 0)
    s.diamond(X, 470, DOWN, 60, 16)
    s.cross(X, 330, 0, 56, 8)
    s.cross(X, 276, 0, 26, 6)
    s.diamond(X, 1668, DOWN, 44, 12)
    for x in (372, 928):
        lantern(t, x, 520)
        s.line(x, 470, DOWN, 54, 40, 7, 0.1)
    for a, b, d in (
        ((X, 260), (X, 1500), 52),
        ((X, 520), (X, 1560), -54),
        ((330, 470), (970, 470), -22),
        ((330, 470), (970, 470), -36),
        ((X - 166, 1790), (X + 166, 1790), 24),
    ):
        t.ghost(a, b, d, 90)
    t.star(764, 506, 220, 18)
    t.star(372, 834, 120, 14)
    t.flare((292, 470), PI, 124, 1, 3.4, 12, 0.5, 32)
    t.flare((310, 470), PI, 46, -1, 2.2, 7, 0.3)
    t.flare((1010, 470), 0, 70, -1, 2.8, 10, 0.5)
    t.flare((X + 184, 1790), 0, 92, -1, 2.7, 11, 0.5, 24)
    t.flare((706, 330), 0, 72, 1, 3.4, 8, 0.5)
    t.flare((590, 1034), PI, 42, -1, 3.0, 6.5)
    t.flare((928, 822), DOWN, 48, -1, 3.2, 7, 0.45)
    return t.done()


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, make in {"table": table, "window": window, "lamp": lamp}.items():
        ink = make()
        ink.svg(out / f"{name}.svg", ink=BLACK)
        ink.png(out / f"{name}.png", ink="#12100e", paper="#ece8dc")
