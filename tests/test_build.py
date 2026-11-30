"""Build check for the Sideline Picks site. Standard library only.

Run from the repo root:  python3 -m unittest discover -s tests -v
"""
import importlib
import sys
import tempfile
import unittest
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def links(path):
    parser = LinkParser()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.hrefs


def amazon_links(path):
    return [h for h in links(path) if urllib.parse.urlparse(h).netloc.endswith("amazon.com")]


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls._tmp.name) / "dist"
        build = importlib.import_module("build")
        build.OUT = cls.out  # build into the temp dir, never the real ./dist
        build.build()
        cls.cfg = build.cfg
        cls.data = build.data

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def html_pages(self):
        return sorted(self.out.rglob("*.html"))

    def test_affiliate_tag_configured(self):
        self.assertTrue(self.cfg.get("amazon_tag"), "config.json has no amazon_tag")

    def test_core_pages_exist(self):
        for name in ["index.html", "about.html", "disclosure.html", "privacy.html",
                     "contact.html", "style.css", "robots.txt"]:
            with self.subTest(page=name):
                self.assertTrue((self.out / name).is_file(), f"missing {name}")

    def test_every_category_page_exists(self):
        for c in self.data["categories"]:
            with self.subTest(category=c["slug"]):
                self.assertTrue((self.out / "category" / f"{c['slug']}.html").is_file())

    def test_every_product_page_exists(self):
        for p in self.data["products"]:
            with self.subTest(product=p["slug"]):
                self.assertTrue((self.out / "picks" / f"{p['slug']}.html").is_file())

    def test_no_unexpected_pages(self):
        expected = {f"picks/{p['slug']}.html" for p in self.data["products"]}
        expected |= {f"category/{c['slug']}.html" for c in self.data["categories"]}
        for sub in ("picks", "category"):
            for f in (self.out / sub).glob("*.html"):
                with self.subTest(page=f.name):
                    self.assertIn(f"{sub}/{f.name}", expected, "stale or unknown page")

    def test_every_product_page_has_buy_links(self):
        for p in self.data["products"]:
            with self.subTest(product=p["slug"]):
                self.assertTrue(amazon_links(self.out / "picks" / f"{p['slug']}.html"),
                                "no Amazon buy link")

    def test_every_buy_link_carries_affiliate_tag(self):
        tag = self.cfg["amazon_tag"]
        checked = 0
        for page in self.html_pages():
            for href in amazon_links(page):
                checked += 1
                query = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
                with self.subTest(page=str(page.relative_to(self.out)), href=href):
                    self.assertEqual(query.get("tag"), [tag])
        self.assertGreater(checked, 0, "no Amazon links found anywhere")

    def test_disclosure_on_every_page(self):
        for page in self.html_pages():
            with self.subTest(page=str(page.relative_to(self.out))):
                self.assertIn("As an Amazon Associate I earn from qualifying purchases",
                              page.read_text(encoding="utf-8"))

    def test_sitemap_lists_every_page(self):
        if not self.cfg.get("site_url"):
            self.skipTest("no site_url, so no sitemap")
        sitemap = (self.out / "sitemap.xml").read_text(encoding="utf-8")
        for p in self.data["products"]:
            self.assertIn(f"/picks/{p['slug']}.html</loc>", sitemap)
        for c in self.data["categories"]:
            self.assertIn(f"/category/{c['slug']}.html</loc>", sitemap)

    def test_shopper_details_are_valid(self):
        import json
        details = json.loads((ROOT / "details.json").read_text())
        slugs = {p["slug"] for p in self.data["products"]}
        self.assertEqual(set(details["products"]) - slugs, set(), "details for a product that doesn't exist")
        for slug, d in details["products"].items():
            with self.subTest(product=slug):
                for other, _ in d.get("alts", []):
                    self.assertIn(other, slugs)
                    self.assertNotEqual(other, slug)
                for other in d.get("pairs", []):
                    self.assertIn(other, slugs)
                for q, a in d.get("faq", []):
                    self.assertTrue(q.strip() and a.strip())
                text = json.dumps(d).lower()
                for banned in ("$", "stars", "rated 4", "rated 5", "best seller"):
                    self.assertNotIn(banned, text, "no prices or ratings in shopper details")

    def test_product_pages_show_details_and_faq_schema(self):
        import json
        details = json.loads((ROOT / "details.json").read_text())["products"]
        for slug, d in details.items():
            page = (self.out / "picks" / f"{slug}.html").read_text(encoding="utf-8")
            with self.subTest(product=slug):
                if d.get("specs"):
                    self.assertIn('id="specs"', page)
                if d.get("faq"):
                    self.assertIn('"FAQPage"', page)

    def test_category_pages_have_filters_and_compare_table(self):
        for c in self.data["categories"]:
            page = (self.out / "category" / f"{c['slug']}.html").read_text(encoding="utf-8")
            with self.subTest(category=c["slug"]):
                self.assertIn('class="shop-tools"', page)
                self.assertIn('table class="cmp" data-for=', page)
                n = sum(p["category"] == c["slug"] for p in self.data["products"])
                self.assertEqual(page.count('<tr data-size='), n, "compare table should list every pick")


if __name__ == "__main__":
    unittest.main()
