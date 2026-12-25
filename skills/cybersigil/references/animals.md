# Animals

Five styles. Three are the sigil's own line, and two are a second art style with a sigil around it. Ask which one, and how much sigil, before you start.

- [Before any of them](#before-any-of-them)
- [Sign](#sign)
- [Bones and dressed](#bones-and-dressed)
- [Dots](#dots)
- [A true likeness in dots](#a-true-likeness-in-dots)
- [Silhouette](#silhouette)
- [The sigil around it](#the-sigil-around-it)
- [Other animals](#other-animals)
- [Fur drawn in line, and dark animals](#fur-drawn-in-line-and-dark-animals)

## Before any of them

**Look for the lines the animal already has.** Fur shows them: up the forehead, around the eyes, back along the cheeks, down the spine and out through the tail. Tattooers draw over a photo along exactly those lines, and let each one run past the body into a long, thin tip. Follow them for a brow, a cheekbone or the place where the sigil leaves the body.

**Keep what makes this one itself:** the pose, the tilt of the head, one huge paw in the foreground, a torn ear.

**Elegant and soft, yet sharp.** That is the balance the style lives on. A skull and thorns are already harsh, so everything else has to answer with something gentle: a small muzzle, round sockets, a relaxed pose, empty paper.

## Sign

6 to 12 strokes. Each does two jobs: tail, back and shoulder in one pull, neck and beak in one bow. Closed eyes are two needles, an ear is two strokes that meet, a paw is a needle with three claws. Test it by the pose: cover the head, and the lean, legs and tail should still say what it is. One or two faint `suggest` strokes are allowed here, and only here.

## Bones and dressed

Read `cat()` in `scripts/skeleton.py` first, then work in this order. Skipping the first step is the usual mistake.

1. **Construction.** Three to five unequal half circles and one or two long curves, each running *through* two joints: shoulder to shoulder across the ribs, over a wrist, around the inside of an elbow, from the tail tip to a paw. They cross the body, they never go around it.
2. **Bones on top**, on the same `Sigil`, so they melt into the curves: `skull`, `chain` for the neck and tail, `ribs`, `bone`, `paw`. Leave some out. One hind leg and seven uneven ribs are enough.
3. **Linework:** one `ink()` over everything, then `hollow(ink, head)` for the dark sockets.

There is no fourth step. **Never sketch the animal's outline**, not even faintly. It traces the photo and pulls the drawing back to a literal picture. If the pieces float without it, they need another half circle through two joints.

**Dressed** is the same bones and the same half circles, plus sigil that leaves *from the joints*: hooks at the elbows, long thin arcs off the shoulder blades, needles below the ribs, a tail whose last bones become a line, a halo or a ledge. No coat, no feathers of texture, no face. Choose one rich place and keep the rest bare.

What makes it calm or frightening:

| Do | Not |
|---|---|
| Big, round, dark sockets with a little light on the floor | Pupils, glints or rings inside. Rings look hypnotised, and pupils stare |
| A short, round muzzle with two small fangs | Rows of teeth, or a long jaw. That reads as a shark |
| No lower jaw, or a very small one, even if the photo is mid-yell | A jaw as wide as the head |
| Ribs in a deep, narrow keel | Wide, flat ribs and collarbones. That is a person's chest |
| Paw bones side by side, short toes, small curved claws | Bones fanning out from one point. That is a human hand |
| A neck, so the skull belongs to the body | A mask floating above a skeleton |
| Ears as two thin, open strokes from where they really are | Ears growing out of the skull's lines like antennae |

With a photo, read these points off the grid yourself: crown, cheeks, nose, ears, shoulders, elbows, wrists, toes, tail.

## Dots

Tattoo dotwork, in `scripts/dotwork.py`. **Dots are the coat and the features. They are never the light in the room, and never an outline.** Where the animal is pale, leave the paper alone and let it dissolve into the page.

From a photo:

```python
from dotwork import *
cat = Photo("cat.jpg", outline)                        # a rough polygon around it, in the photo's pixels
cat.coat_map("coat.png")                               # look: what is fur and what is only shadow?
tone = cat.tone(dark=[eye, eye2, nostril, mouth], pale=[muzzle, tongue], patches=[(cap, 0.7)], shade=[behind_leg], folds=[jaw])
cat.preview(tone, "tone.png")
```

1. Look at the photo and note the outline, eyes, nostrils, mouth, tongue, white areas and real markings. Zoom in for the eyes and mouth: ten good points there matter more than fifty around the body.
2. Look at `coat.png` and decide what is fur and what is shadow (see below). If an ear is missing from the cut-out, add it with `keep`. If a hand is included, use `drop`.
3. Draw the sigil first, then `clear` the space, `stipple` the animal and `fade` the places where they join.

**Fur or shadow?** This is the hardest part, and brightness alone can't answer it. Ask of every dark area: *would it still be there if the animal moved to a window?*

| It is fur | It is shadow |
|---|---|
| Its edge is hairy, and strands of one colour cross into the other | Its edge is smooth, or it follows a fold exactly |
| It sits where markings sit: cap, ears, back, tail, legs as bands | It sits where two parts meet: under the chin, between the legs, behind an arm, along the ground |
| It often has a partner on the other side of the face or body | It is only on the side away from the light |
| Its colour changes, to orange, brown or cream | It is the same colour, only darker |

Then set the tone by the kind of coat:

- **Orange, brown or cream patches:** `warm` finds them by their colour. Leave `coat` at 0.
- **Grey or black patches on a white animal:** grey fur and grey shadow look the same to a computer, so don't let it guess. Set `warm=0` and `coat=0`, and outline each patch yourself in `patches`. The photo's texture fills them in.
- **Mostly dark, or tabby:** `coat=0.4` or more, and name the shadows in `shade`.
- **White all over:** everything at 0 except `fur` and `hairs`. Eyes, nose, a few tufts and a few crumbs are enough.

When you can't tell, leave it out. A missing shadow is never missed, and an extra one looks like dirt.

4. Look at the result at full size and ask:

| What you see | What to change |
|---|---|
| A line around the animal, or around any part of it | Take the line out. For the whole animal, lower `edge`. The edge should be a few crumbs, with gaps |
| Shadows drawn as if they were fur | Add them to `shade`, and set `coat` to 0 for a pale animal |
| A real marking has gone | It was taken for a crease. Outline it in `patches` |
| It is fainter than the frame | Raise `warm`, `fur` or `coat`, and draw the frame with a lower `weight` |
| The face is lost in blotches | Add the muzzle to `pale`, and give the eyes exact outlines in `dark` |
| Mostly dark fur comes out empty | `warm=0`, `coat=0.4` or more |

Only the eyes, nostrils and inside of the mouth come close to black. Fill the eyes in completely: a shine makes them realistic and unsettling. Whiskers are single rows of dots, from `whisker`.

Without a photo, build a tone from a simple outline and a few stripes, as `cat("dots")` does.

## A true likeness in dots

**Nothing dotted ever gets an outline.** Not the animal, not an eye, a nose, a tooth or a claw, on black or on pale paper, not even a thin one. A line around one part makes it stand out like an object you can select in a video game, and the rest of the animal stops belonging to it. If something can't be seen, change the dots around it: darker behind it, or a few loose ones at its edge with gaps. The broken line belongs to the sigil only.

`tone` draws markings and leaves the rest empty. `portrait` draws the whole coat, for when someone wants a realistic animal.

**Realism needs a photo.** A simple or stylised animal can be invented: a sign, bones, a silhouette, the plain dotted cat in `cat()`. A realistic one can't. Drawn from memory it has the wrong skull, and everyone sees it. If there is no photo, ask for one or suggest finding one, and offer a stylised version meanwhile. This goes for dark animals too: the heavy ink of `raven()` is one of the stylised choices, called "ink illustration". If the drawing will be published, the photo must be theirs or have a licence that allows it. "It's everywhere online" is not a licence. Credit the photographer even if the licence doesn't ask for it.

**Black or pale paper?** Both work, so follow where it's going: the page, the shirt, the rest of the set. With nothing to follow, the coat decides. Pale fur and white teeth show best on black, where the dots are the coat. Dark fur shows best on pale paper. Say which you chose and that the other is possible.

**Every photo has different light, so measure it.** `portrait` does that by itself, and `exposure()` shows what it found. Don't carry settings from one photo to the next.

| What it measures | What it means |
|---|---|
| `side` above 0.25 | Lit from one side. Uncorrected, half the animal becomes a shadow |
| `locks` near 0.05 | Soft or blurred fur, so single locks are strengthened |
| `locks` above 0.15 | Crisp fur or flash. More detail would turn it to static, so it is held back |
| `spread` under 0.5 | A flat, hazy photo. It gets more contrast |
| `burnt` or `lost` above 0.05 | Fur with no detail left. Nothing brings it back, so crop, or ask for another photo |

Measuring can be fooled: a big dark patch on one side looks like side light. Compare the result with the photo and set `sun`, `contrast` or `detail` yourself if it's off.

1. **Move in.** Heads and shoulders fill the sheet. But only as far as the photo is sharp: `locks` near 0.05 can carry a whole body, not a close face. With two whole bodies in frame the dots are too large for the faces, and eyes and ears turn to noise. Let the bodies fade before they reach the frame.
2. **Place the features by hand**, from an enlarged grid: eyes in `dark`, a black nose in `noses`, every tooth in `white` and again with `fangs`. On black they are solid. On pale paper they stay empty with a few loose dots at the edge, and the eye fills in the rest. If an eye disappears into a dark mask, add a thin lit line of dots along its lid.
3. **Remove what confuses the shape:** collars, leads, a hand, a tail that looks like a hump behind the head. Fill a collar with the fur beside it. Say what you removed.
4. **Don't invent fur.** Locks drawn on top of the photo's own only add noise.

## Silhouette

One clean black shape. It works because it is so different from the thin line around it, so keep it clean: no fur texture, no dry-brush slivers, no ragged edge.

- Get the shape from `Photo(...).on_sheet(...)` or `outline_mask(ink, smooth(points, True))`, then `silhouette(ink, shape)`.
- Carve only what the pose needs: eyes, nose, mouth, the lines where legs part and toes meet, and the inside of an ear. A few short hairs under the chin are plenty.
- Eyes are cut out whole, with a narrow pupil put back in. Two lids alone look like a mask.
- An open mouth is a cut-out shape with a black tongue inside.
- It turns any animal black. Say so when the real one is white.

## The sigil around it

**Where they meet.** In two or three places, along a line the body already has. A tail in dots thins out until the broken line takes over. A line follows the spine, lifts off at the shoulders and opens into an arc. The animal sits, leans or hangs a paw over a long needle.

- If a sigil line could be mistaken for a second tail or leg, move it.
- Let the animal overlap the sigil, with a little air around it (`clear`).
- Contrast: if the animal is heavy, the sigil is thin. If the animal is soft, the sigil around it is a bit lighter still.

**How much.** Light, medium and heavy are in `_setting()` in `scripts/dotwork.py`.

| Amount | What it has |
|---|---|
| Light | An axis, a ledge, two or three half circles and the lines that leave the body |
| Medium | Also a tall cross, one or two long S lines, circles that touch, a second big arc and hanging pieces |
| Heavy | Also a broken halo behind the head, two unequal parts of a very large circle with needles through them, and a heavy ring and cross below |

More is always more *construction*, with the same thin broken line. These break it:

- Thick or solid black curves. They read as branches from another drawing.
- More and more little hooks. That becomes a rosebush. Add a needle through an arc instead.
- Only straight lines and half circles. It looks measured. One S that travels with the body, down the back or beside the tail, loosens everything.
- Repeats. Three strokes with the same curve side by side look stamped, not grown.
- A complete, tidy ring. Use two unequal pieces.
- Anything busy next to the face. Keep empty paper there.

On a card, pick two out of three: a rich animal, a rich frame, a lot of handwriting.

## Other animals

The head in `skeleton.py` is a cat's. Recall the real skull before drawing another: a dog has a long snout, a wolf a crest and a heavier muzzle, a horse a long wedge with a gap in its teeth, a rabbit two big front teeth, a bird a beak and a ring in the eye. Build it with `pull` and `bow` in the same calm way: big hollow sockets, a clear muzzle, few teeth. A crow is a small dinosaur: a wedge for the skull, a curve for the spine, ribs, legs folded in a Z, and a needle for each feather. `crow()` in `levels.py` has it at every level.

Dots and silhouettes work for any animal without new code.

Insects are nearly sigils already: symmetrical, with arcs for wings and needles for antennae. Draw them with the ordinary method. `moth()` is the example.

## Fur drawn in line, and dark animals

Only when someone wants the whole animal in line instead of dots. If they said "realistic", ask for a photo and offer dots first:

- `likeness` and `features` in `scripts/face.py` build a living face from points, and `cat_face("literal")` in `levels.py` shows the fur.
- Fur is never an outline. A closed contour makes an animal look bald. Build the edge from `tufts`, put `fluff` only where the body turns, and draw patches with `marking` so their edges run out into the pale fur.
- An open eye is a dark seed with needles through it. A sleepy or squinting one is a single thick needle.

For a heavily inked animal, `raven()` in `creature.py` shows `coat`, `plume`, `fan` and `foot`. Offer it as "ink illustration", and keep the sigil and frame light around it, because the bird is already heavy.
