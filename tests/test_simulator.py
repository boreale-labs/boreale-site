"""simulator/: the page an app runs in. Its colours are landscape.css's, its menu is sites.json's."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "simulator" / "simulator.css").read_text(encoding="utf-8")
LANDSCAPE = (ROOT / "assets" / "landscape.css").read_text(encoding="utf-8")


def tokens(block):
    return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", block))


def block(css, start):
    return css[css.index(start):].split("{", 1)[1].split("}", 1)[0]


NIGHT = tokens(block(CSS, ":root {"))
DAWN = tokens(block(CSS, ':root[data-theme="light"] {'))


def luminance(colour):
    parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in parts)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


class Look(unittest.TestCase):
    def test_the_colours_are_the_landscapes(self):
        night = tokens(block(LANDSCAPE, ":root, .ground, .footer {")) | tokens(block(LANDSCAPE, ":root {\n  color-scheme"))
        dawn = tokens(block(LANDSCAPE, "@media (prefers-color-scheme: light) {\n  :root").split("{", 1)[-1])
        for name, mine, theirs in (("night", NIGHT, night), ("dawn", DAWN, dawn)):
            for token in ("--bg", "--surface", "--text", "--muted", "--line", "--link", "--accent", "--action", "--action-text", "--sky-1"):
                self.assertEqual(mine[token], theirs[token], f"{name} {token}")

    def test_what_is_read_can_be(self):
        for name, t in (("night", NIGHT), ("dawn", DAWN)):
            for ink in ("--text", "--muted", "--muted-scene", "--link", "--accent", "--warn", "--stop"):
                for ground in ("--bg", "--surface", "--surface-2"):
                    self.assertGreaterEqual(contrast(t[ink], t[ground]), 4.5, f"{name} {ink} on {ground}")
            self.assertGreaterEqual(contrast(t["--action-text"], t["--action"]), 4.5, name)
            self.assertGreaterEqual(contrast(t["--accent-text"], t["--accent"]), 4.5, name)

    def test_both_themes_say_the_same_things(self):
        # Those that do not change with the light: the sizes.
        self.assertEqual(set(NIGHT) - set(DAWN), {"--frame", "--round", "--around", "--width"})

    def test_its_pictures_are_there(self):
        for path in set(re.findall(r'url\("(landscape/[^"]+)"\)', CSS)):
            self.assertTrue((ROOT / "assets" / path).exists(), path)


class Menu(unittest.TestCase):
    def test_sites_json_is_the_librarys(self):
        run = subprocess.run([sys.executable, str(ROOT / "tools" / "simulator_sites.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_the_script_reads_that_schema(self):
        data = json.loads((ROOT / "simulator" / "sites.json").read_text(encoding="utf-8"))
        self.assertIn(f"SCHEMA: {data['schema']},", (ROOT / "simulator" / "sites.js").read_text(encoding="utf-8"))
        for code, words in data["texts"].items():
            self.assertEqual(set(words), set(data["texts"]["en-US"]), code)
        for group in data["groups"]:
            for site in group["sites"]:
                self.assertTrue((ROOT / "assets" / "marks" / f"{site['key']}.svg").exists(), site["key"])


# sites.js in Node, on the least of a page: what it does with a good file, a newer one, none.
RUN = """
const data = JSON.parse(process.argv[1]);
class Node { constructor(n) { this.n = n; this.a = {}; this.c = []; } setAttribute(k, v) { this.a[k] = v; } append(...c) { this.c.push(...c); }
  replaceChildren(...c) { this.c = c; } closest() { return null; } get html() { return `<${this.n}${Object.entries(this.a).map(([k, v]) => ` ${k}="${v}"`).join('')}>${this.c.map((x) => x.html ?? x).join('')}</${this.n}>`; } }
globalThis.document = { createElement: (n) => new Node(n), querySelectorAll: () => [] };
globalThis.fetch = async () => { if (!data) throw new Error('offline'); return { json: async () => data }; };
const menu = new Node('div'); menu.append('kept');
require(process.argv[2]).fill(menu, { here: 'playguard', language: 'fr', home: '../fr/' }).then((ok) => console.log(ok + '\\n' + menu.html));
"""


class Script(unittest.TestCase):
    def fill(self, data):
        run = subprocess.run(["node", "-e", RUN, "--", json.dumps(data), str(ROOT / "simulator" / "sites.js")], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout

    def setUp(self):
        self.data = json.loads((ROOT / "simulator" / "sites.json").read_text(encoding="utf-8"))

    def test_the_menu(self):
        out = self.fill(self.data)
        self.assertTrue(out.startswith("true"))
        self.assertIn('<a href="../fr/" aria-current="true">', out)
        self.assertIn('href="https://atlas.boreale.dev/fr/?utm_source=guard&utm_medium=nav" referrerpolicy="strict-origin"', out)
        self.assertIn('<em class="status draft">Brouillon</em>', out)
        self.assertEqual(out.count("<img"), 10)

    def test_a_newer_file_and_none_leave_the_page_as_it_is(self):
        self.assertIn("kept", self.fill(self.data | {"schema": 99}))
        self.assertIn("kept", self.fill(None))

    def test_a_field_it_does_not_know(self):
        self.assertTrue(self.fill(self.data | {"later": 1}).startswith("true"))


if __name__ == "__main__":
    unittest.main()
