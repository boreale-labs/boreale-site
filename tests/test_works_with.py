"""works-with.json: the shipped file, and what check_works_with refuses."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import boreale_site as boreale  # noqa: E402

ENTRY = {"key": "one-app", "name": "One App", "kind": "app", "by": "someone", "ours": False,
         "url": "https://example.org/one", "about": {code: "Text." for code in boreale.CODES},
         "with": ["playguard"], "platforms": ["switch"]}


class WorksWith(unittest.TestCase):
    def check(self, document):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "works-with.json"
            path.write_text(document if isinstance(document, str) else json.dumps(document), encoding="utf-8")
            return "\n".join(boreale.check_works_with(path))

    def one(self, **changes):
        return self.check({"schema": 1, "entries": [{**ENTRY, **changes}]})

    def test_shipped(self):
        self.assertEqual(boreale.check_works_with(), [])

    def test_absent_or_broken(self):
        self.assertTrue(boreale.check_works_with(Path("/nonexistent/works-with.json")))
        self.assertTrue(self.check("{"))

    def test_newer_schema(self):
        self.assertIn("schema", self.check({"schema": 2, "entries": [ENTRY]}))

    def test_unknown_field(self):
        self.assertEqual(self.one(later=True, detect={"later": "x"}), "")

    def test_same_key_twice(self):
        self.assertIn("twice", self.check({"schema": 1, "entries": [ENTRY, ENTRY]}))

    def test_links(self):
        self.assertIn("not https", self.one(url="http://example.org/"))
        for url in ("https://github.com/a/b/releases/download/v1/b.zip", "https://example.org/app.nro"):
            self.assertIn("download", self.one(url=url), url)

    def test_every_language(self):
        self.assertIn("no about in ja", self.one(about={c: "Text." for c in boreale.CODES if c != "ja"}))

    def test_names(self):
        self.assertIn("kind", self.one(kind="tool"))
        self.assertIn("with", self.one(**{"with": ["nothing"]}))
        self.assertIn("platforms", self.one(platforms=[]))
        self.assertIn(".nro's path", self.one(detect={"nro": ["../x.nro"]}))


if __name__ == "__main__":
    unittest.main()
