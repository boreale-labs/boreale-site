// boreale-site (docs/reference.md, "The feasts"): the drawings of a feast, laid in a
// home page's scene on its days (feasts.js says which). In the scene's
// coordinates (boreale_site/landscape.py): 1440 by 660, the ground at 486, the
// water from 494. Drawings in the theme's colours; what shines and what moves
// among them is feasts-light.js's, which takes the list of lights from here.
'use strict';

(function () {
  const feast = window.boreale_feast;
  const scene = document.querySelector('.scene');
  const main = scene && scene.querySelector('svg');
  if (!feast || !main) return;
  const lights = [];  // { x, y, r, kind, at }: a bulb, how large it shines, its colour, the drawing it belongs to
  const GROUND = 486, SHORE = 494, LAKE = 570;
  const n = (v) => Math.round(v * 10) / 10;

  // A number from 0 to 1 that depends on `i` only: the same drawing at each visit.
  const some = (i) => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
  const glow = (x, y, r) => `<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" fill="url(#s-glow)"/>`;
  const dot = (x, y, r, css) => `<circle cx="${n(x)}" cy="${n(y)}" r="${n(r)}" class="${css}"/>`;
  const line = (d, width, css = 'f-dark') => `<path class="f-line ${css}" stroke-width="${width}" d="${d}"/>`;
  const shape = (d, css = 's-build') => `<path class="${css}" d="${d}"/>`;
  // The same, to gather in one path: a tree has a hundred bulbs.
  const bulb = (x, y, r) => `M${n(x - r)} ${n(y)}a${n(r)} ${n(r)} 0 1 0 ${n(r * 2)} 0a${n(r)} ${n(r)} 0 1 0 ${n(-r * 2)} 0z`;
  function star(x, y, r, css = 'f-gold') {
    let d = '';
    for (let i = 0; i < 10; i++) {
      const a = (i * Math.PI) / 5 - Math.PI / 2, far = i % 2 ? r * 0.44 : r;
      d += `${i ? 'L' : 'M'}${n(x + Math.cos(a) * far)} ${n(y + Math.sin(a) * far)}`;
    }
    return shape(`${d}Z`, css);
  }

  // ---- The pines of the place (landscape.pine()): snow on their branches, lights along them.
  const TIERS = 6;
  function light(pine, index, x, high) {
    const top = GROUND - high;
    if (high < 40) return '';
    const level = (k) => top + high * 0.9 * (k / TIERS) ** 0.92;
    const reach = (k) => high * 0.165 * (k / TIERS) ** 0.85;
    let snow = '', bulbs = '';
    for (let k = 1; k <= TIERS; k++) {
      const y = level(k), w = reach(k), thick = high * 0.022;
      for (const side of [-1, 1]) {
        const at = (f) => n(x + side * w * f);
        snow += `M${at(1)} ${n(y)}Q${at(0.62)} ${n(y - high * 0.03 - thick)} ${at(0.3)} ${n(y - high * 0.075 - thick)}Q${at(0.44)} ${n(y - high * 0.028)} ${at(1)} ${n(y)}Z`;
      }
    }
    let count = 0;
    for (let k = 2; k <= TIERS; k++) {
      const y = level(k) - high * 0.028, w = reach(k) * 0.8, dip = high * 0.022, many = Math.max(2, Math.round((w * 2) / Math.max(6, high * 0.06)));
      for (let i = 0; i <= many; i++) {
        const f = i / many, r = Math.max(0.9, high * 0.0095);
        const bx = x - w + 2 * w * f, by = y + 4 * dip * f * (1 - f) - (k % 2 ? f : 1 - f) * high * 0.016;
        bulbs += bulb(bx, by, r);
        lights.push({ x: bx, y: by, r: r * 5.5, kind: 'warm', at: pine, turn: some(index * 31 + count * 7) });
        count += 1;
      }
    }
    const tip = high > 84 ? star(x, top - high * 0.012, high * 0.045) : '';
    return glow(x, top + high * 0.6, high * 0.46) + shape(snow, 'f-snow') + shape(bulbs, 'f-warm') + tip;
  }

  // ---- The great tree, where the place's tallest pine stood. Nine skirts of
  // branches, each over the one below; a garland and its baubles on each.
  function great(x, high, at) {
    const SKIRTS = 9, top = GROUND - high, foot = high * 0.94;
    const level = (k) => top + foot * (0.06 + 0.94 * (k / SKIRTS) ** 0.94), reach = (k) => high * 0.285 * (k / SKIRTS) ** 0.86;
    let tree = '', count = 0;
    const lit = (bx, by, r, kind) => { lights.push({ x: bx, y: by, r, kind, at, turn: some(count * 5.3) }); count += 1; };
    for (let k = SKIRTS; k >= 1; k--) {
      const y = level(k), w = reach(k), from = k === 1 ? top : level(k - 1) - high * 0.035, neck = k === 1 ? 0 : reach(k - 1) * 0.34;
      const tips = 4 + k, sag = high * 0.03;
      // The hem at `f`, -1 to 1: lower in the middle, as a skirt seen from the ground.
      const hem = (f) => y + sag * (1 - f * f);
      let edge = `M${n(x - neck)} ${n(from)}Q${n(x - w * 0.5)} ${n(y - high * 0.05)} ${n(x - w)} ${n(hem(-1))}`, snow = '', hang = '', bulbs = '';
      for (let i = 0; i < tips; i++) {
        const a = -1 + (2 * i) / tips, b = -1 + (2 * (i + 1)) / tips, m = (a + b) / 2;
        edge += `Q${n(x + (a + 0.12 * (b - a)) * w)} ${n(hem(a) - high * 0.004)} ${n(x + m * w)} ${n(hem(m) - high * 0.02)}Q${n(x + (b - 0.1 * (b - a)) * w)} ${n(hem(b) - high * 0.016)} ${n(x + b * w)} ${n(hem(b))}`;
        // Snow lies along each branch, thinner to the middle.
        const thick = high * (0.007 + 0.008 * Math.abs(m));
        snow += `M${n(x + b * w)} ${n(hem(b))}Q${n(x + (b * 0.93) * w)} ${n(hem(b) - high * 0.018 - thick)} ${n(x + b * 0.8 * w)} ${n(hem(b) - high * 0.036)}Q${n(x + (b * 0.9) * w)} ${n(hem(b) - high * 0.014)} ${n(x + b * w)} ${n(hem(b))}Z`;
      }
      edge += `Q${n(x + w * 0.5)} ${n(y - high * 0.05)} ${n(x + neck)} ${n(from)}Z`;
      const swag = (f) => [x + f * w * 0.86, y - high * 0.032 + sag * 1.25 * (1 - f * f)];
      const [l, ly] = swag(-1), [r, ry] = swag(1), many = Math.max(3, Math.round((w * 1.8) / (high * 0.032)));
      for (let i = 0; i <= many; i++) {
        const [bx, by] = swag(-1 + (2 * i) / many);
        bulbs += bulb(bx, by, high * 0.0052);
        lit(bx, by, high * 0.036, 'warm');
      }
      for (let i = 1; i < tips; i++) {
        if ((i + k) % 2) continue;
        const f = -1 + (2 * i) / tips, r2 = high * 0.0125, bx = x + f * w, by = hem(f) + r2 * 0.7;
        const css = ['f-red', 'f-gold', 'f-snow'][(i + k * 2) % 3];
        hang += dot(bx, by, r2, css) + dot(bx - r2 * 0.35, by - r2 * 0.35, r2 * 0.28, 'f-glint');
      }
      tree += shape(edge, 'f-branch') + shape(snow, 'f-snow') + line(`M${n(l)} ${n(ly)}Q${n(x)} ${n(ly + sag * 2.5)} ${n(r)} ${n(ry)}`, high * 0.005, 'f-gold-line') + shape(bulbs, 'f-warm') + hang;
    }
    lit(x, top - high * 0.02, high * 0.3, 'star');
    const crown = star(x, top - high * 0.02, high * 0.05) + star(x, top - high * 0.02, high * 0.024, 'f-warm');
    return glow(x, top + high * 0.62, high * 0.72) + shape(`M${n(x - high * 0.022)} ${GROUND}v${n(-high * 0.1)}h${n(high * 0.044)}v${n(high * 0.1)}z`) + tree + crown;
  }

  // ---- The town at the foot of the mountains, on either side of the place, all its windows lit.
  function house(x, w, h, roof, many) {
    const eave = GROUND + 2 - h;
    // The gable is a wall; the snow is what lies on its two slopes, thick at the eaves.
    let out = shape(`M${x} ${GROUND + 2}v${-h}l${n(w / 2)} ${-roof}l${n(w / 2)} ${roof}v${h}z`, 'f-far')
      + shape(`M${x - 2.4} ${eave + 1.4}q-.6-2 1-3.2L${n(x + w / 2)} ${n(eave - roof - 2.6)}L${n(x + w + 1.4)} ${n(eave - 1.8)}q1.6 1.2 1 3.2L${n(x + w / 2)} ${n(eave - roof + 1.2)}Z`, 'f-roof')
      + shape(`M${n(x + w * 0.74)} ${n(eave - roof * 0.86)}v${n(-roof * 0.3)}h3v${n(roof * 0.6)}z`, 'f-far');
    for (let i = 0; i < many; i++) {
      const wx = x + (w * (i + 1)) / (many + 1), wy = GROUND - h * 0.45;
      out += shape(`M${n(wx - 1.3)} ${n(wy - 2)}h2.6v4h-2.6z`, 's-window');
      lights.push({ x: wx, y: wy, r: 8, kind: 'warm', at: null, turn: some(x + i * 3) });
    }
    return out;
  }
  function town(x) {
    const rows = [[0, 21, 13, 12, 2], [25, 15, 21, 10, 1], [44, 25, 12, 14, 3], [100, 17, 18, 11, 2], [121, 27, 12, 15, 3], [152, 15, 22, 10, 1], [171, 22, 13, 12, 2]];
    const cx = x + 84, church = shape(`M${cx - 7} ${GROUND + 2}v-36h14v36z`, 'f-far') + shape(`M${cx - 9} ${GROUND - 33}l9-37 9 37z`, 'f-roof')
      + shape(`M${cx - 2.4} ${GROUND - 17}q2.4-6 4.8 0v8h-4.8zM${cx - 1.6} ${GROUND - 27}h3.2v4h-3.2z`, 's-window') + star(cx, GROUND - 72, 3.4);
    lights.push({ x: cx, y: GROUND - 14, r: 13, kind: 'warm', at: null, turn: 0.2 }, { x: cx, y: GROUND - 72, r: 15, kind: 'warm', at: null, turn: 0.6 });
    const firs = [-12, 39, 72, 97, 149, 199].map((dx, i) => { const h = 20 + some(i + x) * 16; return shape(`M${x + dx} ${n(GROUND + 2 - h)}l${n(h * 0.24)} ${n(h)}h${n(-h * 0.48)}z`, 'f-far') + shape(`M${x + dx} ${n(GROUND + 2 - h)}l${n(h * 0.1)} ${n(h * 0.42)}q${n(-h * 0.1)} ${n(-h * 0.1)} ${n(-h * 0.2)} 0z`, 'f-roof'); }).join('');
    return glow(x + 96, GROUND - 8, 140) + firs + rows.map(([dx, w, h, roof, many]) => house(x + dx, w, h, roof, many)).join('') + church;
  }

  // ---- Snow along the shore, on whatever land the place has.
  function bank(land) {
    const box = land.getBBox(), a = box.x, b = box.x + box.width;
    if (box.width < 420) return '';
    let low = '';
    const from = a + 96, to = b - 96, many = Math.round((to - from) / 58);
    for (let i = many; i > 0; i--) low += `Q${n(from + ((to - from) * (i - 0.5)) / many)} ${n(GROUND + 5 + some(i + a) * 3.4)} ${n(from + ((to - from) * (i - 1)) / many)} ${n(GROUND + 2.4 + some(i * 3) * 1.4)}`;
    return shape(`M${n(from)} ${GROUND + 2.4}C${n(a + 120)} ${GROUND - 0.6} ${n(a + 140)} ${GROUND - 1.6} ${n(a + 176)} ${GROUND - 1.6}H${n(b - 176)}C${n(b - 140)} ${GROUND - 1.6} ${n(b - 120)} ${GROUND - 0.6} ${n(to)} ${GROUND + 2.4}${low}Z`, 'f-snow');
  }
  const moon = () => `<circle r="150" class="f-halo"/><circle r="46" class="f-moon"/>`
    + shape(feast.moon === 'rabbit' ? year.rabbit : 'M-30-20q8-14 22-16q8 2 6 9q8-1 9 6q-2 9-12 9q-3 8-13 7q-14-3-12-15zM2 2q8-7 17-3q4-6 11-1q6 9 1 19q-5 8-13 6q-3 6-11 4q-9-6-8-14q-3-6 3-11zM-28 8q6-5 11 0q4 8-2 13q-8 2-11-4q-1-5 2-9zM14-28q6-3 10 2q1 6-5 7q-6-1-5-9z', 'f-seas');
  const gift = (x, w, h, css, bow = 'f-gold') => shape(`M${n(x - w / 2)} ${GROUND - h}h${w}v${h}h${-w}z`, css)
    + shape(`M${n(x - w * 0.09)} ${GROUND - h}h${n(w * 0.18)}v${h}h${n(-w * 0.18)}z`, bow)
    + line(`M${n(x)} ${GROUND - h}c-3-5-7-4-5-1s5 1 5 1c3-5 7-4 5-1s-5 1-5 1`, 1.4, `f-none ${bow}-line`);

  // ---- Who crosses the sky, on a lane under the hero's words and behind the
  // place. Drawn going right, 0 the ground under them.
  function deer(x, y, horns) {
    return `<g transform="translate(${x} ${y})">`
      + line('M-9-14q-5 3-8 11l-5 2M-7-13q1 6-3 13M8-13q6 3 8 9l5 1M6-13q4 5 1 12', 1.9)
      + shape('M-12-19q-1-3 4-3.4q9 1 14-1.6q5-3 7-9.4q1.4-3 5-2.6q4.4 1 6.4 3.6q.4 2-2.4 2l-4-.2q-2.4 8-5.6 13q-2.4 5.6-9.4 6q-8 .6-12.6-.6q-3.4-2-2.4-6.8z', 'f-shade')
      + line('M-12-19q-3-1-3-3.5', 1.8)
      + (horns ? line('M16-36q-1-5-5-8M14-41q-4 .4-6-1.6M17-36q3-4 1.6-10M18.4-41q3.6-1 4-4', 1.3)
        : line('M17-37l-1-4', 1.6) + shape('M15-37q-6 0-8 6q-2 7-6 8q-1 3 2 4q8-2 9-10q1-5 5-6z'))
      + '</g>';
  }
  function driver(robe) {
    return shape('M-14-19q-1-13 7-14q8 0 8 14z', robe) + dot(-5, -36, 4.4, 'f-skin') + shape('M-9.6-37q1-6.6 5-7.2q-6-3-10 1q2 .4 2.6 1.6q-2 2-1.6 5z', robe)
      + dot(-14.5, -41.5, 1.9, 'f-snow') + shape('M-10-36.4h9.4v-2.2h-9.4z', 'f-snow') + shape('M-6-34.5q5 1 5.6-1q1 6-3 7.5q-3-1.5-2.6-6.5z', 'f-snow') + line('M-2-27l11 2', 2.6, `${robe}-line`);
  }
  function sleigh(horns) {
    const team = horns ? [[40, 0], [70, -3], [100, -6]] : [[44, 1], [58, -4], [72, 1]];
    return glow(2, -20, 60)
      + team.map(([x, y]) => deer(x, y, horns)).join('')
      + line(`M8-25Q24-20 ${team[0][0] - 2}-20${horns ? 'L70-23L102-27' : 'L66-22'}`, 0.9, 'f-gold-line')
      + shape('M-52-15q-2-12 8-20q10-7 18 0q8 9 5 20z', 'f-shade') + shape('M-49-20q0-9 7-13q6-3 11 0q-10 5-10 14z', 'f-gold')
      + driver(horns ? 'f-red' : 'f-blue')
      + shape('M-54-21q3 6 11 6h30q14 0 16-10q1-4 6-4q-1 21-20 22h-24q-17 0-19-14z', 'f-red')
      + line('M-47-7V0M-18-7V0M-56 0H4q12-1 11-10', 1.9, 'f-gold-line')
      + dot(13, -19, 2.2, 'f-warm');
  }
  function befana() {
    return glow(0, -14, 52)
      + line('M-34-8L40-14', 2.4) + shape('M-34-8q-14-6-28-3q3 3 1 6q3 1 1 4q14 3 26-7z', 'f-gold')
      + shape('M-16-9q0-16 12-19q9 0 12 9l7 8q-14 5-31 2z', 'f-shade') + shape('M-14-11q-12 2-20 10q14 1 22-7z', 'f-shade')
      + dot(5, -33, 5, 'f-skin') + line('M9-32.5l4 1.5', 2, 'f-skin-line') + shape('M-1-31q-1-9 7-9q6 1 5 6q-4-3-7-1q-1 5 1 8q-4 1-6-4z', 'f-red')
      + line('M6-22l10 8', 2.8) + shape('M-20-14q-9 1-8-9q2-8 9-8q8 1 7 9q0 7-8 8z', 'f-shade') + line('M-19-31q-2-4-6-4M-19-31q3-3 6-3', 1.4, 'f-gold-line')
      + line('M14-12v5l5 2', 2.2);
  }
  // A crane in flight, its neck stretched, its feet behind.
  function crane(x, y, size, beat) {
    return `<g transform="translate(${x} ${y}) scale(${size})">` + line('M-15 1L-31 4M-15 2L-30 7', 1.1) + shape('M-17 0q9-6 20-4q9 1 17-3q5-2 8-1.4q-1 2.4-5 3.6q-8 3-14 6q-12 5-26-1.2z', 'f-snow')
      + shape(beat ? 'M-7-2Q-13-20-3-34Q-1-22 9-3z' : 'M-7 0Q-17 12-13 26Q-2 16 9 1z', 'f-snow') + shape(beat ? 'M-3-34Q-10.5-24-9.5-13L-5-16Q-5-26-3-34z' : 'M-13 26Q-17 16-13 8L-8 10Q-11 18-13 26z', 'f-shade')
      + shape('M20-5.5q4-2.6 8-2.9l-3.4 2.6q-2 1-4.600.3z', 'f-shade') + dot(28, -7.4, 2.1, 'f-snow') + shape('M26.6-9.2q1.8-1.2 3 .4z', 'f-red') + line('M30-7.3l6 1.2', 0.9, 'f-crust-line') + '</g>';
  }
  const cranes = () => glow(20, -30, 66) + crane(62, -34, 0.9, true) + crane(14, -20, 0.8, false) + crane(-32, -38, 0.72, true);
  const flyer = { cranes, sleigh: () => sleigh(true), troika: () => sleigh(false), befana };

  // ---- The boat, and what it brings. 0 is the water's line, -12 its floor.
  const hull = () => shape('M-74-25q8 5 18 9q26 7 56 7t56-7q10-4 18-9q-5 19-22 29q-20 8-52 8t-52-8q-17-10-22-29z') + line('M-74-25q8 5 18 9q26 7 56 7t56-7q10-4 18-9', 2, 'f-gold-line');
  const lamp = () => line('M60-18V-58q0-6-7-6', 2.2) + glow(52, -52, 46) + shape('M47-61h10l-1.5 15h-7z', 's-window s-flame') + shape('M46-62.5h12l-2.5-3h-7zM48-46h8v2h-8z');
  function smallPine() {
    let out = glow(-6, -50, 58) + shape('M-10-10h8v-10h-8z');
    [[-24, 27, 30], [-42, 21, 27], [-59, 15, 25]].forEach(([y, w, h], i) => {
      out += shape(`M-6 ${y - h}Q${-6 + w * 0.42} ${y - h * 0.42} ${-6 + w} ${y}Q-6 ${y + 7} ${-6 - w} ${y}Q${-6 - w * 0.42} ${y - h * 0.42} -6 ${y - h}Z`, 'f-fir')
        + shape([-1, 1].map((side) => `M${-6 + side * w} ${y}Q${n(-6 + side * w * 0.42)} ${n(y - h * 0.42)} ${n(-6 + side * w * 0.2)} ${n(y - h * 0.68)}Q${n(-6 + side * w * 0.3)} ${n(y - h * 0.3)} ${-6 + side * w} ${y}Z`).join(''), 'f-snow');
      const many = 5 - i;
      for (let k = 0; k < many; k++) out += dot(-6 - w * 0.68 + (w * 1.36 * k) / (many - 1), y - 2.5 + 3 * Math.sin((Math.PI * k) / (many - 1)), 1.9, `${['f-warm', 'f-red', 'f-teal'][(k + i) % 3]} f-t${(k + i) % 3}`);
    });
    return out + glow(-6, -86, 24) + star(-6, -87, 7.5)
      + '<g transform="translate(0 -496)">' + gift(-42, 18, 15, 'f-red') + gift(30, 15, 20, 'f-teal') + gift(-27, 11, 10, 'f-violet') + '</g>';
  }
  function clock() {
    let marks = '';
    for (let i = 0; i < 12; i++) {
      const a = (i * Math.PI) / 6;
      marks += line(`M${n(-8 + Math.sin(a) * 21)} ${n(-46 - Math.cos(a) * 21)}L${n(-8 + Math.sin(a) * (i % 3 ? 23.5 : 25))} ${n(-46 - Math.cos(a) * (i % 3 ? 23.5 : 25))}`, i % 3 ? 1.2 : 2);
    }
    return glow(-8, -46, 66) + shape('M-32-10q4-3 6-12h36q2 9 6 12z', 'f-shade') + dot(-8, -46, 31, 'f-gold') + dot(-8, -46, 27.5, 's-window') + marks
      + `<g class="f-hour">${line('M-8-46V-59', 3)}</g><g class="f-minute">${line('M-8-46V-66', 2.2)}</g>` + dot(-8, -46, 2.6, 's-build') + line('M-14-79a6 5 0 0 1 12 0', 2.4, 'f-gold-line');
  }
  function cake() {
    let rays = '';
    for (let i = 0; i < 11; i++) { const f = i / 10 - 0.5; rays += line(`M-6-33q${n(f * 40)} ${n(-3 + Math.abs(f) * 4)} ${n(f * 72)} ${n(8 - Math.abs(f) * 15)}`, 1.2, 'f-crust-line'); }
    return glow(-6, -40, 62)
      + shape('M-46-10h80l-5-9h-70z', 'f-shade') + shape('M-54-19h96q2 0 1-3h-98q-1 3 1 3z', 'f-snow')
      + shape('M-50-23q-3-9 8-13q14-5 36-5t36 5q11 4 8 13q-8 3-44 3t-44-3z', 'f-crust') + shape('M-46-29q4-9 40-9.5t40 9.5q-10 6-40 6t-40-6z', 'f-gold') + rays
      + `<g class="f-crown">${shape('M-26-37l-4-26 11 11 5-16 8 14 8-14 5 16 11-11-4 26q-10 4-20 4t-20-4z', 'f-gold')}${shape('M-26-37q10 4 20 4t20-4l.7-5q-10 4-20.7 4t-20.7-4z', 'f-red')}`
      + `${dot(-30, -64, 2.4, 'f-red')}${dot(-14, -69, 2.4, 'f-teal')}${dot(2, -69, 2.4, 'f-teal')}${dot(18, -64, 2.4, 'f-red')}${dot(-6, -55, 2.6, 'f-red')}</g>`;
  }
  function kings() {
    const king = (x, robe, h, beard, what) => shape(`M${x - 12}-11q0-${h - 14} 7-${h - 8}h10q7 6 7 ${h - 8}z`, robe) + shape(`M${x - 3}-${h + 2}h6l3 ${h - 9}h-12z`, 'f-shade')
      + dot(x, -h - 8, 6, 'f-skin') + shape(`M${x - 5.5}-${h + 8}q1 10 5.5 11t5.5-11q-5 4-11 0z`, beard)
      + shape(`M${x - 7}-${h + 11}l-1.5-10 4.5 4 4-6 4 6 4.5-4-1.5 10q-7 2.5-14 0z`, 'f-gold') + what(x + 9, -h + 14);
    return glow(-8, -60, 60) + guide()
      + king(-36, 'f-red', 38, 'f-snow', (x, y) => shape(`M${x - 5} ${y - 5}h10v8h-10z`, 'f-gold'))
      + king(-8, 'f-violet', 44, 'f-shade', (x, y) => shape(`M${x - 4} ${y - 2}h8l-1.5 6h-5zM${x - 3} ${y - 3}q3-5 6 0z`, 'f-gold'))
      + king(20, 'f-teal', 36, 'f-crust', (x, y) => shape(`M${x - 4} ${y + 3}q-2-7 2-8v-4h4v4q4 1 2 8z`, 'f-gold'));
  }
  const guide = () => `${line('M-62-18V-76', 1.8)}<g class="s-flame">${glow(-62, -84, 40)}${line('M-62-101V-67M-79-84H-45', 1, 'f-gold-line')}${star(-62, -84, 9)}</g>`;
  function mochi() {
    return glow(-6, -44, 56) + shape('M-40-10h68l-5-6h-58z', 'f-shade') + shape('M-46-16h80v-6h-80z', 'f-crust') + shape('M-24-22h36l5 13-11-3-12 3-12-3-11 3z', 'f-snow')
      + shape('M-36-24q-3-17 30-17t30 17q-6 5-30 5t-30-5z', 'f-rice') + line('M-27-38.5q21 3 42 0', 1.6, 'f-gold-line') + shape('M-26-40q-1-14 20-14t20 14q-5 4-20 4t-20-4z', 'f-rice')
      + shape('M-14-40l3 22 5-3 5 3 3-22z', 'f-red') + dot(-6, -60, 8, 'f-orange') + shape('M-6-67q5-7 11-4q-4 6-11 4z', 'f-fir');
  }
  function bamboo(x) {
    const cane = (dx, h, w) => shape(`M${dx - w / 2} -14V-${h - w}L${dx + w / 2} -${h + w * 0.8}V-14Z`, 'f-fir') + shape(`M${dx - w / 2} -${h - w}L${dx + w / 2} -${h + w * 0.8}q1.5 ${w} -1 ${w * 1.2}q-${w * 0.6} ${w * 0.8} -${w - 1} -.4z`, 'f-rice')
      + line(`M${dx - w / 2} -${h * 0.45}h${w}M${dx - w / 2} -${h * 0.68}h${w}`, 1);
    return `<g transform="translate(${x} ${GROUND})">${glow(0, -30, 44)}${cane(0, 62, 9)}${cane(-9, 48, 9)}${cane(9, 42, 9)}`
      + line('M-13-16q-9-9-16-8M-13-17q-6-13-13-17M13-16q9-9 16-8M13-17q6-13 13-17', 2.2, 'f-fir-line')
      + `${shape('M-16-22h32l-2 22h-28z', 'f-crust')}${line('M-16-16h32M-15.5-9h31', 2, 'f-gold-line')}${dot(-12, -24, 3, 'f-red')}${dot(13, -25, 2.6, 'f-red')}</g>`;
  }
  const cargo = { pine: smallPine, clock, cake, kings, mochi };

  // The rest of the year's (feasts-year.js), drawn with the same hand.
  const year = window.boreale_year && window.boreale_year.drawings({ n, some, glow, dot, line, shape, star, bulb, lights, GROUND });
  if (year) { Object.assign(cargo, year.cargo); Object.assign(flyer, year.flyers); }
  const whole = year ? year.whole : {}, shore = feast.town ? town : year && year.shores[feast.shore];

  // ---- Laid in the scene.
  const SVG = 'http://www.w3.org/2000/svg';
  function group(html, css) {
    const g = document.createElementNS(SVG, 'g');
    g.setAttribute('class', css);
    g.innerHTML = html;
    return g;
  }
  function layer(html, css) {
    const svg = document.createElementNS(SVG, 'svg');
    svg.setAttribute('viewBox', '0 0 1440 660');
    svg.setAttribute('aria-hidden', 'true');
    svg.append(group(html, css));
    return svg;
  }

  const defs = document.createElementNS(SVG, 'defs');
  defs.innerHTML = '<linearGradient id="f-needles" x2="0" y2="1"><stop class="f-needle-1"/><stop class="f-needle-2" offset=".72"/><stop class="f-needle-3" offset="1"/></linearGradient>'
    + '<radialGradient id="f-moon" cx=".4" cy=".36" r=".7"><stop stop-color="#fffaf0"/><stop offset=".6" stop-color="#fbeccb"/><stop offset="1" stop-color="#e9cd97"/></radialGradient>'
    + '<radialGradient id="f-halo"><stop offset=".28" stop-color="#ffe9bd" stop-opacity=".42"/><stop offset=".5" stop-color="#ffe2b0" stop-opacity=".13"/><stop offset="1" stop-color="#ffe2b0" stop-opacity="0"/></radialGradient>';
  main.prepend(defs);
  const shows = (part) => part.getClientRects().length > 0;
  if (feast.trees) {
    const pines = [...scene.querySelectorAll('.s-pine')].map((pine) => {
      // From its path, which starts at its top: the one that is not on the screen has no box.
      const [, x, top] = /^M(-?[\d.]+) (-?[\d.]+)/.exec(pine.getAttribute('d'));
      return { pine, x: +x, high: GROUND - top, shows: shows(pine) };
    });
    // The tallest of the drawing on the screen, and of the other one (a phone's has its own).
    const tallest = new Set();
    for (const wide of [true, false]) {
      const among = pines.filter((one) => one.shows === wide && one.high > 70).sort((a, b) => b.high - a.high);
      if (among.length) tallest.add(among[0]);
    }
    let last = null;
    pines.forEach((one, i) => {
      const { pine, x, high } = one;
      const grand = feast.great && tallest.has(one);
      const drawn = grand ? great(x, Math.min(Math.max(high * 1.45, 150), 196), pine.parentNode) : light(pine, i, x, high);
      if (!drawn) return;
      const dressed = group(drawn, 'f-in');
      pine.after(dressed);
      if (grand) pine.classList.add('f-gone');
      if (feast.gifts && high > 84 && !(last !== null && Math.abs(x - last) < 60)) {
        const spread = grand ? 1.6 : 1;
        dressed.after(group(gift(x - 13 * spread, 13, 11, 'f-red') + gift(x + 14 * spread, 11, 15, 'f-teal') + gift(x + 3, 9, 8, 'f-snow', 'f-red')
          + (grand ? gift(x - 38, 10, 8, 'f-gold', 'f-red') + gift(x + 36, 15, 10, 'f-red') : ''), 'f-in'));
        last = x;
      }
    });
    main.querySelectorAll('.s-land').forEach((land) => land.after(group(bank(land), 'f-in')));
  }
  const behind = (feast.moon ? `<g class="f-moonrise${feast.moon === true ? '' : ` f-large f-${feast.moon}`}">${moon()}</g>` : '')
    + (shore ? `<g class="f-town"><g id="f-far">${shore(26, false)}${shore(1226, true)}</g><g mask="url(#s-water)"><use href="#f-far" transform="matrix(1 0 0 -1 0 ${2 * SHORE + 2})"/></g></g>` : '');
  if (behind) main.before(layer(behind, 'f-in'));
  if (feast.sky) {
    // By itself in a small drawing, which the light's layer carries across the sky.
    const svg = document.createElementNS(SVG, 'svg');
    svg.setAttribute('viewBox', '-80 -70 210 80');
    svg.setAttribute('class', 'f-flyer');
    svg.setAttribute('aria-hidden', 'true');
    svg.innerHTML = flyer[feast.sky]();
    main.before(svg);
  }
  if (feast.boat) {
    const drawn = whole[feast.boat] ? whole[feast.boat]() : lamp() + cargo[feast.boat]() + hull();
    main.after(layer(`<g class="f-boat"><g class="f-mirror" transform="scale(1 -.8)">${drawn}</g><g class="f-bob">${drawn}</g></g>`, 'f-in'));
  }
  if (feast.bamboo) main.querySelector('#s-place').append(group(bamboo(455) + bamboo(985), 'f-in'));

  // The clock of the last evening is right: it is the visitor's. A day asked for
  // in the address has the hour one waits for, five to midnight.
  function hands() {
    const now = new Date(), minutes = feast.asked ? 23 * 60 + 55 : now.getHours() * 60 + now.getMinutes();
    scene.querySelectorAll('.f-hour').forEach((hand) => hand.setAttribute('transform', `rotate(${n(minutes / 2)} -8 -46)`));
    scene.querySelectorAll('.f-minute').forEach((hand) => hand.setAttribute('transform', `rotate(${(minutes % 60) * 6} -8 -46)`));
  }
  if (feast.boat === 'clock') {
    hands();
    if (!feast.asked) setInterval(hands, 5000);
  }

  window.boreale_lights = lights;
})();
