<div align="center">

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/banner-light.webp">
  <img src=".github/readme/banner-dark.webp" alt="boreale-site: one landscape for all of Boréale's sites" width="100%">
</picture>

### boreale-site — What Boréale's websites share

Change a colour, a rule or a menu once: every Boréale site gets it.

[**Compose&nbsp;a&nbsp;page**](docs/design.md) ·
[**Reference**](docs/reference.md) ·
[**boreale.dev**](https://boreale.dev/?utm_source=github&utm_medium=readme)

</div>

## One place, many houses

<picture>
  <source media="(prefers-color-scheme: light)" srcset=".github/readme/sites-light.webp">
  <img src=".github/readme/sites-dark.webp" alt="Six home pages in the same landscape: PlayGuard, Home Assistant, Aurore, Atlas, Lantern and Lantern Bridge" width="100%">
</picture>

[PlayGuard](https://guard.boreale.dev/?utm_source=github&utm_medium=readme), [Pulka](https://shelf.boreale.dev/?utm_source=github&utm_medium=readme), [Home Assistant](https://ha.boreale.dev/?utm_source=github&utm_medium=readme), [Aurore](https://aurore.boreale.dev/?utm_source=github&utm_medium=readme), [Atlas](https://atlas.boreale.dev/?utm_source=github&utm_medium=readme), [Lantern](https://lantern.boreale.dev/?utm_source=github&utm_medium=readme), its SDK and its bridge each have their own scene on the same lake. The page follows the visitor's theme: night or dawn.

## What a site gets

- **The landscape.** Sky, mountains and lake, drawn flat, that move a little and can be stopped, and dress up on feast days.
- **Fifteen languages.** The menu, the detection on a first visit, and a build that stops when a text is missing.
- **Quiet pages.** No cookie, no referrer sent, a Content-Security-Policy, fonts served by the site itself.
- **Checks before going online.** Links and anchors, phones to desktop, and accessibility against WCAG 2.2 AA with axe.
- **Its pictures.** Screenshots taken from the simulators, the image of a shared link, and the README's banner.
- **One workflow** that builds, checks and publishes it.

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

It is written for Boréale's own sites, with their names and marks in it: take ideas and code under its [licence](LICENSE), and draw your own place.

## Contributing

`python3 -m unittest discover -s tests` before a pull request. How a change reaches the sites, and how a site is added: [Changing it](docs/reference.md#changing-it) · [Changelog](CHANGELOG.md)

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
