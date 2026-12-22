"""tools/doc_stamp.py: the stamp it writes on a translated page, run as a project does, from the folder that holds docs/."""

import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parent.parent / "tools" / "doc_stamp.py"
FRENCH = "# Réglages\n\n<!-- a comment of the page -->\n\nTexte.\n"


class DocStamp(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "docs" / "fr").mkdir(parents=True)
        self.english = self.root / "docs" / "settings.md"
        self.french = self.root / "docs" / "fr" / "settings.md"
        self.english.write_text("# Settings\n\nText.\n", encoding="utf-8")
        self.french.write_text(FRENCH, encoding="utf-8")

    def run_tool(self, *pages):
        return subprocess.run([sys.executable, str(TOOL), *pages], cwd=self.root, capture_output=True, text=True)

    def stamped(self):
        digest = hashlib.sha256(self.english.read_bytes()).hexdigest()[:12]
        return f"<!-- translated from docs/settings.md, sha256 {digest} -->\n{FRENCH}"

    def test_stamp_added_and_page_kept(self):
        self.assertEqual(self.run_tool("docs/fr/settings.md").returncode, 0)
        self.assertEqual(self.french.read_text(encoding="utf-8"), self.stamped())

    def test_stamp_replaced(self):
        self.run_tool("docs/fr/settings.md")
        before = self.stamped()
        self.english.write_text("# Settings\n\nAnother text.\n", encoding="utf-8")
        self.assertEqual(self.run_tool("docs/fr/settings.md").returncode, 0)
        self.assertNotEqual(self.stamped(), before)
        self.assertEqual(self.french.read_text(encoding="utf-8"), self.stamped())

    def test_same_stamp_twice(self):
        self.run_tool("docs/fr/settings.md")
        self.run_tool("docs/fr/settings.md")
        self.assertEqual(self.french.read_text(encoding="utf-8"), self.stamped())

    def test_english_page_missing(self):
        self.english.unlink()
        self.assertNotEqual(self.run_tool("docs/fr/settings.md").returncode, 0)
        self.assertEqual(self.french.read_text(encoding="utf-8"), FRENCH)

    def test_no_page_given(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage", result.stdout)


if __name__ == "__main__":
    unittest.main()
