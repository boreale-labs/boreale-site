#!/usr/bin/env python3
"""The sites' screenshots, taken from the web simulators (docs/reference.md, "The screenshots").

Opens the simulator of PlayGuard (guard.boreale.dev/simulator/) and of Pulka
(shelf.boreale.dev/simulator/) in headless Chromium (Playwright), waits for the
app's first screen, and saves its canvas as a 960x540 WebP: the `playguard.webp`
and `pulka.webp` of boreale.dev's home page and of the sites' own pages.

Without --language, --theme nor --phone, that is all: English, the dark theme.
With one of them, a picture per language and theme, for a page in the landscape
(boreale_site/landscape.py's shot()), named by what it shows:

    <out-dir>/<the language's folder>/playguard-light.webp         960x540
    <out-dir>/<the language's folder>/playguard-dark.webp
    <out-dir>/<the language's folder>/playguard-phone-light.webp   640x560 (--phone)
    <out-dir>/<the language's folder>/playguard-phone-dark.webp

English's folder is <out-dir> itself, as its pages are at the site's root. The
phone's cut is a part of the screen, large enough to be read there (SHOTS'
"phone"). Those pictures are taken once the focus is in the page: the sidebar,
open at the start, covers its left side.

Everything that moves is held still, so that two runs of the same build give
the same picture: the focus without its glow
(`still_focus`), no seasonal decoration (`no_festive`), a frozen console time
and the badge's version (`version=<release>:`, a release's without a commit).
The canvas is taken once it has not changed for a moment (the demo games'
pictures come in after the first screen).

Usage:

    tools/capture_shots.py <out-dir> [--only playguard|pulka]...
        [--version playguard=1.4.0]... [--base playguard=<simulator-url>]...
        [--tab playguard=console]...
        [--language fr|all]... [--theme light|dark|both] [--phone] [--jobs <n>]

--only: the shots taken (all by default);
--version: the version the badge shows, per shot (the release the shot is for;
    without it the badge shows the build's own, with its commit);
--base: another simulator than the published one (`.../pr-<n>/simulator/` of a
    pull request, or a local build) for a shot;
--tab: another first tab than the shot's own, per shot;
--language: a language the shots are taken in, by its code (fr-CA), or all
    fifteen (English by default);
--theme: the app's theme, or both (with --language or --phone, both by default);
--phone: the phone's cut too;
--jobs: simulators open at once, each in a browser of its own (2 by default).
Needs Playwright for Python with Chromium and Pillow, PLAYWRIGHT_CHROMIUM=<path>
for a browser of its own.
"""
import argparse
import calendar
import io
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import boreale_site as boreale  # noqa: E402

WIDTH, HEIGHT = 960, 540
# The phone's cut, the size to give landscape.shot(phone=...).
PHONE = (640, 560)
THEMES = ("light", "dark")
# The console's frozen time, "Thursday, October 8" at 16:00 UTC (the browser's time zone is UTC too).
NOW = calendar.timegm((2026, 10, 8, 16, 0, 0))
# How long the canvas must stay as it is, and how long it is waited for, in seconds.
STILL_FOR = 1.5
GIVE_UP = 45
START_UP = 180

# phone: the part of the app's 1280x720 screen the phone's cut shows (x, y, width, height), in PHONE's proportions.
SCREEN = (1280, 720)
SHOTS = {
    "playguard": {
        "base": "https://guard.boreale.dev/simulator/",
        "tab": "",
        "params": {"still_focus": "1", "no_festive": "1"},
        "phone": (100, 85, 640, 560),
    },
    "pulka": {
        "base": "https://shelf.boreale.dev/simulator/",
        "tab": "catalogue",
        "params": {"still_focus": "1", "no_festive": "1"},
        "phone": (163, 205, 505, 442),
    },
}


def per_shot(values: list[str], what: str) -> dict[str, str]:
    """`shot=value` arguments as a dict; an unknown shot or a malformed one is an error."""
    out = {}
    for item in values:
        shot, sep, value = item.partition("=")
        if not sep or shot not in SHOTS or not value:
            raise SystemExit(f"{what}: '{item}' is not <{'|'.join(SHOTS)}>=<value>")
        out[shot] = value
    return out


def simulator_url(name: str, version: str | None = None, base: str | None = None, tab: str | None = None,
                  language: str = "en-US", theme: str = "dark") -> str:
    """The simulator's address for a shot: its settings are in the URL (the app's web/README.md)."""
    shot = SHOTS[name]
    params = {"lang": language, "theme": theme, "now": str(NOW)}
    params.update({k: v for k, v in shot["params"].items() if v})
    chosen = tab if tab is not None else shot["tab"]
    if chosen:
        params["tab"] = chosen
    if version:
        params["version"] = f"{version}:"
    return f"{base or shot['base']}?{urlencode(params)}"


def file_name(name: str, language: str, theme: str, phone: bool = False) -> str:
    """Where a shot goes in the folder, when a language, a theme or the phone's cut was asked for."""
    return f"{boreale.folder(language)}{name}{'-phone' if phone else ''}-{theme}.webp"


def to_webp(png: bytes, box: tuple[int, int, int, int] | None = None) -> bytes:
    """The canvas' picture, 960x540, as a WebP (the size the pages give their <img>); with a `box` of the app's screen,
    that part of it, in PHONE's size."""
    from PIL import Image

    with Image.open(io.BytesIO(png)) as image:
        image = image.convert("RGB")
        if box:
            sx, sy = image.width / SCREEN[0], image.height / SCREEN[1]
            x, y, w, h = box
            image = image.resize(PHONE, Image.Resampling.LANCZOS, box=(x * sx, y * sy, (x + w) * sx, (y + h) * sy))
        else:
            image = image.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        image.save(out, "WEBP", quality=88, method=6)
        return out.getvalue()


def capture(page, name: str, url: str) -> bytes:
    """The canvas of one simulator once its first screen is up and it has stopped changing."""
    page.goto(url, wait_until="load")
    # The page marks itself when the app's first screen is ready (data-playguard, data-pulka);
    # 'error' is its failure. A selector, not a script: the page's policy forbids eval.
    page.locator(f"body[data-{name}=ready], body[data-{name}=running], body[data-{name}=error]").wait_for(
        state="attached", timeout=START_UP * 1000
    )
    if page.locator(f"body[data-{name}=error]").count():
        raise SystemExit(f"{name}: the simulator did not start ({url})")
    return still(page, f"{name} ({url})")


def still(page, what: str) -> bytes:
    """The canvas once it has stopped changing."""
    canvas = page.locator("#canvas")
    last, since, start = b"", time.monotonic(), time.monotonic()
    while True:
        page.wait_for_timeout(300)
        now = canvas.screenshot(type="png")
        if now != last:
            last, since = now, time.monotonic()
        elif time.monotonic() - since >= STILL_FOR:
            return last
        if time.monotonic() - start > GIVE_UP:
            raise SystemExit(f"{what}: the screen never stood still")


def in_page(page, name: str, before: bytes) -> bytes:
    """The canvas with the focus moved from the sidebar into the page: the sidebar closes and leaves it whole."""
    page.locator("#canvas").focus()
    page.keyboard.press("ArrowRight")
    after = still(page, name)
    if after == before:
        raise SystemExit(f"{name}: the focus did not move into the page, whose left side the sidebar covers")
    return after


def take(name: str, url: str, files: dict[str, tuple | None], out: Path, inside: bool = False) -> None:
    """One simulator, in a browser of its own, and its `files`: their name, and the part of the screen they show (the
    phone's cut) or None (all of it). `inside`: with the focus in the page, not on the first screen's open sidebar."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM") or None,
            args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        context = browser.new_context(
            viewport={"width": 1600, "height": 1000}, locale="en-US", timezone_id="UTC", reduced_motion="reduce"
        )
        # The footer's clock is the browser's: it shows the frozen time too.
        context.clock.set_fixed_time(datetime.fromtimestamp(NOW, timezone.utc))
        page = context.new_page()
        picture = capture(page, name, url)
        if inside:
            picture = in_page(page, name, picture)
        browser.close()
    for file, box in files.items():
        data = to_webp(picture, box)
        target = out / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print(f"{target}: {len(data)} bytes from {url}", flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path, help="the folder the WebP files go to")
    parser.add_argument("--only", action="append", choices=list(SHOTS), default=[])
    parser.add_argument("--version", action="append", default=[])
    parser.add_argument("--base", action="append", default=[])
    parser.add_argument("--tab", action="append", default=[])
    parser.add_argument("--language", action="append", choices=["all", *boreale.CODES], default=[], metavar="CODE")
    parser.add_argument("--theme", choices=[*THEMES, "both"])
    parser.add_argument("--phone", action="store_true")
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args(argv)
    versions, bases, tabs = per_shot(args.version, "--version"), per_shot(args.base, "--base"), per_shot(args.tab, "--tab")
    named = bool(args.language or args.theme or args.phone)
    languages = boreale.CODES if "all" in args.language else list(dict.fromkeys(args.language)) or ["en-US"]
    themes = THEMES if args.theme in (None, "both") else (args.theme,)

    args.out.mkdir(parents=True, exist_ok=True)
    work = []
    for name in dict.fromkeys(args.only or SHOTS):
        for language in languages:
            for theme in themes if named else ("dark",):
                url = simulator_url(name, versions.get(name), bases.get(name), tabs.get(name), language, theme)
                files = {file_name(name, language, theme) if named else f"{name}.webp": None}
                if args.phone:
                    files[file_name(name, language, theme, phone=True)] = SHOTS[name]["phone"]
                work.append((name, url, files, args.out, named))
    # Playwright's sync API is one browser to a thread.
    with ThreadPoolExecutor(max(1, args.jobs)) as pool:
        for done in [pool.submit(take, *item) for item in work]:
            done.result()
    return 0


if __name__ == "__main__":
    sys.exit(main())
