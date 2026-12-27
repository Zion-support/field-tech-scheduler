"""Offline contract for the Field Tech Scheduler Discovery navigation."""
from html.parser import HTMLParser
from pathlib import Path
import unittest


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.current = None
        self.lang = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "a":
            self.current = [attrs, ""]

    def handle_data(self, data):
        if self.current is not None:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.current is not None:
            self.links.append(self.current)
            self.current = None


class DiscoveryNavigationTests(unittest.TestCase):
    def test_both_links_reach_the_native_free_questionnaire(self):
        html = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
        page = Page(html)
        self.assertEqual(page.lang, "en")
        destination = "https://ziontechgroup.com/en/discovery/#dq"
        links = [(index, attrs, label) for index, (attrs, label) in enumerate(page.links)
                 if "discovery/" in attrs.get("href", "")]
        self.assertEqual(len(links), 2)
        self.assertEqual([x[2] for x in links],
                         ["Explore free online Discovery", "Free online Discovery"])
        for index, attrs, _ in links:
            self.assertEqual(attrs.get("href"), destination)
            self.assertEqual(attrs.get("hreflang"), "en")
            self.assertEqual(page.links[index - 1][0].get("href"),
                             "https://ziontechgroup.com/en/plans/")
        self.assertEqual(links[0][1].get("class"), "cta")
        self.assertEqual(links[0][1].get("style"), "background:#111")
        self.assertNotIn("Book a Discovery Call", html)
        self.assertNotIn('href="https://ziontechgroup.com/discovery/"', html)


if __name__ == "__main__":
    unittest.main()
