"""The landscape (docs/reference.md, "The landscape"; how to compose a site with it:
docs/design.md): the look of Boréale's sites where each opens on a place of
its own, all of them on the shore of one lake, at night in the dark theme and
at dawn in the light one.

    from boreale_site import landscape

    values["theme"] = landscape.theme()                       # in <head>
    values["sky"] = landscape.sky()                           # opens the sky, closed after the scene
    values["header"] = landscape.header(site, language, catalog, root, path, links=..., cta=..., github=...)
    values["scene"] = landscape.scene(BRIDGE, catalog["scene_label"])
    values["sources"] = landscape.rows([(catalog["folders"], catalog["folders_text"]), ...])
    values["statistics"] = landscape.shot(f"{root}assets/shots/stats-light.webp", catalog["stats_alt"], 1280, 800,
                                          dark=f"{root}assets/shots/stats-dark.webp")
    values["footer"] = landscape.footer(site, language, catalog, root, columns=..., about=..., fine=...)

What is common is here and in assets/landscape/ (the sky, the aurora, the
mountains, the lake: tools/draw_landscape.py); a site draws its place, plain
SVG in the classes of assets/landscape.css, whose colours follow the theme. A
page that takes this look loads landscape.css where chrome.css was; the others
see no change.

Texts are ready for the page (HTML), as everywhere in the library; an `alt`
or a `label` is a plain text, escaped here. Python's standard library only.
"""
from . import SUPPORT, Site, attribute, folder

# The scene's drawing: 1440 by 660, what stands in it standing on HORIZON, the
# water from SHORE down. All of it shows from 940px of screen up; a phone shows
# the middle, about 600 wide: what matters stands between SAFE's two edges.
WIDTH, HEIGHT, HORIZON, SHORE = 1440, 660, 486, 494
SAFE = (425, 1015)
# The top of the sky, night then dawn: the browser's own bar (landscape.css's --sky-1).
THEME = {"dark": "#081020", "light": "#bcd5f2"}

GITHUB = ('<svg viewBox="0 0 16 16" width="20" height="20" aria-hidden="true" fill="currentColor"><path d="M8 0C3.58 0 0 3.58 0 8c0 '
          '3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-'
          '.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95'
          ' 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82'
          ' 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01'
          ' 2.2 0 .21.15.46.55.38A8.01 8.01 0 0 0 16 8c0-4.42-3.58-8-8-8Z"/></svg>')


def theme(root: str = None) -> str:
    """The <meta>s of a page with both themes: the browser's controls and
    first paint in the visitor's, and its bar in the sky's colour. With the
    page's `root`, for a page that opens on a scene: its picture fetched at
    once too, the visitor's only (landscape.css's own conditions)."""
    bars = "\n".join(f'<meta name="theme-color" media="(prefers-color-scheme: {name})" content="{colour}">'
                     for name, colour in THEME.items())
    early = "" if root is None else "".join(
        f'\n<link rel="preload" as="image" type="image/webp" href="{root}assets/landscape/{picture}{cut}.webp" '
        f'media="({width}) and (prefers-color-scheme: {name})">'
        for name, picture in (("dark", "night"), ("light", "dawn"))
        for cut, width in (("-phone", "max-width: 480px"), ("", "min-width: 480.02px")))
    return f'<meta name="color-scheme" content="light dark">\n{bars}{early}'


def sky() -> str:
    """The opening of a home page's sky, around the header, the hero and the
    scene, which the page closes with </div> after them. Any other page keeps
    Site.sky()."""
    return '<div class="sky sky-scene">'


# ---- The header and the footer.

def header(site: Site, language: str, catalog: dict, root: str, path: str, links=(), cta=None, github: str = None,
           current: str = None, label: str = None, latest: dict = None, brand: str = None, home: str = None) -> str:
    """The page's header, on one row on every screen: the name and the menu of
    Boréale's sites, the page's links, then GitHub, the languages and the call
    to action. The arguments are Site.header()'s. From 1200px down the links,
    the call to action and GitHub are a menu under a button. It follows the
    page (assets/chrome.js), so `scroll-padding-top` is landscape.css's. It
    carries the names of the scene's own button (assets/landscape.js)."""
    def link(key, href, more, css=""):
        return site.anchor(href, catalog[key], "nav", css, current=key == current, attrs=(more or [None])[0])

    row = [link(key, href, more) for key, href, *more in links]
    pill = link(cta[0], cta[1], cta[2:], "nav-cta") if cta else ""
    menu = pill + (site.anchor(github, f"{GITHUB}GitHub", "nav", "nav-gh") if github else "")
    beside = site.anchor(github, GITHUB, "nav", "top-gh", attrs={"aria-label": "GitHub"}) if github else ""
    call = pill.replace("nav-cta", "top-cta", 1)
    button = (f'<button class="nav-button" type="button" popovertarget="menu" aria-label="{attribute(catalog["chrome_menu"])}">'
              '<span aria-hidden="true"></span></button>')
    return site.links_out(
        f'<header class="top" data-pause="{attribute(catalog["chrome_pause"])}" data-play="{attribute(catalog["chrome_play"])}">\n'
        f'    {site.switcher(language, catalog, root, latest, brand=brand, home=home)}\n'
        f'    <nav class="nav" id="menu" popover aria-label="{attribute(label or site.name)}">\n      '
        + "\n      ".join(row) + (f'\n      <div class="nav-more">{menu}</div>' if menu else "") + "\n    </nav>\n"
        f'    <div class="top-end">{beside}\n    {site.languages(language, catalog, root, path)}\n    {call}{button}</div>\n  </header>')


def footer(site: Site, language: str, catalog: dict, root: str, columns=(), about=(), fine: str = None,
           brand: str = None, support: bool = True, legal: tuple = None, made: bool = True, takedown: tuple = None) -> str:
    """The page's footer, at night in both themes: the project and the site's
    own columns, then Boréale's other sites with their marks (sites.json's),
    then how it is made, the legal notice, the removal requests
    and the fine print. The arguments
    are Site.footer()'s."""
    folder_ = folder(language)
    name = brand if brand is not None else (
        f'<img src="{root}assets/marks/{site.key}.svg" alt="" width="44" height="44"><strong>{site.name}</strong>')
    lines = "".join(f"<p>{line}</p>" for line in about)
    if site.key != "boreale":
        lines += "<p>" + site.anchor(f"https://boreale.dev/{folder_}", catalog["chrome_part_of"], "footer", "boreale") + "</p>"

    def column(heading, entries):
        li = "".join(f"<li>{site.anchor(href, text, 'footer', attrs=(more or [None])[0]) if href else f'<span>{text}</span>'}</li>"
                     for text, href, *more in entries)
        return f"<div><h2>{heading}</h2><ul>{li}</ul></div>"

    cols = [column(*one) for one in columns] + ([column(catalog["chrome_support"], SUPPORT)] if support else [])
    others = "".join(
        "<li>" + site.anchor(s["url"] + folder_, f'<img src="{root}assets/marks/{s["key"]}.svg" alt="" width="36" height="36" loading="lazy">'
                             f'<span><strong>{s["name"]}</strong><small>{catalog["sites_" + s["key"]]}</small></span>', "footer") + "</li>"
        for _, group in site.groups for s in group if s["key"] != site.key)
    text, href, *more = legal or (catalog["chrome_legal"], f"https://boreale.dev/{folder_}legal/")
    notice = site.anchor(href, text, "footer", attrs=(more or [None])[0])
    return site.links_out(
        '<footer class="footer">\n  <div class="footer-inner">\n'
        f'    <div class="footer-head">\n      <div class="footer-brand"><p class="footer-name">{name}</p>{lines}</div>\n'
        f'      <div class="footer-cols">{"".join(cols)}</div>\n    </div>\n'
        f'    <div class="footer-family"><h2>{catalog["sites_label"]}</h2><ul>{others}</ul></div>\n'
        f'    <div class="footer-end">{site.made(language, catalog) if made else ""}'
        f'<p class="footer-fine">{f"<span>{fine}</span> " if fine else ""}{notice} <span aria-hidden="true">·</span> {site.takedown(language, catalog, takedown)} {site.count_choice(catalog)}</p></div>\n  </div>\n</footer>')


# ---- The scene.

def shore(start: int, stop: int) -> str:
    """Land at the water's edge from `start` to `stop`, thin at both ends:
    what a place stands on."""
    a, b = start, stop
    return (f'<path class="s-land" d="M{a} {SHORE + 3}C{a + 60} {SHORE} {a + 90} {HORIZON} {a + 170} {HORIZON}H{b - 170}'
            f'C{b - 90} {HORIZON} {b - 60} {SHORE} {b} {SHORE + 3}C{b - 160} {SHORE + 9} {a + 190} {SHORE + 11} {a} {SHORE + 3}Z"/>')


def pine(x: float, height: float) -> str:
    """A pine, its foot on the ground at `x`."""
    tiers, top = 6, HORIZON - height
    right, left = [], []
    for k in range(1, tiers + 1):
        y = top + height * 0.90 * (k / tiers) ** 0.92
        wide = height * 0.165 * (k / tiers) ** 0.85
        right.append(f"Q{x + wide * .45:.1f} {y - height * .045:.1f} {x + wide:.1f} {y:.1f}L{x + wide * .42:.1f} {y - height * .012:.1f}")
        left.insert(0, f"L{x - wide * .42:.1f} {y - height * .012:.1f}L{x - wide:.1f} {y:.1f}"
                       f"Q{x - wide * .45:.1f} {y - height * .045:.1f} {x - wide * .42 * ((k - 1) / tiers) ** .85:.1f} "
                       f"{top + height * .90 * ((k - 1) / tiers) ** .92:.1f}")
    trunk = height * 0.018
    return (f'<path class="s-build s-pine" d="M{x:.1f} {top:.1f}{"".join(right)}L{x + trunk:.1f} {HORIZON - height * .1:.1f}V{HORIZON}'
            f'H{x - trunk:.1f}V{HORIZON - height * .1:.1f}{"".join(left)}Z"/>')


def glow(x: float, y: float, radius: float) -> str:
    """The light around a lit window or a lantern, drawn before it."""
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="url(#s-glow)"/>'


def smoke(x: float, y: float) -> str:
    """Smoke over a chimney whose top is at `x`, `y`, drawn before it: it rises
    where the scene moves (landscape.css, s-smoke), one wisp where it does not."""
    wisp = f'<path d="M{x} {y}c-5-9 5-14 1-24-4-9 4-13 2-22"/>'
    return f'<g class="s-smoke">{wisp * 3}</g>'


# Where the water, once it moves, crosses what it mirrors: rows of dashes, thicker as they come near.
_RIPPLES = "".join(f'<path d="M-1100 {SHORE + down}h3640" stroke-width="{thick}" stroke-dasharray="{dashes}"/>' for down, thick, dashes in (
    (14, 1.6, "46 38 90 61"), (23, 2, "70 52 34 47 120 66"), (33, 2.6, "38 57 104 45 62 71"), (45, 3.2, "96 60 52 84"),
    (59, 4, "60 78 130 57 44 69"), (75, 5, "110 73 66 92"), (94, 6, "84 61 150 88")))

_DEFS = ('<defs><radialGradient id="s-glow"><stop class="s-glow-in"/><stop class="s-glow-out" offset="1"/></radialGradient>'
         '<linearGradient id="s-deep" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         f'<mask id="s-water" maskUnits="userSpaceOnUse" x="-1100" y="{SHORE}" width="3640" height="150">'
         f'<path fill="url(#s-deep)" d="M-1100 {SHORE + 4}h3640v146h-3640z"/><g class="s-ripples">{_RIPPLES}</g></mask></defs>')


def scene(place: str, label: str, ground: str = None, phone: str = None, words: str = "", css: str = "") -> str:
    """A home page's scene, under its hero: the common sky, mountains and lake,
    and the site's `place` on the shore, which the lake mirrors.

    place   the site's drawing, SVG elements in the scene's coordinates (WIDTH by HEIGHT, standing on HORIZON),
            coloured by landscape.css's classes (s-build, s-window...). Ids of its own must not start with "s-".
    label   what the scene shows, in the page's language, for who does not see it: it is one picture.
    ground  its own land instead of the common one: one or more shore(start, stop).
    phone   another drawing of the place for a phone (760px and under), between SAFE's edges; without it the phone
            shows the middle of `place`.
    words   the texts of the drawing (class s-text), which the lake does not mirror.
    css     a class of the site's on the scene, for its --scene-rise.
    """
    if not label.strip():
        raise ValueError("scene: it needs a label, what it shows")
    drawn = f'<g class="s-wide">{place}</g><g class="s-phone">{phone}</g>' if phone else place
    land = shore(250, 1190) if ground is None else ground
    return (f'<div class="scene{" " + css if css else ""}" role="img" aria-label="{attribute(label)}"><div class="s-view"></div>'
            f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" aria-hidden="true">{_DEFS}'
            f'<g mask="url(#s-water)"><use href="#s-place" transform="matrix(1 0 0 -1 0 {2 * SHORE + 2})"/></g>'
            f'<g id="s-place">{drawn}</g>{land}{words}</svg></div>')


# ---- In the page.

def shot(light: str, alt: str, width: int, height: int, dark: str = None, caption: str = None, phone: tuple = None,
         frame: str = "", lazy: bool = True, live: str = None, clip: tuple = None, catalog: dict = None) -> str:
    """A screenshot, the visitor's theme's: only that one is fetched.

    light, dark    its addresses in each theme; without `dark`, the same in both.
    alt            what it shows; an empty one is refused.
    width, height  its size in pixels, which keeps its place while it loads.
    phone          (light, dark or None, width, height): another cut of it for a phone (600px and under), where a whole
                   desktop screen is too small to read.
    caption        a line under it.
    frame          "console": in a console's body.
    lazy           False for one that shows without scrolling.
    live           the address of the simulator on this very screen: "Try this screen", on the picture's lower edge.
    clip           (light, dark), or (light, dark, phone light, phone dark): a few silent seconds of the screen in use
                   (tools/clips.py), in the picture's proportions. "Watch" plays them in its place, again and again
                   until "Stop"; nothing of them is fetched before (assets/chrome.js). Without script, a link to them.
    catalog        the page's texts, for the names of those two."""
    if not alt.strip():
        raise ValueError(f"shot: {light} needs an alt, what it shows")
    if frame not in ("", "console"):
        raise ValueError(f"shot: no frame {frame}")
    if (live or clip) and not catalog:
        raise ValueError(f"shot: {light} needs the catalog, for what to do with it")
    if clip and (len(clip) not in (2, 4) or len(clip) == 4 and not phone):
        raise ValueError(f"shot: {light}: a clip for each theme, and for the phone's cut when there is one")
    small, night = "(max-width: 600px)", "(prefers-color-scheme: dark)"

    def source(media, address, w, h):
        return f'<source media="{media}" srcset="{address}" width="{w}" height="{h}">'

    sources = ""
    if phone:
        p_light, p_dark, w, h = phone
        sources += source(f"{small} and {night}", p_dark, w, h) if p_dark else ""
        sources += source(small, p_light, w, h)
    sources += source(night, dark, width, height) if dark else ""
    loading = ' loading="lazy" decoding="async"' if lazy else ""
    line = f"<figcaption>{caption}</figcaption>" if caption else ""
    do = ""
    if clip:
        others = "".join(f' data-{name}="{attribute(address)}"' for name, address in zip(("dark", "phone", "phone-dark"), clip[1:]))
        do += (f'<a class="shot-play" href="{attribute(clip[0])}"{others} data-stop="{attribute(catalog["shot_stop"])}">'
               f'{catalog["shot_watch"]}</a>')
    if live:
        do += f'<a class="shot-live" href="{attribute(live)}">{catalog["shot_try"]}</a>'
    if do:
        do = f'<div class="shot-do">{do}</div>'
    return (f'<figure class="shot{" " + frame if frame else ""}"><div class="shot-frame"><picture>{sources}'
            f'<img src="{light}" alt="{attribute(alt)}" width="{width}" height="{height}"{loading}></picture></div>{do}{line}</figure>')


def rows(items, phone: str = "") -> str:
    """A list of names and what each is: [(name, text)], one to a row.

    phone          how a phone shows a long one: "swipe", one row to swipe through, or "fold", each name opening its text
                   (no link in the names then)."""
    if phone not in ("", "swipe", "fold"):
        raise ValueError(f"rows: no {phone} on a phone")
    items = list(items)
    if phone == "fold" and any("<a " in name for name, _ in items):
        raise ValueError("rows: a name that is a button cannot hold a link")
    return f'<dl class="rows{" " + phone if phone else ""}">' + "".join(f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in items) + "</dl>"


def steps(items, phone: str = "") -> str:
    """What to do, in order: [(title, text)], numbered by the page. phone="fold": on a phone, each title opens its text."""
    if phone not in ("", "fold"):
        raise ValueError(f"steps: no {phone} on a phone")
    return f'<ol class="steps{" " + phone if phone else ""}">' + "".join(f"<li><h3>{title}</h3><p>{text}</p></li>" for title, text in items) + "</ol>"


def facts(items, phone: str = "") -> str:
    """The few things to know at once, right under the scene: [(name, text)],
    three or four, a couple of words then a short line. phone="swipe": on a
    phone, one row to swipe through; not for those under the scene, which say
    whether it is for you."""
    if phone not in ("", "swipe"):
        raise ValueError(f"facts: no {phone} on a phone")
    return f'<dl class="facts{" " + phone if phone else ""}">' + "".join(f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in items) + "</dl>"
