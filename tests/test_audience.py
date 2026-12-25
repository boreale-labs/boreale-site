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
const heard = {};   // the page's listeners: fire("change", element) plays one
const hear = (name, act) => { (heard[name] ??= []).push(act); };
const document = { title, referrer, readyState: "complete", addEventListener: hear, querySelector: () => null, querySelectorAll: () => [],
  visibilityState: "visible", documentElement: { dataset: {}, scrollHeight: 4000, hasAttribute: () => false },
  currentScript: { getAttribute: (name) => attributes[name] ?? null } };
const page = { document, location: place, history: { pushState: move, replaceState: move },
  screen: { width: 1280, height: 800 }, navigator: { language: "en", userAgent: "Mozilla/5.0 Firefox/140.0" }, localStorage: { getItem: () => null },
  innerHeight: 800, scrollY: 0, addEventListener: hear, URL, URLSearchParams, TextEncoder, crypto, setTimeout, clearTimeout, console,
  fetch: async (to, { body }) => { sent.push({ to, ...JSON.parse(body) }); return { ok: true, json: async () => ({ cache: "c" }) }; } };
// An element, made of what the script asks of one: its tag, its attributes, what it is in.
page.make = (tag, attributes, within) => {
  const data = Object.fromEntries(Object.entries(attributes).filter(([k]) => k.startsWith("data-"))
    .map(([k, v]) => [k.slice(5).replace(/-(.)/g, (_, c) => c.toUpperCase()), v]));
  const one = { ...attributes, tag, dataset: data, parentElement: within ?? null, classList: { contains: (c) => (attributes.class ?? "").split(" ").includes(c) },
    getAttribute: (k) => attributes[k] ?? null, hasAttribute: (k) => k in attributes,
    // One selector or several: a tag, attributes, :not(...).
    matches: (selector) => {
      const has = (s) => { const t = /^[a-z]+/.exec(s); return (!t || t[0] === tag)
        && [...s.matchAll(/\[([\w-]+)(?:="([^"]*)")?\]/g)].every(([, k, v]) => k in attributes && (v === undefined || attributes[k] === v)); };
      const [yes, no] = selector.split(":not(");
      return yes.split(", ").some(has) && !(no && no.slice(0, -1).split(", ").some(has));
    },
    closest: (selector) => { for (let at = one; at; at = at.parentElement) if (at.matches(selector)) return at; return null; } };
  return one;
};
page.heard = (name) => heard[name] ?? [];
page.fire = (name, target) => { for (const act of heard[name] ?? []) act({ target }); };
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
    def sent(self, url, steps=(), referrer="", title="Explorer", before="", site="atlas", **data):
        tag = boreale.Site(site).audience("", **data)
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

    def gestures(self, steps, url=f"{HOST}/?q=secret"):
        """What the named events said: (name, what)."""
        return [(one["name"], one.get("data", {}).get("what")) for one in self.sent(url, steps) if one.get("name")]

    def test_a_gesture_says_one_word(self):
        steps = ['umami.track("copy", { text: "secret", what: "install" })', 'umami.identify("secret", { name: "secret" })',
                 'umami.track({ url: "/x?q=secret", title: "secret", website: "w" })', 'borealeCount("Not a name", "x"); borealeCount("copy", "secret@example.org")']
        sent = self.sent(f"{HOST}/?q=secret", steps)
        self.assertEqual([(one.get("name"), one["url"], one.get("data")) for one in sent],
                         [(None, "/", None), ("copy", "/", {"what": "install"}), (None, "/x", None), ("copy", "/", None)])
        self.assertNotIn("secret", json.dumps(sent))

    def test_a_search_counts_once_done_with(self):
        steps = ['window.f = make("input", { type: "search", "data-audience": "search" }); for (const v of ["ze", "zel", " Zelda  II"]) { f.value = v; fire("input", f); }',
                 'fire("change", f); fire("click", make("p", {}))',
                 'f.dataset.audienceFound = "0"; f.value = "xyzzy"; fire("input", f); fire("submit", make("form", {}))',
                 # A field that does not ask for it, or in a private part of the page: never read.
                 'for (const g of [make("input", { type: "search" }), make("input", { "data-audience": "search" }, make("div", { "data-audience": "private" }))]) '
                 '{ g.value = "secret"; fire("input", g); fire("change", g); }']
        self.assertEqual(self.gestures(steps), [("search", "zelda ii"), ("search-none", "xyzzy")])

    def test_a_search_that_looks_private_is_not_sent(self):
        private = ["me@example.org", "https://example.org/x", "www.example.org", "nas.local", "bridge.example.org:8465", "192.168.1.10", "fd00::12:1",
                   "06 12 34 56 78", "+33612345678", "eyJhbGciOiJIUzI1NiJ9abcdef", "k3j9x2m4q8w1", "ab12-cd34", "/home/me/games", "x" * 81, "a"]
        public = ["mario kart 8", "pokémon écarlate", "fire emblem: three houses", "0100f2c0115b6000", "ゼルダの伝説", "f-zero 99", "1080 snowboarding",
                  "s.t.a.l.k.e.r. 2", "nx-hbloader", "baldur's gate 3"]
        for part in (private, public):
            steps = [f"for (const one of {json.dumps(part, ensure_ascii=False)}) borealeCount('search', one)"]
            self.assertEqual(self.gestures(steps), [] if part is private else [("search", one) for one in public])

    def test_a_choice_and_a_marked_button(self):
        steps = ['const box = make("form", { "data-audience": "filter" }); const pick = make("select", { name: "platform", value: "switch" }, box); fire("change", pick);'
                 'const tick = make("input", { type: "checkbox", name: "free", checked: true }, box); fire("change", tick);'
                 'fire("change", make("input", { type: "text", name: "server", value: "secret" }, box)); fire("change", make("select", { name: "list", value: "secret" }));'
                 'fire("click", make("span", {}, make("button", { "data-audience": "compare:add" })))']
        self.assertEqual(self.gestures(steps), [("filter", "platform=switch"), ("filter", "free=on"), ("compare", "add")])

    def test_a_link_out_names_a_site_known(self):
        def click(href, within="null"):
            return f'fire("click", make("a", {{ href: {json.dumps(href)} }}, {within}));'
        steps = [click("https://github.com/boreale-labs/PlayGuard/releases/download/v1.4.0/playguard.nro?token=secret") + click("https://github.com/boreale-labs/PlayGuard/issues/12")
                 + click("https://store.steampowered.com/app/12/Secret/") + click("https://secret.example.org/admin/") + click("http://192.168.1.10/secret")
                 + click("https://bivouac.boreale.dev/") + click("/fr/secret/") + click("https://github.com/x/y", 'make("p", { "data-audience": "private" })')]
        self.assertEqual(self.gestures(steps), [("download", "github.com/boreale-labs/PlayGuard/playguard.nro"), ("outbound", "github.com/boreale-labs/PlayGuard/issues"),
                                                ("outbound", "store.steampowered.com"), ("outbound", "other"), ("outbound", "other")])

    def test_leaving_the_page(self):
        steps = ['scrollY = 1300; fire("scroll", {}); scrollY = 0; fire("pagehide", {}); fire("pagehide", {})']
        self.assertEqual(self.gestures(steps), [("read-50", None)])

    def test_an_error_is_its_line(self):
        steps = [f'for (const act of heard("error")) for (const f of ["{HOST}/assets/site.js?q=secret", "chrome-extension://secret/x.js"]) act({{ filename: f, lineno: 12, message: "secret" }})']
        self.assertEqual(self.gestures(steps), [("error", "site.js:12")])

    def test_a_loop_does_not_spend_the_month(self):
        self.assertEqual(len(self.gestures(['for (let i = 0; i < 500; i++) borealeCount("copy")'])), 60)

    def test_a_visit_is_one_sites(self):
        for site in ("atlas", "pulka"):
            host = f"{site}.boreale.dev"
            page, gesture = self.sent(f"https://{host}/", ['borealeCount("copy")'], site=site)
            self.assertEqual(page["userAgent"], f"Mozilla/5.0 Firefox/140.0 {host}")
            self.assertEqual(gesture["userAgent"], page["userAgent"])

    def test_a_visitor_who_refuses_is_not_counted(self):
        self.assertEqual(self.sent(f"{HOST}/", ['borealeCount("copy")'], before='localStorage.getItem = (key) => key === "umami.disabled" ? "1" : null;'), [])

    def test_the_sites_own_filter_comes_after(self):
        own = 'window.own = (type, sent) => window.hold ? null : { ...sent, url: `${sent.url}#stats` };'
        sent = self.sent(f"{HOST}/?q=secret#secret", ["window.hold = false; umami.track()"], before=own + "window.hold = true;", before_send="own")
        self.assertEqual([one["url"] for one in sent], ["/#stats"])   # held back once, not taken for a repeat
        self.assertEqual(self.sent(f"{HOST}/", before_send="missing"), [])


if __name__ == "__main__":
    unittest.main()
