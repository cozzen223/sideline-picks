#!/usr/bin/env python3
"""New product -> live page -> Pinterest pins in Buffer.

The full runbook (what Claude does each run, including the git and Buffer steps) is in PIPELINE.md.

  python3 pipeline.py new [slug ...]
      For products in products.json that have no pins yet (or the slugs named): make the AI lifestyle
      photo (make_scenes.py, about $0.07 each through OpenAI), render every pin design, re-plan
      pins/queue.json, and check that the site builds. Add --no-scenes to skip the photo.

  python3 pipeline.py plan --scheduled N [--ref origin/main]
      Prints, as JSON, the Buffer posts to create now: the next queue pins that are not in Buffer yet,
      up to the free Buffer slots (max_scheduled minus N, where N is how many posts Buffer shows as
      scheduled). Only pins whose image and page are already on main are offered, so a pin never
      points at a page that is not live. Each item holds the exact create_post arguments.

  python3 pipeline.py record FILE POST_ID DUE_AT
      Notes a created Buffer post in pins/buffer.json, so it is never scheduled twice and keeps
      its slot when the queue is re-planned.

  python3 pipeline.py sync POSTS.json
      Brings pins/buffer.json in line with Buffer after posts were changed by hand (for example on the
      "Upcoming pins" review page): POSTS.json holds Buffer's scheduled posts, as list_posts returns
      them or as a plain list of posts. A post whose image was swapped to another design now books
      that design, which frees the old one to be scheduled later; a new time is copied over. Posts
      deleted or moved to drafts stay booked, so a pin Chris skipped is not scheduled again.

  python3 pipeline.py live [--wait SECONDS]
      Checks that every product page, guide page and queued pin image answers 200 on the live site
      (site_url in config.json). GitHub runs this after every push to main ("Live site check"),
      because Netlify cannot be reached from the Claude cloud environment.

  python3 pipeline.py status
      Counts: products, pins, queue, booked in Buffer, still waiting.
"""
import datetime, json, subprocess, sys, time, urllib.request, urllib.error
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).parent
PINS = ROOT / "pins"
BOOKED = PINS / "buffer.json"
cfg = json.loads((ROOT / "config.json").read_text())
BUF = cfg["buffer"]
TZ = ZoneInfo(BUF["timezone"])


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def products():
    return json.loads((ROOT / "products.json").read_text())["products"]


def run(*cmd):
    print("$", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def new(args):
    no_scenes = "--no-scenes" in args
    named = [a for a in args if not a.startswith("--")]
    todo = [p["slug"] for p in products() if (p["slug"] in named if named else not (PINS / f"{p['slug']}.png").exists())]
    if not todo:
        print("no new products: every product already has its pins")
        return
    boards = set(BUF["boards"])
    bad = [p["slug"] for p in products() if p["slug"] in todo and p["board"] not in boards]
    if bad:
        sys.exit(f"these products use a board that is not on Pinterest: {bad}. Use one of: {sorted(boards)}")
    if not no_scenes:
        run(sys.executable, "make_scenes.py", *todo)
    run(sys.executable, "make_pins.py", *todo)
    run(sys.executable, "-m", "unittest", "discover", "-s", "tests")
    print(f"new products ready: {', '.join(todo)}")


def on_ref(ref, path):
    return subprocess.run(["git", "cat-file", "-e", f"{ref}:{path}"], cwd=ROOT, capture_output=True).returncode == 0


def main_products(ref):
    try:
        out = subprocess.run(["git", "show", f"{ref}:products.json"], cwd=ROOT, capture_output=True, check=True).stdout
        d = json.loads(out)
        return {p["slug"] for p in d["products"]} | {f"guide-{g['slug']}" for g in d.get("guides", [])} | {"gift-finder"}
    except subprocess.CalledProcessError:
        return set()


def due(slot, now):
    """Queue slot -> Buffer dueAt with the account's UTC offset; slots in the past (or under 30 minutes away)
    are not offered, so `make_pins.py --queue` must re-plan first."""
    dt = datetime.datetime.fromisoformat(slot).replace(tzinfo=TZ)
    return dt.isoformat() if dt > now + datetime.timedelta(minutes=30) else None


def plan(args):
    scheduled = int(args[args.index("--scheduled") + 1]) if "--scheduled" in args else None
    if scheduled is None:
        sys.exit("pass --scheduled N: how many posts Buffer lists as scheduled right now")
    ref = args[args.index("--ref") + 1] if "--ref" in args else "origin/main"
    free = max(0, BUF["max_scheduled"] - scheduled)
    import make_pins  # re-plan first, so unbooked pins sit in future slots after the last Buffer post
    make_pins.write_queue()
    done = {b["file"] for b in load(BOOKED, [])}
    live = main_products(ref)
    now = datetime.datetime.now(TZ)
    # Version the image URL by main's commit, so Buffer never reuses an older copy of a re-rendered pin.
    ver = subprocess.run(["git", "rev-parse", "--short", ref], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    out, skipped = [], []
    queue = sorted(load(PINS / "queue.json", []), key=lambda q: q["scheduled_at"])
    for q in queue:
        f = q["image_url"].rsplit("/", 1)[-1]
        if f in done or len(out) >= free:
            continue
        if q["slug"] not in live or not on_ref(ref, f"pins/{f}"):
            skipped.append(f"{f}: not on {ref} yet")
            continue
        when = due(q["scheduled_at"], now)
        if not when:
            skipped.append(f"{f}: slot {q['scheduled_at']} has passed, run make_pins.py --queue to re-plan")
            continue
        board = BUF["boards"].get(q["board"])
        if not board:
            skipped.append(f"{f}: board {q['board']!r} is not on Pinterest")
            continue
        out.append({
            "file": f,
            "create_post": {
                "channelId": BUF["channel_id"],
                "schedulingType": "automatic",
                "mode": "customScheduled",
                "dueAt": when,
                "text": q["description"],
                "assets": [{"image": {"url": BUF["image_base"] + f + (f"?v={ver}" if ver else ""), "metadata": {"altText": q["title"]}}}],
                "metadata": {"pinterest": {"boardServiceId": board, "title": q["title"], "url": q["link"]}},
            },
        })
    print(json.dumps({"free_slots": free, "create": out, "skipped": skipped}, indent=2, ensure_ascii=False))


def record(args):
    f, post_id, due_at = args[:3]
    booked = [b for b in load(BOOKED, []) if b["file"] != f]
    utc = datetime.datetime.fromisoformat(due_at.replace("Z", "+00:00")).astimezone(datetime.timezone.utc)
    booked.append({"file": f, "post_id": post_id, "due_at": utc.strftime("%Y-%m-%dT%H:%M:%SZ")})
    booked.sort(key=lambda b: b["due_at"])
    BOOKED.write_text(json.dumps(booked, indent=2) + "\n")
    print(f"recorded {f} -> {post_id} at {due_at}")


def sync(args):
    raw = load(Path(args[0]), [])
    posts = [e.get("node", e) for e in (raw.get("edges", []) if isinstance(raw, dict) else raw)]
    by_id = {p["id"]: p for p in posts if p.get("id")}
    booked, changes = load(BOOKED, []), []
    for b in booked:
        p = by_id.get(b["post_id"])
        if not p:
            continue
        src = next((a.get("source") or a.get("url") for a in p.get("assets") or [] if a.get("source") or a.get("url")), None)
        f = src.split("?")[0].rsplit("/", 1)[-1] if src else b["file"]
        due_at = p.get("dueAt")
        if due_at:
            utc = datetime.datetime.fromisoformat(due_at.replace("Z", "+00:00")).astimezone(datetime.timezone.utc)
            due_at = utc.strftime("%Y-%m-%dT%H:%M:%SZ")
        if f != b["file"]:
            changes.append(f"{b['post_id']}: design {b['file']} -> {f}")
            b["file"] = f
        if due_at and due_at != b["due_at"]:
            changes.append(f"{b['post_id']}: time {b['due_at']} -> {due_at}")
            b["due_at"] = due_at
    booked.sort(key=lambda b: b["due_at"])
    BOOKED.write_text(json.dumps(booked, indent=2) + "\n")
    print(json.dumps({"changed": changes}, indent=2))


def live_urls():
    base = cfg["site_url"].rstrip("/")
    d = json.loads((ROOT / "products.json").read_text())
    urls = [f"{base}/picks/{p['slug']}.html" for p in d["products"]]
    urls += [f"{base}/guides/{g['slug']}.html" for g in d.get("guides", [])]
    urls += sorted({q["image_url"] for q in load(PINS / "queue.json", [])})
    return urls


def fetch(url):
    """'ok', or why the URL didn't answer (HTTP status or network error)."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; sideline-picks-live-check)",
                                               "Range": "bytes=0-0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return "ok" if r.status in (200, 206) else f"HTTP {r.status}"
    except urllib.error.HTTPError as err:
        return f"HTTP {err.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        return f"{type(err).__name__}: {getattr(err, 'reason', err)}"


def live(args):
    wait = int(args[args.index("--wait") + 1]) if "--wait" in args else 0
    todo, deadline = live_urls(), time.time() + wait
    while True:
        why = {u: fetch(u) for u in todo}
        todo = [u for u, r in why.items() if r != "ok"]
        if not todo or time.time() >= deadline:
            break
        print(f"{len(todo)} not live yet (first: {todo[0]} -> {why[todo[0]]}), retrying", flush=True)
        time.sleep(30)
    if todo:
        sys.exit("not live:\n  " + "\n  ".join(f"{u} -> {why[u]}" for u in todo))
    print("every page and pin image is live")


def status(_):
    queue = load(PINS / "queue.json", [])
    done = {b["file"] for b in load(BOOKED, [])}
    waiting = [q for q in queue if q["image_url"].rsplit("/", 1)[-1] not in done]
    missing = [p["slug"] for p in products() if not (PINS / f"{p['slug']}.png").exists()]
    print(json.dumps({"products": len(products()), "products_without_pins": missing, "queue": len(queue),
                      "in_buffer": len(done), "waiting": len(waiting),
                      "next_waiting": waiting and sorted(waiting, key=lambda q: q["scheduled_at"])[0]["scheduled_at"]},
                     indent=2))


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or ["status"]
    {"new": new, "plan": plan, "record": record, "sync": sync, "live": live, "status": status}[cmd](rest)
