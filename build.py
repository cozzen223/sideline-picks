#!/usr/bin/env python3
"""Builds the Sideline Picks static site from config.json + products.json into ./dist.

To add a new post: add an entry to products.json, then run:  python3 build.py
"""
import json, html, shutil, urllib.parse
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "dist"
cfg = json.loads((ROOT / "config.json").read_text())
data = json.loads((ROOT / "products.json").read_text())
cats = {c["slug"]: c for c in data["categories"]}
products = data["products"]
e = html.escape
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."


def amazon_url(p):
    params = {"k": p["search"]}
    if cfg.get("amazon_tag"):
        params["tag"] = cfg["amazon_tag"]
    return "https://www.amazon.com/s?" + urllib.parse.urlencode(params)


def cta(p, label="Check price on Amazon"):
    return (f'<a class="btn" href="{e(amazon_url(p))}" target="_blank" '
            f'rel="sponsored nofollow noopener">{label} &rarr;</a>')


CSS = """
:root{--ink:#0f1b2d;--muted:#5b6778;--line:#e4e8ee;--bg:#f7f8fa;--card:#fff;--accent:#ff6a2b;--accent-ink:#fff;--navy:#13233d;--lime:#c9f25c}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6}
a{color:inherit}
.wrap{max-width:1080px;margin:0 auto;padding:0 20px}
header.site{background:var(--navy);color:#fff}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:16px;padding-bottom:16px;flex-wrap:wrap}
.logo{font-weight:800;font-size:1.25rem;letter-spacing:-.02em;text-decoration:none}
.logo img{display:block;height:34px;width:auto}
nav.main{display:flex;flex-wrap:wrap;gap:6px 18px}
nav.main a{color:#d7deea;text-decoration:none;font-size:.95rem;white-space:nowrap}
nav.main a:hover{color:#fff}
.disclosure-bar{background:#fff4ec;color:#7a3a14;font-size:.85rem;text-align:center;padding:8px 20px;border-bottom:1px solid #fde0cc}
.hero{background:linear-gradient(135deg,var(--navy),#1f3a63);color:#fff;padding:64px 0 72px}
.hero h1{font-size:clamp(2rem,4.5vw,3.1rem);line-height:1.1;margin:0 0 14px;letter-spacing:-.03em;max-width:720px}
.hero p{font-size:1.15rem;color:#cdd6e4;max-width:620px;margin:0}
.hero .kicker{display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.8rem;padding:4px 10px;border-radius:99px;margin-bottom:18px;text-transform:uppercase;letter-spacing:.06em}
section{padding:48px 0}
h2{font-size:1.6rem;letter-spacing:-.02em;margin:0 0 20px}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;display:flex;flex-direction:column;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(15,27,45,.08)}
.tile{aspect-ratio:4/3;display:flex;align-items:center;justify-content:center;font-size:3.4rem}
.card .body{padding:14px 16px 18px}
.card .cat{font-size:.75rem;text-transform:uppercase;letter-spacing:.08em;color:var(--muted);font-weight:600}
.card h3{font-size:1.05rem;margin:4px 0 6px;line-height:1.3}
.card p{margin:0;color:var(--muted);font-size:.9rem}
.catcard .tile{aspect-ratio:auto;padding:26px 0;font-size:2.6rem}
.t-home-fitness{background:linear-gradient(135deg,#ffe3d4,#ffc7a8)}
.t-pickleball{background:linear-gradient(135deg,#e6f9c4,#c9f25c)}
.t-golf{background:linear-gradient(135deg,#d6f2e3,#9fdcbc)}
.t-gear-and-gifts{background:linear-gradient(135deg,#e2e8ff,#b9c6ff)}
.t-winter-sports{background:linear-gradient(135deg,#e3f4ff,#b3e0fb)}
.crumbs{font-size:.85rem;color:var(--muted);padding:20px 0 0}
.crumbs a{text-decoration:none;color:var(--muted)}
.post{display:grid;grid-template-columns:1fr 320px;gap:40px;padding:24px 0 56px}
@media(max-width:820px){.post{grid-template-columns:1fr}}
.post h1{font-size:clamp(1.7rem,3.5vw,2.4rem);line-height:1.15;letter-spacing:-.025em;margin:6px 0 10px}
.meta{color:var(--muted);font-size:.9rem;margin-bottom:22px}
.lead{font-size:1.1rem}
.post h2{font-size:1.25rem;margin:30px 0 10px}
.post ul{padding-left:1.2em}.post li{margin:4px 0}
.side{position:sticky;top:20px;align-self:start;background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.side .tile{aspect-ratio:16/10;font-size:4.2rem}
.side .inner{padding:18px}
.side h3{margin:0 0 4px;font-size:1.1rem}
.side .note{font-size:.8rem;color:var(--muted);margin-top:12px}
.btn{display:inline-block;background:var(--accent);color:var(--accent-ink);text-decoration:none;font-weight:700;padding:12px 18px;border-radius:10px;margin-top:12px}
.btn:hover{filter:brightness(.95)}
.side .btn{display:block;text-align:center}
.callout{background:#fff;border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:10px;padding:14px 16px;font-size:.9rem;color:var(--muted);margin:20px 0}
.page{max-width:760px;padding:40px 0 64px}
.page h1{font-size:2.1rem;letter-spacing:-.02em;margin:0 0 16px}
.page h2{font-size:1.25rem;margin:28px 0 8px}
footer.site{background:var(--navy);color:#aab6c8;font-size:.88rem;padding:36px 0}
footer.site a{color:#d7deea;text-decoration:none;margin-right:16px}
footer.site .disc{margin-top:14px;color:#8d9ab0}
.hero .ctas{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.btn-lime{background:var(--lime);color:var(--navy)}
.btn-ghost{background:transparent;color:#fff;box-shadow:inset 0 0 0 2px rgba(255,255,255,.35)}
.finder-band{background:var(--navy);color:#fff;border-radius:18px;padding:22px 24px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin:8px 0 0}
.finder-band strong{font-size:1.15rem;display:block}
.finder-band span{color:#cdd6e4;font-size:.95rem}
.finder-band .btn{margin:0}
.gf{background:linear-gradient(160deg,var(--navy),#1f3a63 70%);color:#fff;min-height:calc(100vh - 120px);padding:34px 0 56px}
.gf .wrap{max-width:820px}
.gf-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:20px}
.gf-progress{flex:1;height:8px;background:rgba(255,255,255,.14);border-radius:99px;overflow:hidden}
.gf-progress i{display:block;height:100%;width:0;background:var(--lime);border-radius:99px;transition:width .35s ease}
.gf-back{background:none;border:0;color:#cdd6e4;font:inherit;font-size:.9rem;cursor:pointer;padding:6px 0;visibility:hidden}
.gf-back.on{visibility:visible}
.gf-step{display:none;animation:gfIn .35s ease}
.gf-step.on{display:block}
@keyframes gfIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.gf-q{font-size:clamp(1.7rem,4.6vw,2.6rem);line-height:1.1;letter-spacing:-.03em;margin:4px 0 8px}
.gf-sub{color:#cdd6e4;margin:0 0 24px}
.gf-opts{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(220px,1fr))}
.gf-opt{display:flex;align-items:center;gap:14px;text-align:left;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.14);color:#fff;border-radius:16px;padding:16px 18px;font:inherit;font-weight:700;font-size:1.05rem;cursor:pointer;transition:transform .12s,border-color .12s,background .12s}
.gf-opt:hover,.gf-opt:focus-visible{border-color:var(--lime);background:rgba(201,242,92,.1);transform:translateY(-2px);outline:none}
.gf-opt.picked{border-color:var(--lime);background:var(--lime);color:var(--navy)}
.gf-opt .em{font-size:1.9rem;line-height:1}
.gf-opt small{display:block;font-weight:500;font-size:.85rem;opacity:.75}
.gf-results h1{font-size:clamp(1.7rem,4.4vw,2.5rem);letter-spacing:-.03em;line-height:1.1;margin:0 0 6px}
.gf-match{display:grid;gap:14px;margin-top:22px}
.gf-card{background:#fff;color:var(--ink);border-radius:18px;overflow:hidden;display:grid;grid-template-columns:150px 1fr;box-shadow:0 18px 40px rgba(0,0,0,.25)}
.gf-card[hidden]{display:none}
.gf-card .tile{aspect-ratio:auto;font-size:3.6rem}
.gf-card .info{padding:18px 20px 20px}
.gf-card h3{margin:2px 0 6px;font-size:1.2rem;line-height:1.25}
.gf-card p{margin:0;color:var(--muted);font-size:.93rem}
.gf-card .why{display:inline-block;background:#fff4ec;color:#7a3a14;font-size:.78rem;font-weight:700;padding:3px 9px;border-radius:99px;margin-bottom:6px}
.gf-card .row{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin-top:4px}
.gf-card .more{font-size:.88rem;color:var(--muted);margin-top:12px}
.gf-card.top{grid-template-columns:1fr;border:3px solid var(--lime)}
.gf-card.top .tile{font-size:5rem;padding:30px 0}
.gf-card.top .why{background:var(--lime);color:var(--navy)}
.gf-card.top h3{font-size:1.5rem}
.gf-card.top .btn{font-size:1.05rem;padding:14px 22px}
@media(min-width:700px){.gf-card.top{grid-template-columns:260px 1fr}.gf-card.top .tile{padding:0}}
@media(max-width:520px){.gf-card{grid-template-columns:96px 1fr}.gf-card .tile{font-size:2.6rem}}
.gf-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.gf-actions button{font:inherit;cursor:pointer;border:0}
.gf-note{color:#aab6c8;font-size:.82rem;margin-top:18px}
.js .gf-nojs{display:none}
.gf-nojs{margin-top:18px}
"""


def layout(title, body, prefix, description=""):
    desc = e(description or cfg["tagline"])
    year = cfg["updated"].split()[-1]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="{prefix}style.css">
<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">
<meta property="og:image" content="{e(cfg.get('site_url','').rstrip('/'))}/assets/sideline-picks-logo-on-navy.png">
</head>
<body>
<div class="disclosure-bar">{DISCLOSURE} Links on this site may earn us a commission at no extra cost to you.</div>
<header class="site"><div class="wrap">
<a class="logo" href="{prefix}index.html"><img src="{prefix}assets/sideline-picks-header.svg" alt="{e(cfg['site_name'])}" height="34"></a>
<nav class="main">
{''.join(f'<a href="{prefix}category/{c["slug"]}.html">{e(c["name"])}</a>' for c in data["categories"])}
<a href="{prefix}about.html">About</a>
</nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap">
<div><a href="{prefix}about.html">About</a><a href="{prefix}disclosure.html">Affiliate disclosure</a><a href="{prefix}privacy.html">Privacy policy</a><a href="{prefix}contact.html">Contact</a>{f'<a href="{e(cfg["pinterest_url"])}" target="_blank" rel="noopener">Pinterest</a>' if cfg.get("pinterest_url") else ''}</div>
<div class="disc">&copy; {year} {e(cfg['site_name'])}. {DISCLOSURE} Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</div>
</div></footer>
</body>
</html>
"""


def product_card(p, prefix):
    c = cats[p["category"]]
    return (f'<a class="card" href="{prefix}picks/{p["slug"]}.html">'
            f'<div class="tile t-{c["slug"]}" aria-hidden="true">{c["icon"]}</div>'
            f'<div class="body"><div class="cat">{e(c["name"])}</div>'
            f'<h3>{e(p["name"])}</h3><p>{e(p["season"])}</p></div></a>')


def finder_band(prefix, preset="", text="Shopping for someone else?"):
    q = f"?for={preset}" if preset else ""
    return (f'<div class="finder-band"><div><strong>{e(text)}</strong>'
            f'<span>Answer 3 quick taps and we\'ll match you with the right gift.</span></div>'
            f'<a class="btn btn-lime" href="{prefix}gift-finder.html{q}">Take the 3-tap Gift Finder &rarr;</a></div>')


CAT_FOR = {"home-fitness": "gym", "pickleball": "pickleball", "golf": "golf",
           "gear-and-gifts": "everyday", "winter-sports": "winter"}


def finder_tags(p):
    f = p.get("finder") or {}
    return {"for": f.get("for") or [CAT_FOR.get(p["category"], "everyday")],
            "size": f.get("size", "everyday"),
            "level": f.get("level") or ["new", "regular", "serious"]}


def write(path, content):
    path = OUT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


FINDER_QS = [
    ("for", "Who are you shopping for?", "Pick the one that sounds most like them.", [
        ("pickleball", "🏓", "Pickleball player", "Court regulars and newbies"),
        ("golf", "⛳", "Golfer", "On the course or stuck indoors"),
        ("gym", "🏋️", "Home-workout fan", "New Year goals, home gym"),
        ("winter", "❄️", "Skier or cold-weather fan", "Slopes, stands and sidelines"),
        ("kids", "🛼", "Active kid or teen", "Growing fast, always moving"),
        ("everyday", "👟", "Just always on the go", "Gym bag, sneakers, water bottle"),
    ]),
    ("size", "What kind of gift?", "No wrong answers. This just sets the vibe.", [
        ("small", "🧦", "Stocking stuffer", "Small, useful, easy win"),
        ("everyday", "🎒", "Everyday essential", "Something they'll use all the time"),
        ("big", "🎁", "The big wow gift", "The one they open last"),
    ]),
    ("level", "How into it are they?", "We'll skip the gear they've already outgrown.", [
        ("new", "🌱", "Just getting started", "First season or first try"),
        ("regular", "🔁", "A weekly regular", "It's part of their routine"),
        ("serious", "🔥", "Seriously obsessed", "They talk about it constantly"),
    ]),
]
SIZE_LABEL = {"small": "Stocking stuffer", "everyday": "Everyday essential", "big": "Big wow gift"}

FINDER_JS = r"""
(function(){
var root=document.getElementById('gf');if(!root)return;
document.documentElement.classList.add('js');
var steps=[].slice.call(root.querySelectorAll('.gf-step')),bar=root.querySelector('.gf-progress i'),back=root.querySelector('.gf-back');
var cards=[].slice.call(root.querySelectorAll('.gf-card')),list=root.querySelector('.gf-match');
var keys=['for','size','level'],ans={},cur=0;
var labels={};[].forEach.call(root.querySelectorAll('.gf-opt'),function(b){labels[b.dataset.k+':'+b.dataset.v]=b.dataset.label;});
function show(i){cur=i;steps.forEach(function(s,j){s.classList.toggle('on',j===i);});
 bar.style.width=Math.min(i,3)/3*100+'%';back.classList.toggle('on',i>0&&i<3);
 if(i<3){var f=steps[i].querySelector('.gf-opt');if(f&&i>0)f.focus({preventScroll:true});}
 window.scrollTo({top:0,behavior:'smooth'});}
function score(c){var s=0,t=JSON.parse(c.dataset.tags);
 if(t['for'].indexOf(ans['for'])>-1)s+=10;else if(t['for'].indexOf('everyday')>-1)s+=1;
 if(t.size===ans.size)s+=4;if(t.level.indexOf(ans.level)>-1)s+=2;
 return s+(+c.dataset.order)/1000;}
function results(){
 var ranked=cards.slice().sort(function(a,b){return score(b)-score(a);});
 cards.forEach(function(c){c.hidden=true;c.classList.remove('top');});
 ranked.slice(0,3).forEach(function(c,i){c.hidden=false;if(i===0)c.classList.add('top');
  c.querySelector('.why').textContent=(i===0?'Best match':'Also great')+' · '+(c.dataset.sizeLabel);list.appendChild(c);});
 root.querySelector('.gf-sum').textContent=[labels['for:'+ans['for']],labels['size:'+ans.size],labels['level:'+ans.level]].join(' · ');
 show(3);
 try{history.replaceState(null,'','?for='+ans['for']+'&size='+ans.size+'&level='+ans.level);}catch(e){}}
root.addEventListener('click',function(ev){var b=ev.target.closest('.gf-opt');
 if(b){[].forEach.call(b.parentNode.children,function(x){x.classList.remove('picked');});b.classList.add('picked');
  ans[b.dataset.k]=b.dataset.v;setTimeout(function(){var n=keys.indexOf(b.dataset.k)+1;n<3?show(n):results();},180);return;}
 if(ev.target.closest('.gf-back')){show(Math.max(0,cur-1));return;}
 if(ev.target.closest('.gf-restart')){ans={};try{history.replaceState(null,'',location.pathname);}catch(e){}
  [].forEach.call(root.querySelectorAll('.picked'),function(x){x.classList.remove('picked');});show(0);return;}
 var sh=ev.target.closest('.gf-share');if(sh){var u=location.href,d={title:document.title,text:'Gift ideas from Sideline Picks',url:u};
  if(navigator.share){navigator.share(d).catch(function(){});}
  else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){sh.textContent='Link copied ✓';});}}
});
var q=new URLSearchParams(location.search),valid=function(k,v){return !!labels[k+':'+v];};
keys.forEach(function(k){if(valid(k,q.get(k)))ans[k]=q.get(k);});
var first=keys.findIndex(function(k){return !ans[k];});
keys.forEach(function(k){if(ans[k]){var b=root.querySelector('.gf-opt[data-k="'+k+'"][data-v="'+ans[k]+'"]');if(b)b.classList.add('picked');}});
first===-1?results():show(first);
})();
"""


def finder_page():
    steps = ""
    for i, (key, q, sub, opts) in enumerate(FINDER_QS):
        btns = "".join(
            f'<button type="button" class="gf-opt" data-k="{key}" data-v="{v}" data-label="{e(label)}">'
            f'<span class="em" aria-hidden="true">{em}</span><span>{e(label)}<small>{e(hint)}</small></span></button>'
            for v, em, label, hint in opts)
        steps += (f'<div class="gf-step{" on" if i == 0 else ""}"><div class="kicker" style="display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.78rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em">Question {i + 1} of 3</div>'
                  f'<h1 class="gf-q">{e(q)}</h1><p class="gf-sub">{e(sub)}</p><div class="gf-opts">{btns}</div></div>')
    cards = ""
    for i, p in enumerate(products):
        c = cats[p["category"]]
        t = finder_tags(p)
        cards += (f'<div class="gf-card" data-order="{len(products) - i}" data-size-label="{e(SIZE_LABEL[t["size"]])}" '
                  f'data-tags="{e(json.dumps(t))}">'
                  f'<div class="tile t-{c["slug"]}" aria-hidden="true">{c["icon"]}</div>'
                  f'<div class="info"><span class="why">{e(SIZE_LABEL[t["size"]])}</span>'
                  f'<h3>{e(p["name"])}</h3><p>{e(p["who"][0])}. {e(p["season"])}.</p>'
                  f'<div class="row">{cta(p, "See it on Amazon")}</div>'
                  f'<div class="more"><a href="picks/{p["slug"]}.html">What to look for before you buy</a></div></div></div>')
    return f"""
<div class="gf" id="gf"><div class="wrap">
<div class="gf-top"><button type="button" class="gf-back">&larr; Back</button><div class="gf-progress" aria-hidden="true"><i></i></div></div>
{steps}
<div class="gf-step gf-results" aria-live="polite">
<div class="kicker" style="display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.78rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em">Your matches</div>
<h1>We found their gift.</h1><p class="gf-sub gf-sum" style="margin:0"></p>
<p class="gf-nojs gf-sub">Every pick is below. Turn on JavaScript to get your top 3 matches.</p>
<div class="gf-match">{cards}</div>
<div class="gf-actions"><button type="button" class="btn btn-ghost gf-restart">&#8635; Start over</button><button type="button" class="btn btn-ghost gf-share">Share these picks</button><a class="btn btn-ghost" href="index.html#latest">See every pick</a></div>
<p class="gf-note">{DISCLOSURE} Paid links. Prices and availability are shown on Amazon and may change.</p>
</div>
<noscript><style>.gf-step{{display:none}}.gf-results{{display:block}}.gf-back,.gf-progress,.gf-actions button{{display:none}}</style></noscript>
</div></div>
<script>{FINDER_JS}</script>
"""


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "style.css").write_text(CSS.strip() + "\n")
    shutil.copytree(ROOT / "brand" / "out", OUT / "assets")
    if (ROOT / "pins").exists():
        shutil.copytree(ROOT / "pins", OUT / "pins")

    # Home
    catcards = "".join(
        f'<a class="card catcard" href="category/{c["slug"]}.html"><div class="tile t-{c["slug"]}" aria-hidden="true">{c["icon"]}</div>'
        f'<div class="body"><h3>{e(c["name"])}</h3><p>{e(c["blurb"])}</p></div></a>' for c in data["categories"])
    home = f"""
<div class="hero"><div class="wrap">
<span class="kicker">Updated {e(cfg['updated'])}</span>
<h1>Sports gear and gift ideas that are actually worth it.</h1>
<p>We follow what athletes, gym-goers and sports fans are searching for, then pick the gear that fits – from pickleball and golf to home workouts and winter game days.</p>
<div class="ctas"><a class="btn btn-lime" href="gift-finder.html">Find their gift in 3 taps &rarr;</a><a class="btn btn-ghost" href="#latest">Browse every pick</a></div>
</div></div>
<section><div class="wrap"><h2>Browse by sport</h2><div class="grid">{catcards}</div></div></section>
<section style="padding-top:0" id="latest"><div class="wrap"><h2>Latest picks</h2><div class="grid">{''.join(product_card(p, '') for p in reversed(products))}</div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="callout"><strong>How we pick:</strong> we start with what people are searching for right now, look at what's popular and well-reviewed, and explain who each item is for and what to check before you buy. Prices and availability change often, so always confirm the details on Amazon.</div></div></section>
"""
    write("index.html", layout(f"{cfg['site_name']} – {cfg['tagline']}", home, ""))

    # Categories
    for c in data["categories"]:
        items = [p for p in products if p["category"] == c["slug"]]
        body = f"""
<div class="hero" style="padding:44px 0 48px"><div class="wrap">
<span class="kicker">{c['icon']} {e(c['name'])}</span>
<h1>{e(c['name'])} picks</h1><p>{e(c['blurb'])}</p></div></div>
<section><div class="wrap"><div class="grid">{''.join(product_card(p, '../') for p in items)}</div>
<div style="margin-top:28px">{finder_band('../', CAT_FOR.get(c['slug'], ''), f"Not sure which {c['name'].lower()} pick fits?")}</div></div></section>
"""
        write(f"category/{c['slug']}.html", layout(f"{c['name']} gear and gift ideas – {cfg['site_name']}", body, "../", c["blurb"]))

    # Products
    for p in products:
        c = cats[p["category"]]
        related = [r for r in products if r["category"] == p["category"] and r["slug"] != p["slug"]][:3]
        if len(related) < 3:
            related += [r for r in products if r["category"] != p["category"]][: 3 - len(related)]
        body = f"""
<div class="wrap">
<div class="crumbs"><a href="../index.html">Home</a> / <a href="../category/{c['slug']}.html">{e(c['name'])}</a> / {e(p['name'])}</div>
<div class="post">
<article>
<h1>{e(p['headline'])}</h1>
<div class="meta">{e(c['name'])} &middot; Updated {e(cfg['updated'])} &middot; By {e(cfg['owner_name'])}</div>
<div class="callout">{DISCLOSURE} If you buy through the links on this page, we may earn a small commission at no extra cost to you.</div>
<p class="lead">{e(p['summary'])}</p>
{cta(p)}
<h2>Who it's for</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in p['who'])}</ul>
<h2>What to look for before you buy</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in p['look_for'])}</ul>
<h2>When to buy</h2>
<p>{e(p['season'])}. Prices and availability on Amazon change often, so check the current listing, reviews and return policy before you order.</p>
{cta(p, 'See options on Amazon')}
</article>
<aside class="side">
<div class="tile t-{c['slug']}" aria-hidden="true">{c['icon']}</div>
<div class="inner"><h3>{e(p['name'])}</h3>
<div class="meta" style="margin:0">{e(p['season'])}</div>
{cta(p)}
<div class="note">Paid link. Price and availability are shown on Amazon and may change.</div></div>
</aside>
</div>
<section style="padding-top:0">{finder_band('../', finder_tags(p)['for'][0], 'Not quite right for them?')}</section>
<section style="padding-top:0"><h2>More picks</h2><div class="grid">{''.join(product_card(r, '../') for r in related)}</div></section>
</div>
"""
        write(f"picks/{p['slug']}.html", layout(f"{p['headline']} – {cfg['site_name']}", body, "../", p["summary"][:155]))

    write("gift-finder.html", layout(f"Gift Finder: the right sports gift in 3 taps – {cfg['site_name']}",
                                     finder_page(), "", "Answer 3 quick questions and get matched with sports gifts they'll actually use."))

    # Static pages
    email = e(cfg["contact_email"])
    pages = {
        "about.html": ("About", f"""
<h1>About {e(cfg['site_name'])}</h1>
<p>{e(cfg['site_name'])} is a sports gear and gift guide. We track what athletes, gym-goers and sports fans are searching for – on Pinterest, Google and Amazon – and turn it into simple, practical recommendations.</p>
<h2>What we cover</h2>
<p>Home fitness, pickleball, golf, winter sports and everyday active-lifestyle gear. Each pick explains who it's for, what to look for before you buy and when it makes the most sense to shop.</p>
<h2>How we make money</h2>
<p>Some links on this site are affiliate links. {DISCLOSURE} That commission comes at no extra cost to you and helps keep the site running. It never changes which products we choose to feature. See our <a href="disclosure.html">affiliate disclosure</a> for details.</p>
<h2>Follow along</h2>
<p>We share new picks on Pinterest regularly{f' – <a href="{e(cfg["pinterest_url"])}" target="_blank" rel="noopener">follow us there</a>' if cfg.get('pinterest_url') else ''}. Questions or suggestions? <a href="contact.html">Get in touch</a>.</p>
"""),
        "disclosure.html": ("Affiliate disclosure", f"""
<h1>Affiliate disclosure</h1>
<p><strong>{e(cfg['site_name'])} is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com.</strong></p>
<p>{DISCLOSURE}</p>
<p>This means that when you click a link on this site (or on our Pinterest pins) and make a purchase on Amazon, we may receive a small commission. You pay the same price either way.</p>
<p>Product prices and availability are accurate as of the date and time indicated on Amazon and are subject to change. Any price and availability information displayed on Amazon at the time of purchase will apply to the purchase of the product.</p>
<p>Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</p>
"""),
        "privacy.html": ("Privacy policy", f"""
<h1>Privacy policy</h1>
<p>Last updated: {e(cfg['updated'])}</p>
<h2>Information we collect</h2>
<p>This site does not ask you to create an account or submit personal information. Our web host may automatically log basic technical information, such as your IP address, browser type and the pages you visit, to keep the site running securely.</p>
<h2>Cookies and third-party links</h2>
<p>This site contains links to Amazon.com. When you click one, Amazon may set cookies in your browser to track referrals so that we can receive a commission on qualifying purchases. Amazon's use of that information is covered by Amazon's own privacy notice. We are not responsible for the privacy practices of sites we link to.</p>
<h2>Analytics</h2>
<p>If we add analytics tools in the future to understand which pages are useful, we will update this policy to describe them.</p>
<h2>Contact</h2>
<p>Questions about this policy? Email us at <a href="mailto:{email}">{email}</a>.</p>
"""),
        "contact.html": ("Contact", f"""
<h1>Contact</h1>
<p>Have a question, a product suggestion or spotted something out of date? We'd love to hear from you.</p>
<p>Email: <a href="mailto:{email}">{email}</a></p>
"""),
    }
    for fname, (title, body) in pages.items():
        write(fname, layout(f"{title} – {cfg['site_name']}", f'<div class="wrap page">{body}</div>', ""))

    # robots + sitemap (sitemap needs the live URL in config.json)
    robots = "User-agent: *\nAllow: /\n"
    base = cfg.get("site_url", "").rstrip("/")
    if base:
        urls = ["index.html", "gift-finder.html", "about.html", "disclosure.html", "privacy.html", "contact.html"]
        urls += [f"category/{c['slug']}.html" for c in data["categories"]]
        urls += [f"picks/{p['slug']}.html" for p in products]
        sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        sm += "".join(f"  <url><loc>{base}/{u}</loc></url>\n" for u in urls) + "</urlset>\n"
        write("sitemap.xml", sm)
        robots += f"Sitemap: {base}/sitemap.xml\n"
    write("robots.txt", robots)
    print(f"Built {len(products)} product pages, {len(data['categories'])} category pages into {OUT}")


if __name__ == "__main__":
    build()
