import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import boreale_site as boreale  # noqa: E402
import indexnow  # noqa: E402


def entry(loc, lastmod=None):
    when = f"<lastmod>{lastmod}</lastmod>" if lastmod else ""
    return f"<url>\n    <loc>{loc}</loc>\n    {when}</url>"


class IndexNow(unittest.TestCase):
    def test_only_the_recent_pages(self):
        sitemap = "".join([entry("https://x.example.org/", "2027-01-02"),
                           entry("https://x.example.org/old/", "2026-12-01"),
                           entry("https://x.example.org/undated/")])
        self.assertEqual(indexnow.recent(sitemap, date(2026, 12, 30)), ["https://x.example.org/"])

    def test_the_request_names_the_host_and_its_key_file(self):
        body = indexnow.request("https://x.example.org/", ["https://x.example.org/"] * 10001)
        self.assertEqual(body["host"], "x.example.org")
        self.assertEqual(body["keyLocation"], f"https://x.example.org/{boreale.INDEXNOW_KEY}.txt")
        self.assertEqual(len(body["urlList"]), 10000)

    def test_every_build_serves_the_key(self):
        with tempfile.TemporaryDirectory() as out:
            boreale.copy_assets(Path(out))
            self.assertEqual((Path(out) / f"{boreale.INDEXNOW_KEY}.txt").read_text(), boreale.INDEXNOW_KEY)


class Summary(unittest.TestCase):
    def test_a_short_text_is_whole(self):
        self.assertEqual(boreale.summary("Short."), "Short.")

    def test_whole_sentences_first(self):
        first = "A first sentence that says enough of the page to stand on its own, alone."
        self.assertEqual(boreale.summary(f"{first} {'Then more words. ' * 20}"[:400], limit=80), first)

    def test_cut_between_words(self):
        cut = boreale.summary("word " * 60)
        self.assertLessEqual(len(cut), 160)
        self.assertTrue(cut.endswith("word…"))

    def test_without_spaces(self):
        self.assertEqual(len(boreale.summary("あ" * 200)), 160)


if __name__ == "__main__":
    unittest.main()
