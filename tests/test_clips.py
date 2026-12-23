"""tools/clips.py: the part of the screen a clip shows, and the file it writes."""
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import clips  # noqa: E402

try:
    from PIL import Image
except ImportError:
    Image = None

WHOLE, PART = (0, 0, 1280, 720), (100, 100, 640, 360)


class Clips(unittest.TestCase):
    def test_the_view_glides_from_one_part_to_the_next(self):
        cuts = [(0, WHOLE), (2, PART), (4, WHOLE)]
        self.assertEqual(clips.view(cuts, 0), WHOLE)
        self.assertEqual(clips.view(cuts, 2), WHOLE)
        self.assertEqual(clips.view(cuts, 2 + clips.GLIDE / 2), (50, 50, 960, 540))
        self.assertEqual(clips.view(cuts, 3), PART)
        self.assertEqual(clips.view(cuts, 9), WHOLE)
        self.assertEqual(clips.view([(0, PART)], 0.1), PART)

    def test_an_odd_size_is_refused(self):
        with self.assertRaises(ValueError):
            clips.write([(0, b"")], "x.mp4", (761, 340), [(0, WHOLE)])

    @unittest.skipUnless(Image and shutil.which("ffmpeg"), "needs Pillow and ffmpeg")
    def test_a_clip_is_written(self):
        frames = []
        for when, colour in ((0, "red"), (0.2, "blue")):
            out = io.BytesIO()
            Image.new("RGB", (1280, 720), colour).save(out, "JPEG")
            frames.append((when, out.getvalue()))
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "fr" / "a.mp4"
            clips.write(frames, target, (320, 180), [(0, WHOLE), (0.1, PART)])
            self.assertEqual(target.read_bytes()[4:8], b"ftyp")


if __name__ == "__main__":
    unittest.main()
