"""The landscape: its pieces (boreale_site/landscape.py), its two themes'
contrasts (assets/landscape.css) and that no other page changes with it.

    python3 -m unittest discover -s tests
"""
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import boreale_site as boreale  # noqa: E402
from boreale_site import check, landscape  # noqa: E402
import sample_site  # noqa: E402

CSS = (ROOT / "assets" / "landscape.css").read_text(encoding="utf-8")
COMMON = (ROOT / "assets" / "boreale.css").read_text(encoding="utf-8")


def tokens(css: str) -> dict:
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9a-f]{6})\b", css))


def contrast(a: str, b: str) -> float:
    def light(colour):
        parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        red, green, blue = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
        return 0.2126 * red + 0.7152 * green + 0.0722 * blue
    high, low = sorted((light(a), light(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


NIGHT_CSS, _, REST = CSS.partition("@media (prefers-color-scheme: light) {")
DAWN_CSS, _, MENUS = REST.partition(".switch, .sites, .lang-button, .langs {")
NIGHT = tokens(NIGHT_CSS)
DAWN = {**NIGHT, **tokens(DAWN_CSS)}
MENU_DAWN = tokens(MENUS.partition("}")[0])
MENU_NIGHT = tokens(COMMON.partition(".switch, .sites, .lang-button, .langs {")[2].partition("}")[0])


class Contrast(unittest.TestCase):
    """WCAG AA (4.5) where axe cannot see it: over a gradient, in a menu."""

    def readable(self, name, ink, *papers):
        for paper in papers:
            self.assertGreaterEqual(contrast(ink, paper), 4.5, f"{name}: {ink} on {paper}")

    def test_both_themes(self):
        for name, t in (("night", NIGHT), ("dawn", DAWN)):
            self.readable(f"{name} text", t["--text"], t["--bg"], t["--surface"], t["--sky-1"], t["--sky-2"], t["--sky-3"])
            for ink in ("--muted", "--link", "--accent"):
                self.readable(f"{name} {ink}", t[ink], t["--bg"], t["--surface"])
            self.readable(f"{name} button", t["--action-text"], t["--action"])
            self.readable(f"{name} words in the scene", "#ffffff", t["--land"])

    def test_the_band_of_land_keeps_the_night(self):
        for ink in ("--text", "--muted", "--link", "--accent"):
            self.readable(f"ground {ink}", NIGHT[ink], NIGHT["--ground"], DAWN["--ground"])

    def test_the_call_to_action(self):
        self.readable("cta", "#0b1424", *re.findall(r"#[0-9a-f]{6}", re.search(r"--cta-grad:([^;]*)", CSS).group(1)))

    def test_the_menus(self):
        for name, t in (("night", MENU_NIGHT), ("dawn", MENU_DAWN)):
            for ink in ("--snow", "--mist", "--aurora", "--soon", "--draft", "--preview"):
                self.readable(f"{name} menu {ink}", t[ink], t["--night"])
        # Every colour of the menus has its light one.
        self.assertEqual(set(MENU_DAWN), set(MENU_NIGHT) - {"--abyss"})

    def test_the_browsers_bar_is_the_sky(self):
        self.assertEqual(landscape.THEME, {"dark": NIGHT["--sky-1"], "light": DAWN["--sky-1"]})


class Pieces(unittest.TestCase):
    def test_theme(self):
        out = landscape.theme()
        self.assertIn('<meta name="color-scheme" content="light dark">', out)
        self.assertEqual(out.count('name="theme-color"'), 2)

    def test_scene(self):
        out = landscape.scene('<path class="s-build" d="M0 0"/>', 'A "place"')
        ElementTree.fromstring(out)  # well formed
        self.assertIn('role="img" aria-label="A &quot;place&quot;"', out)
        self.assertEqual(out.count('aria-hidden="true"'), out.count("<svg"))
        self.assertIn(landscape.GROUND, out)
        self.assertNotIn("style=", out)
        self.assertLess(len(out.encode()), 12_000)
        self.assertEqual(out, landscape.scene('<path class="s-build" d="M0 0"/>', 'A "place"'))  # the same at each build

    def test_scene_choices(self):
        out = landscape.scene("<g/>", "x", relief="hills", ground='<path id="banks"/>', phone='<g id="near"/>', css="high")
        self.assertNotIn(landscape.GROUND, out)
        self.assertIn('id="banks"', out)
        self.assertIn('<g class="s-wide"><g/></g><g class="s-phone"><g id="near"/></g>', out)
        self.assertIn('class="scene high"', out)
        self.assertNotIn(landscape.RELIEFS["mountains"][0], out)
        with self.assertRaises(ValueError):
            landscape.scene("<g/>", " ")

    def test_shot(self):
        out = landscape.shot("a.webp", "Four games", 1280, 720, dark="b.webp", phone=("c.webp", "d.webp", 640, 700), caption="Line")
        self.assertEqual(re.findall(r'srcset="([^"]*)"', out), ["d.webp", "c.webp", "b.webp"])  # the most precise first
        self.assertIn('<img src="a.webp" alt="Four games" width="1280" height="720" loading="lazy" decoding="async">', out)
        self.assertIn("<figcaption>Line</figcaption>", out)
        self.assertNotIn("<source", landscape.shot("a.webp", "x", 1, 1))
        self.assertNotIn("lazy", landscape.shot("a.webp", "x", 1, 1, lazy=False))
        self.assertIn('class="shot console"', landscape.shot("a.webp", "x", 1, 1, frame="console"))
        for wrong in (dict(alt=""), dict(alt="x", frame="phone")):
            with self.assertRaises(ValueError):
                landscape.shot("a.webp", width=1, height=1, **wrong)

    def test_rows(self):
        self.assertEqual(landscape.rows([("A", "one")]), '<dl class="rows"><div><dt>A</dt><dd>one</dd></div></dl>')


class Pages(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.out = Path(self.dir.name)
        self.site = sample_site.build(self.out)

    def errors(self, old, new):
        page = self.out / "landscape" / "index.html"
        text = page.read_text(encoding="utf-8")
        self.assertIn(old, text)
        page.write_text(text.replace(old, new), encoding="utf-8")
        return "\n".join(check.pages(self.out, self.site, chrome=True)[0])

    def test_the_old_look_loads_nothing_of_it(self):
        for page in ("index.html", "inner/index.html", "de/index.html"):
            text = (self.out / page).read_text(encoding="utf-8")
            self.assertNotIn("landscape", text)
            self.assertNotIn('class="scene', text)

    def test_one_look_to_a_page(self):
        link = '<link rel="stylesheet" href="../assets/landscape.css">'
        self.assertIn("neither assets/chrome.css nor", self.errors(link, ""))

    def test_both_looks_are_refused(self):
        link = '<link rel="stylesheet" href="../assets/landscape.css">'
        self.assertIn("a page has one look", self.errors(link, link + link.replace("landscape", "chrome")))

    def test_the_other_themes_picture_is_followed(self):
        self.assertIn("shot-gone.svg leads nowhere", self.errors('srcset="../assets/shot-dark.svg"', 'srcset="../assets/shot-gone.svg"'))


if __name__ == "__main__":
    unittest.main()
