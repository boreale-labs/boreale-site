#!/usr/bin/env python3
"""The library's reference pages (README.md): a sample home page and an inner
page, built with Site.header(), Site.sky(), Site.footer() and the v4 chrome
(assets/chrome.css, assets/chrome.js), and a home page in the landscape
(landscape/: assets/landscape.css, boreale_site/landscape.py), in the
fifteen languages. Not shipped
to a site: it is how the library's own tests and tools/site_layout.py see the
chrome, and how to read what a site's template does.

    tools/sample_site.py <out-dir>
    tools/site_layout.py <out-dir>

The texts are placeholders, in English in every language (the common ones,
i18n/, are translated); the sample's look beyond the chrome is
tools/sample/site.css, a hero and nothing else. The landscape's page has its
own in each language (tools/sample/landscape.json), long German words and
Japanese lines being what its titles must hold.
"""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import boreale_site as boreale  # noqa: E402
from boreale_site import landscape  # noqa: E402

HERE = Path(__file__).resolve().parent
URL = "https://sample.example.org/"
CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; "
       f"connect-src 'self' {boreale.UMAMI_GATEWAY}; manifest-src 'self'; base-uri 'none'; form-action 'none'")
TEXTS = {
    "nav_features": "Features", "nav_install": "Install", "nav_docs": "Docs", "nav_try": "Try it",
    "hero_eyebrow": "A sample site", "hero_title": "One header, <em>one look</em>",
    "hero_text": "Placeholder words under a sky, to see the chrome the sites share.",
    "pill": "v1.2.3 · Oct 31, 2026", "features": "Features", "features_lead": "What the chrome carries, nothing else.",
    "install": "Install", "cta_title": "Ready when you are", "cta_text": "A closing band, as the sites' pages end.",
    "inner_title": "An inner page", "inner_text": "A page under the quieter sky.",
    "footer_license": "Free software, a sample. Свободнораспространяемоепрограммноеобеспечениесоткрытымкодом", "footer_project": "Sample", "footer_fine": "A sample, not a site.",
    "card_a": "First card", "card_b": "Second card", "card_c": "Third card",
    "card_text": "Under the pointer, the edge lights up.",
}
ICON = ('<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" '
        'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>')


def page(site, language, catalog, home, inner):
    """One page of the sample in `language`: the home page or the inner one."""
    code = boreale.folder(language)
    root = "../" * code.count("/") if not inner else "../" * (code.count("/") + 1)
    base = f"{root}{code}"  # the language's home, from this page
    path = "inner/" if inner else ""
    t = {**TEXTS, **catalog}
    header = site.header(language, catalog, root, path,
                         links=[("nav_features", f"{base}#features"), ("nav_docs", f"{base}inner/")],
                         cta=("nav_try", f"{base}#install"), github="https://github.com/boreale-labs/boreale-site",
                         current="nav_docs" if inner else None, label="Sample")
    if home:
        hero = f"""  <section class="hero">
    <div class="hero-text">
      <p class="pill-eyebrow"><a href="{base}#install">{t['pill']}</a></p>
      <p class="eyebrow">{t['hero_eyebrow']}</p>
      <h1>{t['hero_title']}</h1>
      <p class="lede">{t['hero_text']}</p>
      <div class="actions">
        <a class="button primary" href="#install">{t['nav_install']}</a>
        <a class="button" href="{base}inner/">{t['nav_docs']}</a>
      </div>
    </div>
  </section>"""
        cards = "\n".join(f'      <li class="card">{ICON}<h3>{t[k]}</h3><p>{t["card_text"]}</p></li>'
                          for k in ("card_a", "card_b", "card_c", "card_a", "card_b", "card_c"))
        body = f"""    <section class="section" id="features">
      <p class="eyebrow">{t['features']}</p>
      <h2>{t['features']}</h2>
      <ul class="cards">
{cards}
      </ul>
    </section>
    <section class="section" id="install">
      <div class="section-head"><p class="eyebrow">{t['install']}</p><h2>{t['install']}</h2><p>{t['features_lead']}</p></div>
      <p><a href="https://example.org/docs">example.org</a></p>
    </section>
    <div class="band" id="end">
      <div><h2>{t['cta_title']}</h2><p>{t['cta_text']}</p></div>
      <a class="button primary" href="#features">{t['nav_try']}</a>
    </div>"""
    else:
        hero = f"""  <section class="hero hero-inner">
    <h1>{t['inner_title']}</h1>
    <p class="lede">{t['inner_text']}</p>
  </section>"""
        body = f"""    <section class="section narrow"><h2>{t['inner_title']}</h2><p>{t['inner_text']}</p></section>"""
    footer = site.footer(language, catalog, root,
                         columns=[(t["footer_project"], [(t["nav_features"], f"{base}#features"), ("GitHub", "https://github.com/boreale-labs/boreale-site")])],
                         about=[t["footer_license"]], fine=t["footer_fine"])
    title = f"{t['inner_title'] if inner else 'Sample'} · {site.name}"
    return f"""<!doctype html>
<html lang="{boreale.html_lang(language)}"{'' if inner else ' data-first-visit'}>
<head>
<meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="The library's sample page.">
<meta name="theme-color" content="#0b1424">
{site.indexing(language, path)}
<link rel="preload" href="{root}assets/fonts/sora.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/boreale.css">
<link rel="stylesheet" href="{root}assets/chrome.css">
<link rel="stylesheet" href="{root}assets/site.css">
<script src="{root}assets/lang.js"></script>
<script src="{root}assets/boreale.js" defer></script>
<script src="{root}assets/chrome.js" defer></script>
{site.audience(root)}
</head>
<body>
{site.skip(catalog)}
{site.sky(home=home)}
  {header}
{hero}
</div>
<main id="main">
{body}
</main>
{footer}
</body>
</html>
"""


def pine(x, height):
    """A pine on the ground, its foot at `x`."""
    foot = landscape.HORIZON
    tiers = "".join(f"M{x} {foot - height + height * k * .24:.0f}l{height * (.14 + .05 * k):.0f} {height * .4:.0f}h-{height * (.28 + .1 * k):.0f}z"
                    for k in range(3))
    return f'<path class="s-build" d="M{x - 5} {foot}v-{height * .2:.0f}h10v{height * .2:.0f}z{tiers}"/>'


CABIN = (pine(250, 150) + pine(330, 104) + pine(540, 176) + pine(912, 142) + pine(1130, 118) + pine(1206, 170)
         + '<path class="s-build-2" d="M612 404L724 326 836 404Z"/><path class="s-build" d="M786 344h22v44h-22z"/>'
           '<path class="s-build" d="M632 402h184v84H632z"/><rect class="s-window" x="654" y="422" width="66" height="42" rx="3"/>'
           '<path class="s-build" d="M685 422h4v42h-4zM654 441h66v4h-66z"/><path class="s-build-2" d="M752 424h38v62h-38z"/>'
           '<path class="s-glint" opacity=".35" d="M560 528h210v4H560zM660 556h330v4H660zM420 582h250v4H420zM800 606h190v4H800z"/>')


def landscape_page(site, language, catalog, own):
    """The landscape's home page in `language`, `own` its texts."""
    code = boreale.folder(language)
    root, base, path = "../" * (code.count("/") + 1), "../" * (code.count("/") + 1) + code, "landscape/"
    t = {**TEXTS, **catalog, **own}
    header = site.header(language, catalog, root, path,
                         links=[("nav_features", "#parts"), ("nav_docs", f"{base}inner/")],
                         cta=("nav_try", f"{base}#install"), github="https://github.com/boreale-labs/boreale-site", label="Sample")
    shot = landscape.shot(f"{root}assets/shot-light.svg", t["shot_alt"], 1280, 560, dark=f"{root}assets/shot-dark.svg",
                          phone=(f"{root}assets/shot-phone-light.svg", f"{root}assets/shot-phone-dark.svg", 640, 560),
                          caption=t["shot_caption"])
    rows = landscape.rows([(t[k], t[f"{k}_text"]) for k in ("sky", "relief", "ground")])
    footer = site.footer(language, catalog, root, columns=[(t["footer_project"], [(t["nav_features"], "#parts")])],
                         about=["Free software, a sample."], fine=t["footer_fine"])
    return f"""<!doctype html>
<html lang="{boreale.html_lang(language)}">
<head>
<meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{landscape.theme()}
<title>{t['title']}</title>
<meta name="description" content="The library's sample page.">
{site.indexing(language, path)}
<link rel="preload" href="{root}assets/fonts/sora.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}assets/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/boreale.css">
<link rel="stylesheet" href="{root}assets/landscape.css">
<script src="{root}assets/lang.js"></script>
<script src="{root}assets/boreale.js" defer></script>
<script src="{root}assets/chrome.js" defer></script>
{site.audience(root)}
</head>
<body>
{site.skip(catalog)}
{landscape.sky()}
  {header}
  <section class="hero">
    <h1>{t['title']}</h1>
    <p class="lede">{t['text']}</p>
    <div class="actions"><a class="button primary" href="#parts">{t['action']}</a><small>{t['note']}</small></div>
  </section>
  {landscape.scene(CABIN, t['scene'])}
</div>
<main id="main">
  <section class="section split" id="parts">
    <div class="section-head"><h2>{t['list_title']}</h2><p>{t['list_text']}</p></div>
    {rows}
  </section>
  <section class="section">
    <h2>{t['shot_title']}</h2>
    {shot}
  </section>
  <div class="ground"><section class="section">
    <div class="section-head"><h2>{t['night_title']}</h2><p>{t['night_text']}</p></div>
    <div class="actions"><a class="button primary" href="{base}inner/">{t['nav_docs']}</a><a class="button" href="#parts">{t['action']}</a></div>
  </section></div>
</main>
{footer}
</body>
</html>
"""


def build(out: Path) -> boreale.Site:
    """The sample in `out`, in every language; its Site."""
    site = boreale.Site("playguard", URL)
    common = boreale.common_catalogs()
    texts = json.loads((HERE / "sample" / "landscape.json").read_text(encoding="utf-8"))
    for language in boreale.CODES:
        catalog = {**TEXTS, **common[language]}
        for inner in (False, True):
            target = out / boreale.folder(language) / ("inner/" if inner else "") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(site.links_out(page(site, language, catalog, not inner, inner)), encoding="utf-8")
        target = out / boreale.folder(language) / "landscape" / "index.html"
        target.parent.mkdir(exist_ok=True)
        target.write_text(site.links_out(landscape_page(site, language, catalog, texts[language])), encoding="utf-8")
    (out / "assets").mkdir(exist_ok=True)
    for source in ("site.css", "shot-light.svg", "shot-dark.svg", "shot-phone-light.svg", "shot-phone-dark.svg"):
        shutil.copy2(HERE / "sample" / source, out / "assets" / source)
    boreale.copy_assets(out)
    return site


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(Path(sys.argv[1]))
