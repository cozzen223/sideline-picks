# Sideline Picks: setup guide

This repo holds a complete static website: a home page, 5 category pages, 17 product pages, and the About, Affiliate disclosure, Privacy and Contact pages. `build.py` generates the site into `dist/` from `config.json` and `products.json`. `dist/` is not committed; Netlify builds it.

## 1. How the site deploys

Netlify builds the site straight from this GitHub repo. `netlify.toml` tells it to run `python3 build.py` and publish the `dist` folder, so every push to the main branch triggers a fresh build and deploy. There is nothing to zip or drag.

If the repo isn't connected to Netlify yet (one-time setup):

1. In Netlify, choose **Add new site → Import an existing project → GitHub** and pick `sideline-picks`.
2. Leave the build settings as they are. Netlify reads them from `netlify.toml`.
3. Under **Site configuration → Change site name**, set the name to `sidelinepicks` so it matches `site_url` in `config.json`.
4. Optional but recommended: buy a domain (about $10–15 a year) and connect it under **Domain management**, then update `site_url`. A custom domain looks more established to Amazon's reviewers. **Don't put "amazon" in the domain name**, because Amazon's rules prohibit it.

Pull requests and branches get their own Deploy Preview, so you can check a change before it goes live.

## 2. Apply to Amazon Associates

1. Sign up at https://affiliate-program.amazon.com.
2. When it asks for your website, enter the site address (or your custom domain). Also add your Pinterest profile URL.
3. You get your tracking ID (it looks like `yourname-20`) right away. Amazon reviews your application after you make **3 qualifying sales within 180 days**. Your own purchases don't count.

## 3. Site settings in `config.json`

These fields feed every page:

- `amazon_tag`: your Amazon tracking ID, added to every product link (set to `sidelinepicks-20`)
- `contact_email`: the address shown on the Contact and Privacy pages (already set to a real address)
- `site_url`: the live address, used to build `sitemap.xml` for Google (set to `https://sidelinepicks.netlify.app`)
- `pinterest_url`: your Pinterest profile, so the site links back to it (still empty; fill it in once the profile exists)
- `updated`: the "Last updated" date on the Privacy page

To change a setting, edit `config.json` and push. Netlify rebuilds the site automatically. To preview locally first, run `python3 build.py` and open `dist/index.html`.

## Adding a new post

Each pin gets a page. Add an entry to `products.json` with the same fields as the existing ones and push. Netlify rebuilds and publishes the new page. Pin images are made separately with `python3 make_pins.py`, which needs Playwright and Chrome and is not run on Netlify. Claude can do this part for you as each batch of pins is approved.

## Notes on Amazon's rules

- Every page shows the required disclosure: "As an Amazon Associate I earn from qualifying purchases."
- Links go to Amazon search results for each product, with your tag added. Once you have Creators API access, they can point to specific product pages.
- The site deliberately shows **no prices or star ratings**. Amazon only allows those when they come live from its API.
- Product pictures are illustrated tiles, not Amazon photos. Amazon product images can be added once they can be pulled through the API.
