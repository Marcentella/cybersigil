---
name: cybersigil
description: Draw cybersigilism, the thin, thorned, broken-line ornament seen in tattoos, album art and Y2K-goth graphics, as real SVG and PNG artwork using a bundled drawing kit. Use this whenever someone asks for cybersigilism, cyber sigils, cybersigil tattoo flash, neotribal-adjacent spiky linework, or a thorny divider, underline, border, frame, emblem, letter, timeline, icon or loading spinner, or an animal, pet or creature in this style, as bones, dotwork or a silhouette, or for handwritten manuscript texture (scrawled notes, a mirrored letter, ink lorem ipsum), or wants a photo, sketch, page, poster or theme turned into cybersigil, even if they only describe sharp gothic techno lines. Also use it for marks in this style that grow with a number, such as tags, streaks, mentions or entries that get more elaborate with use, and when an earlier attempt came out looking like tree branches, vines or generic tribal. Load it before asking anything or drawing, because it has questions for the person to answer first.
license: MIT
compatibility: Requires Python 3.9+ with numpy, opencv-python-headless and contourpy.
metadata:
  version: "2.4.0"
---

# Cybersigil

## First: ask, then draw

Go through this list before opening a script. Ask every question that applies in **one message**, then stop and wait.

| Does the piece... | Ask |
|---|---|
| show an animal? | What should it be made of? And how much sigil around it? |
| show another real thing: a plant, an object? | How recognisable should it be? |
| include handwriting, notes or a manuscript? | Should people be able to read it? |

**What should the animal be made of?** The first three are the sigil's own line. The last two are a second art style, with a sigil growing out of it.
- **Sign:** a few needles and curves. You only sense the animal
- **Bones:** a calm little skeleton in lines and half circles
- **Dressed:** the same skeleton, with a full sigil growing from its joints
- **Dots:** tattoo dotwork that shows its real coat and face. The best choice for someone's own pet
- **Silhouette:** one clean black shape with only the eyes, nose and mouth cut out

**How much sigil around it?** Light, medium or heavy.

**How recognisable should it be?** Sign, bones, dressed (the thing and its sigil melted into one body), or literal (its true shape, still in broken line).

**Should people be able to read the handwriting?** Scribble (texture only), their own words, or lorem ipsum as a placeholder.

These choices change the whole drawing, and people rarely know they have them, so picking quietly takes the choice away. It is tempting to skip this because the request already sounds complete. None of these is an answer:

- "a raven", "my cat", "this", or a photo. That says *what* to draw, not what it is made of
- "some old handwriting somewhere". That doesn't say whether it should be readable
- "you pick the name", or any freedom given for one detail. It covers that detail only

These are answers, so skip that one question: "abstract", "skeletal", "dotwork", "stippled", "solid black", "minimal", "ornate", "just texture", or the exact words to write. Skip all of them only if they said not to ask, or if it's a scheduled run with nobody there. Then use dots for a photo of an animal and dressed for anything else, a medium sigil, and scribble for decoration or lorem for a layout, and name the other choices when you deliver.

Don't hold the drawing up over anything else. Pick sensibly and say what you picked.

## The method

Without a method, this style comes out as tree branches: curves that fork into smaller curves. Cybersigilism isn't grown, it's constructed. Straight needles, imperfect half circles and long S lines cross each other, small hooks collect on them, and the whole thing is then drawn with a pen that keeps lifting. Work in that order, because each step hides the one before it.

**The subject is the skeleton, not the canvas.** Build it out of the same needles, half circles and hooks as any sigil, on the same `Sigil`, so everything melts together. Never finish an object and then add ornament. If you could peel the ornament off and still have the object, start again. The odd little cells and webs where lines meet are the point, and they only appear when it is all one body.

There is an order, and each step is thinner than the one before:

| | What | Width | How much |
|---|---|---|---|
| 1 | The bones of the subject, running past their own corners | 13 to 17 | As few as still say what it is |
| 2 | Half circles threaded through the bones, over and then under | 11 to 14 | Three to five |
| 3 | Needles driven right through, up or down, some with a crossbar | 9 to 12 | Five to eight, no two the same length |
| 4 | Hooks, on the outer sides | 6 to 8 | Uneven, thicker near joints |
| 5 | What hangs: needles let go downwards | 5 | Only under a half circle |

**Steps 2 and 3 go through the main body, not only what it stands on.** The easy mistake is to melt the table and leave the machine on it as a clean outline. At least two half circles and three needles pass through the part that gives the thing its name. An arch resting on the top edge doesn't count: it has to cross the lines and come out on the other side. A round part, like a wheel, is one of the half circles, so a bone or a needle runs through it into the rest. Give a crossbar to two or three needles at most, or they turn into a row of matching crosses.

Then stop. Keep one long stretch of bone bare and one opening empty, because that is what keeps the subject readable. Empty means nothing hangs in it either. Detailed crosses, beads, medallions and leaves pull the eye away from the subject, so leave them out unless the person asks. `scripts/melted.py` does this for a shotgun and a coffee pot. Use a high melt (`melt=3.0`). Pale ink on black suits it.

1. **Skeleton.** Start with a cross: two lines. Then ask what the thing is, because that decides where the curves are.
   - **Built** (a table, a window, a lamp post, a machine): straight, with `bar`. Draw its structure, not its surface. The body curves only where the real one does, such as an arch or a bracket. Then look at its **joints**, because that is where the curves live (see below). "More industrial" or "more modern" means straighter, not more parts.
   - **Alive** (a cat, a snake, a person, a plant): curved. Bodies are never straight, cats least of all. Use long S lines (`sway`), and let them go **along with the body**: start wide at one end, lean in, run beside it, slip across at a shallow angle, peel away at the other end. A curve that cuts square across the subject stops the eye.
   - **Both together:** the built thing stays straight and the living one bends around it. That contrast is the balance.

   Whatever it is, three words decide if it works:
   - **Joints.** Before adding any curve, find the places where two lines meet: a post into a top, a leg into a rail, a crossing. A curve there eases one line into the other, leaving along the first and arriving along the second. A curve that starts in the middle of nowhere connects nothing and looks scattered.
   - **Flow.** One long S leads. It goes *through* a crossing and comes out on the other side. Smaller curls grow off the big curves, turning the other way, and not off the structure.
   - **Balance** between straight and curved. The plainest example is a level needle with one long S winding around it like a snake: the needle holds, the snake moves. Every drawing needs both. If the subject is straight, the sigil around it brings the curves, and the other way round.

   Let it reach outward too: an uneven cross at each end, a rail that runs past its post. The sides answer each other and never match.

   All straight looks like a blueprint, all curved looks like ironwork or vines. Lines cross, they don't branch.
2. **Small shapes.** Hooks, diamonds, crossbars and hanging needles sit on the skeleton, uneven in size and spacing. Hanging stars are a prop: one or two, not a curtain.
3. **Linework.** Only the outline is drawn, in broken strokes: uneven pressure, gaps, dots that carry on after the line stops, flecks inside thick parts, and construction lines fading past the ends.

`scripts/cybersigil.py` does step 3 for you and gives you the pieces for 1 and 2. Your job is the composition.

## Say what's possible

People often know only the emblem. When a request leaves room, mention in one line what else would suit it, then carry on with what they asked for. Don't recite the list.

| They're making | Worth offering |
|---|---|
| A page, theme or app | Dividers, underlines and frames that fit any size |
| Anything with counts, streaks, tags or dates | Marks that grow, or a timeline that fills up |
| A poster, cover, journal or background | A handwritten manuscript behind or beside the sigil |
| A mood or a state | Shattered, dusty or doubled versions |
| A tarot card, tattoo or cover | An animal as bones, dots or a silhouette, or a plant, with a sigil growing out of it |
| A site or app | A matching spinner or small icons |

## Quick start

```bash
pip install -r requirements.txt   # numpy, opencv-python-headless, contourpy
```

If the install is refused because Python is externally managed, use a virtual environment.

```python
import sys; sys.path.insert(0, "<this skill's folder>/scripts")
from cybersigil import *

s = Sigil(600, 900, seed=3)
axis = s.line(300, 420, DOWN, 300, 340, 18)            # skeleton
ring = s.arc(300, 340, 170, -2.6, 2.9, 15, drift=0.2)
s.dress(axis, every=70); s.dress(ring, every=44)       # small shapes
s.cross(300, 560, RIGHT, 120, 10); s.drops(ring, 7, 120, 0.3, 0.7)
ink = s.ink()                                          # linework
ink.svg("sigil.svg"); ink.png("sigil.png")
```

Read [scripts/examples.py](scripts/examples.py) before a real piece. It has a mirrored emblem, a divider, a frame with room for type, a letter and a data drawing, each short enough to adapt. [references/kit.md](references/kit.md) lists every call and what its numbers do.

## Composing

- **Pick one dominant thing.** One long axis or one big ring, three or four times larger than anything else. Even-sized parts read as a pattern, not a sigil.
- **Leave the ends sharp and the middle crowded.** Detail gathers where strokes cross. Long, bare needle ends give it speed.
- **Vary by a lot.** Hooks of 12 and 40 look drawn. Hooks of 22 and 26 look stamped.
- **Let strokes overlap on purpose.** They melt into webbing where they cross. Parts that float beside each other look like clip art, so run an axis through them.
- **Symmetry goes in the form, not the ink.** Draw half, call `mirror()`, then `ink()`. Flipping finished artwork looks digital, because both sides break in the same places.
- **Keep the empty space.** If the inside of every shape is full, take the smallest shapes out first.
- **Dark areas in the line are drawn, not filled.** A flat black shape with neat white ticks looks like a linocut or a logo beside broken lines. Build it from strokes: a hairy edge, light combed out in patches, some parts nearly solid and some scratchy. Nothing evenly spaced, no ruler-straight line down a feather, no smooth outline around a foot. Zoom in on the darkest area and compare it with the thinnest line: the same pen should have drawn both. Small sizes and a silhouette animal are the exceptions.
- **Leave room outside a frame.** Thorns and tips point outwards too, so set the rails in by about 10% of the width.
- **Black and bone.** One ink colour on one flat paper. Gradients, bevels, glows and chrome fills hide the line, so add them only when asked.

## Look, then fix

Always open the PNG and look at it, at the size it will be used. The numbers can't tell you whether it works. Try a few seeds too: the same composition can be dull on one and right on the next.

| What you see | What to change |
|---|---|
| Tree branches or vines | Long `curve` strokes, or curves leaving curves. A line that forks is the problem, not a line that curves. Swap the forks for `line`, `arc` and `sway` strokes that cross |
| A furry caterpillar | Hooks too even or too dense. Raise `every`, widen the `size` range |
| Barbed wire | Only an axis with hooks. Add half circles and a crossbar |
| Ornament sitting on top of an object | You drew the object first. Rebuild it from sigil parts on one `Sigil`, in the order above |
| The base is melted but the object on it is an outline | Move two half circles and a few needles up, so they cut through the object's own lines |
| Brickwork, or a subject lost in the web | Too many crossings. Take out half of the needles and clear one long stretch and one opening |
| Stiff, like a blueprint | Only straight lines and crossings. On something built, ease a few joints with a curve, and send one S through a crossing. On something alive, turn one or two lines into an S with `sway`, with unequal halves, and never across a face |
| An illustration of furniture | You are explaining the object. Go back to the cross and its few straight members, and decorate those: a low-pressure line beside them, a crossbar, one drooping star |
| A coat rack, or curves scattered about | They sit on tips or in the middle of a member. Move them into the joints, let one S lead, and grow the small ones off the large |
| Curves that look stuck on | They cut across the subject. Turn them until they travel the same way it does |
| A clean vector icon | Raise `gaps`, or the drawing is too small for the pen: compose larger and scale down |
| Grey mush when small | Under about 48 pixels, use `solid()` instead of `ink()`. From 48 to 100, fewer shapes, `melt=2`, `gaps=0.5`, `weight` 1.2 or more |
| A blob where strokes meet | Too many strokes through one point. Move them apart or lower `melt` |
| Thorns or needles sliced flat at the edge | A tip runs about 20% past its length, more with `overshoot`. `svg()` and `png()` warn about this, and `ink.cut_off()` names the sides. Fix it with a bigger sheet or shorter lines, never by ignoring it. If you paste a drawing into a larger page, check the drawing itself, not just the page |
| A realistic illustration with thorns added on | It started from the surface, or was dressed in texture instead of sigil. Go back to the bones. For an object, follow the order in the method. For a plant or animal, build it from `blade`, `hook` and `dress` |
| Stiff, like a diagram | Even or matching strokes. Vary every length. On something alive, also bend them |
| An anatomy sketch, or bones floating on the page | No construction. Run half circles and long curves through the joints before drawing the bones |
| The face doesn't match the photo | It was improvised. For a real pet, use dots from the photo |
| Shadows drawn as fur | See "Fur or shadow?" in references/animals.md |
| A cartoon | A closed, rounded outline with solid features. Take the outline away |
| It looks like a person's chest or hand | Wide, flat ribs, or bones fanning out from one point. Use `ribs` and `paw` from `scripts/skeleton.py` |
| Black branches or thorns from another drawing | Solid, smooth strokes in the sigil. Everything around the subject is the kit's broken line |
| A row of matching strokes | Two neighbours with the same curve and spacing. Take one out or change it completely |
| Too clean, like a sticker or a logo | Solid polygons. Redraw dark parts with `coat`, `plume` and `foot`, or add strokes across their edges |

## Animals

**Read [references/animals.md](references/animals.md) before drawing any animal.** It has the steps for all five styles, and the mistakes that make each one fail. In short:

- **An animal and a sigil are two different kinds of drawing.** A cross is already lines and a moth nearly is, so one set of rules covers them. A cat is soft weight and a pose. Force it into needles and it turns into noise or a monster. So either draw its *skeleton* in the sigil's line, or draw the animal in *its own style* and let a sigil grow out of it.
- **Sign, bones and dressed** are built in the order of the method: half circles through the joints first, bones on top, then one pen over all of it. `scripts/skeleton.py` has a calm skull, spine, ribs, limbs and paws. Never sketch the outline of the animal afterwards.
- **Dots and silhouette** are the animal's own style, in `scripts/dotwork.py`. For a real pet, take the dots from the photo. That is what gets the face right. Dots are fur, never shadow, and telling them apart takes your eye: check `coat_map` and the guide.
- **Nothing dotted gets an outline**, not even its teeth or eyes. One outlined part stands out like a selectable object in a game. Hint at the edge with a few loose dots.
- **"Realistic" always means asking for a photo first**, one they took or may use, for black animals too. Without one, offer the stylised choices, and name them honestly: an animal drawn in ink like `raven()` is an ink illustration, never "realistic" or "true to life". `portrait` in `scripts/dotwork.py` draws the whole coat, on black or pale paper, and measures the photo's light first.
- **They meet in two or three places**, along a line the body already has: a tail that thins out into a needle, a line that lifts off the spine, a paw resting on a ledge.
- **More sigil means more construction, never a different pen.** Add needles through arcs, half circles, crosses and drops. Solid black branches and rows of matching strokes look pasted in from another drawing.
- **Gentle beats frightening.** Big round hollow sockets, a tiny muzzle, two small fangs, no lower jaw. If it could be a black metal logo, it has gone too far: use fewer broken lines and drips, longer curves and more empty paper.

## Plants, objects and other real things

`scripts/levels.py` draws a cross and a lily from sign to literal, and a crow at every level. `scripts/melted.py` melts a shotgun and a coffee pot into their sigils, and is the best model for any object. `scripts/built.py` builds a table, a window and a city lamp from a cross. They are the calmer version. Read the nearest before starting something new.

**Every level grows from the same few lines, so find those first.** A cross is two lines, and the rest is a hand looking for the cross around them. Ask what holds the thing up and which way it leans, not what its surface looks like.

| Level | How to draw it |
|---|---|
| **Sign** | 6 to 12 strokes, each doing two jobs. Leave parts out. One or two faint `suggest` strokes are enough |
| **Bones** | What holds it up, in needles and bows that cross and overshoot where they meet. Half circles run through the joints |
| **Dressed** | **An object:** one body with its sigil, built in the order of the method, like `scripts/melted.py`. **A plant or emblem:** the same lines, richer in the style's own shapes and nothing else. A petal ends in a hook, a stem grows thorns |
| **Literal** | The true shape in open, flowing line, still held by a sigil |

**More dressed never means more realistic.** A cross at the third level is still two lines, now with a ring, hooks and drops. The moment something gets shading, a shiny highlight or a coat of texture, it stops being a sigil and becomes an illustration with thorns on it.

**Nothing is even or matching.** Built things stay straight, so vary their lengths and let them overshoot. On anything that grows, bend long strokes (`bow` with a bend of 0.03 to 0.08 and `ends=0`), draw an important line twice so the two disagree, and give each petal or finger its own length and curl. A flower with six equal petals looks like an icon, so turn it to the side and let it droop. Keep mirror symmetry for emblems and insects.

**Literal** is the true shape with the same pen. Study `lily("literal")`:

1. Get the real proportions and overlaps right. This is the one level where the outline should be correct.
2. Shade with long lines that follow the form and gather into one dark heart. `flow` runs them between two outlines, and `veined` does it for a petal, leaf or fin. Rows of short, even hatching look like a children's book.
3. Leave the forms open. Most of the inside stays paper.
4. Keep it caught in a sigil. Take the subject away, and what's left should still be a cybersigil.

`scripts/creature.py` has `bloom` for a whole lily, `feather` and `fringe` for antennae and edges, and `moth()` as a full example.

## Working from a reference

First work out what the picture is for. If it isn't clear, ask.

- **A photo of the subject** ("my dog", "this flower"): take the pose, the proportions and the one or two features that make it that one. For dots, the photo becomes the drawing (see `Photo` in `scripts/dotwork.py`). For the line styles, run `guide(photo, 1000, "grid.png")` from `scripts/reference.py`, look at the numbered grid, and work out for yourself where the joints, tips and turns are. Finding points and outlines is your job, not a question for the person. `compare(photo, ink, "check.png")` shows where a drawing slipped.
- **A style example:** take the density, contrast, line weight, sharpness and how much paper is left. Turn those into numbers: `weight`, `gaps`, `melt`, how often you `dress`, and how thick the axes are. Say in a sentence what you took from it. Don't copy its composition.
- **Their own sketch or logo:** keep its layout and proportions, and redraw the lines.
- **Several pictures:** ask which one is for the subject and which is for the style, unless it's obvious.

**Show what is in the photo.** Note which eyes are open, how wide the mouth is, the tilt of the head and where the markings really are. Don't add a wink, fangs or a smile that isn't there.

**A funny photo doesn't make a funny style.** Keep the silly pose exactly and draw it with the same seriousness as a raven. The contrast is what makes it good. Round shapes and big shiny eyes turn it into a cartoon.

A reference changes the subject and the settings, never the sigil's method. If the picture is a watercolour or a 3D render, take its subject and draw it as a cybersigil. A photo of a person is fine for pose and hands. Faces come out badly in this style, so suggest a skull, a mask or a turned head.

## Stay faithful

This skill does one thing. Whatever the subject, level or reference, the result is flat ink on flat paper, with a sigil built from needles, imperfect half circles and S lines, drawn with a line that breaks. An animal inside it may be dots or one solid shape, but the sigil around it never changes. Before delivering, check that all three are visible. If one is missing, it isn't finished.

If someone wants something this style isn't, such as a clean logo, a cartoon, a photorealistic portrait, colour shading or chrome 3D, say so in a sentence and offer the closest cybersigil version. If they'd still rather have the other thing, make it without this skill and don't call it cybersigilism.

## Small sizes, icons and spinners

The broken line is the style's charm at 100 pixels and up, and grey fuzz at 32. Small versions are a different drawing, not a shrunken one: `solid()` gives a filled silhouette. Use about half as many thorns, make them twice as thick, and drop the hooks and drops. Check it at the exact size. If it will appear both large and small, deliver both.

`spinner(size)` in `scripts/spinner.py` returns a finished loading spinner as one SVG and switches to the solid version under 48 pixels. If you build your own moving piece:

- Leave a visible gap or a heavier end, or nobody can see that it turns.
- Parts turning at different speeds must clear each other at every angle, not only in the first frame. Compare the inner part's furthest reach with the outer part's nearest edge.
- Turn around the exact centre and leave room for the longest thorn, or it wobbles and clips.
- Under `prefers-reduced-motion`, fade gently instead of spinning.
- Label it "Loading" for screen readers.

## Marks that grow with a number

When a drawing stands for something counted (tags, mentions, streaks, entries, plays), let the count change its structure, not just its size. `scripts/growing.py` has these ready:

- `tally(count, seed=name_seed("tea"))` is one mark per name. It starts as a bare needle, gains a hook for each use, then a crossbar, a ring that slowly closes, rays, hanging pieces and a second ring.
- `timeline([(0.1, 3), (0.42, 8)])` is a needle per event along an axis, with more arches as it fills.
- `underline_css(".name", level)` puts a blade under inline text of any length, and `border_css(".card", level)` frames a box of any size. `level_for(count)` turns a count into a level.

If you design your own, keep these rules, because they are what make it feel alive instead of random:

- **Same thing, same mark.** Seed from the name, never from the count or the position in a list. People learn to recognise their marks.
- **Add, don't reshuffle.** Give each part its own random source, so the hook that appeared at 5 is still there at 50. One shared source redraws everything on every change.
- **Fast, then slow.** Every step shows up to about 10, then change comes at milestones. Otherwise 200 is a black blob and 1 looks like a mistake.
- **Save new structure for milestones.** A ring starting to close means more than a fifteenth hook.
- **Show the number too** in plain text when it matters. Nobody can read 37 off a sigil.
- **Redraw only when the count changes.** Cache by name, count and anything else that alters the drawing. The form stays the same between counts, but the breaks in the line fall in new places.

## Handwritten manuscript

`scripts/manuscript.py` writes in a loose one-stroke cursive, on the same kind of sheet as the drawings. There are three kinds of words, and they do different jobs:

| `words=` | What it is | Use it for |
|---|---|---|
| `"own"` | The person's text, kept readable | A note, a caption, something they wrote |
| `"lorem"` | Latin filler in the same hand | Layouts whose text comes later |
| `"scribble"` | The rhythm of writing with no meaning | Texture behind or beside a drawing |

Which one to use is the person's choice, so ask first (see "First: ask, then draw"). Readable text that was meant as decoration pulls attention, and scribble where a message was expected is useless.

```python
from manuscript import *
manuscript("I left the window open for the rain", size=12).svg("note.svg")
manuscript(words="lorem", lines=9).svg("filler.svg")
manuscript(words="scribble", lines=16, mirror=True, struck=2).svg("texture.svg")
```

- **Their words stay theirs.** Don't invent a personal note and present it as the person's, and don't copy lyrics, poems or book passages. If they want readable text but give none, ask for it or use lorem.
- **Check before drawing.** `missing(text)` lists characters this hand can't write. It covers the Latin alphabet, digits, common punctuation, and accents such as á, ñ, ü and ç. Most capitals are enlarged small letters, so ALL CAPS looks wrong: use normal sentences.
- **Readable means at the real size.** Look at it there. If a small letter is under about 12 pixels tall, use a font.
- `mirror=True` looks like ink seen through the page. Combine it with scribble or lorem, not with words people need.
- `struck` crosses words out. Leave it at 0 for anything that has to be read.
- As texture, set it back: 30 to 45% opacity, behind the sigil, clear of real text, and hidden from screen readers. `behind(front, back)` in `creature.py` does this and thins the writing around the drawing. Leave some of the page empty: lines from edge to edge crowd the main subject. If it carries words, put the same words in the alt text.
- It's a drawn hand, not a signature. Don't use it to imitate a real person's handwriting.

## Type and interfaces

- Keep words that must be read in a real font: a sharp old-style serif or a fine script suits it. Check the font's license if the work will be shared.
- The kit can draw a single letter or monogram. Build it from straight `line` needles and one or two `arc` half circles, thick (25 to 35), with overshooting serifs and only a handful of hooks placed by hand. Letters drawn with `curve` and `dress` turn straight back into twigs. Whole words become hard to read quickly, so say so if someone asks for one.
- In a page or app, use the drawing for one big moment and small dividers. Controls stay plain and readable.
- Use the SVG as an image or CSS background. For lines and boxes that must stretch, use `underline_css` and `border_css` instead of scaling a drawing, which would thin or fatten the pen.
- Don't animate it unless asked. A spinner or loader counts as asking.

## Meaning in the damage

Finished ink can be hurt in ways that carry a mood or a state: `shatter` snaps it and knocks one half aside, `dust` lets one end crumble. For a doubled, unsteady look, lay a fainter copy a little to one side. One kind of damage per piece is enough.

## Keep it original

Draw from the method, not from someone's artwork. For reference images, see "Working from a reference". For a tattoo, say that this is a starting drawing that the tattooer should redraw to fit the body and simplify where lines are too close.
