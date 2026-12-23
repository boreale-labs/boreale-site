#!/usr/bin/env python3
"""Draws the landscape behind every scene (docs/reference.md, "The landscape"): the
sky, the aurora, the mountains in their mist and the lake, at night and at
dawn, in assets/landscape/. What stands on the shore is each site's drawing
(boreale_site/landscape.py), over it.

    tools/draw_landscape.py [<out-dir>]          # assets/landscape/ by default

One composition, two lights: nothing here is a photograph or a generated
picture, only sums of noise, always the same (the seeds are fixed). Its
frame is the scene's drawing, larger (LEFT, TOP and SIZE below, in its
units): landscape.css places it by the same numbers. Its top row is
landscape.css's --sky-1 and its last one --bg, which it melts into.

<light>-moves.webp is what assets/landscape.js moves in it, above the water
only: the curtains alone (the clouds, at dawn), and under them where the sky
is open, white, down to the mountains. The first part is kept as its square
root, which leaves its faint ends smooth.

numpy and Pillow are needed.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# In the drawing's units (1440 by 660, its ground at 486).
LEFT, TOP, SIZE = -560, -420, (2560, 1080)
SHORE = 494                          # where the water starts
PHONE = (320, 800)                   # a phone's part: from x, so wide
MOVES = (960, 686)                   # what moves, in pixels: two parts of 2560 by 914 units
WIDTH, HEIGHT = SIZE
WATER = SHORE - TOP
X = np.arange(WIDTH, dtype=np.float32) + LEFT
Y = np.arange(HEIGHT, dtype=np.float32) + TOP


def rgb(colour):
    return np.array([int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise1(seed, period, octaves=5, rough=0.5):
    """A line of noise along X, about -1 to 1: `period` its largest wave."""
    out, amp, total = np.zeros(WIDTH, np.float32), 1.0, 0.0
    for o in range(octaves):
        knots = np.random.default_rng(seed + o).uniform(-1, 1, int(WIDTH / period) + 4)
        at = np.arange(WIDTH) / period
        i, f = at.astype(int), at % 1
        f = f * f * (3 - 2 * f)
        out += amp * (knots[i] * (1 - f) + knots[i + 1] * f)
        total += amp
        amp, period = amp * rough, period / 2.03
    return out / total


def noise2(seed, px, py, octaves=4):
    """A field of noise, 0 to 1, its largest grain `px` by `py`."""
    out, amp, total = np.zeros((HEIGHT, WIDTH), np.float32), 1.0, 0.0
    for o in range(octaves):
        grid = np.random.default_rng(seed + o).uniform(0, 1, (max(2, int(HEIGHT / py) + 3), max(2, int(WIDTH / px) + 3)))
        field = Image.fromarray(grid.astype(np.float32)).resize((WIDTH, HEIGHT), Image.BICUBIC)
        out += amp * np.asarray(field)
        total += amp
        amp, px, py = amp / 2, px / 2, py / 2
    return out / total


def blur(field, sx, sy):
    """A soft blur of a field, by its size in each direction (scaled down and up)."""
    h, w = field.shape
    small = Image.fromarray(field.astype(np.float32)).resize((max(2, int(w / sx)), max(2, int(h / sy))), Image.BOX)
    return np.asarray(small.resize((w, h), Image.BICUBIC))


def curtain(seed, base, swing, height, folds, shift):
    """One curtain of the aurora seen from under it: a ribbon that folds back
    on itself, each of its points a ray going up. Its light and, at each
    pixel, how high in the ray it is."""
    light, high = np.zeros((HEIGHT, WIDTH), np.float32), np.zeros((HEIGHT, WIDTH), np.float32)
    draw = np.random.default_rng(seed)
    n = 9000
    t = np.linspace(0, 1, n, dtype=np.float32)
    phase = draw.uniform(0, 6.28, 4)
    x = -520 + 2480 * t + folds * np.sin(t * 17 + phase[0]) + folds * 0.30 * np.sin(t * 41 + phase[1])
    # A fold is a loop seen from the side: it comes down as it turns back.
    y = base + folds * 0.17 * np.cos(t * 17 + phase[0]) + folds * 0.10 * np.cos(t * 41 + phase[1]) + swing * np.sin(t * 7.5 + phase[2]) + swing * 0.35 * np.sin(t * 23 + phase[3]) + shift * (t - 0.5)
    rays = np.interp(t, np.linspace(0, 1, 420), draw.uniform(0, 1, 420)) * 0.55 \
        + np.interp(t, np.linspace(0, 1, 70), draw.uniform(0, 1, 70)) * 0.75
    rays = 0.30 + rays ** 1.5
    tall = height * (0.55 + 0.75 * np.interp(t, np.linspace(0, 1, 60), draw.uniform(0, 1, 60)))
    ends = smooth(0.0, 0.16, t) * (1 - smooth(0.80, 1.0, t))
    column = np.arange(HEIGHT, dtype=np.float32)
    for i in range(n):
        at = int(x[i] - LEFT)
        if not 0 <= at < WIDTH:
            continue
        up = (y[i] - TOP) - column
        ray = np.where(up > 0, np.exp(-np.maximum(up, 0) / tall[i]) * (1 - np.exp(-np.maximum(up, 0) / 9)), 0) * rays[i] * ends[i]
        light[:, at] += ray
        high[:, at] += ray * np.clip(up / (tall[i] * 2.2), 0, 1)
    high = blur(high, 5, 6) / np.maximum(blur(light, 5, 6), 1e-4)
    light = light / (1 + light * 0.085)  # where it folds, it does not burn
    return blur(light, 5, 4) * 0.62 + blur(light, 30, 24) * 0.62, np.clip(high, 0, 1)


def ridge(seed, height, period, opening, rough=0.5):
    """A line of mountains: its height over the water at each x, lower where
    the valley opens, in the middle."""
    line = 1 - np.abs(noise1(seed, period, 7, rough))
    line = (line - line.min()) / (line.max() - line.min())
    valley = 1 - opening * np.exp(-((X - 735) / 430) ** 2)
    return SHORE - height * (0.25 + 0.75 * line ** 1.5) * valley


def forest(seed, height, opening):
    """The far shore's trees: a line of points of uneven heights."""
    top = np.zeros(WIDTH, np.float32)
    draw = np.random.default_rng(seed)
    crowd = 0.45 + 0.55 * (noise1(seed + 50, 240, 3) * 0.5 + 0.5)
    valley = 1 - opening * np.exp(-((X - 735) / 470) ** 2)
    for at in np.arange(0, WIDTH, 3.1):
        i = int(at)
        h = height * draw.uniform(0.45, 1) * crowd[i] * valley[i]
        half = max(2.0, h * 0.2)
        a, b = max(0, int(i - half)), min(WIDTH, int(i + half) + 1)
        top[a:b] = np.maximum(top[a:b], h * (1 - np.abs(np.arange(a, b) - at) / half))
    return SHORE - 3 - top


LIGHTS = {
    "night": dict(sky=[(0, "#081020"), (0.12, "#081020"), (0.55, "#0c1e3d"), (0.80, "#12345a"), (1, "#1f5a72")],
                  far="#1a4460", near="#0a1830", mist="#2a7382", mist_light=0.50, wood="#050c1a", bg="#0b1424", water=0.80),
    "dawn": dict(sky=[(0, "#bcd5f2"), (0.12, "#bcd5f2"), (0.42, "#d9dff5"), (0.66, "#f4dfe9"), (0.84, "#ffdccb"), (1, "#ffeedb")],
                 far="#d3c6de", near="#7389b4", mist="#fff0e6", mist_light=0.72, wood="#4a648f", bg="#f3f7fc", water=0.96),
}


def draw(name):
    """The picture, and what moves in it over where the sky is open."""
    light = LIGHTS[name]
    night = name == "night"
    down = np.clip(np.arange(HEIGHT) / WATER, 0, 1)
    stops = np.array([s for s, _ in light["sky"]])
    colours = np.array([rgb(c) for _, c in light["sky"]])
    out = np.stack([np.interp(down, stops, colours[:, k]) for k in range(3)], -1)[:, None, :].repeat(WIDTH, 1).astype(np.float32)
    fade = smooth(0.02, 0.22, down)[:, None]  # the top stays the page's own sky
    ridges = np.full(WIDTH, float(SHORE), np.float32)  # where the sky ends

    if night:
        stars = np.zeros((HEIGHT, WIDTH), np.float32)
        r = np.random.default_rng(11)
        count = 2300
        xs, ys, power = r.integers(1, WIDTH - 1, count), r.integers(1, WATER - 60, count), r.pareto(2.4, count)
        for x, y, p in zip(xs, ys, power):
            p = min(p * 0.34, 1.25)
            stars[y, x] += p
            if p > 0.55:  # a brighter one spreads
                stars[y, x - 1] += p * 0.45
                stars[y, x + 1] += p * 0.45
                stars[y - 1, x] += p * 0.45
                stars[y + 1, x] += p * 0.45
        out += (stars * (1 - 0.8 * smooth(0.6, 1, down)[:, None]) * smooth(0.0, 0.1, down)[:, None])[..., None] * rgb("#dbe8ff")
        # Quieter behind the hero's text (down to y=175, tests/test_landscape.py), the most in the middle.
        quiet = 0.62 - 0.24 * np.exp(-((X - 720) / 470) ** 4)[None, :]
        quiet = quiet + (1 - quiet) * smooth(150, 300, Y)[:, None]
        green, ice, violet = rgb("#19f5c1"), rgb("#2fb4ff"), rgb("#8a5cff")
        dark = np.ones_like(out)  # what the curtains leave of the dark
        for seed, base, swing, height, folds, shift, power in ((3, 292, 40, 84, 96, -84, 0.40), (21, 196, 34, 104, 120, 60, 0.17),
                                                               (40, 96, 26, 120, 130, -30, 0.06)):
            glow, high = curtain(seed, base, swing, height, folds, shift)
            across = smooth(500, 1900, X)[None, :]
            low = green * (1 - across[..., None]) + ice * across[..., None]
            tint = low * (1 - high[..., None]) + violet * high[..., None]
            glow = (1 - np.exp(-glow * power)) * quiet
            veil = 1 - np.clip(glow * fade, 0, 1)[..., None] * tint * 0.92
            out = 1 - (1 - np.clip(out, 0, 1)) * veil
            dark *= veil
        moves = 1 - dark
    else:
        d = np.hypot((X[None, :] - 905) / 1.5, Y[:, None] - 402)
        out += (np.exp(-(d / 250) ** 1.3) * 0.20)[..., None] * rgb("#ffc79a")
        out += (np.exp(-(d / 60) ** 1.6) * 0.30)[..., None] * rgb("#fff2d2")
        streaks = smooth(0.52, 0.78, noise2(5, 620, 44, 5)) * smooth(0.14, 0.42, down)[:, None] * (1 - smooth(0.86, 1, down)[:, None])
        out = out * (1 - streaks[..., None] * 0.5) + rgb("#fff3ef") * streaks[..., None] * 0.5
        out = np.clip(out, 0, 1)
        moves = streaks[..., None].repeat(3, 2)

    # The mountains, from the farthest: each darker, over the mist of the last.
    layers = [(100, 268, 430, 0.34), (209, 214, 360, 0.56), (319, 150, 300, 0.72), (433, 88, 240, 0.82)]
    relief = np.gradient(noise2(77, 96, 170, 6), axis=1) * 42
    for k, (seed, height, period, opening) in enumerate(layers):
        top = ridge(seed, height, period, opening)
        depth = k / (len(layers) - 1)
        body = rgb(light["far"]) * (1 - depth) + rgb(light["near"]) * depth
        ridges = np.minimum(ridges, top)
        below = Y[:, None] - top[None, :]
        cover = np.clip(below + 0.5, 0, 1)
        # Its faces: the relief read along the slope, so that the spurs run down from the crest.
        side = np.clip(np.arange(WIDTH)[None, :] + np.maximum(below, 0) * 0.55, 0, WIDTH - 1).astype(int)
        face = relief[(np.arange(HEIGHT)[:, None] + k * 90) % HEIGHT, side]
        lit = np.clip(0.35 + face, 0, 1) * np.exp(-np.maximum(below, 0) / (height * 0.5))
        shade = body * (1 + (lit[..., None] - 0.25) * (0.60 if night else 0.15) * (1 - depth * 0.5))
        haze = smooth(0.15, 1.0, np.clip(below / (SHORE - top)[None, :].clip(1), 0, 1)) * light["mist_light"] * (1 - depth * 0.62)
        shade = shade * (1 - haze[..., None]) + rgb(light["mist"]) * haze[..., None]
        out = out * (1 - cover[..., None]) + shade * cover[..., None]
    wood = forest(9, 58, 0.72)
    ridges = np.minimum(ridges, wood)
    trees = np.clip(Y[:, None] - wood[None, :] + 0.5, 0, 1)[..., None]
    out = out * (1 - trees) + rgb(light["wood"]) * trees

    # The lake: what is over it, upside down, drawn out by the ripples.
    n = HEIGHT - WATER
    deep = np.arange(n, dtype=np.float32)
    ripple = noise2(301, 210, 7, 4)[:n] - 0.5
    rows = np.clip(WATER - 1 - deep[:, None] * 2.1 - ripple * (3 + deep[:, None] * 0.55), 0, WATER - 1).astype(int)
    cols = np.clip(np.arange(WIDTH)[None, :] + ripple * (2 + deep[:, None] * 0.10), 0, WIDTH - 1).astype(int)
    mirror = out[rows, cols] * light["water"]
    glints = smooth(0.60, 0.78, noise2(411, 150, 3.4, 3)[:n]) * (1 - smooth(20, n * 0.8, deep))[:, None]
    mirror += glints[..., None] * (rgb("#5fd8d0") * 0.10 if night else rgb("#ffffff") * 0.22)
    end = smooth(n * 0.22, n * 0.97, deep)[:, None, None]
    out[WATER:] = mirror * (1 - end) + rgb(light["bg"]) * end
    out[WATER - 1:WATER + 1] = out[WATER - 1:WATER + 1] * 0.6 + rgb(light["mist"]) * 0.4 * (0.6 if night else 1)

    # A grain under what the eye sees, against the bands of a slow gradient.
    grain = np.random.default_rng(1).normal(0, 0.0045, (HEIGHT, WIDTH, 1)).astype(np.float32)
    keep = (smooth(0.0, 0.06, down) * (1 - smooth(HEIGHT - 60, HEIGHT - 8, np.arange(HEIGHT))))[:, None, None]
    open_sky = np.clip(ridges[None, :] - Y[:, None] + 0.5, 0, 1)[:WATER, :, None].repeat(3, 2)
    return bytes_of(out + grain * keep), bytes_of(np.concatenate([np.sqrt(moves[:WATER]), open_sky]))


def bytes_of(picture):
    return (np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8)


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    for name in LIGHTS:
        picture, moves = map(Image.fromarray, draw(name))
        picture.resize((1920, 810), Image.LANCZOS).save(out / f"{name}.webp", quality=84, method=6)
        start = PHONE[0] - LEFT
        picture.crop((start, 0, start + PHONE[1], HEIGHT)).save(out / f"{name}-phone.webp", quality=76, method=6)
        moves.resize(MOVES, Image.LANCZOS).save(out / f"{name}-moves.webp", quality=95, method=6)
    for file in sorted(out.glob("*.webp")):
        print(f"{file.name}: {file.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "assets" / "landscape")
