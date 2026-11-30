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
.catcard .cat-photo{padding:0;height:150px;overflow:hidden;background:var(--navy)}.cat-photo img{display:block;width:100%;height:100%;object-fit:cover}
.t-home-fitness{background:linear-gradient(135deg,#ffe3d4,#ffc7a8)}
.t-pickleball{background:linear-gradient(135deg,#e6f9c4,#c9f25c)}
.t-golf{background:linear-gradient(135deg,#d6f2e3,#9fdcbc)}
.t-gear-and-gifts{background:linear-gradient(135deg,#e2e8ff,#b9c6ff)}
.t-winter-sports{background:linear-gradient(135deg,#e3f4ff,#b3e0fb)}
.t-running{background:linear-gradient(135deg,#fff1c9,#ffd76a)}
.t-team-sports{background:linear-gradient(135deg,#ffe0e0,#ffb3b3)}
.t-outdoors{background:linear-gradient(135deg,#e4f1dc,#b8d9a3)}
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
.gf-opt .em-photo{width:52px;height:52px;border-radius:50%;object-fit:cover;flex:none;border:2px solid var(--lime)}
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
.sh{background:radial-gradient(circle at 85% 30%,#2b4f84 0,transparent 55%),linear-gradient(135deg,var(--navy),#1f3a63);color:#fff;overflow:hidden}
.sh[hidden]{display:none}
.sh .wrap{display:grid;grid-template-columns:1.1fr .9fr;gap:30px;align-items:center;padding-top:48px;padding-bottom:56px}
.sh .kicker{display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.8rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:16px}
.sh h1{font-size:clamp(2.2rem,5.4vw,3.6rem);line-height:1.02;letter-spacing:-.035em;margin:0 0 14px}
.sh p{font-size:1.15rem;color:#cdd6e4;max-width:560px;margin:0}
.sh-art{position:relative;height:360px}
.sh-stack a{position:absolute;top:24px;left:50%;width:170px;border-radius:16px;overflow:hidden;box-shadow:0 18px 40px rgba(0,0,0,.45);transition:transform .3s}
.sh-stack img{display:block;width:100%;height:auto}
.sh-stack a:nth-child(1){transform:translateX(-125%) rotate(-9deg);top:48px}
.sh-stack a:nth-child(2){transform:translateX(-50%);z-index:2}
.sh-stack a:nth-child(3){transform:translateX(25%) rotate(9deg);top:48px}
.sh-art:hover .sh-stack a:nth-child(1){transform:translateX(-140%) rotate(-13deg)}
.sh-art:hover .sh-stack a:nth-child(3){transform:translateX(40%) rotate(13deg)}
.sh-count{position:absolute;z-index:3;right:0;bottom:6px;background:#ff6a2b;color:#fff;border-radius:20px;padding:12px 18px;display:flex;align-items:center;gap:12px;box-shadow:0 12px 28px rgba(255,106,43,.45);transform:rotate(4deg)}
.sh-count[hidden]{display:none}
.sh-count b{font-size:2.6rem;line-height:1;font-weight:900}
.sh-count span{font-size:.82rem;font-weight:800;text-transform:uppercase;letter-spacing:.04em;line-height:1.15}
.sh-newyear{background:radial-gradient(circle at 85% 30%,#ff6a2b55 0,transparent 55%),linear-gradient(135deg,var(--navy),#1f3a63)}
.sh-spring{background:radial-gradient(circle at 85% 30%,#c9f25c40 0,transparent 55%),linear-gradient(135deg,#13332d,#1f5a4a)}
.sh-summer{background:radial-gradient(circle at 85% 30%,#ffd16a55 0,transparent 55%),linear-gradient(135deg,#0f3550,#1c6a8a)}
.sh-fall{background:radial-gradient(circle at 85% 30%,#ff6a2b44 0,transparent 55%),linear-gradient(135deg,#2a1f3d,#4a2f4f)}
@media(max-width:760px){.sh .wrap{grid-template-columns:1fr;padding-top:26px;padding-bottom:40px;gap:6px}.sh-art{height:220px;order:-1}.sh-stack a{width:106px}.sh-count{right:4px;bottom:0;padding:8px 12px}.sh-count b{font-size:1.9rem}}
.pinc.in-season .pinc-body .cat:after{content:"In season";margin-left:8px;background:var(--lime);color:var(--navy);padding:2px 7px;border-radius:99px;font-size:.66rem;letter-spacing:.05em}
.guides{display:grid;gap:18px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.guide-card{display:flex;flex-direction:column;text-decoration:none;background:var(--navy);color:#fff;border-radius:18px;overflow:hidden;transition:transform .2s,box-shadow .2s}
.guide-card:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(15,27,45,.2)}
.guide-stack{position:relative;height:170px;background:linear-gradient(160deg,#1f3a63,var(--navy))}
.guide-stack img{position:absolute;top:22px;width:96px;height:auto;border-radius:10px;box-shadow:0 8px 20px rgba(0,0,0,.35);left:50%}
.guide-stack img:nth-child(1){transform:translateX(-140%) rotate(-9deg);top:30px}
.guide-stack img:nth-child(2){transform:translateX(-50%);z-index:2;top:16px}
.guide-stack img:nth-child(3){transform:translateX(40%) rotate(9deg);top:30px}
.guide-meta{padding:16px 18px 18px}
.guide-n{display:inline-block;background:var(--lime);color:var(--navy);font-weight:800;font-size:.72rem;text-transform:uppercase;letter-spacing:.06em;padding:3px 9px;border-radius:99px}
.guide-meta h3{margin:8px 0 6px;font-size:1.15rem;line-height:1.25}
.guide-go{color:var(--lime);font-weight:700;font-size:.9rem}
.guide-hero{background:linear-gradient(135deg,var(--navy),#1f3a63);color:#fff;padding:30px 0 44px;overflow:hidden}
.guide-hero .wrap{display:grid;grid-template-columns:1fr 300px;gap:30px;align-items:center}
.guide-hero .crumbs a,.guide-hero .crumbs{color:#aab6c8}
.guide-hero .kicker{display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.78rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em}
.guide-hero h1{font-size:clamp(2rem,5vw,3.2rem);line-height:1.05;letter-spacing:-.03em;margin:14px 0 12px}
.guide-hero p{color:#cdd6e4;font-size:1.1rem;margin:0;max-width:600px}
.guide-hero-stack{position:relative;height:300px}
.guide-hero-stack img{position:absolute;width:150px;height:auto;border-radius:14px;box-shadow:0 14px 34px rgba(0,0,0,.4);left:50%;top:20px}
.guide-hero-stack img:nth-child(1){transform:translateX(-120%) rotate(-8deg);top:36px}
.guide-hero-stack img:nth-child(2){transform:translateX(-50%);z-index:2}
.guide-hero-stack img:nth-child(3){transform:translateX(20%) rotate(8deg);top:36px}
@media(max-width:760px){.guide-hero .wrap{grid-template-columns:1fr}.guide-hero-stack{height:190px;order:-1}.guide-hero-stack img{width:100px}}
.guide-wrap{max-width:860px}
.gi-jump{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 8px}
.gi-jump a{font-size:.85rem;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:99px;padding:5px 12px;color:var(--ink)}
.gi-jump a:hover{border-color:var(--accent)}
.gi-list{list-style:none;padding:0;margin:20px 0 0;counter-reset:none}
.gi{position:relative;display:grid;grid-template-columns:180px 1fr;gap:24px;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:20px;margin:0 0 22px;scroll-margin-top:16px}
.gi-n{position:absolute;top:-14px;left:-10px;width:48px;height:48px;border-radius:50%;background:var(--accent);color:#fff;font-weight:900;font-size:1.35rem;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(255,106,43,.4);z-index:2}
.gi-art{display:block;border-radius:14px;overflow:hidden;background:var(--navy);align-self:start}
.gi-art img{display:block;width:100%;height:auto}
.gi-art .tile{aspect-ratio:2/3}
.gi-body .cat{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700}
.gi-body h2{font-size:1.45rem;margin:2px 0 8px;letter-spacing:-.02em}
.gi-body h2 a{text-decoration:none}
.gi-body p{margin:0 0 10px}
.gi-for span{color:var(--muted)}
.gi-check{background:var(--bg);border-radius:12px;padding:10px 14px;font-size:.92rem}
.gi-check ul{margin:4px 0 0;padding-left:1.1em}
@media(max-width:600px){.gi{grid-template-columns:1fr;gap:14px;padding:16px}.gi-art{max-width:200px}.gi-jump{flex-wrap:nowrap;overflow-x:auto;padding-bottom:6px;margin-right:-20px}.gi-jump a{white-space:nowrap}}
.mylist{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.1);padding:2px 12px;border-radius:99px}
.mylist b{background:var(--accent);color:#fff;font-size:.75rem;min-width:20px;height:20px;border-radius:99px;display:inline-flex;align-items:center;justify-content:center;padding:0 5px}
.mylist b[hidden]{display:none}
.heart{font:inherit;cursor:pointer;display:inline-flex;align-items:center;gap:8px;border:0;color:var(--ink)}
.heart[hidden]{display:none}
.heart svg{fill:transparent;stroke:currentColor;stroke-width:2;transition:transform .2s}
.heart[aria-pressed=true] svg{fill:#e60023;stroke:#e60023;animation:pop .3s ease}
@keyframes pop{50%{transform:scale(1.35)}}
.pinc-art .heart{position:absolute;top:10px;right:10px;width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.95);justify-content:center;box-shadow:0 3px 10px rgba(0,0,0,.2)}
.pinc-art .heart:hover{transform:scale(1.08)}
.heart-lg{background:#fff;border:2px solid var(--line);border-radius:10px;padding:10px 16px;font-weight:700;margin-top:12px}
.heart-lg:hover{border-color:#e60023}
.heart-lg[aria-pressed=true]{border-color:#e60023;color:#b0001b;background:#fff0f2}
.cta-row{display:flex;flex-wrap:wrap;gap:0 12px;align-items:center}
.side .heart-lg{display:flex;width:100%;justify-content:center;margin-top:10px}
.gf-card .row .heart-lg{margin-top:12px}
.toast{position:fixed;left:50%;bottom:22px;transform:translate(-50%,140%);background:var(--navy);color:#fff;padding:12px 16px 12px 18px;border-radius:14px;display:flex;gap:16px;align-items:center;box-shadow:0 12px 30px rgba(0,0,0,.3);z-index:50;transition:transform .3s ease;font-weight:600;font-size:.95rem;max-width:calc(100% - 32px)}
.toast.on{transform:translate(-50%,0)}
.toast a{color:var(--lime);text-decoration:none;white-space:nowrap}
.toast span{white-space:nowrap}
.gl{padding:34px 0 60px}
.gl .wrap{max-width:860px}
.gl-kicker{display:inline-block;background:#e60023;color:#fff;font-weight:700;font-size:.78rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em}
.gl-title{font-size:clamp(1.9rem,5vw,2.8rem);letter-spacing:-.03em;line-height:1.1;margin:10px 0 6px}
.gl-sub{color:var(--muted);margin:0 0 18px;font-size:1.05rem}
.gl-own{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin-bottom:20px}
.gl-own[hidden],.gl-empty[hidden],.gl-theirs[hidden]{display:none}
.gl-name{display:block;font-size:.85rem;color:var(--muted);font-weight:600}
.gl-name input{display:block;width:100%;max-width:320px;margin-top:6px;font:inherit;font-size:1rem;padding:10px 12px;border:2px solid var(--line);border-radius:10px;color:var(--ink)}
.gl-name input:focus{outline:none;border-color:var(--accent)}
.gl-btns{display:flex;flex-wrap:wrap;gap:10px;margin-top:6px}
.gl-btns .btn{font:inherit;font-weight:700;border:0;cursor:pointer}
.btn-ghost-dark{background:#fff;color:var(--ink);box-shadow:inset 0 0 0 2px var(--line)}
.btn-ghost-dark:hover{box-shadow:inset 0 0 0 2px var(--ink)}
.gl-empty{background:var(--card);border:2px dashed var(--line);border-radius:16px;padding:22px}
.gl-empty p{margin:0}
.gl-items{display:grid;gap:14px}
.gl-card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:grid;grid-template-columns:120px 1fr}
.js .gl-card{display:grid}.gl-card[hidden]{display:none}
.gl-art{display:block;background:var(--navy)}.gl-art img{display:block;width:100%;height:auto}.gl-art .tile{height:100%;aspect-ratio:auto}
.gl-info{padding:14px 18px 16px}
.gl-info .cat{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700}
.gl-info h3{margin:2px 0 4px;font-size:1.15rem}.gl-info h3 a{text-decoration:none}
.gl-info p{margin:0;color:var(--muted);font-size:.92rem}
.gl-info .btn{margin-right:10px}
.gl-info .heart-lg{padding:8px 12px;font-size:.88rem}
.gl-theirs{margin-top:24px}
.gl-note{color:var(--muted);font-size:.82rem;margin-top:22px}
@media(max-width:520px){.gl-card{grid-template-columns:92px 1fr}}
.board-head{display:flex;align-items:baseline;justify-content:space-between;gap:8px 24px;flex-wrap:wrap;margin-bottom:18px}
.board-head h2{margin:0}.board-head p{margin:0;color:var(--muted);font-size:.95rem}
.board{display:grid;gap:22px 18px;grid-template-columns:repeat(auto-fill,minmax(200px,1fr))}
@media(max-width:520px){.board{grid-template-columns:1fr 1fr;gap:16px 12px}}
.pinc{min-width:0}
.pinc-art{position:relative;border-radius:18px;overflow:hidden;background:var(--navy);aspect-ratio:2/3;box-shadow:0 1px 2px rgba(15,27,45,.08);transition:transform .2s,box-shadow .2s}
.pinc-art img,.pinc-art .tile{display:block;width:100%;height:100%;object-fit:cover;aspect-ratio:auto}
.pinc-art .tile{font-size:3.4rem}
.pinc:hover .pinc-art{transform:translateY(-3px);box-shadow:0 14px 30px rgba(15,27,45,.18)}
.pinc-over{position:absolute;left:10px;right:10px;bottom:10px;display:flex;justify-content:space-between;gap:8px;transition:opacity .18s,transform .18s}
@media(hover:hover){.pinc-over{opacity:0;transform:translateY(6px)}.pinc:hover .pinc-over,.pinc:focus-within .pinc-over{opacity:1;transform:none}}
.save,.shop{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-weight:800;font-size:.88rem;padding:9px 14px;border-radius:99px;line-height:1;white-space:nowrap}
.save{background:#e60023;color:#fff}.save:hover{background:#c8001e}
.shop{background:#fff;color:var(--ink);margin-left:auto}.shop:hover{background:var(--lime)}
@media(max-width:520px){.pinc-over{left:8px;right:8px;bottom:8px}.pinc-over .save{font-size:0;gap:0;padding:8px}.pinc-over .shop{font-size:.78rem;padding:8px 11px}}
.pinc-body{display:block;text-decoration:none;padding:10px 4px 0}
.pinc-body .cat{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700}
.pinc-body h3{font-size:1rem;line-height:1.25;margin:3px 0 2px}
.pinc-body .when{font-size:.84rem;color:var(--muted)}
.pinc-finder .pinc-art{box-shadow:0 0 0 3px var(--lime)}
.side-art{position:relative;background:var(--navy)}
.side-art img{display:block;width:100%;height:auto}
.side-art .save{position:absolute;right:14px;bottom:14px;box-shadow:0 4px 14px rgba(0,0,0,.25)}
.gf-art{display:block;background:var(--navy)}
.gf-art img{display:block;width:100%;height:100%;object-fit:cover}
@media(max-width:699px){.gf-card.top .gf-art{height:240px;overflow:hidden}.gf-card.top .gf-art img{height:240px;object-position:top}}
.gf-nojs{margin-top:18px}
"""


def layout(title, body, prefix, description="", image="", path=""):
    desc = e(description or cfg["tagline"])
    base = cfg.get("site_url", "").rstrip("/")
    og_image = e(image or f"{base}/assets/sideline-picks-logo-on-navy.png")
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
<meta property="og:site_name" content="{e(cfg['site_name'])}">
<meta property="og:type" content="{'article' if path.startswith('picks/') else 'website'}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{desc}">
{f'<meta property="og:url" content="{e(base)}/{e(path)}">' if base else ''}
<meta property="og:image" content="{og_image}">
<meta name="twitter:card" content="summary_large_image">
{f'<meta name="p:domain_verify" content="{e(cfg["pinterest_domain_verify"])}">' if cfg.get("pinterest_domain_verify") else ''}
</head>
<body>
<div class="disclosure-bar">{DISCLOSURE} Links on this site may earn us a commission at no extra cost to you.</div>
<header class="site"><div class="wrap">
<a class="logo" href="{prefix}index.html"><img src="{prefix}assets/sideline-picks-header.svg" alt="{e(cfg['site_name'])}" height="34"></a>
<nav class="main">
{''.join(f'<a href="{prefix}category/{c["slug"]}.html">{e(c["name"])}</a>' for c in data["categories"])}
<a href="{prefix}about.html">About</a>
<a class="mylist" href="{prefix}list.html"><svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M12 21s-7.5-4.6-9.6-9.2C.9 8.5 2.9 4.5 6.6 4.5c2.1 0 3.6 1.2 4.4 2.5.8-1.3 2.3-2.5 4.4-2.5 3.7 0 5.7 4 4.2 7.3C19.5 16.4 12 21 12 21z"/></svg>My list<b data-list-count hidden></b></a>
</nav>
</div></header>
<main>
{body}
</main>
<footer class="site"><div class="wrap">
<div><a href="{prefix}about.html">About</a><a href="{prefix}disclosure.html">Affiliate disclosure</a><a href="{prefix}privacy.html">Privacy policy</a><a href="{prefix}contact.html">Contact</a>{f'<a href="{e(cfg["pinterest_url"])}" target="_blank" rel="noopener">Pinterest</a>' if cfg.get("pinterest_url") else ''}</div>
<div class="disc">&copy; {year} {e(cfg['site_name'])}. {DISCLOSURE} Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</div>
</div></footer>
<script src="{prefix}site.js" defer></script>
</body>
</html>
"""


def pin_name(slug):
    """The pin design the site shows for this slug: the lifestyle-photo pin when there is one."""
    return f"{slug}--scene" if (ROOT / "pins" / f"{slug}--scene.png").exists() else slug


def thumb(slug):
    """Relative path to the pin's small WebP copy, or '' when the pin hasn't been rendered yet."""
    name = pin_name(slug)
    return f"pins/thumbs/{name}.webp" if (ROOT / "pins" / "thumbs" / f"{name}.webp").exists() else ""


def photo(slug):
    """Relative path to the bare lifestyle photo (no headline), or ''."""
    return f"pins/thumbs/photo-{slug}.webp" if (ROOT / "pins" / "thumbs" / f"photo-{slug}.webp").exists() else ""


def cat_photo(c):
    return next((photo(p["slug"]) for p in data["products"] if p["category"] == c["slug"] and photo(p["slug"])), "")


def pin_image_url(slug):
    base = cfg.get("site_url", "").rstrip("/")
    name = pin_name(slug)
    return f"{base}/pins/{name}.png" if base and (ROOT / "pins" / f"{name}.png").exists() else ""


def save_url(path, slug, text):
    """Pinterest 'Save' link (no Pinterest script needed)."""
    base = cfg.get("site_url", "").rstrip("/")
    q = {"url": f"{base}/{path}?utm_source=pinterest&utm_medium=save",
         "media": pin_image_url(slug), "description": f"{text} #affiliate"}
    return "https://www.pinterest.com/pin/create/button/?" + urllib.parse.urlencode(q)


def art(slug, c, prefix, eager=False):
    """Pin artwork when it exists, else the illustrated emoji tile."""
    t = thumb(slug)
    if t:
        lazy = "" if eager else 'loading="lazy" '
        return f'<img src="{prefix}{t}" width="500" height="750" alt="" {lazy}decoding="async">'
    return f'<div class="tile t-{c["slug"]}" aria-hidden="true">{c["icon"]}</div>'


SAVE_ICON = ('<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-3.6 19.3c-.1-.8-.2-2 0-2.9l1.3-5.4s-.3-.7-.3-1.6c0-1.5.9-2.7 2-2.7.9 0 1.4.7 1.4 1.6 0 1-.6 2.4-.9 3.7-.3 1.1.6 2 1.7 2 2 0 3.5-2.1 3.5-5.2 0-2.7-2-4.6-4.8-4.6-3.3 0-5.2 2.5-5.2 5 0 1 .4 2.1.9 2.7l.1.4-.3 1.4c0 .2-.2.3-.4.2-1.5-.7-2.4-2.8-2.4-4.6 0-3.7 2.7-7.2 7.9-7.2 4.1 0 7.3 3 7.3 6.9 0 4.1-2.6 7.4-6.2 7.4-1.2 0-2.4-.6-2.8-1.4l-.7 2.9c-.3 1-1 2.3-1.5 3.1A10 10 0 1 0 12 2z"/></svg>')


def board_card(p, prefix, order=0):
    c = cats[p["category"]]
    page = f"picks/{p['slug']}.html"
    save = (f'<a class="save" href="{e(save_url(page, p["slug"], p["headline"]))}" target="_blank" rel="noopener" '
            f'aria-label="Save {e(p["name"])} to Pinterest">{SAVE_ICON}Save</a>') if pin_image_url(p["slug"]) else ""
    tags = " ".join(s["key"] for s in data.get("seasons", []) if boosted(p, s))
    return (f'<div class="pinc" data-seasons="{tags}" {shop_attrs(p, order)}><div class="pinc-art"><a href="{prefix}{page}" tabindex="-1" aria-hidden="true">{art(p["slug"], c, prefix)}</a>{heart(p, label=False)}'
            f'<div class="pinc-over">{save}'
            f'<a class="shop" href="{e(amazon_url(p))}" target="_blank" rel="sponsored nofollow noopener">Amazon &rarr;</a></div></div>'
            f'<a class="pinc-body" href="{prefix}{page}"><span class="cat">{c["icon"]} {e(c["name"])}</span>'
            f'<h3>{e(p["name"])}</h3><span class="when">{e(p["season"])}</span></a></div>')


def finder_card(prefix):
    if not thumb("gift-finder"):
        return ""
    return (f'<div class="pinc pinc-finder"><div class="pinc-art"><a href="{prefix}gift-finder.html" tabindex="-1" aria-hidden="true">'
            f'<img src="{prefix}{thumb("gift-finder")}" width="500" height="750" alt="" decoding="async"></a></div>'
            f'<a class="pinc-body" href="{prefix}gift-finder.html"><span class="cat">🎯 Gift Finder</span>'
            f'<h3>Stuck? Get matched in 3 taps</h3><span class="when">Takes about 10 seconds</span></a></div>')


def board(items, prefix, finder=True, bid=""):
    idattr = f' id="{bid}"' if bid else ""
    return f'<div class="board"{idattr}>{finder_card(prefix) if finder else ""}{"".join(board_card(p, prefix, i) for i, p in enumerate(items))}</div>'


def finder_band(prefix, preset="", text="Shopping for someone else?"):
    q = f"?for={preset}" if preset else ""
    return (f'<div class="finder-band"><div><strong>{e(text)}</strong>'
            f'<span>Answer 3 quick taps and we\'ll match you with the right gift.</span></div>'
            f'<a class="btn btn-lime" href="{prefix}gift-finder.html{q}">Take the 3-tap Gift Finder &rarr;</a></div>')


CAT_FOR = {"home-fitness": "gym", "pickleball": "pickleball", "golf": "golf",
           "gear-and-gifts": "everyday", "winter-sports": "winter", "running": "running",
           "team-sports": "team", "outdoors": "outdoor"}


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
        ("running", "🏃", "Runner", "Road miles, trails and race days"),
        ("team", "🏀", "Team-sport athlete", "Basketball, soccer, football, baseball"),
        ("winter", "❄️", "Skier or cold-weather fan", "Slopes, stands and sidelines"),
        ("outdoor", "🥾", "Hiker or camper", "Trails, campsites and road trips"),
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


def finder_icon(key, v, em):
    """Round lifestyle photo for the "who" answers when a matching product has one, else the emoji."""
    if key == "for":
        fors = [((p.get("finder") or {}).get("for") or [], p) for p in data["products"] if photo(p["slug"])]
        ranked = sorted(((f.index(v), i) for i, (f, p) in enumerate(fors) if v in f))
        ph = photo(fors[ranked[0][1]][1]["slug"]) if ranked else ""
        if ph:
            return f'<img class="em-photo" src="{ph}" alt="" width="52" height="52" loading="lazy" decoding="async">'
    return f'<span class="em" aria-hidden="true">{em}</span>'


def finder_page():
    steps = ""
    for i, (key, q, sub, opts) in enumerate(FINDER_QS):
        btns = "".join(
            f'<button type="button" class="gf-opt" data-k="{key}" data-v="{v}" data-label="{e(label)}">'
            f'{finder_icon(key, v, em)}<span>{e(label)}<small>{e(hint)}</small></span></button>'
            for v, em, label, hint in opts)
        steps += (f'<div class="gf-step{" on" if i == 0 else ""}"><div class="kicker" style="display:inline-block;background:var(--lime);color:var(--navy);font-weight:700;font-size:.78rem;padding:4px 10px;border-radius:99px;text-transform:uppercase;letter-spacing:.06em">Question {i + 1} of 3</div>'
                  f'<h1 class="gf-q">{e(q)}</h1><p class="gf-sub">{e(sub)}</p><div class="gf-opts">{btns}</div></div>')
    cards = ""
    for i, p in enumerate(products):
        c = cats[p["category"]]
        t = finder_tags(p)
        cards += (f'<div class="gf-card" data-order="{len(products) - i}" data-size-label="{e(SIZE_LABEL[t["size"]])}" '
                  f'data-tags="{e(json.dumps(t))}">'
                  f'<a class="gf-art" href="picks/{p["slug"]}.html" tabindex="-1" aria-hidden="true">{art(p["slug"], c, "")}</a>'
                  f'<div class="info"><span class="why">{e(SIZE_LABEL[t["size"]])}</span>'
                  f'<h3>{e(p["name"])}</h3><p>{e(p["who"][0])}. {e(p["season"])}.</p>'
                  f'<div class="row">{cta(p, "See it on Amazon")}{heart(p, off="Add to list", on="On your list")}</div>'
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


SITE_JS = r"""
(function(){
var KEY='sp-list',MAX=30;
function load(){try{var v=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(v)?v.filter(function(s){return typeof s==='string';}):[];}catch(e){return [];}}
function store(l){try{localStorage.setItem(KEY,JSON.stringify(l.slice(0,MAX)));}catch(e){}}
var list=load(),base=(document.querySelector('a.mylist')||{}).getAttribute?document.querySelector('a.mylist').getAttribute('href'):'list.html';
function paint(){
 [].forEach.call(document.querySelectorAll('[data-list-count]'),function(b){b.textContent=list.length||'';b.hidden=!list.length;});
 [].forEach.call(document.querySelectorAll('.heart'),function(h){var on=list.indexOf(h.dataset.slug)>-1;h.setAttribute('aria-pressed',on);
  var t=h.querySelector('.ht');if(t)t.textContent=on?(h.dataset.on||'On your list'):(h.dataset.off||'Add to gift list');});
}
var toast;function say(msg){if(!toast){toast=document.createElement('div');toast.className='toast';toast.setAttribute('role','status');document.body.appendChild(toast);}
 toast.innerHTML='';var s=document.createElement('span');s.textContent=msg;toast.appendChild(s);
 var a=document.createElement('a');a.href=base;a.textContent='View list →';toast.appendChild(a);
 toast.classList.add('on');clearTimeout(toast._t);toast._t=setTimeout(function(){toast.classList.remove('on');},3200);}
document.addEventListener('click',function(ev){var h=ev.target.closest('.heart');if(!h)return;ev.preventDefault();
 var i=list.indexOf(h.dataset.slug);if(i>-1){list.splice(i,1);}else{list.unshift(h.dataset.slug);say('Added to your gift list');}
 store(list);paint();document.dispatchEvent(new CustomEvent('sp-list'));});
window.addEventListener('storage',function(e){if(e.key===KEY){list=load();paint();document.dispatchEvent(new CustomEvent('sp-list'));}});
window.spList={get:function(){return list.slice();},set:function(l){list=l.slice(0,MAX);store(list);paint();}};
if(!document.querySelector('.is-shared'))[].forEach.call(document.querySelectorAll('.heart'),function(h){h.hidden=false;});
paint();
})();
"""

LIST_JS = r"""
document.addEventListener('DOMContentLoaded',function(){
var root=document.getElementById('gl');if(!root)return;
document.documentElement.classList.add('js');
var q=new URLSearchParams(location.search),shared=q.has('p');
var cards={};[].forEach.call(root.querySelectorAll('.gl-card'),function(c){cards[c.dataset.slug]=c;});
var wrap=root.querySelector('.gl-items'),title=root.querySelector('.gl-title'),sub=root.querySelector('.gl-sub');
var nameIn=root.querySelector('#gl-name'),own=root.querySelector('.gl-own'),theirs=root.querySelector('.gl-theirs'),empty=root.querySelector('.gl-empty');
function clean(s){return (s||'').replace(/[\u0000-\u001f<>]/g,'').trim().slice(0,30);}
function show(slugs){var n=0;Object.keys(cards).forEach(function(k){cards[k].hidden=true;});
 slugs.forEach(function(s){if(cards[s]){cards[s].hidden=false;wrap.appendChild(cards[s]);n++;}});return n;}
function link(){var nm=clean(nameIn.value);var u=new URL(location.pathname,location.origin);
 u.searchParams.set('p',spList.get().join(','));if(nm)u.searchParams.set('n',nm);return u.toString();}
function msg(){var nm=clean(nameIn.value);return (nm?nm+"'s":'My')+' gift list (sports gear I\'d actually use): ';}
function mine(){var n=show(spList.get());empty.hidden=n>0;own.hidden=n===0;
 title.textContent='Your gift list';sub.textContent=n?n+(n===1?' pick':' picks')+' saved. Send it to whoever is shopping for you.':'';
 var u=link(),t=msg();root.querySelector('.gl-sms').href='sms:?&body='+encodeURIComponent(t+u);
 root.querySelector('.gl-mail').href='mailto:?subject='+encodeURIComponent(t.replace(/: $/,''))+'&body='+encodeURIComponent(t+'\n\n'+u);}
if(shared){
 var nm=clean(q.get('n')),slugs=(q.get('p')||'').split(',').map(function(s){return s.trim();}).filter(Boolean);
 var n=show(slugs);theirs.hidden=false;root.classList.add('is-shared');
 title.textContent=nm?nm+"'s gift list":'A gift list for you';
 sub.textContent=n?(nm||'They')+' picked '+(n===1?'this':'these')+' out. Tap any gift to see it on Amazon.':'This list is empty.';
 [].forEach.call(root.querySelectorAll('.heart'),function(h){h.hidden=true;});
}else{
 try{nameIn.value=localStorage.getItem('sp-name')||'';}catch(e){}
 nameIn.addEventListener('input',function(){try{localStorage.setItem('sp-name',clean(nameIn.value));}catch(e){}mine();});
 document.addEventListener('sp-list',mine);
 root.addEventListener('click',function(ev){var b=ev.target.closest('.gl-share');if(!b)return;var u=link();
  if(navigator.share){navigator.share({title:document.title,text:msg(),url:u}).catch(function(){});}
  else if(navigator.clipboard){navigator.clipboard.writeText(u).then(function(){b.textContent='Link copied ✓';});}});
 root.querySelector('.gl-copy').addEventListener('click',function(){var b=this;
  if(navigator.clipboard)navigator.clipboard.writeText(link()).then(function(){b.textContent='Copied ✓';setTimeout(function(){b.textContent='Copy link';},2000);});});
 mine();
}
});
"""

HEART_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.5 2.9 4.5 6.6 4.5c2.1 0 3.6 1.2 4.4 2.5.8-1.3 2.3-2.5 4.4-2.5 3.7 0 5.7 4 4.2 7.3C19.5 16.4 12 21 12 21z"/></svg>')


def heart(p, label=True, off="Add to gift list", on="On your list"):
    text = f'<span class="ht">{e(off)}</span>' if label else ""
    return (f'<button type="button" class="heart{" heart-lg" if label else ""}" data-slug="{p["slug"]}" data-off="{e(off)}" data-on="{e(on)}" '
            f'aria-pressed="false" aria-label="Save {e(p["name"])} to your gift list" hidden>{HEART_SVG}{text}</button>')


def list_page():
    cards = ""
    for p in products:
        c = cats[p["category"]]
        cards += (f'<div class="gl-card" data-slug="{p["slug"]}"><a class="gl-art" href="picks/{p["slug"]}.html" tabindex="-1" aria-hidden="true">{art(p["slug"], c, "")}</a>'
                  f'<div class="gl-info"><span class="cat">{c["icon"]} {e(c["name"])}</span><h3><a href="picks/{p["slug"]}.html">{e(p["name"])}</a></h3>'
                  f'<p>{e(p["who"][0])}.</p>{cta(p, "See it on Amazon")}'
                  f'{heart(p, off="Remove", on="Remove")}</div></div>')
    return f"""
<div class="gl" id="gl"><div class="wrap">
<div class="gl-head"><span class="kicker gl-kicker">Drop a hint</span>
<h1 class="gl-title">Gift lists</h1><p class="gl-sub">Tap the heart on any pick to build a list, then text it to whoever is shopping for you.</p></div>
<div class="gl-own" hidden>
<label class="gl-name"><span>Your name, shown on the shared list</span><input id="gl-name" type="text" maxlength="30" placeholder="e.g. Sam" autocomplete="given-name"></label>
<div class="gl-btns"><a class="btn btn-lime gl-sms" href="#">Text my list</a><a class="btn btn-ghost-dark gl-mail" href="#">Email it</a>
<button type="button" class="btn btn-ghost-dark gl-copy">Copy link</button><button type="button" class="btn btn-ghost-dark gl-share">Share&hellip;</button></div>
</div>
<div class="gl-empty" hidden><p><strong>Your list is empty.</strong> Tap the &#9825; on any pick to add it here, or let the Gift Finder pick for you.</p>
<div class="gl-btns"><a class="btn" href="gift-finder.html">Take the 3-tap Gift Finder &rarr;</a><a class="btn btn-ghost-dark" href="index.html#latest">Browse the board</a></div></div>
<div class="gl-items">{cards}</div>
<div class="gl-theirs" hidden><div class="finder-band"><div><strong>Want your own list?</strong><span>Tap the heart on anything you'd love, then send it to family.</span></div>
<a class="btn btn-lime" href="index.html#latest">Start my list &rarr;</a></div></div>
<p class="gl-note">{DISCLOSURE} Paid links. Prices and availability are shown on Amazon and may change. Your list is kept in this browser only, and the link you send holds the picks.</p>
<noscript><p><strong>Turn on JavaScript to build and share a list.</strong> Every pick is shown below.</p><style>.gl-card{{display:grid !important}}</style></noscript>
</div></div>
<script>{LIST_JS}</script>
"""


GUIDES = data.get("guides", [])
GUIDE_MAX = 20  # a guide lists at most this many picks


def guide_items(g):
    """Products matching a guide's filter, e.g. {"size": "small"} or {"for": "golf"}."""
    out = []
    for p in products:
        t = finder_tags(p)
        ok = all((v in t[k]) if isinstance(t[k], list) else (t[k] == v) for k, v in g["filter"].items())
        if ok:
            out.append(p)
    if "for" in g["filter"]:  # picks made for that person first, crossover picks after
        out.sort(key=lambda p: finder_tags(p)["for"][0] != g["filter"]["for"])
        return out[:GUIDE_MAX]
    if len(out) <= GUIDE_MAX:
        return out
    # Long lists: take picks round-robin across sports, so the guide stays a readable mix.
    by_cat = {}
    for p in out:
        by_cat.setdefault(p["category"], []).append(p)
    mixed = []
    while len(mixed) < GUIDE_MAX:
        for c in list(by_cat):
            if by_cat[c] and len(mixed) < GUIDE_MAX:
                mixed.append(by_cat[c].pop(0))
    return mixed


def guide_title(g):
    return g["title"].replace("{n}", str(len(guide_items(g))))


def guide_card(g, prefix):
    items = guide_items(g)
    stack = "".join(f'<img src="{prefix}{thumb(p["slug"])}" width="500" height="750" alt="" loading="lazy" decoding="async">'
                    for p in items[:3] if thumb(p["slug"]))
    return (f'<a class="guide-card" href="{prefix}guides/{g["slug"]}.html"><div class="guide-stack" aria-hidden="true">{stack}</div>'
            f'<div class="guide-meta"><span class="guide-n">{len(items)} picks</span><h3>{e(guide_title(g))}</h3>'
            f'<span class="guide-go">Read the guide &rarr;</span></div></a>')


def guides_row(prefix, skip=""):
    cards = "".join(guide_card(g, prefix) for g in GUIDES if g["slug"] != skip and len(guide_items(g)) >= 3)
    return f'<div class="guides">{cards}</div>' if cards else ""


def guide_page(g):
    items = guide_items(g)
    prefix = "../"
    stack = "".join(f'<img src="{prefix}{thumb(p["slug"])}" width="500" height="750" alt="" decoding="async">'
                    for p in items[:3] if thumb(p["slug"]))
    entries = ""
    for i, p in enumerate(items, 1):
        c = cats[p["category"]]
        why = p["summary"].split(". ")[0].rstrip(".") + "."
        checks = "".join(f"<li>{e(x)}</li>" for x in p["look_for"][:2])
        entries += f"""
<li class="gi" id="{p['slug']}">
<div class="gi-n" aria-hidden="true">{i}</div>
<a class="gi-art" href="{prefix}picks/{p['slug']}.html" tabindex="-1" aria-hidden="true">{art(p['slug'], c, prefix)}</a>
<div class="gi-body">
<span class="cat">{c['icon']} {e(c['name'])}</span>
<h2><a href="{prefix}picks/{p['slug']}.html">{e(p['name'])}</a></h2>
<p class="gi-for"><strong>Perfect for:</strong> {e(p['who'][0].rstrip('.'))}. <span>{e(p['season'])}.</span></p>
<p>{e(why)}</p>
<div class="gi-check"><strong>Check before you buy</strong><ul>{checks}</ul></div>
<div class="cta-row">{cta(p, 'See it on Amazon')}{heart(p, off='Add to gift list', on='On your gift list')}</div>
</div></li>"""
    jump = "".join(f'<a href="#{p["slug"]}">{i}. {e(p["name"])}</a>' for i, p in enumerate(items, 1))
    return f"""
<div class="guide-hero"><div class="wrap">
<div class="guide-hero-text">
<div class="crumbs" style="padding:0 0 14px"><a href="../index.html">Home</a> / Gift guides</div>
<span class="kicker">Gift guide &middot; Updated {e(cfg['updated'])}</span>
<h1>{e(guide_title(g))}</h1>
<p>{e(g['intro'])}</p>
</div>
<div class="guide-hero-stack" aria-hidden="true">{stack}</div>
</div></div>
<div class="wrap guide-wrap">
<div class="callout">{DISCLOSURE} If you buy through the links in this guide, we may earn a small commission at no extra cost to you. Prices and availability are shown on Amazon and may change.</div>
<nav class="gi-jump" aria-label="In this guide">{jump}</nav>
<ol class="gi-list">{entries}</ol>
<section style="padding:8px 0 0">{finder_band(prefix, '', 'Still not sure?')}</section>
<section style="padding-bottom:56px"><h2>More gift guides</h2>{guides_row(prefix, g['slug'])}</section>
</div>
"""


SEASONS = data.get("seasons", [])


def boosted(p, s):
    b = s.get("boost", {})
    season = p["season"].lower()
    return p["category"] in b.get("categories", []) or any(w in season for w in b.get("season_words", []))


def season_for(day):
    md = day.strftime("%m-%d")
    for s in SEASONS:
        a, b = s["start"], s["end"]
        if (a <= md <= b) if a <= b else (md >= a or md <= b):
            return s
    return SEASONS[0] if SEASONS else None


def season_heroes():
    """One hero per season, all in the page. JS shows the one for today's date, so the storefront
    changes on its own without a redeploy. The build date picks the one shown without JavaScript."""
    import datetime
    now = season_for(datetime.date.today())
    out = ""
    for s in SEASONS:
        feat = [p for f in s.get("featured", []) for p in products if p["slug"] == f and thumb(f)]
        picks = (feat + [p for p in reversed(products) if boosted(p, s) and thumb(p["slug"]) and p not in feat])[:3]
        stack = "".join(f'<a href="picks/{p["slug"]}.html" tabindex="-1"><img src="{thumb(p["slug"])}" width="500" height="750" alt="" decoding="async"></a>'
                        for p in picks)
        count = (f'<div class="sh-count" data-countdown="{s["countdown"]}" hidden><b>–</b><span>days until<br>Christmas</span></div>'
                 if s.get("countdown") else "")
        cta2 = f'<a class="btn btn-ghost" href="{e(s["cta2"][1])}">{e(s["cta2"][0])}</a>' if s.get("cta2") else ""
        out += f"""<div class="sh sh-{s['key']}" data-start="{s['start']}" data-end="{s['end']}"{'' if s is now else ' hidden'}><div class="wrap">
<div class="sh-text"><span class="kicker">{e(s['kicker'])}</span>
<h1>{e(s['headline'])}</h1><p>{e(s['sub'])}</p>
<div class="ctas"><a class="btn btn-lime" href="{e(s['cta'][1])}">{e(s['cta'][0])} &rarr;</a>{cta2}</div></div>
<div class="sh-art" aria-hidden="true">{count}<div class="sh-stack">{stack}</div></div>
</div></div>"""
    return out


SEASON_JS = r"""
(function(){
var hs=[].slice.call(document.querySelectorAll('.sh'));if(!hs.length)return;
var d=new Date(),md=('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2);
function inR(a,b){return a<=b?(md>=a&&md<=b):(md>=a||md<=b);}
var cur=hs.filter(function(h){return inR(h.dataset.start,h.dataset.end);})[0]||hs[0];
hs.forEach(function(h){h.hidden=h!==cur;});
var c=cur.querySelector('[data-countdown]');
if(c){var p=c.dataset.countdown.split('-'),t=new Date(d.getFullYear(),+p[0]-1,+p[1]),t0=new Date(d.getFullYear(),d.getMonth(),d.getDate());
 var n=Math.round((t-t0)/864e5);if(n>0){c.querySelector('b').textContent=n;if(n===1)c.querySelector('span').innerHTML='day until<br>Christmas';c.hidden=false;}}
var key=cur.className.match(/sh-(\w+)/)[1],board=document.querySelector('#latest .board');
if(board){var cards=[].slice.call(board.children),fixed=cards.filter(function(x){return !x.dataset.seasons;});
 var on=cards.filter(function(x){return x.dataset.seasons&&x.dataset.seasons.split(' ').indexOf(key)>-1;}),off=cards.filter(function(x){return x.dataset.seasons!==undefined&&on.indexOf(x)<0;});
 on.forEach(function(x){x.classList.add('in-season');});
 fixed.concat(on,off).forEach(function(x){board.appendChild(x);});}
})();
"""


# ---- Shopper details: key specs, fit, who should skip it, comparisons and FAQs (details.json) ----
_DETAILS = json.loads((ROOT / "details.json").read_text()) if (ROOT / "details.json").exists() else {}
PDETAILS = _DETAILS.get("products", {})
CDETAILS = _DETAILS.get("categories", {})
by_slug = {p["slug"]: p for p in products}
LEVEL_LABEL = {"new": "Beginner", "regular": "Regular", "serious": "Serious"}
SIZE_ORDER = {"small": 0, "everyday": 1, "big": 2}


def level_text(p):
    lv = finder_tags(p)["level"]
    if len(lv) == 3:
        return "All levels"
    return " to ".join([LEVEL_LABEL[lv[0]], LEVEL_LABEL[lv[-1]]]) if len(lv) > 1 else LEVEL_LABEL[lv[0]]


def size_text(p):
    return SIZE_LABEL.get(finder_tags(p)["size"], "Everyday essential")


def shop_attrs(p, order):
    """Data attributes the listing filters and sorting read."""
    t = finder_tags(p)
    return (f'data-size="{t["size"]}" data-level="{" ".join(t["level"])}" data-cat="{p["category"]}" '
            f'data-name="{e(p["name"].lower())}" data-order="{order}"')


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def faq_block(faqs, heading="Questions shoppers ask"):
    if not faqs:
        return ""
    items = "".join(f'<details class="faq-q"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
    schema = jsonld({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]})
    return f'<h2 id="faq">{e(heading)}</h2><div class="faq">{items}</div>{schema}'


def crumbs_ld(trail):
    base = cfg.get("site_url", "").rstrip("/")
    if not base:
        return ""
    return jsonld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": f"{base}/{u}"} for i, (n, u) in enumerate(trail, 1)]})


def glance(p):
    c = cats[p["category"]]
    rows = [("Best for", p["who"][0]), ("Gift type", size_text(p)), ("Skill level", level_text(p)),
            ("Sport", f'{c["icon"]} {c["name"]}'), ("When to buy", p["season"])]
    return '<dl class="glance">' + "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows) + "</dl>"


def compare_table(rows, prefix, current="", caption=""):
    """rows: list of (product, note). Same columns on product and category pages."""
    head = "<th>Pick</th><th>Best for</th><th>Gift type</th><th>Level</th>" + ("<th>Why pick it</th>" if any(n for _, n in rows) else "<th>When to buy</th>")
    body = ""
    for i, (r, note) in enumerate(rows):
        here = r["slug"] == current
        name = f'<strong>{e(r["name"])}</strong> <span class="cmp-here">This pick</span>' if here else \
            f'<a href="{prefix}picks/{r["slug"]}.html"><strong>{e(r["name"])}</strong></a>'
        last = e(note) if any(n for _, n in rows) else e(r["season"])
        body += (f'<tr {shop_attrs(r, i)}{" class=here" if here else ""}><th scope="row">{name}</th><td>{e(r["who"][0])}</td>'
                 f'<td>{e(size_text(r))}</td><td>{e(level_text(r))}</td><td>{last}</td></tr>')
    cap = f"<caption>{e(caption)}</caption>" if caption else ""
    return f'<div class="cmp-wrap"><table class="cmp">{cap}<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def shop_tools(target, items, sports=False):
    """Filter chips and a sort menu for a board. Works without JS (everything just shows)."""
    def group(key, label, opts):
        btns = "".join(f'<button type="button" class="chip{" on" if v == "" else ""}" data-f="{key}" data-v="{v}" aria-pressed="{"true" if v == "" else "false"}">{e(t)}</button>'
                       for v, t in opts)
        return f'<div class="chips" role="group" aria-label="{e(label)}"><span class="chips-l">{e(label)}</span>{btns}</div>'
    have = {finder_tags(p)["size"] for p in items}
    sizes = [("", "Any")] + [(k, {"small": "Stocking stuffers", "everyday": "Everyday", "big": "Big gifts"}[k]) for k in SIZE_ORDER if k in have]
    out = group("size", "Gift type", sizes)
    out += group("level", "Level", [("", "Any"), ("new", "Beginner"), ("regular", "Regular"), ("serious", "Serious")])
    if sports:
        out += group("cat", "Sport", [("", "All")] + [(c["slug"], c["name"]) for c in data["categories"]])
    sort = ('<label class="sortby"><span>Sort</span><select data-sort>'
            '<option value="order">Our picks</option><option value="name">Name A to Z</option>'
            '<option value="small">Smallest gifts first</option><option value="big">Biggest gifts first</option></select></label>')
    return (f'<div class="shop-tools" data-target="{target}">{out}<div class="tools-foot">{sort}'
            f'<span class="shown" aria-live="polite">{len(items)} picks</span>'
            f'<button type="button" class="reset" hidden>Clear filters</button></div></div>'
            f'<p class="no-match" data-for="{target}" hidden>Nothing matches all of those. <button type="button" class="reset">Clear filters</button></p>')


FILTER_JS = r"""
(function(){
[].forEach.call(document.querySelectorAll('.shop-tools'),function(tools){
 var id=tools.dataset.target,board=document.getElementById(id);if(!board)return;
 var table=document.querySelector('table[data-for="'+id+'"] tbody'),none=document.querySelector('.no-match[data-for="'+id+'"]');
 var cards=[].slice.call(board.querySelectorAll('[data-order]')),rows=table?[].slice.call(table.querySelectorAll('tr')):[];
 cards.forEach(function(c,i){c.dataset.dom=i;});
 var lead=[].slice.call(board.children).filter(function(c){return !c.dataset.order;});
 var st={size:'',level:'',cat:''},sort='order',total=cards.length,shown=tools.querySelector('.shown'),sel=tools.querySelector('[data-sort]');
 var SZ={small:0,everyday:1,big:2};
 function ok(x){return (!st.size||x.dataset.size===st.size)&&(!st.level||x.dataset.level.split(' ').indexOf(st.level)>-1)&&(!st.cat||x.dataset.cat===st.cat);}
 function cmp(a,b){if(sort==='name')return a.dataset.name<b.dataset.name?-1:1;
  if(sort==='small'||sort==='big'){var d=SZ[a.dataset.size]-SZ[b.dataset.size];if(d)return sort==='small'?d:-d;}
  return a.dataset.dom-b.dataset.dom;}
 function apply(push){var n=0,any=st.size||st.level||st.cat;
  cards.slice().sort(cmp).forEach(function(c){var v=ok(c);c.hidden=!v;if(v)n++;board.appendChild(c);});
  lead.forEach(function(c){c.hidden=!!any||sort!=='order';});
  if(table){rows.slice().sort(cmp).forEach(function(r){r.hidden=!ok(r);table.appendChild(r);});}
  shown.textContent=any?n+' of '+total+' picks':total+' picks';
  [].forEach.call(document.querySelectorAll('.reset'),function(b){if(b.closest('.shop-tools')===tools)b.hidden=!any;});
  if(none)none.hidden=n>0;
  [].forEach.call(tools.querySelectorAll('.chip'),function(b){var on=st[b.dataset.f]===b.dataset.v;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on);});
  if(push){try{var q=new URLSearchParams(location.search);['size','level','cat'].forEach(function(k){st[k]?q.set(k,st[k]):q.delete(k);});
   sort!=='order'?q.set('sort',sort):q.delete('sort');var s=q.toString();history.replaceState(null,'',location.pathname+(s?'?'+s:'')+location.hash);}catch(e){}}}
 tools.addEventListener('click',function(ev){var b=ev.target.closest('.chip');if(b){st[b.dataset.f]=b.dataset.v;apply(true);}
  if(ev.target.closest('.reset'))reset();});
 function reset(){st={size:'',level:'',cat:''};apply(true);}
 if(none)none.addEventListener('click',function(ev){if(ev.target.closest('.reset'))reset();});
 sel.addEventListener('change',function(){sort=sel.value;apply(true);});
 var q=new URLSearchParams(location.search);
 ['size','level','cat'].forEach(function(k){var v=q.get(k);if(v&&tools.querySelector('.chip[data-f="'+k+'"][data-v="'+v+'"]'))st[k]=v;});
 if(q.get('sort')&&sel.querySelector('option[value="'+q.get('sort')+'"]')){sort=q.get('sort');sel.value=sort;}
 tools.classList.add('live');apply(false);
});
})();
"""

DETAIL_CSS = """
.post>article,.post>aside{min-width:0}
.glance{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:10px;margin:18px 0 6px;padding:0}
.glance div{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.glance dt{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700}
.glance dd{margin:2px 0 0;font-weight:600;font-size:.93rem;line-height:1.35}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
.jump a{font-size:.85rem;text-decoration:none;background:var(--card);border:1px solid var(--line);border-radius:99px;padding:5px 12px}
.jump a:hover{border-color:var(--accent)}
.post h2{scroll-margin-top:16px}
.specs{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.95rem}
.specs th,.specs td{text-align:left;vertical-align:top;padding:10px 14px;border-bottom:1px solid var(--line)}
.specs tr:last-child th,.specs tr:last-child td{border-bottom:0}
.specs th{width:34%;font-weight:700;background:var(--bg)}
.small-note{font-size:.82rem;color:var(--muted);margin:8px 0 0}
.skip{list-style:none;padding:0 !important}
.skip li{position:relative;padding-left:28px}
.skip li:before{content:"\\2715";position:absolute;left:4px;top:0;color:#c0392b;font-weight:800}
.protip{background:#f3fbe3;border:1px solid #d8efa8;border-radius:12px;padding:12px 16px;margin:22px 0 0}
.protip strong{display:block;font-size:.75rem;text-transform:uppercase;letter-spacing:.07em;color:#3d5a0a}
.cmp-wrap{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:12px;background:var(--card)}
.cmp{width:100%;border-collapse:collapse;font-size:.92rem;min-width:620px}
.cmp caption{text-align:left;padding:10px 14px 0;color:var(--muted);font-size:.85rem}
.cmp th,.cmp td{text-align:left;vertical-align:top;padding:10px 14px;border-bottom:1px solid var(--line)}
.cmp thead th{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);background:var(--bg)}
.cmp tbody tr:last-child th,.cmp tbody tr:last-child td{border-bottom:0}
.cmp tbody th{font-weight:400;min-width:160px}.cmp a{text-decoration:none}.cmp a:hover strong{text-decoration:underline}
.cmp tr.here{background:#fff8f3}.cmp tr[hidden]{display:none}
.cmp-here{display:inline-block;background:var(--accent);color:#fff;font-size:.68rem;font-weight:800;border-radius:99px;padding:1px 7px;margin-left:4px;text-transform:uppercase;letter-spacing:.04em}
.faq{display:grid;gap:10px}
.faq-q{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:0 16px}
.faq-q summary{cursor:pointer;font-weight:700;padding:12px 0;list-style:none;position:relative;padding-right:26px}
.faq-q summary::-webkit-details-marker{display:none}
.faq-q summary:after{content:"+";position:absolute;right:0;top:9px;font-size:1.3rem;color:var(--accent)}
.faq-q[open] summary:after{content:"\\2212"}
.faq-q p{margin:0 0 14px;color:var(--ink)}
.choose{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));margin:0;padding:0;list-style:none}
.choose li{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}
.choose strong{display:block;margin-bottom:2px}
.choose span{color:var(--muted);font-size:.93rem}
.shop-tools{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:12px 14px;margin:0 0 20px;display:none}
.shop-tools.live{display:block}
.chips{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:4px 0}
.chips-l{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700;min-width:74px}
.chip{font:inherit;font-size:.86rem;cursor:pointer;background:var(--bg);border:1px solid var(--line);color:var(--ink);border-radius:99px;padding:5px 12px}
.chip:hover{border-color:var(--ink)}
.chip.on{background:var(--navy);border-color:var(--navy);color:#fff}
.tools-foot{display:flex;flex-wrap:wrap;align-items:center;gap:8px 16px;margin-top:8px;padding-top:10px;border-top:1px solid var(--line)}
.sortby{display:flex;align-items:center;gap:8px;font-size:.86rem}
.sortby span{font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;color:var(--muted);font-weight:700}
.sortby select{font:inherit;font-size:.9rem;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
.shown{color:var(--muted);font-size:.88rem}
.reset,.no-match .reset{font:inherit;font-size:.86rem;background:none;border:0;color:var(--accent);font-weight:700;cursor:pointer;padding:0;margin-left:auto}
.no-match{background:var(--card);border:2px dashed var(--line);border-radius:14px;padding:16px;text-align:center}
.no-match .reset{margin:0 0 0 6px}
.board>[hidden]{display:none}
.cat-count{display:inline-block;margin-top:14px;color:#cdd6e4;font-size:.95rem}
.cat-count b{color:#fff}
@media(max-width:520px){.chips-l{min-width:100%}.glance{grid-template-columns:1fr 1fr}.specs th{width:40%}}
"""


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "style.css").write_text(CSS.strip() + "\n" + DETAIL_CSS.strip() + "\n")
    (OUT / "site.js").write_text(SITE_JS.strip() + "\n" + FILTER_JS.strip() + "\n")
    shutil.copytree(ROOT / "brand" / "out", OUT / "assets")
    if (ROOT / "pins").exists():
        # Publish only the pin images (Pinterest and the site load them). queue.json, the posting
        # schedule, and anything else in pins/ stay private to the repo.
        shutil.copytree(ROOT / "pins", OUT / "pins",
                        ignore=lambda d, names: [n for n in names if not (n.endswith((".png", ".webp")) or n == "thumbs")])

    # Home
    catcards = "".join(
        f'<a class="card catcard" href="category/{c["slug"]}.html">'
        + (f'<div class="tile cat-photo" aria-hidden="true"><img src="{cat_photo(c)}" alt="" loading="lazy" decoding="async"></div>'
           if cat_photo(c) else f'<div class="tile t-{c["slug"]}" aria-hidden="true">{c["icon"]}</div>')
        + f'<div class="body"><h3>{e(c["name"])}</h3><p>{e(c["blurb"])}</p></div></a>' for c in data["categories"])
    home = f"""
{season_heroes()}
<section><div class="wrap"><div class="board-head"><h2>Gift guides</h2><p>Quick lists for the person you're shopping for.</p></div>{guides_row('')}</div></section>
<section style="padding-top:0"><div class="wrap"><h2>Browse by sport</h2><div class="grid">{catcards}</div></div></section>
<section style="padding-top:0" id="latest"><div class="wrap"><div class="board-head"><h2>The board</h2><p>Every pick, Pinterest-style. Filter by sport, gift type or level, tap <b>Save</b> to pin it, or jump straight to Amazon.</p></div>{shop_tools('all-picks', products, sports=True)}{board(list(reversed(products)), '', bid='all-picks')}</div></section>
<script>{SEASON_JS}</script>
<section style="padding-top:0"><div class="wrap"><div class="callout"><strong>How we pick:</strong> we start with what people are searching for right now, look at what's popular and well-reviewed, and explain who each item is for and what to check before you buy. Prices and availability change often, so always confirm the details on Amazon.</div></div></section>
"""
    write("index.html", layout(f"{cfg['site_name']} – {cfg['tagline']}", home, "", path=""))

    # Categories
    for c in data["categories"]:
        items = [p for p in products if p["category"] == c["slug"]]
        cd = CDETAILS.get(c["slug"], {})
        page = f"category/{c['slug']}.html"
        choose = ("<section style=\"padding-bottom:0\"><div class=\"wrap\"><h2>How to choose " + e(cd.get("noun", c["name"].lower() + " gear")) + "</h2><ul class=\"choose\">"
                  + "".join(f"<li><strong>{e(t)}</strong><span>{e(d)}</span></li>" for t, d in cd["choose"])
                  + "</ul></div></section>") if cd.get("choose") else ""
        bid = f"picks-{c['slug']}"
        faq_html = (f'<section style="padding-top:0"><div class="wrap">'
                    f'{faq_block(cd["faq"], c["name"] + " gift questions")}</div></section>') if cd.get("faq") else ""
        table = compare_table([(p, "") for p in items], "../").replace('<table class="cmp">', f'<table class="cmp" data-for="{bid}">', 1)
        body = f"""
<div class="hero" style="padding:44px 0 48px"><div class="wrap">
<span class="kicker">{c['icon']} {e(c['name'])}</span>
<h1>{e(c['name'])} picks</h1><p>{e(cd.get('intro', c['blurb']))}</p>
<span class="cat-count"><b>{len(items)} picks</b> &middot; {sum(finder_tags(p)['size'] == 'small' for p in items)} stocking stuffers &middot; {sum(finder_tags(p)['size'] == 'big' for p in items)} big gifts</span></div></div>
{choose}
<section><div class="wrap"><div class="board-head"><h2>All {e(c['name'].lower())} picks</h2><p>Narrow it down by gift type or how into it they are.</p></div>
{shop_tools(bid, items)}{board(items, '../', bid=bid)}
<div style="margin-top:28px">{finder_band('../', CAT_FOR.get(c['slug'], ''), f"Not sure which {c['name'].lower()} pick fits?")}</div></div></section>
<section style="padding-top:0"><div class="wrap"><h2 id="compare">Compare {e(c['name'].lower())} picks at a glance</h2>
{table}
<p class="small-note">Gift type and level are our guide to who each pick suits. Prices and availability are shown on Amazon and change often.</p></div></section>
{faq_html}
{crumbs_ld([("Home", "index.html"), (c["name"], page)])}
"""
        write(page, layout(f"{c['name']} gear and gift ideas – {cfg['site_name']}", body, "../", cd.get("intro", c["blurb"])[:155],
                           path=page))

    # Products
    for p in products:
        c = cats[p["category"]]
        d = PDETAILS.get(p["slug"], {})
        page = f"picks/{p['slug']}.html"
        side_save = (f'<a class="save" href="{e(save_url(page, p["slug"], p["headline"]))}" '
                     f'target="_blank" rel="noopener">{SAVE_ICON}Save</a>') if pin_image_url(p["slug"]) else ""
        alts = [(by_slug[s_], why) for s_, why in d.get("alts", []) if s_ in by_slug]
        pairs = [by_slug[s_] for s_ in d.get("pairs", []) if s_ in by_slug and s_ != p["slug"]][:3]
        seen = {p["slug"]} | {r["slug"] for r in pairs} | {r["slug"] for r, _ in alts}
        more = [r for r in products if r["category"] == p["category"] and r["slug"] not in seen][:4]
        sections = []
        if d.get("specs"):
            sections.append(("specs", "Key details"))
        if d.get("fit"):
            sections.append(("fit", "Sizing and fit"))
        if d.get("skip"):
            sections.append(("skip", "Who should skip it"))
        if alts:
            sections.append(("compare", "How it compares"))
        if d.get("faq"):
            sections.append(("faq", "FAQ"))
        jump = ('<nav class="jump" aria-label="On this page">' + "".join(f'<a href="#{k}">{e(t)}</a>' for k, t in sections) + "</nav>") if sections else ""
        specs = (f'<h2 id="specs">Key details to compare</h2><table class="specs"><tbody>'
                 + "".join(f'<tr><th scope="row">{e(k)}</th><td>{e(v)}</td></tr>' for k, v in d["specs"])
                 + '</tbody></table><p class="small-note">Typical features for this kind of product. Models and listings vary, so confirm the details on Amazon before you order.</p>') if d.get("specs") else ""
        fit = f'<h2 id="fit">Sizing and fit</h2><p>{e(d["fit"])}</p>' if d.get("fit") else ""
        skip = (f'<h2 id="skip">Who should skip it</h2><ul class="skip">' + "".join(f"<li>{e(x)}</li>" for x in d["skip"]) + "</ul>") if d.get("skip") else ""
        tip = f'<div class="protip"><strong>Pro tip</strong>{e(d["tip"])}</div>' if d.get("tip") else ""
        compare = (f'<h2 id="compare">How it compares</h2><p>Not sure this is the one? Here\'s how it stacks up against similar picks.</p>'
                   + compare_table([(p, "The pick on this page")] + alts, "../", current=p["slug"])) if alts else ""
        body = f"""
<div class="wrap">
<div class="crumbs"><a href="../index.html">Home</a> / <a href="../category/{c['slug']}.html">{e(c['name'])}</a> / {e(p['name'])}</div>
<div class="post">
<article>
<h1>{e(p['headline'])}</h1>
<div class="meta">{e(c['name'])} &middot; Updated {e(cfg['updated'])} &middot; By {e(cfg['owner_name'])}</div>
<div class="callout">{DISCLOSURE} If you buy through the links on this page, we may earn a small commission at no extra cost to you.</div>
<p class="lead">{e(p['summary'])}</p>
{glance(p)}
<div class="cta-row">{cta(p)}{heart(p, off="Add to my gift list", on="On your gift list")}</div>
{jump}
<h2>Who it's for</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in p['who'])}</ul>
{skip}
<h2>What to look for before you buy</h2>
<ul>{''.join(f'<li>{e(x)}</li>' for x in p['look_for'])}</ul>
{specs}
{fit}
{tip}
{compare}
<h2>When to buy</h2>
<p>{e(p['season'])}. Prices and availability on Amazon change often, so check the current listing, reviews and return policy before you order.</p>
{cta(p, 'See options on Amazon')}
{faq_block(d.get('faq'))}
</article>
<aside class="side">
<div class="side-art">{art(p['slug'], c, '../', eager=True)}{side_save}</div>
<div class="inner"><h3>{e(p['name'])}</h3>
<div class="meta" style="margin:0">{e(size_text(p))} &middot; {e(level_text(p))}</div>
{cta(p)}{heart(p, off="Add to my gift list", on="On your gift list")}
<div class="note">Paid link. Price and availability are shown on Amazon and may change.</div></div>
</aside>
</div>
<section style="padding-top:0">{finder_band('../', finder_tags(p)['for'][0], 'Not quite right for them?')}</section>
{f'<section style="padding-top:0"><h2>Goes well with</h2><p class="small-note" style="margin:-12px 0 16px">Bundle one of these for a fuller gift.</p>{board(pairs, "../", finder=False)}</section>' if pairs else ''}
<section style="padding-top:0"><h2>More {e(c['name'].lower())} picks</h2>{board(more or [r for r in products if r['slug'] not in seen][:4], '../', finder=False)}
<p style="margin-top:18px"><a href="../category/{c['slug']}.html#compare">Compare all {e(c['name'].lower())} picks &rarr;</a></p></section>
</div>
{crumbs_ld([("Home", "index.html"), (c["name"], f"category/{c['slug']}.html"), (p["name"], page)])}
"""
        write(page, layout(f"{p['headline']} – {cfg['site_name']}", body, "../", p["summary"][:155],
                           pin_image_url(p["slug"]), page))

    for g in GUIDES:
        if len(guide_items(g)) < 3:
            continue
        write(f"guides/{g['slug']}.html", layout(f"{guide_title(g)} – {cfg['site_name']}", guide_page(g), "../",
                                                 g["intro"][:155], pin_image_url(f"guide-{g['slug']}"), f"guides/{g['slug']}.html"))
    write("list.html", layout(f"My gift list – {cfg['site_name']}", list_page(), "",
                              "Save the sports gifts you'd love and text the list to family."))
    write("gift-finder.html", layout(f"Gift Finder: the right sports gift in 3 taps – {cfg['site_name']}",
                                     finder_page(), "", "Answer 3 quick questions and get matched with sports gifts they'll actually use.",
                                     pin_image_url("gift-finder"), "gift-finder.html"))

    # Static pages
    email = e(cfg["contact_email"])
    pages = {
        "about.html": ("About", f"""
<h1>About {e(cfg['site_name'])}</h1>
<p>{e(cfg['site_name'])} is a sports gear and gift guide. We track what athletes, gym-goers and sports fans are searching for – on Pinterest, Google and Amazon – and turn it into simple, practical recommendations.</p>
<h2>What we cover</h2>
<p>Home fitness, pickleball, golf, running, team sports, winter sports, the outdoors and everyday active-lifestyle gear. Each pick explains who it's for, what to look for before you buy and when it makes the most sense to shop.</p>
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
        urls += [f"guides/{g['slug']}.html" for g in GUIDES if len(guide_items(g)) >= 3]
        sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        sm += "".join(f"  <url><loc>{base}/{u}</loc></url>\n" for u in urls) + "</urlset>\n"
        write("sitemap.xml", sm)
        robots += f"Sitemap: {base}/sitemap.xml\n"
    write("robots.txt", robots)
    print(f"Built {len(products)} product pages, {len(data['categories'])} category pages into {OUT}")


if __name__ == "__main__":
    build()
