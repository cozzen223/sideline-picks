#!/usr/bin/env python3
"""Renders 1000x1500 Pinterest pin images for every product into ./pins/<slug>.png
and writes ./pins/queue.json (title, description, link, board, image) for the poster.

Usage: python3 make_pins.py [slug ...]     (no slugs = all products missing a pin)
"gift-finder" renders the Gift Finder pin, which links to gift-finder.html.
"guides" renders every gift-guide listicle pin (or name one: guide-<guide slug>).
`python3 make_pins.py --thumbs` only rebuilds the small WebP copies the site shows.
Needs Playwright + Chrome (available in the Claude workspace, not needed on Netlify).
"""
import json, sys, html, tempfile
from pathlib import Path

ROOT = Path(__file__).parent
PINS = ROOT / "pins"
PINS.mkdir(exist_ok=True)
cfg = json.loads((ROOT / "config.json").read_text())
data = json.loads((ROOT / "products.json").read_text())
cats = {c["slug"]: c for c in data["categories"]}
e = html.escape
FONT_DIR = "/usr/share/fonts/truetype/google-fonts/ofl"
HEADER_SVG = (ROOT / "brand" / "out" / "sideline-picks-header.svg").read_text()

ICONS = {
    "home-fitness": '<rect x="40" y="150" width="40" height="100" rx="10"/><rect x="85" y="125" width="40" height="150" rx="10"/><rect x="125" y="185" width="150" height="30" rx="8"/><rect x="275" y="125" width="40" height="150" rx="10"/><rect x="320" y="150" width="40" height="100" rx="10"/>',
    "pickleball": '<rect x="70" y="40" width="190" height="230" rx="95" transform="rotate(-25 165 155)"/><rect x="200" y="250" width="44" height="120" rx="14" transform="rotate(-25 165 155)"/><circle cx="315" cy="95" r="55" fill="#ff6a2b"/><circle cx="300" cy="80" r="9" fill="#13233d"/><circle cx="330" cy="85" r="9" fill="#13233d"/><circle cx="312" cy="113" r="9" fill="#13233d"/>',
    "golf": '<rect x="150" y="40" width="14" height="300" rx="7"/><path d="M164 46 L300 92 L164 138 Z" fill="#ff6a2b"/><ellipse cx="160" cy="345" rx="140" ry="22" opacity=".35"/><circle cx="265" cy="305" r="34" fill="#ffffff"/>',
    "gear-and-gifts": '<rect x="70" y="150" width="260" height="190" rx="14"/><rect x="50" y="110" width="300" height="60" rx="12"/><rect x="183" y="110" width="34" height="230" fill="#ff6a2b"/><path d="M200 110 C150 40 90 70 130 110 Z M200 110 C250 40 310 70 270 110 Z" fill="#ff6a2b"/>',
    "winter-sports": '<g stroke="#c9f25c" stroke-width="22" stroke-linecap="round" fill="none"><line x1="200" y1="40" x2="200" y2="360"/><line x1="61" y1="120" x2="339" y2="280"/><line x1="61" y1="280" x2="339" y2="120"/><path d="M160 70 L200 105 L240 70 M160 330 L200 295 L240 330"/></g>',
}


def hook(p):
    return p.get("hook") or p["headline"].split(":")[0]


def page(p):
    c = cats[p["category"]]
    bullets = "".join(f"<li>{e(w)}</li>" for w in p["who"][:3])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file://{FONT_DIR}/anton/Anton-Regular.ttf)}}
@font-face{{font-family:DMSans;src:url("file://{FONT_DIR}/dmsans/DMSans[opsz,wght].ttf");font-weight:100 1000}}
*{{box-sizing:border-box}}body{{margin:0}}
.pin{{width:1000px;height:1500px;background:#13233d;color:#fff;font-family:DMSans,sans-serif;display:flex;flex-direction:column;padding:70px 72px 60px;position:relative;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#c9f25c;color:#13233d;font-family:Anton;font-size:30px;letter-spacing:.04em;padding:8px 18px;transform:skewX(-10deg)}}
h1{{font-family:Anton;font-weight:400;font-size:112px;line-height:1.0;margin:56px 0 0;text-transform:uppercase;transform:skewX(-8deg);transform-origin:left bottom;letter-spacing:.005em}}
.art{{flex:1;display:flex;align-items:center;justify-content:center;margin:20px 0}}
.disc{{width:470px;height:470px;border-radius:50%;background:#1f3a63;display:flex;align-items:center;justify-content:center}}
.disc svg{{width:330px;height:330px;fill:#c9f25c}}
ul{{list-style:none;padding:0;margin:0 0 34px;font-size:36px;line-height:1.35}}
li{{padding-left:44px;position:relative;margin:8px 0}}
li:before{{content:"";position:absolute;left:0;top:17px;width:24px;height:10px;background:#ff6a2b}}
.foot{{border-top:8px dashed #ff6a2b;padding-top:30px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.foot span{{color:#c9f25c}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">{e(c['name'].upper())}</div></div>
<h1>{e(hook(p))}</h1>
<div class="art"><div class="disc"><svg viewBox="0 0 400 400" aria-hidden="true">{ICONS[c['slug']]}</svg></div></div>
<ul>{bullets}</ul>
<div class="foot"><div>Who it's for &amp; what to look for</div><span>Tap to see &rarr;</span></div>
</div></body></html>"""


FINDER_PIN = {
    "slug": "gift-finder",
    "title": "Stuck on a Sports Gift? Find the Right One in 3 Taps",
    "description": ("Pickleball player, golfer, home-gym fan or a kid who never sits still? Answer 3 quick "
                    "questions and get gift ideas they'll actually use. #giftideas #sportsgifts #giftsforhim "
                    "#giftsforher #affiliate · As an Amazon Associate I earn from qualifying purchases."),
    "board": "Sports Gift Ideas",
    "season": "Gift season through December 24",
}


def finder_page():
    """Pin for the 3-tap Gift Finder (gift-finder.html), same look as the product pins."""
    chips = "".join(f'<div class="chip"><svg viewBox="0 0 400 400">{ICONS[k]}</svg></div>' for k in ICONS)
    taps = "".join(f"<li><b>{n}</b>{e(t)}</li>" for n, t in
                   [("1", "Who are you shopping for?"), ("2", "Stocking stuffer or big wow?"), ("3", "How into it are they?")])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file://{FONT_DIR}/anton/Anton-Regular.ttf)}}
@font-face{{font-family:DMSans;src:url("file://{FONT_DIR}/dmsans/DMSans[opsz,wght].ttf");font-weight:100 1000}}
*{{box-sizing:border-box}}body{{margin:0}}
.pin{{width:1000px;height:1500px;background:#13233d;color:#fff;font-family:DMSans,sans-serif;display:flex;flex-direction:column;padding:70px 72px 60px;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#c9f25c;color:#13233d;font-family:Anton;font-size:30px;letter-spacing:.04em;padding:8px 18px;transform:skewX(-10deg)}}
h1{{font-family:Anton;font-weight:400;font-size:150px;line-height:.98;margin:70px 0 0;text-transform:uppercase;transform:skewX(-8deg);transform-origin:left bottom}}
h1 span{{color:#c9f25c}}
.chips{{display:flex;justify-content:space-between;margin:90px 0 90px}}
.chip{{width:150px;height:150px;border-radius:50%;background:#1f3a63;display:flex;align-items:center;justify-content:center}}
.chip svg{{width:104px;height:104px;fill:#c9f25c}}
ol{{list-style:none;padding:0;margin:0;flex:1;font-size:52px;font-weight:700;display:flex;flex-direction:column;justify-content:center}}
li{{display:flex;align-items:center;gap:30px;margin:0 0 40px}}
li b{{font-family:Anton;font-weight:400;background:#ff6a2b;width:92px;height:92px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:52px;flex:none}}
.foot{{border-top:8px dashed #ff6a2b;padding-top:30px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.foot span{{color:#c9f25c}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">GIFT FINDER</div></div>
<h1>Stuck on a <span>sports gift?</span></h1>
<div class="chips">{chips}</div>
<ol>{taps}</ol>
<div class="foot"><div>Get matched in 3 taps</div><span>Tap to start &rarr;</span></div>
</div></body></html>"""


def guide_page(g):
    """Listicle pin for a gift guide: big title plus the numbered list of picks."""
    from build import guide_items, guide_title
    items = guide_items(g)
    shown = items[:6]
    rows = "".join(f'<li><b>{i}</b><span>{e(p["name"])}</span></li>' for i, p in enumerate(shown, 1))
    if len(items) > len(shown):
        rows += f'<li class="more"><b>+{len(items) - len(shown)}</b><span>more in the guide</span></li>'
    words = guide_title(g).split(" ", 1)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file://{FONT_DIR}/anton/Anton-Regular.ttf)}}
@font-face{{font-family:DMSans;src:url("file://{FONT_DIR}/dmsans/DMSans[opsz,wght].ttf");font-weight:100 1000}}
*{{box-sizing:border-box}}body{{margin:0}}
.pin{{width:1000px;height:1500px;background:#13233d;color:#fff;font-family:DMSans,sans-serif;display:flex;flex-direction:column;padding:70px 72px 60px;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#c9f25c;color:#13233d;font-family:Anton;font-size:30px;letter-spacing:.04em;padding:8px 18px;transform:skewX(-10deg)}}
.big{{display:flex;align-items:flex-end;gap:28px;margin-top:52px}}
.num{{font-family:Anton;font-size:300px;line-height:.8;color:#ff6a2b;transform:skewX(-8deg)}}
h1{{font-family:Anton;font-weight:400;font-size:84px;line-height:1.0;margin:0;text-transform:uppercase;transform:skewX(-8deg);transform-origin:left bottom}}
ol{{list-style:none;padding:0;margin:60px 0 0;flex:1;display:flex;flex-direction:column;justify-content:space-evenly}}
li{{display:flex;align-items:center;gap:26px;font-size:46px;font-weight:700;line-height:1.1}}
li b{{font-family:Anton;font-weight:400;background:#c9f25c;color:#13233d;width:78px;height:78px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:42px;flex:none}}
li.more b{{background:#ff6a2b;color:#fff;font-size:34px}}
li.more span{{color:#c9f25c}}
.foot{{border-top:8px dashed #ff6a2b;padding-top:30px;margin-top:30px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.foot span{{color:#c9f25c}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">GIFT GUIDE</div></div>
<div class="big"><div class="num">{e(words[0])}</div><h1>{e(words[1])}</h1></div>
<ol>{rows}</ol>
<div class="foot"><div>Save this list for later</div><span>Tap for the guide &rarr;</span></div>
</div></body></html>"""


def guide_pins():
    from build import GUIDES, guide_items
    return [g for g in GUIDES if len(guide_items(g)) >= 3]


def description(p):
    tags = " ".join("#" + t for t in p.get("tags", [])) if p.get("tags") else ""
    text = f"{p['summary'].split('. ')[0]}. {p['who'][0]}? Here's what to look for before you buy."
    disc = "#affiliate · As an Amazon Associate I earn from qualifying purchases."
    return " ".join(x for x in [text, tags, disc] if x)[:500]


def render(slugs):
    from playwright.sync_api import sync_playwright
    todo = [p for p in data["products"] if (p["slug"] in slugs if slugs else not (PINS / f"{p['slug']}.png").exists())]
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        jobs = [(p["slug"], page(p)) for p in todo]
        if ("gift-finder" in slugs) if slugs else not (PINS / "gift-finder.png").exists():
            jobs.insert(0, ("gift-finder", finder_page()))
        for g in guide_pins():
            name = f"guide-{g['slug']}"
            if (name in slugs or "guides" in slugs) if slugs else not (PINS / f"{name}.png").exists():
                jobs.append((name, guide_page(g)))
        for slug, src in jobs:
            f = Path(tmp) / f"{slug}.html"
            f.write_text(src)
            pg.goto(f"file://{f}")
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(PINS / f"{slug}.png"))
        b.close()
    make_thumbs()
    n = write_queue()
    print(f"rendered {len(jobs)} pins; queue has {n}")


def make_thumbs():
    """Small WebP copies of every pin for the website's board view (pins/thumbs/<slug>.webp)."""
    from PIL import Image
    out = PINS / "thumbs"
    out.mkdir(exist_ok=True)
    for png in PINS.glob("*.png"):
        dst = out / f"{png.stem}.webp"
        if dst.exists() and dst.stat().st_mtime >= png.stat().st_mtime:
            continue
        Image.open(png).convert("RGB").resize((500, 750), Image.LANCZOS).save(dst, "WEBP", quality=82, method=6)


def write_queue():
    base = cfg["site_url"].rstrip("/")
    queue = []
    if (PINS / "gift-finder.png").exists():
        queue.append({**FINDER_PIN,
                      "link": f"{base}/gift-finder.html?utm_source=pinterest&utm_medium=social",
                      "image_url": f"{base}/pins/gift-finder.png"})
    from build import guide_title, guide_items
    for g in guide_pins():
        name = f"guide-{g['slug']}"
        if not (PINS / f"{name}.png").exists():
            continue
        names = ", ".join(p["name"] for p in guide_items(g)[:4])
        queue.append({
            "slug": name,
            "title": guide_title(g)[:100],
            "description": (f"{g['intro']} Inside: {names} and more. #giftideas #sportsgifts #giftguide "
                            "#affiliate · As an Amazon Associate I earn from qualifying purchases.")[:500],
            "link": f"{base}/guides/{g['slug']}.html?utm_source=pinterest&utm_medium=social",
            "board": g.get("board", "Sports Gift Ideas"),
            "image_url": f"{base}/pins/{name}.png",
            "season": "Gift season through December 24",
        })
    for p in data["products"]:
        if not (PINS / f"{p['slug']}.png").exists():
            continue
        queue.append({
            "slug": p["slug"],
            "title": p["headline"][:100],
            "description": description(p),
            "link": f"{base}/picks/{p['slug']}.html?utm_source=pinterest&utm_medium=social",
            "board": p["board"],
            "image_url": f"{base}/pins/{p['slug']}.png",
            "season": p["season"],
        })
    (PINS / "queue.json").write_text(json.dumps(queue, indent=2, ensure_ascii=False))
    return len(queue)


if __name__ == "__main__":
    if sys.argv[1:] == ["--thumbs"]:
        make_thumbs()
    else:
        render(sys.argv[1:])
