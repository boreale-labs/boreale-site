"""The feasts' calendar (assets/feasts.js), run by node, and its drawings' rules.

    python3 -m unittest discover -s tests
"""
import json
import re
import shutil
import subprocess
import sys
import unittest
from datetime import date, timedelta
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
        for one in ask(("en", "2026-11-30"), ("fr", "2027-01-25"), ("ja", "2027-01-15"), ("en", "none"), ("en", "2026-1-1")):
            self.assertEqual(one, {"feast": None, "loaded": []})

    def test_a_feast_loads_its_drawings_with_the_same_version(self):
        self.assertEqual(ask(("en", "2026-12-24"))[0]["loaded"],
                         ["https://example.org/assets/feasts-art.js?v=1", "https://example.org/assets/feasts-light.js?v=1"])

    def test_the_rest_of_the_year_loads_its_own_drawings(self):
        self.assertEqual(ask(("en", "2027-10-31"))[0]["loaded"][0], "https://example.org/assets/feasts-year.js?v=1")

    def test_every_language_has_christmas_and_the_new_year(self):
        for day in ("2026-12-24", "2026-12-31"):
            for code, one in zip(boreale.CODES, ask(*((code, day) for code in boreale.CODES))):
                self.assertIsNotNone(one["feast"], f"{code}, {day}")

    def test_the_sleigh_is_a_troika_in_russian_until_the_new_year(self):
        self.assertEqual(self.piece("sky", "2026-12-24", ["en", "ru"]), {"en": "sleigh", "ru": "troika"})
        self.assertEqual(self.piece("sky", "2027-01-04", ["en", "ru"]), {"en": None, "ru": "troika"})

    def test_the_midnight_of_the_new_year(self):
        self.assertEqual(self.piece("boat", "2026-12-31", ["en", "ja", "ru"]), dict.fromkeys(["en", "ja", "ru"], "clock"))
        self.assertEqual(self.piece("boat", "2027-01-01", ["en", "ja"]), {"en": "clock", "ja": "mochi"})

    def test_the_fireworks_last_a_few_evenings(self):
        found = [(one["feast"] or {}).get("fireworks") for one in ask(*(("en", day) for day in ("2026-12-29", "2026-12-30", "2027-01-02", "2027-01-03")))]
        self.assertEqual(found, [None, True, True, None])

    def test_the_epiphany(self):
        self.assertEqual(self.piece("boat", "2027-01-06", ["fr", "fr-CA", "es", "es-419", "pt-BR", "de", "it", "en", "ru", "ja"]),
                         {"fr": "cake", "fr-CA": "cake", "es": "kings", "es-419": "kings", "pt-BR": "kings", "de": "kings",
                          "it": "kings", "en": None, "ru": "pine", "ja": "mochi"})
        self.assertEqual(self.piece("sky", "2027-01-06", ["it", "es"]), {"it": "befana", "es": None})

    def test_one_thing_at_a_time_in_the_sky(self):
        """The fireworks, the star of the kings and the moon each have it to themselves."""
        days = [f"2026-12-{day:02}" for day in range(1, 32)] + [f"2027-01-{day:02}" for day in range(1, 25)]
        for code in boreale.CODES:
            for day, one in zip(days, ask(*((code, day) for day in days))):
                feast = one["feast"] or {}
                self.assertLessEqual(sum(bool(feast.get(name)) for name in ("fireworks", "guide", "moon")), 1, f"{code}, {day}: {feast}")

    def test_the_kings_cake_until_the_middle_of_january(self):
        self.assertEqual([(one["feast"] or {}).get("boat") for one in ask(("fr", "2027-01-02"), ("fr", "2027-01-03"), ("fr", "2027-01-20"), ("fr", "2027-01-21"))],
                         ["clock", "cake", "cake", None])

    def boats(self, *cases):
        return [(one["feast"] or {}).get("boat") for one in ask(*cases)]

    def test_easter_and_what_follows_it(self):
        """28 March 2027 and 16 April 2028; 2 May 2027 and 16 April 2028 for the Orthodox."""
        self.assertEqual(self.boats(("en", "2027-03-28"), ("en", "2027-03-30"), ("de", "2028-04-16"), ("ru", "2027-03-28"), ("ru", "2027-05-02"), ("ru", "2028-04-16")),
                         ["eggs", None, "eggs", None, "kulich", "kulich"])
        self.assertEqual(self.boats(("fr", "2027-02-09"), ("it", "2028-02-29"), ("en", "2027-02-04")), ["mask", "mask", None])
        self.assertEqual(self.piece("sky", "2027-03-28", ["fr", "en"]), {"fr": "bells", "en": None})
        self.assertEqual(self.piece("sky", "2027-03-20", ["fr", "en"]), {"fr": None, "en": None})

    def test_the_moon_feasts(self):
        """The new year of 2027 is on 6 February in Beijing, on the 7th in Seoul."""
        self.assertEqual(self.piece("fireworks", "2027-02-05", ["zh-Hans", "zh-Hant", "ko"]), {"zh-Hans": True, "zh-Hant": True, "ko": None})
        self.assertEqual(self.boats(("ko", "2027-02-07"), ("ko", "2027-02-11"), ("ko", "2027-02-12")), ["pouch", "pouch", "roses"])
        self.assertEqual(self.piece("rise", "2027-02-20", ["zh-Hans", "en"]), {"zh-Hans": True, "en": None})
        self.assertEqual(self.boats(("zh-Hans", "2027-09-15"), ("ko", "2027-09-15"), ("ja", "2027-09-15"), ("zh-Hant", "2027-06-09")),
                         ["mooncakes", "songpyeon", "dango", "dragonboat"])

    def test_the_day_itself_wins_over_a_season(self):
        self.assertEqual(self.boats(("zh-Hans", "2027-02-13"), ("zh-Hans", "2027-02-14"), ("zh-Hans", "2027-02-15")), ["kumquat", "roses", "kumquat"])

    def test_each_language_has_its_own(self):
        self.assertEqual(self.boats(("pt-BR", "2027-02-14"), ("pt-BR", "2027-06-12"), ("pt", "2027-06-24"), ("pt-BR", "2027-06-24"), ("es", "2027-06-24"),
                                    ("fr", "2027-05-01"), ("fr-CA", "2027-05-01"), ("es-419", "2027-11-02"), ("es", "2027-11-02"), ("ru", "2027-10-31"),
                                    ("de", "2027-11-11"), ("nl", "2027-11-20"), ("nl", "2027-12-05"), ("fr", "2027-12-06"), ("ja", "2027-03-03")),
                         [None, "roses", "basil", "corn", "brazier", "muguet", None, "altar", None, None, "goose", "steamer", "steamer", "saint", "dolls"])

    def test_every_piece_is_drawn(self):
        """What the calendar names is in the drawings, over nine years."""
        days = [(date(year, 1, 1) + timedelta(n)).isoformat() for year in range(2027, 2036) for n in range(365)]
        named = {"boat": set(), "sky": set(), "shore": set(), "fall": set()}
        for code in boreale.CODES:
            for one in ask(*((code, day) for day in days)):
                for name, seen in named.items():
                    if (one["feast"] or {}).get(name):
                        seen.add(one["feast"][name])
        art = (ASSETS / "feasts-art.js").read_text(encoding="utf-8")
        year = (ASSETS / "feasts-year.js").read_text(encoding="utf-8")
        for name, seen in named.items():
            for piece in seen:
                self.assertRegex(year + art, rf"function {piece}\b|\b{piece}[:,]|const {piece} =", f"{name}: {piece}")


# Ids, and what a script looks for.
NOT_STYLED = {"f-town", "f-needles", "f-none", "f-crown", "f-hour", "f-minute", "f-mirror"}


class Drawings(unittest.TestCase):
    def test_no_inline_style(self):
        """The sites' policy refuses it (a script may still set one property)."""
        for name in ("feasts-art.js", "feasts-light.js", "feasts-year.js"):
            self.assertNotRegex((ASSETS / name).read_text(encoding="utf-8"), r"\bstyle=|setAttribute\('style'|cssText")

    def test_what_they_name_is_in_the_sheet(self):
        css = (ASSETS / "landscape.css").read_text(encoding="utf-8")
        art = "".join((ASSETS / name).read_text(encoding="utf-8") for name in ("feasts-art.js", "feasts-year.js"))
        named = set(re.findall(r"(?<![\w-])f-[a-z]+(?:-line)?(?![\w-])", art)) - NOT_STYLED
        self.assertEqual({name for name in named if f".{name}" not in css}, set())

    def test_the_pines_can_be_found(self):
        self.assertIn('class="s-build s-pine"', landscape.pine(100, 80))

    def test_the_chrome_loads_the_calendar(self):
        self.assertIn("feasts.js", (ASSETS / "chrome.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
