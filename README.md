# Sideline Picks: setup guide

This folder holds a complete static website: a home page, 8 category pages, 84 product pages, 12 gift guides, and the About, Affiliate disclosure, Privacy and Contact pages. No coding or hosting account is needed to put it online.

## 1. Put the site online (about 5 minutes, free)

1. Unzip `sideline-picks-site.zip`. You'll get a folder called `dist`.
2. Go to **https://app.netlify.com/drop** and create a free account.
3. Drag the `dist` folder onto the page. Netlify gives you a live address like `random-name-123.netlify.app`.
4. In Netlify, go to **Site configuration → Change site name** and rename it, for example `sidelinepicks.netlify.app`.
5. Optional but recommended: buy a domain (about $10–15 a year) and connect it under **Domain management**. A custom domain looks more established to Amazon's reviewers. **Don't put "amazon" in the domain name**, because Amazon's rules prohibit it.

## 2. Apply to Amazon Associates

1. Sign up at https://affiliate-program.amazon.com.
2. When it asks for your website, enter your Netlify (or custom-domain) address. Also add your Pinterest profile URL.
3. You get your tracking ID (it looks like `yourname-20`) right away. Amazon reviews your application after you make **3 qualifying sales within 180 days**. Your own purchases don't count.

## 3. Add your tracking ID to every link

1. Open `config.json` and fill in:
   - `amazon_tag`: your tracking ID, e.g. `"sidelinepicks-20"`
   - `contact_email`: a real email address (this currently shows `hello@example.com`)
   - `site_url`: your live address, e.g. `"https://sidelinepicks.netlify.app"` (this creates a sitemap for Google)
   - `pinterest_url`: your Pinterest profile, so the site links back to it
2. Rebuild by running `python3 build.py` in this folder, or just ask Claude to do it.
3. Drag the new `dist` folder onto your site in Netlify (**Deploys → drag and drop**).

## Adding a new post

Each pin gets a page. Add an entry to `products.json`, then `python3 pipeline.py new` makes the AI photo, the pins and the posting calendar. Once it's merged to main and live, the pins go into Buffer. See [PIPELINE.md](PIPELINE.md) for the full runbook; Claude can run all of it for you.

## Shopper details on product and category pages

`details.json` holds the extra content each page shows: key details, sizing and fit, who should skip it, comparisons with similar picks, "goes well with" bundles and FAQs, plus a how-to-choose guide and FAQs for each sport. A new product works without an entry (those sections are just left out), so add one when you can. Keep it in your own words: no prices, star ratings or text copied from Amazon.

## Notes on Amazon's rules

- Every page shows the required disclosure: "As an Amazon Associate I earn from qualifying purchases."
- Links go to Amazon search results for each product, with your tag added. Once you have Creators API access, they can point to specific product pages.
- The site deliberately shows **no prices or star ratings**. Amazon only allows those when they come live from its API.
- Product pictures are illustrated tiles, not Amazon photos. Amazon product images can be added once they can be pulled through the API.

## Checking the build

Run `python3 -m unittest discover -s tests -v` to build the site into a temporary folder and check that every product and category page exists and every Amazon link carries your tracking ID. GitHub runs the same check on every pull request.
