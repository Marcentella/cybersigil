<p align="center">
  <img src="images/banner.png" alt="A long line crossed by needles and half circles, with three lilies in bloom">
</p>

<p align="center">
  <b>A skill that teaches Claude to draw cybersigilism.</b><br>
  Thin, thorned, broken lines, as real SVG and PNG artwork.
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#ask-for-anything">Gallery</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#more-than-pictures">More than pictures</a>
</p>

## From a few strokes to the real thing

You choose how far to take it.

![A cross, a lily and a crow, from a few strokes to their true shape](images/levels.png)

## Ask for anything

Describe it in plain words, or attach a photo or a sketch.

| ![A small cat skeleton waving](images/tile-bones.png) | ![The same skeleton with a halo, a ledge and hanging needles](images/tile-dressed.png) | ![A black cat sitting inside a sigil](images/tile-silhouette.png) |
|:---:|:---:|:---:|
| **Bones**<br>"a cat, just its bones" | **Dressed**<br>"now go all out" | **Silhouette**<br>"a black cat, solid, with a sigil around it" |
| ![A close-up of a dotted tabby cat, with a line lifting off its back](images/tile-dots.png) | ![A crow in a few loose strokes](images/tile-sign.png) | ![A tarot card called The Vigil, with a dotted cat](images/tile-card.png) |
| **Dots**<br>"my cat, dotwork" and a photo | **Sign**<br>"a crow, barely there" | **Cards**<br>"make a tarot card out of this" |
| ![A moth with thorned wings](images/tile-moth.png) | ![A raven on a thorned perch](images/tile-raven.png) | ![Two lilies caught in a thorned arch](images/tile-lily.png) |
| **Insects**<br>"a moth for a tattoo" | **Dark ink**<br>"a raven, heavy and black" | **Plants**<br>"a real lily, literally" |

**Every name in bold is a word you can use:** "a crow as a sign", "my cat, dressed", "a fox in dots". If you don't pick one, it asks.

**Using a photo of your pet?** Choose dots. They are taken from the photo, so the face, the markings and the silly expression are the real ones.

## Objects

"a shotgun, go crazy" or "a steaming moka pot". The object isn't drawn and then decorated. It is built from the same needles, half circles and hooks, so it melts into the sigil.

![An old double-barrelled shotgun and a steaming moka pot, both made of needles, half circles and hooks, on black](images/objects.png)

Or keep it calm: "a table", "a window with a table underneath", "a city lamp post". They start as a cross and stay straight, with curves where the lines meet.

![A table, a tall window over a table and a two-armed city lamp, in straight broken lines, with curves at the joints](images/built.png)

## Realistic animals

"make a tarot card called The Pack" and a photo. It works on black or pale paper, whichever suits where it's going.

![Two wolfdogs, one snapping at the other under a thorned moon, on a black tarot card and again on pale paper](images/pack.png)

Realism needs a photo, and the sharper the better. The skill measures its light first and corrects only what needs it. If you plan to publish the drawing, use a photo you took or one whose licence allows it.

<sub>After a photo by [Honza Reznik](https://unsplash.com/photos/a-dog-biting-another-dogs-nose-s-1s5LNNSFk) on Unsplash.</sub>

## Choose how much

Light, medium or heavy. The cat stays the same and the sigil grows around it.

![The same dotted cat with a light, medium and heavy sigil](images/amounts.png)

## Install

**Claude Code**

```
/plugin marketplace add Marcentella/cybersigil
/plugin install cybersigil@cybersigil-skill
```

**Claude app:** download `cybersigil.skill` from the [releases page](https://github.com/Marcentella/cybersigil/releases) and upload it where you manage your skills.

**Other agents:** it uses the open skills format, so this should install it, but I haven't tested it outside Claude.

```bash
npx skills add Marcentella/cybersigil
```

Then just ask:

> make a tarot card out of this cat, cybersigilism style, with a frame

It asks a question or two first, such as what the cat should be made of and how much sigil you want. Then it draws.

Built and tested with **Claude Opus 5.6**. Other models can run it, but drawings depend on the model's eye, so results may vary.

It needs Python 3.9 or newer, with numpy, opencv-python-headless and contourpy.

## How it works

Ask an AI for a cyber sigil and you usually get vines: curves that fork into smaller curves. The real thing isn't grown, it's built, in this order:

![Half circles, then bones, then the broken line](images/steps.png)

1. **Half circles**, needles and S lines that cross each other.
2. **Bones**, or whatever holds the subject up, placed on top so everything melts together.
3. **One broken line** over all of it, with uneven pressure, gaps and trailing dots.

The skill holds the method, the common mistakes and how to fix them. A small Python kit does the pen work.

## More than pictures

### Emblems, letters and posters

![A gig poster, a letter R and a snapped emblem](images/samples.png)

### Marks that grow

Give it a name and a number. The same name always gets the same mark, and it gains parts as the number climbs. Good for streaks, tags and habits.

![Two marks growing from 1 to 100](images/growing.png)

### Timelines that fill up

![A timeline with 24 events](images/timeline.png)

### Underlines and frames that fit any size

![Underlines under names, and frames at three levels](images/lines.png)

### Handwriting

Your own words, lorem ipsum, or scribble that only looks like writing.

![Readable text, lorem ipsum and mirrored scribble](images/manuscript.png)

### Loading spinners

<img src="images/spinner.svg" width="180" alt="A thorned ring turning around a four-pointed star">

One small SVG that moves by itself. Under 48 pixels it switches to a solid shape so it stays sharp.

## Good to know

- If a drawing is dull, ask for a few versions. Small changes make a big difference.
- Single letters work. Whole words are hard to read in this style.
- For a tattoo, treat the drawing as a starting point and let your tattooer redraw it for your skin.
- Cats have their own skeleton. For other animals, dots from a photo and silhouettes are the safest choice.

<details>
<summary><b>Use the kit without Claude</b></summary>

```bash
cd skills/cybersigil
pip install -r requirements.txt
python scripts/examples.py out      # emblem, divider, frame, letter, chart
python scripts/levels.py out        # cross, lily and crow at every level
python scripts/melted.py out        # shotgun and coffee pot
python scripts/built.py out         # table, window and city lamp
python scripts/skeleton.py out      # the cat's bones
python scripts/dotwork.py out       # dots and silhouette
python scripts/creature.py out      # moth and raven
python scripts/growing.py out       # marks, timeline, underlines, frames
python scripts/manuscript.py out    # handwriting
python scripts/spinner.py out
python scripts/face.py out          # a living face in line
```

Every call is listed in [kit.md](skills/cybersigil/references/kit.md).

</details>

## License

[MIT](LICENSE). Every drawing on this page was made with this skill. The Pack is based on a photo by Honza Reznik, used under the [Unsplash License](https://unsplash.com/license).
