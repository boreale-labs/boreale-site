#!/usr/bin/env python3
"""A website's layout on phones, a tablet and a desktop (README.md), the
same check for each of Boréale's sites.

Serves a built site (its tools/build_site.py <out-dir>) and opens each page in
headless Chromium (Playwright), failing when one:

- is wider than the screen (a long word, a table, a header that does not
  fit): the page scrolls sideways;
- throws (site.js, lang.js);
- has a target under 24px a finger cannot hit (WCAG 2.2, 2.5.8);
- has a field under 16px on a phone (iOS zooms into it when it is touched);
- has a scene (assets/landscape.js) that throws once it moves, or whose button does not stop it.

Every page on a small phone (320), an iPhone (402x874), a phone in landscape
(874x402), a tablet (1024) and a desktop (1440); images and videos not
loaded (their boxes are in the pages), the pages that send their visitor on
at once (<meta http-equiv="refresh">) left out. With SITE_AXE set to
axe-core's axe.min.js, also what axe finds against WCAG 2.2 A and AA on an
iPhone, on every page.

A site of many pages chooses fewer: --wide, the pages the other screens see
besides the iPhone, which sees them all; --axe-english, axe on the English
pages and each other language's home page alone (their texts, not their
layout nor their colours, differ).

A page in the landscape (assets/landscape.css) is opened in both its themes,
light and dark, by every check above; any other page once, as it has one look.
Its texts are seen at 200% too, the size a visitor asks for in the browser, on
an iPhone and on a desktop (Chromium, the light theme, the pages of --wide):
not wider than the screen, and none that stays small, its size in pixels.
Its menus (a button that opens a popover: Boréale's sites, the languages) are
opened too, on one page of each language, as they are the same on the others:
inside the screen, their targets, axe. What a page only draws near the screen
(content-visibility: auto) is drawn whole for axe. The scene is seen moving on the home page, on an iPhone and
on a desktop, in each browser; every other check asks for less motion.

Usage:

    library/boreale-site/tools/site_layout.py <site-dir> [--skip <dir>]...
        [--skip-page <glob>]... [--extra <path>]... [--extra-if <dir>]
        [--wait load|networkidle] [--wide <glob>]... [--axe-english]
        [--jobs <n>] [--browser chromium|firefox|webkit]...
        [--shard <i>/<n>] [--report <file.json>]

--skip: a folder of the site not walked for pages (assets/ always is);
--skip-page: a page left out, its path (fr/docs/dev/) matching the glob;
--extra: a page opened besides those found (an explorer's view behind a
#hash), only when <site-dir>/<dir> of --extra-if is there (its data built);
--wait: when a page is measured, at its load (the default) or once its
requests are done (a page that reads its data);
--wide: a page the small phone, the phone in landscape, the tablet and the
desktop open too, its path in its language (docs/config/, '' for the home
page) matching the glob, in each language; without it, they open every page;
--axe-english: axe on every English page and each other language's home
page, rather than every page;
--jobs: pages open at once (SITE_LAYOUT_JOBS, 6 by default);
--browser: the browsers the pages are opened in (Chromium by default), axe in
the first one only. Playwright's Firefox has no phone mode: there, a phone is
its screen's size and its touch;
--shard: one part of n of the check, for n machines at once: a share of the
pages of about the same work, the home page's scene in the first part; the n parts together are the whole
check, each page on the same screens as in one run;
--report: also what was checked and found, as JSON, for tools/layout_summary.py.
Needs Playwright for Python with those browsers, PLAYWRIGHT_CHROMIUM=<path>
for a Chromium of its own.
"""
import argparse
import asyncio
import fnmatch
import functools
import http.server
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

from playwright.async_api import Error as PlaywrightError
from playwright.async_api import async_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from boreale_site import LANGUAGES  # noqa: E402

ARGS = argparse.ArgumentParser(description="A built site's layout on phones, a tablet and a desktop.")
ARGS.add_argument("site")
ARGS.add_argument("--skip", action="append", default=[])
ARGS.add_argument("--skip-page", action="append", default=[])
ARGS.add_argument("--extra", action="append", default=[])
ARGS.add_argument("--extra-if")
ARGS.add_argument("--wait", choices=["load", "networkidle"], default="load")
ARGS.add_argument("--wide", action="append", default=[])
ARGS.add_argument("--axe-english", action="store_true")
ARGS.add_argument("--jobs", type=int, default=int(os.environ.get("SITE_LAYOUT_JOBS") or 6))
ARGS.add_argument("--browser", action="append", choices=["chromium", "firefox", "webkit"], default=[])


def part(text):
    """`--shard 2/4`: (2, 4)."""
    i, _, n = text.partition("/")
    if not (i.isdigit() and n.isdigit() and 1 <= int(i) <= int(n)):
        raise argparse.ArgumentTypeError(f"{text}: <i>/<n> with 1 <= i <= n")
    return int(i), int(n)


ARGS.add_argument("--shard", type=part, default=(1, 1))
ARGS.add_argument("--report")
OPTIONS = ARGS.parse_args()
SITE = OPTIONS.site
AXE = os.environ.get("SITE_AXE")
AXE_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
# (name, width, height, a phone): the iPhone first, which sees every page.
SCREENS = [("iPhone", 402, 874, True), ("small phone", 320, 640, True), ("phone in landscape", 874, 402, True),
           ("tablet", 1024, 768, False), ("desktop", 1440, 900, False)]
# A visitor's own text size, 200% of the browser's, and the least a text is then: 14px, the smallest there is, has grown well over it.
LARGE = 32
LARGE_LEAST = 18
# A page may leave what is far from the screen undrawn (content-visibility: auto); axe reads what is drawn, and finds
# false faults in the rest (targets with no room, colours with no background): it is drawn whole before axe reads it.
DRAWN = "* { content-visibility: visible !important; }"
FOLDERS = [d for _, d, _, _ in LANGUAGES if d]
# Images and videos not loaded: their boxes are in the pages.
MEDIA = "**/*.{png,webp,jpg,jpeg,gif,mp4,webm}"
# Another site's address: its images often have no extension (an image proxy's), and one slow to answer held the page past its 30 s.
ELSEWHERE = re.compile(r"^https?://(?!127\.0\.0\.1[:/])")
REFRESH = re.compile(r"<meta\b[^>]*http-equiv=[\"']?refresh", re.IGNORECASE)
# The page's look with two themes (docs/reference.md, "The landscape").
LANDSCAPE = re.compile(r"<link\b[^>]*\bassets/landscape\.css\b", re.IGNORECASE)
# A home page's scene, which moves (docs/reference.md, "Motion").
SCENE = re.compile(r"<div\b[^>]*\bclass=\"scene\b")
# The page's menus (Boréale's sites, the languages), wherever its look puts them.
MENUS = "button[popovertarget]:visible"

# What a page reports: how wide it is, what is wider than the screen (its
# width: on a phone, the page's viewport widens to the page), the targets
# under 24px, the fields under 16px.
MEASURE = """(screen) => {
  const out = { width: document.documentElement.scrollWidth, wide: [], small: [], fields: [] };
  if (out.width > screen + 1) {
    // The widest elements not inside something that scrolls on its own.
    for (const e of document.querySelectorAll('body *')) {
      if (e.getBoundingClientRect().right <= screen + 1) continue;
      let a = e.parentElement, clipped = false;
      for (; a && a !== document.body; a = a.parentElement) {
        if (getComputedStyle(a).overflowX !== 'visible') { clipped = true; break; }
      }
      if (!clipped) out.wide.push(`${e.tagName.toLowerCase()} "${(e.textContent || '').trim().slice(0, 40)}"`);
      if (out.wide.length >= 3) break;
    }
  }
  for (const e of document.querySelectorAll('a[href], button')) {
    const r = e.getBoundingClientRect();
    if (r.width && r.height && (r.width < 24 || r.height < 24) && getComputedStyle(e).display !== 'inline')
      out.small.push(`${e.tagName.toLowerCase()} "${(e.textContent || '').trim().slice(0, 30)}"`);
  }
  for (const e of document.querySelectorAll('input, select, textarea')) {
    if (['checkbox', 'radio', 'hidden', 'range', 'color'].includes(e.type) || !e.getClientRects().length) continue;
    if (parseFloat(getComputedStyle(e).fontSize) < 16) out.fields.push(e.id || e.name || e.tagName.toLowerCase());
  }
  return out;
}"""

# The texts smaller than `least`, those of a drawing and those out of sight left out.
STAYED = """(least) => {
  const out = new Map(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) {
    const e = walk.currentNode.parentElement, text = walk.currentNode.data.trim();
    if (!text || e.closest('svg, script, style, noscript, template, .sr') || !e.checkVisibility()) continue;
    const size = parseFloat(getComputedStyle(e).fontSize);
    const name = e.tagName.toLowerCase() + (e.classList.length ? '.' + e.classList[0] : '');
    if (size < least && !out.has(name)) out.set(name, `${name} "${text.slice(0, 30)}" (${Math.round(size * 10) / 10}px)`);
  }
  return [...out.values()].slice(0, 12);
}"""

# The texts cut at the screen's edge: out of it, in what neither scrolls nor widens the page.
CUT = """(screen) => {
  const out = [];
  for (const e of document.querySelectorAll('h1, h2, h3, h4, p, a, button, dt, dd, summary, label')) {
    const r = e.getBoundingClientRect();
    if (!r.width || r.right <= screen + 1 || e.closest('svg, [aria-hidden="true"], .skip, .sr') || !e.checkVisibility()) continue;
    let a = e.parentElement;
    while (a && getComputedStyle(a).overflowX === 'visible') a = a.parentElement;
    if (a && ['hidden', 'clip'].includes(getComputedStyle(a).overflowX) || getComputedStyle(e).position === 'fixed' || e.closest('.top'))
      out.push(`${e.tagName.toLowerCase()} "${(e.textContent || '').trim().slice(0, 40)}" by ${Math.round(r.right - screen)}px`);
  }
  return out.slice(0, 5);
}"""

# An open menu: what of it is out of the screen (it may scroll inside), and
# its targets under 24px.
MENU = """(id) => {
  const menu = document.getElementById(id), r = menu.getBoundingClientRect(), out = { outside: [], small: [] };
  if (!menu.matches(':popover-open')) return null;
  const { clientWidth: w, clientHeight: h } = document.documentElement;
  for (const [side, by] of [['left', -r.left], ['top', -r.top], ['right', r.right - w], ['bottom', r.bottom - h]])
    if (by > 1) out.outside.push(`${side} by ${Math.round(by)}px`);
  if (menu.scrollWidth > menu.clientWidth + 1) out.outside.push(`its content by ${menu.scrollWidth - menu.clientWidth}px`);
  for (const e of menu.querySelectorAll('a[href], button')) {
    const b = e.getBoundingClientRect();
    if (b.width && b.height && (b.width < 24 || b.height < 24)) out.small.push((e.textContent || '').trim().slice(0, 30));
  }
  return out;
}"""


def in_language(path):
    """A page's path in its language: its folder (fr/, zh-hant/) removed."""
    first, _, rest = path.partition("/")
    return rest if first in FOLDERS else path


def english(path):
    """An English page, or another language's home page (fr/)."""
    return path.partition("/")[0] not in FOLDERS or in_language(path).partition("#")[0] == ""


def landscape(path):
    """Whether a page has the landscape's two themes."""
    file = Path(SITE, path.partition("#")[0].partition("?")[0])
    file = file / "index.html" if file.is_dir() else file
    return file.is_file() and bool(LANDSCAPE.search(file.read_text(encoding="utf-8")))


def with_menus(paths):
    """One page of each language (the shortest path), whose menus are opened."""
    first = {}
    for path in sorted(paths, key=lambda p: (len(p), p)):
        folder = path.partition("/")[0]
        first.setdefault(folder if folder in FOLDERS else "", path)
    return set(first.values())


async def open_menus(page):
    """Each menu of the page, open in its turn: its id."""
    for button in await page.locator(MENUS).all():
        menu = await button.get_attribute("popovertarget")
        await button.click()
        yield menu
        await page.keyboard.press("Escape")


async def new_context(browser, screen, theme, **options):
    """A visitor on `screen`, whose system asks for `theme`."""
    _, width, height, phone = screen
    if browser.browser_type.name != "firefox":  # which refuses the option
        options["is_mobile"] = phone
    # In English, so the first visit stays on the page asked for (assets/lang.js).
    context = await browser.new_context(viewport={"width": width, "height": height}, has_touch=phone,
                                        locale="en-US", color_scheme=theme, reduced_motion="reduce",
                                        **options)
    await context.route(MEDIA, lambda route: route.abort())
    await context.route(ELSEWHERE, lambda route: route.abort() if route.request.resource_type in ("image", "media") else route.fallback())
    return context


def shares(found, wide, count):
    """The site's pages in `count` parts of about the same work, the same in every part's own run: the longest pages first,
    each to the part with the least so far. A page's work is its size, on as many screens as open it."""
    def work(path):
        file = Path(SITE, path.partition("#")[0].partition("?")[0])
        file = file / "index.html" if file.is_dir() else file
        return ((file.stat().st_size if file.is_file() else 0) + 20_000) * (len(SCREENS) if path in wide else 1)

    parts, loads = [set() for _ in range(count)], [0] * count
    for path in sorted(found, key=lambda p: (-work(p), p)):
        lightest = loads.index(min(loads))
        parts[lightest].add(path)
        loads[lightest] += work(path)
    return parts


def pages():
    """Every page found (but those that send their visitor on and those
    left out), and the --extra ones."""
    found = []
    for root, dirs, files in os.walk(SITE):
        dirs[:] = [d for d in dirs if d != "assets" and d not in OPTIONS.skip]
        for f in files:
            if not f.endswith(".html"):
                continue
            file = os.path.join(root, f)
            with open(file, encoding="utf-8") as text:
                if REFRESH.search(text.read()):
                    continue
            path = os.path.relpath(file, SITE).replace(os.sep, "/").removesuffix("index.html")
            if not any(fnmatch.fnmatchcase(path, glob) for glob in OPTIONS.skip_page):
                found.append(path)
    extra = not OPTIONS.extra_if or os.path.isdir(os.path.join(SITE, OPTIONS.extra_if))
    return sorted(found) + (OPTIONS.extra if extra else [])


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    """Several pages open at once ask for hundreds of files. The usual queue
    of 5 connections drops the ones over it, and a browser that asks again a
    few seconds later reports a file that failed, or a page never done."""
    request_queue_size = 512


def serve():
    handler = functools.partial(Quiet, directory=SITE)
    server = Server(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_address[1]}/"


async def each(context, paths, visit):
    """`visit(page, path)` for each path, OPTIONS.jobs pages at once. Between two paths a page goes to about:blank: one still
    asking for a file throws when it is left (WebKit: "due to access control checks"), which would be said of the next path, and
    "#…" alone would not load again. A new page for each path does it too, but takes over twice as long in Firefox and WebKit."""
    queue = list(reversed(paths))

    async def worker():
        page = await context.new_page()
        while queue:
            await visit(page, queue.pop())
            await page.goto("about:blank")
        await page.close()

    await asyncio.gather(*(worker() for _ in range(max(1, min(OPTIONS.jobs, len(paths))))))


async def check(browser, base, screen, theme, paths, menus, failures):
    """The `paths` on a screen in a theme, the menus opened on `menus`."""
    name, width, _, phone = screen
    if browser.browser_type.name != "chromium":
        name = f"{browser.browser_type.name}, {name}"
    context = await new_context(browser, screen, theme)
    found = {}

    async def visit(page, path):
        errors = []
        thrown = lambda e: errors.append(str(e))  # noqa: E731
        page.on("pageerror", thrown)
        await page.goto(base + path, wait_until=OPTIONS.wait)
        m = await page.evaluate(MEASURE, width)
        where = f"{name} ({width}px{', dark' if theme == 'dark' else ''}) /{path}"
        problems = []
        if path in menus:
            async for menu in open_menus(page):
                o = await page.evaluate(MENU, menu)
                if o is None:
                    problems.append(f"{where}: the menu #{menu} does not open")
                    continue
                if o["outside"]:
                    problems.append(f"{where}: the menu #{menu} is out of the screen: {', '.join(o['outside'])}")
                if o["small"]:
                    problems.append(f"{where}: the menu #{menu} has targets under 24px: {', '.join(o['small'])}")
        page.remove_listener("pageerror", thrown)
        if m["width"] > width + 1:
            problems.append(f"{where}: {m['width']}px wide: " + ", ".join(m["wide"]))
        if m["small"]:
            problems.append(f"{where}: targets under 24px: {', '.join(m['small'])}")
        if phone and m["fields"]:
            problems.append(f"{where}: fields under 16px (iOS zooms into them): {', '.join(m['fields'])}")
        problems.extend(f"{where}: {e}" for e in errors)
        found[path] = problems

    await each(context, paths, visit)
    await context.close()
    failures.extend(p for path in paths for p in found.get(path, []))


async def large(browser, base, screen, paths, menus, failures):
    """The `paths` for a visitor whose browser has its texts at 200%, the menus opened on `menus`."""
    name, width, _, _ = screen
    context = await new_context(browser, screen, "light")
    found = {}

    async def visit(page, path):
        client = await context.new_cdp_session(page)
        await client.send("Page.setFontSizes", {"fontSizes": {"standard": LARGE, "fixed": LARGE * 13 // 16}})
        await page.goto(base + path, wait_until=OPTIONS.wait)
        where = f"{name} ({width}px, texts at 200%) /{path}"
        m = await page.evaluate(MEASURE, width)
        problems = [f"{where}: {m['width']}px wide: " + ", ".join(m["wide"])] if m["width"] > width + 1 else []
        cut = await page.evaluate(CUT, width)
        if cut:
            problems.append(f"{where}: cut at the edge of the screen: {', '.join(cut)}")
        stayed = await page.evaluate(STAYED, LARGE_LEAST)
        if path in menus:
            async for menu in open_menus(page):
                o = await page.evaluate(MENU, menu)
                if o is None or o["outside"]:
                    problems.append(f"{where}: the menu #{menu} " + (f"is out of the screen: {', '.join(o['outside'])}" if o else "does not open"))
                stayed += [s for s in await page.evaluate(STAYED, LARGE_LEAST) if s not in stayed]
        if stayed:
            problems.append(f"{where}: texts that stay small, their size in pixels: {', '.join(stayed)}")
        await client.detach()
        found[path] = problems

    await each(context, paths, visit)
    await context.close()
    failures.extend(p for path in paths for p in found.get(path, []))


async def accessible(browser, base, theme, paths, menus, failures):
    """axe on the `paths` in a theme, on an iPhone, and on the open menus on `menus`."""
    # axe is a script added to the page, which the site's CSP refuses.
    context = await new_context(browser, SCREENS[0], theme, bypass_csp=True)
    source = open(AXE, encoding="utf-8").read()
    found = {}

    async def axe(page, where, inside=None):
        violations = await page.evaluate("""([tags, inside]) => axe.run(inside || document, {
            runOnly: { type: 'tag', values: tags }, resultTypes: ['violations'] })
          .then((r) => r.violations.map((v) => ({ id: v.id, help: v.help,
            where: v.nodes.slice(0, 3).map((n) => n.target.join(' ')) })))""", [AXE_TAGS, inside])
        return [f"axe {where}: {v['id']} ({v['help']}): {', '.join(v['where'])}" for v in violations]

    async def visit(page, path):
        await page.goto(base + path, wait_until=OPTIONS.wait)
        await page.add_style_tag(content=DRAWN)
        await page.add_script_tag(content=source)
        where = f"/{path}{' (dark)' if theme == 'dark' else ''}"
        found[path] = await axe(page, where)
        if path in menus:
            async for menu in open_menus(page):
                found[path] += await axe(page, f"{where}, the menu #{menu} open", f"#{menu}")

    await each(context, paths, visit)
    await context.close()
    failures.extend(p for path in paths for p in found.get(path, []))


async def moving(browser, base, failures):
    """The home page's scene, for a visitor who did not ask for less motion: alive, stopped by its button, then again;
    on a phone on an ordinary day, on the last screen on Christmas Eve, and on a day the rest of the year's drawings are for."""
    for screen, day in ((SCREENS[0], "none"), (SCREENS[-1], "2026-12-24"), (SCREENS[-1], "2027-10-31")):
        name, width, height, phone = screen
        more = {} if browser.browser_type.name == "firefox" else {"is_mobile": phone}
        context = await browser.new_context(viewport={"width": width, "height": height}, has_touch=phone, locale="en-US",
                                            color_scheme="dark", reduced_motion="no-preference", **more)
        page = await context.new_page()
        where = f"{browser.browser_type.name}, {name}: what moves in the scene"
        page.on("pageerror", lambda e, where=where: failures.append(f"{where}: {e}"))
        await page.goto(f"{base}?day={day}", wait_until="load")
        try:
            if day != "none":
                await page.wait_for_selector(".scene .f-boat", state="attached", timeout=15_000)
            for held in (False, True, False):
                await page.wait_for_selector(f".scene.live{'.held' if held else ':not(.held)'}", state="attached", timeout=15_000)
                box = await page.locator(".s-pause").bounding_box()
                if not box or min(box["width"], box["height"]) < 24 or box["x"] < 0 or box["x"] + box["width"] > width:
                    failures.append(f"{where}: its button is not on the screen, or under 24px: {box}")
                await page.locator(".s-pause").click(timeout=5_000)
        except PlaywrightError as e:
            failures.append(f"{where}: {str(e).splitlines()[0]}")
        await context.close()


async def main():
    started = time.monotonic()
    index, count = OPTIONS.shard
    found = pages()
    wide = [p for p in found if any(fnmatch.fnmatchcase(in_language(p), g) for g in OPTIONS.wide)] \
        if OPTIONS.wide else found
    # This part's pages. Every list is made on the whole site, menus included, and each part takes its own pages of them: the
    # parts together check what one run does.
    mine = shares(found, set(wide), count)[index - 1]

    def ours(paths):
        return [p for p in paths if p in mine]

    axe = [p for p in found if english(p)] if OPTIONS.axe_english else found
    both = {p for p in found if landscape(p)}
    # The light theme, Playwright's own, for every page; the dark one for those that have it.
    themes = [("light", found)] + ([("dark", both)] if both else [])
    names = list(dict.fromkeys(OPTIONS.browser)) or ["chromium"]
    home = Path(SITE, "index.html")
    base = serve()
    failures = []
    async with async_playwright() as p:
        for name in names:
            path = os.environ.get("PLAYWRIGHT_CHROMIUM") if name == "chromium" else None
            browser = await p[name].launch(executable_path=path or None)
            if index == 1 and home.is_file() and SCENE.search(home.read_text(encoding="utf-8")):
                await moving(browser, base, failures)
            for theme, has in themes:
                for screen in SCREENS:
                    whole = [p for p in (found if screen is SCREENS[0] else wide) if p in has]
                    if ours(whole):
                        await check(browser, base, screen, theme, ours(whole), with_menus(both.intersection(whole)), failures)
                if AXE and name == names[0]:
                    whole = [p for p in axe if p in has]
                    if ours(whole):
                        await accessible(browser, base, theme, ours(whole), with_menus(both.intersection(whole)), failures)
            if name == "chromium":
                whole = [p for p in wide if p in both]
                for screen in (SCREENS[0], SCREENS[-1]) if ours(whole) else ():
                    await large(browser, base, screen, ours(whole), with_menus(whole), failures)
            await browser.close()
    for f in failures:
        print(f"::error::{f}" if os.environ.get("GITHUB_ACTIONS") else f)
    pages_of, wide_of, axe_of, both_of = (len(ours(list(paths))) for paths in (found, wide, axe, both))
    others = f"{pages_of} pages on {len(SCREENS)} screens" if wide is found else \
        f"{pages_of} pages on an iPhone, {wide_of} on each of {len(SCREENS) - 1} other screens"
    print(f"site layout{f' {index}/{count}' if count > 1 else ''}: {others}" + (f", {axe_of} with axe" if AXE else "")
          + (f", {both_of} in both themes" if both_of else "")
          + (f", in {', '.join(names)}" if names != ["chromium"] else "") + f", {len(failures)} problem(s)")
    if OPTIONS.report:
        with open(OPTIONS.report, "w", encoding="utf-8") as report:
            json.dump({"schema": 1, "shard": index, "shards": count, "pages": pages_of, "screens": len(SCREENS),
                       "browsers": names, "axe": axe_of if AXE else 0, "both_themes": both_of,
                       "seconds": round(time.monotonic() - started), "problems": failures}, report)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
