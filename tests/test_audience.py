"""What the audience's tracker really sends: assets/umami.js run by Node in a
page made up here, its calls to Umami caught before they leave.

    python3 -m unittest discover -s tests
"""
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import boreale_site as boreale  # noqa: E402

HOST = "https://atlas.boreale.dev"

# A page as the tracker sees one. `steps` are run one by one once it has loaded.
PAGE = r"""
const vm = require("node:vm"), fs = require("node:fs");
const { script, attributes, url, referrer, title, before, steps } = JSON.parse(fs.readFileSync(0, "utf8"));
const sent = [], later = (ms) => new Promise((done) => setTimeout(done, ms));
const place = new URL(url);
const move = (_state, _title, to) => { if (to != null) place.href = new URL(to, place.href).href; };
const document = { title, referrer, readyState: "complete", addEventListener() {},
  currentScript: { getAttribute: (name) => attributes[name] ?? null } };
const page = { document, location: place, history: { pushState: move, replaceState: move },
  screen: { width: 1280, height: 800 }, navigator: { language: "en" }, localStorage: { getItem: () => null },
  addEventListener() {}, URL, URLSearchParams, TextEncoder, crypto, setTimeout, clearTimeout, console,
  fetch: async (to, { body }) => { sent.push({ to, ...JSON.parse(body) }); return { ok: true, json: async () => ({ cache: "c" }) }; } };
page.window = page.self = page.top = page;
vm.createContext(page);
(async () => {
  vm.runInContext(before, page);
  vm.runInContext(fs.readFileSync(script, "utf8"), page);
  await later(20);
  for (const step of steps) { vm.runInContext(step, page); await later(350); }   // the tracker waits 300 ms after a move
  console.log(JSON.stringify(sent));
  process.exit(0);
})();
"""


@unittest.skipIf(shutil.which("node") is None, "Node is not installed")
class Sent(unittest.TestCase):
    def sent(self, url, steps=(), referrer="", title="Explorer", before="", **data):
        tag = boreale.Site("atlas").audience("", **data)
        page = {"script": str(ROOT / "assets" / "umami.js"), "attributes": dict(re.findall(r'(data-[\w-]+)="([^"]*)"', tag)),
                "url": url, "referrer": referrer, "title": title, "before": before, "steps": list(steps)}
        run = subprocess.run(["node", "-e", PAGE], input=json.dumps(page), capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        sent = json.loads(run.stdout)
        for one in sent:
            self.assertEqual(one["to"], "https://gateway.umami.is/api/send")
            self.assertEqual(one["type"], "event")
        return [one["payload"] for one in sent]

    def test_a_search_stays_on_the_page(self):
        [one] = self.sent(f"{HOST}/fr/explore/?q=secret&utm_source=github&utm_medium=readme&utm_term=secret#all/home?q=secret")
        self.assertEqual(one["url"], "/fr/explore/?utm_source=github&utm_medium=readme")
        self.assertEqual((one["hostname"], one["title"]), ("atlas.boreale.dev", "Explorer"))
        self.assertNotIn("secret", json.dumps(one))

    def test_a_search_being_typed_counts_once(self):
        steps = ['history.replaceState(null, "", "?q=sec"); document.title = "sec"',
                 'history.replaceState(null, "", "?q=secret#secret")',
                 'history.pushState(null, "", "/news/?q=secret"); document.title = "secret"']
        sent = self.sent(f"{HOST}/", steps)
        self.assertEqual([(one["url"], one["referrer"]) for one in sent], [("/", ""), ("/news/", "/")])
        self.assertNotIn("sec", json.dumps(sent))

    def test_the_page_before(self):
        for referrer, told in (("", ""), (f"{HOST}/fr/?q=secret#secret", "/fr/"), ("https://example.org/mail/42?token=secret", "https://example.org/"),
                               ("http://192.168.1.10:8465/admin/?token=secret", ""), ("http://nas:8465/", ""), ("http://bridge.local/", ""),
                               ("http://[fd00::1]/", ""), ("android-app://org.example/", "")):
            with self.subTest(referrer):
                self.assertEqual(self.sent(f"{HOST}/", referrer=referrer)[0]["referrer"], told)

    def test_a_gesture_is_its_name(self):
        steps = ['umami.track("copy", { text: "secret" })', 'umami.identify("secret", { name: "secret" })',
                 'umami.track({ url: "/x?q=secret", title: "secret", website: "w" })']
        sent = self.sent(f"{HOST}/?q=secret", steps)
        self.assertEqual([(one.get("name"), one["url"]) for one in sent], [(None, "/"), ("copy", "/"), (None, "/x")])
        self.assertNotIn("secret", json.dumps(sent))

    def test_the_sites_own_filter_comes_after(self):
        own = 'window.own = (type, sent) => window.hold ? null : { ...sent, url: `${sent.url}#stats` };'
        sent = self.sent(f"{HOST}/?q=secret#secret", ["window.hold = false; umami.track()"], before=own + "window.hold = true;", before_send="own")
        self.assertEqual([one["url"] for one in sent], ["/#stats"])   # held back once, not taken for a repeat
        self.assertEqual(self.sent(f"{HOST}/", before_send="missing"), [])


if __name__ == "__main__":
    unittest.main()
