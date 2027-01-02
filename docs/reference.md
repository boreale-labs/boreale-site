# boreale-site, in detail

Every piece, how a site uses it and what it checks. Back to the [README](../README.md);
how to compose a page in the landscape is in [design.md](design.md).

## What is here

| Path | What |
|---|---|
| `sites.json` | Boréale's sites, in the order and groups of the header's menu: `key`, `name`, `url`, `utm` (its `utm_source`), `repo` (where its releases are), `status`: none when released, `preview` (early preview) or `draft` as chosen, `soon` as last known (a site with a `repo` and no `status` is "coming soon" while GitHub shows no release that is not a pre-release; `status` is only what the menu shows when GitHub cannot be read, e.g. `SITE_OFFLINE=1`). `schema` 1; a reader treats another schema as no list and leaves unknown fields aside. |
| `works-with.json` | What works with Boréale's apps, which the apps and sites read: `entries` of `key`, `name`, `kind` (`companion`, `app`, `integration`), `by`, `ours`, `url` (a page, in https, never a file to download), `about` (the fifteen languages), `with` (keys of `sites.json`), `platforms` (`switch`, `switch2`), and optionally `detect`, what shows it is there: `nro` (paths from the SD card's root), `module` (its `bl:link` module), `integration` (the Home Assistant integration's retained message). `schema` 1; a reader treats another schema as no list, leaves unknown fields aside and skips an entry of a `kind` it does not know. `boreale_site.check_works_with()` checks it, in the library's tests. To list a project: its code is public under a free licence and released (or its page is online), its author says it works with the app or Boréale saw it, it carries no keys, signature patches or copied games and downloads none, and it gets around no parental control; `by` names its author. It is removed when the author asks or the project is gone. |
| `i18n/<language>.json` | The texts every site uses (the menu of Boréale's sites, the language button), in the fifteen languages. A site's catalog does not repeat them: the build stops if it does. |
| `assets/` | Copied into each built site's `assets/`: the fonts (SIL Open Font License, the flags' CC-BY 4.0), each site's mark (`marks/`), Umami's tracker (`umami.js`), `lang.js`, `boreale.css` (the brand's colours and fonts, the language menu, the menu of Boréale's sites) and `boreale.js` (where the two menus open). A site that has one of them too stops the build. |
| `boreale_site/` | Python's standard library only (but `product.py`, below): the languages (English as `en-US`, the consoles' and the apps' code), flags and dates, `fill()`, the two menus, the links out and their UTM tags (`Site`, `untagged()` for Markdown served as it is), the projects' latest releases read from GitHub at build time, which also decide "coming soon" (`latest_versions()`), the common assets and catalogs; `boreale_site.check`, the checks every built site passes. |
| `boreale_site/product.py`, `boreale_site/product.js` | The website of a console app (below, "An app's site"); the script is copied into its `assets/` by the build, not into the other sites'. Needs Python-Markdown. |
| `assets/chrome.css`, `assets/chrome.js` | v4's page chrome, PlayGuard's look: the header, the sky, the container and the sections' rhythm, buttons, the pill, the card, the footer (below). Loaded after `boreale.css`; a site that does not load them is untouched. |
| `assets/landscape.css`, `boreale_site/landscape.py` | The landscape: the look that replaces the v4 chrome, site after site, with a night and a dawn theme (below). A page that keeps `chrome.css` is untouched. |
| `tools/sample_site.py`, `tools/sample/` | The reference pages (a home and an inner page in the v4 chrome, `landscape/` and `parts/` in the landscape, in the fifteen languages) built with the helpers. Not copied to a site. |
| `assets/landscape/`, `tools/draw_landscape.py` | The landscape's sky, mountains and lake, at night and at dawn, what moves in them, and what draws them. |
| `assets/landscape.js` | What moves in a home page's scene, and the button that stops it. `chrome.js` loads it, once the page is there. |
| `assets/feasts.js`, `assets/feasts-art.js`, `assets/feasts-light.js`, `assets/feasts-year.js` | The feasts: which one it is today for the page's language; on their days only, their drawings and their light, those from January to November by themselves. |
| `simulator/`, `tools/simulator_sites.py` | The look and the menu of the page an app runs in: the simulators, Aurore's demo (below). Not copied to a site. |
| `docs/design.md` | How to compose a site in the landscape: the guide of whoever builds or edits one. |
| `tools/share_images.py`, `tools/social/` | The picture shown for a link to a site, in each language, drawn from the site's own scene (below). |
| `tools/readme_banner.py`, `tools/readme_places.py`, `tools/social/banner.css` | The banner at the top of a project's README, in GitHub's two themes (below). |
| `tools/chrome_layout.py` | The chrome's measures in a browser (72px header, two rows, 88px rhythm, 1180px) on the sample or a built site. |
| `tools/site_layout.py` | Each page on phones, a tablet and a desktop (Playwright), and axe-core against WCAG 2.2 AA (below). |
| `tools/doc_stamp.py` | Stamps a translated page of a project's `docs/` with the hash of the English page it was translated from, for the site to say when the English one has changed since. Run from the project: `python3 library/boreale-site/tools/doc_stamp.py docs/<language>/<page>.md`. |

## In a site

```python
sys.path.insert(0, str(ROOT / "library" / "boreale-site"))
import boreale_site as boreale

site = boreale.Site("atlas", os.environ.get("SITE_URL"))  # its entry in sites.json
catalogs = boreale.catalogs(ROOT / "site" / "i18n")       # its texts and the common ones
...
values["switcher"] = site.switcher(language, catalog, root, boreale.latest_versions())
# or with the site's own wordmark and home: site.switcher(..., brand=..., home=...)
values["languages"] = site.languages(language, catalog, root, path)
values["audience"] = site.audience(root)                  # before_send="name": the site's own filter, after the common one
page = site.links_out(boreale.fill(template, values))
...
shutil.copytree(ROOT / "site" / "assets", out / "assets")
boreale.copy_assets(out)
```

Its template loads, in `<head>`:

```html
<link rel="stylesheet" href="{{root}}assets/boreale.css">
<link rel="stylesheet" href="{{root}}assets/site.css">
<script src="{{root}}assets/lang.js"></script>
<script src="{{root}}assets/boreale.js" defer></script>
```

A page that is not dark (a simulator's light theme) loads `boreale.css` too and
sets its own `color-scheme` and colours on `:root` after it: the two menus and
their buttons keep the night whatever the page around them (but in the
landscape, below, where they follow the theme).

### The language

`lang.js` keeps the language chosen in the header's menu (`boreale-lang` in
the browser's storage: the folder, `en-US` for English) and, in `<head>`
before the page is drawn:

- sends an English page that has a translation (its `<link rel="alternate"
  hreflang>`, or the home page marked `data-first-visit`) to the language
  chosen, at the same place (`?query#hash`);
- on a first visit, nothing chosen, sends the English home page
  (`data-first-visit`) to the browser's language when the site has it;
- choosing a language in the menu opens the page at the same `#hash` in it;
- the page not found, either one `404.html` per language's folder (the
  English one marked `data-lost="{{root}}"`, which sends to the others), or one
  `404.html` holding a `<div class="not-found" data-lang="…" lang="…">` per
  language (`data-lang` the code or the folder, the English one shown, the
  others `hidden`): the block of the address' folder, else the one chosen, else
  the browser's, with `<html lang>` and the title in it;
- `window.boreale.lang` (the folder chosen, or `null`) and
  `window.boreale.browser()` (the browser's folder, `null` for English) for the
  site's own scripts.

It never reads `document.referrer`: every page sends none. A site that kept the
choice under a key of its own moves it to `boreale-lang` once, in a script of
`<head>` that runs before `lang.js`.

### The checks

Its `tools/check_site.py` calls `boreale_site.check.pages()` and
`boreale_site.check_catalogs()` before its own checks:

```python
errors, count = check.pages(Path(out), site,
                            skip=("assets", "data"),      # folders not walked, wherever they are
                            apart=("simulator",),         # built apart: not walked, links into them not followed
                            tracker=os.environ.get("SITE_NOINDEX") != "1",   # a preview counts no one
                            base=os.environ.get("SITE_BASE"))  # where the root's 404.html is served
errors += boreale.check_catalogs(Path("site/i18n"), optional={"en-US": {"doc_untranslated"}})
```

`pages()` follows every link and image to the site (relative, from its root,
or the site's own address), and every `#anchor`, into the same page or another;
a `#fragment` holding a `/` is a view of a page's script (`explore/#steam/popular`).
A page that only sends its visitor on (`<meta http-equiv="refresh">`) needs
neither policy nor tracker, but sends no referrer either. An event handler
attribute (`onclick=`) is reported: the policy blocks it. `check_catalogs()`'s
`optional` keys, by language, may be left out or empty.

`pages()` also takes `budget=`, the most bytes a page may load at once: its HTML
and what it names that the browser fetches at once from the site (scripts,
stylesheets, images not set to `loading="lazy"`). A page over it is reported with
its weight; none by default.

For a site of tens of thousands of pages, `jobs=os.cpu_count()` shares them between as many processes: the same
errors, in the same order. One by default.

### The links out

`tools/check_links.py <built-dir>` follows the links to other sites of a built site (each address once, HEAD then GET,
redirects followed) and fails on those that lead nowhere now: a 404 or 410, an error that stays after a second try,
an address that does not resolve, a certificate that does not hold. A server that turns a program away (401, 403, 429,
999) is reported but not counted, and placeholder addresses (`example.org`, `localhost`, private networks) are left
out. It reaches the network, so it is not part of `check_site.py`: the reusable workflow `links.yml` runs it, and a
site calls that weekly (`on: schedule`, `workflow_dispatch`) with its `build` script; a failed run is the report.

### The sites as served

`tools/check_live.py` watches the sites of `sites.json` as they answer now (a site added there is watched with no change
to the script): the certificate (the handshake holds, and it stays valid for 14 days more, `--cert-days`), the home page
and the pages of the same site it links to (200, the Content-Security-Policy with its `connect-src`, the no-referrer
rule; the simulators, built apart, are left out) and the links out of those pages, followed as `check_links.py` does.
`--only KEY` and `--skip KEY` narrow it. This repository's own workflow `watch.yml` runs it every day
(`on: schedule`, `workflow_dispatch`); a failed run is the report. Standard library only.

### Lighthouse

`tools/check_lighthouse.py` runs Lighthouse (performance, accessibility, best practices, SEO) on the home page of each site of
`sites.json`, as a phone and as a desktop, and writes a Markdown report (`--report`) and the scores (`--json`). A score under
its threshold (`THRESHOLDS` in the script, a little under today's scores; `--threshold phone.performance=60` changes one) or a
page that could not be measured is a problem; a score under its threshold is measured once more and the better run is kept,
since performance is noisy. The workflow `lighthouse.yml` runs it every Monday (`on: schedule`, `workflow_dispatch`, with an
`only` input): the report is the run's summary and the artifact `lighthouse`, and a failed run is the alert. Node and a Chrome
are needed (the runner has both); Lighthouse is pinned in the script (`LIGHTHOUSE`).

### Search engines

`site.indexing(language, path, lost=False, languages=None)` writes a page's
canonical address and `hreflang`, `site.sitemap(paths, languages=None,
lastmod=None)` the `sitemap.xml`.

A page that a language shows in English (documentation not translated, English
release notes) is not that language's page: give both the codes that have it in
their own words, `languages=["en-US", "fr"]` to `indexing()` and
`{path: codes}` to `sitemap()`. The page stays where it is, its canonical is the
English one, it gives no `hreflang` and the others and the sitemap leave it out.
`lang.js` then leaves a visitor on the English page.

`lastmod` is `{path: "YYYY-MM-DD"}` or `{path: {code: date}}`, from the source's
real date: `boreale_site.changed(root, *paths, rev="HEAD")` reads it from git,
and gives `None` (no `lastmod`) in a shallow clone, so the workflow checks out
with `fetch_depth: 0`. Never the build's date.

The app sites (`product.py`) do all of this by themselves.

### llms.txt

`site.llms(title, summary, descriptions, links=())` writes the site's
[`llms.txt`](https://llmstxt.org/): the title, a one-line summary, the page in each
language (`descriptions`: language code to what that page says, in its own language)
and, under "Elsewhere", the pages that go with it (`links`: name, address, what). A
site writes it next to `sitemap.xml` in its build (not in a preview, `SITE_NOINDEX=1`,
which should not be read either) and its `check_site.py` calls `check.llms(out, site)`:
the title and summary are there, each line is a `- [name](address): what` link,
the pages of the site itself exist, and no address of e-mail appears.

### The layout

The workflow checks the submodule out (`submodules: true`) and runs
`library/boreale-site/tools/site_layout.py <site-dir>`: every page on five
screens, axe on an iPhone (`SITE_AXE=<axe.min.js>`), the pages that send their
visitor on at once left out; wider than the screen, a script that throws, a
target under 24px, a field under 16px on a phone (iOS zooms) fail. A page in the landscape (it loads `landscape.css`) goes through all of it in both themes, and its menus
(each visible `<button popovertarget>`) are opened on one page of each language: inside the screen, targets of 24px, axe. Its texts are
seen at 200% as well, the size a visitor asks for in the browser (Chromium, an iPhone and a desktop, the pages of `--wide`): nothing
wider than the screen, cut at its edge, or left small by a size in pixels. In a site's CSS, a text's size is in `rem` and the width a
layout changes at in `em` (`matchMedia` too); a drawing's own texts, in an `<svg>`, keep its units. Any
other page is opened once, as before; there is nothing to set. A site of
many pages chooses fewer:

| Option | What |
|---|---|
| `--skip <dir>` | A folder not walked (`assets/` never is). |
| `--skip-page <glob>` | A page left out, its path matching (`[!f]*/docs/dev/*`; `404.html` when it is built for another path, `SITE_BASE`, and loads unstyled from the root). |
| `--extra <path>`, `--extra-if <dir>` | A page opened besides those found (a view behind a `#hash`), when `<dir>` is built. |
| `--wait load\|networkidle` | Measured at the page's load, or once its requests are done. |
| `--wide <glob>` | The pages the four other screens open too, by their path in each language (`''` the home page, `docs/config/`); the iPhone opens them all. Without it, every screen opens every page. |
| `--axe-english` | axe on the English pages and each other language's home page, not every page. |
| `--jobs <n>` | Pages open at once (`SITE_LAYOUT_JOBS`, 6 by default). |
| `--browser chromium\|firefox\|webkit` | The browsers the pages are opened in, several times for several (Chromium by default; the workflow's `browsers`, which installs them). axe runs in the first one. |

`PLAYWRIGHT_CHROMIUM=<path>` points at a browser of its own.

## An app's site

PlayGuard's and Pulka's sites are built the same way: a home page, the documentation (`docs/*.md` and its translations)
in two versions (the latest release's, out of its tag, and main's), the changelog with what is coming, search, a 404,
a sitemap, the releases' Atom feed and `llms.txt`. `boreale_site/product.py` does all of it (its first lines say what
it reads in the repository and which environment variables); the app's `tools/build_site.py` subclasses `Product`:

```python
from boreale_site import product

class Pulka(product.Product):
    key, name = "pulka", "Pulka"                       # sites.json, resources/i18n/<language>/pulka.json
    repo_url = "https://github.com/boreale-labs/Pulka"
    docs = [("getting-started", "guide"), ("config", "reference")]
    faq = ["what", "own"]                              # faq_<q>_q and faq_<q>_a of site/i18n/
    simulator_url = "https://pulka.boreale.dev/simulator/"

    def home_page(self, t, lang, to_root, assets): ...  # (body, hero)
    def nav(self, t, lang, home, path): ...             # (the header's links, the current one's key)
    def llms_intro(self, t, version): ...               # llms.txt's first lines

sys.exit(Pulka(__doc__).main())
```

The rest of what an app may change (screenshots, additions to a documentation page, the policy, the footer's bug link)
is the methods under "What an app may change". The build needs `CHANGELOG.md`, `.release-please-manifest.json`,
`site/assets/` (its `site.css` and `site.js`, no `product.js`), `branding/icon.svg` and `mark.svg`, and in `images/`
`apple-touch-icon.png`, `favicon.ico`, `icon-192.png` and `icon-512.png`. A page loads `site.js` then `product.js`:
`site.js` keeps what is the app's alone, `product.js` has the documentation's search, the larger screenshots, the copy
buttons, the changelog's "what changed since", and makes `.table` and `[data-scrolls]` reachable by the keyboard while
they scroll.

## The screenshots

`tools/capture_shots.py <out-dir>` takes the screenshots of the home pages
from the web simulators of PlayGuard and Pulka as they are published
(`guard.boreale.dev/simulator/`, `pulka.boreale.dev/simulator/`): the app's
canvas, in English and the dark theme unless told otherwise, its first tab chosen, the focus without
its glow, no seasonal decoration and a frozen console time, so that two runs of
the same build give the same picture. It writes `playguard.webp` and
`pulka.webp`, 960x540, the size the pages give their `<img>`. Playwright
for Python with Chromium and Pillow are needed (`PLAYWRIGHT_CHROMIUM=<path>` for
a browser of its own).

| Option | What |
|---|---|
| `--only <shot>` | One shot (`playguard`, `pulka`); both without it. |
| `--version <shot>=1.4.0` | The version the badge shows (a release's, without a commit); the build's own without it. |
| `--base <shot>=<url>` | Another simulator: a pull request's (`.../pr-<n>/simulator/`) or a local build. |
| `--tab <shot>=console` | Another first tab than the shot's own (Today for PlayGuard, Catalogue for Pulka). |
| `--language <code>` | A language (`fr-CA`), several times, or `all` fifteen; English without it. |
| `--theme light\|dark\|both` | The app's theme; both as soon as `--language` or `--phone` is given. |
| `--phone` | The phone's cut too: a part of the screen, 640x560, large enough to be read there. |
| `--jobs <n>` | Simulators open at once (2 by default). |

With `--language`, `--theme` or `--phone`, the files are named by what they show, in the languages' folders of a built site
(English at the root): `playguard-light.webp`, `fr/playguard-dark.webp`, `fr/playguard-phone-light.webp`. Everything a page in the
landscape needs, and its picture:

```sh
library/boreale-site/tools/capture_shots.py site/assets/shots --only playguard --version playguard=1.4.0 \
    --language all --theme both --phone
```

```python
shots = f"{root}assets/shots/{boreale.folder(language)}playguard"
landscape.shot(f"{shots}-light.webp", catalog["shot_alt"], 960, 540, dark=f"{shots}-dark.webp",
               phone=(f"{shots}-phone-light.webp", f"{shots}-phone-dark.webp", 640, 560))
```

`.github/workflows/shots.yml` runs it (`workflow_call` for an app's release
workflow, once the new simulator is published, `workflow_dispatch` by hand; `languages`, `theme` and `phone` are the
options above) and
keeps the files as the artifact `shots`; the pages that show them take them
from there.

## The landscape

Each site opens on a place of its own (a bridge, a sledge, a house), and all of them stand
on the shore of one lake: under the aurora in the dark theme, at sunrise in the light one, as the
visitor's system asks. **[docs/design.md](design.md) says how to compose a site with it**: the order of a page, how to
draw a place, how to write, what to avoid, the last look before it goes online. This is the reference of its calls.

A page takes this look by loading `landscape.css` **where `chrome.css` was**, with its own header and footer
(`landscape.header()`, `landscape.footer()`: `Site.header()`'s and `Site.footer()`'s arguments) and the same `chrome.js`.
Both looks are served until every site has moved; then `chrome.css` goes.

```html
{{theme}}                    <!-- landscape.theme(root), instead of <meta name="theme-color">; without root on a page with no scene -->
<link rel="stylesheet" href="{{root}}assets/boreale.css">
<link rel="stylesheet" href="{{root}}assets/landscape.css">
<link rel="stylesheet" href="{{root}}assets/site.css">
...
{{sky}}                      <!-- landscape.sky(); another page than the home keeps site.sky() -->
  {{header}}                 <!-- landscape.header(site, language, catalog, root, path, links, cta, github) -->
  <section class="hero">     <!-- another page than the home: class="hero hero-inner" -->
    <h1>…</h1>
    <p class="lede">…</p>
    <div class="actions"><a class="button primary" href="…">…</a><a class="button" href="…">…</a><small>…</small></div>
  </section>
  {{scene}}                  <!-- landscape.scene(place, label) -->
</div>
<main id="main">
  <section class="section">{{facts}}</section>
  <section class="section split"><div class="section-head"><h2>…</h2><p>…</p></div>{{sources}}</section>
  <section class="section split middle"><div class="section-head"><h2>…</h2><p>…</p></div>{{statistics}}</section>
  <div class="ground"><section class="section"><div class="section-head"><h2>…</h2></div><div class="actions">…</div></section></div>
</main>
{{footer}}                   <!-- landscape.footer(site, language, catalog, root, columns, about, fine) -->
```

- **`landscape.header(...)`**: one row on every screen, which follows the page. Up to 1200px its links, the call to action
  and GitHub are a menu under a button, a popover that opens without script.
- **`landscape.scene(place, label, ground=None, phone=None, words="", css="")`**: the common sky, aurora,
  mountains and lake, and the site's `place` on the shore, which the lake mirrors. `place` is SVG in a drawing of
  1440 by 660 that stands on `landscape.HORIZON` (486). From 940px of screen all of it shows; a phone shows its middle, so what
  matters stands between `landscape.SAFE`'s edges (425 to 1015), or the site gives a `phone` drawing (760px and under).
  `ground` replaces the common land (`landscape.shore(250, 1190)`) by one or more others: two banks for a bridge.
  `words` are texts (`s-text`), not mirrored. `label` says what the picture shows, translated: the scene is one image to a
  screen reader, its words included.
- **To draw it**: `landscape.pine(x, height)`, `landscape.glow(x, y, radius)` (the light of a window, before it), `landscape.smoke(x, y)` (over a chimney, before it), `landscape.shore(start, stop)`,
  and the classes that follow the theme: `s-build`, `s-build-2`, `s-window`, `s-land`, `s-water`, `s-glint`, `s-steel` (fills), `s-line`
  (a stroke of steel), `s-text`. No `style=""` and no id starting with `s-`. The scene goes up behind the end of the hero by
  `--scene-rise` (0.34 of its height): what is drawn above y=225 meets the text; a site that draws higher sets a smaller
  one, on `css`'s class. A long title pushes the scene down, it never covers it.
- **The picture behind** is `assets/landscape/`, night and dawn, whole and a phone's part (13 to 42 KB, one fetched; `theme(root)`
  asks for it early). `tools/draw_landscape.py` draws it (numpy, Pillow): change it there, not in the files. Its first row is
  `--sky-1`, its last `--bg`; `tests/test_landscape.py` holds both, and the contrast of the hero's text over it.
- **`landscape.shot(light, alt, width, height, dark=None, caption=None, phone=None, frame="", lazy=True, live=None, clip=None, catalog=None)`**:
  a screenshot in the visitor's theme, the only one fetched. `phone=(light, dark, width, height)` is
  another cut for 600px and under. `frame="console"` puts it in a console's body. An empty `alt`
  stops the build. `check.pages()` follows every file a `<picture>` names. Two things to do with it, astride its lower edge, so that
  they add next to no height: `live`, the simulator's address on this very screen ("Try this screen": its settings, and the steps to it in
  `rec=`), and `clip`, a few silent seconds of it in use, one for each theme and each cut ("Watch": `chrome.js` plays them in the
  picture's place until "Stop", and fetches nothing before; the page's CSP needs `media-src 'self'`). Both take their names from `catalog`.
- **`tools/clips.py`** records those clips from a simulator (`record()`), whole or following the action on a phone's cut (`write()`):
  the script that takes a site's screenshots calls it.
- **`landscape.facts([(name, text), ...])`**, three or four things to know at once; **`landscape.rows([(name, text), ...])`**, a list;
  **`landscape.steps([(title, text), ...])`**, what to do in order.
- **Less height on a phone** (600px and under; a wider screen shows no difference): `phone="fold"` on `rows()` and `steps()` makes each name a
  button that opens its text, as the footer's columns do; `phone="swipe"` on `rows()` and `facts()` makes them one row to swipe through, the next one
  showing at the edge. In a site's own markup: `class="fold"` on the list, `class="fold-one"` on a title and what follows it, `class="swipe"` on
  any list or grid, or around whole `.section`s (each picture then goes over its words). `chrome.js` folds, and gives a row the keyboard; without script everything
  is open, and a browser that can still finds the words of a closed text.
- **Classes**: `.hero` (`.hero-inner`), `.lede`, `.actions` (with `<small>` for a line under the buttons), `.button` (`.primary`), `.section`
  (`.narrow`; `.split`: title left, content right, `.flip` the other way, `.middle` centred on each other), `.section-head`,
  `.section-text`, `.ground` (a panel of night in both themes; the footer goes on from one that ends the page), `.cards`/`.card` (`.wide`;
  the link in its `h3` covers it), `.questions` (its `<details>`), `.table` (around a `<table>`), `pre`, `code`, `.wrap`. Not carried over from the
  v4 chrome: `.eyebrow`, `.pill-eyebrow`, `.band`, `.sky-home` and its canvas, the cards' glow, the reveal.
- **Tokens**: `--bg`, `--surface`, `--text`, `--muted`, `--line`, `--edge`, `--link`, `--accent`, `--action`, `--ground`, `--round`, `--round-card`,
  `--round-small`; a site's own colour takes both values, the light one in `@media (prefers-color-scheme: light)`. The brand's `--snow`,
  `--night`, `--abyss`... do not follow the theme: not for a page's text.
- **Motion**: the light comes up once at the opening, a menu settles under its button, the home page's scene is alive, nothing else moves
  by itself, and nothing at all with `prefers-reduced-motion`.
- **The scene alive** (`landscape.js`, 6 KB and a picture of 19 to 30 KB, fetched after the page's load): a canvas over the picture draws the same one,
  its first frame identical, its curtains, clouds and water moving a little (`assets/landscape/*-moves.webp` says what moves and where). 30 frames a
  second at most, never sharper than the picture. The place's own details are CSS under `.scene.live`: `.s-flame` on a group (a light that
  wavers), `landscape.smoke()`, or the site's ([What moves](design.md#what-moves)). The button (`chrome_pause`, `chrome_play`, on `landscape.header()`) and
  the scene out of view or the page hidden give the scene `.held`, which pauses them all; the choice is not kept, as nothing is stored. No canvas
  where a processor would have to draw it, where the visitor saves data, or once the device cannot follow: the picture stays still, the details go on.
- <a id="the-feasts"></a>**The feasts**: the scene of a home page keeps the feasts of **its language**, on the visitor's own clock. Nothing is stored nor sent.
  - `feasts.js` (5 KB compressed) is the calendar, which names the pieces of the day. In December: snow, the place's pines lit, the tallest one a great
    tree, a town under the mountains, the full moon, lanterns on the lake, a boat, and the sleigh (the troika in Russian). The new year: fireworks, and a clock that is
    right. The Epiphany: the star, with the kings' cake in French, the three kings in Spanish, Portuguese, German, Dutch and Italian, and the Befana in
    Italian. `kagami mochi`, `kadomatsu` and cranes in Japanese; the Orthodox Christmas in Russian. No national nor political day.
  - Each feast has a season to enjoy it, a week or two before its day, and keeps the best for its own evenings (`before`, `after` and `eves` in
    `rest()`). Where two seasons meet, the feast of the day wins, then a long one already begun, then the next to come.

    | Feast | In | What it shows |
    |---|---|---|
    | Saint Nicholas, 1 to 6 December | French, German; Dutch from 15 November | The saint and his basket; his steamer |
    | Setsubun, Hinamatsuri, the cherry trees, Children's Day, Tanabata | Japanese | An oni, the dolls, petals, carps on their pole, the Milky Way and the wishes |
    | Lunar New Year, Lantern Festival | Chinese; Seollal and Daeboreum in Korean | A dragon, fireworks, lanterns that rise; kites, then the first full moon |
    | Candlemas | French | Pancakes |
    | Saint Valentine | All; 12 June in Brazil | Roses, a heart-shaped balloon |
    | Carnival; Maslenitsa | French, German, Dutch, Spanish, Portuguese, Italian; Russian | A mask and confetti; pancakes by the fire |
    | 8 March | Italian, Russian | Mimosa and tulips |
    | Saint Patrick | English | A pot of gold, a rainbow by night |
    | Easter | All but Chinese, Japanese and Korean, the Orthodox one in Russian | Eggs and trees in flower, the bells in French, a kulich in Russian |
    | 1 May | French of France | Lily of the valley |
    | Dragon boats, the Sevens | Chinese | The boat; the bridge of magpies |
    | Saint John; Kupala | Portuguese, Spanish; Russian | Fires, fireflies, lanterns |
    | The moon of the eighth month | Chinese, Japanese, Korean | The rabbit in the moon, mooncakes, dango, songpyeon |
    | Halloween | All but Russian | Pumpkins, bats before an orange moon |
    | Day of the Dead | Spanish of Latin America | Marigolds, cut paper, butterflies |
    | Saint Martin | German, Dutch | Children and their lanterns |

    The Chinese calendar's days are a table until 2035 (`moondays()`): add to it then.
  - `feasts-art.js` and `feasts-light.js` (8 KB each, compressed), with `feasts-year.js` (21 KB) from January to November, come on a feast's days only: what is drawn (SVG), and what shines and moves (a canvas before the place, one
    behind). Each frame of the light is a function of the time, so the scene's button stops it where it is; it stops itself out of view, draws fewer
    pixels on a device that cannot follow, then holds still; a visitor who asked for less motion has one still frame.
  - Nothing to do in a site: all of it stands on the site's own `landscape.pine()`s and `landscape.shore()`. What is in the way moves with
    `--feast-x` and `--feast-y` (the boat), `--feast-moon-x` and `--feast-moon-y`, and `--feast-lane` (how much lower one crosses the sky) and `--feast-lake` (how much nearer the lanterns
    are), in the drawing's units, on its scene's class.
  - `?day=2027-01-06` in the address shows a page as on that day, `?day=none` as on a day without a feast (what `tools/share_images.py` asks for).
    To add one: a rule in `feasts.js`, its drawing in `feasts-year.js`, its days in `tests/test_feasts.py`.
- **Checks**: `check.pages(..., chrome=True)` takes either look, one to a page; `tools/chrome_layout.py` measures the landscape's header and the
  space over a section (80 to 144px). `tests/test_landscape.py` holds both themes' contrasts to WCAG AA.

## The simulators' page

The page an app runs in, in the browser (PlayGuard's and Pulka's simulators, Aurore's demo), has the same place
behind it as the sites, but no site build makes it: each app's CMake copies its files. What the three have in
common is in `simulator/`, out of `assets/`, so that no other site carries it:

- `simulator.css`, loaded after `boreale.css`: the sky and the lake behind the console, its screen in the middle,
  under it what to try first (`.try`), the state of the console, the keys and the tools, and the settings in a sheet
  that is closed until asked for. The theme is the page's own choice, `data-theme` on `<html>` ("light" or "dark",
  set before the first paint), not the system's alone.
- `sites.js` and `sites.json`: the menu of Boréale's sites, in the visitor's language, and the few words the pages
  share: `BorealeSites.fill(menu, { here, language, home })` fills the popover `#sites`, and every element with a
  `data-boreale` (its text) or a `data-boreale-label` (its `aria-label`). `sites.json` (`schema` 1) is written by
  `tools/simulator_sites.py` from the library's `sites.json` and catalogs; a test fails when it is behind them.

A page needs, side by side: these three, `boreale.css` and `boreale.js`, and the folders `fonts/`, `marks/` and
`landscape/` of `assets/`.

## The share images

What a chat or a network shows for a link to a site: its place at night, its name and what it is, 1280x640, one per
language. `tools/share_images.py` draws them from the site as it is built, so there is nothing to draw nor to write twice:
the scene is the home page's own, the words are its `og:title`, "Name — what it is".

```sh
python3 tools/build_site.py build
python3 library/boreale-site/tools/share_images.py build site/assets/social
```

They are kept in the site's repository. Run it again when the scene, the mark or that title changes. Playwright for Python
with Chromium is needed, and a font with Japanese, Korean and Chinese (`fonts-noto-cjk`).

```python
values["share_image"] = site.share_image(language, catalog["title"])   # og:image and its size, type and alt, twitter:card
```

A place wider than 1100 of the drawing's units sets `--share-zoom: 1` on its scene's class (`landscape.scene(css=...)`), and
what stands high in the sky, where the words are, can be left out: `.share .at-atlas { display: none; }`. **Look at every
language before committing**, at 300 pixels wide too: that is a phone's chat. A page's `og:image` on the site's own address
that names no file is refused by the checks.

## The READMEs' banners

GitHub shows a README on a dark or a light page, so its banner exists twice:
`banner-dark.webp`, the scene at night, and `banner-light.webp`, at dawn, both
with transparent rounded corners. They are the site's own scene and mark, with
one line that says what the project is (a README is read by developers: no
slogan), drawn as the share images are.

```sh
# a project with a site: its built pages
python3 tools/readme_banner.py <project>/.github/readme --site <built-site> --line "Parental controls for the Nintendo Switch, on the console"
# a project without one: a place of tools/readme_places.py (kit, link, shore, camp; window, curve, boards, store for the forks; wake), its name and mark
python3 tools/readme_banner.py <project>/.github/readme --place kit --name boreale-kit --mark <mark.svg> --line "…"
```

With `--share`, `social-preview.jpg` too: the picture GitHub shows for a link to
the repository, uploaded by hand in its settings. A fork's line says whose
library it is ("Boréale's fork of …"): the banner must not pass it off as ours.

Needs Playwright for Python and Pillow. The README shows them with:

```html
<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/banner-light.webp">
  <img src=".github/readme/banner-dark.webp" alt="PlayGuard: parental controls for the Nintendo Switch, on the console" width="760">
</picture>
```

## The page chrome (v4)

An addition: a site that loads neither file builds as before. A site that does
gives its content and nothing of the header, sky, buttons, cards or footer.

```python
header = site.header(language, catalog, root, path,
                     links=[("nav_features", f"{home}#features"), ("nav_docs", f"{home}docs/")],
                     cta=("nav_try", f"{home}simulator/"),      # the pill, in the aurora's gradient
                     github="https://github.com/boreale-labs/PlayGuard",
                     current="nav_docs")                          # aria-current="page" on that link
footer = site.footer(language, catalog, root,
                     columns=[(catalog["docs_title"], [(catalog["doc_start"], f"{home}docs/")])],
                     about=[catalog["footer_license"]], fine=catalog["footer_nintendo"])
```

```html
<link rel="stylesheet" href="{{root}}assets/boreale.css">
<link rel="stylesheet" href="{{root}}assets/chrome.css">
<link rel="stylesheet" href="{{root}}assets/site.css">
<script src="{{root}}assets/chrome.js" defer></script>
...
<body>
{{skip}}                     <!-- site.skip(catalog) -->
{{sky}}                      <!-- site.sky(home=True) opens <div class="sky sky-home"> and its canvas -->
  {{header}}
  {{hero}}
</div>
<main id="main">...</main>
{{footer}}
```

- **`Site.header(language, catalog, root, path, links, cta, github, current, label, latest, brand, home)`**:
  the name and the menu of Boréale's sites (`switcher()`), the nav, the languages
  (`languages()`). `links` are `(catalog key, href)` or `(key, href, {attributes})`
  (lang, hreflang, rel, class), `cta` the same, `github` an address. `label` is the
  nav's accessible name: **the site's name** unless given (a site that keeps its own
  "Main" text passes it; the library has no common one). Every link goes
  through `links_out()`: UTM tags to our sites (`utm_medium=nav`), `noreferrer` or
  `strict-origin` as the rule says; calling `links_out()` on the page again changes
  nothing. A phone gets two rows, the links on their own with a fading edge, the pill
  first and GitHub left to the footer (`chrome.css`, `chrome.js`).
- **`Site.sky(home=False, canvas=True, veils=True)`**: the sky's opening tag, which the page closes
  after the hero. The home page has the aurora (canvas, `chrome.js`) and the night's
  veils and stars under it. **Any other page opts out of the canvas** with
  `sky()` (the quieter sky, a line under it); a home that must stay still takes
  `sky(home=True, canvas=False)`. The veils and stars under a home's hero
  (`.sky-home:not(.no-veils) ~ main`) are left out with `veils=False` (the page not found). Nothing moves with `prefers-reduced-motion`, or while
  the sky is out of view.
- **`Site.footer(language, catalog, root, columns, about, fine, brand, support, legal, made, takedown)`**: the
  project (mark, name, `about` lines, "A Boréale project"), the site's own `columns`
  (`[(heading, [(text, href) or (text, href, {attributes})])]`, texts ready for the page;
  the attributes (lang, hreflang, rel, class) go through the rules for links out), Boréale's sites **read from
  `sites.json`** (the others, in its order, and the legal notice, so a site added or ha
  appears everywhere), the support (`support=False` to leave it out), the fine print. `legal=(text, href)` replaces
  the legal notice's link (boreale.dev's) with the site's own, by the same rules for links out. Every footer links the
  removal (DMCA) requests under its columns: boreale.dev's `takedown/`, in the language's folder, or the site's own
  page with `takedown=(text, href)`, written as `legal` is (`catalog["chrome_takedown"]` is the text). Above the fine print,
  how the projects are made (`.footer-made`): "Human-led · AI-assisted", who designs, reviews
  and signs, that AI coding assistants help write, and a link to boreale.dev's `how/`
  (`chrome_ai`, `chrome_made`, `chrome_how`); `made=False` leaves it out.
- `Site.skip(catalog)` is the skip link: `Site.links_out(page)`, given the whole page, sends it to the hero above `<main>` (the
  title is there), which it names `opening`; a page without a hero keeps `#main`. `check.py` refuses a link that goes past the title; `Site.anchor(href, label, medium, css, current)`
  one link by the same rules.
- Classes `chrome.css` provides: `.sky`, `.sky-home`, `.top`, `.brand`, `.nav`,
  `.nav-cta`, `.nav-gh`, `.settings`, `.wrap`, `.section` (`.narrow`), `.section-head`,
  `.eyebrow`, `.lede`, `.pill-eyebrow`, `.actions`, `.button` (`.primary`), `.band`,
  `.cards`/`.card` (with `.icon`, the pointer glow, the reveal), `.footer`, `.footer-fine`,
  `.sr`, `.skip`, and the tokens (`--bg`, `--surface`, `--text`, `--muted`, `--line`,
  `--accent`, `--gutter-l/r`, `--edge-l/r`, `--content`). What stays in a site's
  `site.css`: its hero, its mock visuals, its documentation, cards of its own kind
  (featured, small, with a screen), and any accent of its own.
- Texts: `chrome_skip`, `chrome_legal`, `chrome_takedown`, `chrome_support`, `chrome_part_of` are common
  (`i18n/`, fifteen languages); a catalog that has one stops the build.

`check.pages(..., chrome=True, bare=(), cta=True)` keeps a built page to it: one
`header.top` with the name's menu (popover), one `nav.nav` with an `aria-label`, the
pill (`cta=False`: at most one) before GitHub and after the page's links, at most one
link of the row `aria-current`, one site and one language (the page's `<html lang>`)
marked in the menus, the footer linking to every other site of `sites.json`, `chrome.css`
and `chrome.js` loaded, no `canvas#sky` without `.sky-home`. `bare` are globs of pages
without them (a simulator's). `tools/chrome_layout.py <site-dir> [page...]` measures it
in a browser; `tools/site_layout.py` (with axe) runs on the sample as on a site:

    python3 tools/sample_site.py /tmp/sample && python3 tools/site_layout.py /tmp/sample && python3 tools/chrome_layout.py /tmp/sample

### Moving a site to the chrome

1. `git submodule update --remote library/boreale-site`; add `chrome.css` after `boreale.css`
   and `chrome.js` (`defer`) to the template; the site's own `chrome.css`/`chrome.js`, if any,
   stop the build (`copy_assets`).
2. Replace the template's skip link, sky, `<header>` and `<footer>` with `site.skip()`,
   `site.sky()`, `site.header()`, `site.footer()`; the class `nav-try` becomes `nav-cta`,
   the home's `body.home` selectors (`.home main`) are `.sky-home ~ main`.
3. Delete from `site.css`: the tokens `--night-2`, `--dusk`, `--link`, `--bg`... `--gutter-*`, the
   reset (`*`, `html`, `body`, `a`, `h1-h3`, `:focus-visible`, `.sr`, `.skip`), `.sky*`, `.top`,
   `.brand`, `.nav*`, the 1080px and 860px header rules, `.eyebrow`, `.button*`, `.actions`,
   the pill (`.release-pill`/`.pill`, as `.pill-eyebrow`), the `.section*` **rules** (the class stays in the markup:
   `chrome.js` reveals a home's `main > .section` and `main > .band`), `.band`, `.cards`/`.card`
   (base, glow, reveal), `.footer*`, the view-transition and reveal blocks.
4. Delete from `site.js`: the sky canvas, the nav's fading edge, the cards' pointer, the reveal.
5. Delete from the site's catalogs `skip`, the legal/support/"part of Boréale" texts that
   `chrome_*` replace, and the site's hand-written list of Boréale's sites in the footer.
6. In `tools/check_site.py`: `check.pages(..., chrome=True)`; drop the checks of the header's
   structure it carried.

### Layout notes (v4.1)

- **Gutters**: `.section` and `.band` carry the 16px gutters and the 1180px width themselves,
  so on a home `<main>` is a plain element holding them. On a page whose `<main class="wrap">`
  already has the gutters, `.wrap > .section` and `.wrap > .band` take none of their own, and a
  `.band` inside a `.section` neither. A **hero** (the site's own element) takes the header's edge
  (`--edge-l/r`, zero specificity: a rule of its own wins); it does not need `.wrap`. A rhythm that
  is deliberately not 88px: `tools/chrome_layout.py --rhythm-skip <page>`.
- **Mark**: `assets/marks/<key>.svg` is the family's mark, in the menu, the header (`brand=`
  default) and the footer; PlayGuard's is drawn at 1.3, as its site did, so a site drops its own.
- **Cards**: the icon beside the title and the 12px gap start at 860px (PlayGuard's) and only for a
  card with a direct `.icon` child; any other card stays a stack. `.card svg.icon` has its
  strokes (1.8, round, `currentColor`), the same as the sites' drawings carry.
- **Buttons**: the size is the page's (16.5px as PlayGuard's), `--button-size: 1rem` on `:root`
  for a site that wants 16px. A button's text turns aurora under the pointer, as a link (PlayGuard's).
  Beside a band's text, `.band-actions` stacks its buttons and takes the band's width on a phone.
- **Pill**: `.pill-eyebrow` styles its first link or span (not `.pill-more`); `.pill-eyebrow.caps`
  is in capitals; `<a class="pill-more">` beside it is the plain "more" link with its arrow.
- **Tokens a site sets on `:root`**: `--button-size`, `--cta-gap` (the pill's right margin on a
  phone, 0 by default). **Margins**: `class="reset-margins"` on `<body>` (or a container) takes the
  browser's margins off `p` and `h1`-`h3`, at zero specificity.
- **Footer**: its columns cannot be wider than the screen (`min-width: 0`, long words break; one
  column under 420px). `tools/chrome_layout.py <site> --languages` opens every page in the fifteen
  languages at 320px and 390px to keep it so.

### Layout notes (v4.2)

What the migrations asked for; every default is PlayGuard's look, unchanged, and a site's own
override of an earlier rule keeps working (a rule that became redundant is just dead).

- **Cards**: `.card.stack` keeps a card a stack on a phone (a card that ends in a `<pre>`: Atlas's
  ways); `.card.below` puts the text under the icon and title, the whole width (ha); `--cards-min`
  on `:root` or `.cards` is the columns' minimum width (250px; Lantern 300px). The compact rules'
  specificity is unchanged.
- **`.section-head`** caps only its lead paragraph at 64ch; the title takes the width it needs.
- **Space above the footer**: 88px, `--footer-gap: 0` on `:root` for a site whose last section carries
  its own space (ha, Aurore) instead of a `.footer { margin-top: 0 }`. `.section.narrow` still ends
  with 80px (PlayGuard's changelog: 168px with the footer's). A `.band` that opens a `.wrap` or a
  `.section` has no top margin: the container's padding is the space.
- **Text**: `.eyebrow` and the pill have `line-height: var(--eyebrow-leading, normal)` (`normal` is
  PlayGuard's; `--eyebrow-leading: 1.6` for a site whose text is). An eyebrow in a band takes
  `--band-eyebrow` (the text's grey as PlayGuard's; `var(--aurora)` for Aurore). h1-h3 carry the
  family's weight, tracking and line height everywhere, unstyled headings included: set your own on
  a heading that wants others. An `h4` inside a `.section`, `.section-head`, `.card` or `.band` has
  the same look (zero specificity; outside them, a document's h4 stays the browser's);
  `reset-margins` covers h4.
- **`tools/chrome_layout.py`**: `--no-cta` for a header without a pill (boreale.dev); with
  `--languages` a page a language does not have (a root `404.html`, an English-only page) is
  skipped and listed, not a crash; the 88px rhythm is the first section's own distance to its first
  element, whether or not it has an eyebrow.

What a site can delete from its own CSS: its `.footer { margin-top: 0 }` (for `:root { --footer-gap: 0 }`),
`.section-head { max-width: none }`, `.card:has(> .icon) > p { grid-column: 1 / -1 }` (use `.below`),
Atlas's `.cards .way` single-column rules (use `.stack`), a `minmax(...)` re-declaration of `.cards`
(`--cards-min`), `.wrap > .band { margin-top: 0 }`, `.eyebrow { line-height: 1.6 }` and the pill's
(`--eyebrow-leading`), `.band .eyebrow { color }` (`--band-eyebrow`), `h4 { margin: 0 }` under
`reset-margins`. Aurore also its phone rules for cards and band, to adopt the common look.

## The rules it carries

- **Links out say nothing of the visit**: every page sends no referrer; a link
  to a third party has `rel="noreferrer"`; one to `boreale.dev`, its
  sub-domains, `github.com/JigSawFr` or `github.com/boreale-labs` keeps the origin alone
  (`referrerpolicy="strict-origin"`), so GitHub's traffic insights still see
  where visits come from.
- **The audience**, counted by Umami Cloud without cookie: the tracker is
  served by each site, counts only from its own host, and a page's
  Content-Security-Policy may reach Umami's gateway and nothing else. What it
  is told of a page is filtered for every site (`borealeSeen()`, at the top of
  `assets/umami.js`): the path and `utm_source`, `utm_medium` and
  `utm_campaign`, never the rest of the query nor the `#fragment` (a form's
  link, a pasted text, a code); the title the page was served with, not one
  a script wrote; of the page before, the same on our site, another site's
  origin alone, nothing of a server at home; the theme (`tag`). A page whose
  address changes only in what is left out counts once. A site that wants to
  say more of its screens passes `before_send="name"` to `audience()`: its
  function gets the filtered count and returns it, completed, or `null` to
  leave it out. What the visitor does there is counted too, as named events:
  see "What a visitor does", below. A link
  to another of Boréale's sites carries `utm_source` (the site's `utm` in
  `sites.json`) and `utm_medium` (`nav`, `footer` or `link`); a link to the
  site itself or to anyone else carries none.
- **No e-mail address** on a page: contact goes through the repositories'
  issues, a security flaw through a private advisory.
- Nothing loaded from another site: no inline script or style, the fonts
  served with the site.

### What a visitor does

An event is a name and at most one property, `what`: Umami's plan counts each
property as an event more, and stops for the month once it is spent. Every
site has these with nothing to write, from `assets/umami.js`:

| Event | When | `what` |
|---|---|---|
| `outbound`, `download` | a link to another site, to a file | the site, and on GitHub the repository; `other` for a site the script does not know (a visitor's own server is one) |
| `download-here` | a file of the site's own | its name |
| `unfold` | a `<details>` opened | its `id`, else its place on the page |
| `watch` | a screenshot set playing | the nearest `id` |
| `language` | a language chosen | its folder |
| `read-0` to `read-100` | a page longer than the screen, once, as it is left: how far, by quarters | the last section reached, none in a private part |
| `lost` | the page not found | |
| `error` | a script of the site's that failed, three a page at most | the file and the line, never the message |

A site marks the rest in its HTML:

- `data-audience="search"` on a field: `search`, or `search-none` when the
  site has put `data-audience-found="0"` on it, once the visitor is done (Enter,
  a press elsewhere, the page left), never at each key. What looks like an
  e-mail address, a link, a server, a phone number, a code or a token is not
  sent, nor what is longer than 80 characters;
- `data-audience="filter"` on a form or a box: each list, tick or radio button
  changed in it, `filter`, `platform=switch`. Text fields are not read;
- `data-audience="name"` or `"name:what"` on anything pressed;
- `data-audience="private"` on a part of the page where nothing is read: a
  visitor's own list, a server's address, a code.

From a script, `borealeCount("name", "what")` (absent when the tracker is
blocked: `window.borealeCount?.(...)`). `what` is a word of the site's own,
never a text the visitor wrote or pasted. A page counts 60 events at most.

A new kind of thing told is written in boreale.dev's privacy page first, in
its fifteen languages.

The sites share one counter, yet a visitor who goes from one to another is two
visits that nothing links: Umami tells visits apart by the network address and
the browser's name, and the script adds the site's own to the latter.

The footer's last line has a button not to be counted on that site, and to be
again: it sets `umami.disabled` in the browser, which the tracker reads.

## IndexNow

Every site serves IndexNow's key at its root: `copy_assets()` writes
`<key>.txt` in the built folder. `.github/workflows/indexnow.yml`, called after
the deployment, sends Bing and the engines that share IndexNow the sitemap's
addresses whose `lastmod` is at most `days` old (3):

```yaml
  indexnow:
    needs: deploy
    permissions: { contents: read }
    uses: boreale-labs/boreale-site/.github/workflows/indexnow.yml@<sha>
    with:
      url: https://guard.boreale.dev/
```

A page with no date in the sitemap is never sent. A refusal is a warning, not a
failure: the site is already out. Google does not take part.

## A page's description

`summary(text)` makes a description of at most 160 characters: the text when it
fits, else its first sentences, else a cut between two words. The app sites use
it for their documentation pages.

## Reusable workflow

`.github/workflows/site.yml` is the part of a site's workflow that every site
copied: the checkout with its submodules, the build, the checks, the layout
check (Playwright 1.65.2 and axe-core 4.13.0, pinned here once, axe checked
against its hash) and the built folder kept as a Pages artifact. A site calls
it from its own `site.yml`:

```yaml
jobs:
  build:
    permissions: { contents: read, pages: read }   # a called workflow cannot raise them
    uses: boreale-labs/boreale-site/.github/workflows/site.yml@<sha> # v1.0.0
    with:
      build: python3 tools/build_site.py build
      check: python3 tools/check_site.py build
      pages_artifact: ${{ github.event_name != 'pull_request' }}
  deploy:
    needs: build
    if: needs.build.outputs.pages_artifact_id != ''
    runs-on: ubuntu-slim
    permissions: { pages: write, id-token: write }
    environment: { name: github-pages, url: "${{ steps.deploy.outputs.page_url }}" }
    concurrency: { group: pages, cancel-in-progress: false }
    steps:
      - id: deploy
        uses: actions/deploy-pages@368f82528645a54fb793d4d04e342629a3f51346 # v5.0.1
```

A called workflow runs in the caller's repository: its checkout is the
caller's and the layout check is the caller's `library/boreale-site`
(`library:` says where, `.` in this repository). The workflow file is the only
thing taken from here, so the two move apart: a `uses:` ref and a submodule
commit. Options are only ever added to the workflow and to `site_layout.py`,
never changed in meaning; a site that uses an option new in one of them moves
both.

### What stays in the caller

- **The triggers** (`paths`, `schedule`, `repository_dispatch`, `workflow_run`),
  the job's `if`, and **`concurrency`**: the group depends on the event, and
  the same group in both workflows would cancel the run itself.
- **The deployment** (`actions/deploy-pages`): the `github-pages`
  environment, `pages: write` and `id-token: write` are one repository's, and
  a site's previews (PlayGuard, Pulka publish pull requests under
  `pr-<number>/` from a `workflow_run`) deploy differently. It is a job of
  five lines that finds the artifact the called job kept, in the same run.
- Whatever builds the site and is not shared: a simulator, Doxygen, a data
  branch. It goes in `setup`, or in a job of its own whose result the called
  job downloads (`download_artifact`).

### Inputs

All optional. A list is a JSON array of strings in a string:
`wide: '["", "docs/config/"]'` (`""` is the home page).

| Input | Default | What |
|---|---|---|
| `library` | `library/boreale-site` | Where `tools/site_layout.py` is in the caller. |
| `ref`, `submodules`, `library_only`, `fetch_depth`, `filter`, `persist_credentials` | `""`, `true`, `false`, `1`, `""`, `false` | The checkout (`library_only`: of the submodules, only `library`; `fetch_depth: 0` is the history and tags; `filter: blob:none` skips old blobs). |
| `runs_on`, `timeout_minutes` | `ubuntu-26.04`, `20` | The runner and the job's timeout. |
| `download_artifact`, `download_path` | `""`, `.` | An artifact of this run to download first: a demo or simulator another job built, or the site itself for a check alone. |
| `apt` | `""` | Packages for `apt-get install`, separated by spaces. |
| `env` | `{}` | A JSON object of variables for every script below. A value from the event goes through `toJSON()`: `env: ${{ format('{{"TITLE": {0}}}', toJSON(github.event.pull_request.title)) }}`. `GITHUB_*` and `RUNNER_*` names are refused. |
| `github_token` | `false` | The job's read-only token as `GITHUB_TOKEN` in `setup`, `build`, `check` and `gate` (releases read without the API's anonymous limit). |
| `address` | `""` | `url` sets `SITE_URL` and `SITE_NOINDEX` (a pull request's build is `1`) from the Pages API (custom domain, else `<owner>.github.io/<repo>/`); `preview` also `SITE_BASE`, `MAIN_SITE` and `pr-<number>/` for a pull request. |
| `setup`, `build`, `check` | `""` | Scripts, in that order, each a file run by `bash -e` in the checkout: they are never inlined into the workflow, so an expression in them was read by the caller. `check` is for what needs the built folder (links, catalogs, CSP, a conformance suite). |
| `directory` | `build` | The built site. |
| `layout` | `true` | The layout check on `directory`. |
| `skip`, `skip_page`, `extra`, `wide` | `[]` | `--skip`, `--skip-page`, `--extra`, `--wide` (above). |
| `extra_if`, `wait`, `axe_english`, `jobs` | `""`, `load`, `false`, `0` | `--extra-if`, `--wait`, `--axe-english`, `--jobs` (0: the check's own). |
| `layout_timeout_minutes` | `10` | The check's timeout, apart from installing its browser (20). |
| `shards` | `1` | Machines the layout check is split between (1 to 4), below. |
| `pages_artifact` | `false` | Keep `directory` as the Pages artifact. |
| `gate` | `""` | A script that writes `publish=true` to `$GITHUB_OUTPUT` to keep the Pages artifact (a scheduled build whose site is the one served says nothing). Run only when `pages_artifact` is true. |
| `include_hidden` | `true` | `.nojekyll` and `.well-known/` in the artifacts. |
| `artifact_name`, `artifact_retention_days` | `""`, `14` | Also keep `directory` as a plain artifact (a pull request's preview). |

Output: `pages_artifact_id`, empty when no Pages artifact was kept. A deploy
job tests it, so a pull request, a skipped gate and a build with
`pages_artifact: false` all end the same way.

Python is the runner's `python3` (3.14 on `ubuntu-26.04`): the sites' tools
use the standard library and the Markdown and YAML modules `apt` installs,
which a `setup-python` would hide. Node is not needed here; a site that takes
screenshots with it installs it in its own job.

### A long layout check: several machines

The check is the longest part of most sites' runs. `shards: 4` splits it: four
jobs, each building (or downloading) the site and opening a quarter of the pages,
the same pages on the same screens between them as one job would. The caller's
`library/boreale-site` submodule must be at a commit that has `--shard`: move
it with the `uses:` ref.

The jobs are then named `<job> / site (1/4)`…, and a `<job> / summary` job
writes one summary for them all. A ruleset that requires `<job> / site` needs
those names, or `shards` left at 1. `pages_artifact`, `artifact_name` and
`gate` are the first part's; a part that fails fails the call, so a deploy job
that `needs` it does not run.

### A site that builds elsewhere

PlayGuard, Pulka and Aurore build a simulator or a demo that takes
minutes. Their job stays; what is shared is the check, in a job that
downloads what the first one kept:

```yaml
  layout:
    needs: build
    permissions: { contents: read, pages: read }
    uses: boreale-labs/boreale-site/.github/workflows/site.yml@<sha> # v1.0.0
    with:
      library_only: true
      download_artifact: site
      download_path: out
      directory: out
      skip: '["simulator"]'
      skip_page: '["404.html"]'
      axe_english: true
```

### Moving a site to it

1. In the site's `site.yml`, replace the steps the sections above name by one
   `uses:` job; keep the triggers, `concurrency`, the job's `if` and the
   deploy; grant `pages: read` to the job (the called job asks for it).
2. The job's check run is named `<job> / site`. Nothing in the sites'
   rulesets requires a check named after these jobs (2026-10-31: PlayGuard
   requires `host-tests`, `desktop-smoke`, `conventional-title`, `switch`);
   look again before moving a job that is required.
3. `workflow_run` watchers name the caller's workflow, which does not change.

### The ref

Pin by commit, with the version in a comment, as every action in the sites'
workflows: `@3f2a… # v1.0.0`. Tags are `vX.Y.Z`, cut from main when the
workflow's behaviour changes and never moved; there is no floating `v1`
(a change nobody reviewed in the site's own pull request is how a check
starts failing in seven places at once). Dependabot's `github-actions`
ecosystem updates a reusable workflow's `uses:` as it does an action's: the
SHA and the version comment together, one pull request per site, each run by
the site's own checks. Add it to the site's `.github/dependabot.yml` (the
`gitsubmodule` entry for `library/boreale-site` is another pull request, on
its own schedule). The library's own CI runs `site.yml` on the sample site
(`test-site-workflow.yml`), so a tag is cut from a main whose workflow
passed.

## Releases

release-please keeps a `chore(main): release X.Y.Z` pull request up to date from
the conventional commits; merging it creates the `vX.Y.Z` tag and the GitHub
release (`feat` bumps the minor, `fix` the patch, a `!` the major). A pull
request's title becomes the changelog's line, so it is a conventional commit with
a scope (`pr-title`), and the release one stays pending (`release-ready`) until
it carries the label of that name. The actions and the changelog's sections are
the organisation's ([boreale-labs/.github](https://github.com/boreale-labs/.github#releases)).

The reusable workflow is called at a release tag's commit
(`uses: ...site.yml@<sha> # vX.Y.Z`);
Dependabot moves the sha and the comment together.

## Changing it

`python3 -m unittest discover -s tests` before a pull request. A change here
reaches a site when its submodule moves (Dependabot opens the pull request);
the site's own checks then run against it.

A site added: its entry in `sites.json`, its mark in `assets/marks/`, its
`sites_<key>` in the fifteen catalogs, then `python3 tools/simulator_sites.py`.
