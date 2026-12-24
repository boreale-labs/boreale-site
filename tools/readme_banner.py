#!/usr/bin/env python3
"""The banner at the top of a project's README, in GitHub's two themes: the
site's own place, the project's name and what it is, in one line
(docs/reference.md, "The READMEs' banners").

    tools/readme_banner.py <out-dir> --site <built-site> --line "Parental controls for the Nintendo Switch"
    tools/readme_banner.py <out-dir> --place kit --name boreale-kit --mark <mark.svg> --line "..."

--site takes the scene and the name of a built site's English home page, as
tools/share_images.py does; --place, for a project without a site, one of
tools/readme_places.py's. Writes <out-dir>/banner-dark.webp and
banner-light.webp, 1920x840 for 1280x560, transparent past their corners:

    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/readme/banner-dark.webp">
      <img src=".github/readme/banner-light.webp" alt="..." width="100%">
    </picture>

--share writes <out-dir>/social-preview.jpg too, the 1280x640 picture GitHub
shows for a link to the repository (uploaded by hand in its settings).

Needs Playwright for Python with Chromium (PLAYWRIGHT_CHROMIUM=<path> for a
browser of its own) and Pillow.
"""
import argparse
import http.server
import io
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from functools import partial
from pathlib import Path

import share_images
from readme_places import GROUNDS, PLACES

from boreale_site import landscape

HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT, SCALE = 1280, 560, 1.5
QUALITY = 84
CARD, BANNER = ((HERE / "social" / name).read_text(encoding="utf-8") for name in ("card.css", "banner.css"))


def draw(origin: str, root: str, theme: str, options, out: Path, share: bool = False) -> str:
    """One theme's banner in `out`, or the share image; what is wrong with it, or nothing."""
    from PIL import Image
    from playwright.sync_api import sync_playwright

    base = origin + root
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM") or None)
        try:
            page = browser.new_context(viewport={"width": WIDTH, "height": share_images.HEIGHT if share else HEIGHT},
                                       device_scale_factor=1 if share else SCALE, color_scheme=theme,
                                       reduced_motion="reduce", bypass_csp=True).new_page()
            page.route(lambda url: not url.startswith(origin), lambda route: route.abort())
            page.goto(f"{base}?day=none", wait_until="load")
            name, mark = options.name, f"{base}readme-mark.svg"
            if options.place:
                page.evaluate("html => document.querySelector('.scene').outerHTML = html",
                              landscape.scene(PLACES[options.place](), options.place, GROUNDS.get(options.place)))
            else:
                name = name or share_images.words(page.get_attribute('meta[property="og:title"]', "content") or "")[0]
            if not options.mark:
                key = share_images.site_key(page.get_attribute('link[rel="canonical"]', "href") or "")
                mark = f"{base}assets/marks/{key}.svg"
            page.add_style_tag(content=CARD if share else CARD + BANNER)
            problem = page.evaluate(share_images.COMPOSE, {"name": name, "line": options.line, "mark": mark,
                                                           "smallest": share_images.SMALLEST})
            if problem:
                return problem
            page.wait_for_load_state("networkidle")
            if share:
                page.screenshot(path=out / "social-preview.jpg", type="jpeg", quality=share_images.QUALITY)
                return ""
            picture = Image.open(io.BytesIO(page.screenshot(omit_background=True)))
            picture.save(out / f"banner-{theme}.webp", quality=QUALITY, method=6)
            return ""
        finally:
            browser.close()


def main() -> int:
    args = argparse.ArgumentParser(description="The banner of a project's README, in both themes.")
    args.add_argument("out", type=Path)
    where = args.add_mutually_exclusive_group(required=True)
    where.add_argument("--site", type=Path, help="a built site")
    where.add_argument("--place", choices=sorted(PLACES), help="a drawing of tools/readme_places.py")
    args.add_argument("--name", help="the project's name (the site's by default)")
    args.add_argument("--mark", type=Path, help="its mark, an SVG (the site's by default)")
    args.add_argument("--line", required=True, help="what the project is, in one line")
    args.add_argument("--share", action="store_true", help="the repository's social preview too")
    options = args.parse_args()
    if options.place and not (options.name and options.mark):
        args.error("--place needs --name and --mark")
    options.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        site = Path(folder) / "site"
        if options.place:
            subprocess.run([sys.executable, str(HERE / "sample_site.py"), str(site)], check=True, stdout=subprocess.DEVNULL)
            root = "landscape/"
        else:
            shutil.copytree(options.site, site, ignore=shutil.ignore_patterns("simulator", "demo", "docs", "api"))
            root = ""
        if options.mark:
            shutil.copyfile(options.mark, site / root / "readme-mark.svg")
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(share_images.Quiet, directory=str(site)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}/"
        problems = [draw(base, root, theme, options, options.out) for theme in ("dark", "light")]
        if options.share:
            problems.append(draw(base, root, "dark", options, options.out, share=True))
        problems = [problem for problem in problems if problem]
        server.shutdown()
    for problem in problems:
        print(f"readme_banner: {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
