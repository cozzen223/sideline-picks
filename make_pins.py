#!/usr/bin/env python3
"""Renders 1000x1500 Pinterest pin images for every product into ./pins/<slug>.png
and writes ./pins/queue.json (title, description, link, board, image) for the poster.

Every product gets three designs (variants) so Pinterest keeps seeing fresh pins for the same page:
  classic  pins/<slug>.png         navy, hook headline + who it's for
  ask      pins/<slug>--ask.png    cream, "Shopping for a golfer?" + the product
  check    pins/<slug>--check.png  orange, "Before you buy" + 3 things to check
queue.json is a posting calendar (scheduled_at per pin, see SCHEDULE) and pins/calendar.html previews it.

Usage: python3 make_pins.py [slug ...]     (no slugs = all products missing a pin)
"gift-finder" renders the Gift Finder pin, which links to gift-finder.html.
"guides" renders every gift-guide listicle pin (or name one: guide-<guide slug>).
`python3 make_pins.py --thumbs` only rebuilds the small WebP copies the site shows.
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


RECIPIENT = {"pickleball": "Pickleball Player", "golf": "Golfer", "gym": "Home-Gym Fan",
             "winter": "Skier", "kids": "Active Kid", "everyday": "Gym Regular"}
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
.disc{{width:380px;height:380px;border-radius:50%;background:#13233d;display:flex;align-items:center;justify-content:center;box-shadow:24px 24px 0 #c9f25c}}
.disc svg{{width:260px;height:260px;fill:#c9f25c}}
.pick{{background:#13233d;color:#fff;border-radius:28px;padding:30px 36px;display:flex;justify-content:space-between;align-items:center;gap:20px}}
.pick small{{display:block;font-size:26px;color:#c9f25c;font-weight:700;letter-spacing:.08em;text-transform:uppercase}}
.pick b{{font-size:50px;line-height:1.1}}
.pick span{{font-family:Anton;font-size:44px;color:#c9f25c;white-space:nowrap}}
</style></head><body><div class="pin">
<div class="band">{HEADER_SVG}<div class="tag">GIFT IDEA</div></div>
<div class="body">
<div class="q">Shopping for {article}</div>
<h1 class="anton">{e(who)}?</h1>
<div class="art"><div class="disc"><svg viewBox="0 0 400 400" aria-hidden="true">{ICONS[c['slug']]}</svg></div></div>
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


VARIANTS = {"classic": page, "ask": ask_page, "check": check_page}


def variant_file(slug, variant):
    return f"{slug}.png" if variant == "classic" else f"{slug}--{variant}.png"


def description(p):
    tags = " ".join("#" + t for t in p.get("tags", [])) if p.get("tags") else ""
    text = f"{p['summary'].split('. ')[0]}. {p['who'][0]}? Here's what to look for before you buy."
    disc = "#affiliate · As an Amazon Associate I earn from qualifying purchases."
    return " ".join(x for x in [text, tags, disc] if x)[:500]


def render(slugs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = b.new_page(viewport={"width": 1000, "height": 1500})
        jobs = []
        for p in data["products"]:
            for v, fn in VARIANTS.items():
                name = variant_file(p["slug"], v)[:-4]
                if (p["slug"] in slugs or name in slugs) if slugs else not (PINS / f"{name}.png").exists():
                    jobs.append((name, fn(p)))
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
        if "--" in png.stem:  # extra designs are Pinterest-only
            continue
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
                "link": f"{base}/picks/{p['slug']}.html?utm_source=pinterest&utm_medium=social&utm_content={v}",
                "board": p["board"],
                "image_url": f"{base}/pins/{f}",
                "season": p["season"],
                "variant": v,
            })
    queue = schedule(queue)
    (PINS / "queue.json").write_text(json.dumps(queue, indent=2, ensure_ascii=False))
    write_calendar(queue)
    return len(queue)


# Posting calendar. Times are the account's local time; Pinterest favours a steady few pins a day.
SCHEDULE = {"start": "2026-12-01", "per_day": 4, "times": ["07:30", "12:00", "17:30", "20:30"]}
DISC = "#affiliate · As an Amazon Associate I earn from qualifying purchases."


def variant_copy(p, v):
    if v == "ask":
        who = recipient(p)
        a = "an" if who[0] in "AEIOU" else "a"
        return (f"Gift Idea for {a} {who}: {p['name']}",
                f"Shopping for {a} {who.lower()}? {p['summary'].split('. ')[0]}. {p['season']}. {DISC}"[:500])
    if v == "check":
        lf = p["look_for"]
        return (f"Before You Buy {p['name']}: What to Check",
                f"Before you buy: {lf[0].lower()}, {lf[1].lower()} and more. Save this checklist for when you shop. {DISC}"[:500])
    return p["headline"], description(p)


def priority(q):
    """Gift-season content first, January-peak fitness gear last."""
    s = q.get("season", "").lower()
    if q["slug"] == "gift-finder" or q["slug"].startswith("guide-"):
        return 0
    if any(w in s for w in ("gift", "stocking", "december", "trending")):
        return 1
    return 2


def schedule(queue):
    """Round 1 posts every page once (classic design), rounds 2 and 3 bring the fresh designs,
    so the same page never comes back within a few days."""
    rounds = {"classic": 0, "ask": 1, "check": 2}
    pending = sorted(queue, key=lambda q: (rounds.get(q.get("variant", "classic"), 0), priority(q)))
    cat_of = {p["slug"]: p["category"] for p in data["products"]}
    order, last = [], None
    while pending:
        # take the highest-priority pin from the current round whose sport differs from the previous pin's
        head = rounds.get(pending[0].get("variant", "classic"), 0)
        pick = next((q for q in pending if rounds.get(q.get("variant", "classic"), 0) == head
                     and cat_of.get(q["slug"], "guide") != last), pending[0])
        pending.remove(pick)
        order.append(pick)
        last = cat_of.get(pick["slug"], "guide")
    start = datetime.date.fromisoformat(SCHEDULE["start"])
    per = SCHEDULE["per_day"]
    for i, q in enumerate(order):
        day = start + datetime.timedelta(days=i // per)
        q["scheduled_at"] = f"{day.isoformat()}T{SCHEDULE['times'][i % per]}"
    return order


def write_calendar(queue):
    """pins/calendar.html: a visual preview of the posting calendar (not linked from the site)."""
    days = {}
    for q in queue:
        days.setdefault(q["scheduled_at"][:10], []).append(q)
    cols = ""
    for d, items in days.items():
        dt = datetime.date.fromisoformat(d)
        label = f"{dt:%a %b} {dt.day}"
        cards = "".join(
            f'<a class="c v-{q["variant"]}" href="{e(q["link"])}" target="_blank" rel="noopener">'
            f'<img src="{e(q["image_url"].rsplit("/", 1)[-1])}" loading="lazy" alt="">'
            f'<span class="t">{q["scheduled_at"][11:]} · {e(q["variant"])}</span><b>{e(q["title"])}</b>'
            f'<span class="bd">{e(q["board"])}</span></a>' for q in items)
        cols += f'<section><h2>{label}</h2><div class="row">{cards}</div></section>'
    n_days = len(days)
    html_ = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Pin calendar – {e(cfg['site_name'])}</title><style>
body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:#f7f8fa;color:#0f1b2d}}
header{{background:#13233d;color:#fff;padding:24px 20px}}header h1{{margin:0 0 4px;font-size:1.6rem}}header p{{margin:0;color:#cdd6e4}}
main{{max-width:1180px;margin:0 auto;padding:10px 20px 40px}}h2{{font-size:1rem;margin:24px 0 10px}}
.row{{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}
.c{{background:#fff;border:1px solid #e4e8ee;border-radius:12px;overflow:hidden;text-decoration:none;color:inherit;font-size:.8rem;display:flex;flex-direction:column}}
.c img{{width:100%;aspect-ratio:2/3;object-fit:cover;display:block}}.c .t,.c b,.c .bd{{padding:0 10px}}
.c .t{{color:#5b6778;padding-top:8px;font-weight:700;text-transform:uppercase;font-size:.7rem;letter-spacing:.05em}}
.c b{{margin:3px 0;line-height:1.25}}.c .bd{{color:#5b6778;padding-bottom:10px}}
.v-ask{{border-top:4px solid #c9f25c}}.v-check{{border-top:4px solid #ff6a2b}}.v-classic{{border-top:4px solid #13233d}}
</style></head><body><header><h1>Pinterest posting calendar</h1>
<p>{len(queue)} pins over {n_days} days, starting {e(SCHEDULE['start'])} · {SCHEDULE['per_day']} a day · generated by make_pins.py from queue.json</p></header>
<main>{cols}<p style="color:#5b6778;font-size:.85rem;margin-top:30px">As an Amazon Associate I earn from qualifying purchases.</p></main></body></html>"""
    (PINS / "calendar.html").write_text(html_)


if __name__ == "__main__":
    if sys.argv[1:] == ["--thumbs"]:
        make_thumbs()
    else:
        render(sys.argv[1:])
