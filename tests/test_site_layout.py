"""tools/site_layout.py on small pages, where a browser is at hand (PLAYWRIGHT_CHROMIUM or Playwright's own): both themes
of a page in the landscape, its menus, and the pages of the old look left as they were."""

import importlib.util
import os
import socket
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
    def layout(self, look, css="", body="", options=()):
        with tempfile.TemporaryDirectory() as out:
            Path(out, "index.html").write_text(PAGE.format(look=look, css=css, body=body), encoding="utf-8")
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

    def test_a_path_starts_from_an_empty_page(self):
        # Left for another path, a page still answers for its own errors: they were said of the next. A "#…" shows it everywhere,
        # as it is a move inside the page when that page is still open.
        moved = "<script>addEventListener('hashchange', () => { throw new Error('still open'); });</script>"
        result = self.layout("chrome", body=moved, options=("--jobs", "1", "--extra", "#view"))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_an_image_from_elsewhere_is_not_waited_for(self):
        # A server that takes the call and never answers, at an address with no extension, as an image proxy's.
        with socket.create_server(("127.0.0.1", 0), backlog=64) as silent:
            image = f'<img src="http://localhost:{silent.getsockname()[1]}/?url=cover.jpg&w=240" width="24" height="24" alt="">'
            result = self.layout("chrome", body=image, options=("--wait", "networkidle"))
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_the_menus(self):
        self.assertEqual(self.layout("landscape", body=MENU % ("8px", "40px")).returncode, 0)
        result = self.layout("landscape", body=MENU % ("5000px", "10px"))
        self.assertIn("the menu #menu is out of the screen: right by", result.stdout)
        self.assertIn("the menu #menu has targets under 24px: One", result.stdout)

    def test_the_shards_together_are_one_run(self):
        # Four pages, each too wide for the screen: three parts say, between them, exactly what one run says.
        with tempfile.TemporaryDirectory() as out:
            for name in ("index", "a", "b", "c"):
                Path(out, f"{name}.html").write_text(PAGE.format(look="chrome", css="h1 { width: 3000px }", body=""), encoding="utf-8")
            env = {k: v for k, v in os.environ.items() if k not in ("SITE_AXE", "GITHUB_ACTIONS")}

            def run(*options):
                result = subprocess.run([sys.executable, str(TOOL), out, *options], capture_output=True, text=True, env=env, timeout=120)
                if "BrowserType.launch" in result.stderr:
                    self.skipTest("no browser")
                return sorted(line for line in result.stdout.splitlines() if not line.startswith("site layout"))

            whole = run()
            self.assertEqual(len(whole), 20)
            self.assertEqual(sorted(sum((run("--shard", f"{i}/3") for i in (1, 2, 3)), [])), whole)


if __name__ == "__main__":
    unittest.main()
