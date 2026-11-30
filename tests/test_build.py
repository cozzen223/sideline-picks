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

    def test_newsletter_signup(self):
        if not self.cfg.get("newsletter", {}).get("enabled", True):
            self.skipTest("newsletter turned off in config.json")
        for name in ["subscribe.html", "thanks.html"]:
            self.assertTrue((self.out / name).is_file(), f"missing {name}")
        pages = ["index.html", "subscribe.html", f"picks/{self.data['products'][0]['slug']}.html"]
        for name in pages:
            with self.subTest(page=name):
                html = (self.out / name).read_text(encoding="utf-8")
                self.assertIn('name="newsletter"', html)
                self.assertIn('type="email" name="email" required', html)
                if not self.cfg.get("newsletter", {}).get("form_action"):
                    self.assertIn('data-netlify="true"', html)
                    self.assertIn('name="form-name" value="newsletter"', html)
        self.assertIn('content="noindex"', (self.out / "thanks.html").read_text(encoding="utf-8"))
        self.assertIn("Email newsletter", (self.out / "privacy.html").read_text(encoding="utf-8"))

    def test_emails_link_to_site_not_amazon(self):
        # Amazon's Associates rules forbid affiliate links in emails, so drafts link to site pages.
        for f in sorted((ROOT / "email").rglob("*.md")):
            with self.subTest(email=f.name):
                text = f.read_text(encoding="utf-8").lower()
                for bad in ("amazon.com", "amzn.to", "tag=sidelinepicks"):
                    self.assertNotIn(bad, text)


if __name__ == "__main__":
    unittest.main()
