<div align="center">

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/banner-light.webp">
  <img src=".github/readme/banner-dark.webp" alt="boreale-site: the shared frame of Boréale's websites" width="760">
</picture>

</div>

# boreale-site

The Python package, CSS, scripts and CI workflow that [boreale.dev](https://boreale.dev/?utm_source=github&utm_medium=readme) and the projects' sites share. Each site includes it as a git submodule and keeps its own pages, texts, `site.css` and `site.js`. Static HTML, no framework.

It is written for Boréale's sites, with their names and marks in it; the code can be reused under its [licence](LICENSE).

[Reference](docs/reference.md) · [Page design](docs/design.md) · [Changelog](CHANGELOG.md)

## What it provides

- **Page frame**: header menu, footer, language picker, light and dark themes, styles, fonts.
- **App sites**: the builder PlayGuard's and Pulka's sites share: documentation in two versions, changelog, search, `llms.txt`.
- **Scenes**: the inline SVG landscape of each home page, with its seasonal variants.
- **i18n**: 15 catalogs; the build fails on a missing key.
- **Privacy**: no cookie, `no-referrer`, a Content-Security-Policy, nothing loaded from a third party but the Umami audience beacon.
- **Checks**: links and anchors, layout from phone to desktop, WCAG 2.2 AA with axe-core.
- **Image tools**: simulator screenshots, share images, README banners.
- **A reusable workflow** that builds, checks and publishes to GitHub Pages.

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/sites-light.webp">
  <img src=".github/readme/sites-dark.webp" alt="Six home pages built with it: PlayGuard, Home Assistant, Aurore, Atlas, Lantern and Lantern Bridge" width="100%">
</picture>

## Use it in a site

Each site has it as a git submodule, `library/boreale-site`, and keeps its own pages, texts, `site.css` and `site.js`:

```sh
git submodule add https://github.com/boreale-labs/boreale-site library/boreale-site
```

```python
sys.path.insert(0, str(ROOT / "library" / "boreale-site"))
import boreale_site as boreale

site = boreale.Site("atlas", os.environ.get("SITE_URL"))  # its entry in sites.json
catalogs = boreale.catalogs(ROOT / "site" / "i18n")       # its texts and the common ones
```

The [reference](docs/reference.md#in-a-site) goes on from there. To see every piece in both themes, `python3 tools/sample_site.py sample` builds the sample pages in `sample/`.

## Test

```sh
python3 -m unittest discover -s tests
```

The build and the unit tests need Python 3 only. The layout checks and the image tools need Playwright for Python.

## Contributing

How a change reaches the sites, and how a site is added: [Changing it](docs/reference.md#changing-it) · [Changelog](CHANGELOG.md)

## How it's made

[![Human-led, AI-assisted](https://raw.githubusercontent.com/boreale-labs/boreale/main/branding/badge-ai.svg)](https://boreale.dev/how/?utm_source=github&utm_medium=readme)

boreale-site is built by [JigSawFr](https://github.com/JigSawFr), a full-stack
engineer who has shipped production software for years, with AI coding
assistants as part of the toolbox.

- **I decide**: architecture, scope, what ships and what doesn't.
- **AI helps write**: first drafts of code and tests, docs, and the translations.
- **I review everything**: every change is read, tested and signed before it
  reaches `main`.

Nothing on the sites calls an AI service. More on
[boreale.dev](https://boreale.dev/how/?utm_source=github&utm_medium=readme).

## License

**GPLv3**, see [`LICENSE`](LICENSE); the fonts and the language menu's flags have [their own](assets/fonts/). Part of [Boréale](https://boreale.dev/?utm_source=github&utm_medium=readme).
