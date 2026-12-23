// boreale-site (README.md, "The feasts"): which feast it is today, for the
// language of the page, on the visitor's own clock. chrome.js loads it with a
// home page, and it loads the drawings (feasts-art.js) on a feast's days only.
// Nothing is kept nor sent.
//
// A feast is a few pieces that feasts-art.js draws:
//   trees     the place's own pines, snowed on and lit
//   great     the tallest one is the great tree, with its garlands and its star
//   gifts     at its foot
//   town      a town at the foot of the mountains, its windows lit
//   moon      full, and its way on the lake
//   guide     the star the kings follow, in its place
//   sky       who crosses the sky, now and then, stardust behind
//   fireworks over the mountains, and in the lake
//   lanterns  carried by the lake
//   boat      what the boat on the lake brings
//   snow      how many times the usual flakes
// `?day=2027-01-06` in the address shows a page as on that day, `?day=none` as
// on a day without one.
'use strict';

(function () {
  const here = document.currentScript.src;
  const asked = new URLSearchParams(location.search).get('day');
  const [, year, month, day] = /^(\d{4})-(\d\d)-(\d\d)$/.exec(asked || '') || [];
  if (asked && !year) return;
  const now = year ? new Date(+year, month - 1, +day) : new Date();
  const code = document.documentElement.lang;
  const tongue = code.split('-')[0];

  const pieces = window.boreale_feast = feast(now, code, tongue);
  if (!pieces) return;
  if (year) pieces.asked = true;
  for (const name of ['feasts-art.js', 'feasts-light.js']) {
    const script = document.createElement('script');
    script.src = here.replace(/feasts\.js/, name);
    script.async = false;
    document.head.append(script);
  }

  function feast(date, code, tongue) {
    const y = date.getFullYear(), d = (date.getMonth() + 1) * 100 + date.getDate();
    // The month and the day as one number: 1224 is Christmas Eve. `to` may be in the next year.
    const during = (from, to) => (from <= to ? d >= from && d <= to : d >= from || d <= to);
    const speaks = (...codes) => codes.includes(code) || codes.includes(tongue);
    const found = {};

    // Until when the pines stay lit: the Epiphany where it is kept, the Orthodox
    // Christmas in Russian, the new year in Chinese and Korean, and in Japan
    // they give way to the new year's own decorations.
    const until = speaks('ru') ? 108 : speaks('ja') ? 1226 : speaks('zh', 'ko') ? 101 : 106;
    if (during(1201, until)) Object.assign(found, { trees: true, great: true, town: true, moon: true, lanterns: true, snow: 2 });
    // In Russian the gifts and the troika come for the new year.
    if (speaks('ru') ? during(1220, 102) : during(1201, 1226)) found.sky = speaks('ru') ? 'troika' : 'sleigh';
    if (speaks('ru') ? during(1231, 107) : during(1224, 1226)) found.gifts = true;
    if (speaks('ru') ? during(1220, 1230) || during(102, 108) : during(1218, 1229)) found.boat = 'pine';

    // Nothing else in the sky than the fireworks.
    if (during(1231, 101)) Object.assign(found, { fireworks: true, boat: 'clock', moon: false, sky: undefined });
    if (speaks('ja') && during(101, 103)) Object.assign(found, { boat: 'mochi', bamboo: true, lanterns: true, moon: d > 101, sky: d > 101 ? 'cranes' : undefined });

    // The Epiphany: the kings' cake in French, from the new year to its Sunday;
    // the Befana on her broom in Italian; the three kings elsewhere.
    if (speaks('fr')) {
      const sunday = 2 + (7 - new Date(y, 0, 2).getDay()) % 7;
      if (during(102, 100 + Math.max(6, sunday))) found.boat = 'cake';
    } else if (speaks('it')) {
      if (during(105, 106)) found.sky = 'befana';
    }
    if (speaks('es', 'pt', 'de', 'nl', 'it') && during(105, 106)) found.boat = 'kings';
    if (speaks('es') && during(105, 106)) found.gifts = true;

    // The star of the kings takes the moon's place, on the eve and on the day.
    if (speaks('fr', 'es', 'pt', 'de', 'nl', 'it') && during(105, 106)) Object.assign(found, { guide: true, moon: false });

    return Object.keys(found).length ? found : null;
  }
})();
