// boreale-site (docs/reference.md, "The feasts"): the light of a feast's scene, on a
// canvas over the drawings of feasts-art.js: what shines on the pines, who
// crosses the sky with stardust behind, the lanterns on the lake, the snow close
// by, and on a second canvas behind the place, the fireworks and the moon's way
// on the water.
//
// Nothing here remembers the frame before: each is a function of the time, `t`
// in seconds. So the button and the page out of view stop it where it is, and a
// visitor who asked for less motion gets one frame, the one where the flyer is before the moon.
'use strict';

(function () {
  const feast = window.boreale_feast, lights = window.boreale_lights;
  const scene = document.querySelector('.scene');
  const main = scene && scene.querySelector('#s-place');
  if (!feast || !lights || !main) return;
  const drawing = main.ownerSVGElement, flyer = scene.querySelector('.f-flyer');
  const SHORE = 494, BOTTOM = 660;
  const less = matchMedia('(prefers-reduced-motion: reduce)'), day = matchMedia('(prefers-color-scheme: light)');

  const TAU = Math.PI * 2;
  const some = (i) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const ease = (v) => { const c = clamp(v); return c * c * (3 - 2 * c); };

  function canvas(css) {
    const node = document.createElement('canvas');
    node.className = `f-light ${css}`;
    node.setAttribute('aria-hidden', 'true');
    return node;
  }
  const front = canvas('f-front'), back = feast.fireworks || feast.moon || feast.guide || feast.year || flyer ? canvas('f-back') : null;
  const near = front.getContext('2d'), far = back && back.getContext('2d');
  scene.append(front);
  if (back) drawing.before(back);
  if (flyer) drawing.before(flyer);

  // A site where something hangs in the sky takes who crosses it lower; one that writes on its lake, the lanterns nearer.
  const own = getComputedStyle(scene), lane = parseFloat(own.getPropertyValue('--feast-lane')) || 0, lake = parseFloat(own.getPropertyValue('--feast-lake')) || 0;

  // ---- A light: a bright heart in a wide halo, drawn once in each colour.
  const COLOURS = {
    warm: ['255,214,140', '255,190,92'], star: ['255,232,176', '255,205,110'], gold: ['255,205,110', '240,168,60'], snow: ['255,255,255', '255,255,255'],
    red: ['255,110,110', '226,60,76'], teal: ['110,240,214', '30,176,152'], violet: ['190,160,255', '124,88,232'], rose: ['255,160,190', '236,84,128'], blue: ['140,190,255', '64,120,236'], fire: ['255,150,60', '255,130,40'], mist: ['196,178,236', '255,255,255'], leaf: ['200,255,130', '120,190,60'],
  };
  const made = new Map();
  function sprite(kind) {
    const key = kind + day.matches;
    if (made.has(key)) return made.get(key);
    const node = document.createElement('canvas'), size = 96, half = size / 2;
    node.width = node.height = size;
    const c = node.getContext('2d'), g = c.createRadialGradient(half, half, 0, half, half, half);
    const rgb = COLOURS[kind][day.matches ? 1 : 0];
    if (kind === 'snow' || kind === 'mist') [[0, 1], [0.35, 0.85], [0.7, 0.28], [1, 0]].forEach(([at, a]) => g.addColorStop(at, `rgba(${rgb},${a})`));
    else {
      g.addColorStop(0, 'rgba(255,255,255,1)');
      g.addColorStop(0.07, 'rgba(255,250,235,.95)');
      [[0.15, 0.62], [0.3, 0.26], [0.55, 0.08], [1, 0]].forEach(([at, a]) => g.addColorStop(at, `rgba(${rgb},${a})`));
    }
    c.fillStyle = g;
    c.fillRect(0, 0, size, size);
    made.set(key, node);
    return node;
  }
  function shine(c, kind, x, y, r, a, flat = 1) {
    if (a <= 0.01) return;
    c.globalAlpha = Math.min(1, a);
    c.drawImage(sprite(kind), x - r, y - r * flat, r * 2, r * 2 * flat);
  }
  // Four long rays and four short ones, thin as a hair.
  function rays(c, x, y, r, a, colour) {
    c.fillStyle = `rgb(${colour})`;
    for (let i = 0; i < 8; i++) {
      const long = i % 2 ? r * 0.38 : r, angle = (i * Math.PI) / 4, w = r * 0.014;
      c.globalAlpha = a * (i % 2 ? 0.5 : 0.8);
      c.beginPath();
      c.moveTo(x + Math.cos(angle) * long, y + Math.sin(angle) * long);
      c.lineTo(x - Math.sin(angle) * w, y + Math.cos(angle) * w);
      c.lineTo(x + Math.sin(angle) * w, y - Math.cos(angle) * w);
      c.fill();
    }
  }
  // What a light leaves on the lake: a few strokes under it, which waver.
  function wake(c, kind, x, y, r, high, a, t) {
    const rows = 7;
    for (let i = 0; i < rows; i++) {
      const f = i / rows, sway = Math.sin(t * 1.1 + i * 1.9 + x) * (1 + f * 3.4);
      shine(c, kind, x + sway, y + 3 + f * high, r * (1 - f * 0.35) * (0.8 + 0.2 * Math.sin(t * 1.7 + i * 2.3 + x)), a * (1 - f) ** 1.3, 0.16);
    }
  }

  // ---- Where the pines stand: a site may move them, or show them twice (Pulka's
  // wood passes by), and a phone has its own.
  const stands = [];
  for (const light of lights) {
    const node = light.at || scene.querySelector('.f-town');
    let stand = stands.find((one) => one.node === node);
    if (!stand) {
      stand = { node, lights: [], twins: [0], moves: false };
      for (let up = node; up !== drawing && up.ownerSVGElement; up = up.parentNode) {
        if (up.id && up !== main) scene.querySelectorAll(`use[href="#${up.id}"][x]`).forEach((twin) => stand.twins.push(+twin.getAttribute('x')));
      }
      stands.push(stand);
    }
    stand.lights.push(light);
  }
  function place(stand) {
    if (stand.found && !stand.moves) return;
    stand.found = true;
    stand.shown = stand.node.getClientRects().length > 0;
    const m = stand.shown && stand.node.getCTM();
    if (!m) { stand.shown = false; return; }
    stand.m = m;
    stand.moves = false;
    for (let up = stand.node; up !== drawing && up.ownerSVGElement; up = up.parentNode) if (getComputedStyle(up).animationName !== 'none') stand.moves = true;
  }

  // ---- The pines: lit one after the other from the middle at the opening, the stars last.
  function pines(t) {
    for (const stand of stands) {
      place(stand);
      if (!stand.shown) continue;
      const { a, e, d, f } = stand.m;
      // Those that pass behind something of the place shine from behind it.
      const c = stand.moves && far ? far : near;
      for (const twin of stand.twins) for (const one of stand.lights) {
        const x = (a * (one.x + twin) + e) / unit, y = (d * one.y + f) / unit;
        if (x > start - 60 && x < start + span + 60) pine(c, t, one, x, y, (one.r * a) / unit);
      }
    }
  }
  function pine(c, t, { kind, turn }, x, y, r) {
    const star = kind === 'star';
    const born = ease((t - (star ? 1.9 : 0.25 + Math.abs(x - 720) / 900 + turn * 0.5)) / (star ? 1.2 : 0.5));
    if (!born) return;
    const slow = 0.5 + 0.5 * Math.sin(t * (0.55 + turn * 0.7) + turn * TAU);
    if (!star) { shine(c, kind, x, y, r, born * (0.42 + 0.5 * slow)); return; }
    const swell = 1 + 0.07 * Math.sin(t * 0.9), burst = 1 + 0.9 * Math.exp(-(((t - 2.7) / 0.5) ** 2));
    shine(c, 'star', x, y, r * swell * burst, born * 0.9);
    rays(c, x, y, r * 1.05 * swell * burst, born * 0.9, COLOURS.star[day.matches ? 1 : 0]);
    wake(c, 'star', x, SHORE, 20, 92, born * 0.5, t);
  }

  // ---- Who crosses the sky, and the stardust that falls behind.
  const EACH = 40, SPEED = 78, FIRST = 1.4, SCALE = 1.2;
  function way(t) {
    const f = ((t - FIRST) * SPEED) / (span + 300);
    return { x: start - 170 + (span + 300) * f, y: 296 + lane - 24 * Math.sin(Math.PI * clamp(f)) + 5 * Math.sin(t * 1.1), out: f < 0 || f > 1 };
  }
  // A ribbon of light along the way just flown, then its dust.
  function ribbon(t) {
    for (let i = 0; i < 46; i++) {
      const from = way(t - i * 0.055), f = i / 46;
      if (!from.out) shine(far, 'gold', from.x - 52, from.y - 5 + Math.sin(i * 0.5 - t * 2) * 1.6 * f, 13 * (1 - f * 0.6), 0.34 * (1 - f) ** 1.6, 0.5);
    }
  }
  function dust(t) {
    const pace = 78, life = 4.2;
    for (let i = Math.floor((t - life) * pace); i < t * pace; i++) {
      const born = i / pace, age = t - born, from = way(born);
      if (from.out || age < 0) continue;
      const a = some(i), b = some(i + 0.37), f = age / life;
      const x = from.x - 46 - a * 26 - age * 9 * b, y = from.y - 6 + (b - 0.5) * 15 + age * age * (1.6 + 3.2 * a) + Math.sin(age * 2 + a * TAU) * 2.4;
      const glint = 0.45 + 0.55 * Math.sin(age * (5 + 7 * b) + a * TAU) ** 2;
      shine(far, a > 0.8 ? 'star' : 'gold', x, y, (a > 0.94 ? 14 : 3.4 + 4.6 * b) * (1 - f * 0.45), glint * (1 - f) ** 1.4 * Math.min(1, age * 5));
    }
  }
  function fly(t) {
    const turn = less.matches ? still() : t % EACH, at = way(turn), next = way(turn + 0.1);
    flyer.style.visibility = at.out ? 'hidden' : 'visible';
    if (!at.out) {
      const angle = Math.atan2(next.y - at.y, next.x - at.x);
      const x = left + at.x * unit, y = above + at.y * unit;
      flyer.style.transform = `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) rotate(${angle.toFixed(4)}rad) translate(${-80 * unit * SCALE}px, ${-70 * unit * SCALE}px)`;
    }
    if (!['sleigh', 'troika', 'befana', 'bells'].includes(feast.sky)) return;
    ribbon(turn);
    dust(turn);
  }

  // ---- The lanterns on the lake: paper around a flame, carried slowly, smaller as they are far.
  const LANTERNS = Array.from({ length: 13 }, (_, i) => ({ x: some(i + 50) * 1700 - 130, deep: ((i * 0.618) % 1) ** 1.25, turn: some(i + 9) })).sort((a, b) => a.deep - b.deep);
  function lanterns(t) {
    // Those further than the boat pass behind it: they go out there, and come back.
    const boat = scene.querySelector('.f-boat'), m = boat && boat.getCTM(), bx = m && m.e / m.a, by = m && m.f / m.d;
    for (const { x: from, deep, turn } of LANTERNS) {
      const size = 0.6 + deep * 1.35, y = SHORE + 12 + lake + deep * (112 - lake) + Math.sin(t * 0.7 + turn * TAU) * 0.8 * size;
      const x = -130 + (((from + 130 + t * (1.2 + 2.2 * deep)) % 1700) + 1700) % 1700, w = 5 * size, h = 11.5 * size;
      const edge = clamp((x + 130) / 60) * clamp((1570 - x) / 60), hidden = m && y < by + 5 && y > by - 90 ? clamp((Math.abs(x - bx) - 82) / 22) : 1, born = ease((t - 0.9 - turn * 1.4) / 1.2) * edge * hidden;
      if (!born) continue;
      const flame = 0.86 + 0.14 * Math.sin(t * 2.3 + turn * 40) * Math.sin(t * 3.7 + turn * 9);
      wake(near, 'warm', x, y, 15 * size, 34 * size, 0.7 * born * flame, t + turn * 9);
      shine(near, 'warm', x, y - h * 0.5, 30 * size, 0.5 * born * flame);
      near.globalCompositeOperation = 'source-over';
      near.globalAlpha = born;
      // A paper sheath, brighter where the flame is, on its thin raft.
      const paper = near.createLinearGradient(0, y - h, 0, y);
      paper.addColorStop(0, day.matches ? '#ef9a4c' : '#c9622b');
      paper.addColorStop(0.5, '#ffb964');
      paper.addColorStop(0.8, '#ffe2a4');
      paper.addColorStop(1, '#ffc370');
      near.fillStyle = paper;
      near.beginPath();
      near.moveTo(x - w * 0.62, y);
      near.lineTo(x - w * 0.8, y - h);
      near.quadraticCurveTo(x, y - h * 1.07, x + w * 0.8, y - h);
      near.lineTo(x + w * 0.62, y);
      near.fill();
      near.fillStyle = day.matches ? '#6b4634' : '#1a1420';
      near.beginPath();
      near.ellipse(x, y + 0.3 * size, w * 1.05, 0.95 * size, 0, 0, TAU);
      near.fill();
      if (!day.matches) near.globalCompositeOperation = 'lighter';
      shine(near, 'star', x, y - h * 0.3, 6.5 * size, 0.75 * born * flame);
    }
  }

  // ---- The snow close by, out of focus, over the shader's own (landscape.js).
  const veil = (y) => ease((y - 175) / 150);
  function snow(t) {
    const many = Math.round(clamp(span / 1440) * 54) + 16;
    for (let i = 0; i < many; i++) {
      const deep = some(i + 200) ** 2.2, speed = 13 + 26 * deep, r = 1.5 + deep * 8.5;
      const y = 120 + ((some(i + 71) * 560 + t * speed) % 560), x = start + ((some(i + 33) * span + t * (4 + 7 * deep) + Math.sin(t * 0.35 + i) * 16) % (span + 40)) - 20;
      shine(near, 'snow', x, y, r, veil(y) * clamp((BOTTOM - y) / 60) * (0.8 - deep * 0.52) * (day.matches ? 0.95 : 0.72));
    }
  }

  // ---- The moon's way on the lake.
  function moon(t) {
    if (day.matches || !feast.moon) return;
    const at = scene.querySelector('.f-moon').getCTM(), x = at.e / at.a;
    for (let i = 0; i < 22; i++) {
      const f = i / 22, wide = 15 + 44 * f;
      shine(far, 'star', x + Math.sin(t * 0.8 + i * 2.1) * (3 + 9 * f), SHORE + 5 + f * 146, wide * (0.6 + 0.4 * Math.sin(t * 1.2 + i * 1.7)), (0.5 - f * 0.34) * (0.7 + 0.3 * Math.sin(t * 1.5 + i * 3.1)), 0.07);
    }
  }

  // ---- The fireworks. A shell climbs, opens, and each spark slows down and falls: a formula, not a simulation.
  const KINDS = ['peony', 'willow', 'ring', 'double', 'palm'], PAINT = ['rose', 'teal', 'violet', 'blue'];
  const RISE = 1.15;
  function shell(i, at, c, t, turn, volley) {
    const age = t - at;
    if (age < 0 || age > 6) return;
    const kind = KINDS[Math.floor(some(i + 5) * KINDS.length)], paint = kind === 'willow' || kind === 'palm' || turn % 3 === 0 ? 'gold' : volley;
    const second = paint === 'gold' ? volley : 'gold';
    // Beside the hero's words on a wide screen, or low behind the place; under them on a phone.
    const side = turn % 2 ? 1 : -1, wide = span > 1250, low = wide && turn % 5 === 4;
    const x0 = 720 + side * (low ? 90 + some(i + 2) * 190 : wide ? Math.min(span / 2 - 60, 480 + some(i + 2) * 260) : (0.21 + some(i + 2) * 0.2) * span);
    const y0 = low ? 300 + some(i + 3) * 30 : wide ? 70 + some(i + 3) * 210 : 235 + some(i + 3) * 75, power = (low ? 62 : wide ? 132 : 80) * (0.75 + some(i + 4) * 0.55);
    if (age < RISE) {
      const f = 1 - (1 - age / RISE) ** 2;
      for (let k = 0; k < 9; k++) {
        const g = f - k * 0.018;
        if (g > 0) shine(c, 'gold', x0 + Math.sin(g * 9 + i) * 2.4, 480 + (y0 - 480) * g, 6 - k * 0.45, (1 - k / 9) * (1 - f * 0.45));
      }
      return;
    }
    const s = age - RISE, last = kind === 'willow' ? 4.8 : kind === 'palm' ? 3.6 : 3.1;
    // The flash, on the sky and on the water.
    const flash = Math.exp(-s * 5.5);
    shine(c, paint, x0, y0, power * 2.6, flash * (day.matches ? 0.2 : 0.75));
    shine(c, paint, x0, SHORE + 34, power * 2.2, flash * (day.matches ? 0.15 : 0.55), 0.22);
    if (s > last) return;
    const drag = kind === 'willow' ? 1.35 : 1.9, fall = kind === 'willow' ? 26 : 19;
    const reach = (a) => (1 - Math.exp(-drag * a)), drop = (a) => fall * (a - reach(a) / drag) * 1.25;
    const count = kind === 'palm' ? 17 : kind === 'ring' ? 42 : kind === 'willow' ? 76 : 104, fade = clamp(1.7 * (1 - s / last));
    const rgb = COLOURS[paint][day.matches ? 1 : 0], other = COLOURS[second][day.matches ? 1 : 0];
    c.lineCap = 'round';
    for (let k = 0; k < count; k++) {
      let dx, dy, far1 = 1, tint = rgb;
      if (kind === 'ring') {
        const a = (k / count) * TAU;
        dx = Math.cos(a); dy = Math.sin(a) * 0.42 + Math.cos(a) * 0.24;
      } else if (kind === 'palm') {
        const a = (k / count) * TAU + some(i);
        dx = Math.cos(a); dy = Math.sin(a) * 0.86 - 0.22;
      } else {
        // Even on a sphere, seen from the front: the edge is denser.
        const up = 1 - (2 * (k + 0.5)) / count, a = k * 2.399963 + some(i) * TAU, w = Math.sqrt(1 - up * up);
        dx = Math.cos(a) * w; dy = up;
        far1 = 0.9 + 0.16 * some(k + i);
        if (kind === 'double' && k % 3 === 0) { far1 *= 0.52; tint = other; }
      }
      const pos = (a) => [x0 + dx * power * far1 * reach(a), y0 + dy * power * far1 * reach(a) + drop(a)];
      const tail = kind === 'willow' ? 0.62 : kind === 'palm' ? 0.4 : 0.2;
      const twinkle = s > last * 0.5 ? 0.45 + 0.55 * Math.sin(s * 23 + k * 2.4) ** 2 : 1, alpha = fade * twinkle;
      const [x, y] = pos(s);
      // The tail, in steps that fade; then the head.
      const steps = kind === 'willow' ? 4 : 2;
      let [px, py] = [x, y];
      for (let j = 1; j <= steps; j++) {
        const [qx, qy] = pos(Math.max(0, s - (tail * j) / steps));
        c.strokeStyle = `rgb(${tint})`;
        c.globalAlpha = alpha * (1 - (j - 1) / steps) * 0.7;
        c.lineWidth = (kind === 'palm' && !day.matches ? 2.8 : 1.5) * (1 - (j - 1) / (steps + 1));
        c.beginPath(); c.moveTo(px, py); c.lineTo(qx, qy); c.stroke();
        px = qx; py = qy;
      }
      const head = kind === 'palm' ? 11 : kind === 'willow' ? 5.4 : 7.4;
      shine(c, tint === other ? second : paint, x, y, head, alpha);
      // In the lake, flattened.
      const down = SHORE + (SHORE - y) * 0.44;
      if (down > SHORE + 2) shine(c, tint === other ? second : paint, x + Math.sin(down * 0.4 + t * 2) * 2.2, down, head * 1.25, alpha * 0.34 * clamp((BOTTOM - down) / 40), 0.4);
    }
  }
  // Volleys of six to eight, in gold and one other colour, and a quiet moment after each.
  const VOLLEY = 7.4;
  function fireworks(t) {
    const now = Math.floor(t / VOLLEY);
    for (let v = Math.max(0, now - 1); v <= now; v++) {
      const many = 6 + Math.floor(some(v + 77) * 3), second = PAINT[(v * 2) % PAINT.length];
      for (let k = 0; k < many; k++) shell(v * 9 + k, v * VOLLEY + 0.5 + k * 0.46 + some(v * 9 + k) * 0.4, far, t, k, second);
    }
  }

  // ---- The star the kings follow, where the moon was, and the gold that falls from it.
  function guide(t) {
    const wide = span > 1000, x = wide ? 1150 : 905, y = wide ? 215 : 280, long = wide ? 118 : 88, swell = 1 + 0.06 * Math.sin(t * 0.8);
    const colour = COLOURS.star[day.matches ? 1 : 0], dx = 250, dy = -88;
    for (let i = 0; i < 40; i++) {
      const f = i / 40;
      shine(far, 'gold', x + dx * f, y + dy * f, 15 + 30 * f, 0.26 * (1 - f) ** 1.5, 0.8);
    }
    shine(far, 'star', x, y, 120 * swell, 0.55);
    shine(far, 'star', x, y, 46 * swell, 1);
    rays(far, x, y, long * swell, 0.95, colour);
    wake(far, 'star', x, SHORE, 34, 120, 0.5, t);
    for (let i = 0; i < 90; i++) {
      const age = (some(i) * 9 + t) % 9, a = some(i + 0.5), f = age / 9;
      shine(far, a > 0.85 ? 'star' : 'gold', x + (a - 0.5) * (30 + 300 * f) + Math.sin(age + i) * 5, y + 14 + f * 215, 3 + 4 * some(i + 0.2), (0.35 + 0.65 * Math.sin(age * 4 + i) ** 2) * Math.sin(Math.PI * f) * 0.85);
    }
  }

  // ---- What moves in the air the rest of the year (feasts-year.js).
  const air = feast.year && window.boreale_year.light({ feast, some, clamp, ease, shine, wake, veil, near, far, scene, day, SHORE, BOTTOM, TAU, view: () => ({ start, span, unit, sharp, names }) });

  // ---- The frame. In the drawing's units: `unit` pixels each, from `start`, `span` of them across.
  let unit = 1, start = 0, span = 1440, left = 0, above = 0, sharp = 1, limit = 1.75, names = [];
  function size() {
    const box = scene.getBoundingClientRect(), inner = drawing.getBoundingClientRect();
    unit = inner.height / 660;
    left = inner.left - box.left;
    above = inner.top - box.top;
    start = -left / unit;
    span = box.width / unit;
    sharp = Math.min(limit, devicePixelRatio || 1);
    for (const node of [front, back]) {
      if (!node) continue;
      node.width = Math.round(box.width * sharp);
      node.height = Math.round(node.offsetHeight * sharp);
    }
    // The names a site writes on its sky (boreale.dev's village): what rises goes out near them.
    names = [...document.querySelectorAll('.sky a > strong')].map((name) => name.getBoundingClientRect()).filter((one) => one.width)
      .map((one) => ({ x: ((one.left + one.right) / 2 - inner.left) / unit, y: ((one.top + one.bottom) / 2 - inner.top) / unit, w: one.width / unit / 2, h: one.height / unit / 2 }));
    if (flyer) { flyer.style.width = `${210 * unit * SCALE}px`; flyer.style.height = `${80 * unit * SCALE}px`; }
    for (const one of stands) one.found = false;
  }
  function clean(c) {
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.clearRect(0, 0, c.canvas.width, c.canvas.height);
    c.setTransform(unit * sharp, 0, 0, unit * sharp, left * sharp, c.canvas.height - 660 * unit * sharp);
    // Light adds to light; over the dawn it would only turn white.
    c.globalCompositeOperation = day.matches ? 'source-over' : 'lighter';
  }
  const still = () => (feast.fireworks ? 12.2 : feast.year && !flyer ? 9 : FIRST + ((span > 1000 ? 1150 : 850) - start + 170) / SPEED);
  function draw(t) {
    clean(near);
    if (far) {
      clean(far);
      moon(t);
      if (feast.fireworks) fireworks(t);
      if (feast.guide) guide(t);
      if (air) air.behind(t);
    }
    if (flyer) fly(t);
    pines(t);
    if (feast.lanterns) lanterns(t);
    near.globalCompositeOperation = 'source-over';
    if (feast.snow) snow(t);
    if (air) air.before(t);
  }

  let clock = 0, last = 0, request = 0, frames = 0, slow = 0, tired = false;
  function loop(now) {
    request = requestAnimationFrame(loop);
    const since = now - last;
    if (since < 1000 / 30 - 2) return;
    last = now;
    clock += Math.min(since, 100) / 1000;
    draw(clock);
    // A device that cannot follow: fewer pixels, then the still frame.
    frames += 1;
    if (since > 48) slow += 1;
    if (frames < 45) return;
    if (slow > 20) {
      limit *= 0.7;
      if (limit < 0.6) { tired = true; run(); draw(still()); } else size();
    }
    frames = slow = 0;
  }
  function run() {
    cancelAnimationFrame(request);
    if (less.matches) { draw(still()); return; }
    if (tired || !scene.classList.contains('live') || scene.classList.contains('held')) return;
    last = performance.now();
    frames = slow = 0;
    request = requestAnimationFrame(loop);
  }
  size();
  draw(less.matches ? still() : 0);
  run();
  // landscape.js says when the scene lives and when it is held.
  new MutationObserver(run).observe(scene, { attributes: true, attributeFilter: ['class'] });
  let resizing = 0;
  new ResizeObserver(() => {
    cancelAnimationFrame(resizing);
    resizing = requestAnimationFrame(() => { size(); draw(less.matches ? still() : clock); });
  }).observe(scene);
  less.addEventListener('change', () => { draw(less.matches ? still() : clock); run(); });
  day.addEventListener('change', () => draw(less.matches ? still() : clock));
  // For the tools that look at one moment.
  window.boreale_feast.at = (t) => { cancelAnimationFrame(request); clock = t; draw(t); };
})();
