#!/usr/bin/env python3
"""Writes simulator/sites.json, the menu of Boréale's sites as simulator/sites.js
reads it: the groups of sites.json and their words in the 15 languages, with the few the
three pages have in common (sim_*, the legal notice).

    python3 tools/simulator_sites.py [--check]

--check writes nothing and fails when the file is not what it would write
(tests/test_simulator.py runs it)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import boreale_site as boreale  # noqa: E402

OUT = ROOT / "simulator" / "sites.json"
SCHEMA = 1


def render() -> str:
    groups = [{"title": title, "sites": [{k: s[k] for k in ("key", "name", "url", "utm", "status") if s[k]} for s in sites]}
              for title, sites in boreale.read_sites()]
    texts = {}
    for code in boreale.CODES:
        catalog = json.loads((ROOT / "i18n" / f"{code}.json").read_text(encoding="utf-8"))
        texts[code] = {k: v for k, v in catalog.items() if k.startswith(("sites_", "sim_")) or k == "chrome_legal"}
    lines = ",\n".join(f"    {json.dumps(code)}: {json.dumps(words, ensure_ascii=False)}" for code, words in texts.items())
    return (f'{{\n  "schema": {SCHEMA},\n  "groups": {json.dumps(groups, ensure_ascii=False)},\n'
            f'  "texts": {{\n{lines}\n  }}\n}}\n')


def main() -> int:
    text = render()
    if "--check" in sys.argv[1:]:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("simulator/sites.json: " + ("up to date" if same else "out of date, run tools/simulator_sites.py"))
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
