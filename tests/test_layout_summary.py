"""tools/layout_summary.py: the verdict first, the same fault on several screens said once, and a part that did not finish."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import layout_summary  # noqa: E402

TOOL = Path(layout_summary.__file__)


def report(problems=(), **more):
    return {"schema": 1, "shard": 1, "shards": 1, "pages": 10, "screens": 5, "browsers": ["chromium"], "axe": 4,
            "both_themes": 0, "seconds": 75, "problems": list(problems), **more}


class Summary(unittest.TestCase):
    def test_a_clean_run(self):
        out = layout_summary.summary([report(), report(seconds=30)], 2)
        self.assertTrue(out.startswith("## ✅ Layout: 20 pages, no problem"), out)
        self.assertIn("2 parts, the slowest 1 min 15 s", out)

    def test_a_fault_on_several_screens_is_one_line(self):
        problems = ["iPhone (402px) /fr/docs/: 500px wide: pre \"x\"", "small phone (320px, dark) /fr/docs/: 500px wide: pre \"x\"",
                    "axe /fr/ (dark): color-contrast (Contrast): .a"]
        out = layout_summary.summary([report(problems)], 1)
        self.assertTrue(out.startswith("## ❌ Layout: 3 problems on 2 pages"), out)
        self.assertIn("**`/fr/docs/`**\n- `500px wide: pre \"x\"` · iPhone (402px) and 1 more", out)
        self.assertIn("· axe, dark", out)
        self.assertLess(out.index("/fr/docs/"), out.index("<sub>"))

    def test_a_fault_of_no_page(self):
        out = layout_summary.summary([report(["chromium, iPhone: what moves in the scene: boom"])], 1)
        self.assertIn("**The whole site**", out)

    def test_a_missing_part_fails(self):
        self.assertTrue(layout_summary.summary([report()], 4).startswith("## ❌ Layout: 3 of 4 parts did not finish"))
        self.assertTrue(layout_summary.summary([], 4).startswith("## ❌"))

    def test_absent_newer_and_unknown_fields(self):
        with tempfile.TemporaryDirectory() as out:
            newer, known = Path(out, "newer.json"), Path(out, "known.json")
            newer.write_text(json.dumps(report(schema=2)), encoding="utf-8")
            known.write_text(json.dumps(report(later="x")), encoding="utf-8")
            done = subprocess.run([sys.executable, str(TOOL), str(Path(out, "absent.json")), str(newer), str(known), "--shards", "2"],
                                  capture_output=True, text=True, check=True)
        self.assertIn("1 of 2 parts did not finish", done.stdout)


if __name__ == "__main__":
    unittest.main()
