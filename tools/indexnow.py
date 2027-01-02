#!/usr/bin/env python3
"""Tells Bing, and the engines that share IndexNow, which pages of a site just
published have changed: the addresses of its sitemap.xml whose lastmod is
recent. Google takes no part in it.

    python3 tools/indexnow.py https://guard.boreale.dev/ [--days 3] [--dry-run]

Run after a deployment (.github/workflows/indexnow.yml). The site serves the
key at its root (boreale_site.copy_assets()). The deployment is done when this
runs: whatever fails is a warning, never a failure.
"""
import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from boreale_site import INDEXNOW_KEY  # noqa: E402

ENDPOINT = "https://api.indexnow.org/indexnow"
LIMIT = 10000   # the protocol's, for one request
AGENT = {"User-Agent": "boreale-site/indexnow"}


def recent(sitemap: str, since: date) -> list:
    """The sitemap's addresses whose lastmod is `since` or later."""
    found = []
    for entry in re.findall(r"<url>(.*?)</url>", sitemap, re.S):
        loc = re.search(r"<loc>\s*(.*?)\s*</loc>", entry, re.S)
        when = re.search(r"<lastmod>\s*(\d{4}-\d\d-\d\d)", entry)
        if loc and when and date.fromisoformat(when.group(1)) >= since:
            found.append(loc.group(1).replace("&amp;", "&"))
    return found


def request(url: str, urls: list) -> dict:
    """The body of the submission for the site at `url`."""
    return {"host": urlsplit(url).netloc, "key": INDEXNOW_KEY,
            "keyLocation": f"{url}{INDEXNOW_KEY}.txt", "urlList": urls[:LIMIT]}


def fetch(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as answer:
        return answer.read().decode("utf-8")


def served(url: str, tries: int = 6, wait: int = 10) -> bool:
    """Whether the site serves the key (a deployment takes a moment to reach it)."""
    for attempt in range(tries):
        try:
            if fetch(f"{url}{INDEXNOW_KEY}.txt").strip() == INDEXNOW_KEY:
                return True
        except (urllib.error.URLError, OSError, UnicodeDecodeError):
            pass
        if attempt + 1 < tries:
            time.sleep(wait)
    return False


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("url", help="the site's address")
    parser.add_argument("--days", type=int, default=3, help="how old a change may be (default: 3)")
    parser.add_argument("--dry-run", action="store_true", help="say what would be sent, send nothing")
    args = parser.parse_args(argv)
    url = args.url.rstrip("/") + "/"
    try:
        sitemap = fetch(f"{url}sitemap.xml")
    except (urllib.error.URLError, OSError, UnicodeDecodeError) as error:
        print(f"::warning::IndexNow: no sitemap at {url} ({error})")
        return 0
    since = datetime.now(timezone.utc).date() - timedelta(days=args.days)
    urls = recent(sitemap, since)
    print(f"IndexNow: {len(urls)} page(s) of {url} changed since {since}.")
    if not urls:
        return 0
    if args.dry_run:
        print("\n".join(urls[:20]))
        return 0
    if not served(url):
        print(f"::warning::IndexNow: {url} does not serve the key file, nothing sent.")
        return 0
    body = json.dumps(request(url, urls)).encode()
    headers = {**AGENT, "Content-Type": "application/json; charset=utf-8"}
    try:
        with urllib.request.urlopen(urllib.request.Request(ENDPOINT, body, headers), timeout=30) as answer:
            print(f"IndexNow: sent, HTTP {answer.status}.")
    except urllib.error.HTTPError as error:
        print(f"::warning::IndexNow: refused, HTTP {error.code}.")
    except (urllib.error.URLError, OSError) as error:
        print(f"::warning::IndexNow: not sent ({error}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
