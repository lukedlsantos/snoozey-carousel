---
name: snoozey-carousel
description: >-
  Build an Instagram carousel end to end: the cover that earns the swipe,
  slide-by-slide copy, and the finished 1080x1350 PNGs rendered in the active
  brand's look, ready to post. Use when the user says "carousel", "slides",
  "swipe post", "turn this into a carousel", "make the slides", or has a
  step-shaped, list-shaped or before-and-after idea that would die as a single
  image.
---

# Carousels

> Works on its own with `snoozey-brand-setup`, which is bundled in this repo. It also names `snoozey-captions`, `snoozey-de-slop`, `snoozey-reels` as optional next steps. Each is a separate install; if one is missing, skip that step and say so in the hand-back.

A carousel that reads like a caption cut into pieces gets one swipe and a
scroll. This makes one idea into slides that each hold up alone, then renders
them as files, so the job ends with something to post rather than copy to
lay out.

```bash
python3 ~/.claude/skills/snoozey-carousel/render.py slides.json             # PNGs into the brand's outputs folder
python3 ~/.claude/skills/snoozey-carousel/render.py slides.json --reveal    # and open the folder
python3 ~/.claude/skills/snoozey-carousel/render.py slides.json --html-only # HTML only, no Chrome needed
```

`render.py` uses the Chrome, Chromium or Edge already installed. Set
`CHROME_PATH` if it is somewhere unusual.

## Carousel or Reel

A carousel when the idea has sequence and is worth re-reading: steps, a
framework, a before and after, a checklist. A Reel when it needs motion, a
face, or a payoff that has to be seen happening. One claim on its own is
neither; send it to `/snoozey-reels`.

## Before you write

**Research first.** If the brand folder has a `research/` folder, read the newest entries of `research/trends.md` (what people asked and argued about in the last 30 days on Reddit, YouTube and Hacker News) and `research/learnings.md` (which posts got replies this week), plus `facts.md` for what may be said about the person. Use them for angles, hooks and questions, never as facts about the brand, and never quote the people in them.

Load the brand (`python3 ~/.claude/skills/snoozey-brand-setup/brand.py path`; read `brand.md` and
`proof.md`). Any number, client or quote on a slide comes from `proof.md`,
worded the way it says.

## The deck

6 to 10 slides. Under 5 the swipe never starts; 20 is a book.

| slide | type | job |
| --- | --- | --- |
| first | `cover` | the viewer's problem, six words or fewer, big. One line of promise under it. |
| second | `point` | the stake. Instagram may show this slide first to someone who skipped the cover, so it cannot be setup. |
| middle | `point`, `metric`, `quote` | one idea each: a head of 3 to 7 words, at most 25 words under it. |
| second to last | `list` | the recap. The slide people screenshot and send, so it must read with no context. |
| last | `cta` | one ask: the keyword, save, or follow. |

`metric` is for a real number from `proof.md` ("8 → 30" plus what it counts).
`quote` is for an approved client quote, used only on that client's own story.

## Running it

1. **Write the copy** as a plain list the user can read in ten seconds. No
   rendering yet.
2. **Polish and check** the copy with `/snoozey-de-slop` and
   `python3 ~/.claude/skills/snoozey-brand-setup/brand.py check`, then `facts.py` on the
   slide copy (`python3 ~/.claude/skills/snoozey-de-slop/facts.py slides.txt`).
3. **Get approval.** Render only after the user says the words are right.
4. **Write `slides.json`** in a scratch folder:

   ```json
   {
     "name": "sales team not selling",
     "alt": "Cover: Your sales team isn't selling. ...",
     "slides": [
       {"type": "cover", "head": "Your sales team isn't *selling*.", "sub": "..."},
       {"type": "point", "head": "...", "body": "..."},
       {"type": "metric", "head": "...", "metric": "8 → 30", "label": "..."},
       {"type": "list", "head": "...", "items": ["...", "..."]},
       {"type": "cta", "head": "...", "sub": "..."}
     ]
   }
   ```

   `*word*` puts one word in the accent colour. Use it once a slide at most.
5. **Render**, then look at every PNG yourself before handing over. A
   headline that came out small was too long; cut words and render again.
   Open `preview.html` to see the cover as the profile grid crops it.
6. **Caption** with `/snoozey-captions`, as Job B: the cover used its six words,
   so the caption carries the context.

## Design rules the renderer keeps

- Slides show progress as a thin bar, never "3/8" and never 01, 02, 03.
- No boxed labels, pill tags or small mono kickers.
- Nothing glows or fades behind text; colour sits in the corners.
- Type never drops below 32px. It is read at a third of its size on a phone.
- Text stays 120px clear of every edge, so the grid crop never cuts it.
- The handle sits on every slide, because screenshots travel without you.

New brand looks go in the brand's `brand.json` and `theme.css`, never in
`render.py`.

## Hand back

```
carousel · 8 slides · rendered
  cover       "Your sales team isn't selling."
  files       ~/Documents/snoozey-social/2026-10-30 sales team not selling/
  alt text    alt.txt
  checks      polish pass · brand check pass · facts traced
  next        /snoozey-captions (Job B)
```

Nothing is uploaded. The user posts it.
