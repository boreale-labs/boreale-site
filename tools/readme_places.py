"""The places of the projects that have a README and no site, for their banner
(tools/readme_banner.py --place): the same shore as the sites', drawn by
docs/design.md's rules. {name: the drawing}, standing on landscape.HORIZON.
"""
from boreale_site import landscape

GROUND = landscape.HORIZON


def pines(*trees) -> str:
    return "".join(landscape.pine(x, height) for x, height in trees)


def cabin(x: float, lit: bool = True) -> str:
    """A small cabin whose window is the one every other has: `x` is its middle."""
    window = f'<path class="s-window" d="M{x - 15} {GROUND - 36}h30v22h-30z"/>' if lit else ""
    return (f'{landscape.glow(x, GROUND - 24, 58) if lit else ""}'
            f'<path class="s-build-2" d="M{x - 40} {GROUND}v-46h80v46z"/>'
            f'<path class="s-build" d="M{x - 54} {GROUND - 42}L{x} {GROUND - 88}L{x + 54} {GROUND - 42}z"/>'
            f'{window}<path class="s-build-2" d="M{x - 1.5} {GROUND - 36}h3v22h-3zM{x - 15} {GROUND - 26.5}h30v3h-30z"/>')


def kit() -> str:
    """A long workshop, its three gables and windows alike, and a cabin made of the same parts on each side."""
    gables = "".join(f'<path class="s-build" d="M{x - 6} {GROUND - 70}L{x + 42} {GROUND - 118}L{x + 90} {GROUND - 70}z"/>' for x in (594, 678, 762))
    windows = "".join(f'<path class="s-window" d="M{x} {GROUND - 52}h44v32h-44z"/>'
                      f'<path class="s-build-2" d="M{x + 20.5} {GROUND - 52}h3v32h-3zM{x} {GROUND - 37.5}h44v3h-44z"/>' for x in (614, 698, 782))
    return (pines((372, 92), (400, 62), (542, 70), (912, 76), (1062, 98), (1090, 66)) + cabin(468) + cabin(984)
            + landscape.glow(720, GROUND - 40, 150)
            + f'<path class="s-build-2" d="M594 {GROUND}v-72h252v72z"/>' + gables + windows)


def link() -> str:
    """Two masts, a cabin at the foot of each, and a line between them that carries lights over the water."""
    left, right, top, sag = 500, 940, GROUND - 168, 74

    def on_line(t: float) -> tuple[float, float]:
        return left + (right - left) * t, top + 4 * sag * t * (1 - t)

    lights = ""
    for t in (0.2, 0.4, 0.6, 0.8):
        x, y = on_line(t)
        lights += f'{landscape.glow(round(x, 1), round(y + 9, 1), 34)}<circle class="s-window" cx="{x:.1f}" cy="{y + 9:.1f}" r="8"/>'
    masts = "".join(f'<path class="s-build" d="M{x - 13} {GROUND}L{x - 3} {top - 10}h6L{x + 13} {GROUND}h-6L{x} {top + 26}L{x - 7} {GROUND}z"/>'
                    f'<circle style="fill:var(--text)" cx="{x}" cy="{top - 12}" r="6"/>' for x in (left, right))
    middle = (left + right) / 2
    return (pines((330, 86), (356, 58), (1080, 92), (1108, 60)) + cabin(430) + cabin(1010) + masts
            + f'<path class="s-line" style="stroke:var(--text)" stroke-width="3" d="M{left} {top}Q{middle} {top + 2 * sag} {right} {top}"/>' + lights)


def shore() -> str:
    """A row of cabins on one shore, alike, each its own: Boréale's sites."""
    cabins = "".join(cabin(x) for x in (448, 584, 720, 856, 992))
    return pines((350, 96), (378, 64), (516, 58), (652, 74), (788, 60), (924, 78), (1064, 102), (1092, 68)) + cabins


def window() -> str:
    """A long low house, nearly all of it one window with its bar on top: glfw opens windows."""
    return (pines((452, 104), (484, 68), (968, 74), (1000, 112), (1030, 70)) + landscape.glow(720, GROUND - 66, 210)
            + f'<path class="s-build-2" d="M544 {GROUND}v-126h352v126z"/>'
            f'<path class="s-build" d="M520 {GROUND - 122}L560 {GROUND - 152}H880L920 {GROUND - 122}z"/>'
            f'<path class="s-window" d="M568 {GROUND - 108}h304v90h-304z"/>'
            f'<path class="s-build-2" d="M568 {GROUND - 90}h304v5h-304z"/>'
            + "".join(f'<circle class="s-build-2" cx="{x}" cy="{GROUND - 99}" r="4"/>' for x in (582, 597, 612))
            + f'<path class="s-build" d="M800 {GROUND - 62}l34 14-14 5 9 15-7 4-9-15-10 10z"/>')


def curve() -> str:
    """A footbridge in one curve from bank to bank, a lantern on each of its posts: nanovg draws curves."""
    left, right, rise = 500, 940, 230

    def on_curve(t: float) -> tuple[float, float]:
        return left + (right - left) * t, GROUND - 4 * rise / 2 * t * (1 - t)

    posts = ""
    for t in (0.14, 0.32, 0.5, 0.68, 0.86):
        x, y = on_curve(t)
        posts += (f'{landscape.glow(round(x, 1), round(y - 44, 1), 36)}<path class="s-build" d="M{x - 2:.1f} {y:.1f}v-38h4v38z"/>'
                  f'<circle class="s-window" cx="{x:.1f}" cy="{y - 44:.1f}" r="7"/>')
    middle = (left + right) / 2
    return (pines((372, 98), (402, 64), (1040, 66), (1070, 104)) + cabin(448) + cabin(992) + posts
            + f'<path class="s-line" style="stroke:var(--build)" stroke-width="13" d="M{left - 8} {GROUND}Q{middle} {GROUND - rise} {right + 8} {GROUND}"/>'
            + f'<path class="s-line" style="stroke:var(--build)" stroke-width="3" d="M{left} {GROUND - 22}Q{middle} {GROUND - rise - 24} {right} {GROUND - 22}"/>')


def boards() -> str:
    """Two lit boards on the shore, a picture and a letter: stb reads images and fonts."""
    def board(x: float, inside: str) -> str:
        return (landscape.glow(x, GROUND - 92, 120)
                + f'<path class="s-build" d="M{x - 62} {GROUND}v-40h8v40zM{x + 54} {GROUND}v-40h8v40z"/>'
                f'<path class="s-build" d="M{x - 88} {GROUND - 150}h176v118h-176z"/>'
                f'<path class="s-window" d="M{x - 78} {GROUND - 140}h156v98h-156z"/>' + inside)

    picture = (f'<path class="s-build-2" d="M542 {GROUND - 42}l46-62 26 34 20-22 64 50z"/>'
               f'<circle class="s-build-2" cx="662" cy="{GROUND - 116}" r="11"/>')
    letter = (f'<path class="s-build-2" fill-rule="evenodd" d="M788 {GROUND - 54}L813 {GROUND - 128}h14L852 {GROUND - 54}h-14l-5-16h-26l-5 16z'
              f'M811 {GROUND - 82}h18l-9-29z"/>')
    return pines((436, 100), (466, 66), (720, 70), (976, 72), (1008, 106)) + board(620, picture) + board(820, letter)


def store() -> str:
    """A storehouse with its front open on three shelves of crates: libromfs keeps an app's files inside it."""
    shelves = ""
    for row, crates in enumerate((((640, 34), (682, 22), (730, 44)), ((636, 24), (668, 48), (766, 30)), ((646, 44), (700, 30), (738, 52)))):
        y = GROUND - 92 + 36 * row
        shelves += f'<path class="s-build" d="M622 {y}h196v5h-196z"/>' + "".join(
            f'<path class="s-build-2" d="M{x} {y}v-20h{wide}v20z"/>' for x, wide in crates)
    return (pines((430, 72), (984, 76), (1064, 104), (1092, 64), (344, 102)) + cabin(500) + landscape.glow(720, GROUND - 70, 190)
            + f'<path class="s-build-2" d="M594 {GROUND}v-134h252v134z"/>'
            f'<path class="s-build" d="M572 {GROUND - 128}L720 {GROUND - 204}L868 {GROUND - 128}z"/>'
            f'<path class="s-window" d="M622 {GROUND - 122}h196v117h-196z"/>' + shelves
            + f'<path class="s-build" d="M906 {GROUND}v-34h38v34zM916 {GROUND - 34}v-28h30v28z"/>')


def wake() -> str:
    """A sailing boat that leaves the shore, and the wake it draws on the water: Sillage is a boat's wake."""
    water = landscape.SHORE
    return (pines((330, 104), (362, 70), (520, 64)) + cabin(440) + landscape.glow(800, water - 24, 80)
            + f'<path class="s-build" d="M792 {water - 22}v-176h5v176z"/>'
            f'<path style="fill:#eef4fb" d="M802 {water - 190}Q884 {water - 104} 892 {water - 34}H802z"/>'
            f'<path style="fill:#eef4fb" opacity=".72" d="M787 {water - 170}Q738 {water - 96} 726 {water - 34}H787z"/>'
            f'<path class="s-build" d="M706 {water - 24}H914Q900 {water + 4} 872 {water + 6}H744Q718 {water + 4} 706 {water - 24}z"/>'
            f'<circle class="s-window" cx="800" cy="{water - 11}" r="5"/>'
            + "".join(f'<path class="s-line" style="stroke:#eef4fb" opacity="{light}" stroke-width="{thick}" d="M{start} {water + down}Q{start - 120} {water + down + 2} {stop} {water + down + bend}"/>'
                      for start, stop, down, bend, thick, light in ((716, 452, 7, 3, 3, .7), (738, 400, 16, 12, 3.5, .5), (776, 372, 26, 24, 4, .32))))


def camp() -> str:
    """Four tents round a fire, three of them lit: Bivouac says which homebrew still follows the console."""
    def tent(x: float, w: float, h: float, lit: bool = True) -> str:
        top = GROUND - h
        light = (f'<path class="s-window" d="M{x - w * .17:.1f} {GROUND}Q{x - w * .05:.1f} {GROUND - h * .4:.1f} {x} {top + h * .2:.1f}'
                 f'Q{x + w * .05:.1f} {GROUND - h * .4:.1f} {x + w * .17:.1f} {GROUND}Z"/>') if lit else ""
        return (f'{landscape.glow(x, round(GROUND - h * .35, 1), round(w * .85, 1)) if lit else ""}'
                f'<path class="s-build-2" d="M{x - w / 2} {GROUND}Q{x - w * .16:.1f} {GROUND - h * .55:.1f} {x} {top}'
                f'Q{x + w * .16:.1f} {GROUND - h * .55:.1f} {x + w / 2} {GROUND}Z"/>{light}'
                f'<path class="s-build" d="M{x - 1.6} {top - 9}h3.2v12h-3.2z"/>')

    x = 690
    fire = (landscape.smoke(x, GROUND - 34) + landscape.glow(x, GROUND - 14, 80)
            + f'<path class="s-window" d="M{x - 11} {GROUND - 4}C{x - 17} {GROUND - 18} {x - 3} {GROUND - 22} {x - 2} {GROUND - 37}'
            f'C{x + 9} {GROUND - 27} {x + 16} {GROUND - 15} {x + 10} {GROUND - 4}Z"/><path class="s-build" d="M{x - 22} {GROUND - 5}h44v5h-44z"/>')
    return (pines((330, 74), (366, 122), (404, 88), (958, 96), (996, 140), (1038, 104), (1078, 66))
            + tent(478, 96, 64) + tent(584, 122, 84) + fire + tent(790, 112, 76) + tent(888, 78, 50, lit=False))


PLACES = {"camp": camp, "kit": kit, "link": link, "shore": shore, "window": window, "curve": curve, "boards": boards, "store": store, "wake": wake}
# The land of a place that does not stand on the common one.
GROUNDS = {"curve": landscape.shore(190, 700) + landscape.shore(740, 1250), "wake": landscape.shore(230, 640)}
