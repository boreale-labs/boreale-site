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


PLACES = {"kit": kit, "link": link, "shore": shore}
