"""tools/check_live.py: what it reads of a page, the certificate's days, the pages it follows. The network is not asked."""

import importlib.util
import ssl
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("check_live", Path(__file__).resolve().parent.parent / "tools" / "check_live.py")
live = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(live)

GATEWAY = live.policy_problem.__globals__["UMAMI_GATEWAY"]
GOOD = f"""<meta http-equiv="Content-Security-Policy" content="default-src 'self'; connect-src 'self' {GATEWAY}">
<meta name="referrer" content="no-referrer"><a href="https://example.net/x#top">x</a><a href="/fr/">fr</a>"""


def parsed(html: str):
    page = live.Page()
    page.feed(html)
    return page


class PageTest(unittest.TestCase):
    def test_a_good_page_has_no_problem(self):
        self.assertEqual(live.page_problems(parsed(GOOD)), [])

    def test_no_policy_and_no_referrer_are_both_said(self):
        self.assertEqual(len(live.page_problems(parsed("<p>hi</p>"))), 2)

    def test_a_policy_with_another_connect_src(self):
        html = GOOD.replace(GATEWAY, "https://tracker.example")
        self.assertIn("connect-src", live.page_problems(parsed(html))[0])

    def test_a_host_the_site_declares_is_allowed(self):
        html = GOOD.replace(GATEWAY, f"{GATEWAY} https://api.example.org")
        self.assertIn("connect-src", live.page_problems(parsed(html))[0])
        self.assertEqual(live.page_problems(parsed(html), ("https://api.example.org",)), [])

    def test_a_redirect_is_left_alone(self):
        self.assertEqual(live.page_problems(parsed('<meta http-equiv="refresh" content="0; url=/en/">')), [])

    def test_links_lose_their_fragment(self):
        self.assertEqual(parsed(GOOD).links, ["https://example.net/x", "/fr/"])


class CertificateTest(unittest.TestCase):
    def test_days_left(self):
        end = "Mar  1 12:00:00 2027 GMT"
        now = ssl.cert_time_to_seconds(end) - 10 * 86400
        self.assertAlmostEqual(live.days_left(end, now), 10)
        self.assertLess(live.days_left(end, now + 11 * 86400), 0)


class FollowTest(unittest.TestCase):
    def test_same_site_pages_only(self):
        base = "https://guard.boreale.dev/"
        links = ["/fr/", "faq.html", "https://guard.boreale.dev/a.png", "https://other.boreale.dev/", "http://guard.boreale.dev/x/",
                 "/simulator/", "/fr/", "/fr/simulator/?lang=fr"]
        self.assertEqual(live.same_site_pages(base, links), ["https://guard.boreale.dev/fr/", "https://guard.boreale.dev/faq.html"])


class CanonicalTest(unittest.TestCase):
    REPOS = live.moved_repos({"groups": [{"sites": [{"repo": "boreale-labs/Aurore"}, {"url": "x"}]}]})

    def test_a_former_owner_is_replaced_by_the_current_one(self):
        self.assertEqual(live.canonical("https://github.com/JigSawFr/Aurore/issues/16", self.REPOS),
                         "https://github.com/boreale-labs/Aurore/issues/16")
        self.assertEqual(live.canonical("https://github.com/jigsawfr/aurore/commit/abc", self.REPOS),
                         "https://github.com/boreale-labs/Aurore/commit/abc")

    def test_other_links_are_left_alone(self):
        for url in ("https://github.com/boreale-labs/Aurore/pull/1", "https://github.com/JigSawFr/workbench",
                    "https://example.net/JigSawFr/Aurore/x", "https://github.com/JigSawFr"):
            self.assertEqual(live.canonical(url, self.REPOS), url)


if __name__ == "__main__":
    unittest.main()
