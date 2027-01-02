"""boreale_site/product.py: an app's site built from a small repository, with
and without a release. The builds need Python-Markdown (skipped without)."""
import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import boreale_site as boreale  # noqa: E402
from boreale_site import product  # noqa: E402

MARKDOWN = importlib.util.find_spec("markdown") is not None


class Keys(dict):
    """A catalog that answers every key with its name."""

    def get(self, key, default=None):
        return super().get(key, key)


class App(product.Product):
    key, name, repo_url = "playguard", "Sample", "https://github.com/boreale-labs/sample"
    docs = [("getting-started", "guide")]
    faq = ["what"]
    simulator_url = "https://sample.example.org/simulator/"

    def load_catalogs(self):
        common = boreale.common_catalogs()
        self.languages = [l for l in boreale.LANGUAGES if l[0] in ("en-US", "fr")]
        self.catalogs = {code: Keys(common[code]) for code, *_ in self.languages}

    def home_page(self, t, lang, to_root, assets):
        return "<p>home</p>", ""

    def nav(self, t, lang, home, path):
        return [("nav_docs", f"{home}docs/getting-started/")], None

    def llms_intro(self, t, version):
        return [f"- {version}"]


def repository(root: Path):
    for path, text in {
        ".release-please-manifest.json": '{".": "1.0.0"}',
        "release-please-config.json": '{"changelog-sections": [{"type": "feat", "section": "Features"}]}',
        "CHANGELOG.md": "# Changelog\n",
        "docs/getting-started.md": "# Start\n\nFrom the card. [README](../README.md).\n\n## Install it\n\n"
                                   "> [!WARNING]\n> Back up first.\n\n[Simulator](https://sample.example.org/simulator/)\n",
        "site/assets/site.js": "",
        "branding/icon.svg": "<svg/>", "branding/mark.svg": "<svg/>",
        "images/apple-touch-icon.png": "", "images/favicon.ico": "", "images/icon-192.png": "", "images/icon-512.png": "",
    }.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def git(root: Path, *args):
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.org",
                    "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                   check=True, capture_output=True)


def build(root: Path, out: Path) -> str:
    with mock.patch.dict(os.environ, {"SITE_OFFLINE": "1"}), contextlib.redirect_stdout(io.StringIO()) as said:
        for name in ("SITE_URL", "SITE_BASE", "SITE_NOINDEX", "SITE_SCREENSHOTS"):
            os.environ.pop(name, None)
        assert App().main([str(out), str(root)]) == 0
    return said.getvalue()


class Text(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(product.github_slug("Locked <em>out</em>?"), "locked-out")

    def test_alert(self):
        self.assertIn('<div class="callout warning">',
                      product.alerts("<blockquote>\n<p>[!WARNING]\nBack up.</p>\n</blockquote>"))

    def test_search_entries(self):
        entries = product.search_entries("a", "A", '<p>intro</p><h2 id="b">B</h2><p>text</p>')
        self.assertEqual([(e["h"], e["u"]) for e in entries], [("", "docs/a/"), ("B", "docs/a/#b")])


@unittest.skipUnless(MARKDOWN, "Python-Markdown is not installed")
class Build(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root, self.out = Path(self.tmp.name) / "repo", Path(self.tmp.name) / "out"
        repository(self.root)

    def read(self, path):
        return (self.out / path).read_text(encoding="utf-8")

    def test_before_the_first_release(self):
        build(self.root, self.out)
        page = self.read("fr/docs/getting-started/index.html")
        self.assertIn('<div class="callout warning">', page)
        self.assertIn('href="../../../simulator/?lang=fr"', page)
        self.assertIn('<script src="../../../assets/product.js"></script>', page)
        self.assertTrue((self.out / "assets" / "product.js").is_file())
        self.assertNotIn('class="since"', self.read("changelog/index.html"))
        self.assertFalse((self.out / "docs" / "dev").exists())
        build(self.root, self.out)  # over a site built before

    def test_the_release_and_main(self):
        (self.root / "CHANGELOG.md").write_text("# Changelog\n\n## 1.0.0 (2026-10-12)\n\n* first\n", encoding="utf-8")
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "chore: release")
        git(self.root, "tag", "v1.0.0")
        doc = self.root / "docs" / "getting-started.md"
        doc.write_text(doc.read_text(encoding="utf-8") + "\n## Later\n\nNew.\n", encoding="utf-8")
        git(self.root, "commit", "-qam", "feat: later (#2)")
        build(self.root, self.out)
        self.assertNotIn('id="later"', self.read("docs/getting-started/index.html"))
        self.assertIn('id="later"', self.read("docs/dev/getting-started/index.html"))
        self.assertIn('class="new-badge"', self.read("docs/dev/getting-started/index.html"))
        self.assertIn("/pull/2", self.read("changelog/index.html"))
        self.assertEqual(json.loads(self.read("docs/search.json"))[-1]["h"], "1.0.0")

    def test_search_engines(self):
        """An English page shown in French is not a French page; lastmod is git's."""
        (self.root / "docs" / "fr").mkdir()
        (self.root / "docs" / "fr" / "getting-started.md").write_text("# Départ\n\nDe la carte.\n", encoding="utf-8")
        App.docs = [("getting-started", "guide"), ("themes", "reference")]
        self.addCleanup(setattr, App, "docs", [("getting-started", "guide")])
        (self.root / "docs" / "themes.md").write_text("# Themes\n\nColours.\n", encoding="utf-8")
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        with mock.patch.dict(os.environ, {"GIT_COMMITTER_DATE": "2026-03-01T12:00:00Z"}):
            git(self.root, "commit", "-qm", "docs: first")
        build(self.root, self.out)
        url = boreale.Site("playguard").url
        shown, sitemap = self.read("fr/docs/themes/index.html"), self.read("sitemap.xml")
        self.assertIn(f'<link rel="canonical" href="{url}docs/themes/">', shown)
        self.assertNotIn('<link rel="alternate" hreflang=', shown)
        self.assertNotIn(f"{url}fr/docs/themes/", self.read("docs/themes/index.html").split("<body")[0])
        self.assertNotIn(f"{url}fr/docs/themes/", sitemap)
        self.assertIn(f'<link rel="canonical" href="{url}changelog/">', self.read("fr/changelog/index.html"))
        self.assertNotIn(f"{url}fr/changelog/", sitemap)
        self.assertIn(f'<link rel="canonical" href="{url}fr/docs/getting-started/">',
                      self.read("fr/docs/getting-started/index.html"))
        self.assertIn(f"<loc>{url}fr/docs/getting-started/</loc>\n    <lastmod>2026-03-01</lastmod>", sitemap)

    def test_its_own_product_js(self):
        (self.root / "site" / "assets" / "product.js").write_text("", encoding="utf-8")
        with self.assertRaises(SystemExit):
            build(self.root, self.out)


if __name__ == "__main__":
    unittest.main()
