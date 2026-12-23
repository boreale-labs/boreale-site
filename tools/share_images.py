#!/usr/bin/env python3
"""The picture a chat or a network shows for a link to a site (og:image), in
the landscape: the site's own place at night, its name, what it is in a
sentence. One per language (docs/reference.md, "The share images").

    tools/share_images.py <built-site> <out-dir> [--language fr]... [--jobs <n>]

There is nothing to draw nor to write for it. The built home page of each
language is opened in headless Chromium, its scene kept with the site's own
rules, and its og:title, "Name — what it is", split in the name and the
sentence: a place redrawn or a title changed only needs a new run. With the
site's mark (assets/marks/, by the key its scene's page says), the card is
tools/social/card.css.

Writes <out-dir>/<language>.jpg (en-US.jpg, fr.jpg...), 1280x640, which the
site keeps in its site/assets/social/ and names with Site.share_image().

--language: only these, by their code (fr-CA); all those built by default;
--jobs: pages open at once, each in a browser of its own (3 by default).
Needs Playwright for Python with Chromium, PLAYWRIGHT_CHROMIUM=<path> for a
browser of its own, and a font with Japanese, Korean and Chinese (Noto Sans
CJK: the package fonts-noto-cjk): the sites have the system draw them.
"""
import argparse
import http.server
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import boreale_site as boreale  # noqa: E402

WIDTH, HEIGHT = boreale.SHARE_SIZE
QUALITY = 88
CARD = Path(__file__).resolve().parent / "social" / "card.css"
# The smallest the sentence is drawn on one line, in pixels, before it takes two:
# under that it cannot be read in a chat on a phone.
SMALLEST = 42
# The page becomes the card: its scene, and the words. Returns what does not fit.
COMPOSE = """async ({name, line, mark, smallest}) => {
  const scene = document.querySelector('.scene');
  if (!scene) return 'no scene on its home page (landscape.scene())';
  const card = Object.assign(document.createElement('div'), {className: 'share'});
  const words = Object.assign(document.createElement('div'), {className: 'share-words'});
  const title = Object.assign(document.createElement('p'), {className: 'share-name'});
  const icon = Object.assign(new Image(), {src: mark, alt: ''});
  const text = Object.assign(document.createElement('span'), {textContent: name});
  const sentence = Object.assign(document.createElement('p'), {className: 'share-line', textContent: line});
  title.append(icon, text);
  words.append(title, sentence);
  card.append(scene, words);
  document.body.replaceChildren(card);
  document.body.removeAttribute('class');
  await icon.decode();
  await document.fonts.ready;
  const shrink = (element, fits, least) => {
    let size = parseFloat(getComputedStyle(element).fontSize);
    while (!fits() && size > least) element.style.fontSize = `${size -= 1}px`;
    return fits();
  };
  if (!shrink(title, () => title.scrollWidth <= title.clientWidth, 64)) return `"${name}" is too long`;
  sentence.style.whiteSpace = 'nowrap';
  if (shrink(sentence, () => sentence.scrollWidth <= sentence.clientWidth, smallest)) return '';
  sentence.removeAttribute('style');
  sentence.classList.add('two');
  const {height} = sentence.getBoundingClientRect(), line_height = parseFloat(getComputedStyle(sentence).lineHeight);
  if (height > 2.5 * line_height || sentence.scrollWidth > sentence.clientWidth) return `"${line}" does not fit in two lines`;
  return '';
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def words(title: str) -> tuple[str, str]:
    """A page's og:title in the site's name and what it is, without its last full stop."""
    name, dash, line = title.partition(" — ")
    if not dash or not name.strip() or not line.strip():
        raise SystemExit(f'share_images: the title "{title}" is not "Name — what it is"')
    return name.strip(), re.sub(r"[.。]$", "", line.strip())


def site_key(address: str) -> str:
    """The key in sites.json of the site a page's canonical address is on."""
    host = urlparse(address).hostname
    for _, group in boreale.read_sites():
        for site in group:
            if urlparse(site["url"]).hostname == host:
                return site["key"]
    raise SystemExit(f"share_images: {address or 'a page without a canonical address'} is not on a site of sites.json")


def built(site: Path, asked: list[str]) -> list[str]:
    """The languages drawn: those asked for, or all those `site` has a home page in."""
    unknown = [code for code in asked if code not in boreale.CODES]
    if unknown:
        raise SystemExit(f"share_images: no language {', '.join(unknown)} (one of {', '.join(boreale.CODES)})")
    found = [code for code in boreale.CODES if (site / boreale.folder(code) / "index.html").is_file()]
    missing = [code for code in asked if code not in found]
    if missing or not found:
        raise SystemExit(f"share_images: no home page in {site} for {', '.join(missing) or 'any language'}")
    return [code for code in found if not asked or code in asked]


def draw(base: str, language: str, out: Path) -> str:
    """One language's card in <out>; what is wrong with it, or nothing."""
    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM") or None)
        try:
            # The page's own policy would refuse the card's rules.
            page = browser.new_context(viewport={"width": WIDTH, "height": HEIGHT}, color_scheme="dark",
                                       reduced_motion="reduce", bypass_csp=True).new_page()
            # Nothing but the built site: no visit counted, no other site reached.
            page.route(lambda url: not url.startswith(base), lambda route: route.abort())
            # A card outlives the feast of the day it is made on.
            page.goto(f"{base}{boreale.folder(language)}?day=none", wait_until="load")
            name, line = words(page.get_attribute('meta[property="og:title"]', "content") or "")
            key = site_key(page.get_attribute('link[rel="canonical"]', "href") or "")
            page.add_style_tag(content=CARD.read_text(encoding="utf-8"))
            problem = page.evaluate(COMPOSE, {"name": name, "line": line, "mark": f"{base}assets/marks/{key}.svg",
                                              "smallest": SMALLEST})
            if problem:
                return f"{language}: {problem}"
            page.wait_for_load_state("networkidle")
            page.screenshot(path=out / f"{language}.jpg", type="jpeg", quality=QUALITY)
            return ""
        finally:
            browser.close()


def main() -> int:
    args = argparse.ArgumentParser(description="The share images of a built site.")
    args.add_argument("site", type=Path)
    args.add_argument("out", type=Path)
    args.add_argument("--language", action="append", default=[])
    args.add_argument("--jobs", type=int, default=3)
    options = args.parse_args()
    languages = built(options.site, options.language)
    options.out.mkdir(parents=True, exist_ok=True)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(options.site)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}/"
    with ThreadPoolExecutor(max(1, options.jobs)) as pool:
        problems = [p for p in pool.map(lambda code: draw(base, code, options.out), languages) if p]
    server.shutdown()
    for problem in problems:
        print(f"share_images: {problem}", file=sys.stderr)
    print(f"share_images: {len(languages) - len(problems)} image(s) in {options.out}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
