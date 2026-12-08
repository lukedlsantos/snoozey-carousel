#!/usr/bin/env python3
"""
render.py - turn approved carousel copy into the 1080x1350 PNGs you post,
in the active brand's look, using the Chrome already on this machine.

Nothing is uploaded and nothing is posted. It writes files to the brand's
outputs folder (brand.json "outputs"), one dated folder per carousel:

    slide-01.png ... slide-NN.png   1080x1350, ready to post
    preview.html                    the whole deck in a row, plus the cover
                                    as the profile grid crops it
    slides.json                     the copy it was built from
    alt.txt                         the cover's alt text, if given

Input is a JSON file:

    {
      "name": "leads go cold",
      "alt": "alt text for the cover",
      "slides": [
        {"type": "cover",  "head": "Your leads wait *nine hours*.", "sub": "..."},
        {"type": "point",  "head": "...", "body": "..."},
        {"type": "metric", "head": "...", "metric": "8 → 30", "label": "..."},
        {"type": "list",   "head": "...", "items": ["...", "..."]},
        {"type": "quote",  "quote": "...", "by": "Name, role"},
        {"type": "cta",    "head": "...", "sub": "..."}
      ]
    }

*word* sets a word in the accent colour. A line break in a string is kept.
Headlines shrink to fit, so a long one never spills; it just gets smaller,
which is the cue to cut words.

Usage
  python3 render.py slides.json
  python3 render.py slides.json --brand acme --out ~/somewhere
  python3 render.py slides.json --html-only      # write the HTML, skip Chrome
  python3 render.py slides.json --reveal         # open the folder when done (macOS)
  python3 render.py card.json --single           # one slide is fine (a single image)
"""

import argparse
import base64
import datetime
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "snoozey-brand-setup"))
import brand as brands  # noqa: E402

W, H = 1080, 1350
TYPES = ("cover", "point", "metric", "list", "quote", "cta")
CHROMES = [
    os.environ.get("CHROME_PATH", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

BASE_CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1350px; overflow: hidden; }
body {
  position: relative; font-family: var(--font); background: var(--bg); color: var(--text);
  -webkit-font-smoothing: antialiased; text-rendering: geometricPrecision;
}
.scene { position: absolute; inset: 0; overflow: hidden; }
.cover, .cta {
  --bg: var(--cover-bg); --text: var(--cover-text); --muted: var(--cover-muted); --accent: var(--cover-accent);
  background: var(--bg); color: var(--text);
}
em { font-style: normal; color: var(--accent); }
.wordmark { position: absolute; left: 120px; top: 100px; font-size: 40px; font-weight: 600; letter-spacing: -0.055em; }
.frame {
  position: absolute; left: 120px; right: 120px; top: 250px; bottom: 230px;
  display: flex; flex-direction: column; justify-content: center; gap: 40px;
}
.cover .frame, .cta .frame { justify-content: flex-start; padding-top: 40px; }
.head { font-weight: 500; letter-spacing: -0.05em; line-height: 0.98; text-wrap: balance; }
.cover .head, .cta .head { font-size: 148px; line-height: 0.93; letter-spacing: -0.055em; }
.point .head, .list .head, .metric .head { font-size: 92px; }
.sub, .body, .label, .by { font-size: 42px; line-height: 1.28; letter-spacing: -0.015em; color: var(--muted); text-wrap: pretty; }
.cover .sub, .cta .sub { max-width: 640px; }
.metric .figure { font-size: 230px; font-weight: 500; letter-spacing: -0.06em; line-height: 0.9; color: var(--accent); white-space: nowrap; }
.list ul { list-style: none; display: flex; flex-direction: column; gap: 26px; }
.list li { font-size: 46px; line-height: 1.2; letter-spacing: -0.02em; padding-left: 44px; position: relative; }
.list li::before { content: ""; position: absolute; left: 0; top: 0.5em; width: 22px; height: 4px; border-radius: 2px; background: var(--accent); }
.quote .q { font-size: 64px; line-height: 1.12; letter-spacing: -0.035em; font-weight: 500; text-wrap: pretty; }
.foot {
  position: absolute; left: 120px; right: 120px; bottom: 96px;
  display: flex; justify-content: space-between; align-items: center;
  font-size: 28px; letter-spacing: -0.01em; color: var(--muted);
}
.progress { display: flex; gap: 8px; }
.progress i { display: block; width: 26px; height: 4px; border-radius: 2px; background: currentColor; opacity: 0.35; }
.progress i.on { opacity: 1; background: var(--accent); }
"""

# Shrinks every .fit element (largest first) until its frame stops overflowing.
FIT_JS = """
document.fonts.ready.then(() => {
  for (const frame of document.querySelectorAll('.frame')) {
    const fits = [...frame.querySelectorAll('.fit')];
    let guard = 200;
    while (frame.scrollHeight > frame.clientHeight + 1 && guard--) {
      const big = fits.reduce((a, b) => parseFloat(getComputedStyle(a).fontSize) >= parseFloat(getComputedStyle(b).fontSize) ? a : b);
      const size = parseFloat(getComputedStyle(big).fontSize);
      if (size <= 32) break;
      big.style.fontSize = (size - 4) + 'px';
    }
    if (frame.scrollHeight > frame.clientHeight + 1) document.body.dataset.overflow = '1';
  }
  document.body.dataset.ready = '1';
});
"""


def curly(s):
    """Typographic quotes for the image. The copy stays straight; the slide is a picture."""
    s = re.sub(r"(^|[\s(\[])'", "\\1\u2018", s)
    s = s.replace("'", "\u2019")
    s = re.sub(r'(^|[\s(\[])"', "\\1\u201c", s)
    return s.replace('"', "\u201d")


def text(s):
    """Escape, then *word* to the accent colour and newlines to breaks."""
    s = html.escape(curly(str(s or "")), quote=False)
    s = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", s)
    return s.replace("\n", "<br>")


def font_faces(look, bdir):
    out = []
    for f in look.get("fonts", []):
        path = os.path.join(bdir, f["file"])
        with open(path, "rb") as fh:
            data = base64.b64encode(fh.read()).decode()
        rng = f"unicode-range: {f['range']};" if f.get("range") else ""
        out.append(
            f"@font-face {{ font-family: '{f['family']}'; font-weight: {f.get('weight', 400)}; "
            f"font-display: block; src: url(data:font/woff2;base64,{data}) format('woff2'); {rng} }}"
        )
    return "\n".join(out)


def css_vars(look):
    c = look.get("colors", {})
    pairs = {
        "font": look.get("font", "system-ui, sans-serif"),
        "bg": c.get("bg", "#111"),
        "text": c.get("text", "#fff"),
        "muted": c.get("muted", "rgba(255,255,255,.6)"),
        "accent": c.get("accent", "#ffcc4d"),
        "cover-bg": c.get("cover_bg", c.get("bg", "#111")),
        "cover-text": c.get("cover_text", c.get("text", "#fff")),
        "cover-muted": c.get("cover_muted", c.get("muted", "rgba(255,255,255,.6)")),
        "cover-accent": c.get("cover_accent", c.get("accent", "#ffcc4d")),
    }
    return ":root { " + " ".join(f"--{k}: {v};" for k, v in pairs.items()) + " }"


def read_brand_file(bdir, name):
    if not name:
        return ""
    with open(os.path.join(bdir, name), encoding="utf-8") as fh:
        return fh.read()


def body_for(slide):
    t = slide.get("type", "point")
    if t in ("cover", "cta"):
        sub = f'<p class="sub fit">{text(slide["sub"])}</p>' if slide.get("sub") else ""
        return f'<h1 class="head fit">{text(slide.get("head"))}</h1>{sub}'
    if t == "point":
        body = f'<p class="body fit">{text(slide["body"])}</p>' if slide.get("body") else ""
        return f'<h2 class="head fit">{text(slide.get("head"))}</h2>{body}'
    if t == "metric":
        head = f'<h2 class="head fit">{text(slide["head"])}</h2>' if slide.get("head") else ""
        label = f'<p class="label fit">{text(slide["label"])}</p>' if slide.get("label") else ""
        return f'{head}<div><div class="figure fit">{text(slide.get("metric"))}</div>{label}</div>'
    if t == "list":
        items = "".join(f'<li class="fit">{text(i)}</li>' for i in slide.get("items", []))
        return f'<h2 class="head fit">{text(slide.get("head"))}</h2><ul>{items}</ul>'
    if t == "quote":
        by = f'<p class="by">{text(slide["by"])}</p>' if slide.get("by") else ""
        return f'<p class="q fit">“{text(slide.get("quote"))}”</p>{by}'
    raise SystemExit(f"Unknown slide type '{t}'. Use one of: {', '.join(TYPES)}")


def slide_html(slide, i, n, meta, look, faces, theme_css, ornament):
    t = slide.get("type", "point")
    bars = "".join(f'<i class="{"on" if k == i else ""}"></i>' for k in range(n))
    deco = ornament if t in ("cover", "cta") else ""
    wordmark = look.get("wordmark") or html.escape(meta.get("name", ""))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<style>
{faces}
{css_vars(look)}
{BASE_CSS}
{theme_css}
</style></head>
<body class="{t}" data-index="{i + 1}" data-count="{n}">
<div class="scene"></div>
{deco}
<div class="wordmark">{wordmark}</div>
<div class="frame">{body_for(slide)}</div>
<div class="foot"><span class="handle">{html.escape(meta.get("handle", ""))}</span><span class="progress">{bars}</span></div>
<script>{FIT_JS}</script>
</body></html>"""


def find_chrome():
    for path in CHROMES:
        if path and os.path.exists(path):
            return path
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    return None


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


def shoot(chrome, src, png, profile):
    subprocess.run(
        [
            chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", "--force-device-scale-factor=1", f"--user-data-dir={profile}",
            f"--window-size={W},{H}", "--virtual-time-budget=4000", f"--screenshot={png}",
            "file://" + src,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90,
    )


def preview_html(pngs, title):
    tiles = "".join(f'<img src="{os.path.basename(p)}" alt="">' for p in pngs)
    cover = os.path.basename(pngs[0]) if pngs else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>
body {{ margin: 0; padding: 32px; background: #15131f; color: #cfcbe0; font: 15px/1.4 system-ui, sans-serif; }}
h1 {{ font-size: 18px; font-weight: 600; margin: 0 0 20px; color: #fff; }}
.row {{ display: flex; gap: 16px; overflow-x: auto; padding-bottom: 16px; }}
.row img {{ height: 520px; border-radius: 6px; }}
.grid {{ margin-top: 28px; display: flex; gap: 24px; align-items: flex-start; }}
.crop {{ width: 180px; aspect-ratio: 3 / 4; overflow: hidden; border-radius: 2px; }}
.crop img {{ width: 100%; height: 100%; object-fit: cover; }}
</style></head><body>
<h1>{html.escape(title)}</h1>
<div class="row">{tiles}</div>
<div class="grid"><div class="crop"><img src="{cover}" alt=""></div>
<p>The cover as the profile grid shows it: cropped to 3:4, at thumbnail size.<br>
If the headline is not readable here, it is too long or too small.</p></div>
</body></html>"""


def main():
    ap = argparse.ArgumentParser(description="render a carousel to 1080x1350 PNGs")
    ap.add_argument("slides", help="slides JSON file")
    ap.add_argument("--brand", help="brand slug, default the active one")
    ap.add_argument("--out", help="output folder, default <brand outputs>/<date> <name>")
    ap.add_argument("--html-only", action="store_true", help="write the HTML and stop")
    ap.add_argument("--reveal", action="store_true", help="show the folder in Finder when done")
    ap.add_argument("--single", action="store_true", help="allow one slide (a single image post or card)")
    args = ap.parse_args()

    with open(args.slides, encoding="utf-8") as fh:
        deck = json.load(fh)
    slides = deck.get("slides", [])
    if not (1 if args.single else 2) <= len(slides) <= 20:
        raise SystemExit(f"{len(slides)} slides. Instagram takes 2 to 20; 6 to 10 is the useful range.")

    bdir = brands.brand_dir(args.brand)
    meta = brands.load_json(os.path.join(bdir, "brand.json"))
    look = meta.get("look", {})
    faces = font_faces(look, bdir)
    theme_css = read_brand_file(bdir, look.get("theme_css"))
    ornament = read_brand_file(bdir, look.get("ornament"))

    name = deck.get("name") or os.path.splitext(os.path.basename(args.slides))[0]
    safe = re.sub(r"[^\w\- ]+", "", name).strip() or "carousel"
    root = os.path.expanduser(meta.get("outputs") or "~/Documents/snoozey-social")
    out = os.path.expanduser(args.out) if args.out else os.path.join(root, f"{datetime.date.today()} {safe}")
    os.makedirs(out, exist_ok=True)

    sources = []
    for i, slide in enumerate(slides):
        src = os.path.join(out, f"slide-{i + 1:02d}.html")
        with open(src, "w", encoding="utf-8") as fh:
            fh.write(slide_html(slide, i, len(slides), meta, look, faces, theme_css, ornament))
        sources.append(src)
    with open(os.path.join(out, "slides.json"), "w", encoding="utf-8") as fh:
        json.dump(deck, fh, ensure_ascii=False, indent=2)
    if deck.get("alt"):
        with open(os.path.join(out, "alt.txt"), "w", encoding="utf-8") as fh:
            fh.write(deck["alt"].strip() + "\n")

    if args.html_only:
        print(out)
        return

    chrome = find_chrome()
    if not chrome:
        raise SystemExit("No Chrome, Chromium or Edge found. Set CHROME_PATH, or use --html-only.")
    pngs = []
    with tempfile.TemporaryDirectory() as profile:
        for src in sources:
            png = src[:-5] + ".png"
            shoot(chrome, src, png, profile)
            size = png_size(png)
            flag = "" if size == (W, H) else f"   ! {size[0]}x{size[1]}, expected {W}x{H}"
            print(f"  {os.path.basename(png)}{flag}")
            pngs.append(png)
    for src in sources:
        os.remove(src)
    with open(os.path.join(out, "preview.html"), "w", encoding="utf-8") as fh:
        fh.write(preview_html(pngs, name))

    print(f"\n{len(pngs)} slides  ->  {out}")
    if args.reveal and sys.platform == "darwin":
        subprocess.run(["open", out], check=False)


if __name__ == "__main__":
    main()
