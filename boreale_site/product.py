"""The website of a console app (PlayGuard, Pulka): a home page, the
documentation (docs/*.md, docs/<language>/*.md) in two versions (the latest
release's and main's), the changelog, and what search engines and AI
assistants read. An app's tools/build_site.py subclasses Product with its
names, its home page and what only its site has, and calls main():

    from boreale_site import product

    class Pulka(product.Product):
        key, name = "pulka", "Pulka"
        repo_url = "https://github.com/boreale-labs/Pulka"
        docs = [("getting-started", "guide"), ...]

        def home_page(self, t, lang, to_root, assets): ...

    sys.exit(Pulka(__doc__).main())

- The home page's texts are site/i18n/<language>.json (en-US.json the
  reference; a text missing elsewhere is shown in English), with the common
  ones of boreale-site's i18n/. `{{app:<key>}}` in them is the app's own text
  for that key, in that language (resources/i18n/<language>/<key>.json), so a
  menu named on the site is named as on the console; `{{version}}` the latest
  release (.release-please-manifest.json), `{{number}}` the same without its
  "v". The site is built in the languages site/i18n/ has a catalog for.
- The documentation is the Markdown of docs/: a language reads
  docs/<language>/ where it has the page (Canadian French reads docs/fr/),
  else the English one, with a note saying so. A translation starts with
  `<!-- translated from docs/<page>.md, sha256 <12 hex> -->`
  (tools/doc_stamp.py writes it): when the English page no longer has that
  hash, the page says that the English one has changed since. Links between the
  docs and to the README become the site's pages; other files of the repository
  link to GitHub.
- SITE_URL is the site's address, SITE_BASE the path its 404.html starts from,
  SITE_NOINDEX=1 keeps a pull request's preview out of search engines,
  SITE_SCREENSHOTS names the folder of the console's screenshots.
- A documentation page a language shows in English, and the changelog outside
  English, has its canonical on the English page and is left out of that
  language's hreflang and of the sitemap. The sitemap's lastmod comes from
  git's history (fetch-depth: 0 in the workflow).

Needs Python-Markdown, which nothing else in boreale-site does.
"""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

from . import LANGUAGES, OG_LOCALES, UMAMI_GATEWAY, Releases, Site, common_catalogs, copy_assets, folder as lang_dir
from . import changed, landscape, latest_versions, summary

# What these sites' pages run beside their own site.js (copied into assets/ by
# main(); the other sites of Boréale do not get it).
SCRIPT = Path(__file__).resolve().parent / "product.js"

# The pages' Content-Security-Policy (GitHub Pages sends no headers): only the
# site's own files, no inline script, nothing from elsewhere.
# connect-src: also Umami's, which counts the audience (UMAMI_GATEWAY).
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; media-src 'self'; "
       f"font-src 'self'; connect-src 'self' {UMAMI_GATEWAY}; object-src 'none'; base-uri 'none'; "
       "form-action 'none'")

# A commit's subject: "feat(console): protect a forwarder with the PIN (#263)".
COMMIT = re.compile(r"^(\w+)(?:\(([^)]*)\))?!?: (.+?)(?: \(#(\d+)\))?$")
ALERTS = {"NOTE": "note", "TIP": "tip", "IMPORTANT": "important", "WARNING": "warning", "CAUTION": "caution"}
TRANSLATED = re.compile(r"<!-- translated from (docs/[\w-]+\.md), sha256 ([0-9a-f]{12}) -->")
# A release's heading in CHANGELOG.md (release-please's): "## [1.2.0](compare link) (2026-10-18)" or "## 1.0.0 (2026-10-12)".
RELEASE = re.compile(r"^## \[?(\d+\.\d+\.\d+)\]?(?:\([^)]*\))? \((\d{4}-\d\d-\d\d)\)\s*$", re.M)


def markdown_module():
    import markdown  # here, so that the rest of boreale-site needs none
    return markdown


def flat(d, prefix=""):
    """{"a": {"b": x}} as {"a/b": x}: the app's texts by their keys."""
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(flat(v, f"{prefix}{k}/"))
        else:
            out[f"{prefix}{k}"] = v
    return out


def github_slug(value, separator="-"):
    """The anchor GitHub gives a heading, so links written for GitHub still work."""
    s = html.unescape(re.sub(r"<[^>]+>", "", value)).strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", separator)


def alerts(body):
    """GitHub's "> [!WARNING]" blockquotes as callouts."""
    def callout(m):
        kind = ALERTS[m.group(1)]
        return f'<div class="callout {kind}">\n<p>'
    body = re.sub(r"<blockquote>\s*<p>\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(?:<br\s*/?>)?\s*", callout, body)
    # The blockquotes opened as callouts close as divs.
    out, stack = [], []
    for token in re.split(r"(<blockquote>|</blockquote>|<div class=\"callout [a-z]+\">)", body):
        if token == "<blockquote>" or token.startswith("<div class=\"callout"):
            stack.append(token)
            out.append(token)
        elif token == "</blockquote>":
            opened = stack.pop() if stack else "<blockquote>"
            out.append("</div>" if opened.startswith("<div") else token)
        else:
            out.append(token)
    return "".join(out)


def back_to_readme(text):
    """Without the docs' "Back to the README." (GitHub's way back, not the
    site's): the sentence that ends with the link to the README, in any language."""
    return re.sub(r"[ \u3000]?[^.!?。！？\n]*\[README\]\([^)]*\)[.。]?", "", text, count=1)


def plain(html_text):
    """The text of some HTML, on one line."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", html_text))).strip()


def screenshot_table(m):
    """A table of screenshots under their names (a row of names, a row of
    images, and so on): a grid of figures, each image with its name, which a
    phone shows one under the other. Any other table as it is."""
    rows = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
            for row in re.findall(r"<tr>(.*?)</tr>", m.group(0), re.S)]
    pairs = list(zip(rows[0::2], rows[1::2]))
    if len(rows) < 2 or len(rows) % 2 or not all(
            len(names) == len(images) and all(re.fullmatch(r"\s*<img [^>]*>\s*", c) for c in images)
            for names, images in pairs):
        return m.group(0)
    figures = "\n".join(f"<figure>{image.strip()}<figcaption>{name.strip()}</figcaption></figure>"
                       for names, images in pairs for name, image in zip(names, images))
    return f'<div class="shots">\n{figures}\n</div>'


def json_ld(data):
    """Structured data for search engines and AI assistants (schema.org): a
    data block, not a script, so the Content-Security-Policy lets it be."""
    text = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{text}\n  </script>\n'


def search_entries(page_name, title, body):
    """The search index' entries of a page: its introduction, then each section (h2)."""
    parts = re.split(r'<h2 id="([^"]*)">(.*?)</h2>', body, flags=re.S)
    entries = [{"p": title, "h": "", "u": f"docs/{page_name}/", "t": plain(parts[0])[:1500]}]
    for i in range(1, len(parts), 3):
        entries.append({"p": title, "h": plain(parts[i + 1]), "u": f"docs/{page_name}/#{parts[i]}",
                        "t": plain(parts[i + 2])[:3000]})
    return entries


class Texts:
    """The site's texts in one language, English underneath: the site's own
    (site/i18n/) and boreale-site's common ones. t[key] is t(key), for
    boreale-site's menus."""

    def __init__(self, product, lang, version):
        self.product, self.lang, self.version = product, lang, version
        self.english = product.catalogs["en-US"]
        self.own = product.catalogs.get(lang, {})

    def __call__(self, key, escape=True):
        value = self.own.get(key, self.english.get(key))
        if value is None:
            raise SystemExit(f"site: no text {key!r} in site/i18n/en-US.json")
        value = value.replace("{{version}}", self.version).replace("{{number}}", self.version.lstrip("v"))
        value = re.sub(r"\{\{app:([^}]+)\}\}", lambda m: self.product.app_text(self.lang, m.group(1)), value)
        return html.escape(value) if escape else value

    def __getitem__(self, key):
        return self(key)


class DocSet:
    """The documentation being built: main's (from the repository), or the
    latest release's (from the files of its tag, its own screenshots under
    assets/<tag>/), at `prefix`: docs/ (the site's, the latest release's
    where it has the page in the language, main's otherwise), docs/dev/,
    docs/<tag>/."""

    def __init__(self, root, pages, tag=None, prefix=None):
        self.root, self.pages, self.tag = root, pages, tag
        self.prefix = prefix or (f"docs/{tag}/" if tag else "docs/")

    def asset(self, path):
        return f"{self.tag}/{path}" if self.tag else path


class Product:
    """An app's website. What an app sets, then what it may override."""

    key = ""            # its entry in sites.json, and its texts (resources/i18n/<language>/<key>.json)
    name = ""
    repo_url = ""
    docs = []           # [(page, "guide" or "reference")], in the sidebar's order
    faq = []            # the home page's questions: faq_<q>_q and faq_<q>_a
    simulator_url = ""  # the documentation's "Try it in the simulator" links, as GitHub shows them
    atom_subtitle = ""
    csp_policy = CSP
    # The documentation's folder of a language (docs/<folder>/), when not its own code.
    doc_folders = {"fr-CA": "fr"}
    # The repository's READMEs, which the docs link to: the home page here.
    readmes = ("README.md",)
    # The console's screens SITE_SCREENSHOTS has in each language, which the
    # documentation shows in the page's.
    localized_shots = ()
    # Whether a page's Markdown is the latest release's where the page is.
    markdown_follows_release = True
    application_category, application_subcategory = "UtilitiesApplication", ""
    download_path = "/releases/latest"
    home_body_class = ""

    def __init__(self, doc=""):
        self.usage = doc
        self.site = Site(self.key, os.environ.get("SITE_URL"))
        self.url = self.site.url
        self.noindex = os.environ.get("SITE_NOINDEX") == "1"
        self.screenshot_dir = os.environ.get("SITE_SCREENSHOTS", "")
        self.root = "."
        self.languages = list(LANGUAGES)
        self.catalogs = {}
        self.versions = {}          # the projects' latest releases, for the menu of Boréale's sites
        self.app_texts = {}
        self.docset = self.dev_docs = DocSet(".", [])
        self.released_docs = None   # the latest release's, when git has its tag
        self.latest_tag_name = None
        self.release_files = {}     # the release's images: their path under assets/ -> their file
        self.unreleased_notes = []  # [(section, [(scope, subject, pull request)])]: main since the release
        self.changed = set()        # main's pages that are not the release's: new, or their English changed
        self.new_sections = {}      # page -> the places (in its sections' order) of main's sections the release had not

    # ---- What an app provides.

    def home_page(self, t, lang, to_root, assets):
        """(body, hero) of the home page, the hero standing on the sky."""
        raise NotImplementedError

    def nav(self, t, lang, home, path):
        """The header's links and the key of the current one (or None): Site.header()'s."""
        raise NotImplementedError

    def llms_intro(self, t, version):
        """llms.txt's lines between the summary and the documentation."""
        raise NotImplementedError

    def llms_links(self):
        """llms.txt's optional links, between the changelog and contributing."""
        return []

    def software_screenshots(self, lang):
        """The home page's screenshots, as absolute addresses (schema.org)."""
        return []

    def software_features(self, t):
        return []

    # ---- What an app may change.

    def screenshot(self, lang, name):
        """The screenshot `name` under assets/."""
        return f"images/screenshots/{name}.png"

    def themed(self, body, lang, to_root, assets):
        """A documentation page's HTML, its screenshots as the app shows them."""
        return body

    def language_assets(self, lang):
        """The repository's files the pages in `lang` use beside what the documentation links."""
        return []

    def doc_extras_before_contents(self, t, page_name):
        """HTML under a page's first paragraph, before its contents (a phone's)."""
        return ""

    def doc_extras(self, t, page_name, to_root, body):
        """A documentation page's body, with what only this app's site adds."""
        return body

    def search_placeholder(self, t, lang):
        return t("search_short")

    def report_bug(self, t):
        """The footer's way to report a bug: (label, address or None)."""
        return t("report_bug"), f"{self.repo_url}/issues/new/choose"

    def inner_hero(self, heading):
        """The sky of a page that is not the home page, when it is not the
        page's title alone."""
        return ""

    def lightbox_label(self):
        return "screens_title"

    def lightbox(self, t, body):
        """The screenshots, larger (product.js), on the pages that have some."""
        if 'class="shots"' not in body:
            return ""
        return f"""  <dialog class="lightbox" aria-label="{t(self.lightbox_label())}">
    <figure><img alt=""><figcaption></figcaption></figure>
    <button type="button" class="lightbox-close" aria-label="{t('close')}"></button>
    <button type="button" class="lightbox-prev" aria-label="{t('previous')}"></button>
    <button type="button" class="lightbox-next" aria-label="{t('next')}"></button>
  </dialog>
"""

    def csp(self, body):
        """The page's Content-Security-Policy."""
        return self.csp_policy

    def changelog_empty(self, t):
        """What the changelog says before the first release."""
        return ""

    def changelog_frame(self, content):
        return f"""    <div class="doc doc-alone">
      <article class="prose log">
{content}
      </article>
    </div>
"""

    # ---- The repository.

    def read_json(self, *parts):
        with open(os.path.join(self.root, *parts), encoding="utf-8") as f:
            return json.load(f)

    def app_text(self, lang, key):
        def texts(code):
            return flat(self.read_json("resources", "i18n", code, f"{self.key}.json"))
        if lang not in self.app_texts:
            self.app_texts[lang] = texts(lang)
        value = self.app_texts[lang].get(key) or texts("en-US").get(key)
        if value is None:
            raise SystemExit(f"site: no app text {key!r}")
        return value.rstrip(".…").rstrip()   # "Find on this network…" as a menu's name

    def load_catalogs(self):
        """The languages site/i18n/ has a catalog for, and their texts. A text
        lives in one place: a catalog that has a common key stops the build."""
        common = common_catalogs()
        own_dir = os.path.join(self.root, "site", "i18n")
        self.languages = [l for l in LANGUAGES if os.path.exists(os.path.join(own_dir, f"{l[0]}.json"))]
        for code, *_ in self.languages:
            own = self.read_json("site", "i18n", f"{code}.json")
            twice = sorted(set(own) & set(common[code]))
            if twice:
                raise SystemExit(f"site: site/i18n/{code}.json has {', '.join(twice)}, boreale-site's (i18n/)")
            self.catalogs[code] = {**own, **common[code]}

    # ---- The documentation's versions.

    def git(self, *args):
        """git's output in the repository, or None (no git, no history: a tarball,
        a shallow clone)."""
        try:
            return subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            return None

    def latest_tag(self):
        """The latest release's tag reachable from here (v1.2.0), or None."""
        out = self.git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*", "HEAD")
        return out.strip() if out else None

    def release_docs(self, tag, into):
        """The release's documentation, its Markdown and screenshots out of its
        tag into `into`: a DocSet of the pages it had, or None."""
        listing = self.git("ls-tree", "-r", "--name-only", tag, "docs", "images/screenshots")
        if not listing:
            return None
        root = os.path.realpath(into)
        for path in listing.splitlines():
            target = os.path.realpath(os.path.join(root, path))
            if not target.startswith(root + os.sep):   # nothing outside `into`
                continue
            try:
                data = subprocess.run(["git", "-C", self.root, "show", f"{tag}:{path}"],
                                      capture_output=True, check=True).stdout
            except (OSError, subprocess.CalledProcessError):
                return None
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as f:
                f.write(data)
        pages = [(p, s) for p, s in self.docs if os.path.exists(os.path.join(into, "docs", f"{p}.md"))]
        return DocSet(into, pages, tag) if pages else None

    def unreleased(self, tag):
        """What main has since `tag`, as the next release's notes will say it
        (release-please-config.json's sections, its hidden types left out)."""
        out = self.git("log", "--first-parent", "--format=%s", f"{tag}..HEAD")
        if not out:
            return []
        config = self.read_json("release-please-config.json")
        sections = {s["type"]: s["section"] for s in config["changelog-sections"] if not s.get("hidden")}
        order = list(dict.fromkeys(sections.values()))
        grouped = {}
        for subject in out.splitlines():
            m = COMMIT.match(subject)
            if not m or m.group(1) not in sections or subject.startswith("chore(main): release"):
                continue
            grouped.setdefault(sections[m.group(1)], []).append((m.group(2) or "", m.group(3), m.group(4)))
        return [(s, grouped[s]) for s in order if s in grouped]

    @staticmethod
    def english_headings(root, page_name):
        """The sections of docs/<page>.md under `root`, in order (their anchors)."""
        with open(os.path.join(root, "docs", f"{page_name}.md"), encoding="utf-8") as f:
            return [github_slug(m) for m in re.findall(r"^#{2,3} (.+?)\s*$", f.read(), re.M)]

    def compare_release(self):
        """Which of main's pages are not the release's (new, or their English
        changed), and in those the release had, which sections are new."""
        release = self.released_docs
        for page_name, _ in self.docs:
            if page_name not in dict(release.pages):
                self.changed.add(page_name)
                continue
            with open(os.path.join(self.dev_docs.root, "docs", f"{page_name}.md"), encoding="utf-8") as f, \
                    open(os.path.join(release.root, "docs", f"{page_name}.md"), encoding="utf-8") as g:
                if f.read().rstrip() == g.read().rstrip():
                    continue
            self.changed.add(page_name)
            had = set(self.english_headings(release.root, page_name))
            self.new_sections[page_name] = {i for i, h in enumerate(self.english_headings(self.dev_docs.root, page_name))
                                            if h not in had}

    def release_serves(self, page_name, lang):
        """Whether the site's page (docs/<page>/) in `lang` is the latest
        release's: it had the page, written in that language."""
        release = self.released_docs
        if not release or page_name not in dict(release.pages):
            return False
        return lang == "en-US" or os.path.exists(os.path.join(release.root, "docs", self.doc_folder(lang), f"{page_name}.md"))

    # ---- Markdown.

    def rewrite_links(self, body, source, lang, to_root, assets):
        """Links of a document of the repository (`source`, its path) as the site's."""
        folder = os.path.dirname(source)

        def target(url):
            parts = urlsplit(url)
            if url.startswith(self.simulator_url) and not parts.fragment:
                # The tags a page was written with for GitHub (utm_source=github)
                # stay there: on the site, the link is to the site itself.
                kept = urlencode([(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                                  if not k.startswith("utm_")])
                query = "&".join(q for q in [kept, f"lang={lang}"] if q)
                return f"{to_root}simulator/?{query}"
            if parts.scheme or url.startswith(("#", "mailto:")):
                return url
            path = os.path.normpath(os.path.join(folder, parts.path)).replace(os.sep, "/")
            anchor = f"#{parts.fragment}" if parts.fragment else ""
            name = os.path.basename(path)
            docset = self.docset
            if path.startswith("docs/") and name.endswith(".md") and name[:-3] in dict(docset.pages):
                # From main's page on docs/, to a page docs/ shows as the
                # release's: main's, at docs/dev/ (its sections, its anchors).
                prefix = docset.prefix
                if prefix == "docs/" and not docset.tag and self.release_serves(name[:-3], lang):
                    prefix = "docs/dev/"
                return f"{to_root}{lang_dir(lang)}{prefix}{name[:-3]}/{anchor}"
            if path in self.readmes:
                return f"{to_root}{lang_dir(lang)}{anchor}"
            # The console's in the page's language: main's only (a release keeps its own).
            if not docset.tag and path.startswith("images/screenshots/") and name[:-4] in self.localized_shots:
                path = self.screenshot(lang, name[:-4])
            if path.startswith("images/"):
                asset = docset.asset(path)
                if docset.tag:
                    self.release_files[asset] = os.path.join(docset.root, path)
                assets.add(asset)
                return f"{to_root}assets/{asset}"
            return f"{self.repo_url}/blob/{docset.tag or 'main'}/{path}{anchor}"

        return re.sub(r'(href|src)="([^"]+)"',
                      lambda m: f'{m.group(1)}="{html.escape(target(html.unescape(m.group(2))))}"', body)

    def english_hash(self, source):
        with open(os.path.join(self.docset.root, source), "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()[:12]

    def doc_folder(self, lang):
        """docs/<folder>/: the documentation in `lang`, where it has the page."""
        return self.doc_folders.get(lang, lang)

    def doc_source(self, page, lang):
        """The Markdown `lang` reads for docs/<page>.md, and whether it is in that language."""
        folder = self.doc_folder(lang)
        if lang != "en-US" and os.path.exists(os.path.join(self.docset.root, "docs", folder, f"{page}.md")):
            return f"docs/{folder}/{page}.md", True
        return f"docs/{page}.md", lang == "en-US"

    def outdated(self, source):
        """Whether a translation's English page changed since it was translated."""
        with open(os.path.join(self.docset.root, source), encoding="utf-8") as f:
            mark = TRANSLATED.search(f.readline())
        return bool(mark) and self.english_hash(mark.group(1)) != mark.group(2)

    def render_doc(self, page, lang, to_root, assets):
        """(title, html, toc, translated, source path) of docs/<page>.md for `lang`."""
        source, translated = self.doc_source(page, lang)
        with open(os.path.join(self.docset.root, source), encoding="utf-8") as f:
            text = back_to_readme(f.read())
        md = markdown_module().Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                                        extension_configs={"toc": {"slugify": github_slug, "toc_depth": "2-3"}})
        body = md.convert(text)
        title_match = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        title = re.sub(r"<[^>]+>", "", title_match.group(1)) if title_match else page
        body = re.sub(r"<h1[^>]*>.*?</h1>", "", body, count=1, flags=re.S)
        body = alerts(self.rewrite_links(body, source, lang, to_root, assets))
        # A paragraph for GitHub only (<!-- github-only --> before it): what the
        # site shows otherwise, such as screenshots in the page's language.
        body = re.sub(r"<!-- github-only[^>]*-->\s*<p>.*?</p>\s*", "", body, flags=re.S)
        body = re.sub(r"<table>.*?</table>", screenshot_table, body, flags=re.S)
        body = re.sub(r"<table>", '<div class="table"><table>', body).replace("</table>", "</table></div>")
        body = self.themed(body, lang, to_root, assets)
        return html.unescape(title), body, md.toc_tokens, translated, source

    # ---- Pages.

    def home_title(self, t):
        """The home page's title, which the share image says too (tools/share_images.py)."""
        return f"{self.name} — {t('tagline', escape=False)}"

    def page(self, t, lang, to_root, path, title, body, description=None, body_class="", full_title=None,
             structured=(), markdown_url=None, indexed=True, hero="", home=False, lost="", languages=None):
        """A whole page: `path` is its place under the language's folder ('' or 'docs/x/').
        The header stands on the sky with the `hero` under it: the `home` page's
        and its scene, else the page's name (boreale-site's landscape).
        `languages`: those that have the page in their own words, all the
        site's by default (Site.indexing())."""
        code, _, _, html_lang = next(l for l in self.languages if l[0] == lang)
        description = description or t("meta_description")
        head = []
        if indexed:
            written = languages if languages is not None else [l[0] for l in self.languages]
            head.append(textwrap.indent(self.site.indexing(lang, path, languages=written), "  "))
            head.append(f'  <meta property="og:url" content="{self.site.address(lang, path)}">')
        if markdown_url:
            head.append(f'  <link rel="alternate" type="text/markdown" href="{markdown_url}">')
        if self.noindex or not indexed:
            head.append('  <meta name="robots" content="noindex">')
        top = f"{to_root}{lang_dir(lang)}"
        hero = hero or f'    <section class="hero hero-inner"><h1>{html.escape(title)}</h1></section>\n'
        full_title = full_title or (self.name if not title else f"{title} · {self.name}")
        head_extra = "\n".join(head)
        nav_links, current = self.nav(t, lang, top, path)
        footer = landscape.footer(
            self.site, lang, t, to_root,
            columns=[(t("docs_title"), [(t(f"doc_{p}"), f"{top}docs/{p}/") for p, s in self.docs if s == "guide"]),
                     (self.name, [("GitHub", self.repo_url), (t("footer_changelog"), f"{top}changelog/"),
                                  (t("releases_feed"), f"{self.url}releases.atom"), self.report_bug(t)])],
            about=[t("footer_license")], fine=t("footer_nintendo"))
        # The audience, counted by Umami Cloud, only from the site's own
        # address; a pull request's preview has none.
        umami = "" if self.noindex else f"  {self.site.audience(to_root)}\n"
        # The English home page, the site's root: a first visit goes on to the
        # browser's language from there, a returning one to the language chosen
        # (lang.js).
        # The root's 404.html (`lost`, the site's path) sends to its language's.
        first_visit = " data-first-visit" if lang == "en-US" and home else f' data-lost="{lost}"' if lost else ""
        return f"""<!doctype html>
<html lang="{html_lang}" data-lang="{code}"{first_visit}>
<head>
  <meta charset="utf-8">
  <meta name="referrer" content="no-referrer">
  <meta http-equiv="Content-Security-Policy" content="{self.csp(body)}">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{description}">
{head_extra}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{self.name}">
  <meta property="og:locale" content="{OG_LOCALES[code]}">
  <meta property="og:title" content="{html.escape(full_title)}">
  <meta property="og:description" content="{description}">
{textwrap.indent(self.site.share_image(code, self.home_title(t)), "  ")}
  {landscape.theme(to_root if home else None)}
  <link rel="icon" href="{to_root}assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{to_root}assets/apple-touch-icon.png">
  <meta name="apple-mobile-web-app-title" content="{self.name}">
  <meta name="format-detection" content="telephone=no">
  <meta name="application-name" content="{self.name}">
  <link rel="manifest" href="{to_root}assets/site.webmanifest">
  <link rel="sitemap" type="application/xml" href="{self.url}sitemap.xml">
  <link rel="alternate" type="application/atom+xml" title="{self.name} releases" href="{self.url}releases.atom">
{"".join(json_ld(d) for d in structured)}
  <link rel="preload" href="{to_root}assets/fonts/sora.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{to_root}assets/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>
  <script src="{to_root}assets/moved.js"></script>
  <script src="{to_root}assets/lang.js"></script>
  <link rel="stylesheet" href="{to_root}assets/boreale.css">
  <link rel="stylesheet" href="{to_root}assets/landscape.css">
  <link rel="stylesheet" href="{to_root}assets/site.css">
  <script src="{to_root}assets/chrome.js" defer></script>
{umami}</head>
<body class="{body_class}">
  {self.site.skip(t)}
  {landscape.sky() if home else self.site.sky()}
  {landscape.header(self.site, lang, t, to_root, path, links=nav_links, cta=("nav_simulator", f"{to_root}simulator/?lang={code}"),
                    github=self.repo_url, current=current, label=self.name, latest=self.versions, home=top)}
{hero}  </div>
  <main id="main">
{body}
  </main>
  {footer}
{self.lightbox(t, body)}  <script src="{to_root}assets/boreale.js"></script>
  <script src="{to_root}assets/site.js"></script>
  <script src="{to_root}assets/{SCRIPT.name}"></script>
</body>
</html>
"""

    # ---- The documentation's pages.

    def docs_search(self, t, lang, to_root):
        """The documentation's search box: product.js shows it, and searches docs/search.json."""
        return (f'      <div class="doc-search" hidden><input type="search" data-audience="search" placeholder="{self.search_placeholder(t, lang)}"'
                f' aria-label="{t("search_placeholder")}" aria-controls="doc-results" autocomplete="off"'
                f' autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="search"'
                f' data-index="{to_root}{lang_dir(lang)}docs/search.json" data-none="{t("search_none")}">'
                f'<kbd class="search-key" aria-hidden="true">/</kbd>'
                f'<ol id="doc-results" class="doc-results" hidden></ol></div>')

    def other_entries(self, t):
        """The search index' entries beside the documentation: the home page's
        questions (what a visitor types) and each release of the changelog,
        their addresses from the language's folder (product.js opens a question
        or an older release a link leads to)."""
        entries = [{"p": t("faq_title", escape=False), "h": t(f"faq_{q}_q", escape=False), "u": f"#faq-{q}",
                    "t": t(f"faq_{q}_a", escape=False)} for q in self.faq]
        entries += [{"p": t("footer_changelog", escape=False), "h": version, "u": f"changelog/#v{version}",
                     "t": plain(body)[:3000]} for version, _, body in self.changelog_releases()]
        return entries

    def docs_list(self, t, lang, to_root, current):
        home = f"{to_root}{lang_dir(lang)}"
        out = []
        for section in ("guide", "reference"):
            items = "".join(
                f'<li><a href="{home}{self.docset.prefix}{p}/"{" aria-current=\"page\"" if p == current else ""}>{t(f"doc_{p}")}</a></li>'
                for p, s in self.docset.pages if s == section)
            if not items:
                continue
            out.append(f'      <div class="doc-group"><h3>{t(f"docs_{section}")}</h3><ul>{items}</ul></div>')
        return f'      <div class="doc-list">\n' + "\n".join(out) + "\n      </div>"

    def doc_versions(self, t, lang, to_root, page_name):
        """The documentation's two versions, the latest release's and main's, as
        links to this page in each (to the first page of the release's when it
        did not have this one): (the switch, the release's link, main's link)."""
        release_set = self.released_docs
        if not release_set:
            return "", "", ""
        home = f"{to_root}{lang_dir(lang)}"
        released = [p for p, _ in release_set.pages]
        release = f"{home}{release_set.prefix}{page_name if page_name in released else released[0]}/"
        main_page = f"{home}docs/dev/{page_name}/"
        current = ' aria-current="page"'
        switch = (f'      <nav class="doc-versions" aria-label="{t("doc_version")}">'
                  f'<a href="{release}"{current if self.docset.tag else ""}>{release_set.tag}</a>'
                  f'<a href="{main_page}"{"" if self.docset.tag else current}>{t("doc_dev")}</a></nav>')
        return switch, release, main_page

    def release_text(self, t, key):
        """A text naming the latest release (its tag, v1.2.0)."""
        return t(key).replace("{{release}}", self.latest_tag_name or "")

    def section_anchor(self, page_name, lang, english_id):
        """The anchor in `lang`'s page of the section English calls `english_id`:
        the heading at the same place (a translation keeps the page's sections),
        else the page itself."""
        def headings(source):
            with open(os.path.join(self.dev_docs.root, source), encoding="utf-8") as f:
                return [github_slug(m) for m in re.findall(r"^#{2,3} (.+?)\s*$", f.read(), re.M)]
        english = headings(f"docs/{page_name}.md")
        source, _ = self.doc_source(page_name, lang)
        own = headings(source)
        if english_id not in english or len(own) != len(english):
            return ""
        return f"#{own[english.index(english_id)]}"

    def doc_body(self, t, lang, to_root, page_name, assets):
        title, body, toc, translated, source = self.render_doc(page_name, lang, to_root, assets)
        docset = self.docset
        versions, release_page, main_page = self.doc_versions(t, lang, to_root, page_name)
        untranslated = self.release_text(t, "doc_release_untranslated") if docset.tag else t("doc_untranslated")
        note = "" if translated else f'      <p class="callout note">{untranslated}</p>\n'
        if translated and lang != "en-US" and self.outdated(source):
            note = (f'      <p class="callout note">{t("doc_outdated")} '
                    f'<a href="{to_root}{docset.prefix}{page_name}/" hreflang="en">{t("doc_english")}</a></p>\n')
        # Which version this page describes, and the other one: main's says so
        # where it is not the release's (a new page, or one that changed).
        if docset.tag:
            note = (f'      <p class="callout tip">{self.release_text(t, "doc_release_note")} '
                    f'<a href="{main_page}">{t("doc_release_see_dev")}</a></p>\n') + note
        elif self.released_docs and page_name in self.changed:
            new_page = page_name not in dict(self.released_docs.pages)
            links = [] if new_page else [f'<a href="{release_page}">{self.release_text(t, "doc_dev_see_release")}</a>']
            # What's coming: the changelog's section, there only when main has a
            # change its notes will list (not when it has only hidden ones: ci, chore).
            if self.unreleased_notes:
                links.append(f'<a href="{to_root}{lang_dir(lang)}changelog/#dev">{t("doc_dev_whats_new")}</a>')
            note = (f'      <p class="callout note">{self.release_text(t, "doc_dev_new_page" if new_page else "doc_dev_note")} '
                    f'{" · ".join(links)}</p>\n') + note
        # The page's sections (its h2: toc_depth leaves the h1 out).
        toc_items = "".join(f'<li><a href="#{h["id"]}">{h["name"]}</a></li>' for h in toc)
        # The same under the page's first paragraph where there is no room for
        # them beside the page (a phone, a tablet): folded.
        shown = body
        if toc_items:
            folded = (f'<details class="toc-mobile"><summary>{t("on_this_page")}</summary>'
                      f'<ul>{toc_items}</ul></details>\n')
            # After the first paragraph when nothing but comments comes before it.
            start = body.find("<p>")
            end = 0
            if start >= 0 and not re.sub(r"<!--.*?-->", "", body[:start], flags=re.S).strip():
                end = body.find("</p>", start) + len("</p>")
                end += body[end:end + 1] == "\n"
            folded = self.doc_extras_before_contents(t, page_name) + folded
            shown = body[:end] + folded + body[end:]
        shown = self.doc_extras(t, page_name, to_root, shown)
        # main's sections the release had not: "New", in any language (a
        # translation keeps the English page's sections, in the same order).
        new = set() if docset.tag else self.new_sections.get(page_name, set())
        count = len(re.findall(r'<h[23] id="', shown))
        if new and count != len(self.english_headings(self.dev_docs.root, page_name)):
            new = set()
        places = iter(range(count))
        badge = f' <span class="new-badge">{t("doc_new")}</span>'
        # A translation's sections answer to the English anchors too (data-en,
        # product.js): the app's links name the English ones.
        english = self.english_headings(docset.root, page_name) if translated and lang != "en-US" else []
        if len(english) != count:
            english = []

        def heading(m):
            at = next(places)
            alias = f' data-en="{english[at]}"' if english and english[at] != m.group(2) else ""
            return (f'<{m.group(1)} id="{m.group(2)}"{alias}>{m.group(3)}{badge if at in new else ""}'
                    f'<a class="anchor" href="#{m.group(2)}"'
                    f' aria-label="{t("anchor_link")}"></a></{m.group(1)}>')
        # A link to each section, to share it.
        shown = re.sub(r'<(h[23]) id="([^"]+)">(.*?)</h[23]>', heading, shown, flags=re.S)
        # The pages before and after this one, in the sidebar's order.
        names = [p for p, _ in docset.pages]
        at = names.index(page_name)
        home = f"{to_root}{lang_dir(lang)}"
        pager = "".join(
            f'<a class="{cls}" href="{home}{docset.prefix}{names[i]}/"><span>{t(label)}</span>{t(f"doc_{names[i]}")}</a>'
            for cls, label, i in (("prev", "previous", at - 1), ("next", "next", at + 1)) if 0 <= i < len(names))
        # The page's description: its first paragraph (the one under the title).
        first = re.search(r"<p>(.*?)</p>", body, re.S)
        description = summary(plain(first.group(1))) if first else ""
        return title, translated, description, body, f"""    <div class="doc">
      <nav class="doc-nav" aria-label="{t('docs_title')}">
{versions}
{self.docs_search(t, lang, to_root) if docset.prefix == "docs/" else ""}
{self.docs_list(t, lang, to_root, page_name)}
      </nav>
      <article class="prose" data-copy="{t('copy')}" data-copied="{t('copied')}">
{note}{shown}
        <nav class="pager" aria-label="{t('docs_title')}">{pager}</nav>
        <p class="edit"><a href="{self.repo_url}/blob/{docset.tag or 'main'}/{source}">{t('doc_on_github')}</a></p>
      </article>
      {f'<nav class="toc" aria-label="{html.escape(title)}"><ul>{toc_items}</ul></nav>' if toc_items else ''}
    </div>
"""

    # ---- For search engines and AI assistants.

    def markdown_lang(self, page, lang):
        """The language of the Markdown `lang`'s page of docs/<page>.md is published in."""
        source, _ = self.doc_source(page, lang)
        folder = source.split("/")[1] if source.count("/") == 2 else ""
        return next((code for code, *_ in self.languages if code == folder), "en-US")

    def markdown_langs(self):
        """The languages the documentation is written in: its Markdown and llms.txt are theirs."""
        return ["en-US"] + [code for code, *_ in self.languages
                            if code != "en-US" and self.doc_folder(code) == code
                            and os.path.isdir(os.path.join(self.root, "docs", code))]

    def markdown_doc(self, page, lang, assets):
        """docs/<page>.md as published next to its page, of the same version
        (self.docset), for AI assistants: its links absolute, to the site's
        Markdown, images and pages, else to GitHub."""
        source, _ = self.doc_source(page, lang)
        docset = self.docset
        with open(os.path.join(docset.root, source), encoding="utf-8") as f:
            text = back_to_readme(f.read())
        folder = os.path.dirname(source)

        def target(m):
            url = m.group(2)
            parts = urlsplit(url)
            if parts.scheme or url.startswith(("#", "mailto:")):
                return m.group(0)
            path = os.path.normpath(os.path.join(folder, parts.path)).replace(os.sep, "/")
            anchor = f"#{parts.fragment}" if parts.fragment else ""
            name = os.path.basename(path)
            if path.startswith("docs/") and name.endswith(".md") and name[:-3] in dict(self.docs):
                url = f"{self.url}{lang_dir(lang)}docs/{name[:-3]}.md{anchor}"
            elif path in self.readmes:
                url = f"{self.url}{lang_dir(lang)}{anchor}"
            elif path.startswith("images/"):
                asset = docset.asset(path)
                if docset.tag:
                    self.release_files[asset] = os.path.join(docset.root, path)
                assets.add(asset)
                url = f"{self.url}assets/{asset}"
            else:
                url = f"{self.repo_url}/blob/{docset.tag or 'main'}/{path}{anchor}"
            return f"{m.group(1)}{url}{m.group(3)}"

        return re.sub(r"(\]\()([^)\s]+)(\))", target, text)

    def software(self, t, lang, version, url):
        """The app as schema.org describes an application."""
        return {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": self.name,
            "url": url,
            "description": t("meta_description", escape=False),
            "applicationCategory": self.application_category,
            "applicationSubCategory": self.application_subcategory,
            "operatingSystem": "Nintendo Switch (Atmosphère custom firmware)",
            "softwareVersion": version.lstrip("v"),
            "downloadUrl": f"{self.repo_url}{self.download_path}",
            "releaseNotes": f"{self.repo_url}/blob/main/CHANGELOG.md",
            "license": "https://www.gnu.org/licenses/gpl-3.0.html",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "image": f"{self.url}assets/social/{lang}.jpg",
            "screenshot": self.software_screenshots(lang),
            "featureList": self.software_features(t),
            "inLanguage": [hl for _, _, _, hl in self.languages],
            "author": {"@type": "Person", "name": "JigSawFr", "url": "https://github.com/JigSawFr"},
            "sameAs": [self.repo_url],
        }

    def home_data(self, t, lang, version):
        url = self.site.address(lang)
        html_lang = next(l[3] for l in self.languages if l[0] == lang)
        return [
            {"@context": "https://schema.org", "@type": "WebSite", "name": self.name, "url": url,
             "inLanguage": html_lang},
            self.software(t, lang, version, url),
            {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": html_lang,
             "mainEntity": [{"@type": "Question", "name": t(f"faq_{q}_q", escape=False),
                             "acceptedAnswer": {"@type": "Answer", "text": t(f"faq_{q}_a", escape=False)}}
                            for q in self.faq]},
        ]

    def doc_data(self, t, lang, page_name, title, description, translated):
        home = self.site.address(lang)
        # The page's canonical address: the English one's when it is not translated.
        url = f"{self.site.address(lang if translated else 'en-US')}docs/{page_name}/"
        content_lang = next(l[3] for l in self.languages if l[0] == (lang if translated else "en-US"))
        return [
            {"@context": "https://schema.org", "@type": "TechArticle", "headline": title, "description": description,
             "url": url, "inLanguage": content_lang, "about": {"@type": "SoftwareApplication", "name": self.name},
             "isPartOf": {"@type": "WebSite", "name": self.name, "url": home}},
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": self.name, "item": home},
                {"@type": "ListItem", "position": 2, "name": t("docs_title", escape=False), "item": f"{home}docs/getting-started/"},
                {"@type": "ListItem", "position": 3, "name": title, "item": url}]},
        ]

    def llms_txt(self, t, version, descriptions, full_docs=None):
        """llms.txt (llmstxt.org): what the app is and where its documentation
        is, in Markdown, for AI assistants; with `full_docs`, llms-full.txt, every
        page of the documentation in it."""
        p = lambda key: t(key, escape=False)
        lines = [
            f"# {self.name}", "",
            f"> {p('meta_description')}", "",
            *self.llms_intro(t, version),
            "",
            "## Documentation", "",
        ]
        lines += [f"- [{p(f'doc_{name}')}]({self.site.address(t.lang)}docs/{name}.md): {descriptions[name]}"
                  for name, _ in self.docs]
        lines += ["", f"## {p('faq_title')}", ""]
        for q in self.faq:
            lines += [f"### {p(f'faq_{q}_q')}", "", p(f"faq_{q}_a"), ""]
        lines += ["## Optional", "",
                  f"- [Changelog]({self.url}changelog/): every release's changes (Atom feed: {self.url}releases.atom)",
                  *self.llms_links(),
                  f"- [Contributing]({self.repo_url}/blob/main/CONTRIBUTING.md)"]
        if not full_docs:
            lines += [f"- [Every page of the documentation in one file]({self.site.address(t.lang)}llms-full.txt)"]
            return "\n".join(lines) + "\n"
        return "\n".join(lines) + "\n\n" + "\n\n".join(full_docs) + "\n"

    def llms_languages(self, t):
        """The other languages' llms.txt, after "The website in ...: "."""
        return ", ".join(f"{self.site.address(code)}llms.txt" for code in self.markdown_langs() if code != "en-US")

    # ---- The changelog.

    def changelog_releases(self):
        """[(version, date, html)] of CHANGELOG.md, the newest first."""
        with open(os.path.join(self.root, "CHANGELOG.md"), encoding="utf-8") as f:
            text = f.read()
        heads = list(RELEASE.finditer(text))
        releases = []
        for i, m in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            # Its sections one level up: h3 under the release's h2.
            body = markdown_module().markdown(text[m.end():end].replace("\n### ", "\n#### ").strip(),
                                              extensions=["sane_lists"])
            releases.append((m.group(1), m.group(2), body))
        return releases

    def unreleased_body(self, t, lang):
        """What main has that no release has yet, as its notes will say it, and
        how to try it now: a development build."""
        if not self.unreleased_notes:
            return ""
        sections = []
        for section, entries in self.unreleased_notes:
            items = "".join(
                f'<li>{f"<strong>{html.escape(scope)}:</strong> " if scope else ""}{html.escape(subject)}'
                f'{f" (<a href=\"{self.repo_url}/pull/{pr}\">#{pr}</a>)" if pr else ""}</li>'
                for scope, subject, pr in entries)
            sections.append(f"      <h3>{html.escape(section)}</h3>\n      <ul>{items}</ul>")
        try_it = ""
        if "troubleshooting" in dict(self.docs):
            # main's page: the release's may not have the section yet.
            folder = "dev/" if self.release_serves("troubleshooting", lang) else ""
            anchor = self.section_anchor("troubleshooting", lang, "installing-another-build")
            try_it = f' <a href="../docs/{folder}troubleshooting/{anchor}">{t("changelog_dev_try")}</a>'
        return (f'      <h2 id="dev">{t("changelog_dev")}</h2>\n'
                f'      <p>{self.release_text(t, "changelog_dev_intro")}{try_it}</p>\n'
                + "\n".join(sections) + "\n")

    def changelog_body(self, t, lang):
        """The changelog page: what main has since the latest release, then each
        release, its date, its notes (in English) and its download."""
        note = "" if lang == "en-US" else f'      <p class="callout note">{t("changelog_english")}</p>\n'
        parts = [self.unreleased_body(t, lang)] if self.unreleased_notes else []
        releases = self.changelog_releases()
        if not releases:
            parts.append(self.changelog_empty(t))
        for i, (version, date, body) in enumerate(releases):
            notes = (f'{body.replace("<h4>", "<h3>").replace("</h4>", "</h3>")}\n'
                     f'      <p><a href="{self.repo_url}/releases/tag/v{version}">GitHub · v{version}</a></p>')
            when = f'<small><time datetime="{date}">{date}</time></small>'
            if i == 0:
                parts.append(f'      <div class="release-latest" data-version="{version}">'
                             f'<h2 id="v{version}">{version} {when}</h2>\n{notes}</div>')
                continue
            # The older ones folded, each open from a link to it (product.js).
            if i == 1:
                parts.append(f'      <h2 id="older">{t("changelog_older")}</h2>')
            parts.append(f'      <details class="release" id="v{version}" data-version="{version}"><summary>{version} {when}</summary>\n{notes}\n      </details>')
        # What changed since the version a console has (product.js): the
        # releases after it, the others hidden.
        since = "" if not releases else (
            f'      <div class="since" hidden data-many="{t("since_many")}" data-latest="{t("since_latest")}"'
            f' data-unknown="{t("since_unknown")}">\n'
            f'        <label for="since-version">{t("since_label")}</label>\n'
            f'        <input id="since-version" type="text" inputmode="decimal" autocomplete="off" autocorrect="off"'
            f' spellcheck="false" enterkeyhint="done" placeholder="1.0.0">\n'
            f'        <p class="since-result" aria-live="polite"></p>\n      </div>\n')
        return self.changelog_frame(
            f"""{note}{since}{chr(10).join(parts)}
        <p class="edit"><a href="{self.url}releases.atom">Atom</a> · <a href="{self.repo_url}/blob/main/CHANGELOG.md">CHANGELOG.md</a></p>""")

    def releases_atom(self):
        """An Atom feed of the releases: a reader, or an assistant, follows the app's new versions."""
        releases = self.changelog_releases()
        entries = "".join(
            f"""  <entry>
    <title>{self.name} {version}</title>
    <id>{self.repo_url}/releases/tag/v{version}</id>
    <link rel="alternate" type="text/html" href="{self.url}changelog/#v{version}"/>
    <updated>{date}T00:00:00Z</updated>
    <content type="html">{html.escape(body)}</content>
  </entry>
""" for version, date, body in releases)
        updated = releases[0][1] if releases else "2026-01-01"
        return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{self.name} releases</title>
  <subtitle>{self.atom_subtitle}</subtitle>
  <id>{self.url}releases.atom</id>
  <link rel="self" href="{self.url}releases.atom"/>
  <link rel="alternate" type="text/html" href="{self.url}changelog/"/>
  <updated>{updated}T00:00:00Z</updated>
  <author><name>JigSawFr</name><uri>{self.repo_url}</uri></author>
  <icon>{self.url}assets/icon.svg</icon>
{entries}</feed>
"""

    # ---- Writing.

    def served_docs(self, page_name, lang):
        """The version docs/<page>/ shows in `lang`: the latest release's where
        it has the page in that language (what a console runs), else main's."""
        return self.released_docs if self.release_serves(page_name, lang) else self.dev_docs

    def translations(self):
        """{path: the codes of the languages that have the page in their own
        words}, for the pages some show in English: the documentation not
        translated, and the changelog, whose notes are English."""
        written = {"changelog/": ["en-US"]}
        for name, _ in self.docs:
            codes = []
            for lang, *_ in self.languages:
                self.docset = self.served_docs(name, lang)
                if self.doc_source(name, lang)[1]:
                    codes.append(lang)
            written[f"docs/{name}/"] = codes
        self.docset = self.dev_docs
        return written

    def last_changes(self):
        """{path: when its source last changed, or {code: when}}, from git's
        history: the sitemap's lastmod."""
        when = {"": changed(self.root, "site", ".release-please-manifest.json"),
                # Main's commits since the release are listed there too.
                "changelog/": changed(self.root, *([] if self.unreleased_notes else ["CHANGELOG.md"]))}
        for name, _ in self.docs:
            dates = {}
            for lang, *_ in self.languages:
                self.docset = self.served_docs(name, lang)
                dates[lang] = changed(self.root, self.doc_source(name, lang)[0], rev=self.docset.tag or "HEAD")
            when[f"docs/{name}/"] = dates
        self.docset = self.dev_docs
        return when

    def sitemap(self, paths):
        """Every page in every language it is written in (Site.sitemap())."""
        return self.site.sitemap(paths, languages=self.translations(), lastmod=self.last_changes())

    def redirect_page(self, to, canonical, html_lang):
        """A page that sends its visitor on at once (GitHub Pages has no
        redirects of its own): no script, which the CSP refuses inline."""
        return (f'<!doctype html>\n<html lang="{html_lang}">\n<meta charset="utf-8">\n<meta name="referrer" content="no-referrer">\n'
                f'<meta name="robots" content="noindex">\n<meta http-equiv="refresh" content="0; url={to}">\n'
                f'<link rel="canonical" href="{canonical}">\n<title>{self.name}</title>\n<a href="{to}">{canonical}</a>\n')

    def write(self, out, rel, text):
        path = os.path.join(out, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if rel.endswith(".html"):
            text = self.site.links_out(text)
        elif rel.endswith((".md", ".txt")):
            text = self.site.untagged(text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def menu_versions(self, version):
        """The latest releases for the menu of Boréale's sites, the app's own
        from this tree once it has one (until then its line says "Coming soon")."""
        latest = latest_versions()
        if not self.changelog_releases():
            return latest
        # A Releases, not a plain dict: its `unknown` lets the menu deduce
        # "coming soon" from the releases.
        return Releases({**latest, self.key: version[1:]}, unknown=latest.unknown - {self.key})

    def main(self, argv=None):
        """tools/build_site.py <out-dir> [repo-root]"""
        argv = sys.argv[1:] if argv is None else argv
        if not argv:
            print(self.usage)
            return 2
        out = argv[0]
        self.root = argv[1] if len(argv) > 1 else "."
        self.load_catalogs()
        version = "v" + self.read_json(".release-please-manifest.json")["."]
        self.versions = self.menu_versions(version)
        # The documentation in two versions: main's, and the latest release's
        # out of its tag, with what main has since (git's history: none in a
        # tarball or a shallow clone, and the site has main's alone).
        self.dev_docs = self.docset = DocSet(self.root, list(self.docs))
        self.latest_tag_name = self.latest_tag()
        with tempfile.TemporaryDirectory(prefix=f"{self.key}-release-") as release_dir:
            if self.latest_tag_name:
                self.released_docs = self.release_docs(self.latest_tag_name, release_dir)
                self.unreleased_notes = self.unreleased(self.latest_tag_name)
            if self.released_docs:
                self.compare_release()
            pages, assets = self.build_pages(out, version)
            self.copy_files(out, assets)
        print(f"site: {pages} pages in {len(self.languages)} languages, {len(assets)} images and videos, in {out}")
        return 0

    def build_pages(self, out, version):
        """Every page and text file; how many pages, and the repository's files they use."""
        os.makedirs(out, exist_ok=True)
        assets = set()
        pages = 0
        md_langs = self.markdown_langs()
        written = self.translations()
        for lang, folder, _, html_lang in self.languages:
            t = Texts(self, lang, version)
            base = f"{folder}/" if folder else ""
            to_root = "../" if folder else ""
            assets.update(self.language_assets(lang))
            body, hero = self.home_page(t, lang, to_root, assets)
            self.write(out, f"{base}index.html",
                       self.page(t, lang, to_root, "", "", body, body_class=self.home_body_class, home=True, hero=hero,
                                 full_title=self.home_title(t), structured=self.home_data(t, lang, version)))
            descriptions, texts, index = {}, [], []
            for name, _ in self.docs:
                doc_root = to_root + "../../"
                # The site's page (served_docs()).
                source = self.served_docs(name, lang)
                self.docset = DocSet(source.root, list(self.docs), source.tag, "docs/")
                title, translated, description, content, body = self.doc_body(t, lang, doc_root, name, assets)
                if not self.markdown_follows_release:
                    self.docset = self.dev_docs
                text = self.markdown_doc(name, lang, assets) if lang in md_langs else None
                self.docset = self.dev_docs
                index += search_entries(name, t(f"doc_{name}", escape=False), content)
                descriptions[name] = description
                md_lang = self.markdown_lang(name, lang)
                # A page not translated yet is named in the reader's language (its sidebar's name).
                shown = title if translated else t(f"doc_{name}", escape=False)
                self.write(out, f"{base}docs/{name}/index.html",
                           self.page(t, lang, doc_root, f"docs/{name}/", shown, body, description=html.escape(description),
                                     hero=self.inner_hero(shown),
                                     structured=self.doc_data(t, lang, name, shown, description, translated),
                                     markdown_url=f"{self.site.address(md_lang)}docs/{name}.md",
                                     languages=written[f"docs/{name}/"]))
                # The Markdown of each page, in the languages it is written in.
                if text is not None:
                    self.write(out, f"{base}docs/{name}.md", text)
                    texts.append(text)
                pages += 1
            # docs/ itself (an address typed or cut short by hand): the guide's
            # first page, not the page not found.
            first = self.docs[0][0]
            self.write(out, f"{base}docs/index.html",
                       self.redirect_page(f"{first}/", f"{self.url}{base}docs/{first}/", html_lang))
            index += self.other_entries(t)
            self.write(out, f"{base}docs/search.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))
            self.write(out, f"{base}changelog/index.html",
                       self.page(t, lang, to_root + "../", "changelog/", t("footer_changelog", escape=False),
                                 self.changelog_body(t, lang),
                                 description=t("changelog_description").replace("{{name}}", self.name),
                                 hero=self.inner_hero(t("footer_changelog", escape=False)),
                                 languages=written["changelog/"]))
            pages += 1
            # Each version at its own address, the one docs/ does not show beside
            # it: main's (docs/dev/) and the latest release's (docs/<tag>/, its
            # pages in its own languages, English otherwise, said so). Not
            # indexed: docs/ is the site's.
            release = self.released_docs
            if release:
                for docset, label in ((DocSet(self.dev_docs.root, list(self.docs), None, "docs/dev/"),
                                       t("doc_dev", escape=False)),
                                      (release, release.tag)):
                    self.docset = docset
                    for name, _ in docset.pages:
                        title, translated, description, _, body = self.doc_body(t, lang, to_root + "../../../", name, assets)
                        shown = title if translated else t(f"doc_{name}", escape=False)
                        self.write(out, f"{base}{docset.prefix}{name}/index.html",
                                   self.page(t, lang, to_root + "../../../", f"{docset.prefix}{name}/", f"{shown} · {label}",
                                             body, hero=self.inner_hero(shown), description=html.escape(description),
                                             indexed=False))
                        pages += 1
                self.docset = self.dev_docs
            if lang in md_langs:
                self.write(out, f"{base}llms.txt", self.llms_txt(t, version, descriptions))
                self.write(out, f"{base}llms-full.txt", self.llms_txt(t, version, descriptions, texts))
            pages += 1
        self.write(out, "sitemap.xml", self.sitemap([""] + [f"docs/{name}/" for name, _ in self.docs] + ["changelog/"]))
        self.write(out, "releases.atom", self.releases_atom())
        # robots.txt counts only at a domain's root: on a custom domain (not
        # <owner>.github.io/<repo>/, nor a preview's folder). Every crawler,
        # search engines' and AI assistants' alike, is welcome.
        if urlsplit(self.url).path == "/":
            self.write(out, "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {self.url}sitemap.xml\n")
        # GitHub Pages serves the root's 404.html, the English one, at any path:
        # its links start from the site's root (SITE_BASE, the site's address'
        # path by default), and lang.js sends the visitor to the 404.html of the
        # address' language (/fr/…), else of the one chosen, else of the
        # browser's.
        base_url = os.environ.get("SITE_BASE") or urlsplit(self.url).path
        for lang, folder, _, _ in self.languages:
            t = Texts(self, lang, version)
            base = f"{folder}/" if folder else ""
            self.write(out, f"{base}404.html", self.page(t, lang, base_url, "", t("not_found_title"), "",
                       hero=f"""    <section class="hero hero-inner lost">
      <h1>{t("not_found_title")}</h1><p class="lede">{t("not_found_text")}</p>
      <p class="actions"><a class="button primary" href="{base_url}{base}">{t("home")}</a></p>
    </section>
""", body_class="not-found-page", indexed=False, lost=base_url if not folder else ""))
        return pages, assets

    def copy_files(self, out, assets):
        """The site's own files, boreale-site's, the app's icons, then what the
        pages use from the repository and the screenshots."""
        repo = lambda *parts: os.path.join(self.root, *parts)
        target = os.path.join(out, "assets")
        # Afresh: boreale-site's assets would be found twice in a site built before.
        shutil.rmtree(target, ignore_errors=True)
        shutil.copytree(repo("site", "assets"), target)
        # boreale-site's: the fonts, the marks, Umami's tracker, lang.js,
        # boreale.css, boreale.js, and these sites' product.js.
        copy_assets(Path(out))
        if os.path.exists(os.path.join(target, SCRIPT.name)):
            raise SystemExit(f"site: site/assets/{SCRIPT.name} is boreale-site's")
        shutil.copy(SCRIPT, target)
        shutil.copy(repo("branding", "icon.svg"), os.path.join(target, "icon.svg"))
        # The tab's: the mark, which still reads at 16 px (Boréale's brand kit).
        shutil.copy(repo("branding", "mark.svg"), os.path.join(target, "favicon.svg"))
        # An iPhone's home screen takes a PNG, not the SVG (Boréale's brand kit).
        touch = repo("images", "apple-touch-icon.png")
        shutil.copy(touch, os.path.join(target, "apple-touch-icon.png"))
        # Added to a phone's home screen: the app's name, not the page's whole
        # title (Android reads the manifest, iOS apple-mobile-web-app-title).
        # The site opens in the browser, at its root (the visitor's language
        # from there).
        self.write(out, "assets/site.webmanifest", json.dumps({
            "name": self.name, "short_name": self.name, "start_url": "../", "scope": "../", "display": "browser",
            "background_color": "#0b1424", "theme_color": "#0b1424",
            "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"},
                      {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                      {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                      {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
            # A long press on the icon (Android): the simulator, in the phone's
            # language (one manifest for every language: a page of the
            # documentation would be the English one).
            "shortcuts": [{"name": "Simulator", "url": "../simulator/",
                           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}]}]}, indent=1) + "\n")
        for name in ("icon-192.png", "icon-512.png"):
            shutil.copy(repo("images", name), os.path.join(target, name))
        # At a domain's root (as robots.txt), what browsers, bookmarks, iOS and
        # link previews ask for there without reading the page.
        if urlsplit(self.url).path == "/":
            shutil.copy(touch, os.path.join(out, "apple-touch-icon.png"))
            shutil.copy(repo("images", "favicon.ico"), os.path.join(out, "favicon.ico"))
        for path in sorted(assets):
            os.makedirs(os.path.dirname(os.path.join(target, path)), exist_ok=True)
            if path in self.release_files:
                source = self.release_files[path]
            elif path.startswith("images/screenshots/") and path.count("/") == 3:
                source = os.path.join(self.screenshot_dir, *path.split("/")[2:])
            else:
                source = repo(path)
            shutil.copy(source, os.path.join(target, path))
        open(os.path.join(out, ".nojekyll"), "w").close()
