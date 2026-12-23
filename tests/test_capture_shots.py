"""tools/capture_shots.py: the simulator's address, the arguments, the picture. No browser is started."""

import importlib.util
import io
import tempfile
import unittest
from unittest import mock
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SPEC = importlib.util.spec_from_file_location("capture_shots", Path(__file__).resolve().parent.parent / "tools" / "capture_shots.py")
shots = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(shots)


def query(url: str) -> dict[str, str]:
    return {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}


class UrlTest(unittest.TestCase):
    def test_the_state_is_held_still(self):
        q = query(shots.simulator_url("playguard"))
        self.assertEqual((q["lang"], q["theme"], q["still_focus"], q["no_festive"]), ("en-US", "dark", "1", "1"))
        self.assertEqual(q["now"], str(shots.NOW))

    def test_the_first_screen_is_the_shots_own(self):
        self.assertNotIn("tab", query(shots.simulator_url("playguard")))
        self.assertEqual(query(shots.simulator_url("pulka"))["tab"], "catalogue")
        self.assertEqual(query(shots.simulator_url("playguard", tab="console"))["tab"], "console")

    def test_a_release_has_no_commit(self):
        self.assertEqual(query(shots.simulator_url("playguard", version="1.4.0"))["version"], "1.4.0:")
        self.assertNotIn("version", query(shots.simulator_url("playguard")))

    def test_another_simulator(self):
        url = shots.simulator_url("playguard", base="https://guard.boreale.dev/pr-9/simulator/")
        self.assertTrue(url.startswith("https://guard.boreale.dev/pr-9/simulator/?"))


    def test_a_language_and_a_theme(self):
        q = query(shots.simulator_url("pulka", language="pt-BR", theme="light"))
        self.assertEqual((q["lang"], q["theme"]), ("pt-BR", "light"))


class NamesTest(unittest.TestCase):
    def test_a_file_is_in_its_languages_folder(self):
        self.assertEqual(shots.file_name("playguard", "en-US", "dark"), "playguard-dark.webp")
        self.assertEqual(shots.file_name("pulka", "zh-Hant", "light", phone=True), "zh-hant/pulka-phone-light.webp")

    def test_what_is_taken(self):
        def files(*args):
            with mock.patch.object(shots, "take") as take, tempfile.TemporaryDirectory() as out:
                self.assertEqual(shots.main([out, *args]), 0)
            return [f for call in take.call_args_list for f in call.args[2]]
        self.assertEqual(files(), ["playguard.webp", "pulka.webp"])  # as before the options
        self.assertEqual(files("--only", "pulka", "--theme", "light"), ["pulka-light.webp"])
        self.assertEqual(files("--only", "pulka", "--language", "fr", "--phone"),
                         ["fr/pulka-light.webp", "fr/pulka-phone-light.webp", "fr/pulka-dark.webp", "fr/pulka-phone-dark.webp"])
        self.assertEqual(len(files("--language", "all", "--phone")), 2 * 15 * 2 * 2)


class ArgumentsTest(unittest.TestCase):
    def test_a_value_per_shot(self):
        self.assertEqual(shots.per_shot(["playguard=1.4.0", "pulka=2.0.0"], "--version"), {"playguard": "1.4.0", "pulka": "2.0.0"})

    def test_an_unknown_shot_or_no_value_is_refused(self):
        for bad in ("atlas=1", "playguard", "playguard="):
            with self.assertRaises(SystemExit):
                shots.per_shot([bad], "--version")


class PictureTest(unittest.TestCase):
    def test_the_picture_is_960_by_540_webp(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        png = io.BytesIO()
        Image.new("RGB", (1208, 680), (10, 20, 30)).save(png, "PNG")
        with Image.open(io.BytesIO(shots.to_webp(png.getvalue()))) as image:
            self.assertEqual((image.format, image.size), ("WEBP", (960, 540)))

    def test_the_phones_cut(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed")
        for name, shot in shots.SHOTS.items():
            x, y, w, h = shot["phone"]
            self.assertTrue(x + w <= 1280 and y + h <= 720, name)
            self.assertAlmostEqual(w / h, 640 / 560, places=2, msg=name)
            screen = Image.new("RGB", (1408, 792), (255, 0, 0))  # the canvas as the browser shows it, larger
            screen.paste((0, 0, 255), tuple(round(v * 1.1) for v in (x, y, x + w, y + h)))
            png = io.BytesIO()
            screen.save(png, "PNG")
            with Image.open(io.BytesIO(shots.to_webp(png.getvalue(), shot["phone"]))) as image:
                self.assertEqual(image.size, (640, 560))
                self.assertGreater(image.convert("RGB").getpixel((320, 280))[2], 200)
                self.assertGreater(image.convert("RGB").getpixel((6, 6))[2], 200)


if __name__ == "__main__":
    unittest.main()
