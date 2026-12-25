"""Marks that change with a number, and lines and frames that fit any size.

    tally(12, seed=name_seed("tea")).svg("tea.svg")
    print(underline_css(".name", level=2))
    print(border_css(".card", level=1))
    timeline([(0.1, 3), (0.42, 8)]).svg("year.svg")

Run: python growing.py [output folder]  for a sheet of samples and a demo page.
"""
import math
import random
import sys
import zlib
from pathlib import Path

import numpy as np

from cybersigil import *


def name_seed(name):
    """The same name always gives the same seed, on any machine."""
    return zlib.crc32(name.strip().lower().encode("utf-8")) % 100000


def level_for(count, steps=(1, 5, 15, 40)):
    """Turn a count into a level: 0 below the first step, then 1, 2, 3..."""
    return sum(count >= s for s in steps)


def tally(count, seed=1):
    """A sigil that grows with `count`, on a 640 x 860 sheet. Zero gives an empty sheet.

    Every part has its own random source, so a hook that is there at 5 is still there,
    in the same shape, at 50. Growth is quick at first, then slows down:

        1  a bare needle            20  rays on the ring
        2+ a hook for each one, to 14      40  things hang from it
        3  a crossbar               75  a second ring
        8  a ring starts to close, whole at about 30
    """
    s = Sigil(640, 860, seed)
    count = int(count)
    if count < 1:
        return s.ink()
    cx, cy = 320, 400

    def part(i):
        s.r = random.Random(seed * 1009 + i)
        return s.r

    r = part(0)
    lean, side0 = r.uniform(-0.05, 0.05), r.choice((1, -1))
    reach = min(1.0, 0.42 + 0.15 * math.log2(count))
    up, down = 250 * reach, 310 * reach
    c, q = math.cos(DOWN + lean), math.sin(DOWN + lean)
    at = lambda f: (cx + c * (f * (up + down) - up), cy + q * (f * (up + down) - up))
    s.line(cx, cy, DOWN + lean, up, down, 11 + 9 * reach, 0.1)

    if count >= 3:
        r = part(1)
        s.cross(*at(r.uniform(0.6, 0.74)), lean + r.uniform(-0.04, 0.04), 40 + 62 * reach, 9)
    for i in range(min(count - 1, 14)):
        r = part(10 + i)
        side = side0 if i % 2 else -side0
        base = DOWN if r.random() < 0.5 else UP
        s.hook(*at(0.16 + 0.66 * ((i * 0.618 + 0.3) % 1)), base + lean + side * (-1 if base == DOWN else 1) * r.uniform(0.6, 1.0),
               r.uniform(14, 38) * (0.7 + 0.3 * reach), 7.5, side * r.choice((1, 1, -1)), r.uniform(3.6, 5.4))
    if count >= 8:
        r = part(2)
        start, sweep, R = UP - side0 * r.uniform(0.35, 0.7), min(6.0, 1.7 + (count - 8) * 0.2), 150
        ring = s.arc(cx, cy - 40, R, start, start + side0 * sweep, 16, 0.1)
        for i in range(min(9, 2 + (count - 8) // 4)):
            r = part(40 + i)
            x, y = ring[int(len(ring) * (0.1 + 0.8 * ((i * 0.618 + 0.45) % 1)))]
            a = math.atan2(y - cy + 40, x - cx)
            s.hook(x, y, a + r.choice((1, -1)) * r.uniform(0.7, 1.3) + r.choice((0, PI)), r.uniform(14, 36), 7.5, r.choice((1, -1)), r.uniform(3.6, 5.4))
        for i in range(min(7, max(0, (count - 15) // 5))):
            r = part(60 + i)
            a = UP + (i + 1) // 2 * (1 if i % 2 else -1) * 0.42 + 0.21
            s.line(cx + R * math.cos(a), cy - 40 + R * math.sin(a), a, 24, r.uniform(50, 105), 8, 0.2)
        if count >= 40:
            r = part(3)
            low = s.arc(cx, cy + 60, 178, 0.25, PI - 0.25, 12, 0.05)
            s.drops(low, min(11, 4 + (count - 40) // 10), 120, 0.1, 0.9)
        if count >= 75:
            r = part(4)
            s.dress(s.arc(cx, cy - 40, 84, start + PI, start + PI + side0 * 5.2, 11, 0.2), 48, (9, 22), 6)
            s.diamond(cx, cy - 40, DOWN, 46, 18)
    s.r = random.Random(seed * 1009 + 999)
    return s.ink(weight=1.1)


def underline(level=1, seed=6):
    """A blade in three pieces: left end, repeating middle, right end. Levels 1 to 3 get thornier."""
    level = max(1, min(3, level))
    w, h, y = 460, 64, 32
    s = Sigil(w, h, seed, melt=2.0)
    n = 80
    s.add([(24 + i * (w - 48) / n, y) for i in range(n + 1)], [(3 + level * 0.8) * min(1, i / 8, (n - i) / 8) ** 0.8 + 0.2 for i in range(n + 1)])
    s.tips += [(27, y, PI, 24), (w - 27, y, 0, 24)]
    for x, m in ((38, 1), (w - 38, -1)):
        s.line(x, y, DOWN, 14 + 3 * level, 17 + 3 * level, 4, 0)
        s.diamond(x, y, 0, 11 + level, 6)
        for k in range(level):
            s.hook(x + m * (8 + 11 * k), y, (UP if k % 2 == 0 else DOWN) + m * (0.8 if k % 2 == 0 else -0.8), 10 + level, 3.6, -m if k % 2 == 0 else m, 5)
    if level > 1:
        for i in range((level - 1) * 3):
            x = 136 + (i + s.r.uniform(0.25, 0.75)) * 188 / ((level - 1) * 3)
            s.hook(x, y, (UP if i % 2 else DOWN) + s.r.uniform(-0.7, 0.7), s.r.uniform(7, 7 + 2.5 * level), 3.4, s.r.choice((1, -1)), 4.8)
    ink = s.ink(scale=5, weight=1.2, gaps=0.45)
    return ink.crop(0, 0, 84, h), ink.crop(120, 0, 340, h), ink.crop(w - 84, 0, w, h)


def underline_css(selector, level=1, ink=BONE, seed=6, size=0.8):
    """CSS that puts the blade under inline text of any length. `size` is its height in em.

    The negative margin lets a comma sit right beside the last letter.
    """
    l, m, r = (p.data_uri(ink) for p in underline(level, seed))
    return (f"{selector}{{padding:0 .1em {size * 0.6:.2f}em;border:solid transparent;border-width:0 .3em;margin-right:-.36em;"
            f"-webkit-box-decoration-break:clone;box-decoration-break:clone;"
            f"background:{l} left bottom/auto {size}em no-repeat border-box,{r} right bottom/auto {size}em no-repeat border-box,"
            f"{m} center bottom/auto {size}em repeat-x padding-box}}")


def border(level=1, seed=8):
    """A 720 x 720 frame cut in thirds of 240: four corners and four repeating sides. Levels 1 to 3."""
    level = max(1, min(3, level))
    W, m, r0 = 720, 100, random.Random(seed)
    s = Sigil(W, W, seed)
    straight = lambda a, b: s.add([a, b], [7 + level, 7 + level])
    for a, b in (((m, m), (W - m, m)), ((m, W - m), (W - m, W - m)), ((m, m), (m, W - m)), ((W - m, m), (W - m, W - m))):
        straight(a, b)
    for i, (x, y) in enumerate(((m, m), (W - m, m), (W - m, W - m), (m, W - m))):
        a = PI / 4 + i * PI / 2  # towards the middle
        for d in (i * PI / 2, (i + 1) * PI / 2):
            s.line(x, y, d + PI, 40, 58, 12, 0)
        s.diamond(x, y, a, 26 + 4 * level, 13)
        s.line(x, y, a + PI, 46, 40 + 8 * level, 8, 0)
        p = s.arc(x, y, 74 + r0.uniform(-6, 8), a - 1.25, a + 1.25, 9 + 2 * level, 0.2)
        if level > 1:
            s.dress(p, 60 - 12 * level, (9, 16 + 4 * level), 7)
        for k in (1, -1):
            s.hook(x + math.cos(a + k * PI / 4) * 92, y + math.sin(a + k * PI / 4) * 92, a + k * PI / 4 - k * 0.9, r0.uniform(15, 25), 7, -k * r0.choice((1, 1, -1)), 4.6)
    for i in range(4):  # little thorns in the repeating part
        for k in range(level):
            t, a = 262 + (k + r0.uniform(0.25, 0.75)) * 196 / level, i * PI / 2
            x, y = ((t, m), (W - m, t), (W - t, W - m), (m, W - t))[i]
            s.hook(x, y, a + r0.choice((0.8, -0.8)) + r0.choice((0, PI)), r0.uniform(11, 13 + 5 * level), 6, r0.choice((1, -1)), 4.6)
    return s.ink(weight=1.15, gaps=0.7)


def border_css(selector, level=1, ink=BONE, seed=8, width=72):
    """CSS border-image that frames a box of any size. `width` is the corner size in pixels."""
    return (f"{selector}{{border:{width}px solid transparent;border-image:{border(level, seed).data_uri(ink)} 240 / {width}px / 0 round}}")


def timeline(events, seed=5, w=1800, h=900):
    """One needle per event on a long axis, with half circles arching over it.

    `events` is a list of (when, size): `when` from 0 to 1 along the axis, `size` above 0.
    A needle keeps its shape as others arrive, because it is seeded by its own `when`.
    An empty list gives the bare axis, so the drawing starts quiet and fills up.
    """
    s, base, r = Sigil(w, h, seed), h / 2, random.Random(seed)
    X = lambda f: 130 + f * (w - 260)
    events = sorted(events)
    axis = s.line(w / 2, base, 0.002, w / 2 - 185, w / 2 - 185, 14, 0)
    s.dress(axis, 95, (9, 22), 6)
    for i in range(min(5, 1 + len(events) // 4) if events else 0):  # more arches as it fills
        f, sky = (0.13, 0.62, 0.36, 0.86, 0.5)[i], 1 if i % 2 else -1
        R = r.uniform(120, 185)
        p = s.arc(X(f), base, R, PI + 0.1 if sky < 0 else 0.1, 2 * PI - 0.1 if sky < 0 else PI - 0.1, 13, 0.12)
        s.dress(p, 48, (12, 34), 7)
        if sky > 0:
            s.drops(p, 8, 105, 0.2, 0.8)
    top = max((z for _, z in events), default=1) or 1
    thin = 0.75 if len(events) > 40 else 1
    for when, size in events:
        s.r = q = random.Random(seed * 100003 + round(when * 10000))
        a = q.choice((UP, DOWN)) + q.uniform(-0.035, 0.035)
        n = (110 + (h / 2 - 210) * math.sqrt(max(0, size) / top)) * thin
        x, c, d = X(when), math.cos(a), math.sin(a)
        s.line(x, base, a, n * q.uniform(0.2, 0.4), n, 12, 0.12)
        f = n * q.uniform(0.5, 0.68)
        if q.random() < 0.65:
            s.cross(x + c * f, base + d * f, a + PI / 2, n * q.uniform(0.13, 0.22), 7)
        else:
            s.diamond(x + c * f, base + d * f, a, q.uniform(16, 24), 12)
        for m in (1, -1):
            s.hook(x, base + d * 10, a + m * q.uniform(0.55, 1), q.uniform(16, 32), 7, m * q.choice((1, 1, -1)), q.uniform(3.6, 5.2))
    s.r = random.Random(seed)
    return s.ink()


def demo(out):
    """Sample sheets of growing marks and a filling timeline, and a page with underlines and frames."""
    out.mkdir(parents=True, exist_ok=True)
    counts = (1, 3, 5, 8, 14, 22, 40, 100)
    rows = [np.hstack([tally(n, name_seed(name)).mask for n in counts]) for name in ("tea", "rain")]
    sheet = Ink(1, 1)
    sheet.mask = np.vstack(rows)
    sheet.png(out / "growing.png", size=(2000, round(2000 * sheet.mask.shape[0] / sheet.mask.shape[1])))
    r = random.Random(11)
    days = [(r.random(), r.uniform(1, 9)) for _ in range(24)]
    for n in (3, 10, 24):
        timeline(days[:n]).png(out / f"timeline-{n}.png")
    css = "".join(underline_css(f".u{i}", i) + border_css(f".b{i}", i) for i in (1, 2, 3))
    boxes = "".join(f'<div class="b{i}" style="width:{w}px;height:{h}px">level {i}</div>' for i, w, h in ((1, 200, 90), (2, 330, 150), (3, 190, 230)))
    (out / "growing.html").write_text(
        f'<!doctype html><meta charset="utf-8"><title>Growing marks</title><style>{css}body{{margin:40px;background:{BLACK};color:{BONE};font:30px/2 Georgia,serif}}'
        f'.row{{display:flex;gap:30px;align-items:center;margin-top:30px}}.row div{{display:grid;place-items:center}}</style>'
        f'<p>Talked to <span class="u1">Ash</span>, then <span class="u2">Wren</span>, and <span class="u3">the whole of the choir</span>.</p><div class="row">{boxes}</div>', encoding="utf-8")


if __name__ == "__main__":
    demo(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
