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
    "mini-massage-gun": "A compact handheld percussion massager resting on a folded gym towel on a locker-room bench, a person stretching their calf in the soft background.",
    "heated-vest": "A person from behind on a snowy evening sideline at a youth soccer game wearing a slim black insulated vest over a hoodie, stadium lights glowing.",
    "golf-rangefinder": "A golfer holding a compact rangefinder up to their eye on a sunny fairway, flagstick far in the distance, viewed from the side, face partly hidden.",
    "weighted-jump-rope": "A weighted jump rope with foam handles coiled on a rubber gym floor in a garage gym, a person jumping rope in the blurred background, morning light.",
    "pickleball-overgrips": "Colorful rolls of paddle overgrip tape next to a pickleball paddle on a courtside bench, sunny outdoor court behind.",
    "concept2-rowerg": "A sleek black air rowing machine in a bright, minimalist home gym, a person mid-stroke in the soft background, sunlight across a wood floor.",
    "trx-suspension-trainer": "Black and yellow suspension training straps hanging from a door frame in a sunny apartment, a person leaning back into a row, plants and a window behind.",
    "adjustable-kettlebell": "An adjustable black kettlebell with a dial on a rubber gym mat in a garage gym, a person in the background mid kettlebell swing, morning light.",
    "foam-roller": "A bright orange textured foam roller on a yoga mat in a calm living room, a person stretching their legs in the background, evening lamp light.",
    "thick-yoga-mat": "A thick lime-green yoga mat unrolled on a hardwood floor by a sunny window, a person in a stretch pose softly blurred, a water bottle nearby.",
    "doorway-pull-up-bar": "A black pull-up bar hooked on a white doorway in a bright hallway, a person hanging from it mid pull-up, viewed from behind.",
    "adjustable-weight-bench": "An adjustable black weight bench at an incline next to a pair of dumbbells in a garage gym, warm light, a person setting up in the background.",
    "ab-roller-wheel": "A small ab roller wheel and a foam knee pad on a living room rug, a person kneeling in the background, cozy winter morning light.",
    "rucking-backpack": "A person walking away on a misty park trail at dawn wearing a rugged black weighted backpack, fallen leaves on the path.",
    "joola-perseus-paddle": "A sleek carbon-fiber pickleball paddle leaning against a court net post at golden hour, a yellow ball resting nearby, players blurred in the background.",
    "pickleball-court-shoes": "A pair of white and navy court shoes with no logos on a blue pickleball court near the kitchen line, a paddle and ball beside them, bright sun.",
    "portable-pickleball-net": "A portable pickleball net set up on a suburban driveway, a family playing with paddles, chalk court lines, late afternoon sun.",
    "pickleball-ball-holder": "A small clip-on pickleball holder with a bright ball attached to the waistband of athletic shorts, sunny court in the background.",
    "pickleball-eyewear": "Sporty wraparound protective glasses resting on a pickleball paddle on a courtside bench, bright sunny day, net in soft focus.",
    "indoor-pickleballs": "Bright orange indoor pickleballs with large holes scattered on a polished wooden gym floor near a court line, warm gym lights above.",
    "golf-chipping-net": "A pop-up golf chipping net on a frosty backyard lawn, a golfer chipping a ball toward it, a few white balls in the grass, crisp winter morning.",
    "golf-swing-trainer": "A golfer warming up with a flexible orange-headed swing trainer on a quiet driving range at sunrise, golf bag standing nearby.",
    "garmin-approach-r10": "A small black launch monitor on a tripod behind a golf ball on a range mat, a golfer mid-swing, phone screen glowing, evening driving range lights.",
    "magnetic-golf-towel": "A navy waffle-weave golf towel stuck to the metal frame of a golf cart by a magnet, sunny fairway and flagstick in the background.",
    "golf-trunk-organizer": "An open car trunk in a golf course parking lot with a neat two-compartment organizer holding golf shoes, balls and a glove, golf bag beside it.",
    "golf-gps-watch": "A golfer's wrist with a sporty GPS watch showing a green map graphic with no text, golf club in hand, fairway at golden hour behind.",
    "golf-divot-tool": "A sleek metal divot repair tool and magnetic ball marker resting on a putting green beside a golf ball, soft morning dew.",
    "golf-headcovers": "A fluffy plush animal headcover on a driver sticking out of a golf bag at a sunny first tee, other clubs alongside.",
    "fitness-tracker": "A slim black fitness band on the wrist of a person tying their sneakers on a front step at sunrise, a coffee mug nearby.",
    "oofos-recovery-slides": "A pair of chunky soft-foam recovery slides on a locker-room floor next to running shoes and a towel, warm afternoon light.",
    "insulated-tumbler-40-oz": "A pastel 40 ounce insulated tumbler with handle and straw in a car cup holder at a youth soccer field, kids playing in the background.",
    "liquid-iv-hydration": "A few colorful electrolyte drink packets beside a sweating water bottle on a gym bench, a towel and earbuds nearby.",
    "sneaker-balls": "Colorful little deodorizer balls tucked into a pair of well-worn sneakers on a mudroom bench, a sports bag beside them.",
    "leg-compression-massager": "A person relaxing on a couch wearing inflatable air compression leg sleeves, a cozy blanket, mug of tea, evening lamp light, face out of frame.",
    "running-belt-bag": "A person walking a dog on a city sidewalk wearing a compact crossbody belt bag, autumn trees, viewed from behind.",
    "sports-trivia-book": "A paperback trivia book open on a coffee table during a family game night, snacks and a football on the couch, warm lamp light.",
    "ski-goggles": "Frameless ski goggles with a mirrored lens resting on fresh snow, skiers on a sunny mountain slope in the blurred background.",
    "heated-socks": "A pair of warm wool socks with small battery packs at the cuff on a cozy cabin rug by a fireplace, ski boots nearby, snow outside the window.",
    "merino-base-layer": "A person in a fitted gray wool base layer zipping up a jacket in a ski lodge locker area, skis leaning nearby, warm wooden interior.",
    "heated-gloves": "Gloved hands holding a ski pole on a chairlift above snowy pines, the black gloves glowing faintly warm, sunny blue sky.",
    "fleece-neck-gaiter": "A person on a snowy trail with a navy fleece neck gaiter pulled up over the nose, frost on the fabric, pine trees behind, viewed from the side.",
    "boot-dryer": "A pair of ski boots upside down on a compact boot dryer in a cozy mudroom, gloves drying beside them, snow visible through the door window.",
    "stadium-seat": "A padded folding stadium seat with a back clipped onto metal bleachers at a high school football game under evening lights, a thermos beside it.",
    "garmin-forerunner-165": "A runner's wrist with a sleek GPS sports watch with a blank glowing screen, mid-stride on a frosty park path at sunrise.",
    "shokz-openrun": "A runner from behind on a city street at dawn wearing slim open-ear headphones that wrap behind the head, streetlights fading.",
    "spibelt-running-belt": "A slim running belt around a runner's waist with a phone tucked inside, on a sunny lakeside path, viewed from the side.",
    "goodr-sunglasses": "Bright colorful sport sunglasses resting on running shoes on a sunny boardwalk, the ocean blurred in the background.",
    "reflective-running-vest": "A runner from behind at dusk on a quiet suburban road wearing a glowing light-up vest in multiple colors, streetlights coming on.",
    "energy-gels": "A handful of colorful energy gel packets spilling out of a runner's jacket pocket on a trail bench, frosty morning, running shoes nearby.",
    "running-socks": "A neat stack of colorful running socks next to running shoes on a wooden bench, morning light, a race bib pinned on a board behind.",
    "body-glide-anti-chafe": "A small stick of anti-chafe balm on a running jacket next to a race bib and safety pins, morning light on a kitchen counter.",
    "microspikes-traction": "A runner's shoe with a rubber traction harness and small metal spikes gripping an icy snow-covered trail, pine trees in the background.",
    "wilson-evolution-basketball": "A classic brown composite leather basketball resting on a glossy hardwood gym floor at the free-throw line, gym lights and bleachers blurred behind.",
    "over-the-door-basketball-hoop": "A mini basketball hoop hanging over a kid's bedroom door, a small orange ball dropping through the net, cozy bedroom with posters with no readable text.",
    "light-up-basketball": "A glowing LED basketball swishing through a driveway hoop at night, snow-dusted lawn and warm house lights in the background.",
    "soccer-ball-size-5": "A white and orange soccer ball on a frosty grass field at sunrise, goal net softly blurred in the background, no logos.",
    "pop-up-soccer-goals": "Two pop-up soccer goals set up on a green backyard lawn, kids playing a small game, a parent cheering, late afternoon sun.",
    "wilson-nfl-football": "A brown leather football with white laces resting on a frosty backyard lawn in front of a wooden fence, autumn leaves around, no logos.",
    "baseball-hitting-net": "A black portable hitting net with a batting tee in a backyard, a young player from behind swinging a bat, baseballs scattered on the grass, golden hour.",
    "agility-ladder-set": "A yellow agility ladder and orange cones laid out on a backyard lawn, a young athlete doing quick footwork drills, viewed from behind, sunny day.",
    "baseball-glove-care-kit": "A worn leather baseball glove with a ball in the pocket next to a small tin of conditioner and a cloth on a wooden bench, warm light.",
    "trekking-poles": "A hiker from behind on a rocky mountain trail using two lightweight trekking poles, autumn valley view below, morning mist.",
    "rechargeable-headlamp": "A person from behind wearing a headlamp at a dusky campsite, a tent and glowing campfire nearby, pine trees and early stars.",
    "eno-hammock": "A colorful camping hammock strung between two pines beside a calm lake, a person reading in it, golden hour light.",
    "lifestraw-water-filter": "A hiker kneeling beside a clear mountain stream sipping through a slim blue personal water filter straw, mossy rocks and ferns around.",
    "portable-camp-chair": "A navy folding camp chair on the grass at a youth soccer game sideline, a water bottle in the cup holder, kids playing in the background.",
    "darn-tough-hiking-socks": "A pair of thick wool hiking socks on feet propped up by a cabin woodstove, hiking boots drying nearby, snowy forest through the window.",
    "pilates-bar-kit": "A woman from behind on a mat in a bright, airy living room doing a standing row with a slim pilates bar and resistance cords looped under her feet, plants and morning light.",
    "vibration-plate": "A low, wide vibration plate exercise platform on a living room rug, a person from the knees down standing on it in sneakers, a resistance band and water bottle beside it, soft daylight.",
    "wearable-ankle-weights": "Colorful slim bracelet-style ankle weights on the ankles of someone walking on a sunny sidewalk in white sneakers, cropped at the knees, a matching pair resting on a yoga mat inset nearby.",
    "snowshoes": "A hiker from behind snowshoeing on a quiet forest trail through fresh deep snow, two poles, pine trees heavy with snow, soft winter sunlight.",
    "mini-stepper": "A compact black mini stepper on a living room rug in front of a sofa, a person from the knees down stepping on it in sneakers, a resistance band and a mug on the coffee table, cozy evening light.",
    "inflatable-snow-tube": "A big round inflatable snow tube sliding down a gentle snowy hill, two riders in bright winter jackets seen from behind, pine trees and a clear blue winter sky.",
    "grip-strengthener": "An adjustable hand grip strengthener, a finger stretcher band and a squeeze ball laid out on a wooden desk next to a laptop and a water bottle, soft daylight.",
    "massage-ball-set": "A set of colorful massage balls, a round one, a peanut-shaped one and a spiky one, on a yoga mat beside running shoes and a small mesh pouch, bright morning light.",
    "slant-board": "A wooden slant board with a black grip surface on a living room floor, a person from the knees down standing on it in sneakers with heels low and toes raised, calves stretching, soft morning light.",
    "neoprene-dumbbells": "Three pairs of small matte neoprene hand weights in lime green, orange and navy on a yoga mat in a bright living room, a person in the soft background curling a light weight, morning light.",
    "pilates-grip-socks": "Close-up of feet in navy and lime ankle socks with small rubber grip dots on the soles, a person from the knees down stretching on a mat in a sunny Pilates studio, a folded pair of socks beside them.",
    "golf-hitting-mat": "A green turf golf hitting mat with one white ball on a garage floor, a golfer from behind at address holding an iron, a practice net ahead, warm light through the garage window.",
    "golf-grip-trainer": "Close-up of a golfer's hands holding a club with a small molded black grip training guide around the handle, a putting green softly blurred behind, morning light.",
    "sports-headbands": "A pickleball player from behind on a sunny outdoor court wearing a wide lime green sports headband, paddle in hand, a few colorful headbands folded on the bench nearby.",
    "baseball-backpack": "A navy youth baseball backpack with two bats in the side sleeves hanging from a dugout chain-link fence, a glove and helmet on the bench below, a sunny ball field behind, no logos.",
    "hydration-backpack": "A hiker from behind on a sunny spring trail wearing a slim orange and navy hydration backpack with a drinking tube over the shoulder, green hills and wildflowers ahead.",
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
