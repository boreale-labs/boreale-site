"""A few silent seconds of an app in use, from its web simulator: the `clip` of
a page's screenshot (boreale_site/landscape.py's shot()). For the scripts that take a
site's pictures (PlayGuard's home_shots.py, Pulka's site_screenshots.py), which
bring the simulator to its first screen, then:

    frames = clips.record(page, 7, [(1.2, "a"), (3.4, "right"), (4.2, "a")])
    clips.write(frames, "today-dark.mp4", (1280, 720), [(0, (0, 0, 1280, 720))])
    clips.write(frames, "today-phone-dark.mp4", (760, 340), [(0, RING), (1.3, DIALOG), (4.4, RING)])

The canvas is taken as it is drawn, in real time: a busy machine gives fewer
frames, not a slower clip. MP4 (H.264), which every browser plays, without
sound. Needs Playwright's page, Pillow and ffmpeg (with libx264).
"""
import base64
import bisect
import io
import subprocess
import time
from pathlib import Path

FPS = 25
SCREEN = (1280, 720)
# How long the view takes from one part of the screen to the next, in seconds.
GLIDE = 0.5
# Fewer frames than this in a second is a slide show: the machine had too much to do.
LEAST = 10

_RECORD = """([seconds, fps]) => {
    const clip = window.boreale_clip = { times: [], frames: [], left: 0, done: false };
    const start = performance.now();
    let next = 0;
    const frame = () => {
        const now = (performance.now() - start) / 1000;
        if (now >= seconds) { clip.done = true; return; }
        if (now >= next) {
            next = Math.max(next + 1 / fps, now);
            const i = clip.times.push(now) - 1;
            clip.left += 1;
            document.getElementById('canvas').toBlob((blob) => { clip.frames[i] = blob; clip.left -= 1; }, 'image/jpeg', 0.95);
        }
        requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
}"""
_READ = """([from, to]) => Promise.all(window.boreale_clip.frames.slice(from, to).map((blob) => new Promise((done) => {
    const reader = new FileReader();
    reader.onload = () => done(reader.result.split(',')[1]);
    reader.readAsDataURL(blob);
})))"""


def record(page, seconds, steps):
    """The canvas for `seconds`, while `steps` are played: (when, in seconds; the simulator's steps, as in its `rec=`).
    Returns [(when, JPEG)]."""
    page.evaluate(_RECORD, [seconds, FPS])
    start = time.monotonic()
    for when, step in steps:
        time.sleep(max(0, when - (time.monotonic() - start)))
        page.evaluate("(step) => runSteps(step)", step)
    time.sleep(max(0, seconds - (time.monotonic() - start)))
    end = time.monotonic() + 60
    while not page.evaluate("() => window.boreale_clip.done && !window.boreale_clip.left"):
        if time.monotonic() > end:
            raise RuntimeError("clip: the frames never came")
        time.sleep(0.1)
    times = page.evaluate("() => window.boreale_clip.times")
    if len(times) < LEAST * seconds:
        raise RuntimeError(f"clip: {len(times)} frames in {seconds} s, the machine cannot follow")
    frames = []
    for i in range(0, len(times), 20):
        frames += [base64.b64decode(one) for one in page.evaluate(_READ, [i, i + 20])]
    page.evaluate("() => { delete window.boreale_clip; }")
    return list(zip(times, frames))


def view(cuts, now):
    """The part of the screen shown at `now`: (x, y, width, height). `cuts`: [(from when, the part)], in order; from one
    to the next, the view glides."""
    i = max(bisect.bisect_right([when for when, _ in cuts], now) - 1, 0)
    when, box = cuts[i]
    part = min((now - when) / GLIDE, 1) if i else 1
    part = part * part * (3 - 2 * part)
    before = cuts[i - 1][1] if i else box
    return tuple(a + (b - a) * part for a, b in zip(before, box))


def write(frames, target, size, cuts, quality=29):
    """The clip `target`, `size` pixels (both even), showing `cuts` (view()) of the screen. `quality`: x264's, lower is better."""
    from PIL import Image

    if size[0] % 2 or size[1] % 2:
        raise ValueError(f"clip: {size}, an odd size")
    times = [when for when, _ in frames]
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(FPS),
         "-i", "-", "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryslow",
         "-crf", str(quality), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-color_range", "tv", "-map_metadata", "-1", "-movflags", "+faststart", str(target)], stdin=subprocess.PIPE)
    last, shown, data = None, None, b""
    for n in range(round((times[-1] + 1 / FPS) * FPS)):
        now = n / FPS
        i = max(bisect.bisect_right(times, now + 0.5 / FPS) - 1, 0)
        box = view(cuts, now)
        if (i, box) != shown:
            if last is None or i != shown[0]:
                last = Image.open(io.BytesIO(frames[i][1])).convert("RGB")
            shown = (i, box)
            sx, sy = last.width / SCREEN[0], last.height / SCREEN[1]
            x, y, w, h = box
            data = last.resize(size, Image.Resampling.LANCZOS, box=(x * sx, y * sy, (x + w) * sx, (y + h) * sy)).tobytes()
        ffmpeg.stdin.write(data)
    ffmpeg.stdin.close()
    if ffmpeg.wait():
        raise RuntimeError(f"clip: ffmpeg could not write {target}")
