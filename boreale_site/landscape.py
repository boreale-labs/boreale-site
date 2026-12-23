"""The landscape (README.md, "The landscape"): the look of Boréale's sites
where each opens on a place drawn from its mark, all of them parts of one
landscape, at night in the dark theme and at dawn in the light one.

    from boreale_site import landscape

    values["theme"] = landscape.theme()                       # in <head>
    values["sky"] = landscape.sky()                           # opens the sky, closed after the scene
    values["scene"] = landscape.scene(BRIDGE, catalog["scene_label"])
    values["sources"] = landscape.rows([(catalog["folders"], catalog["folders_text"]), ...])
    values["statistics"] = landscape.shot(f"{root}assets/shots/stats-light.webp", catalog["stats_alt"], 1280, 800,
                                          dark=f"{root}assets/shots/stats-dark.webp")

What is common is here (the stars, the aurora, the far mountains or hills,
the ground); a site draws its place, plain SVG in the classes of
assets/landscape.css, whose colours follow the theme. A page that takes this
look loads landscape.css where chrome.css was; the others see no change.

Texts are ready for the page (HTML), as everywhere in the library; an `alt`
or a `label` is a plain text, escaped here. Python's standard library only.
"""
import math
import random

from . import attribute

# The scene's drawing: 1440 by 660, the ground from HORIZON down. All of it
# shows from 940px of screen up; a phone shows the middle, about 600 wide:
# what matters stands between SAFE's two edges.
WIDTH, HEIGHT, HORIZON = 1440, 660, 486
SAFE = (425, 1015)
# The common layers go on past the drawing, for the widest screens.
LEFT, RIGHT = -1100, 2540
# The top of the sky, night then dawn: the browser's own bar (landscape.css's --sky-1).
THEME = {"dark": "#081020", "light": "#bcd5ee"}


def theme() -> str:
    """The <meta>s of a page with both themes: the browser's controls and
    first paint in the visitor's, and its bar in the sky's colour."""
    bars = "\n".join(f'<meta name="theme-color" media="(prefers-color-scheme: {name})" content="{colour}">'
                     for name, colour in THEME.items())
    return f'<meta name="color-scheme" content="light dark">\n{bars}'


def sky() -> str:
    """The opening of a home page's sky, around the header, the hero and the
    scene, which the page closes with </div> after them. Any other page keeps
    Site.sky()."""
    return '<div class="sky sky-scene">'


def _line(height, start=LEFT, stop=RIGHT, step=30) -> str:
    """A closed shape down to the drawing's bottom, `height(x)` its top."""
    top = " ".join(f"{x} {height(x):.0f}" for x in range(start, stop + step, step))
    return f"M{start} {HEIGHT}L{top} {stop + step} {HEIGHT}Z"


def _peaks(points) -> str:
    """Mountains: `points` over the drawing's width, repeated on each side."""
    line = " ".join(f"{x + turn * WIDTH} {y}" for turn in (-1, 0, 1) for x, y in points)
    return f"M{points[0][0] - WIDTH} {HEIGHT}L{line} {points[-1][0] + WIDTH} {HEIGHT}Z"


_FAR = [(0, 420), (120, 330), (220, 390), (370, 270), (500, 380), (640, 310), (760, 385), (900, 290), (1040, 380),
        (1180, 300), (1300, 370), (1390, 335)]
_MID = [(0, 470), (150, 410), (300, 455), (460, 390), (620, 460), (800, 415), (980, 462), (1130, 400), (1290, 455),
        (1390, 430)]
RELIEFS = {
    "mountains": (_peaks(_FAR), _peaks(_MID)),
    "hills": (_line(lambda x: 420 + 34 * math.sin(x / 190) + 12 * math.sin(x / 71 + 1)),
              _line(lambda x: 456 + 20 * math.sin(x / 150 + 2) + 8 * math.sin(x / 83))),
}


def _stars() -> str:
    """The night's stars, always the same: dots of a round-ended line."""
    drawn = random.Random(7)
    out = ""
    for size, count in (("1.6", 120), ("2.4", 50)):
        dots = "".join(f"M{drawn.randint(LEFT, RIGHT)} {drawn.randint(-20, 330)}h0" for _ in range(count))
        out += f'<path d="{dots}" stroke-width="{size}"/>'
    return f'<g class="s-stars">{out}</g>'


def _ribbon(y, height, swing, opacity) -> str:
    """One curtain of the aurora, its foot around `y`."""
    foot, top = [], []
    for i in range(41):
        x = -60 + i * 39
        low = y + swing * math.sin(i * .27 + y * .03) + swing * .4 * math.sin(i * .61)
        foot.append(f"{x} {low:.0f}")
        top.append(f"{x} {low - height * (.65 + .35 * math.sin(i * .9 + y)):.0f}")
    return f'<path d="M{" ".join(top + foot[::-1])}Z" fill="url(#s-aurora)" opacity="{opacity}" filter="url(#s-soft)"/>'


_AURORA = ('<defs><linearGradient id="s-aurora"><stop offset="0" stop-color="#0fc" stop-opacity="0"/>'
           '<stop offset=".25" stop-color="#0fc"/><stop offset=".62" stop-color="#3bf"/>'
           '<stop offset="1" stop-color="#8a5cff" stop-opacity="0"/></linearGradient>'
           '<filter id="s-soft" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="16"/></filter></defs>'
           + _ribbon(330, 125, 30, 1) + _ribbon(295, 90, 24, .7))
GROUND = f'<path class="s-land" d="M{LEFT} {HORIZON}H{RIGHT}V{HEIGHT}H{LEFT}Z"/>'


def scene(place: str, label: str, relief: str = "mountains", ground: str = None, phone: str = None,
          css: str = "") -> str:
    """A home page's scene, under its hero: the common sky and relief, and
    the site's `place` on the ground.

    place   the site's drawing, SVG elements in the scene's coordinates (WIDTH by HEIGHT, the ground at HORIZON),
            coloured by landscape.css's classes (s-build, s-window...). Ids of its own must not start with "s-".
    label   what the scene shows, in the page's language, for who does not see it: it is one picture.
    relief  "mountains" or "hills", behind the place.
    ground  its own ground instead of the common one (two banks and the water between them).
    phone   another drawing of the place for a phone (760px and under), between SAFE's edges; without it the phone
            shows the middle of `place`.
    css     a class of the site's on the scene, for its --scene-rise.
    """
    if not label.strip():
        raise ValueError("scene: it needs a label, what it shows")
    far, mid = RELIEFS[relief]
    box = f'viewBox="0 0 {WIDTH} {HEIGHT}" aria-hidden="true"'
    drawn = f'<g class="s-wide">{place}</g><g class="s-phone">{phone}</g>' if phone else place
    return (f'<div class="scene{" " + css if css else ""}" role="img" aria-label="{attribute(label)}">'
            f'<svg class="s-sky" {box}>{_stars()}</svg><svg class="s-aurora" {box}>{_AURORA}</svg>'
            f'<svg {box}><path class="s-far" d="{far}"/><path class="s-mid" d="{mid}"/>'
            f'{GROUND if ground is None else ground}{drawn}</svg></div>')


def shot(light: str, alt: str, width: int, height: int, dark: str = None, caption: str = None, phone: tuple = None,
         frame: str = "", lazy: bool = True) -> str:
    """A screenshot, the visitor's theme's: only that one is fetched.

    light, dark    its addresses in each theme; without `dark`, the same in both.
    alt            what it shows; an empty one is refused.
    width, height  its size in pixels, which keeps its place while it loads.
    phone          (light, dark or None, width, height): another cut of it for a phone (600px and under), where a whole
                   desktop screen is too small to read.
    caption        a line under it.
    frame          "console": in a console's body.
    lazy           False for one that shows without scrolling."""
    if not alt.strip():
        raise ValueError(f"shot: {light} needs an alt, what it shows")
    if frame not in ("", "console"):
        raise ValueError(f"shot: no frame {frame}")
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
    return (f'<figure class="shot{" " + frame if frame else ""}"><div class="shot-frame"><picture>{sources}'
            f'<img src="{light}" alt="{attribute(alt)}" width="{width}" height="{height}"{loading}></picture></div>{line}</figure>')


def rows(items) -> str:
    """A list of names and what each is: [(name, text)], one to a row."""
    return '<dl class="rows">' + "".join(f"<div><dt>{name}</dt><dd>{text}</dd></div>" for name, text in items) + "</dl>"
