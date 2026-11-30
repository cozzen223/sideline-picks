# Pinterest growth playbook

How Sideline Picks grows on Pinterest, and which parts the code already does for us.
Based on Buffer's ["How to get more followers on Pinterest"](https://buffer.com/resources/get-more-followers-on-pinterest/)
(January 2026) and Pinterest's own business guidance.

Pinterest works like a search engine more than a social feed. People search for "golf gifts for men" or
"home gym ideas", and Pinterest shows the pins and boards that match best. So the whole strategy comes down
to: use the words people search for, keep posting fresh pins steadily, and send people to a good page.

## What the code does on every pin

| Practice | How it's done | Where |
|---|---|---|
| Keyword in the title | Every title leads with the product name or the product's search phrase (`keyword`), and photo pins add the board's search phrase after a `|`. Titles stay within 100 characters. | `make_pins.py` `variant_copy` |
| Keyword in the description | Each description uses the product's `keyword` and one search phrase from its board, written as normal sentences. At most 500 characters, and the Amazon disclosure always survives. | `variant_copy`, `fit`, `BOARD_KEYWORDS` |
| No hashtag stuffing | Pinterest no longer ranks on hashtags. Only `#affiliate` stays, as part of the disclosure. | `DISC` |
| Alt text | Each pin describes what it shows ("Lifestyle photo of the Ski Mug in use…") instead of repeating the title. Buffer sends it as the image's alt text. | `alt_text`, `pipeline.py plan` |
| Fresh pins | Every page gets up to four designs (photo, classic, "Shopping for…?", checklist), so Pinterest keeps seeing new images for the same page. | `VARIANTS` |
| Same page at least 7 days apart | The calendar never pins the same page twice within 7 days, across all designs and boards. A slot stays empty if no page is due yet. | `schedule`, `URL_GAP_DAYS` |
| Steady cadence | Up to 4 pins a day at 7:30 AM, noon, 5:30 PM and 8:30 PM Eastern, refilled daily into Buffer's 10 free slots. | `SCHEDULE` |
| Save-worthy formats | Checklists ("Buying Guide: What to Check") and numbered gift-guide lists are the formats Pinterest users save most. | `check_page`, `guide_page` |
| Rich pins | Product pages carry Open Graph article tags (title, description, image, site name), which is what article rich pins read once the site is claimed. | `build.py` `layout` |
| Site claiming | Put the code from Pinterest in `pinterest_domain_verify` in `config.json`, and every page gets the `p:domain_verify` tag. | `build.py`, `config.json` |

Pins already scheduled in Buffer keep the copy they were scheduled with. The new copy applies to every pin
scheduled from now on.

### Cadence: why 4 a day, not 15

Buffer's article quotes 15 to 25 pins a day for fast growth. Two things cap us for now. The free Buffer plan
holds 10 scheduled posts, and the 7-day rule means each page can be pinned about once a week. With 22
products, 6 gift guides and the Gift Finder, that is about 4 pins a day. **Every new product adds about one
pin a week**, so the way to post more is to add products and guides, not to repeat pins faster. If Buffer
is upgraded later, raise `per_day` and add times in `SCHEDULE`.

### AI photos

Pinterest labels AI-generated or AI-edited images and Buffer reports that this can reduce reach. Our photo
designs are AI lifestyle photos; the other three designs are graphics. Keep the mix, and after a few weeks
compare photo pins against the others in Pinterest Analytics. If photo pins lag, move `"scene"` later in
`DESIGN_ORDER`.

## Writing a new product (`products.json`)

- `keyword`: the phrase someone would type into Pinterest search. Check it by typing a broad term into
  Pinterest search and reading the suggestions that drop down, or on [Pinterest Trends](https://trends.pinterest.com).
- `headline`: put the keyword first, then the benefit: "Golf Rangefinder: The Gift That Takes the Guesswork Out of Every Shot".
- `hook`: a short benefit phrase for the pin image. It's also the image's text overlay, so it should
  read clearly at phone size.
- `board`: one of the boards below. Each board's two search phrases are in `BOARD_KEYWORDS` in `make_pins.py`.
  A new board needs an entry there too (a test checks).

## Steps only Chris can do on Pinterest

These are one-time setup, in this order.

1. **Lift Netlify's visitor protection before pins go live.** Pinterest now checks the pages pins link to.
   A password page looks like a broken or mismatched link, which can hide the "Visit site" button and hurt
   reach. It also stops Pinterest from claiming the site. Turn it off in Netlify under
   Site configuration → Access & security → Visitor access. The first Buffer pin is scheduled for
   Dec 1 at 7:30 AM Eastern.
2. **Check the account is a business account** (Settings → Account management → Convert to a business
   account, if it isn't). This unlocks Analytics and Trends.
3. **Profile.** In Settings → Edit profile:
   - Name: `Sideline Picks | Sports Gifts & Home Gym Ideas` (the name field is searchable).
   - Username: keep `SidelinePicks`, so it matches the site.
   - About: *Sports gift ideas and gear worth saving. Pickleball, golf, home gym and winter picks for players,
     beginners and the people shopping for them, with what to look for before you buy.*
   - Photo: the Sideline Picks logo. Cover: a board of our best pins, or the gift-guide pin.
4. **Claim the website.** Settings → Claimed accounts → Websites → Claim → choose "Add HTML tag". Copy only
   the code inside `content="…"`, and paste it here in the thread. Claude adds it as
   `pinterest_domain_verify` and deploys; then press Verify in Pinterest. Claiming turns on rich pins and
   puts the Sideline Picks name and logo on every pin from the site.
5. **Board descriptions.** Open each board → Edit, and paste the description:
   - *Gifts for Active People*: Fitness gift ideas for runners, walkers, gym regulars and anyone who never sits still. Practical gifts for active people they'll use every week.
   - *Golf Gifts*: Golf gifts for men, women and beginners: balls, rangefinders and indoor putting practice. Gifts for golfers that get used on the course, not stuck in a closet.
   - *Home Gym Ideas*: Home gym ideas for small spaces: adjustable dumbbells, rowers, resistance bands and home workout equipment that fits an apartment.
   - *New Year Fitness*: Gear for New Year fitness goals: walking pads, weighted vests and jump ropes. Workout gear for beginners that makes a new routine easier to stick with.
   - *Pickleball Gear & Gifts*: Pickleball gear and gifts for pickleball players: paddles, balls, bags and court-day upgrades for new and regular players.
   - *Stocking Stuffers for Sports Lovers*: Stocking stuffers for athletes, golfers, skiers and pickleball players. Small sports stocking stuffers they'll actually use.
6. **Grow to 10+ boards.** Buffer recommends at least 10 keyword-named boards for a new account. Good next ones,
   all matching products we already have: *Gifts for Golfers Who Have Everything*, *Pickleball Gifts for
   Beginners*, *Ski Trip Essentials*, *Gifts for Sideline Parents*, *Small Space Home Gym*, *Gifts for Runners*.
   When you make a board, save 5 or 6 good pins from other people to it first so Pinterest learns its topic,
   then tell Claude the board names: Claude adds them to `config.json` and `BOARD_KEYWORDS` and starts using them.
7. **Join 2 or 3 group boards** in sports gifts or home fitness: search the topic, filter to Boards, and request
   to join active ones. Follow each board's rules.

## Weekly routine (about 15 minutes, Mondays)

- **Analytics**: which pins and boards got saves and outbound clicks. Do more of the winning design and topic.
- **Trends**: check [Pinterest Trends](https://trends.pinterest.com) for sports, fitness and gift terms that are
  rising. A trend that shows up on TikTok or Reels often reaches Pinterest a week or two later. A rising term
  is a good next product or gift guide.
- **Comments**: reply to comments on pins.
- **Seasons**: gift content through Dec 24, then New Year fitness and home gym from late December into
  January. The calendar already ranks gift-season pins first.
