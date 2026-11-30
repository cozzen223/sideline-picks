# Pin pipeline: new product → live page → pins in Buffer

This is the runbook Claude follows, either when Chris asks for a new product or on the scheduled run.
Everything runs in the Claude cloud environment, because that is where the OpenAI key (a network secret)
and the Buffer connector live. GitHub Actions only checks the build and the live site.

## The order, and why

1. **Generate**: AI lifestyle photo, every pin design, the product page and the posting calendar.
2. **Merge to main**: Netlify deploys the page. Pin images are served to Buffer from GitHub
   (`raw.githubusercontent.com/.../main/pins/...`), since Buffer can't fetch them from Netlify.
3. **Check it's live**: the "Live site check" GitHub Action waits until every page and pin image answers.
4. **Schedule in Buffer**: only now, so a pin never points at a page that isn't up yet.
   The free Buffer plan holds 10 scheduled posts, so each run tops Buffer back up to 10.

## Adding a product

Add an entry to `products.json` with the same fields as the others (`slug`, `name`, `category`, `keyword`,
`search`, `headline`, `summary`, `who`, `look_for`, `season`, `hook`, `board`, `finder`).
`board` must be one of the Pinterest boards listed under `buffer.boards` in `config.json`.
Then:

```
python3 pipeline.py new            # photo (about $0.07 on OpenAI) + pins + calendar + build check
```

`--no-scenes` skips the photo. Name slugs to redo specific products: `python3 pipeline.py new <slug>`.
Look at the new pins before merging. Open a PR with `products.json`, `pins/`, and `pins/queue.json`,
then merge it to main.

## Each run (daily)

1. Update to the latest `main`.
2. `python3 pipeline.py status`. If `products_without_pins` is not empty, do "Adding a product" from
   `python3 pipeline.py new` onward, merge, and continue.
3. Check that the latest "Live site check" run for main's head commit succeeded (GitHub Actions).
   If it is still running, come back later. If it failed, stop and tell Chris which URLs aren't live.
4. In Buffer (organization "My organization", channel SidelinePicks), list the posts with status `scheduled`
   (`list_posts`, sorted by `dueAt`) and save the result to a file. Run `python3 pipeline.py sync <file>`:
   Chris may have swapped a design, changed a time or skipped a pin on the "Upcoming pins" review page,
   and this keeps `pins/buffer.json` in line. Then count them.
5. `python3 pipeline.py plan --scheduled <count>`. It re-plans `pins/queue.json` and prints the posts to
   create, already filled in (channel, board, time with the Eastern offset, text, title, link, image).
6. For each item, call Buffer `create_post` with its `create_post` arguments exactly, then
   `python3 pipeline.py record <file> <post id> <dueAt>` with the id Buffer returns.
   If Buffer refuses one, skip it, keep going, and report it.
7. Commit `pins/buffer.json` and `pins/queue.json` to main through a PR, so the next run knows what's booked.
8. Report: what was added, what was scheduled (times in Eastern), and anything skipped.

## Reviewing upcoming pins

Chris reviews what is scheduled on the "Upcoming pins" page (https://claude.ai/artifact/KSCFGwFJpvkDwduP61i6ZR, a claude.ai artifact that reads and edits
Buffer directly). There Chris can rewrite the title or description, swap to another design of the same
page, move the time or board, move a pin to drafts, or delete it. Step 4 of each run picks the changes up.
A design swapped out goes back into the calendar for a later day; a skipped pin is not scheduled again.

## When pin artwork changes

If pins already in Buffer are re-rendered, merge first, then for each still-scheduled post in
`pins/buffer.json` call Buffer `edit_post` with only `assets` set to the same image URL plus
`?v=<main's short commit>`, so Buffer fetches the new artwork. Times, text and boards stay as they are.

## Files

- `pipeline.py`: the steps above (`new`, `plan`, `record`, `live`, `status`).
- `pins/buffer.json`: every pin handed to Buffer, with its post id and time. Never schedule a file listed here.
- `pins/queue.json`: the posting calendar. Pins in Buffer keep their slot; the rest are planned after the
  last booked pin, each page's photo design first, and a page's other designs on later days.
- `make_pins.py --queue`: re-plan the calendar without re-rendering.
- `.github/workflows/live-check.yml`: the live-site check after each push to main.
