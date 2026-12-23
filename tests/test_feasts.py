"""The feasts' calendar (assets/feasts.js), run by node, and its drawings' rules.

    python3 -m unittest discover -s tests
"""
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import boreale_site as boreale  # noqa: E402
from boreale_site import landscape  # noqa: E402

ASSETS = ROOT / "assets"
# The page around the script: its language, its address, and what it loads.
PAGE = """
const source = require('fs').readFileSync(process.argv[1], 'utf8');
const out = JSON.parse(process.argv[2]).map(([lang, day]) => {
  const loaded = [], window = {};
  const document = { currentScript: { src: 'https://example.org/assets/feasts.js?v=1' }, documentElement: { lang },
    createElement: () => ({}), head: { append: (script) => loaded.push(script.src) } };
  new Function('window', 'document', 'location', source)(window, document, { search: day ? '?day=' + day : '' });
  return { feast: window.boreale_feast || null, loaded };
});
console.log(JSON.stringify(out));
"""


def ask(*cases):
    """What feasts.js finds for each (language, day)."""
    out = subprocess.run(["node", "-e", PAGE, str(ASSETS / "feasts.js"), json.dumps(cases)], check=True, capture_output=True, text=True)
    return json.loads(out.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not there")
class Calendar(unittest.TestCase):
    def piece(self, name, day, languages):
        return dict(zip(languages, ((one["feast"] or {}).get(name) for one in ask(*((code, day) for code in languages)))))

    def test_an_ordinary_day_loads_nothing(self):
        for one in ask(("en", "2026-11-30"), ("fr", "2027-01-15"), ("ja", "2027-01-15"), ("en", "none"), ("en", "2026-1-1")):
            self.assertEqual(one, {"feast": None, "loaded": []})

    def test_a_feast_loads_its_drawings_with_the_same_version(self):
        self.assertEqual(ask(("en", "2026-12-24"))[0]["loaded"],
                         ["https://example.org/assets/feasts-art.js?v=1", "https://example.org/assets/feasts-light.js?v=1"])

    def test_every_language_has_christmas_and_the_new_year(self):
        for day in ("2026-12-24", "2026-12-31"):
            for code, one in zip(boreale.CODES, ask(*((code, day) for code in boreale.CODES))):
                self.assertIsNotNone(one["feast"], f"{code}, {day}")

    def test_the_sleigh_is_a_troika_in_russian_until_the_new_year(self):
        self.assertEqual(self.piece("sky", "2026-12-24", ["en", "ru"]), {"en": "sleigh", "ru": "troika"})
        self.assertEqual(self.piece("sky", "2027-01-02", ["en", "ru"]), {"en": None, "ru": "troika"})

    def test_the_midnight_of_the_new_year(self):
        self.assertEqual(self.piece("boat", "2026-12-31", ["en", "ja", "ru"]), dict.fromkeys(["en", "ja", "ru"], "clock"))
        self.assertEqual(self.piece("boat", "2027-01-01", ["en", "ja"]), {"en": "clock", "ja": "mochi"})

    def test_the_epiphany(self):
        self.assertEqual(self.piece("boat", "2027-01-06", ["fr", "fr-CA", "es", "es-419", "pt-BR", "de", "it", "en", "ru", "ja"]),
                         {"fr": "cake", "fr-CA": "cake", "es": "kings", "es-419": "kings", "pt-BR": "kings", "de": "kings",
                          "it": "kings", "en": None, "ru": "pine", "ja": None})
        self.assertEqual(self.piece("sky", "2027-01-06", ["it", "es"]), {"it": "befana", "es": None})

    def test_one_thing_at_a_time_in_the_sky(self):
        """The fireworks, the star of the kings and the moon each have it to themselves."""
        days = [f"2026-12-{day:02}" for day in range(1, 32)] + [f"2027-01-{day:02}" for day in range(1, 10)]
        for code in boreale.CODES:
            for day, one in zip(days, ask(*((code, day) for day in days))):
                feast = one["feast"] or {}
                self.assertLessEqual(sum(bool(feast.get(name)) for name in ("fireworks", "guide", "moon")), 1, f"{code}, {day}: {feast}")

    def test_the_kings_cake_until_the_sunday_when_it_is_later(self):
        # The first Sunday after the new year's day: 8 January 2023, 3 January 2027.
        self.assertEqual([(one["feast"] or {}).get("boat") for one in ask(("fr", "2023-01-08"), ("fr", "2023-01-09"),
                                                                          ("fr", "2027-01-06"), ("fr", "2027-01-07"))],
                         ["cake", None, "cake", None])


# Ids, and what a script looks for.
NOT_STYLED = {"f-town", "f-needles", "f-none", "f-crown", "f-hour", "f-minute", "f-mirror"}


class Drawings(unittest.TestCase):
    def test_no_inline_style(self):
        """The sites' policy refuses it (a script may still set one property)."""
        for name in ("feasts-art.js", "feasts-light.js"):
            self.assertNotRegex((ASSETS / name).read_text(encoding="utf-8"), r"\bstyle=|setAttribute\('style'|cssText")

    def test_what_they_name_is_in_the_sheet(self):
        css = (ASSETS / "landscape.css").read_text(encoding="utf-8")
        art = (ASSETS / "feasts-art.js").read_text(encoding="utf-8")
        named = set(re.findall(r"(?<![\w-])f-[a-z]+(?:-line)?(?![\w-])", art)) - NOT_STYLED
        self.assertEqual({name for name in named if f".{name}" not in css}, set())

    def test_the_pines_can_be_found(self):
        self.assertIn('class="s-build s-pine"', landscape.pine(100, 80))

    def test_the_chrome_loads_the_calendar(self):
        self.assertIn("feasts.js", (ASSETS / "chrome.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
