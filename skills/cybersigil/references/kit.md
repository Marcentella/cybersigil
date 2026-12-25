# The kit, call by call

Pixels, y points down, angles in radians. `RIGHT`, `DOWN`, `LEFT`, `UP` are ready-made angles; `PI`, `BLACK` and `BONE` are there too. The same seed always gives the same drawing.

## Sigil(w, h, seed=1, melt=2.7)

The form. `melt` is how far crossing strokes web together: 2 small, 2.7 normal, 4 heavy. Compose about 800 to 1500 across; the pen is about 1 to 3.5 wide at any size, so the canvas size decides how fine the drawing looks.

**Skeleton.** Each returns its points, which `dress` and `drops` take.

- `line(x, y, angle, back, forward, width, overshoot=0.3)` is a needle through (x, y), fattest there and sharp at both ends. Width 5 to 20.
- `arc(cx, cy, radius, start, end, width, drift=0.12, squash=0.94)` is an imperfect half circle. More than 2π with drift 0.3 gives an open spiral.
- `curve(points, width, taper=0.75)` is a smooth stroke through control points. A lower `taper` keeps it thick for longer.
- `add(points, widths)` is any stroke, with a width for each point.
- `bar(a, b, width=12, over=22)` is a straight member of something built. It runs past both corners.
- `flare(p, angle, radius, side=1, sweep=2.9, width=10, grow=0.5, hook=0)` is a half circle that peels off a line at `p`, leaving in the line's own direction, and opens. For an arm that ends in the air, such as a lamp's. Inside a structure, ease the joints with `curve` instead, as `joints()` in `scripts/built.py` does.

- `sway(a, b, first=1.9, second=-1.2, width=9, turn=0.4)` is an S from `a` to `b`: it bends one way, changes its mind and bends the other. `first` and `second` are how far each half turns: 1 is a lazy sweep, 2 a half circle, 3 a hook. Opposite signs, unequal sizes. `turn` is where it changes. Let it travel along the subject, not across it.
- `bow(a, b, bend, width)` is part of a circle between two exact points, for outlines that must meet. `bend` 0.1 is gentle and 0.5 is a half circle. The sign picks the side. `wobble=0.012` is how unsteady it is, and `ends=0` gives it needle points instead of blunt ends.
- `blade(a, b, belly, width=5, lean=0)` is a thorn-shaped leaf made of two bows that don't match, for feathers, petals, horns and claws. `belly` 0.12 is a feather and 0.3 is a leaf.

**Objects.** In `scripts/melted.py`:

- `arch(s, x, y, radius, side, width=14, drops=0)` stands a hooked half circle on a bone (side -1) or hangs it under one (side 1). `drops` lets needles go from it.
- `drive(s, x, y, up, down, tilt=0, bar=True)` drives a needle through the object, with a crossbar if it is long and two hooks where it leaves. Use `bar=False` on most of them, so the crosses don't match.

**Small shapes**

- `hook(x, y, angle, size, width=7, side=1, turn=4.4)` is one curl. Size 10 to 45 is ornament, 80 is a feature. `turn` 3 is open, 5.5 is tight.
- `diamond(x, y, angle, length, width)` is a four-pointed spark.
- `cross(x, y, angle, length, width=8)` is a crossbar with ticks.
- `dress(points, every=58, size=(12, 32), width=7, sides=(1, -1), skip=0.08, end=0.92)` puts uneven hooks along a stroke. `sides=(1,)` keeps them on one side.
- `drops(points, count=9, length=130, start=0.1, end=0.9, angle=DOWN, width=5.2)` hangs needles and dotted chains.
- `mirror(cx=None)` reflects everything drawn so far. Call it last, before `ink()`.

**Linework**

- `ink(scale=2.0, weight=1.0, gaps=1.0, light=(-0.55, -0.83), sheet=None)` returns an `Ink`. `gaps` 0.5 is calmer, 1.6 is falling apart. Lines facing away from `light` are heavier. `sheet` draws onto an existing `Ink`, so you can layer pieces.

- `solid(scale=2.0, grow=0.0)` returns the filled silhouette instead of broken lines, for small sizes. `grow` of 1 to 3 fattens thin parts.

## Ink

- `suggest(points, passes=3, loose=5, weight=1.1, whole=0.6)` draws light, searching strokes around a path without ever quite drawing it. `whole` 0.3 is a hint and 0.9 is nearly an outline.

- `svg(path=None, ink=BONE, paper=None, detail=0.18)` writes one flat vector shape and returns the markup. Transparent unless `paper` is set. Raise `detail` to 0.35 for smaller files.
- `png(path, ink=BONE, paper=BLACK, size=None)` writes a picture. `paper=None` is transparent.
- `stroke(points, widths)`, `whip(x, y, angle, length, width, curl)`, `dot(x, y, radius)` and `fill(points, value)` add marks by hand after `ink()`. `value=0` erases.
- `ghost(a, b, away=16, past=60)` is a low-pressure line beside the one from a to b: thin, broken, running past the corners. The sign of `away` picks the side.
- `star(x, y, drop=120, size=16)` is a drooping star on a dotted thread. One or two in a drawing.
- `shatter(a, b, shift=(26, 10), turn=0.12, gap=14)` snaps the ink along the line a to b and moves the half on the right of that direction. Swap a and b to move the other half.
- `dust(box, angle=DOWN, amount=1.0, spread=34)` crumbles the ink inside (x0, y0, x1, y1), whole at the near edge and gone at the far one.

- `cut_off(margin=1)` lists the sides where ink is sliced by the edge of the sheet. `svg` and `png` warn when it isn't empty. Set `ink.bleed = True` if running off the sheet is intended. Cropped pieces have it set already.
- `crop(x0, y0, x1, y1)` returns that part as a new `Ink`. `data_uri(ink=BONE)` returns a CSS `url(...)`.

## growing.py

`from growing import *` also brings in everything above.

- `name_seed(name)` turns a name into a steady seed.
- `level_for(count, steps=(1, 5, 15, 40))` gives 0 below the first step, then 1, 2, 3 and so on. `underline` and `border` stop at level 3.
- `tally(count, seed=1)` returns an `Ink` of 640 x 860. A count of 0 is an empty sheet.
- `timeline(events, seed=5, w=1800, h=900)` takes (when, size) pairs, with `when` from 0 to 1. Round `when` the same way each time, because it seeds the needle.
- `underline(level)` returns left, middle and right pieces. `underline_css(selector, level=1, ink=BONE, seed=6, size=0.8)` returns the finished rule. Generate one rule per level and share it, since the drawings are embedded.
- `border(level)` returns the square source. `border_css(selector, level=1, ink=BONE, seed=8, width=72)` returns a `border-image` rule. It takes up the element's border, so allow for `width` on every side.

## manuscript.py

- `manuscript(text=None, words=None, width=640, lines=12, size=9.0, seed=5, weight=1.1, leading=4.6, mirror=False, struck=0, worn=0.3, grit=0.0006, scale=3)` returns an `Ink` as tall as it needs. `words` is `"own"`, `"lorem"` or `"scribble"`. Left out, it is `"own"` when there is text and `"scribble"` when there isn't. `size` is the height of a small letter. Own text wraps to `width` and keeps its line breaks.
- `missing(text)` lists characters it can't write. `manuscript` stops with an error rather than skipping them.
- `Hand(seed, size, stretch, slant, loose, link).write(ink, text, x, y, width)` writes one line on any `Ink`, for example under an emblem. It returns the words that didn't fit.
- `strike(ink, x, y, length, r)` crosses something out, where `r` is a `random.Random`. `wear(ink, seed, amount, grit)` dries the pen, and works on drawings too.

## creature.py

These draw on finished ink. `side` is 1 for the right of the stroke as you follow it on screen, -1 for the left.

- `fringe(ink, points, length=24, side=1, every=4.5, width=2.4, lean=0.25, start=0.0, end=1.0)` stands hairs along a stroke.
- `feather(ink, points, length=24, every=4.5)` draws a shaft with barbs, root first.
- `furry(ink, cx, cy, rx, ry, angle=0, hair=16, light=0.5)` is a dark, hairy oval. `light` combs out highlights.
- `segments(ink, x, y, length, width, count=7, angle=DOWN)` is a tapering banded tail.
- `bloom(ink, x, y, radius, turn=0, squash=0.86)` is a true lily. `squash` tilts it away.
- `veined(ink, x, y, angle, length, width, bend=0.1, veins=9, heart=3.2, ruffle=1)` is an open leaf shape with long veins, root first: a feather, petal, leaf, ear or fin. It covers what is under it.
- `flow(ink, one, other, heart, lines=30, weight=3.4, reach=0.28)` runs long lines between two outlines, swelling near `heart`, given as (along, across) from 0 to 1.
- `tufts(ink, points, length=34, side=1, every=20, lean=0.55, weight=2.4, whole=0.8)` is a furry edge made of clumps with gaps, for pale or fluffy animals. Follow the way the fur lies. If the tips point into the body, flip `side`.
- `fluff(ink, spots, lie, length=26, weight=1.8)` scatters a few clumps inside a pale body. `spots` are (x, y, radius, count).
- `marking(ink, outline, lie, length=24, weight=3.4)` is a dark patch made only of hairs, with edges that run out into the fur.
- `coat(ink, outline, flow, hair=20, light=0.5, nib=2.6)` is a dark body of any outline, made of strokes. `flow` is the angle the feathers or fur lie at, or a function of (x, y) that returns it. `light` 0 is nearly solid and 1 is scratchy.
- `plume(ink, x, y, angle, length, width, bend=0.12, side=1, dark=0.75)` is one flight feather, root first. It covers what is under it.
- `fan(ink, roots, angles, lengths, width, count, **plume_options)` is a row of them. The first three are (first, last) pairs.
- `bird_eye(ink, x, y, radius, angle=0)` is a dark eye with a glint.
- `foot(ink, x, y, size=60, spread=1.0, angle=DOWN)` is a gripping foot, starting at the ankle.
- `eye(ink, x, y, radius, slit=True)` clears a circle and draws an eye spot.
- `flip(points, cx)` reflects points for the other half.
- `behind(front, back, strength=0.4, clear=14)` sets one sheet back behind another. It contains grey, so save it as a PNG. For SVG, stack two files and use opacity.

## levels.py

- `cross(level, seed)`, `lily(level, seed)` and `crow(level, seed)` return an `Ink`. `level` is `"sign"`, `"bones"`, `"dressed"` or `"literal"` (not for the cross).
- `cat_face("literal", seed)` is a living face with fur.
- `smooth(points, closed=False, n=14)` is a soft curve through a few points, for `suggest`, `coat` and `fringe`.

## skeleton.py

For animals at bones and dressed. All of these draw on a `Sigil`, before `ink()`, except `hollow`.

- `skull(s, marks, pen=1)` is a calm cat skull with no jaw. It returns what `hollow` needs. `marks` has `crown`, `cheeks` (left, right), `nose` and `ears`, each ear as (outer base, tip, inner base).
- `hollow(ink, head)` fills the sockets and nose hole on finished ink. Call it last.
- `ears(s, marks, width=7)` draws them as thin, open strokes.
- `chain(s, points, count=9, size=26, seed=3, spike=0.8)` is a row of uneven vertebrae for a neck, back or tail. `spike=0` leaves the thorns off.
- `ribs(s, top, bottom, width, left=4, right=3)` is a narrow rib cage on a breastbone.
- `bone(s, a, b, width=11, bend=0.05)` is a limb bone with open joints.
- `paw(s, wrist, toes, width=9, claw=26, gap=19)` takes the toe tips in order across the paw.
- `pull(s, points, width, peak=0.4)` is one long stroke that swells early and thins out, for brows, snouts and other skulls.
- `cat(level, seed)` is the example, for `"bones"` or `"dressed"`.

## dotwork.py

For animals in dots or as a silhouette. Shapes are lists of points, in the photo's pixels for `Photo` and in drawing units for the rest.

- `Photo(path, outline, keep=(), drop=())` cuts an animal out of its photo. `outline` is a rough polygon.
  - `.coat_map("coat.png")` shows the cut-out, the same with the light taken out, and likely shadows in red.
  - `.tone(dark, pale, patches, folds, shade, warm=0.4, coat=0, fur=1.25, hairs=2.3, gaps=0, edge=1)` returns how many dots go where. The script explains each one.
  - `.preview(tone, "tone.png")` shows the tone beside the cut-out.
  - `.on_sheet(ink, x, y, scale)` is the cut-out as a mask on the sheet, for `clear` and `silhouette`.
- `outline_mask(ink, *outlines)` makes the same kind of mask from drawn outlines.
- `clear(ink, shape, gap=8)` takes the sigil out from under the animal.
- `stipple(ink, tone, x, y, scale, size=(0.66, 1.42), air=15)` draws the dots. A photo of an animal usually needs a `scale` that makes it 500 to 1000 units tall.
- `fade(ink, points, start=1.4, end=0.6, loose=4)` is dots that crowd into a line and thin out along it.
- `whisker(ink, x, y, angle, length, bend=0.2)` is a single row of dots.
- `silhouette(ink, shape, smoothing=4)` is the solid shape. `cut(ink, points, width, heavy=0.5)` draws a tapered paper line through it, and `carve(ink, points, value=0)` cuts out a closed shape.
- `cat(style, amount, seed)` is the example: `"dots"` or `"silhouette"`, with a `"light"`, `"medium"` or `"heavy"` sigil.

`skeleton` and `dotwork` both have a `cat`, so import only the one you need or use the module name.

## face.py

- `likeness(s, marks)` draws a living face in line, and `features(ink, marks)` adds its eyes and markings. For literal only.
- The keys of `marks` are explained at the top of the file. `SHOUTING` and `ASLEEP` are two made-up cats. `whiskers=0` and `beard=0` remove those.

## reference.py

- `guide(path, width=1000, out="grid.png", step=100)` saves a picture under a numbered grid and returns the sheet size to use.
- `compare(path, ink, out="check.png")` saves the drawing in red over the faded picture. Both are for checking, not for delivering.

## spinner.py

- `spinner(size=64, seed=4, color=BONE, seconds=1.8, label="Loading")` returns SVG text. The CSS variable `--sigil` recolours it when the SVG is inline in the page.

## A fainter double

```python
import cv2, numpy as np
M = np.float32([[1, 0, 40 * ink.scale], [0, 1, 12 * ink.scale]])
ghost = cv2.warpAffine(ink.mask, M, ink.mask.shape[::-1])
both = np.maximum(ink.mask, (ghost * 0.45).astype(np.uint8))   # save `both` as a picture
```

For vector work, place the same SVG twice and set the back copy's opacity to 0.45.
