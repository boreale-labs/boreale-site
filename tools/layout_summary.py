#!/usr/bin/env python3
"""The layout check's job summary, as Markdown on stdout, from the reports of
tools/site_layout.py --report (one, or one per --shard).

Read on a phone first: the verdict and what failed come first, as short lists
grouped by page, never a wide table; the numbers of the run come last.

    tools/layout_summary.py <report.json>... [--shards <n>]

--shards: how many reports there should be; a missing one (its job stopped
before the end) makes the verdict a failure. Standard library only.
"""
import argparse
import json
import re
import sys

# "small phone (320px, dark) /fr/docs/: 400px wide: …" and "axe /fr/ (dark): …"
PROBLEM = re.compile(r"^(?:(?P<screen>[^/]*\([^)]*\)) (?P<page>/\S*?)|axe (?P<axe>/\S*?)(?P<dark> \(dark\))?): (?P<what>.*)$", re.DOTALL)
SHOWN_PAGES = 8
SHOWN_LINES = 4


def code(text):
    return "`" + text.replace("`", "'") + "`"


def grouped(problems):
    """{page: [(what, [where, …])]}: the same fault on five screens is one line."""
    pages = {}
    for problem in problems:
        match = PROBLEM.match(problem)
        if not match:
            page, where, what = "", "", problem
        elif match["axe"]:
            page, where, what = match["axe"], "axe, dark" if match["dark"] else "axe", match["what"]
        else:
            page, where, what = match["page"], match["screen"], match["what"]
        faults = pages.setdefault(page, {})
        faults.setdefault(" ".join(what.split()), []).append(where)
    return {page: list(faults.items()) for page, faults in sorted(pages.items())}


def page_block(page, faults):
    lines = [f"**{code(page) if page else 'The whole site'}**"]
    for what, where in faults[:SHOWN_LINES]:
        where = [w for w in where if w]
        seen = where[0] + (f" and {len(where) - 1} more" if len(where) > 1 else "") if where else ""
        # The fault in a code span: a page's own words are not Markdown.
        lines.append(f"- {code(what)}" + (f" · {seen}" if seen else ""))
    if len(faults) > SHOWN_LINES:
        lines.append(f"- and {len(faults) - SHOWN_LINES} more")
    return "\n".join(lines)


def minutes(seconds):
    return f"{seconds // 60} min {seconds % 60:02d} s" if seconds >= 60 else f"{seconds} s"


def summary(reports, shards):
    problems = [p for r in reports for p in r["problems"]]
    missing = max(0, shards - len(reports))
    pages = sum(r["pages"] for r in reports)
    by_page = grouped(problems)
    if missing:
        head = f"## ❌ Layout: {missing} of {shards} parts did not finish"
    elif problems:
        head = (f"## ❌ Layout: {len(problems)} problem{'s' if len(problems) > 1 else ''} "
                f"on {len(by_page)} page{'s' if len(by_page) > 1 else ''}")
    else:
        head = f"## ✅ Layout: {pages} pages, no problem"
    out = [head, ""]
    if missing:
        out += ["See the log of the part that stopped." + (f" The others found {len(problems)} problem(s)." if problems else ""), ""]
    blocks = [page_block(page, faults) for page, faults in by_page.items()]
    for block in blocks[:SHOWN_PAGES]:
        out += [block, ""]
    if len(blocks) > SHOWN_PAGES:
        rest = "\n\n".join(blocks[SHOWN_PAGES:SHOWN_PAGES + 40])
        out += [f"<details><summary>{len(blocks) - SHOWN_PAGES} more pages</summary>", "", rest, "", "</details>", ""]
    if reports:
        first = reports[0]
        facts = [f"{pages} pages", f"{first['screens']} screens", ", ".join(first["browsers"])]
        axe = sum(r["axe"] for r in reports)
        if axe:
            facts.append(f"{axe} with axe")
        slowest = minutes(max(r["seconds"] for r in reports))
        facts.append(f"{shards} parts, the slowest {slowest}" if shards > 1 else slowest)
        out += [f"<sub>{' · '.join(facts)}</sub>", ""]
    return "\n".join(out)


def main(argv=None):
    args = argparse.ArgumentParser(description="The layout check's job summary.")
    args.add_argument("reports", nargs="*")
    args.add_argument("--shards", type=int, default=1)
    options = args.parse_args(argv)
    reports = []
    for path in options.reports:
        try:
            with open(path, encoding="utf-8") as text:
                report = json.load(text)
        except (OSError, ValueError):
            continue
        # A newer format is left alone, as if it were not there.
        if report.get("schema") == 1:
            reports.append(report)
    sys.stdout.write(summary(reports, options.shards))


if __name__ == "__main__":
    main()
