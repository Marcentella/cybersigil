"""Five finished pieces to copy from. Run: python examples.py [output folder]"""
import math
import sys
from pathlib import Path

from cybersigil import *


def emblem(seed=12):
    """Symmetric form, uneven pen. Half is drawn, then mirrored."""
    s = Sigil(800, 1000, seed)
    s.line(400, 420, DOWN, 330, 450, 20, 0.1)
    for y, l in ((250, 90), (620, 150)):
        s.line(400, y, RIGHT, 0, l, 11, 0.3)
        s.diamond(400 + l * 0.7, y, DOWN, 20, 7)
    a = s.arc(520, 400, 170, -2.9, 1.5, 17, 0.25)
    b = s.arc(455, 560, 120, -0.4, 3.0, 12, 0.3)
    c = s.curve([(400, 190), (480, 150), (560, 185), (640, 110)], 13)
    d = s.curve([(400, 700), (470, 730), (520, 690), (590, 770)], 11)
    for p, every, size in ((a, 46, (14, 40)), (b, 44, (12, 28)), (c, 40, (12, 30)), (d, 38, (10, 26))):
        s.dress(p, every, size, 8)
    s.drops(b, 6, 130, 0.15, 0.7)
    for m, y in ((0.7, 330), (-0.8, 470), (0.8, 800)):
        s.hook(400, y, m, 44, 8, 1 if m > 0 else -1)
    s.mirror()
    return s.ink(weight=1.1)


def divider(seed=4):
    """Small work: less melt, fewer gaps, a slightly heavier pen."""
    s = Sigil(1200, 180, seed, melt=2.0)
    s.line(600, 90, 0, 0, 430, 9, 0.08)
    for x, y, r, a0, a1 in ((690, 88, 48, PI, 2 * PI), (800, 92, 58, 0, PI), (925, 88, 40, PI, 2 * PI)):
        s.dress(s.arc(x, y, r, a0, a1, 6, 0.2), 24, (7, 17), 4.5)
    for x, l in ((742, 46), (862, 38), (968, 24)):
        s.line(x, 90, DOWN, l, l * 0.8, 5, 0.2)
        s.hook(x, 90, 0.7, 13, 4.5, -1)
    s.cross(600, 90, DOWN, 56, 8)
    s.diamond(600, 90, RIGHT, 40, 15)
    s.mirror()
    return s.ink(scale=3, weight=0.95, gaps=0.6)


def frame(seed=8, w=900, h=1200):
    """A border that leaves the middle empty for type. Corners are heavy, sides are thin.

    The rails sit 110 in from the sheet, so thorns and needle tips have room on the outside."""
    s = Sigil(w, h, seed)
    m = 110
    sides = [s.line(w / 2, y, 0, w / 2 - 90, w / 2 - 90, 9, 0.05) for y in (m, h - m)]
    sides += [s.line(x, h / 2, DOWN, h / 2 - 118, h / 2 - 118, 9, 0.04) for x in (m, w - m)]
    for p in sides:
        s.dress(p, 120, (10, 22), 6)
    for x, y, a in ((m, m, 0), (w - m, m, PI / 2), (w - m, h - m, PI), (m, h - m, -PI / 2)):
        p = s.arc(x, y, s.r.uniform(95, 125), a - 0.5, a + 2.1, 14, 0.25)
        s.dress(p, 34, (12, 32), 8)
        s.cross(x, y, a + PI / 4, 62, 9)
        s.diamond(x, y, a, 30, 14)
    s.drops(sides[0], 8, 75, 0.25, 0.75)
    return s.ink()


def letter(seed=5):
    """An R. Stems and legs are straight needles, the bowl is one half circle, hooks stay few."""
    s = Sigil(900, 1100, seed)
    s.line(330, 520, DOWN, 390, 430, 30, 0.08)
    bowl = s.arc(345, 375, 235, -PI / 2 - 0.25, PI / 2 + 0.2, 34, 0.04)
    s.line(430, 560, 0.93, 110, 430, 26, 0.1)
    for y, l in ((140, 120), (606, 150), (800, 95)):
        s.line(330, y, RIGHT, l, l * 0.8, 10, 0.3)
    for x, y, a, z, side in ((330, 330, 0.6, 58, 1), (330, 700, 2.4, 40, -1), (560, 740, -0.5, 46, -1), (585, 375, 2.6, 52, 1)):
        s.hook(x, y, a, z, 9, side)
    s.diamond(330, 606, DOWN, 60, 20)
    s.diamond(612, 805, 0.93, 34, 14)
    s.drops(bowl, 6, 130, 0.62, 0.86)
    return s.ink(weight=1.15)


def chart(values, seed=5):
    """Data as needles: up for positive, down for negative, length for size.

    Lengths carry the data, so crossbars stay the same size. Put labels in real text.
    Each drawn tip runs about a fifth past its length: this is a picture of the data, not a measuring chart.
    """
    w, h, base = 1500, 760, 380
    s = Sigil(w, h, seed)
    axis = s.line(w / 2, base, 0.002, w / 2 - 130, w / 2 - 130, 13, 0)
    s.dress(axis, 80, (9, 20), 6)
    top, step = max(abs(v) for v in values), (w - 260) / (len(values) - 1)
    for i, v in enumerate(values):
        x, l = 130 + step * i, 290 * abs(v) / top
        up = UP if v >= 0 else DOWN
        s.line(x, base, up, 24, l, 12, 0)
        s.cross(x + math.cos(up) * l * 0.6, base + math.sin(up) * l * 0.6, up + PI / 2, 22, 6)
        for side in (1, -1):
            s.hook(x, base, up + side * 0.8, s.r.uniform(15, 26), 7, side)
    for i in range(0, len(values) - 3, 4):
        s.dress(s.arc(130 + step * (i + 1.5), base, step * 1.5, PI, 2 * PI, 9), 44, (10, 24), 6)
    return s.ink()


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    pieces = {"emblem": emblem(), "divider": divider(), "frame": frame(), "letter": letter(), "chart": chart([5, 9, -4, 7, 12, -8, 3, -11, 6, 10, -5, 8])}
    broken = emblem(12)
    broken.shatter((250, 560), (560, 500), shift=(38, 16), turn=0.1)
    pieces["broken"] = broken
    dusty = emblem(12)
    dusty.dust((0, 560, 800, 1000))
    pieces["dust"] = dusty
    for name, ink in pieces.items():
        ink.svg(out / f"{name}.svg")
        ink.png(out / f"{name}.png")
        print(name, (out / f"{name}.svg").stat().st_size // 1024, "KB svg")
