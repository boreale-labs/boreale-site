"""tools/share_images.py: the words, the site and the languages of the cards. No browser is started."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

import boreale_site as boreale

SPEC = importlib.util.spec_from_file_location("share_images", Path(__file__).resolve().parent.parent / "tools" / "share_images.py")
share = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(share)


class Words(unittest.TestCase):
    def test_the_name_and_what_it_is(self):
        self.assertEqual(share.words("Pulka — Your game library, on the console"), ("Pulka", "Your game library, on the console"))

    def test_only_the_first_dash_and_no_full_stop(self):
        self.assertEqual(share.words("Boréale — Ваши хоумбрю — дома."), ("Boréale", "Ваши хоумбрю — дома"))
        self.assertEqual(share.words("Lantern SDK — ライブラリ。")[1], "ライブラリ")

    def test_another_title_is_refused(self):
        for title in ("", "Pulka", "Pulka — "):
            with self.assertRaises(SystemExit):
                share.words(title)


class Built(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.site = Path(folder.name)
        for code in ("en-US", "fr"):
            page = self.site / boreale.folder(code) / "index.html"
            page.parent.mkdir(exist_ok=True)
            page.touch()

    def test_languages(self):
        self.assertEqual(share.built(self.site, []), ["en-US", "fr"])
        self.assertEqual(share.built(self.site, ["fr"]), ["fr"])
        for asked in (["de"], ["klingon"]):
            with self.assertRaises(SystemExit):
                share.built(self.site, asked)

    def test_site_key(self):
        self.assertEqual(share.site_key("https://sdk.lantern.boreale.dev/fr/"), "sdk")
        with self.assertRaises(SystemExit):
            share.site_key("https://example.org/")


class Tags(unittest.TestCase):
    def test_share_image(self):
        tags = boreale.Site("atlas").share_image("fr-CA", 'Atlas — "la" carte')
        self.assertIn('<meta property="og:image" content="https://atlas.boreale.dev/assets/social/fr-CA.jpg">', tags)
        self.assertIn('<meta property="og:image:width" content="1280">', tags)
        self.assertIn('content="Atlas — &quot;la&quot; carte"', tags)


if __name__ == "__main__":
    unittest.main()
