#!/usr/bin/env python3
"""Generates one photo-style lifestyle scene per product with OpenAI's image API, saved to
pins/scenes/<slug>.jpg. make_pins.py then turns each scene into a fourth pin design ("scene").

Usage: python3 make_scenes.py [slug ...]      (no slugs = every product without a scene yet)
       python3 make_scenes.py --dry-run       (print the prompts, call nothing)

Needs access to api.openai.com. The key comes from OPENAI_API_KEY, or from a network secret that
the environment's proxy adds to requests for that host. Cost is roughly $0.05-0.20 per image.

Rules baked into every prompt: our own scenes only, no brand names, no logos, no readable text,
no real people's likeness, and nothing that pretends to be an Amazon product photo.
"""
import base64, json, os, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "pins" / "scenes"
data = json.loads((ROOT / "products.json").read_text())

MODEL = "gpt-image-1.5"
SIZE = "1024x1536"  # 2:3, Pinterest's pin shape
QUALITY = "medium"

STYLE = ("Editorial lifestyle photograph, natural light, warm and candid, shallow depth of field, "
         "vertical 2:3 composition with calm empty space in the top third for a headline. "
         "Accents of navy blue, lime green and orange in the setting. "
         "No text, no words, no letters, no logos, no brand marks, no watermarks. "
         "People shown from behind, at a distance or cropped so faces are not the focus.")

SCENES = {
    "adjustable-weighted-vest": "A woman walking briskly on a leafy suburban sidewalk on a crisp morning, wearing a slim black weighted vest over a navy athletic top.",
    "under-desk-walking-pad": "A bright home office with a standing desk and laptop, a slim low-profile walking treadmill pad under the desk, a person in sneakers walking while typing, coffee mug on the desk.",
    "adjustable-dumbbell-set": "A compact home gym corner in an apartment, a pair of adjustable dumbbells with a dial selector on a rubber mat next to a bench, morning light through the window.",
    "resistance-band-set": "Colorful fabric and tube resistance bands neatly laid out on a yoga mat in a living room, a person in the background stretching with one band.",
    "magnetic-rowing-machine": "A sleek indoor rowing machine in a calm, modern living room by a window, towel and water bottle beside it, a person rowing in the soft background.",
    "pickleball-paddle-set": "Two pickleball paddles and a perforated yellow ball resting on an outdoor court bench, a couple laughing on the court in the soft background, golden hour.",
    "outdoor-pickleballs-12-pack": "A close-up of a dozen bright perforated outdoor pickleballs spilling from a mesh bag onto a blue court surface by the net, sunny day.",
    "pickleball-backpack": "A sporty backpack with a pickleball paddle handle sticking out of a side sleeve, resting against a court fence, a player walking onto the court behind it.",
    "cooling-towels-4-pack": "A player draping a damp cooling towel around their neck on a hot sunny pickleball court, other colorful cooling towels folded on the bench.",
    "premium-golf-balls": "Crisp white golf balls on a dewy fairway at sunrise, one ball on a tee in the foreground, a golfer's silhouette in the misty distance.",
    "indoor-putting-green": "An indoor putting mat with a cup and small flag in a cozy den in winter, a golfer lining up a putt in socks, snow visible outside the window.",
    "adjustable-roller-skates": "A child's retro-style roller skates on a sunny sidewalk, the child gliding away in the background, chalk drawings on the pavement.",
    "nike-v5-rnr": "A pair of retro-style everyday running sneakers with no visible logos on a city stoop next to a coffee cup, morning street scene.",
    "owala-freesip-water-bottle": "A colorful insulated water bottle with a flip straw lid on a gym bench next to a towel and headphones, gym softly blurred behind.",
    "under-armour-duffle-bag": "A sturdy sports duffle bag with an end shoe pocket on a locker-room bench, sneakers tucked in the side pocket, no logos visible.",
    "hand-warmers-bulk-pack": "Gloved hands holding a small hand-warmer packet in the stands of a snowy evening football game, stadium lights glowing, breath visible in the cold air.",
    "ski-mug": "A ceramic mug of hot cocoa with steam on the wooden table of a ski lodge, skis and snowy mountains through the window behind.",
}


def prompt(p):
    scene = SCENES.get(p["slug"]) or f"A real-life moment of someone enjoying a {p['name'].lower()}."
    return f"{scene} {STYLE}"


def generate(p):
    body = json.dumps({"model": MODEL, "prompt": prompt(p), "size": SIZE, "quality": QUALITY, "n": 1}).encode()
    headers = {"Content-Type": "application/json"}
    if os.environ.get("OPENAI_API_KEY"):
        headers["Authorization"] = f"Bearer {os.environ['OPENAI_API_KEY']}"
    req = urllib.request.Request("https://api.openai.com/v1/images/generations", data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=300) as r:
        out = json.load(r)
    raw = base64.b64decode(out["data"][0]["b64_json"])
    OUT.mkdir(parents=True, exist_ok=True)
    png = OUT / f"{p['slug']}.png"
    png.write_bytes(raw)
    try:  # store as a smaller JPEG when Pillow is available
        from PIL import Image
        Image.open(png).convert("RGB").save(OUT / f"{p['slug']}.jpg", "JPEG", quality=86, optimize=True)
        png.unlink()
    except ImportError:
        pass


def main(args):
    dry = "--dry-run" in args
    slugs = [a for a in args if not a.startswith("--")]
    todo = [p for p in data["products"]
            if (p["slug"] in slugs if slugs else not any((OUT / f"{p['slug']}{x}").exists() for x in (".jpg", ".png")))]
    for p in todo:
        if dry:
            print(f"{p['slug']}: {prompt(p)}\n")
            continue
        print(f"generating {p['slug']} ...", flush=True)
        generate(p)
    print(f"{'would generate' if dry else 'generated'} {len(todo)} scenes")


if __name__ == "__main__":
    main(sys.argv[1:])
