# snoozey-carousel

**Write a carousel that earns the swipe, then render the finished 1080x1350 PNG slides in your own fonts and colours.**

A skill for [Claude Code](https://claude.com/claude-code), by [snoozey](https://snoozeyai.com).

## Who it is for

Anyone who has a list, a set of steps or a before and after, and no time to lay out slides.

## What it does

- Decides whether the idea is a carousel or a Reel, and says why.
- Writes the cover, the stake, one idea per slide, a recap slide people screenshot, and one ask.
- Renders the slides as PNGs with `render.py`, using the Chrome, Chromium or Edge already on your computer.
- Keeps design rules for you: type never below 32px, text 120px clear of every edge, a thin progress bar, your handle on every slide.
- Writes alt text and a preview of how the cover crops on your profile grid.

## Example

A throwaway brand (Example Studio, not a real business) rendered from `examples/slides.json`:

![Example cover slide](examples/output/slide-01.png)

Try it without touching your own brands:

```bash
export SNOOZEY_BRANDS_HOME=$(mktemp -d)
mkdir -p "$SNOOZEY_BRANDS_HOME/brands" && cp -R examples/brand "$SNOOZEY_BRANDS_HOME/brands/example"
python3 skills/snoozey-brand-setup/brand.py use example
python3 skills/snoozey-carousel/render.py examples/slides.json --out ./try-it
```

## What you get

- `snoozey-carousel`: the skill, `render.py` and an `example.json` to test a look.
- `snoozey-brand-setup`: the setup skill. Your fonts, colours, wordmark and optional `theme.css` live in the brand folder, never in the renderer.
- A throwaway example in `examples/` (a test brand, its slide copy and the rendered slides).

`snoozey-brand-setup` is bundled so this skill works on its own. It is the same copy in every snoozey Instagram repo, so installing several is safe.

## Install

```bash
git clone https://github.com/lukedlsantos/snoozey-carousel.git
cp -R snoozey-carousel/skills/* ~/.claude/skills/
```

Or copy the folders inside `skills/` into `~/.claude/skills/` by hand. Start a new Claude Code session, then say "set up my brand". `snoozey-brand-setup` asks three short batches of questions and writes a brand folder under `~/.claude/snoozey-brands/`. Every snoozey Instagram skill reads that same folder, so you set it up once.

## Requirements

- Python 3, standard library only.
- Chrome, Chromium or Edge for PNGs. Set `CHROME_PATH` if it is somewhere unusual. `--html-only` needs no browser.

## Optional keys

None. No key is needed and nothing here calls a paid service.

## Works well with

This skill names these skills as optional next steps. Each is a separate install, and this one works without them:

- [snoozey-captions](https://github.com/lukedlsantos/snoozey-captions)
- [snoozey-de-slop](https://github.com/lukedlsantos/snoozey-de-slop)
- [snoozey-reels](https://github.com/lukedlsantos/snoozey-reels)

## What it will not do

It never posts, schedules, follows, likes or messages anyone. Every skill ends in text or files you use yourself. A number that is not in your brand folder does not get used.

## More snoozey skills

**Websites**: [snoozey-design](https://github.com/lukedlsantos/snoozey-design), [snoozey-website-samples](https://github.com/lukedlsantos/snoozey-website-samples), [snoozey-quiet-minimal](https://github.com/lukedlsantos/snoozey-quiet-minimal), [snoozey-showcase-video](https://github.com/lukedlsantos/snoozey-showcase-video), [snoozey-seo](https://github.com/lukedlsantos/snoozey-seo), [snoozey-docs](https://github.com/lukedlsantos/snoozey-docs)

**Instagram content**: [snoozey-reels](https://github.com/lukedlsantos/snoozey-reels), [snoozey-captions](https://github.com/lukedlsantos/snoozey-captions), [snoozey-stories](https://github.com/lukedlsantos/snoozey-stories), [snoozey-engage](https://github.com/lukedlsantos/snoozey-engage), [snoozey-repurpose](https://github.com/lukedlsantos/snoozey-repurpose), [snoozey-content-plan](https://github.com/lukedlsantos/snoozey-content-plan), [snoozey-profile-audit](https://github.com/lukedlsantos/snoozey-profile-audit), [snoozey-scout](https://github.com/lukedlsantos/snoozey-scout), [snoozey-proof](https://github.com/lukedlsantos/snoozey-proof), [snoozey-review](https://github.com/lukedlsantos/snoozey-review), [snoozey-de-slop](https://github.com/lukedlsantos/snoozey-de-slop)

**Sales and video**: [snoozey-gtm](https://github.com/lukedlsantos/snoozey-gtm), [snoozey-capcut-editor](https://github.com/lukedlsantos/snoozey-capcut-editor)

**Also**: [snoozey-reel-copy](https://github.com/lukedlsantos/snoozey-reel-copy), [reanimate-snoozey](https://github.com/lukedlsantos/reanimate-snoozey), [snoozey-humanizer](https://github.com/lukedlsantos/snoozey-humanizer)

## Credits and licence

Built on Jake Schincariol's MIT-licensed `instagram-agent-skill`. See `NOTICE.md`.

MIT. See `LICENSE`.
