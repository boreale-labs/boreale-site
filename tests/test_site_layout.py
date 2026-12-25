"""tools/site_layout.py on small pages, where a browser is at hand (PLAYWRIGHT_CHROMIUM or Playwright's own): both themes
of a page in the landscape, its menus, and the pages of the old look left as they were."""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "site_layout.py"
# In the dark theme only: a block wider than any screen.
PAGE = """<!doctype html><html lang="en"><head><title>A page</title><meta name="viewport" content="width=device-width">
<link rel="stylesheet" href="assets/{look}.css"><style>{css}</style></head><body><main><h1>A page</h1>{body}</main></body></html>"""
WIDE = "@media (prefers-color-scheme: dark) { h1 { width: 3000px } }"
MENU = """<button popovertarget="menu" style="width:80px;height:40px">Menu</button>
<div id="menu" popover style="position:fixed;inset:auto;margin:0;left:%s;top:60px;width:200px"><a href="#a" style="display:block;height:%s">One</a></div>"""


@unittest.skipIf(importlib.util.find_spec("playwright") is None, "Playwright is not installed")
class Themes(unittest.TestCase):
    def layout(self, look, css="", body="", more=None, options=()):
        with tempfile.TemporaryDirectory() as out:
            Path(out, "index.html").write_text(PAGE.format(look=look, css=css, body=body), encoding="utf-8")
            for name, text in (more or {}).items():
                Path(out, name).write_text(PAGE.format(look=look, css=css, body=text), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k not in ("SITE_AXE", "GITHUB_ACTIONS")}
            result = subprocess.run([sys.executable, str(TOOL), out, *options], capture_output=True, text=True, env=env, timeout=120)
        if "BrowserType.launch" in result.stderr:
            self.skipTest("no browser")
        self.assertNotIn("Traceback", result.stderr)
        return result

    def test_the_dark_theme_of_the_landscape(self):
        result = self.layout("landscape", WIDE)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("iPhone (402px, dark) /: ", result.stdout)
        self.assertNotIn("iPhone (402px) /", result.stdout)

    def test_the_old_look_is_opened_once(self):
        result = self.layout("chrome", WIDE, MENU % ("5000px", "10px"))
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertNotIn("both themes", result.stdout)

    def test_the_texts_at_200_percent(self):
        self.assertEqual(self.layout("landscape", "p { font-size: 0.875rem }", "<p>Small</p>").returncode, 0)
        result = self.layout("landscape", "p { font-size: 14px }", "<p>Small</p>")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('texts at 200%) /: texts that stay small, their size in pixels: p "Small" (14px)', result.stdout)
        result = self.layout("landscape", "div { overflow: hidden } p { width: 20rem; white-space: nowrap }", "<div><p>Cut</p></div>")
        self.assertIn('cut at the edge of the screen: p "Cut" by', result.stdout)

    def test_a_path_has_its_own_page(self):
        # A page left for another still answers for its own requests: its errors were said of the next.
        once = "<script>if (window.name) throw new Error('opened after ' + window.name); window.name = location.pathname;</script>"
        result = self.layout("chrome", body=once, more={"next.html": once}, options=("--jobs", "1"))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_the_menus(self):
        self.assertEqual(self.layout("landscape", body=MENU % ("8px", "40px")).returncode, 0)
        result = self.layout("landscape", body=MENU % ("5000px", "10px"))
        self.assertIn("the menu #menu is out of the screen: right by", result.stdout)
        self.assertIn("the menu #menu has targets under 24px: One", result.stdout)


if __name__ == "__main__":
    unittest.main()
