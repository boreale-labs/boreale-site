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
try:
    from PIL import Image
except ImportError:  # the picture's own tests are left out
    Image = None

SITE = boreale.Site("playguard")
CATALOG = boreale.common_catalogs()["fr"]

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
            self.readable(f"{name} text", t["--text"], t["--bg"], t["--surface"], t["--sky-1"])
            for ink in ("--muted", "--link", "--accent"):
                self.readable(f"{name} {ink}", t[ink], t["--bg"], t["--surface"])
            self.readable(f"{name} button", t["--action-text"], t["--action"])

    @unittest.skipIf(Image is None, "Pillow is not installed")
    def test_over_the_picture(self):
        """The hero's text over the sky behind it, whatever the length of its
        title (a long one pushes the scene down): AA in the middle, where the
        small text is; AA for a large title from one side to the other."""
        for name, ink in (("night", NIGHT["--text"]), ("dawn", DAWN["--text"])):
            for cut in ("", "-phone"):
                picture = Image.open(ROOT / "assets" / "landscape" / f"{name}{cut}.webp").convert("RGB")
                left, wide = (320, 800) if cut else (-560, 2560)
                scale = picture.width / wide
                for start, stop, enough in ((440, 1000, 4.5), (max(left, 130), min(left + wide, 1310), 3)):
                    # Down to y=175 of the drawing, which the picture has from -420.
                    behind = picture.crop((int((start - left) * scale), 0, int((stop - left) * scale), int(595 * scale)))
                    behind = behind.resize((behind.width // 6, behind.height // 6), Image.BOX)  # no single star
                    worst = min(contrast(ink, "#%02x%02x%02x" % colour) for _, colour in behind.getcolors(1 << 20))
                    self.assertGreaterEqual(worst, enough, f"{name}{cut} from {start} to {stop}")

    @unittest.skipIf(Image is None, "Pillow is not installed")
    def test_the_picture_melts_into_the_page(self):
        for name, t in (("night", NIGHT), ("dawn", DAWN)):
            for cut in ("", "-phone"):
                picture = Image.open(ROOT / "assets" / "landscape" / f"{name}{cut}.webp").convert("RGB")
                for row, token in ((0, "--sky-1"), (picture.height - 1, "--bg")):
                    seen = picture.crop((0, row, picture.width, row + 1)).resize((1, 1), Image.BOX).getpixel((0, 0))
                    wanted = [int(t[token][i:i + 2], 16) for i in (1, 3, 5)]
                    self.assertLessEqual(max(abs(a - b) for a, b in zip(seen, wanted)), 3, f"{name}{cut} {token}: {seen}")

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
    def test_header_blurs_the_page(self):
        # A view-transition-name makes an element a backdrop root: the header's blur would see nothing behind it.
        self.assertIn("backdrop-filter: blur(", re.search(r"\.top::before \{[^}]*\}", CSS).group())
        self.assertNotIn("view-transition-name", re.sub(r"/\*.*?\*/", "", CSS, flags=re.S))

    def test_theme(self):
        out = landscape.theme()
        self.assertIn('<meta name="color-scheme" content="light dark">', out)
        self.assertEqual(out.count('name="theme-color"'), 2)

    def test_scene(self):
        out = landscape.scene('<path class="s-build" d="M0 0"/>', 'A "place"')
        ElementTree.fromstring(out)  # well formed
        self.assertIn('role="img" aria-label="A &quot;place&quot;"', out)
        self.assertIn(landscape.shore(250, 1190), out)
        self.assertNotIn("style=", out)
        self.assertLess(len(out.encode()), 3_000)

    def test_what_moves(self):
        smoke = landscape.smoke(500, 300)
        self.assertEqual(len(ElementTree.fromstring(smoke)), 3)
        script = (ROOT / "assets" / "landscape.js").read_text(encoding="utf-8")
        for kept in ("localStorage", "sessionStorage", "cookie"):  # the pause is not remembered: the sites' privacy page says so
            self.assertNotIn(kept, script)
        # Whatever a site moves is under .live, which a visitor who asked for less motion never gets, and stops under .held.
        for rule in re.findall(r"([^{}]*)\{[^{}]*animation:\s*s-(?:flame|smoke)", CSS):
            self.assertIn(".scene.live", rule)
        self.assertRegex(CSS, r"\.scene\.held \*[^{]*\{ animation-play-state: paused !important; \}")
        for light in ("night", "dawn"):
            self.assertLess((ROOT / "assets" / "landscape" / f"{light}-moves.webp").stat().st_size, 40_000)
        out = landscape.header(SITE, "fr", CATALOG, "../", "", links=[])
        self.assertRegex(out, r'<header class="top" data-pause="[^"]+" data-play="[^"]+">')

    def test_scene_choices(self):
        out = landscape.scene("<g/>", "x", ground='<path id="banks"/>', phone='<g id="near"/>', css="high", words='<text id="w"/>')
        self.assertNotIn(landscape.shore(250, 1190), out)
        self.assertIn('id="banks"', out)
        self.assertIn('<g class="s-wide"><g/></g><g class="s-phone"><g id="near"/></g>', out)
        self.assertIn('class="scene high"', out)
        self.assertNotIn('id="w"', out[out.index('id="s-place"'):out.index("</g>" + '<path id="banks"')])  # the lake does not mirror words
        with self.assertRaises(ValueError):
            landscape.scene("<g/>", " ")

    def test_drawing(self):
        for drawn in (landscape.pine(500, 120), landscape.glow(500, 440, 90), landscape.shore(0, 500)):
            ElementTree.fromstring(drawn)

    def test_header(self):
        out = landscape.header(SITE, "fr", CATALOG, "../", "", links=[("sites_soon", "#a"), ("sites_draft", "docs/")], cta=("sites_preview", "#b"),
                               github="https://github.com/boreale-labs/PlayGuard", current="sites_draft")
        self.assertRegex(out, r'<nav class="nav" id="menu" popover aria-label="PlayGuard">')
        self.assertIn('popovertarget="menu" aria-label="Menu"', out)
        self.assertEqual(out.count('aria-current="page"'), 1)
        self.assertEqual((out.count('class="nav-cta"'), out.count('class="top-cta"')), (1, 1))  # one shown at a time
        self.assertRegex(out, r'<a href="https://github.com/boreale-labs/PlayGuard" class="top-gh" aria-label="GitHub" referrerpolicy="strict-origin">')
        bare = landscape.header(SITE, "fr", CATALOG, "../", "", links=[("sites_soon", "#a")])
        for absent in ("nav-more", "top-cta", "top-gh"):
            self.assertNotIn(absent, bare)

    def test_footer(self):
        out = landscape.footer(SITE, "fr", CATALOG, "../", columns=[("Docs", [("Start", "docs/"), ("Later", None)])], about=["Free."], fine="Fine.")
        for _, group in SITE.groups:
            for other in group:
                shown = f'href="{other["url"]}fr/?utm_source=guard&amp;utm_medium=footer"' in out
                self.assertEqual(shown, other["key"] != "playguard", other["key"])
        for text in ("<span>Later</span>", "<p>Free.</p>", "<span>Fine.</span>", "Ko-fi", CATALOG["chrome_how"], CATALOG["chrome_legal"], "/fr/legal/"):
            self.assertIn(text, out)
        out = landscape.footer(SITE, "fr", CATALOG, "../", support=False, made=False, legal=("Terms", "https://example.org/terms/"))
        for text in ("Ko-fi", "footer-made", "/fr/legal/"):
            self.assertNotIn(text, out)
        self.assertRegex(out, r'<a href="https://example.org/terms/" rel="noreferrer">Terms</a>')
        self.assertNotIn(CATALOG["chrome_part_of"], landscape.footer(boreale.Site("boreale"), "fr", CATALOG, ""))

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

    def test_what_to_do_with_a_shot(self):
        four = dict(phone=("c.webp", None, 1, 1), clip=("l.mp4", "d.mp4", "pl.mp4", "pd.mp4"), catalog=CATALOG)
        out = landscape.shot("a.webp", "x", 1, 1, live="simulator/?lang=fr&rec=right", **four)
        self.assertIn('<a class="shot-play" href="l.mp4" data-dark="d.mp4" data-phone="pl.mp4" data-phone-dark="pd.mp4" '
                      f'data-stop="{CATALOG["shot_stop"]}">{CATALOG["shot_watch"]}</a>', out)
        self.assertIn(f'<a class="shot-live" href="simulator/?lang=fr&amp;rec=right">{CATALOG["shot_try"]}</a>', out)
        self.assertNotIn("shot-do", landscape.shot("a.webp", "x", 1, 1))
        self.assertNotIn("shot-play", landscape.shot("a.webp", "x", 1, 1, live="s/", catalog=CATALOG))
        for wrong in (dict(live="s/"), dict(clip=("l.mp4", "d.mp4")), {**four, "clip": ("l.mp4",)}, {**four, "phone": None}):
            with self.assertRaises(ValueError):
                landscape.shot("a.webp", "x", 1, 1, **wrong)

    def test_rows(self):
        self.assertEqual(landscape.rows([("A", "one")]), '<dl class="rows"><div><dt>A</dt><dd>one</dd></div></dl>')

    def test_what_a_phone_shows_in_less_height(self):
        for piece, ways in ((landscape.rows, ("swipe", "fold")), (landscape.steps, ("fold",)), (landscape.facts, ("swipe",))):
            for way in ways:
                self.assertRegex(piece([("A", "one")], phone=way), rf'^<[a-z]+ class="{piece.__name__} {way}">')
            with self.assertRaises(ValueError):
                piece([("A", "one")], phone="carousel")
        linked = [('<a href="docs/">A</a>', "one")]
        self.assertIn("swipe", landscape.rows(linked, phone="swipe"))
        with self.assertRaises(ValueError):  # a link in a button
            landscape.rows(linked, phone="fold")
        # A generator is read once.
        self.assertIn("<dt>A</dt>", landscape.rows(((name, "one") for name in "A"), phone="fold"))


class Removals(unittest.TestCase):
    def test_every_footer_leads_to_the_removal_requests(self):
        for language, folder in (("en-US", ""), ("pt-BR", "pt-br/"), ("zh-Hant", "zh-hant/")):
            catalog = boreale.common_catalogs()[language]
            out = landscape.footer(SITE, language, catalog, "")
            self.assertIn(f"https://boreale.dev/{folder}takedown/", out)
            self.assertIn(catalog["chrome_takedown"], out)
        out = landscape.footer(SITE, "en-US", boreale.common_catalogs()["en-US"], "", takedown=("Removals", "takedown/"))
        self.assertIn('<a href="takedown/">Removals</a>', out)
        self.assertNotIn("https://boreale.dev/takedown/", out)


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
