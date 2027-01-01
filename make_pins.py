#!/usr/bin/env python3
"""Renders 1000x1500 Pinterest pin images for every product into ./pins/<slug>.png
and writes ./pins/queue.json (title, description, link, board, image) for the poster.

Every product gets three designs (variants) so Pinterest keeps seeing fresh pins for the same page:
  classic  pins/<slug>.png         navy, hook headline + who it's for
  ask      pins/<slug>--ask.png    cream, "Shopping for a golfer?" + the product
  check    pins/<slug>--check.png  orange, "Before you buy" + 3 things to check
  scene    pins/<slug>--scene.png  full-bleed AI lifestyle photo (only once make_scenes.py made pins/scenes/<slug>.jpg)
queue.json is the posting calendar (scheduled_at per pin, see SCHEDULE). It stays in the repo and is not published with the site.

Usage: python3 make_pins.py [slug ...]     (no slugs = all products missing a pin)
"gift-finder" renders the Gift Finder pin, which links to gift-finder.html.
"guides" renders every gift-guide listicle pin (or name one: guide-<guide slug>).
`python3 make_pins.py --thumbs` only rebuilds the small WebP copies the site shows.
`python3 make_pins.py --queue` only re-plans pins/queue.json (pins already in Buffer keep their slot).
Needs Playwright + Chrome (available in the Claude workspace, not needed on Netlify).
"""
import json, sys, html, tempfile, datetime
from pathlib import Path

ROOT = Path(__file__).parent
PINS = ROOT / "pins"
PINS.mkdir(exist_ok=True)
cfg = json.loads((ROOT / "config.json").read_text())
data = json.loads((ROOT / "products.json").read_text())
cats = {c["slug"]: c for c in data["categories"]}
e = html.escape
# Fonts ship with the repo (brand/fonts, OFL licence) so pins render the same on any machine.
FONT_DIR = str((ROOT / "brand" / "fonts").resolve())
HEADER_SVG = (ROOT / "brand" / "out" / "sideline-picks-header.svg").read_text()
from pin_art import ART  # one illustration per product

# Subtle sport-specific backgrounds so pins from different sports don't look alike in a feed.
PATTERN = {
    "pickleball": "linear-gradient(90deg,transparent 49.6%,rgba(255,255,255,.07) 49.6% 50.4%,transparent 50.4%),"
                  "linear-gradient(0deg,transparent 64%,rgba(255,255,255,.07) 64% 64.6%,transparent 64.6%),"
                  "linear-gradient(0deg,transparent 30%,rgba(255,255,255,.07) 30% 30.6%,transparent 30.6%)",
    "golf": "repeating-linear-gradient(135deg,rgba(201,242,92,.05) 0 90px,transparent 90px 180px)",
    "home-fitness": "radial-gradient(rgba(255,255,255,.09) 3px,transparent 3.5px) 0 0/48px 48px",
    "winter-sports": "radial-gradient(rgba(255,255,255,.14) 3px,transparent 4px) 0 0/90px 110px,"
                     "radial-gradient(rgba(255,255,255,.09) 2px,transparent 3px) 45px 55px/90px 110px",
    "gear-and-gifts": "repeating-linear-gradient(45deg,rgba(255,106,43,.06) 0 22px,transparent 22px 64px)",
    "running": "repeating-linear-gradient(90deg,rgba(255,255,255,.06) 0 6px,transparent 6px 120px)",
    "team-sports": "repeating-linear-gradient(0deg,rgba(255,255,255,.06) 0 4px,transparent 4px 150px)",
    "outdoors": "repeating-linear-gradient(160deg,rgba(201,242,92,.05) 0 40px,transparent 40px 110px)",
}


def art_svg(p):
    """The product's own illustration, or its sport icon if it doesn't have one yet."""
    return ART.get(p["slug"]) or ICONS[p["category"]]

ICONS = {
    "home-fitness": '<rect x="40" y="150" width="40" height="100" rx="10"/><rect x="85" y="125" width="40" height="150" rx="10"/><rect x="125" y="185" width="150" height="30" rx="8"/><rect x="275" y="125" width="40" height="150" rx="10"/><rect x="320" y="150" width="40" height="100" rx="10"/>',
    "pickleball": '<rect x="70" y="40" width="190" height="230" rx="95" transform="rotate(-25 165 155)"/><rect x="200" y="250" width="44" height="120" rx="14" transform="rotate(-25 165 155)"/><circle cx="315" cy="95" r="55" fill="#ff6a2b"/><circle cx="300" cy="80" r="9" fill="#13233d"/><circle cx="330" cy="85" r="9" fill="#13233d"/><circle cx="312" cy="113" r="9" fill="#13233d"/>',
    "golf": '<rect x="150" y="40" width="14" height="300" rx="7"/><path d="M164 46 L300 92 L164 138 Z" fill="#ff6a2b"/><ellipse cx="160" cy="345" rx="140" ry="22" opacity=".35"/><circle cx="265" cy="305" r="34" fill="#ffffff"/>',
    "gear-and-gifts": '<rect x="70" y="150" width="260" height="190" rx="14"/><rect x="50" y="110" width="300" height="60" rx="12"/><rect x="183" y="110" width="34" height="230" fill="#ff6a2b"/><path d="M200 110 C150 40 90 70 130 110 Z M200 110 C250 40 310 70 270 110 Z" fill="#ff6a2b"/>',
    "winter-sports": '<g stroke="#c9f25c" stroke-width="22" stroke-linecap="round" fill="none"><line x1="200" y1="40" x2="200" y2="360"/><line x1="61" y1="120" x2="339" y2="280"/><line x1="61" y1="280" x2="339" y2="120"/><path d="M160 70 L200 105 L240 70 M160 330 L200 295 L240 330"/></g>',
    "running": '<path d="M60 250 C60 200 110 190 150 170 L220 120 C240 110 255 125 250 150 L245 200 C300 205 340 225 345 260 L345 290 L60 290 Z"/><rect x="60" y="295" width="285" height="30" rx="12" fill="#ff6a2b"/><g stroke="#13233d" stroke-width="10" stroke-linecap="round"><line x1="170" y1="190" x2="200" y2="215"/><line x1="195" y1="170" x2="225" y2="195"/></g>',
    "team-sports": '<circle cx="200" cy="200" r="150"/><g stroke="#13233d" stroke-width="12" fill="none"><line x1="50" y1="200" x2="350" y2="200"/><line x1="200" y1="50" x2="200" y2="350"/><path d="M95 95 C150 150 150 250 95 305"/><path d="M305 95 C250 150 250 250 305 305"/></g><circle cx="320" cy="320" r="40" fill="#ff6a2b"/>',
    "outdoors": '<path d="M30 340 L150 120 L210 220 L260 150 L370 340 Z"/><path d="M150 120 L120 175 L150 160 L180 175 Z" fill="#ffffff"/><circle cx="310" cy="90" r="38" fill="#ff6a2b"/>',
}


def photo_url(slug):
    """file:// URL of the product's AI lifestyle photo, or None."""
    f = scene_file({"slug": slug})
    return f"file://{f.resolve()}" if f else None


def art_disc(p):
    """Inside of a round disc: the lifestyle photo when there is one, else the illustration."""
    u = photo_url(p["slug"])
    if u:
        return f'<div class="photo" style="background-image:url(\'{u}\')"></div>'
    return f'<svg viewBox="0 0 400 400" aria-hidden="true">{art_svg(p)}</svg>'


PHOTO_CSS = ".photo{width:100%;height:100%;border-radius:50%;background:center/cover no-repeat}"


def hook(p):
    return p.get("hook") or p["headline"].split(":")[0]


def page(p):
    c = cats[p["category"]]
    bullets = "".join(f"<li>{e(w)}</li>" for w in p["who"][:3])
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Anton;src:url(file://{FONT_DIR}/anton/Anton-Regular.ttf)}}
@font-face{{font-family:DMSans;src:url("file://{FONT_DIR}/dmsans/DMSans[opsz,wght].ttf");font-weight:100 1000}}
*{{box-sizing:border-box}}body{{margin:0}}
.pin{{width:1000px;height:1500px;background:{PATTERN.get(c['slug'], 'none')},#13233d;color:#fff;font-family:DMSans,sans-serif;display:flex;flex-direction:column;padding:70px 72px 60px;position:relative;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#c9f25c;color:#13233d;font-family:Anton;font-size:30px;letter-spacing:.04em;padding:8px 18px;transform:skewX(-10deg)}}
h1{{font-family:Anton;font-weight:400;font-size:104px;line-height:1.0;margin:48px 0 0;text-transform:uppercase;transform:skewX(-8deg);transform-origin:left bottom;letter-spacing:.005em}}
.art{{flex:1;display:flex;align-items:center;justify-content:center;margin:20px 0}}
.disc{{width:540px;height:540px;border-radius:50%;background:#1f3a63;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 18px rgba(201,242,92,.08)}}
.disc svg{{width:430px;height:430px;fill:#c9f25c}}
.disc:has(.photo){{border:14px solid #c9f25c;box-shadow:0 0 0 18px rgba(201,242,92,.12),24px 24px 0 18px #ff6a2b}}
{PHOTO_CSS}
ul{{list-style:none;padding:0;margin:0 0 34px;font-size:36px;line-height:1.35}}
li{{padding-left:44px;position:relative;margin:8px 0}}
li:before{{content:"";position:absolute;left:0;top:17px;width:24px;height:10px;background:#ff6a2b}}
.foot{{border-top:8px dashed #ff6a2b;padding-top:30px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.foot span{{color:#c9f25c}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">{e(c['name'].upper())}</div></div>
<h1 style="font-size:{104 if len(hook(p)) <= 34 else 84}px">{e(hook(p))}</h1>
<div class="art"><div class="disc">{art_disc(p)}</div></div>
<ul>{bullets}</ul>
<div class="foot"><div>Who it's for &amp; what to look for</div><span>Tap to see &rarr;</span></div>
</div></body></html>"""


FINDER_PIN = {
    "slug": "gift-finder",
    "title": "Stuck on a Sports Gift? Find the Right One in 3 Taps",
    "description": ("Pickleball player, golfer, runner, skier, home-gym fan or a kid who never sits still? Answer 3 quick "
                    "questions and get sports gift ideas they'll actually use, from stocking stuffers to big wow gifts. "
                    "Save it for your gift list. #affiliate · As an Amazon Associate I earn from qualifying purchases."),
    "alt_text": "Sideline Picks Gift Finder pin: answer 3 quick questions to find a sports gift for a pickleball "
                "player, golfer, runner, skier, home-gym fan or active kid.",
    "board": "Gifts for Active People",
    "season": "Gift season through December 24",
}


def finder_page():
    """Pin for the 3-tap Gift Finder (gift-finder.html), same look as the product pins."""
    def chip(k):
        u = next((photo_url(p["slug"]) for p in data["products"] if p["category"] == k and photo_url(p["slug"])), None)
        inner = f'<div class="photo" style="background-image:url(\'{u}\')"></div>' if u else f'<svg viewBox="0 0 400 400">{ICONS[k]}</svg>'
        return f'<div class="chip">{inner}</div>'
    chips = "".join(chip(k) for k in ICONS)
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
.chip{{width:100px;height:100px;flex:none;border-radius:50%;background:#1f3a63;display:flex;align-items:center;justify-content:center}}
.chip svg{{width:70px;height:70px;fill:#c9f25c}}
.chip:has(.photo){{border:6px solid #c9f25c}}
{PHOTO_CSS}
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
    photos = [u for u in (photo_url(p["slug"]) for p in items) if u][:4]
    strip = ('<div class="strip">' + "".join(f'<div class="ph" style="background-image:url(\'{u}\')"></div>' for u in photos)
             + "</div>") if len(photos) >= 3 else ""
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
.strip{{display:flex;gap:18px;margin-top:44px}}
.ph{{flex:1;height:230px;border-radius:22px;background:center/cover no-repeat;border:5px solid #c9f25c}}
.strip+ol{{margin-top:30px}}
.strip+ol li{{font-size:40px}}
.foot{{border-top:8px dashed #ff6a2b;padding-top:30px;margin-top:30px;display:flex;justify-content:space-between;align-items:center;font-size:34px;font-weight:700}}
.foot span{{color:#c9f25c}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">GIFT GUIDE</div></div>
<div class="big"><div class="num">{e(words[0])}</div><h1 style="font-size:{84 if len(words[1]) <= 44 else 62}px">{e(words[1])}</h1></div>
{strip}
<ol>{rows}</ol>
<div class="foot"><div>Save this list for later</div><span>Tap for the guide &rarr;</span></div>
</div></body></html>"""


def guide_pins():
    from build import GUIDES, guide_items
    return [g for g in GUIDES if len(guide_items(g)) >= 3]


RECIPIENT = {"pickleball": "Pickleball Player", "golf": "Golfer", "gym": "Home-Gym Fan",
             "winter": "Skier", "kids": "Active Kid", "everyday": "Gym Regular", "running": "Runner",
             "team": "Team-Sport Athlete", "outdoor": "Hiker"}
BASE_CSS = """@font-face{{font-family:Anton;src:url(file://{fd}/anton/Anton-Regular.ttf)}}
@font-face{{font-family:DMSans;src:url("file://{fd}/dmsans/DMSans[opsz,wght].ttf");font-weight:100 1000}}
*{{box-sizing:border-box}}body{{margin:0}}
.pin{{width:1000px;height:1500px;font-family:DMSans,sans-serif;display:flex;flex-direction:column;overflow:hidden;position:relative}}
.tag{{font-family:Anton;font-size:30px;letter-spacing:.04em;padding:8px 18px;transform:skewX(-10deg)}}
.anton{{font-family:Anton;font-weight:400;text-transform:uppercase;transform:skewX(-8deg);transform-origin:left bottom}}
""".format(fd=FONT_DIR)


def recipient(p):
    f = (p.get("finder") or {}).get("for") or []
    return RECIPIENT.get(f[0] if f else "", "Sports Fan")


def ask_page(p):
    """Cream 'Shopping for a ___?' variant."""
    c = cats[p["category"]]
    who = recipient(p)
    article = "an" if who[0] in "AEIOU" else "a"
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
.pin{{background:#fff6ea;color:#13233d}}
.band{{background:#13233d;padding:44px 72px;display:flex;justify-content:space-between;align-items:center}}
.band svg{{height:56px;width:auto}}
.tag{{background:#ff6a2b;color:#fff}}
.body{{flex:1;display:flex;flex-direction:column;padding:60px 72px 56px}}
.q{{font-size:58px;font-weight:800;color:#ff6a2b;margin:0 0 6px}}
h1{{font-size:150px;line-height:.95;margin:0}}
.art{{flex:1;display:flex;align-items:center;justify-content:center;gap:40px}}
.disc{{width:470px;height:470px;border-radius:50%;background:{PATTERN.get(c['slug'], 'none')},#13233d;display:flex;align-items:center;justify-content:center;box-shadow:24px 24px 0 #c9f25c}}
.disc svg{{width:380px;height:380px;fill:#c9f25c}}
.disc:has(.photo){{width:560px;height:560px;border:12px solid #13233d}}
{PHOTO_CSS}
.pick{{background:#13233d;color:#fff;border-radius:28px;padding:30px 36px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.pick small{{display:block;font-size:26px;color:#c9f25c;font-weight:700;letter-spacing:.08em;text-transform:uppercase}}
.pick b{{font-size:50px;line-height:1.1}}
.pick span{{font-family:Anton;font-size:44px;color:#c9f25c;white-space:nowrap}}
</style></head><body><div class="pin">
<div class="band">{HEADER_SVG}<div class="tag">GIFT IDEA</div></div>
<div class="body">
<div class="q">Shopping for {article}</div>
<h1 class="anton">{e(who)}?</h1>
<div class="art"><div class="disc">{art_disc(p)}</div></div>
<div class="pick"><div><small>They'll actually use this</small><b>{e(p['name'])}</b></div><span>SEE WHY &rarr;</span></div>
</div></div></body></html>"""


def check_page(p):
    """Orange 'Before you buy' checklist variant."""
    checks = "".join(f"<li><b>{i}</b><span>{e(x)}</span></li>" for i, x in enumerate(p["look_for"][:3], 1))
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
.pin{{background:#ff6a2b;color:#fff;padding:70px 72px 60px}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#13233d;color:#c9f25c}}
.pre{{font-family:Anton;font-size:64px;color:#13233d;margin:60px 0 0;transform:skewX(-8deg)}}
h1{{font-size:118px;line-height:.98;margin:6px 0 0}}
ol{{list-style:none;padding:0;margin:40px 0 0;flex:1;display:flex;flex-direction:column;justify-content:center;gap:30px}}
li{{background:#fff;color:#13233d;border-radius:26px;padding:34px 34px;display:flex;gap:26px;align-items:center;font-size:44px;font-weight:700;line-height:1.2}}
li b{{font-family:Anton;font-weight:400;background:#13233d;color:#c9f25c;width:78px;height:78px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:42px;flex:none}}
.foot{{border-top:8px dashed #13233d;padding-top:30px;margin-top:34px;display:flex;justify-content:space-between;font-size:34px;font-weight:700}}
.foot span{{color:#13233d}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">BUYER'S CHECKLIST</div></div>
<div class="pre">BEFORE YOU BUY</div>
<h1 class="anton">{e(p['name'])}</h1>
<ol>{checks}</ol>
<div class="foot"><div>Save this before you shop</div><span>Full guide &rarr;</span></div>
</div></body></html>"""


def scene_file(p):
    """The AI lifestyle photo for this product (made by make_scenes.py), if there is one."""
    return next((x for x in (PINS / "scenes" / f"{p['slug']}{ext}" for ext in (".jpg", ".png")) if x.exists()), None)


def scene_page(p):
    """Photo variant: full-bleed lifestyle scene with the hook over it. Only for products with a scene."""
    img = scene_file(p)
    if not img:
        return None
    c = cats[p["category"]]
    size = 112 if len(hook(p)) <= 34 else 90
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{BASE_CSS}
.pin{{background:#13233d url("file://{img.resolve()}") center/cover no-repeat;color:#fff;padding:70px 72px 60px}}
.pin:before{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(19,35,61,.88) 0,rgba(19,35,61,.35) 30%,rgba(19,35,61,0) 50%,rgba(19,35,61,.25) 70%,rgba(19,35,61,.92) 100%)}}
.pin>*{{position:relative}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.top svg{{height:60px;width:auto}}
.tag{{background:#c9f25c;color:#13233d}}
h1{{font-size:{size}px;line-height:1.0;margin:44px 0 0;text-shadow:0 4px 24px rgba(0,0,0,.35)}}
.sp{{flex:1}}
.card{{background:#fff;color:#13233d;border-radius:28px;padding:30px 36px;display:flex;justify-content:space-between;align-items:center;gap:24px;box-shadow:16px 16px 0 #ff6a2b}}
.card small{{display:block;font-size:26px;color:#ff6a2b;font-weight:800;letter-spacing:.08em;text-transform:uppercase}}
.card b{{font-size:48px;line-height:1.1}}
.card span{{font-family:Anton;font-size:42px;color:#13233d;white-space:nowrap}}
</style></head><body><div class="pin">
<div class="top">{HEADER_SVG}<div class="tag">{e(c['name'].upper())}</div></div>
<h1 class="anton">{e(hook(p))}</h1>
<div class="sp"></div>
<div class="card"><div><small>{e(p['who'][0])}</small><b>{e(p['name'])}</b></div><span>SEE WHY &rarr;</span></div>
</div></body></html>"""


VARIANTS = {"classic": page, "scene": scene_page, "ask": ask_page, "check": check_page}


def variant_file(slug, variant):
    return f"{slug}.png" if variant == "classic" else f"{slug}--{variant}.png"


def description(p):
    return variant_copy(p, "classic")[1]


def render(slugs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        chrome = next((c for c in ("/usr/bin/google-chrome", "/opt/pw-browsers/chromium") if Path(c).exists()), None)
        b = pw.chromium.launch(executable_path=chrome) if chrome else pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        jobs = []
        for p in data["products"]:
            for v, fn in VARIANTS.items():
                name = variant_file(p["slug"], v)[:-4]
                if (p["slug"] in slugs or name in slugs) if slugs else not (PINS / f"{name}.png").exists():
                    src = fn(p)
                    if src:  # the scene design only exists once make_scenes.py made a photo
                        jobs.append((name, src))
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
        if "--" in png.stem and not png.stem.endswith("--scene"):  # ask/check designs are Pinterest-only
            continue
        dst = out / f"{png.stem}.webp"
        if dst.exists() and dst.stat().st_mtime >= png.stat().st_mtime:
            continue
        Image.open(png).convert("RGB").resize((500, 750), Image.LANCZOS).save(dst, "WEBP", quality=82, method=6)
    for jpg in (PINS / "scenes").glob("*.jpg"):  # the bare photos, for the site's category cards
        dst = out / f"photo-{jpg.stem}.webp"
        if dst.exists() and dst.stat().st_mtime >= jpg.stat().st_mtime:
            continue
        Image.open(jpg).convert("RGB").resize((600, 900), Image.LANCZOS).save(dst, "WEBP", quality=80, method=6)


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
            "description": fit(f"{g['intro']} Inside: {names} and more.",
                               f"Save it to your {BOARD_KEYWORDS.get(g.get('board'), ['sports gift ideas'])[0]} board."),
            "alt_text": f"Numbered gift guide pin: {guide_title(g)}, with {names} and more.",
            "link": f"{base}/guides/{g['slug']}.html?utm_source=pinterest&utm_medium=social",
            "board": g.get("board", "Gifts for Active People"),
            "image_url": f"{base}/pins/{name}.png",
            "season": "Gift season through December 24",
        })
    for q in queue:
        q["variant"] = "classic"
    for v in VARIANTS:
        for p in data["products"]:
            f = variant_file(p["slug"], v)
            if not (PINS / f).exists():
                continue
            title, desc = variant_copy(p, v)
            queue.append({
                "slug": p["slug"],
                "title": title[:100],
                "description": desc,
                "alt_text": alt_text(p, v),
                "link": f"{base}/picks/{p['slug']}.html?utm_source=pinterest&utm_medium=social&utm_content={v}",
                "board": p["board"],
                "image_url": f"{base}/pins/{f}",
                "season": p["season"],
                "variant": v,
            })
    keep_booked_copy(queue)
    queue = schedule(queue)
    (PINS / "queue.json").write_text(json.dumps(queue, indent=2, ensure_ascii=False))
    return len(queue)


# Posting calendar. Times are the account's local time; Pinterest favours a steady few pins a day.
URL_GAP_DAYS = 7
SCHEDULE = {"start": "2026-12-01", "per_day": 4, "times": ["07:30", "12:00", "17:30", "20:30"]}
DISC = "#affiliate · As an Amazon Associate I earn from qualifying purchases."


# Pinterest is a search engine: the keyword goes in the title, the description and the alt text
# (see PINTEREST.md). Each board has two search phrases that pins on it work into their copy.
BOARD_KEYWORDS = {
    "Gifts for Active People": ["fitness gift ideas", "gifts for active people"],
    "Golf Gifts": ["golf gifts", "gifts for golfers"],
    "Home Gym Ideas": ["home gym ideas", "home workout equipment"],
    "New Year Fitness": ["New Year fitness goals", "workout gear for beginners"],
    "Pickleball Gear & Gifts": ["pickleball gear", "gifts for pickleball players"],
    "Stocking Stuffers for Sports Lovers": ["stocking stuffers for athletes", "sports stocking stuffers"],
}


def keywords(p):
    """(primary search phrase, secondary board phrase) for a product."""
    board = BOARD_KEYWORDS.get(p["board"], ["sports gift ideas"])
    sec = next((k for k in board if k not in p["keyword"].lower()), board[0])
    return p["keyword"], sec


def first_sentence(p):
    return p["summary"].split(". ")[0].rstrip(".")


def fit(*parts):
    """Join sentences into a description of at most 500 characters, always ending with the disclosure,
    dropping later sentences (never the disclosure) when it would run long."""
    room = 500 - len(DISC) - 1
    out = ""
    for x in parts:
        if x and len(out) + len(x) + 1 <= room:
            out = f"{out} {x}".strip()
    return f"{out} {DISC}"


def title_fit(main, extra):
    """Title with an optional ' | extra' keyword tail, kept within Pinterest's 100 characters."""
    t = f"{main} | {extra}" if extra and len(main) + len(extra) + 3 <= 100 else main
    return t[:100]


def cap(s):
    return s[0].upper() + s[1:]


SMALL = {"a", "an", "and", "for", "of", "the", "to", "in", "on", "with"}


def headline_case(s):
    return " ".join(w if i and w in SMALL else cap(w) for i, w in enumerate(s.split()))


def scene_title(p):
    """'<product name>: <hook>', or the headline when the product has no hook of its own."""
    return f"{p['name']}: {p['hook']}" if p.get("hook") else p["headline"]


def variant_copy(p, v):
    kw, sec = keywords(p)
    lead = first_sentence(p) + "."
    if v == "ask":
        who = recipient(p)
        a = "an" if who[0] in "AEIOU" else "a"
        return (title_fit(f"Gift Idea for {a} {who}: {p['name']}", None),
                fit(f"Shopping for {a} {who.lower()}? {lead}", f"{p['season']}.",
                    f"Save this for your list of {sec}, and tap for our {kw} checklist."))
    if v == "scene":
        return (title_fit(scene_title(p), headline_case(sec)),
                fit(lead, f"{p['who'][0]}? Tap for our {kw} guide: who it's for and what to look for before you buy.",
                    f"More {sec} on Sideline Picks."))
    if v == "check":
        lf = p["look_for"]
        return (title_fit(f"{p['name']} Buying Guide: What to Check", None),
                fit(f"{cap(kw)} checklist: {low(lf[0])}, {low(lf[1])} and more.",
                    "Save this checklist for when you shop.", f"Part of our {sec} picks."))
    return (title_fit(p["headline"], None),
            fit(lead, f"{p['who'][0]}? Our {kw} guide covers who it's for and what to look for before you buy.",
                f"Save it for your {sec} board."))


def low(s):
    return s[0].lower() + s[1:]


def alt_text(p, v):
    """Describes what the pin shows, for screen readers and Pinterest's image search."""
    kw, _ = keywords(p)
    tail = "" if kw.lower() in p["name"].lower() else f" {cap(kw)}."
    if v == "scene":
        return f"Lifestyle photo of the {p['name']} in use, headline \"{hook(p)}\".{tail}"
    if v == "ask":
        return f"Pin graphic asking \"Shopping for a {recipient(p).lower()}?\" with an illustration of the {p['name']}.{tail}"
    if v == "check":
        return f"Before-you-buy checklist pin for the {p['name']}: {', '.join(low(x) for x in p['look_for'][:3])}."
    return f"Pin graphic with the headline \"{hook(p)}\" and an illustration of the {p['name']}.{tail}"


def keep_booked_copy(queue):
    """Pins already in Buffer keep the title and text they were scheduled with, so queue.json
    matches what will actually post. New copy applies to pins scheduled from now on."""
    done = booked()
    path = PINS / "queue.json"
    old = {pin_file(q): q for q in json.loads(path.read_text())} if path.exists() else {}
    for q in queue:
        prev = old.get(pin_file(q))
        if pin_file(q) in done and prev:
            for k in ("title", "description", "alt_text"):
                if k in prev:
                    q[k] = prev[k]
                else:
                    q.pop(k, None)


def priority(q):
    """Gift-season content first, January-peak fitness gear last."""
    s = q.get("season", "").lower()
    if q["slug"] == "gift-finder" or q["slug"].startswith("guide-"):
        return 0
    if any(w in s for w in ("gift", "stocking", "december", "trending")):
        return 1
    return 2


# Design order per page: the AI lifestyle photo leads wherever a product has one.
DESIGN_ORDER = ["scene", "classic", "ask", "check"]
BOOKED = PINS / "buffer.json"  # pins already handed to Buffer (written by pipeline.py record)


def booked():
    """{pin file: {post_id, due_at}} for every pin already scheduled or posted through Buffer."""
    if not BOOKED.exists():
        return {}
    return {b["file"]: b for b in json.loads(BOOKED.read_text())}


def pin_file(q):
    return q["image_url"].rsplit("/", 1)[-1]


def local_slot(due_at):
    """Buffer's UTC due time -> 'YYYY-MM-DDTHH:MM' in the account's time zone."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(cfg.get("buffer", {}).get("timezone", "America/New_York"))
    dt = datetime.datetime.fromisoformat(due_at.replace("Z", "+00:00")).astimezone(tz)
    return dt.strftime("%Y-%m-%dT%H:%M")


def slots(after, today):
    """Posting slots ('YYYY-MM-DDTHH:MM') later than `after`, from tomorrow or SCHEDULE start onwards."""
    day = max(datetime.date.fromisoformat(SCHEDULE["start"]), today + datetime.timedelta(days=1))
    while True:
        for t in SCHEDULE["times"]:
            s = f"{day.isoformat()}T{t}"
            if s > after:
                yield s
        day += datetime.timedelta(days=1)


def schedule(queue, today=None):
    """Pins already in Buffer keep their slot. Everything else is planned in rounds after the last
    booked pin: round 1 gives each page its first design (the photo when there is one), later rounds
    bring the other designs, so the same page never comes back within a few days."""
    today = today or datetime.date.today()
    done = booked()
    designs, posted = {}, {}
    for q in queue:
        if pin_file(q) in done:
            posted[q["slug"]] = posted.get(q["slug"], 0) + 1
        else:
            designs.setdefault(q["slug"], set()).add(q.get("variant", "classic"))

    def rnd(q):
        """A page's Nth pin goes in round N, counting the pins of that page already in Buffer."""
        have = [v for v in DESIGN_ORDER if v in designs[q["slug"]]]
        return posted.get(q["slug"], 0) + have.index(q.get("variant", "classic"))

    fixed, pending = [], []
    for q in queue:
        b = done.get(pin_file(q))
        if b:
            q["scheduled_at"] = local_slot(b["due_at"])
            q["buffer_post_id"] = b["post_id"]
            fixed.append(q)
        else:
            q.pop("buffer_post_id", None)
            pending.append(q)
    fixed.sort(key=lambda q: q["scheduled_at"])
    pending.sort(key=lambda q: (rnd(q), priority(q)))
    cat_of = {p["slug"]: p["category"] for p in data["products"]}
    order, last = [], (cat_of.get(fixed[-1]["slug"], "guide") if fixed else None)
    while pending:
        # take the highest-priority pin from the current round whose sport differs from the previous pin's
        head = rnd(pending[0])
        pick = next((q for q in pending if rnd(q) == head and cat_of.get(q["slug"], "guide") != last), pending[0])
        pending.remove(pick)
        order.append(pick)
        last = cat_of.get(pick["slug"], "guide")
    # Pinterest's advice: pin the same destination URL at least 7 days apart, whatever the design or board.
    # A slot with no page due again yet stays empty; more products means more pins a day.
    last_day = {}
    for q in fixed:
        last_day[q["slug"]] = max(last_day.get(q["slug"], ""), q["scheduled_at"][:10])
    free = slots(fixed[-1]["scheduled_at"] if fixed else "", today)
    placed = []
    while order:
        s = next(free)
        day = datetime.date.fromisoformat(s[:10])
        def ready(q):
            prev = last_day.get(q["slug"])
            return not prev or (day - datetime.date.fromisoformat(prev)).days >= URL_GAP_DAYS
        q = next((q for q in order if ready(q)), None)
        if q is None:
            continue
        order.remove(q)
        q["scheduled_at"] = s
        last_day[q["slug"]] = s[:10]
        placed.append(q)
    return fixed + placed


if __name__ == "__main__":
    if sys.argv[1:] == ["--thumbs"]:
        make_thumbs()
    elif sys.argv[1:] == ["--queue"]:
        print(f"queue has {write_queue()}")
    else:
        render(sys.argv[1:])
