# Composing a site in the landscape

How to build a page of Boréale's sites with `landscape.css` and `boreale_site/landscape.py`, so that nine
sites look like one family and none looks like another. The calls and their arguments are in the
[reference](reference.md#the-landscape); every piece can be seen in both themes and fifteen languages:

    python3 tools/sample_site.py /tmp/sample      # landscape/ is a home page, parts/ is every piece

## What it must feel like

Someone opens the page on a phone, in the evening, and knows within five seconds what the project does for them
and what to press. The wide sky, the light and the lake make the impression; everything else is calm.

1. **One idea to a screen.** If a section needs "and" to be named, it is two sections, or one of them goes.
2. **The scene is the only spectacle**, and the only thing that moves. No second gradient, glow, animation or illustration competes with it.
3. **Clear before clever.** A visitor who reads only the titles, in order, has understood the project.
4. **Real things, shown.** A screenshot of the app beats a paragraph, and a drawing of an app is never passed off as one.
5. **Nothing unfinished.** An empty column, a link that leads nowhere, a title with one word on its last line: fix it or remove it.

## A home page, in order

| | What | With |
|---|---|---|
| 1 | **The opening**: what it does for you (a title of 3 to 9 words), one sentence of detail, one main action, at most one other, the project's status in a line | `.hero`, `.lede`, `.actions` with its `<small>` |
| 2 | **The place**, this site's own | `landscape.scene()` |
| 3 | **What to know at once**: three facts, those that settle whether it is for you (what it needs, what it costs, where data goes) | `landscape.facts()` |
| 4 | **The proof**: the app itself, in the visitor's theme and language | `landscape.shot()` |
| 5 | **Two to four benefits**, the strongest first, each with its picture; alternate the sides | `.section.split.middle`, then `.flip` |
| 6 | **The rest**, short: what it works with, what else it does | `landscape.rows()` or `.cards` |
| 7 | **How to start**, if it can be installed today | `landscape.steps()` |
| 8 | **The questions people do ask** (three to six) | `.questions` |
| 9 | **The close**: one sentence, the opening's main action again | `.ground`, last in `<main>` |

Drop what the project has nothing true to say for; never reorder 1, 2 and 9. Under nine phone screens in all: long
reference (tables, options, every call of an API) has a page of its own, under `Site.sky()` and `.hero-inner`.

**On a phone**, before cutting a text, choose what shows at once and what waits for a finger:

- what decides stays open: the opening, the three facts, the proof, the way to start of an app;
- a list whose names say enough alone is folded: `phone="fold"`;
- things of equal rank, with a picture or a link in their name, are one row to swipe through: `phone="swipe"`. Three such rows to a page at most;
  never around code that scrolls sideways itself;
- a picture is cut on what the text says, not made smaller; what the page already said higher up goes.

**The header**: three to five links, to sections of the page or pages of the site, in the page's order; one call to
action, the opening's main action in one or two words. Nothing that leaves the site but GitHub.

**The footer**: two or three columns of two to five links. Boréale's other sites, the support, the legal notice and
the removal (DMCA) requests are already in it: do not repeat them (a site with its own removal page passes `takedown=`).

## What makes each site its own

The sky, the type, the header, the footer and the pieces are the same everywhere. A site is recognised by three things:

- **its place**, drawn from its mark or its subject, one clear silhouette that reads at arm's length on a phone;
- **the order and choice of its sections**: a library opens on code, an app on its screen, a dataset on something to explore;
- **one piece nobody else has**, its proof (a simulator, an explorer, a live example), built in the same tokens.

Not by another accent colour, another font, or another shape of button.

### Drawing a place

- Stand it on `landscape.HORIZON`, between `landscape.SAFE`'s edges for a phone, between y=250 and the shore. It is
  small under the sky: its size is what makes the sky large.
- **Silhouettes and light.** Large flat shapes in `s-build`, a second plane in `s-build-2`, then one source of light:
  a few `s-window`, with one `landscape.glow()` drawn before them. The lake mirrors it by itself.
- No outline around shapes, bevel, shine, drop shadow, perspective box, face, or icon enlarged to a building. No detail
  under 3 units: it is noise on a phone.
- Two to four groups of `landscape.pine()` at most, of uneven heights, never evenly spaced nor in front of the subject.
- Words in the drawing only if it cannot be understood without them; then in `words=`, translated, five at most.
- `label` says what is seen, in one sentence, in each language.

### What moves

The picture is alive, like a landscape one looks at: slowly enough that a visitor who reads does not notice, and one who
stops does. The library moves what all the sites share (the aurora's curtains and the stars, or the clouds and the
sun; the lake; a little snow at night). A site moves **one thing of its own place**, two at most:

- it tells what the project does (the load that crosses the bridge, the news that goes up to the box), or it is simply the
  place living (a flame, smoke, a lantern in the wind: `s-flame` and `landscape.smoke()` are ready);
- it is slow, small and rare: five seconds or more to a cycle, nothing that blinks, bounces, spins or crosses the text;
- its rules are under `.scene.live` in `site.css`, and the drawing is whole without them: that is what a visitor who
  asked for less motion, a share image and a printed page show;
- it moves `transform` and `opacity` only, which the graphics card does by itself. A colour, a dash or a path that changes
  has a phone draw the scene again at each frame.

On a [feast's days](reference.md#the-feasts) the library dresses the scene: the place's pines are lit and the tallest one is a
great tree, a town shines under the mountains, lanterns and a boat are on the lake. The rest of the year has its own (the reference's table). Look at the page with `?day=2026-12-24` and
`?day=2026-12-31` in its address, on a phone and a wide screen, in both themes: nothing may hide a word nor what the scene
tells. `--feast-x`, `--feast-y`, `--feast-moon-x`, `--feast-moon-y`, `--feast-lane` and `--feast-lake` on the scene's class move what does. A new feast is held to
the same: two or three colours, gold for what shines, one thing at a time in the sky, and no more than the eye takes in at once.

Do not write a script for it, nor stop it by hand: the button on the lake, the page out of view and the visitor's own
setting stop everything in the scene.

## Writing

- Speak to the visitor about what they get: "Set a time for each day", not "Daily limit management module".
- Sentence case. No capitals for decoration, no small label above a title, no word of a title in another colour.
- A title is a statement or a promise the section keeps, not a category ("Your saves come back", not "Backups").
- Two sentences to a paragraph, three at most. No "powerful", "seamless", "simply", nor exclamation marks.
- A button says what happens: "Install PlayGuard", "Try it in your browser". The same action has the same name everywhere.
- Numbers only when they are true today and will stay so, or are read at build time.
- Not released: "Coming soon" in the opening's `<small>`, no install or report button that leads nowhere.
- All fifteen languages, rewritten rather than translated word for word; German, Russian and Japanese looked at on a phone.

## Pictures

- Real screens, with invented games and first names, in both themes and each language when there is text to read:
  `tools/capture_shots.py --language all --theme both --phone`. A whole desktop screen is not readable on a phone: give `phone=`.
- One picture to a benefit, cropped on what the text says. WebP, `width` and `height` always, `alt` says what matters in it.
- Under a screen of an app that has a simulator, the way to that very screen (`live=`), checked in the simulator itself: a screen
  that opens elsewhere is worse than no link. Where the proof is a gesture (time added, a download that goes on), a clip
  (`clip=`) of 6 to 10 seconds, silent, started by the visitor: three to a site at most, never in the opening.
- A console's body (`frame="console"`) once in a page, for the main screen.
- No stock photograph, no generated picture, no other product's logo, name or character.
- The picture of a shared link comes from the home page (`tools/share_images.py`): draw it again when the place or the title changes.

## Mistakes to avoid

- Grids of six or more small cards: nobody reads them. Three or four, or `landscape.rows()`.
- A colour written by hand: use the tokens, or both themes will not hold. `--snow`, `--night` and the brand's others do not follow the theme.
- Cards inside cards, a frame around a screenshot that has one, a line between two sections already apart.
- Text over the scene's lower half, or a place drawn so high that it meets the text.
- Sections that appear as one scrolls, things that move by themselves outside the scene, a video that starts alone.
- A carousel: one thing at a time behind arrows. A phone's row to swipe is another thing: nothing moves by itself, the next one shows.
- Rules in `site.css` that restyle `.top`, `.footer`, `.button`, `.hero` or `h1`-`h3`. If the look lacks something, add it here.
- Two main buttons side by side: one is `.primary`, the other is not.

## Before it goes online: the second look

Once everything passes, look at the built page as if someone else had made it, at 390, 768, 1280 and 1440px,
at night and at dawn, in English, French, German and Japanese. Look at the pictures full size, not at a thumbnail.

**Alignment and space**
- [ ] Left edges of the header, the sections and the footer are on one line; nothing is a few pixels off.
- [ ] The space over each section is the same; no hole, no two blocks that touch.
- [ ] No title or paragraph leaves one word alone on its last line; no button's text wraps.
- [ ] Cards of a row have the same height and the same structure; the last row is full or meant not to be.

**Text**
- [ ] The titles read alone tell the project; no typo, no sentence out of date, no text left in English.
- [ ] Every number, name, version and status is true today, checked against the repository.
- [ ] The same thing has the same name in the menu, on the button, in the title and in the footer.

**States**
- [ ] Every link and button followed: it leads where it says, and to the right language.
- [ ] Hover, keyboard focus and press seen on each kind of control; focus is never hidden, and its order is the reading one.
- [ ] The three menus open, close with Esc, a tap elsewhere and a choice; the page's own link is marked.
- [ ] Header over the sky, then frosted; a link to a section stops under it, not behind it.

**Phone**
- [ ] The title, the sentence and the main button show without scrolling; the place is whole and in the middle.
- [ ] Nothing wider than the screen; text at least 16px in paragraphs, 14px at the smallest; targets 44px high in menus and lists.

**Themes, reach, speed**
- [ ] Both themes: each screenshot in its own, each drawing readable, no colour that belongs to the other.
- [ ] `tools/site_layout.py` with axe and `tools/chrome_layout.py --languages` find nothing; the page holds at 200% zoom, with the browser's texts at 200% (sizes in `rem`), and with less motion asked.
- [ ] What moves in the scene: seen for a minute, it does not pull the eye from the title; its button stops all of it, and starts it again.
- [ ] On a simulated phone, the main content is there within 1.5s and nothing moves once placed (CLS under 0.05).
