"""An object melted into its sigil: a shotgun and a moka pot, each one body of needles, half circles and hooks.

Nothing is drawn first and decorated after. Everything goes on one Sigil with a high melt, in this order, each step thinner than the last:

    s = Sigil(1720, 960, 8, melt=3.0)
    s.line(...); s.curve(...)        # 1 the bones of the object, 13 to 17 wide. Few, and they run past their own corners
    arch(s, x, y, 150, -1)           # 2 half circles threaded through the bones, over and then under, 11 to 14
    drive(s, x, y, 300, 110)         # 3 needles driven right through it, up or down, 9 to 12
    s.dress(...)                     # 4 hooks, 6 to 8, on the outer sides only
    ink = s.ink(scale=3, gaps=0.85, weight=1.15)

Leave one long stretch of bone bare, and one opening empty. That is what keeps the object readable.

Run: python melted.py [output folder]
"""
import sys
from pathlib import Path

from cybersigil import *


def arch(s, x, y, radius, side, width=14, drops=0, curl=True):
    """A half circle standing on a bone (side -1) or hanging under it (side 1), with hooks. Returns its points.

    `drops` lets that many needles go downwards from a hanging one. `curl` adds one large hook that turns against it.
    """
    a, b = (PI + 0.05, 2 * PI - 0.02) if side < 0 else (0.05, PI - 0.02)
    p = s.arc(x, y, radius, a, b, width, 0.12)
    s.dress(p, radius * 0.35, (12, radius * 0.28), 7.5)
    if drops:
        s.drops(p, drops, radius * 0.95, 0.12, 0.88)
    if curl and side < 0:
        s.arc(x + radius * 0.34, y - radius * 0.13, radius * 0.52, PI * 0.98, PI * 1.8, width * 0.65, 0.16)
        s.hook(x - radius * 0.5, y - 36, -1.5, radius * 0.42, 10, 1, 4.2)
    elif curl:
        s.hook(x - radius * 0.1, y + radius * 0.93, -0.5, radius * 0.52, 11, -1, 4.2)
    return p


def drive(s, x, y, up, down, tilt=0.0, width=None, bar=True):
    """A needle driven through the object at (x, y), like one day on a timeline: a crossbar if it is long, and two hooks where it leaves. `bar=False` leaves the crossbar out."""
    r = s.r
    s.line(x, y, DOWN + tilt, up, down, width or r.uniform(9, 12.5), 0.14)
    far, way = max(up, down), -1 if up > down else 1
    at = far * r.uniform(0.56, 0.72)
    if bar and far > 200:
        s.cross(x - tilt * way * at, y + way * at, r.uniform(-0.03, 0.03), far * r.uniform(0.15, 0.22), 7.5)
    for m in (1, -1):
        s.hook(x, y + way * 46, way * PI / 2 + m * r.uniform(0.6, 1.05), r.uniform(15, 30), 6.8, m * r.choice((1, 1, -1)), r.uniform(3.6, 5.2))


def shotgun(seed=8):
    s = Sigil(1720, 960, seed, melt=3.0)
    y, top, mid, low = 430, 394, 434, 470
    # 1 bones. Barrels: needles that run past the muzzle, each as far as it likes
    barrels = [s.line(1010, top, 0.002, 450, 560, 16, 0.05), s.line(1010, low, 0.003, 450, 520, 17, 0.05)]
    s.line(1130, mid, -0.002, 330, 480, 9, 0.1)
    # breech: two uprights, two hammers thrown back
    s.line(590, y, DOWN, 92, 96, 14, 0.12)
    s.line(462, y, DOWN + 0.02, 64, 132, 13, 0.12)
    s.line(520, top - 4, 0, 70, 90, 14, 0.1)
    s.line(520, low + 16, 0.01, 84, 92, 14, 0.1)
    s.curve([(540, top), (532, 346), (500, 318), (470, 286), (424, 276)], 15, 0.3)
    s.hook(428, 276, 2.7, 30, 9, -1, 4.2)
    s.curve([(578, top), (576, 350), (556, 312), (540, 268), (498, 240)], 14, 0.3)
    s.hook(502, 240, 2.8, 26, 8, -1, 4.2)
    guard = s.arc(530, low + 22, 84, -0.06, 3.16, 13, 0.06)              # the empty opening
    s.curve([(520, low + 14), (512, 502), (520, 526), (544, 538)], 10, 0.35)
    # stock: two long pulls that open towards the butt
    comb = s.curve([(470, top + 4), (400, 418), (310, 420), (200, 430), (110, 424), (52, 404)], 16, 0.3)
    belly = s.curve([(470, low + 18), (394, 520), (300, 574), (200, 634), (120, 690), (66, 752)], 16, 0.3)
    butt = s.bow((58, 398), (74, 756), -0.10, 14, ends=0.1)
    # 2 half circles: caught inside the stock, then over and under the barrels
    eye = s.arc(166, 546, 92, -2.2, 2.4, 12, 0.12)
    s.arc(330, 484, 44, 0.4, 4.4, 9, 0.14)
    s.arc(160, 548, 40, 1.0, 5.4, 8, 0.18)
    arch(s, 760, y, 152, -1)
    arch(s, 1036, y, 146, 1, drops=9)
    arch(s, 1286, y, 122, -1, 13)
    lip = s.arc(1462, low, 84, 0.1, 2.7, 12, 0.14)
    s.drops(lip, 5, 110, 0.2, 0.8)
    # 3 needles. The barrel between the first arch and the second stays bare
    for x, up, down, tilt in ((700, 300, 110, -0.02), (842, 230, 70, 0.03), (898, 80, 340, 0), (1160, 110, 300, 0.015), (1232, 310, 90, 0), (1392, 200, 120, -0.03), (1420, 70, 280, 0.02)):
        drive(s, x, y, up, down, tilt)
    for x, up, down in ((226, 110, 196), (356, 82, 120), (112, 60, 150)):
        s.line(x, 520, DOWN + s.r.uniform(-0.05, 0.05), up, down, 9, 0.2)
    s.line(290, 506, -0.31, 240, 190, 9, 0.1)
    s.line(1040, low + 168, 0.01, 150, 140, 8, 0.2)
    for at, length, a in ((top - 4, 120, -0.16), (mid, 150, 0.1), (low + 2, 96, 0.24)):   # the muzzle frays, it doesn't end
        s.line(1470, at, a, 30, length, 8, 0.3)
    s.line(1470, y, DOWN + 0.02, 74, 82, 12, 0.12)
    # 4 hooks, on the outer sides
    for p, every, size, side in ((barrels[0], 118, (12, 32), -1), (barrels[1], 118, (12, 32), 1), (guard, 74, (12, 26), 1), (comb, 58, (10, 30), -1), (belly, 56, (10, 30), 1), (butt, 70, (12, 34), 1), (lip, 50, (11, 32), 1)):
        s.dress(p, every, size, 7, sides=(side,))
    s.dress(eye, 52, (9, 24), 6.5)
    s.cross(226, 668, 0, 30, 7)
    s.diamond(166, 546, DOWN, 30, 11)
    s.hook(1500, top - 4, -0.9, 40, 9, -1, 4)
    s.hook(1492, low + 4, 0.8, 46, 9, 1, 4.4)
    return s.ink(scale=3, gaps=0.85, weight=1.15)


def moka(seed=4):
    s = Sigil(1240, 1500, seed, melt=3.0)
    x, rim, waist, foot = 600, 560, 850, 1170
    # 1 bones: two cones that meet at the waist, a lid, a spout, a handle. All straight
    left = s.bar((x - 196, rim), (x - 118, waist), 16)
    right = s.bar((x + 196, rim), (x + 118, waist), 16)
    low_left = s.bar((x - 118, waist), (x - 206, foot), 16)
    low_right = s.bar((x + 118, waist), (x + 206, foot), 16)
    s.bar((x - 214, rim), (x + 214, rim), 15, 34)
    s.bar((x - 140, waist - 16), (x + 140, waist - 16), 12, 30)
    s.bar((x - 140, waist + 20), (x + 140, waist + 20), 12, 30)
    ground = s.line(x, foot, 0.004, 470, 500, 17, 0.1)
    s.bar((x - 200, rim), (x, 430), 13, 16)
    s.bar((x + 200, rim), (x, 430), 13, 16)
    s.bar((x - 200, rim), (x - 306, rim - 22), 12, 26)
    s.bar((x - 300, rim - 22), (x - 172, 664), 11, 10)
    s.bar((x + 180, rim + 26), (x + 330, rim + 10), 14, 18)
    grip = s.bar((x + 330, rim + 10), (x + 296, 838), 15, 40)
    # 2 half circles: one caught in each cone, then over and under the ground it stands on
    s.arc(x + 6, 700, 74, 2.4, 6.2, 11, 0.14)
    s.arc(x - 10, 1030, 92, -0.5, 3.5, 12, 0.14)
    s.arc(x - 6, 1026, 42, 1.0, 5.2, 8, 0.18)
    arch(s, x - 330, foot, 118, -1, 13)
    arch(s, x - 40, foot, 150, 1, drops=9)
    arch(s, x + 356, foot, 112, 1, 12, drops=5, curl=False)
    # steam is the one part that is alive: long S lines, no needles through them
    a = s.sway((x - 300, rim - 30), (x - 60, 120), -2.1, 2.3, 13, 0.45)
    b = s.sway((x - 150, 470), (x + 190, 190), 1.7, -2.2, 11, 0.5)
    # 3 needles. The right side of the lower cone stays bare
    drive(s, x, 640, 520, 700, 0.004, 12)
    drive(s, x - 250, foot, 300, 170, 0.01)
    drive(s, x + 270, foot, 120, 250, -0.015)
    drive(s, x + 430, foot, 260, 110, 0.02)
    drive(s, x - 420, foot, 110, 200, -0.02)
    # 4 hooks
    for p, every, side in ((left, 96, 1), (low_left, 88, 1), (grip, 80, -1), (ground, 130, -1)):
        s.dress(p, every, (12, 30), 7, sides=(side,))
    s.dress(right, 150, (10, 22), 6, sides=(-1,))
    s.dress(a, 84, (12, 38), 7)
    s.dress(b, 96, (11, 30), 6.5)
    return s.ink(scale=3, gaps=0.85, weight=1.15)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, make in {"shotgun": shotgun, "moka": moka}.items():
        ink = make()
        ink.svg(out / f"{name}.svg", ink=BONE)
        ink.png(out / f"{name}.png", ink=BONE, paper=BLACK)
