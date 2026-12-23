// boreale-site (docs/reference.md, "The feasts"): the feasts from January to November,
// which feasts.js loads on their days before the drawings (feasts-art.js) and
// their light (feasts-light.js). Those two call what is here: `drawings(kit)`
// gives what stands on the shore, what the boat brings and who crosses the sky;
// `light(kit)` what moves in the air, each a function of the time.
'use strict';

window.boreale_year = {
  drawings({ n, some, glow, dot, line, shape, star, bulb, lights, GROUND }) {
    const lit = (x, y, r, kind = 'warm') => lights.push({ x, y, r, kind, at: null, turn: some(x * 1.7 + y) });
    const oval = (x, y, w, h, css) => `<ellipse cx="${n(x)}" cy="${n(y)}" rx="${n(w)}" ry="${n(h)}" class="${css}"/>`;
    const at = (x, y, html, size = 1, turn = 0) => `<g transform="translate(${n(x)} ${n(y)})${turn ? ` rotate(${n(turn)})` : ''}${size === 1 ? '' : ` scale(${n(size * 10) / 10})`}">${html}</g>`;
    // Along a rope that hangs between two points: where each of `many` things hangs.
    const rope = (x0, y0, x1, y1, sag, many) => Array.from({ length: many }, (_, i) => {
      const f = (i + 1) / (many + 1);
      return [x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + sag * 4 * f * (1 - f), i];
    });
    const cord = (x0, y0, x1, y1, sag, css = 'f-dark') => line(`M${n(x0)} ${n(y0)}Q${n((x0 + x1) / 2)} ${n((y0 + y1) / 2 + sag * 2)} ${n(x1)} ${n(y1)}`, 1, css);
    const post = (x, high, css = 'f-dark') => line(`M${x} ${GROUND + 2}V${GROUND - high}`, 2.4, css) + dot(x, GROUND - high, 2.2, 'f-gold');

    // ---- Small things, 0 their middle.
    const heart = (r, css) => shape(`M0 ${n(r * 0.95)}C${n(-r * 1.5)} ${n(-r * 0.1)} ${n(-r * 0.8)} ${n(-r * 1.15)} 0 ${n(-r * 0.42)}C${n(r * 0.8)} ${n(-r * 1.15)} ${n(r * 1.5)} ${n(-r * 0.1)} 0 ${n(r * 0.95)}Z`, css);
    const lantern = (r, css = 'f-red') => line(`M0 ${n(-r * 1.25)}V${n(-r * 0.8)}M0 ${n(r * 0.9)}V${n(r * 1.9)}`, r * 0.16, 'f-gold-line') + oval(0, 0, r, r * 0.84, css)
      + line(`M${n(-r * 0.42)} ${n(-r * 0.76)}Q${n(-r * 0.85)} 0 ${n(-r * 0.42)} ${n(r * 0.76)}M${n(r * 0.42)} ${n(-r * 0.76)}Q${n(r * 0.85)} 0 ${n(r * 0.42)} ${n(r * 0.76)}M0 ${n(-r * 0.8)}V${n(r * 0.8)}`, r * 0.07, 'f-gold-line')
      + shape(`M${n(-r * 0.45)} ${n(-r * 0.72)}h${n(r * 0.9)}v${n(-r * 0.2)}h${n(-r * 0.9)}zM${n(-r * 0.45)} ${n(r * 0.72)}h${n(r * 0.9)}v${n(r * 0.2)}h${n(-r * 0.9)}z`, 'f-gold');
    function flower(r, css, heartless, many = 5) {
      let d = '';
      for (let i = 0; i < many; i++) { const a = (i * Math.PI * 2) / many; d += bulb(Math.sin(a) * r * 0.62, -Math.cos(a) * r * 0.62, r * (many > 6 ? 0.36 : 0.5)); }
      return shape(d, css) + (heartless ? '' : dot(0, 0, r * 0.32, 'f-gold'));
    }
    const marigold = (r, css = 'f-orange') => flower(r, css, true, 9) + flower(r * 0.62, 'f-gold', true, 7) + dot(0, 0, r * 0.26, css);
    const leaf = (w, h, css = 'f-leaf') => shape(`M0 0Q${n(w)} ${n(-h * 0.45)} 0 ${n(-h)}Q${n(-w)} ${n(-h * 0.45)} 0 0Z`, css);
    function pumpkin(r, face) {
      return oval(-r * 0.56, 0, r * 0.52, r * 0.74, 'f-ember') + oval(r * 0.56, 0, r * 0.52, r * 0.74, 'f-ember') + oval(-r * 0.28, 0, r * 0.5, r * 0.8, 'f-orange') + oval(r * 0.28, 0, r * 0.5, r * 0.8, 'f-orange')
        + oval(0, 0, r * 0.36, r * 0.82, 'f-orange') + line(`M${n(-r * 0.36)} ${n(-r * 0.66)}Q${n(-r * 0.68)} 0 ${n(-r * 0.36)} ${n(r * 0.68)}M${n(r * 0.36)} ${n(-r * 0.66)}Q${n(r * 0.68)} 0 ${n(r * 0.36)} ${n(r * 0.68)}`, r * 0.05, 'f-ember-line')
        + shape(`M${n(-r * 0.1)} ${n(-r * 0.74)}q0 ${n(-r * 0.3)} ${n(-r * 0.16)} ${n(-r * 0.42)}l${n(r * 0.24)} ${n(-r * 0.06)}q${n(r * 0.06)} ${n(r * 0.2)} ${n(r * 0.12)} ${n(r * 0.48)}z`, 'f-leaf')
        + (face ? shape(face === 1
          ? `M${n(-r * 0.58)} ${n(-r * 0.12)}l${n(r * 0.2)} ${n(-r * 0.28)} ${n(r * 0.18)} ${n(r * 0.28)}zM${n(r * 0.58)} ${n(-r * 0.12)}l${n(-r * 0.2)} ${n(-r * 0.28)} ${n(-r * 0.18)} ${n(r * 0.28)}zM${n(-r * 0.62)} ${n(r * 0.14)}q${n(r * 0.62)} ${n(r * 0.24)} ${n(r * 1.24)} 0q${n(-r * 0.1)} ${n(r * 0.4)} ${n(-r * 0.36)} ${n(r * 0.42)}l${n(-r * 0.04)} ${n(-r * 0.14)}h${n(-r * 0.16)}l${n(-r * 0.02)} ${n(r * 0.2)}q${n(-r * 0.5)} ${n(r * 0.04)} ${n(-r * 0.66)} ${n(-r * 0.48)}z`
          : `M${n(-r * 0.56)} ${n(-r * 0.3)}q${n(r * 0.3)} 0 ${n(r * 0.4)} ${n(r * 0.24)}q${n(-r * 0.32)} ${n(r * 0.12)} ${n(-r * 0.4)} ${n(-r * 0.24)}zM${n(r * 0.56)} ${n(-r * 0.3)}q${n(-r * 0.3)} 0 ${n(-r * 0.4)} ${n(r * 0.24)}q${n(r * 0.32)} ${n(r * 0.12)} ${n(r * 0.4)} ${n(-r * 0.24)}zM${n(-r * 0.56)} ${n(r * 0.2)}l${n(r * 0.18)} ${n(r * 0.12)} ${n(r * 0.18)}${n(-r * 0.1)} ${n(r * 0.2)} ${n(r * 0.12)} ${n(r * 0.2)}${n(-r * 0.12)} ${n(r * 0.18)} ${n(r * 0.1)} ${n(r * 0.18)}${n(-r * 0.12)}q${n(-r * 0.12)} ${n(r * 0.42)} ${n(-r * 0.56)} ${n(r * 0.42)}t${n(-r * 0.56)}${n(-r * 0.42)}z`, 'f-warm') : '');
    }
    // A carp of cloth, its mouth at 0, swimming to the right in the wind.
    const carp = (w, css) => shape(`M0${n(-w * 0.13)}Q${n(w * 0.3)}${n(-w * 0.19)} ${n(w * 0.62)}${n(-w * 0.07)}Q${n(w * 0.78)}${n(-w * 0.03)} ${n(w)}${n(-w * 0.17)}Q${n(w * 0.9)} 0 ${n(w * 0.98)} ${n(w * 0.16)}Q${n(w * 0.8)} ${n(w * 0.05)} ${n(w * 0.62)} ${n(w * 0.09)}Q${n(w * 0.3)} ${n(w * 0.17)} 0 ${n(w * 0.13)}Z`, css)
      + shape(`M0${n(-w * 0.13)}Q${n(w * 0.08)}${n(-w * 0.15)} ${n(w * 0.2)}${n(-w * 0.155)}Q${n(w * 0.25)} 0 ${n(w * 0.2)} ${n(w * 0.145)}Q${n(w * 0.08)} ${n(w * 0.15)} 0 ${n(w * 0.13)}Z`, 'f-rice') + dot(w * 0.1, -w * 0.045, w * 0.042, 'f-shade') + dot(w * 0.095, -w * 0.05, w * 0.014, 'f-snow')
      + line([0.32, 0.44, 0.56].map((f) => `M${n(w * f)}${n(-w * (0.13 - f * 0.08))}q${n(w * 0.07)} ${n(w * 0.1)} 0 ${n(w * (0.24 - f * 0.12))}`).join(''), w * 0.024, 'f-rice-line');

    // ---- Trees in flower, or in their autumn: clouds of petals on dark branches.
    function tree(x, high, one, two, lean = 1) {
      const y = GROUND + 2, tones = ['', '', '', ''];
      // Five boughs, each a cloud: the shade under, the colour, the light on top.
      [[-0.3, 0.62, 0.2], [0.32, 0.6, 0.19], [-0.13, 0.8, 0.21], [0.17, 0.82, 0.2], [0.02, 0.62, 0.17]].forEach(([dx, up, r], b) => {
        const cx = x + lean * dx * high * 1.06, cy = y - up * high;
        for (let i = 0; i < 46; i++) {
          const a = some(i * 1.9 + b * 57 + x) * Math.PI * 2, d = Math.sqrt(some(i * 3.1 + b * 13 + x)), px = cx + Math.cos(a) * d * r * high * 1.18, py = cy + Math.sin(a) * d * r * high * 0.82, size = high * (0.017 + 0.019 * some(i * 7 + b));
          const high0 = Math.sin(a) * d;
          tones[high0 > 0.28 ? 0 : high0 > -0.3 ? 1 : 2] += bulb(px, py, size * (high0 > 0.28 ? 1.35 : 1.15));
          if (i % 9 === 0) tones[3] += bulb(px, py, high * 0.007);
        }
      });
      return glow(x, y - high * 0.6, high * 0.8) + shape(tones[0], `${two} f-under`)
        + line(`M${x} ${y}q${n(lean * high * 0.05)}${n(-high * 0.2)} 0${n(-high * 0.36)}`, high * 0.05) + line(`M${x} ${n(y - high * 0.32)}q${n(-high * 0.04)}${n(-high * 0.14)} ${n(-high * 0.26)}${n(-high * 0.3)}M${x} ${n(y - high * 0.34)}q${n(high * 0.05)}${n(-high * 0.16)} ${n(high * 0.25)}${n(-high * 0.3)}M${x} ${n(y - high * 0.34)}q0${n(-high * 0.2)} ${n(-lean * high * 0.06)}${n(-high * 0.42)}M${x} ${n(y - high * 0.4)}q${n(lean * high * 0.03)}${n(-high * 0.2)} ${n(lean * high * 0.13)}${n(-high * 0.4)}`, high * 0.02)
        + shape(tones[1], two) + shape(tones[2], one) + shape(tones[3], 'f-snow');
    }
    const orchard = (one, two) => (x, right) => {
      const m = (dx) => (right ? x + 196 - dx : x + dx), lean = right ? -1 : 1;
      return tree(m(158), 74, one, two, lean) + tree(m(28), 108, one, two, lean) + tree(m(98), 132, one, two, lean);
    };

    // ---- Houses with curved roofs: a wall, a roof, warm windows.
    function eaves(x, w, h, roof, tile = 'f-far', wall = 'f-far') {
      const y = GROUND + 2, top = y - h;
      let panes = '';
      const many = Math.max(2, Math.round(w / 13));
      for (let i = 0; i < many; i++) { const px = x - w / 2 + (w * (i + 0.5)) / many; panes += `M${n(px - 3)} ${n(top + h * 0.3)}h6v${n(h * 0.42)}h-6z`; lit(px, top + h * 0.5, 11); }
      return shape(`M${n(x - w / 2)} ${y}V${n(top)}h${w}V${y}z`, wall) + shape(panes, 's-window')
        + shape(`M${n(x - w / 2 - 11)} ${n(top - 2)}Q${n(x - w * 0.34)} ${n(top - roof * 0.36)} ${n(x - w * 0.26)} ${n(top - roof)}H${n(x + w * 0.26)}Q${n(x + w * 0.34)} ${n(top - roof * 0.36)} ${n(x + w / 2 + 11)} ${n(top - 2)}Q${x} ${n(top + 4.5)} ${n(x - w / 2 - 11)} ${n(top - 2)}Z`, tile)
        + line(`M${n(x - w / 2 - 11)} ${n(top - 2)}Q${x} ${n(top + 4.5)} ${n(x + w / 2 + 11)} ${n(top - 2)}M${n(x - w * 0.26)} ${n(top - roof)}H${n(x + w * 0.26)}`, 1.3, 'f-gold-line');
    }
    function hung(x0, y0, x1, y1, sag, many, r, css) {
      return cord(x0, y0, x1, y1, sag, 'f-gold-line') + rope(x0, y0, x1, y1, sag, many).map(([x, y, i]) => { lit(x, y + r * 1.25, r * 3.6, css === 'f-red' ? 'red' : 'warm'); return at(x, y + r * 1.25, lantern(r, Array.isArray(css) ? css[i % css.length] : css)); }).join('');
    }
    function gate(x) {
      const c = x + 98, y = GROUND;
      return glow(c, y - 40, 150) + eaves(x + 22, 40, 24, 13) + eaves(x + 174, 40, 24, 13)
        + shape(`M${c - 44} ${y + 2}v-66h7v66zM${c + 37} ${y + 2}v-66h7v66zM${c - 20} ${y + 2}v-84h6v84zM${c + 14} ${y + 2}v-84h6v84z`, 'f-red') + shape(`M${c - 50} ${y - 58}h100v7h-100zM${c - 24} ${y - 78}h48v14h-48z`, 'f-red')
        + shape(`M${c - 15} ${y - 76}h30v10h-30z`, 'f-gold')
        + [[-38, -62, 24], [38, -62, 24], [0, -82, 36]].map(([dx, dy, w]) => shape(`M${c + dx - w} ${y + dy}Q${n(c + dx - w * 0.6)} ${y + dy - 5} ${n(c + dx - w * 0.5)} ${y + dy - 13}h${w}Q${n(c + dx + w * 0.6)} ${y + dy - 5} ${c + dx + w} ${y + dy}Q${c + dx} ${y + dy + 5} ${c + dx - w} ${y + dy}Z`, 'f-shade') + line(`M${c + dx - w} ${y + dy}Q${c + dx} ${y + dy + 5} ${c + dx + w} ${y + dy}`, 1.4, 'f-gold-line')).join('')
        + hung(x - 14, y - 58, c - 47, y - 56, 7, 3, 6, 'f-red') + hung(c + 47, y - 56, x + 212, y - 58, 7, 3, 6, 'f-red') + hung(c - 14, y - 60, c + 14, y - 60, 0, 1, 8, 'f-red')
        + post(x - 14, 60) + post(x + 212, 60);
    }
    const hanok = (x) => glow(x + 98, GROUND - 20, 140) + eaves(x + 34, 58, 20, 17, 'f-far', 'f-crust') + eaves(x + 160, 58, 20, 17, 'f-far', 'f-crust') + eaves(x + 97, 50, 30, 20, 'f-far', 'f-crust')
      + hung(x - 8, GROUND - 56, x + 72, GROUND - 60, 7, 4, 5.4, ['f-red', 'f-blue']) + hung(x + 122, GROUND - 60, x + 204, GROUND - 56, 7, 4, 5.4, ['f-blue', 'f-red']) + post(x - 8, 58) + post(x + 204, 58);

    // ---- A fair by the water: flags or lamps between posts, and a fire where there is one.
    function flags(x0, y0, x1, y1, sag, many, colours) {
      return cord(x0, y0, x1, y1, sag) + rope(x0, y0, x1, y1, sag, many).map(([x, y, i]) => shape(`M${n(x - 4.6)} ${n(y)}h9.2l-4.6 10z`, colours[i % colours.length])).join('');
    }
    function lamps(x0, y0, x1, y1, sag, many, colours) {
      return cord(x0, y0, x1, y1, sag) + rope(x0, y0, x1, y1, sag, many).map(([x, y, i]) => { const kind = colours[i % colours.length]; lit(x, y + 3, 15, kind === 'green' ? 'teal' : kind); return dot(x, y + 3, 2.1, kind === 'warm' ? 'f-warm' : `f-${kind}`); }).join('');
    }
    const pyre = (x) => glow(x, GROUND - 22, 110) + line(`M${x - 20} ${GROUND + 1}L${x + 7} ${GROUND - 26}M${x + 20} ${GROUND + 1}L${x - 7} ${GROUND - 26}M${x - 11} ${GROUND + 1}L${x + 3} ${GROUND - 30}M${x + 11} ${GROUND + 1}L${x - 3} ${GROUND - 30}M${x - 21} ${GROUND}H${x + 21}`, 4.4, 'f-crust-line');
    const dancer = (x, side, css) => at(x, GROUND + 1, dot(0, -27, 3.4, 'f-dark-fill') + shape('M-3-23h6l2 11 4 9h-18l4-9z', css) + line(`M-3-21l-8-7M3-21l8-7M-3-3l-2 4M3-3l${side * 5} 1`, 2));
    const fair = (x) => pyre(x + 98) + post(x - 6, 62) + post(x + 54, 74) + post(x + 142, 74) + post(x + 202, 62)
      + flags(x - 6, GROUND - 60, x + 54, GROUND - 72, 6, 6, ['f-red', 'f-gold', 'f-teal']) + flags(x + 54, GROUND - 72, x + 142, GROUND - 72, 7, 9, ['f-gold', 'f-teal', 'f-red']) + flags(x + 142, GROUND - 72, x + 202, GROUND - 60, 6, 6, ['f-red', 'f-gold', 'f-teal'])
      + dancer(x + 38, 1, 'f-red') + dancer(x + 57, -1, 'f-shade') + dancer(x + 140, 1, 'f-shade') + dancer(x + 159, -1, 'f-teal');
    const party = (...colours) => (x) => post(x - 6, 58) + post(x + 62, 82) + post(x + 134, 82) + post(x + 202, 58)
      + lamps(x - 6, GROUND - 56, x + 62, GROUND - 80, 8, 7, colours) + lamps(x + 62, GROUND - 80, x + 134, GROUND - 80, 9, 7, colours) + lamps(x + 134, GROUND - 80, x + 202, GROUND - 56, 8, 7, colours)
      + lamps(x + 62, GROUND - 56, x + 134, GROUND - 56, 9, 7, colours) + glow(x + 98, GROUND - 40, 130);

    // ---- Halloween's field: a bare tree, a crooked fence, lit pumpkins.
    function field(x, right) {
      const m = (dx) => (right ? x + 196 - dx : x + dx), s = right ? -1 : 1, y = GROUND + 2, trunk = m(46);
      const branch = (d, w) => `<g transform="translate(${trunk} ${y}) scale(${s} 1)">${line(d, w)}</g>`;
      let out = glow(x + 98, GROUND - 14, 130) + `<g transform="translate(${trunk} ${y}) scale(${s} 1)">${shape('M-7 0Q-6-24-1-44Q2-66-3-94Q8-72 8-50Q3-24 9 0Z')}</g>` + branch('M2-44Q-18-58-22-82M2-52Q22-62 30-88M1-70Q-10-84-8-104M3-62Q14-82 12-108', 3.2) + branch('M-19-74Q-32-80-38-78M-22-84l-7-13M27-80Q42-84 48-80M30-88l8-13M13-96l10-9M-8-98l-9-8', 1.7);
      for (let i = 0; i < 9; i++) { const px = m(84 + i * 14); out += line(`M${px} ${y}l${n((some(i) - 0.5) * 5)}${n(-15 - some(i + 4) * 5)}`, 3); }
      out += line(`M${m(80)} ${y - 6}L${m(200)} ${y - 8}M${m(80)} ${y - 13}L${m(200)} ${y - 12}`, 1.8);
      [[14, 12, 1], [74, 15, 2], [102, 9, 1], [134, 13, 1], [160, 8, 2], [184, 11, 1]].forEach(([dx, r, face]) => { out += at(m(dx), GROUND + 2 - r * 0.76, pumpkin(r, face)); lit(m(dx), GROUND + 2 - r * 0.7, r * 2.4); });
      return out;
    }

    // ---- The Day of the Dead: an arch of marigolds, cut paper overhead, candles all along.
    const PAPERS = ['f-rose', 'f-teal', 'f-orange', 'f-violet', 'f-blue'];
    function papers(x0, y0, x1, y1, sag, many) {
      return cord(x0, y0, x1, y1, sag) + rope(x0, y0, x1, y1, sag, many).map(([x, y, i]) => at(x, y, `<path class="${PAPERS[i % 5]}" fill-rule="evenodd" d="M-6.5 0h13v10l-2.2 2.4-2.2-2.4-2.2 2.4-2.2-2.4-2.2 2.4-2-2.4zM-2.8 5a2.8 2.6 0 1 0 5.6 0a2.8 2.6 0 1 0-5.6 0zM-5.2 1.6h1.6v1.6h-1.6zM3.6 1.6h1.6v1.6h-1.6z"/>`)).join('');
    }
    const candle = (x, h) => { lit(x, GROUND - h - 4, 17); return shape(`M${n(x - 2)} ${GROUND + 2}v${-h}h4v${h}z`, 'f-rice') + shape(`M${n(x)} ${GROUND - h - 7}q3.4 4.6 0 7q-3.4-2.4 0-7z`, 'f-warm'); };
    function ofrenda(x) {
      const c = x + 98;
      let arch = '';
      for (let i = 0; i <= 20; i++) { const a = Math.PI * (i / 20); arch += at(c - Math.cos(a) * 36, GROUND - 16 - Math.sin(a) * 62, marigold(6.6 + 1.6 * some(i), i % 3 ? 'f-orange' : 'f-gold')); }
      for (const side of [-1, 1]) arch += at(c + side * 36, GROUND - 6, marigold(7.4));
      return glow(c, GROUND - 40, 140) + post(x - 10, 74) + post(c - 50, 84) + post(c + 50, 84) + post(x + 206, 74)
        + papers(x - 10, GROUND - 72, c - 50, GROUND - 82, 6, 4) + papers(c + 50, GROUND - 82, x + 206, GROUND - 72, 6, 4)
        + shape(`M${c - 24} ${GROUND + 2}v-12h48v12zM${c - 16} ${GROUND - 10}v-12h32v12z`, 'f-violet') + at(c, GROUND - 32, skull(10)) + arch
        + [6, 22, 38, 158, 174, 190].map((dx, i) => candle(x + dx, 9 + some(i) * 8)).join('') + [14, 30, 166, 182].map((dx, i) => at(x + dx, GROUND - 2, marigold(5.6, i % 2 ? 'f-orange' : 'f-gold'))).join('') + candle(c - 20, 24) + candle(c + 20, 24);
    }
    const skull = (r) => shape(`M${n(-r)} ${n(-r * 0.1)}a${r} ${n(r * 0.96)} 0 0 1 ${n(r * 2)} 0q0 ${n(r * 0.52)}${n(-r * 0.42)} ${n(r * 0.62)}v${n(r * 0.42)}q${n(-r * 0.58)} ${n(r * 0.2)}${n(-r * 1.16)} 0v${n(-r * 0.42)}q${n(-r * 0.42)}${n(-r * 0.1)}${n(-r * 0.42)}${n(-r * 0.62)}z`, 'f-rice')
      + at(-r * 0.42, r * 0.04, flower(r * 0.38, 'f-rose', true, 6) + dot(0, 0, r * 0.19, 'f-shade')) + at(r * 0.42, r * 0.04, flower(r * 0.38, 'f-teal', true, 6) + dot(0, 0, r * 0.19, 'f-shade'))
      + at(0, -r * 0.62, flower(r * 0.24, 'f-orange')) + shape(`M0 ${n(r * 0.24)}l${n(r * 0.13)} ${n(r * 0.22)}h${n(-r * 0.26)}z`, 'f-shade') + line(`M${n(-r * 0.42)} ${n(r * 0.66)}h${n(r * 0.84)}M${n(-r * 0.2)} ${n(r * 0.56)}v${n(r * 0.2)}M0 ${n(r * 0.56)}v${n(r * 0.22)}M${n(r * 0.2)} ${n(r * 0.56)}v${n(r * 0.2)}`, r * 0.07, 'f-shade-line');

    // ---- Tanabata: bamboo that bends under the wishes.
    const STRIPS = ['f-red', 'f-gold', 'f-teal', 'f-violet', 'f-rose', 'f-blue'];
    function wishes(x, y, high, side) {
      const tip = (f) => [x + side * high * 0.42 * f * f, y - high * (f - 0.16 * f * f * f)];
      let out = '', strips = '';
      for (let i = 0; i < 11; i++) {
        const f = 0.36 + i * 0.062, [px, py] = tip(f), s = i % 2 ? 1 : -1, reach = high * (0.21 - f * 0.1), ex = px + s * reach, ey = py + high * 0.03;
        out += line(`M${n(px)} ${n(py)}Q${n(px + s * reach * 0.6)} ${n(py - high * 0.05)} ${n(ex)} ${n(ey)}`, 1.2, 'f-fir-line');
        for (const [g, turn] of [[0.5, 118], [0.76, 146], [1, 168]]) out += at(px + s * reach * g, py + (ey - py) * g - high * 0.025 * Math.sin(Math.PI * g), leaf(high * 0.024, high * 0.12), 1, s * turn);
        if (i < 10) strips += at(ex - s * 2, ey + 1, line('M0-2v3', 0.7, 'f-gold-line') + shape(`M-1.9 1h3.8v${n(high * 0.1 + 3)}h-3.8z`, STRIPS[i % 6]));
      }
      const [a, b] = tip(0.55), [c, d] = tip(1);
      return line(`M${x} ${y}Q${n(a - side * high * 0.08)} ${n(b)} ${n(c)} ${n(d)}`, high * 0.026, 'f-leaf-line') + out + strips;
    }
    const grove = (x, right) => { const m = (dx) => (right ? x + 196 - dx : x + dx), s = right ? -1 : 1; lit(m(80), GROUND - 60, 60); return glow(x + 98, GROUND - 50, 130) + wishes(m(10), GROUND + 2, 104, s) + wishes(m(66), GROUND + 2, 138, s) + wishes(m(136), GROUND + 2, 96, s); };

    // ---- Children's Day: streamers and carps on a tall pole; feasts-year.js's light makes them swim where it can.
    function mast(x, y, high, w) {
      return line(`M${x} ${y}V${y - high}`, w * 0.055, 'f-crust-line') + star(x, y - high - w * 0.06, w * 0.1)
        + `<g class="f-wind">${at(x + 1, y - high + w * 0.14, line(`M0 0q${n(w * 0.3)}-5 ${n(w * 0.55)} 0t${n(w * 0.55)}-2`, w * 0.05, 'f-red-line') + line(`M0 ${n(w * 0.06)}q${n(w * 0.3)}-5 ${n(w * 0.5)} 0t${n(w * 0.5)}-2`, w * 0.05, 'f-teal-line'))}`
        + at(x + 1, y - high + w * 0.42, carp(w, 'f-shade')) + at(x + 1, y - high + w * 0.76, carp(w * 0.86, 'f-red')) + at(x + 1, y - high + w * 1.06, carp(w * 0.7, 'f-blue')) + '</g>';
    }
    const poles = (x, right) => glow(x + 98, GROUND - 60, 130) + eaves(x + (right ? 40 : 156), 52, 22, 16) + mast(x + (right ? 84 : 6), GROUND + 2, 130, 74) + mast(x + (right ? 170 : 98), GROUND + 2, 92, 46);

    // ---- Saint Martin: children walk behind their lanterns.
    function walk(x) {
      const kinds = ['sun', 'moon', 'star', 'round', 'sun', 'star'];
      return glow(x + 98, GROUND - 20, 130) + kinds.map((kind, i) => {
        const cx = x + 6 + i * 35, h = 0.8 + some(i + 3) * 0.34, coat = ['f-red', 'f-teal', 'f-violet', 'f-blue'][i % 4];
        lit(cx + 15 * h, GROUND + 2 - 38 * h, 26);
        const lamp = kind === 'star' ? star(15, -38, 7.6) : kind === 'moon' ? shape('M17-46a8 8 0 1 0 5 13a7 7 0 0 1-5-13z', 'f-gold') : kind === 'sun' ? dot(15, -38, 5, 'f-gold') + line([0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = (k * Math.PI) / 4; return `M${n(15 + Math.cos(a) * 6.6)} ${n(-38 + Math.sin(a) * 6.6)}L${n(15 + Math.cos(a) * 9)} ${n(-38 + Math.sin(a) * 9)}`; }).join(''), 1.4, 'f-gold-line') : at(15, -38, lantern(5.6, 'f-orange'));
        return at(cx, GROUND + 2, line('M5-15L13-48M15-48V-44', 1.2) + shape('M-6-3q0-17 6-18t7 18z', coat) + dot(0, -24, 4.4, 'f-skin') + shape('M-4.8-24.5q0-6 4.8-6t4.8 6z', coat) + dot(0, -31, 1.6, 'f-snow') + line('M-3-3l-2 4M3-3l3 3.6M2-16l5-1', 2.3) + lamp, h);
      }).join('');
    }

    // ---- What the boat brings (feasts-art.js draws it): 0 the water's line, -10 its floor.
    const basket = (x, w, h) => shape(`M${n(x - w / 2)}${-10 - h}h${w}l${n(-w * 0.12)} ${h}h${n(-w * 0.76)}z`, 'f-crust') + line(`M${n(x - w / 2)}${n(-10 - h * 0.62)}h${w}M${n(x - w * 0.46)}${n(-10 - h * 0.26)}h${n(w * 0.92)}`, 1.3, 'f-gold-line');
    const rose = (r, css = 'f-red') => dot(0, 0, r, css) + line(`M${n(-r * 0.45)} ${n(-r * 0.1)}a${n(r * 0.46)} ${n(r * 0.46)} 0 1 1 ${n(r * 0.8)} ${n(r * 0.3)}M${n(-r * 0.7)} ${n(r * 0.34)}q${n(r * 0.7)} ${n(r * 0.6)} ${n(r * 1.36)} ${n(-r * 0.2)}`, r * 0.17, 'f-wine-line');
    function kumquat() {
      let leaves = '', fruit = '';
      for (let i = 0; i < 40; i++) { const a = some(i + 8) * 6.28, r = Math.sqrt(some(i + 60)); leaves += bulb(-14 + Math.cos(a) * r * 21, -52 + Math.sin(a) * r * 21, 5 + some(i) * 2); }
      for (let i = 0; i < 19; i++) { const a = i * 2.4, r = Math.sqrt((i + 0.5) / 19); fruit += at(-14 + Math.cos(a) * r * 22, -52 + Math.sin(a) * r * 22, dot(0, 0, 3.1, 'f-orange') + dot(-0.9, -1, 0.9, 'f-glint')); }
      return glow(-14, -48, 64) + line('M-14-14V-40', 3, 'f-crust-line') + shape(leaves, 'f-leaf') + fruit + shape('M-29-26h30l-5 16h-20z', 'f-red') + shape('M-31-29h34v5h-34z', 'f-gold') + at(-14, -17.5, shape('M0-5l5 5-5 5-5-5z', 'f-gold'))
        + line('M20-10V-80q0-6 6-6h6', 2, 'f-crust-line') + at(32, -72, lantern(9)) + at(20, -52, lantern(6.4)) + [[-30, -40], [2, -38]].map(([x, y]) => at(x, y, shape('M-3 0h6v9h-6z', 'f-red') + dot(0, 3, 1.3, 'f-gold'))).join('');
    }
    function pouch() {
      return glow(-6, -40, 62) + shape('M-34-34q-14 24 26 24t26-24q-4-12-18-15h-16q-14 3-18 15z', 'f-red') + shape('M-24-60q8 4 16 0q8 4 16 0l-7 13h-18z', 'f-red') + line('M-20-47q12 4 24 0', 3, 'f-gold-line') + at(-8, -29, flower(9, 'f-gold', true, 5) + dot(0, 0, 3.2, 'f-rose'))
        + line('M4-47q14 2 12 16M4-47q8 6 5 17', 1.6, 'f-gold-line') + shape('M14-31h4l1 9h-6zM7-30h4l1 9h-6z', 'f-gold') + [[28, -14, -12], [34, -14, 8], [40, -14, 0]].map(([x, y, r]) => at(x, y, shape('M-2.4 4v-24q2.4-3 4.8 0v24z', 'f-crust') + line('M-1.5-12l3 3M1.5-12l-3 3M-1.5-4l3 3M1.5-4l-3 3', 0.8, 'f-shade-line'), 1, r)).join('')
        + shape('M-52-10h16l-2-7h-12z', 'f-rice') + [[-48, -19], [-40, -19], [-44, -24]].map(([x, y]) => dot(x, y, 3.8, 'f-orange')).join('');
    }
    function roses() {
      let out = '';
      for (let i = 0; i < 15; i++) { const a = i * 2.4, r = Math.sqrt((i + 0.4) / 15); out += at(-16 + Math.cos(a) * r * 23, -44 + Math.sin(a) * r * 14, rose(6.2, i % 4 === 1 ? 'f-rose' : 'f-red')); }
      return glow(-12, -46, 64) + [-40, -30, 2, 10].map((x, i) => at(x, -36, leaf(5, 15), 1, (i - 1.5) * 38)).join('') + out + basket(-16, 40, 22) + at(-16, -22, heart(6, 'f-rose'))
        + line('M24-12Q20-40 25-60M27-12Q36-36 38-48', 0.9, 'f-gold-line') + at(24, -72, heart(13, 'f-red') + dot(-5, -5, 2.4, 'f-glint')) + at(40, -56, heart(9, 'f-rose') + dot(-3, -3, 1.7, 'f-glint'));
    }
    function jack() {
      return glow(-8, -36, 74) + at(-10, -33, pumpkin(27, 1)) + at(28, -19, pumpkin(12, 2)) + at(-46, -17, pumpkin(9, 0))
        + shape('M-36-55q26 8 50 0q-3-4-12-5l-7-30q-1-5-9-3q3 1 2 5l-15 28q-8 1-9 5z', 'f-plum') + line('M-27-60q17 4 31 0', 3.4, 'f-orange-line')
        + at(32, -29, shape('M-5 0q-2-9 3-12l-1-5 3 2h3l3-2-1 6q-2 3-4 3q5 3 4 8z', 'f-dark-fill') + dot(1.5, -11.6, 0.7, 'f-warm') + dot(4.3, -11.6, 0.7, 'f-warm') + line('M-5-1q-7-2-4-9', 1.8));
    }
    function altar() {
      let arch = '';
      for (let i = 0; i <= 16; i++) { const a = Math.PI * (i / 16); arch += at(-8 - Math.cos(a) * 33, -26 - Math.sin(a) * 46, marigold(6.2 + some(i) * 1.4, i % 3 ? 'f-orange' : 'f-gold')); }
      const flame = (x, y) => shape(`M${x - 1.8} ${y}v11h3.6v-11z`, 'f-rice') + `<g class="s-flame">${glow(x, y - 4, 16)}${shape(`M${x} ${y - 7}q3.2 4.4 0 6.6q-3.2-2.2 0-6.6z`, 'f-warm')}</g>`;
      return glow(-8, -44, 70) + shape('M-38-10v-10h60v10zM-28-20v-10h40v10z', 'f-violet') + line('M-38-20h60M-28-30h40', 1.5, 'f-rose-line') + arch + at(-8, -42, skull(11.5)) + flame(-24, -41) + flame(8, -41) + flame(-33, -31) + flame(17, -31)
        + at(34, -15, shape('M-9 5q0-10 9-10t9 10z', 'f-crust') + line('M-6 0L6 3M6 0L-6 3', 1.8, 'f-rice-line')) + at(-46, -15, marigold(6)) + at(-39, -12, marigold(5, 'f-gold'));
    }
    function crepes() {
      return glow(-10, -40, 62) + shape('M-46-10v-14h34v14z', 'f-dark-fill') + dot(-37, -17, 1.8, 'f-gold') + dot(-29, -17, 1.8, 'f-gold') + dot(-21, -17, 1.8, 'f-gold') + `<g class="s-flame">${shape('M-36-25q2-6 4 0q2-6 4 0q2-6 4 0z', 'f-orange')}</g>` + shape('M-48-32h38q-2 5-6 5h-26q-4 0-6-5z', 'f-shade') + line('M-10-31L8-36', 3.4)
        + `<g class="f-flip">${oval(-29, -58, 17, 4.6, 'f-crepe')}${line('M-42-59q13-4 26 0', 1, 'f-crust-line')}</g>`
        + shape('M8-12h36l3-3h-42z', 'f-snow') + [0, 1, 2, 3, 4, 5].map((i) => oval(26 + (some(i) - 0.5) * 3, -17 - i * 2.8, 16 - i * 0.4, 2.4, i % 2 ? 'f-crust' : 'f-crepe')).join('') + shape('M20-34q6-4 12 0q2 3-1 7q-1 3-2 0q-2-3-5-1q-5 0-4-6z', 'f-orange');
    }
    function mask() {
      const plume = (x, y, turn, css, h = 34) => at(x, y, leaf(9, h, css) + line(`M0 0V${-h + 3}`, 0.8, 'f-glint-line'), 1, turn);
      return glow(-6, -46, 72) + plume(-24, -52, -38, 'f-violet') + plume(12, -52, 38, 'f-violet') + plume(-17, -54, -20, 'f-teal', 38) + plume(5, -54, 20, 'f-teal', 38) + plume(-6, -55, 0, 'f-red', 40)
        + shape('M-40-52q14-8 26-3q5 2 8 6q3-4 8-6q12-5 26 3q3 22-12 27q-14 3-22-10q-8 13-22 10q-15-5-12-27z', 'f-gold') + shape('M-32-44q9-6 19 2q-4 9-12 8q-6-2-7-10zM20-44q-9-6-19 2q4 9 12 8q6-2 7-10z', 'f-dark-fill') + line('M-36-49q12-6 22-2q5 2 8 6q3-4 8-6q10-4 22 2', 1.4, 'f-red-line')
        + at(-6, -51, dot(0, 0, 3.8, 'f-red') + dot(-1.2, -1.2, 1.1, 'f-glint')) + [-37, 25].map((x) => dot(x, -36, 1.8, 'f-red')).join('') + line('M-24-26V-10M12-26V-10', 1.6, 'f-crust-line') + shape('M-44-10q8-9 18-5q8-7 18-2q10-6 18 0q10-3 14 7z', 'f-violet') + [[-34, 'f-red'], [-14, 'f-teal'], [6, 'f-rose'], [22, 'f-gold']].map(([x, css]) => dot(x, -15, 2, css)).join('');
    }
    const clover = (r, css = 'f-leaf') => `${line(`M0 0q${n(r * 0.1)} ${n(r * 0.7)} ${n(-r * 0.2)} ${n(r * 1.3)}`, r * 0.18, 'f-leaf-line')}${[0, 120, 240].map((a) => at(0, 0, at(0, -r * 0.62, heart(r * 0.52, css), 1, 180), 1, a)).join('')}`;
    function pot() {
      let coins = '';
      for (let i = 0; i < 17; i++) coins += oval(-12 + (some(i + 4) - 0.5) * 44 * (1 - Math.floor(i / 7) * 0.28), -46 - Math.floor(i / 7) * 5 - some(i) * 2, 5.4, 3.4, i % 3 ? 'f-gold' : 'f-warm');
      return glow(-12, -46, 74) + coins + shape('M-40-42q-4 32 14 32h28q18 0 14-32z', 'f-dark-fill') + shape('M-43-45h62q2 5-2 5h-58q-4 0-2-5z', 'f-shade') + at(-12, -27, clover(8.5)) + dot(30, -13, 3.4, 'f-gold') + dot(37, -12.5, 2.8, 'f-warm')
        + at(-12, -61, shape('M-20 3q20 6 40 0l1-3h-42z', 'f-leaf') + shape('M-13 0l-2-20q15-4 30 0l-2 20q-13 4-26 0z', 'f-leaf') + shape('M-13.6-6q13.6 4 27.2 0l.6 6q-14 4-28.4 0z', 'f-dark-fill') + shape('M-4-5h8v6h-8zM-2-3v2.2h4v-2.2z', 'f-gold'), 0.8, -10);
    }
    function egg(r, css, two, turn = 0, kind = 0) {
      const d = `M0 ${n(-r * 1.32)}C${n(r * 0.78)} ${n(-r * 1.32)} ${n(r)} ${n(-r * 0.2)} ${n(r)} ${n(r * 0.14)}A${r} ${n(r * 0.94)} 0 0 1 ${-r} ${n(r * 0.14)}C${-r} ${n(-r * 0.2)} ${n(-r * 0.78)} ${n(-r * 1.32)} 0 ${n(-r * 1.32)}Z`;
      const band = kind ? line(`M${n(-r * 0.9)} ${n(-r * 0.2)}l${n(r * 0.3)} ${n(-r * 0.26)} ${n(r * 0.3)} ${n(r * 0.26)} ${n(r * 0.3)} ${n(-r * 0.26)} ${n(r * 0.3)} ${n(r * 0.26)} ${n(r * 0.3)} ${n(-r * 0.26)} ${n(r * 0.28)} ${n(r * 0.26)}`, r * 0.15, `${two}-line`) + line(`M${n(-r * 0.95)} ${n(r * 0.24)}q${n(r * 0.95)} ${n(r * 0.24)} ${n(r * 1.9)} 0`, r * 0.13, `${two}-line`)
        : [[-0.4, -0.5], [0.36, -0.62], [0, 0], [-0.58, 0.24], [0.56, 0.16], [0.04, 0.6]].map(([a, b]) => dot(a * r, b * r, r * 0.13, two)).join('');
      return at(0, 0, shape(d, css) + band + oval(-r * 0.36, -r * 0.62, r * 0.12, r * 0.26, 'f-glint'), 1, turn);
    }
    const EGGS = [[-38, -33, 'f-teal', 'f-snow', -14, 1], [-20, -36, 'f-rose', 'f-gold', 4, 0], [0, -34, 'f-gold', 'f-red', 12, 1], [-29, -29, 'f-violet', 'f-gold', -4, 0], [-10, -29, 'f-red', 'f-snow', 8, 1]];
    function eggs() {
      return glow(-14, -40, 66) + at(26, -10, shape('M-13 0q-4-19 7-24q-9-10-7-24q1-6 5-4q5 8 5 22h2q1-14 6-21q5-2 5 4q1 13-8 24q8 3 8 11q0 7-6 8q8 4 7 12z', 'f-rice') + shape('M-10.5-46q3 7 4 16l-2-1q-3-7-2-15zM10-45q-3 7-4 15l2-1q3-6 2-14z', 'f-rose f-soft') + dot(5, -21, 1.5, 'f-dark-fill') + shape('M9.6-17.5l3 .3-1.6 2z', 'f-rose') + dot(-13, -5, 4, 'f-snow'), 0.86)
        + EGGS.map(([x, y, css, two, turn, kind]) => at(x, y, egg(9.6, css, two, turn, kind))).join('') + [-46, -36, -24, -12, 0, 10].map((x, i) => at(x, -19, leaf(3, 13), 1, (i - 2.5) * 18)).join('') + basket(-18, 58, 15) + at(-18, -18, shape('M0 0q-11-8-12 0t12 0q11-8 12 0t-12 0z', 'f-rose') + dot(0, 0, 2.4, 'f-gold'));
    }
    function kulich() {
      return glow(-10, -40, 66) + shape('M-40-14h36v-30h-36z', 'f-crust') + shape('M-43-42q-2-17 21-17t21 17q1 6-3 6q-2 0-3 5t-4 0q-1-4-4-3q-2 9-5 8t-4-7q-2-2-5 1q-2 6-5 4t-4-7q-4 0-5-7z', 'f-snow') + [[-34, -50, 'f-red'], [-26, -54, 'f-gold'], [-17, -55, 'f-teal'], [-10, -50, 'f-red'], [-21, -48, 'f-gold']].map(([x, y, css]) => dot(x, y, 1.5, css)).join('') + shape('M-23.2-78h2.4v18h-2.4z', 'f-rice') + `<g class="s-flame">${glow(-22, -82, 24)}${shape('M-22-88q4 6 0 9q-4-3 0-9z', 'f-warm')}</g>`
        + shape('M-46-10h94l3-4h-100z', 'f-snow') + at(8, -23, egg(9, 'f-red', 'f-gold', -8, 1)) + at(26, -23, egg(9, 'f-red', 'f-snow', 6, 0)) + at(17, -34, egg(8.6, 'f-wine', 'f-gold', 0, 1)) + at(40, -22, egg(7.6, 'f-teal', 'f-gold', 14, 1));
    }
    function muguet() {
      const stem = (x, lean, h) => { let out = line(`M${x}-24Q${x + lean * 0.2}${-24 - h * 0.8} ${x + lean}${-24 - h}`, 1.5, 'f-leaf-line'); for (let i = 0; i < 6; i++) { const f = 0.42 + i * 0.115, px = x + lean * f * f, py = -24 - h * f * (1.12 - 0.12 * f), s = lean > 0 ? 1 : -1, r = 4.9 - i * 0.55; out += line(`M${n(px)} ${n(py)}q${n(s * 4)}-3 ${n(s * 6)} 1`, 0.9, 'f-leaf-line') + at(px + s * 6, py + 1, shape(`M0 0Q${n(r)} 0 ${n(r)} ${n(r * 1.1)}l${n(r * 0.24)} ${n(r * 0.6)}l${n(-r * 0.62)}${n(-r * 0.24)}L0 ${n(r * 1.75)}l${n(-r * 0.62)}${n(-r * 0.3)}l${n(-r * 0.62)} ${n(r * 0.24)}l${n(r * 0.24)}${n(-r * 0.6)}Q${n(-r)} 0 0 0Z`, 'f-snow')); } return out; };
      return glow(-8, -52, 72) + [[-22, -34, 54], [-2, 30, 56], [-12, -14, 64], [6, 12, 60]].map(([x, turn, h]) => at(x, -20, leaf(15, h, 'f-fir') + line(`M0-4V${-h + 8}`, 0.9, 'f-leaf-line'), 1, turn)).join('') + stem(-18, -24, 46) + stem(-8, 14, 56) + stem(2, 30, 42) + stem(-13, -8, 60)
        + shape('M-32-26h48l-8 16h-32z', 'f-rose') + line('M-31-22h45', 2.4, 'f-snow-line') + at(-8, -21, shape('M0 0q-11-8-12 0t12 0q11-8 12 0t-12 0z', 'f-snow'));
    }
    function dolls() {
      const doll = (x, robe, over, lady) => at(x, -14, shape('M-19 2q0-20 13-26h12q13 6 13 26z', robe) + shape('M-13 2q1-15 9-22h8q8 7 9 22z', over) + shape('M-6 2l3-22h6l3 22z', 'f-rice') + shape('M-4-22l4 9 4-9z', 'f-red') + dot(0, -29, 6.4, 'f-skin') + (lady ? shape('M-7.5-23q-2-14 7.5-14t7.5 14q-2-7-5-9q-5 1-10 0q-3 3 0 9zM-6-37.5l1.5-4 3 2.5 1.5-3.5 1.5 3.5 3-2.5 1.5 4z', 'f-dark-fill') + shape('M-5-37.5l1-3.5 2.6 2 1.4-3 1.4 3 2.6-2 1 3.5z', 'f-gold') + shape('M0-6l-8-5q8-5 16 0z', 'f-gold') : shape('M-6.5-28q-1-9 6.5-9t6.5 9q-3-4-6.5-4t-6.5 4z', 'f-dark-fill') + shape('M-3-36h6l1-4q3-9-2-12q0 6-2 8h-4z', 'f-dark-fill') + line('M7-8l-3-13', 1.6, 'f-gold-line')) + dot(-2.2, -28.5, 0.6, 'f-dark-fill') + dot(2.2, -28.5, 0.6, 'f-dark-fill') + dot(0, -25.6, 0.8, 'f-red'));
      return glow(-6, -44, 66) + shape('M-50-12v-54l22 4v50zM-28-12v-50h44v50zM16-12v-50l22-4v54z', 'f-gold') + line('M-28-12v-50M16-12v-50', 1, 'f-crust-line') + at(-40, -52, flower(5, 'f-rose')) + at(-35, -42, flower(4, 'f-petal')) + at(28, -52, flower(5, 'f-rose')) + at(23, -42, flower(4, 'f-petal')) + shape('M-46-10h80v-6h-80z', 'f-red') + doll(-24, 'f-shade', 'f-teal', false) + doll(13, 'f-red', 'f-rose', true);
    }
    function oni() {
      return glow(-10, -44, 64) + shape('M-28-62l-4-19q10 5 12 16zM8-62l4-19q-10 5-12 16z', 'f-gold') + shape('M-36-44q0-22 26-22t26 22q0 26-26 30q-26-4-26-30z', 'f-red') + [[-28, -60], [-19, -66], [-10, -68], [-1, -66], [8, -60]].map(([x, y]) => dot(x, y, 6.4, 'f-dark-fill')).join('') + shape('M-30-52l15 6-13 5zM10-52l-15 6 13 5z', 'f-dark-fill') + dot(-21, -43, 3.6, 'f-gold') + dot(1, -43, 3.6, 'f-gold') + dot(-20.5, -43, 1.4, 'f-dark-fill') + dot(0.5, -43, 1.4, 'f-dark-fill') + shape('M-15-37q5-5 10 0q1 4-5 4t-5-4z', 'f-wine')
        + shape('M-25-29q15 6 30 0q-3 11-15 11t-15-11z', 'f-dark-fill') + shape('M-22-27.5l5 1-3 6zM2-27.5l-5 1 3 6z', 'f-snow') + shape('M20-10v-16h24v16z', 'f-crepe') + line('M20-26h24M20-10h24M20-26v16M44-26v16', 1.5, 'f-crust-line') + [22, 27, 32, 37, 42, 29.5, 35].map((x, i) => dot(x, i > 4 ? -30.5 : -27.5, 2.6, 'f-gold')).join('');
    }
    function dango() {
      const ball = (x, y) => dot(x, y, 5.9, 'f-rice') + dot(x - 1.8, y - 2, 1.5, 'f-glint');
      const grass = (lean, h) => { let out = line(`M36-26Q${36 + lean * 0.2}${-26 - h * 0.7} ${36 + lean}${-26 - h}`, 1.1, 'f-gold-line'); for (let i = 0; i < 9; i++) { const f = 0.66 + i * 0.043; out += line(`M${n(36 + lean * f * f)} ${n(-26 - h * f)}q${n(Math.sign(lean) * 3)} 0 ${n(Math.sign(lean) * 5)} 5`, 1.7, 'f-crepe-line'); } return out; };
      return glow(-10, -44, 62) + shape('M-36-10h44l-4-14h-36z', 'f-crust') + shape('M-22-20h16v6h-16z', 'f-shade') + shape('M-44-24h60v-4h-60z', 'f-crepe') + [[-31, -33], [-19.5, -33], [-8, -33], [3.5, -33], [-25, -42.5], [-13.5, -42.5], [-2, -42.5], [-19.5, -52], [-8, -52], [-14, -61]].map(([x, y]) => ball(x, y)).join('')
        + grass(-20, 50) + grass(12, 46) + grass(-6, 58) + shape('M30-10q-6-9 2-15v-4h8v4q8 6 2 15z', 'f-blue') + line('M29-17q7 3 14 0', 1.2, 'f-snow-line');
    }
    function mooncakes() {
      const cake = (x, y, r) => at(x, y, shape(`M${-r} ${n(-r * 0.5)}h${r * 2}v${n(r * 0.62)}q${-r} ${n(r * 0.42)}${-r * 2} 0z`, 'f-crust') + oval(0, -r * 0.5, r, r * 0.36, 'f-gold') + oval(0, -r * 0.5, r * 0.72, r * 0.24, 'f-crust') + at(0, -r * 0.5, `<g transform="scale(1 .36)">${flower(r * 0.56, 'f-gold', true, 6)}</g>`));
      return glow(-8, -42, 64) + shape('M-46-10h66l5-5h-76z', 'f-red') + cake(-30, -18, 13) + cake(3, -18, 13) + cake(-14, -30, 13) + at(-14, -45, shape('M-10 8q-2-13 7-15q-3-9 0-16q4 0 4 13q3-13 7-12q2 9-3 15q6 3 5 8q-1 3-5 3q3 2 2 4z', 'f-rice') + dot(5, -3, 1, 'f-red') + dot(-10, 4, 2.4, 'f-snow'))
        + at(34, -10, shape('M-9 0q-7-14 3-19h12q10 5 3 19z', 'f-teal') + line('M9-14q8-2 9-9M-9-6q-9-2-7-10q2-3 8-2', 2.2, 'f-teal-line') + shape('M-6-20h12v-2h-12z', 'f-gold') + dot(0, -24, 1.8, 'f-gold'), 0.9) + line('M-50-10V-62q0-5 5-5', 1.8, 'f-crust-line') + at(-44, -56, lantern(7));
    }
    function songpyeon() {
      const half = (x, y, css, turn = 0) => at(x, y, shape('M-8.5 2q0-10 8.5-10t8.5 10q-8.5 4-17 0z', css) + line('M-6.5 0q6.5-5 13 0', 0.8, 'f-glint-line'), 1, turn);
      return glow(-8, -36, 62) + shape('M-46-10l6-7h54l6 7z', 'f-crust') + shape('M-50-17h74v-4h-74z', 'f-crust') + [-46, -34, -22, -10, 2, 14].map((x, i) => line(`M${x}-22l${i % 2 ? 8 : -5}-4M${x + 5}-22l-3-5`, 1.3, 'f-leaf-line')).join('') + half(-36, -25, 'f-rice') + half(-20, -25, 'f-petal') + half(-4, -25, 'f-leaf') + half(12, -25, 'f-rice') + half(-28, -34, 'f-leaf') + half(-12, -34, 'f-rice') + half(4, -34, 'f-petal') + half(-20, -43, 'f-petal') + half(-4, -43, 'f-rice') + half(-12, -52, 'f-leaf')
        + [[32, -17], [44, -17], [38, -27]].map(([x, y]) => at(x, y, oval(0, 0, 7, 6, 'f-orange') + shape('M0-4l5-2-2 3 3 2-6-1-6 1 3-2-2-3z', 'f-leaf'))).join('');
    }
    function saint() {
      return glow(-18, -56, 70) + shape('M-42-10q0-34 14-44h16q14 10 14 44z', 'f-red') + shape('M-26-10v-44h12v44z', 'f-rice') + line('M-26-10v-42M-14-10v-42M-42-13h44', 1.6, 'f-gold-line') + shape('M-24-40h8v3h-8zM-21.5-46h3v14h-3z', 'f-gold') + dot(-20, -60, 7, 'f-skin') + shape('M-28-61q-1 21 8 22t8-22q-3 5-8 5t-8-5z', 'f-snow') + dot(-22.6, -61, 0.8, 'f-dark-fill') + dot(-17.4, -61, 0.8, 'f-dark-fill')
        + shape('M-28-64q-3-13 8-25q11 12 8 25q-8 3-16 0z', 'f-red') + line('M-28-65q8 3 16 0M-20-66V-86', 2, 'f-gold-line') + line('M8-10V-74q0-9-8-9t-7 7q1 5 6 4', 2.4, 'f-gold-line') + line('M-6-44l13 0', 5, 'f-red-line') + dot(8, -44, 2.8, 'f-snow')
        + basket(30, 26, 13) + [[21, -25], [29, -26], [37, -25], [25, -31], [34, -31]].map(([x, y], i) => dot(x, y, 4, i % 2 ? 'f-red' : 'f-orange')).join('') + at(-47, -10, shape('M-6 0v-13h6v6q7 0 8 7z', 'f-crust') + shape('M-6-13h6v-3h-6z', 'f-snow'));
    }
    function goose() {
      return glow(-14, -40, 64) + at(-16, -10, shape('M-30-18q4-6 12-5q4-9 18-9q10 0 14 6q2-10-2-24q-2-11 7-12q8 0 8 9q0 5-3 8q4 18 0 29q-4 14-24 14q-24 0-30-16z', 'f-snow') + shape('M-14-22q12-6 22 0q-4 12-14 12q-10-1-8-12z', 'f-rice') + shape('M26-56l10 4-10 3z', 'f-orange') + dot(21, -55, 1.3, 'f-dark-fill') + line('M-4-3v4M6-3v4', 2.2, 'f-orange-line') + line('M12-40q6 4 14 0', 3, 'f-red-line') + at(18, -36, dot(0, 0, 2.4, 'f-gold')))
        + line('M32-10L40-62', 1.5) + at(40, -52, lantern(9, 'f-orange')) + line('M-48-10L-54-50', 1.5) + star(-54, -46, 9);
    }
    function mimosa() {
      let puffs = '';
      for (let i = 0; i < 64; i++) { const a = some(i + 21) * 6.28, r = Math.sqrt(some(i + 90)); puffs += bulb(-10 + Math.cos(a) * r * 32, -60 + Math.sin(a) * r * 19, 2.6 + some(i) * 1.5); }
      return glow(-10, -54, 70) + [-60, -36, -12, 12, 36, 60].map((turn) => at(-10, -34, leaf(6, 44, 'f-fir'), 1, turn)).join('') + shape(puffs, 'f-gold') + [[-30, -46], [-12, -44], [8, -47]].map(([x, y], i) => at(x, y, shape('M-6-3q0-9 3-12l3 4 3-4q3 3 3 12q-2 6-6 6t-6-6z', ['f-red', 'f-rose', 'f-red'][i]))).join('')
        + shape('M-24-32h28q-6 8-2 14q2 5-3 8h-18q-5-3-3-8q4-6-2-14z', 'f-blue') + line('M-22-20q12 4 24 0', 1.4, 'f-snow-line');
    }
    function basil() {
      let leaves = '';
      for (let i = 0; i < 60; i++) { const a = some(i + 31) * 6.28, r = Math.sqrt(some(i + 12)); leaves += bulb(-14 + Math.cos(a) * r * 22, -48 + Math.sin(a) * r * 20, 3.6); }
      return glow(-10, -46, 62) + shape(leaves, 'f-leaf') + shape('M-30-30h32l-5 20h-22z', 'f-ember') + shape('M-33-33h38v6h-38z', 'f-orange') + line('M-2-40L10-76', 1.3, 'f-crust-line') + shape('M10-76l22 5-20 8z', 'f-rose') + at(-6, -62, flower(8, 'f-red', true, 9) + flower(5, 'f-rose', true, 7)) + line('M-52-10V-60', 1.5) + flags(-52, -60, -30, -40, 4, 3, ['f-red', 'f-gold', 'f-teal'])
        + [[28, -13, 0], [38, -13, 0], [33, -19, 0]].map(([x, y]) => at(x, y, oval(0, 0, 8.5, 3, 'f-roof') + shape('M7 0l6-3v6z', 'f-roof') + dot(-5, -0.7, 0.7, 'f-dark-fill'))).join('');
    }
    function corn() {
      const ear = (x, turn, h) => at(x, -16, leaf(9, h, 'f-gold') + line([0.3, 0.45, 0.6, 0.75].map((f) => `M${n(-6 * Math.sin(Math.PI * f))}${n(-h * f)}h${n(12 * Math.sin(Math.PI * f))}`).join(''), 0.9, 'f-crust-line') + shape(`M0 2q-14-10-9${n(-h * 0.62)}q7 14 9 ${n(h * 0.62)}q2-14 9${n(-h * 0.62)}q5 20-9 ${n(h * 0.62)}z`, 'f-leaf'), 1, turn);
      return glow(-10, -44, 62) + ear(-28, -24, 42) + ear(4, 24, 42) + ear(-12, 0, 50) + basket(-12, 46, 16) + line('M-52-10V-64', 1.5) + flags(-52, -64, -24, -56, 4, 3, ['f-red', 'f-gold', 'f-teal']) + at(33, -15, shape('M-9 5l3-12h12l3 12z', 'f-crust') + shape('M-6-7q6-5 12 0z', 'f-snow'));
    }
    const brazier = () => glow(-8, -46, 78) + shape('M-30-28h44q-4 14-16 15l5 5h-22l5-5q-12-1-16-15z', 'f-dark-fill') + line('M-30-28h44', 2, 'f-gold-line') + `<g class="s-flame">${shape('M-24-28q-4-16 6-26q1 6 5 8q-3-18 8-30q0 12 8 19q2-4 1-8q9 13 3 28q-1 6-4 9z', 'f-orange')}${shape('M-17-28q-2-10 5-17q1 5 4 6q-1-9 4-16q1 9 6 14q3 7-1 13z', 'f-gold')}${shape('M-11-28q0-7 4-11q4 5 5 11z', 'f-warm')}</g>`
      + at(34, -15, [0, 60, 120, 180, 240, 300].map((a, i) => at(Math.cos((a * Math.PI) / 180) * 9, Math.sin((a * Math.PI) / 180) * 3.4, flower(4, ['f-rose', 'f-gold', 'f-snow'][i % 3]))).join('')) + at(-46, -14, flower(5, 'f-rose')) + at(-39, -13, flower(4, 'f-gold'));

    // Boats that are the feast themselves: their own hull and no lamp.
    function dragonboat() {
      const rower = (x, i) => line(`M${x + 2}-28L${x + 15}-4`, 1.8, 'f-crust-line') + shape(`M${x - 6}-18q0-15 7-16t8 16z`, i % 2 ? 'f-red' : 'f-gold') + line(`M${x}-30l7 7`, 3, 'f-skin-line') + dot(x + 3, -39, 4.4, 'f-skin') + shape(`M${x - 1.5}-40q0-5 4.5-5t4.5 5z`, 'f-red');
      return glow(0, -30, 110) + [-46, -27, -8, 11].map(rower).join('') + at(38, -20, shape('M-8 2h16v-15h-16z', 'f-red') + line('M-8-13h16M-8 1h16', 1.8, 'f-gold-line') + shape('M-7-17q0-14 6-15t7 15z', 'f-teal') + dot(0, -37, 4.4, 'f-skin') + line('M3-27l6 7M-3-27l-4 8', 2.6, 'f-skin-line'))
        + shape('M-84-34q4 14 22 18h122q18-2 24-22q4-2 7 1q-2 28-26 36q-60 6-122 0q-24-6-27-33z', 'f-red') + line('M-84-34q4 14 22 18h122q18-2 24-22', 2.2, 'f-gold-line') + shape([-60, -44, -28, -12, 4, 20, 36, 52].map((x) => `M${x}-9q6-7 12 0q-6 5-12 0z`).join(''), 'f-gold')
        + at(-84, -34, shape('M0 0q-10-6-8-20q5 6 9 4q-3-8 3-14q2 9 8 12q-2 10-5 18z', 'f-teal'))
        + at(88, -42, shape('M-9 8q-6-22 6-28q10-4 20 4l8 1q3 3-1 5l-9 1q6 2 11 1q0 6-9 6h-10q-6 3-6 12z', 'f-teal') + shape('M-3-19q-10-3-13-12q9 1 14 5q-1-7 3-12q3 8 5 14z', 'f-gold') + dot(6, -13, 2.7, 'f-snow') + dot(6.8, -13, 1.3, 'f-dark-fill') + line('M20-10q8 1 9 8M18-6q3 4 1 10', 1.3, 'f-gold-line') + shape('M-9 8q-8-6-6-14q-5-2-5-8q6 0 8 4q0 8 7 14z', 'f-gold'));
    }
    function steamer() {
      const rail = Array.from({ length: 13 }, (_, i) => `M${-72 + i * 11}-28v-7`).join('');
      return glow(0, -40, 110) + shape('M-48-28v-19h82v19z', 'f-snow') + shape('M-30-47v-14h42v14z', 'f-snow') + shape('M-52-47h90v-3h-90zM-34-61h50v-3h-50z', 'f-red') + shape('M-26-57h7v7h-7zM-14-57h7v7h-7zM-2-57h7v7h-7z', 's-window') + [-40, -26, -12, 2, 16, 27].map((x) => dot(x, -37, 3.2, 's-window')).join('')
        + shape('M-24-64v-22h13v22z', 'f-red') + shape('M-24-78h13v5h-13z', 'f-gold') + shape('M-25-88h15v4h-15z', 'f-dark-fill') + line(`${rail}M-72-35h132`, 1.1, 'f-gold-line') + shape('M-84-30q80 5 168-3q-6 24-18 33h-134q-14-10-16-30z', 'f-shade') + line('M-84-30q80 5 168-3', 2.4, 'f-gold-line') + line('M-78-12q80 4 154-1', 2.6, 'f-red-line')
        + at(52, -34, shape('M-10 6q0-20 8-26h6q8 6 8 26z', 'f-red') + shape('M-3 6v-24h7v24z', 'f-rice') + dot(1, -23, 4.6, 'f-skin') + shape('M-4.5-23q0 13 5.5 13t5.5-13q-3 3-5.5 3t-5.5-3z', 'f-snow') + shape('M-5-25q-2-8 6-16q8 8 6 16q-6 2-12 0z', 'f-red') + line('M1-27v-11M-5-26q6 2 12 0', 1.3, 'f-gold-line') + line('M15 6v-40q0-6-5-6t-4 5', 1.7, 'f-gold-line') + line('M7-13l7-1', 3, 'f-red-line'))
        + at(-60, -30, shape('M-9 0h16v-11h-16z', 'f-red') + shape('M-2.5 0h3v-11h-3z', 'f-gold') + shape('M-6-11h11v-8h-11z', 'f-teal') + shape('M-1.5-11h2v-8h-2z', 'f-gold')) + line('M-68-28V-72', 1.5) + shape('M-68-72h18v4h-18z', 'f-red') + shape('M-68-68h18v4h-18z', 'f-snow') + shape('M-68-64h18v4h-18z', 'f-blue');
    }

    // ---- Who crosses the sky, going right, 0 the ground under them.
    // The bells come back from Rome with the eggs.
    const bell = (x, y, s, turn, css) => at(x, y, `<g class="f-ring">${shape('M-15 12q5-6 5-18q0-13 10-14t10 14q0 12 5 18z', css)}${shape('M-16 11h32v4h-32z', css)}${dot(0, 17, 3.4, 'f-crust')}${shape('M-7 6q1-16 5-20q-8 2-8 14z', 'f-glint f-soft')}${line('M-11 4q11 3 22 0', 1.3, 'f-crust-line')}${line('M0-20q-3-5 0-6t0 6', 1.7, 'f-crust-line')}${shape('M0-22q-13-8-14 0t14 0q13-8 14 0t-14 0z', 'f-rose')}</g>`
      + shape('M-9-9q-13-15-27-12q2 7 8 8q-3 2-1 5q5 4 20 5z', 'f-snow') + shape('M9-9q13-15 27-12q-2 7-8 8q3 2 1 5q-5 4-20 5z', 'f-snow'), s, turn);
    const bells = () => glow(10, -30, 74) + bell(62, -36, 1, -10, 'f-gold') + bell(-4, -26, 0.8, 8, 'f-gold') + bell(-50, -40, 0.6, -6, 'f-gold');
    const balloon = () => glow(10, -34, 74) + at(14, -42, heart(27, 'f-red') + shape('M0 25.6C-14 14-20-6-10-22Q-3-22 0-11Q3-22 10-22C20-6 14 14 0 25.6Z', 'f-rose') + shape('M0 25.6C-5 12-6-2 0-11C6-2 5 12 0 25.6Z', 'f-red') + dot(-14, -12, 4, 'f-glint')) + line('M8-18L11-5M20-18L17-5', 0.9, 'f-gold-line') + shape('M9.5-5h9l-1.5 8h-6z', 'f-crust') + `<g class="s-flame">${shape('M14-15q3 5 0 7q-3-2 0-7z', 'f-warm')}</g>`
      + at(-46, -26, heart(9, 'f-rose')) + at(78, -52, heart(7, 'f-rose'));
    // Shield kites, their long tails behind.
    const kite = (x, y, s, one, two, turn) => at(x, y, shape('M-13-16h26v32h-26z', 'f-rice') + shape('M-13-16h26v9h-26z', one) + shape('M-13 9h26v7h-26z', two) + dot(0, 0.5, 5, one) + dot(0, 0.5, 2.3, 'f-rice') + line('M-13-16L13 16M13-16L-13 16', 0.6, 'f-shade-line') + line('M-10 16q-8 8-16 5t-15 6M10 16q-9 12-19 10t-16 7', 2.2, `${two}-line`), s, turn);
    const kites = () => kite(66, -38, 1, 'f-red', 'f-blue', 14) + kite(4, -26, 0.8, 'f-teal', 'f-red', 8) + kite(-44, -42, 0.6, 'f-violet', 'f-gold', 18);

    return {
      shores: {
        gate, hanok, fair, field, ofrenda, grove, poles, walk,
        cherry: orchard('f-petal', 'f-rose'), apple: orchard('f-snow', 'f-petal'), maple: orchard('f-orange', 'f-ember'),
        carnival: party('red', 'gold', 'teal', 'violet'), love: party('rose', 'red', 'warm'), clover: party('green', 'warm', 'teal'), evening: party('warm', 'gold', 'warm'),
      },
      cargo: { kumquat, pouch, roses, jack, altar, crepes, mask, pot, eggs, kulich, muguet, dolls, oni, dango, mooncakes, songpyeon, saint, goose, mimosa, basil, corn, brazier,
        carps: () => glow(0, -50, 64) + mast(-40, -10, 82, 56), wish: () => glow(-10, -50, 66) + wishes(-34, -10, 88, 1) + shape('M-44-10v-10h22v10z', 'f-red') + shape('M-46-20h26v-3h-26z', 'f-gold') },
      whole: { dragonboat, steamer },
      flyers: { bells, balloon, kites },
      // The moon of the eighth month: a rabbit pounds the rice there.
      rabbit: 'M-12 20q-9-12 1-20q-7-9-4-20q5 0 7 13q1-14 7-13q3 11-2 21q9 3 8 11q-1 4-6 4q6 5 3 12q-7 5-14-8zM18 24v-16h14v16q-7 4-14 0zM23 6l3-24 3 1-2 23zM8 2l16-9 1 3-15 9z',
    };
  },

  // Canvases of feasts-light.js: `far` behind the place, `near` over it.
  light({ feast, some, clamp, ease, shine, wake, veil, near, far, scene, day, SHORE, BOTTOM, TAU, view }) {
    const colour = (name) => getComputedStyle(scene).getPropertyValue(`--f-${name}`).trim();
    const mod = (v, m) => ((v % m) + m) % m;
    // Something drawn, not a light: over what is there, then back to light.
    function solid(c, draw) {
      const was = c.globalCompositeOperation;
      c.save();
      c.globalCompositeOperation = 'source-over';
      c.globalAlpha = 1;
      draw(c);
      c.restore();
      c.globalCompositeOperation = was;
    }

    // ---- What falls: petals, leaves, confetti, turning as they come down.
    const PETAL = new Path2D('M0 1Q-.9 .4-.7-.4Q-.5-1-.1-.8L0-.6L.1-.8Q.5-1 .7-.4Q.9 .4 0 1Z');
    const MAPLE = new Path2D('M0 1.2L.08 .5L.6 .62L.5 .4L1 0L.8-.1L.9-.45L.55-.36L.48-.52L.22-.24L.32-.85L.14-.75L0-1.1L-.14-.75L-.32-.85L-.22-.24L-.48-.52L-.55-.36L-.9-.45L-.8-.1L-1 0L-.5 .4L-.6 .62L-.08 .5Z');
    const CLOVER = new Path2D('M0 0C-1-.3-.7-1.1 0-.75C.7-1.1 1-.3 0 0C.75-.7 1.35 .1 .85 .45C.8 1 0 .8 0 0C0 .8-.8 1-.85 .45C-1.35 .1-.75-.7 0 0Z');
    const LEAF = new Path2D('M0 1Q.7 0 0-1Q-.7 0 0 1Z'), SLIP = new Path2D('M-.5-.8H.5V.8H-.5Z'), ROUND = new Path2D('M-.6 0a.6 .6 0 1 0 1.2 0a.6 .6 0 1 0-1.2 0Z');
    const FALLS = {
      petal: [PETAL, ['petal', 'rose', 'snow'], 5, 1], rose: [PETAL, ['red', 'rose', 'petal'], 5.4, 0.8], white: [PETAL, ['snow', 'petal', 'snow'], 4.6, 0.9], green: [LEAF, ['leaf', 'fir', 'leaf'], 5, 0.6],
      maple: [MAPLE, ['orange', 'ember', 'gold'], 6.4, 0.6], marigold: [PETAL, ['orange', 'gold', 'orange'], 4.8, 1.1], osmanthus: [ROUND, ['gold', 'warm', 'gold'], 2.6, 1.2], beans: [ROUND, ['gold', 'crepe', 'gold'], 3, 0.5],
      confetti: [SLIP, ['red', 'gold', 'teal', 'violet', 'rose'], 4.4, 2.6], clover: [CLOVER, ['leaf', 'fir', 'leaf'], 5, 0.7],
    };
    function falling(t) {
      const [path, tints, size, many] = FALLS[feast.fall], { start, span } = view(), count = Math.round((14 + 46 * clamp(span / 1440)) * many), paint = tints.map(colour);
      solid(near, (c) => {
        for (let i = 0; i < count; i++) {
          const deep = some(i + 400) ** 1.6, speed = 15 + 20 * deep, y = 130 + mod(some(i + 471) * 560 + t * speed, 560);
          const x = start - 20 + mod(some(i + 433) * span + t * (7 + 11 * deep) + Math.sin(t * 0.6 + i) * 20, span + 40), s = size * (0.55 + 0.85 * deep);
          // On the water it lies flat, and fades.
          const down = SHORE + 14 + some(i) * 130, rests = y > down, turn = i + t * (0.5 + some(i + 7)) * (i % 2 ? 1 : -1);
          const alpha = veil(y) * (rests ? clamp(1 - (y - down) / 60) : 1) * clamp((BOTTOM - y) / 50) * (0.95 - deep * 0.2);
          if (alpha <= 0.02) continue;
          c.save();
          c.globalAlpha = alpha;
          c.translate(x, rests ? down : y);
          if (rests) c.scale(1, 0.35);
          c.rotate(rests ? i : turn);
          c.scale(s, s * (rests ? 1 : 0.3 + 0.7 * Math.abs(Math.cos(t * (1 + some(i + 3)) + i))));
          c.fillStyle = paint[i % paint.length];
          c.fill(path);
          c.restore();
        }
      });
    }

    // ---- Lanterns that rise by the dozen from beyond the lake, beside the words on a wide screen.
    function rising(t) {
      const { start, span, names } = view(), wide = span > 1000, many = wide ? 84 : 38, life = 34;
      for (let i = 0; i < many; i++) {
        const deep = (i + 0.5) / many, age = mod(t + some(i + 600) * life + 14, life) / life, side = i % 2 ? 1 : -1;
        const x = (wide ? 720 + side * (90 + some(i + 611) * Math.max(120, span / 2 - 110)) : start + some(i + 611) * span) + Math.sin(t * 0.3 + i * 2) * 9 + side * age * 34;
        const y = 474 - age * (wide ? 520 : 300) * (0.6 + 0.4 * deep), s = (2.6 + deep ** 2 * 11) * (1 - age * 0.35);
        const clear = wide ? clamp((Math.abs(x - 720) - 330) / 90 + clamp((y - 330) / 50)) : clamp((y - 215) / 60);
        const apart = names.reduce((a, one) => Math.min(a, clamp(Math.max((Math.abs(x - one.x) - one.w - s * 3) / 26, (Math.abs(y - one.y) - one.h - s * 3) / 26))), 1);
        const born = ease(age * 9) * ease((1 - age) * 5) * clear * apart * ease(t / 2 - some(i));
        if (born <= 0.02) continue;
        const flame = 0.85 + 0.15 * Math.sin(t * 3 + i * 5);
        shine(far, 'warm', x, y, s * 5.4, born * 0.55 * flame);
        solid(far, (c) => {
          const g = c.createLinearGradient(0, y - s * 1.5, 0, y + s * 1.1);
          g.addColorStop(0, '#d9702f'); g.addColorStop(0.55, '#ffb45a'); g.addColorStop(1, '#fff0bf');
          c.globalAlpha = born;
          c.fillStyle = g;
          c.beginPath();
          c.moveTo(x - s * 0.62, y + s * 1.1);
          c.bezierCurveTo(x - s * 1.25, y - s * 0.5, x - s * 0.9, y - s * 1.5, x, y - s * 1.5);
          c.bezierCurveTo(x + s * 0.9, y - s * 1.5, x + s * 1.25, y - s * 0.5, x + s * 0.62, y + s * 1.1);
          c.quadraticCurveTo(x, y + s * 1.35, x - s * 0.62, y + s * 1.1);
          c.fill();
        });
        shine(far, 'star', x, y + s * 0.75, s * 1.7, born * 0.8 * flame);
        const under = SHORE + (SHORE - y) * 0.42;
        shine(far, 'warm', x + Math.sin(t * 1.4 + i) * 2, under, s * 3.4, born * 0.34 * clamp((BOTTOM - under) / 50), 0.3);
      }
    }

    // ---- The Milky Way, painted once, two stars on its banks, and on the Sevens' night the magpies between them.
    let band = null, bandFor = '';
    function river(t) {
      const { start, span, unit, sharp } = view(), key = [start, span, unit, sharp, day.matches].map((v) => +(+v).toFixed(3)).join(), scale = unit * sharp;
      const mid = (x) => 300 - 0.21 * (x - 720) + 26 * Math.sin(x / 210);
      if (key !== bandFor) {
        bandFor = key;
        band = document.createElement('canvas');
        band.width = Math.ceil(span * scale);
        band.height = Math.ceil(700 * scale);
        const c = band.getContext('2d');
        c.setTransform(scale, 0, 0, scale, -start * scale, 220 * scale);
        c.globalCompositeOperation = 'lighter';
        const dim = day.matches ? 0.35 : 1;
        for (let i = 0; i < 260; i++) {
          const x = start + some(i + 700) * span, off = (some(i + 731) + some(i + 747) - 1);
          shine(c, ['violet', 'blue', 'teal', 'rose'][i % 4], x, mid(x) - 60 + off * 74, 42 + 50 * some(i + 5), 0.085 * dim * (1 - Math.abs(off) * 0.7));
        }
        for (let i = 0; i < 1500; i++) {
          const x = start + some(i + 800) * span, off = (some(i * 1.3 + 831) + some(i * 1.7 + 847) + some(i * 2.1 + 3) - 1.5) / 1.5;
          shine(c, i % 9 ? 'snow' : 'star', x, mid(x) - 60 + off * 130, 0.7 + 1.5 * some(i + 9) ** 4, (0.25 + 0.7 * some(i + 11)) * dim * (1 - Math.abs(off) * 0.6));
        }
      }
      // Fainter behind the words.
      far.globalAlpha = ease(t / 2.5) * (span > 1000 ? 0.95 : 0.8);
      far.drawImage(band, start, -220, span, 700);
      const wide = span > 1000, reach = wide ? 285 : 118, cx = wide ? 1060 : 720, cy = wide ? 262 : 262;
      [[-1, 'star', 1.9], [1, 'blue', 2.7]].forEach(([side, kind, turn]) => {
        const x = cx + side * reach * 0.62, y = cy + side * -26, beat = 0.8 + 0.2 * Math.sin(t * turn);
        shine(far, kind, x, y, 40 * beat, 0.95);
        shine(far, kind, x, y, 90, 0.3);
        for (const [w, h] of [[34, 0.05], [1.7, 20]]) shine(far, kind, x, y, w * beat, 0.8, h);
      });
      if (feast.stars === 'magpies') solid(far, (c) => {
        const many = wide ? 13 : 8;
        for (let i = 0; i < many; i++) {
          const f = (i + 0.5) / many, along = ease((t - 1 - f * 2) / 1.6);
          const x = cx + (f - 0.5) * 2 * reach * 0.58, y = cy - 26 * (2 * f - 1) - Math.sin(Math.PI * f) * 30 + 6 + Math.sin(t * 1.3 + i) * 2.4 + (1 - along) * 90;
          bird(c, x, y + (i % 2 ? 7 : -3), wide ? 5.6 : 4.2, Math.sin(t * 9 + i * 1.7), along, i < many / 2 ? 1 : -1);
        }
      });
      // A falling star, now and then.
      const shot = mod(t, 13) - 5;
      if (shot > 0 && shot < 1.1) for (let k = 0; k < 26; k++) { const g = shot - k * 0.014; if (g > 0) shine(far, 'snow', start + span * 0.12 + g * 330, 90 + g * 120, 3.4 * (1 - k / 30), (1 - k / 26) * Math.sin(Math.PI * shot / 1.1) * (day.matches ? 0.5 : 1)); }
    }
    function bird(c, x, y, s, beat, alpha, side) {
      c.save();
      c.globalAlpha = alpha;
      c.translate(x, y);
      c.scale(s * side, s);
      c.fillStyle = day.matches ? '#28335c' : '#0a1226';
      c.fill(new Path2D('M1.5-.1Q1.1-.6 .6-.4Q-.3-.5-1-.1L-2.7 .25L-1 .3Q.3 .6 1 .1Z'));
      c.fillStyle = colour('snow');
      c.fill(new Path2D('M.7 .25Q0 .55-.6 .3Q0 .1 .7 .25Z'));
      for (const wing of [1, 0.8]) {
        c.fillStyle = wing === 1 ? (day.matches ? '#3a4a80' : '#1b2b55') : colour('snow');
        c.fill(new Path2D(`M.5-.2Q0 ${(-1.6 * beat * wing).toFixed(2)}-.7 ${(-1.9 * beat * wing).toFixed(2)}Q-.8 ${(-0.7 * beat).toFixed(2)}-.6 0Z`));
      }
      c.restore();
    }

    // ---- A rainbow by night, thin as breath, its foot in the boat's lake.
    function bow(t) {
      const { span } = view(), wide = span > 1000, r = wide ? 560 : 235, cx = wide ? 720 : 720, cy = wide ? 640 : 505, breath = ease(t / 3) * (0.9 + 0.1 * Math.sin(t * 0.5));
      far.save();
      far.beginPath();
      far.rect(view().start, -400, span, 400 + 486);
      far.clip();
      far.lineWidth = wide ? 7 : 4;
      ['255,96,96', '255,166,70', '255,226,110', '120,240,150', '100,190,255', '170,130,255'].forEach((rgb, i) => {
        const g = far.createLinearGradient(cx - r, 0, cx + r, 0), a = (day.matches ? 0.36 : 0.26) * breath;
        // Fades behind the words.
        [[0, 1], [0.2, 0.85], [0.36, 0.12], [0.64, 0.12], [0.8, 0.85], [1, 1]].forEach(([at, k]) => g.addColorStop(at, `rgba(${rgb},${a * (wide ? k : 0.8)})`));
        far.globalAlpha = 1;
        far.strokeStyle = g;
        far.beginPath();
        far.arc(cx, cy, r - i * far.lineWidth * 0.92, Math.PI, TAU);
        far.stroke();
      });
      far.restore();
    }

    // ---- Fire on the shore, tongue by tongue, and its sparks.
    function fires(t) {
      const { start, span } = view();
      for (const x of [124, 1324]) {
        if (x < start - 40 || x > start + span + 40 || !scene.querySelector('.f-town').getClientRects().length) continue;
        const y = 474;
        shine(near, 'fire', x, y - 20, 120 + 8 * Math.sin(t * 5), 0.5);
        solid(near, (c) => {
          // Three fires one in the other, each of five tongues that sway on their own.
          [['orange', 1], ['gold', 0.68], ['warm', 0.38]].forEach(([tint, k], l) => {
            c.fillStyle = colour(tint);
            c.globalAlpha = 0.94;
            c.beginPath();
            c.moveTo(x - 21 * k, y + 8);
            for (let i = 0; i < 5; i++) {
              const at = x + (i - 2) * 8.4 * k, high = (24 + 32 * (1 - Math.abs(i - 2) / 2.6)) * k * (0.84 + 0.16 * Math.sin(t * (5 + i * 0.7) + i * 2.1 + l)), sway = 4 * k * Math.sin(t * (3.1 + i * 0.4) + i + l);
              c.bezierCurveTo(at - 6 * k, y - high * 0.3, at - 3 * k + sway * 0.4, y - high * 0.55, at + sway, y - high);
              c.bezierCurveTo(at + 2 * k + sway * 0.3, y - high * 0.6, at + 6 * k, y - high * 0.42, at + 4.2 * k, y - high * (i === 4 ? 0.1 : 0.34));
            }
            c.quadraticCurveTo(x + 23 * k, y + 2, x + 19 * k, y + 8);
            c.quadraticCurveTo(x, y + 13, x - 21 * k, y + 8);
            c.fill();
          });
        });
        for (let i = 0; i < 30; i++) {
          const life = 3.4, age = mod(t + some(i + 930) * life, life), f = age / life, a = some(i + 960) - 0.5;
          shine(near, 'fire', x + a * 30 + Math.sin(age * 2 + i) * 12 * f + age * 9, y - 26 - age * (38 + 22 * some(i)), 3.2 * (1 - f * 0.6), (1 - f) * (0.5 + 0.5 * Math.sin(age * 11 + i)));
        }
        wake(near, 'fire', x, SHORE, 44, 90, 0.5, t);
      }
    }
    // ---- Fireflies over the grass and the water.
    function flies(t) {
      const { start, span } = view(), many = Math.round(16 + 36 * clamp(span / 1440));
      for (let i = 0; i < many; i++) {
        const x = start + mod(some(i + 1000) * span + Math.sin(t * 0.23 + i * 1.7) * 60 + Math.sin(t * 0.71 + i) * 14, span), y = 384 + some(i + 1031) * 170 + Math.sin(t * 0.47 + i * 2.3) * 16;
        const blink = Math.max(0, Math.sin(t * (0.9 + some(i)) + i * 2.1)) ** 2;
        shine(near, 'leaf', x, y, 10 + 5 * some(i + 2), blink * 0.85);
      }
    }

    // ---- Bats that cross in a flock, and mist on the water.
    function bats(t) {
      const { start, span } = view(), EACH = 26, wide = span > 1000;
      solid(far, (c) => {
        c.fillStyle = day.matches ? '#3b2d5e' : '#0a0716';
        for (let i = 0; i < 26; i++) {
          const roams = i > 15, f = roams ? 0 : (mod(t + 4, EACH) - some(i + 1100) * 5) / 13;
          if (!roams && (f < 0 || f > 1)) continue;
          const x = roams ? start + mod(some(i + 1131) * span + Math.sin(t * 0.21 + i) * 90 + t * 8, span + 60) - 30 : start - 60 + (span + 120) * f, s = (roams ? 5.2 : 6.5) + 7 * some(i + 1161);
          const y = (roams ? 300 + some(i + 1171) * 130 : (wide ? 250 : 285) + some(i + 1171) * 90 - Math.sin(Math.PI * f) * 40) + Math.sin(t * 2.3 + i * 3) * 11, beat = Math.sin(t * 13 + i * 2);
          const tip = -0.55 * beat, w = 1.5 + 0.3 * Math.abs(beat);
          c.globalAlpha = 0.95;
          c.save(); c.translate(x, y); c.scale(s, s);
          c.beginPath();
          c.moveTo(0, 0.42);
          for (const m of [1, -1]) {
            if (m < 0) c.moveTo(0, 0.42);
            c.quadraticCurveTo(m * 0.3, 0.14, m * 0.52, 0.34 + tip * 0.3);
            c.quadraticCurveTo(m * 0.75, 0.05 + tip * 0.4, m * 1.05, 0.32 + tip * 0.8);
            c.quadraticCurveTo(m * 1.2, tip * 0.8, m * w, 0.12 + tip * 1.5);
            c.quadraticCurveTo(m * 1.05, -0.62 + tip, m * 0.62, -0.42 + tip * 0.3);
            c.quadraticCurveTo(m * 0.34, -0.12, m * 0.16, -0.16);
            c.lineTo(m * 0.17, -0.42); c.lineTo(0, -0.24); c.closePath();
          }
          c.fill();
          c.restore();
        }
      });
    }
    function mist(t) {
      const { start, span } = view();
      for (let i = 0; i < 16; i++) {
        const x = start - 260 + mod(some(i + 1200) * (span + 520) + t * (4 + 5 * some(i + 3)), span + 520), y = 484 + some(i + 1231) * 74;
        shine(near, 'mist', x, y, 190 + 120 * some(i + 8), (day.matches ? 0.3 : 0.1) + 0.05 * Math.sin(t * 0.4 + i), 0.1);
      }
    }

    // ---- Monarch butterflies, who come back with the first days of November.
    function wings(t) {
      const { start, span } = view(), many = Math.round(9 + 17 * clamp(span / 1440)), dark = day.matches ? '#4a2430' : '#1c0f1c', bright = colour('orange'), spots = colour('snow');
      solid(near, (c) => {
        for (let i = 0; i < many; i++) {
          const s = 4 + 7 * some(i + 1300) ** 2, x = start - 30 + mod(some(i + 1331) * span + t * (9 + 9 * some(i)) + Math.sin(t * 0.8 + i) * 26, span + 60), y = 262 + some(i + 1361) * 250 + Math.sin(t * 0.9 + i * 2) * 20 + Math.sin(t * 2.6 + i) * 5;
          const open = 0.25 + 0.75 * Math.abs(Math.cos(t * (5 + 2 * some(i + 4)) + i)), clear = veil(y);
          if (!clear) continue;
          c.globalAlpha = clear;
          c.save(); c.translate(x, y); c.rotate(0.5 + 0.3 * Math.sin(t + i)); c.scale(s, s);
          for (const m of [1, -1]) {
            c.save(); c.scale(m * open, 1);
            c.fillStyle = dark; c.fill(UPPER); c.fill(LOWER);
            c.fillStyle = bright; c.fill(PANES);
            c.fillStyle = spots; c.fill(SPOTS);
            c.restore();
          }
          c.fillStyle = dark; c.fill(BODY);
          c.restore();
        }
      });
    }
    const UPPER = new Path2D('M0-.1Q.5-1.3 1.5-1.2Q1.75-.6 1.15-.05Q.6 .25 0 .1Z'), LOWER = new Path2D('M0 0Q.9 0 1.05 .5Q1 1.15 .5 1.1Q.1 .8 0 .1Z'), BODY = new Path2D('M0-.5Q.12-.2 .08 .5L0 .75L-.08 .5Q-.12-.2 0-.5Z');
    const PANES = new Path2D('M.12-.12Q.5-.95 1.05-1Q.95-.6 .5-.2ZM.62-.2Q1-.6 1.2-.92Q1.45-.5 1.05-.16Q.8 0 .62-.2ZM.16 .1Q.6 .1 .84 .4Q.86 .85 .52 .92Q.25 .65 .16 .1Z'), SPOTS = new Path2D('M1.38-1.02a.07 .07 0 1 0 .01 0ZM1.5-.75a.06 .06 0 1 0 .01 0ZM1.02 .62a.06 .06 0 1 0 .01 0ZM.86 .9a.05 .05 0 1 0 .01 0Z');

    // ---- The dragon: a body that follows its head along a long wave, scale by scale.
    function dragon(t) {
      const { start, span } = view(), wide = span > 1000, EACH = wide ? 34 : 26, pace = 92, k = wide ? 1 : 0.62, long = 430 * k, turn = mod(t + 2.5, EACH);
      const at = (s) => { const x = start - 40 + s; return [x, (wide ? 292 : 300) + Math.sin(s / (74 * k) - t * 0.5) * 27 * k + Math.sin(s / (190 * k)) * 14 * k]; };
      const head = turn * pace, SEGMENTS = 86;
      if (head - long > span + 90) return;
      const thick = (f) => 13.5 * k * (f < 0.12 ? 0.72 + f * 2.3 : 1 - ((f - 0.12) / 0.88) ** 1.8 * 0.93);
      for (let i = 0; i < 30; i++) { const [x, y] = at(head - (i / 30) * long); shine(far, 'gold', x, y, 46 * k, 0.13); }
      solid(far, (c) => {
        const red = colour('red'), gold = colour('gold'), wine = colour('wine'), teal = colour('teal');
        const spot = (f) => { const s = head - f * long, [x, y] = at(s), [x2, y2] = at(s + 2); const a = Math.atan2(y2 - y, x2 - x); return [x, y, a]; };
        // Legs, on the far then the near side.
        for (const f of [0.24, 0.3, 0.62, 0.68]) {
          const [x, y, a] = spot(f), swing = Math.sin(t * 3 + f * 20) * 0.35;
          c.save(); c.translate(x, y); c.rotate(a + swing); c.scale(k, k);
          c.strokeStyle = f === 0.3 || f === 0.68 ? red : wine; c.lineWidth = 6; c.lineCap = 'round'; c.lineJoin = 'round';
          c.beginPath(); c.moveTo(0, 7); c.lineTo(-7, 20); c.lineTo(3, 27); c.stroke();
          c.strokeStyle = gold; c.lineWidth = 2;
          c.beginPath(); for (const m of [-4, 1, 6]) { c.moveTo(3, 27); c.lineTo(8 + m * 0.6, 31 + (6 - Math.abs(m)) * 0.4 + m * -0.7); } c.stroke();
          c.restore();
        }
        // The mane along the back, the tail's flame, then the body from tail to neck.
        for (let i = SEGMENTS; i >= 0; i--) {
          const f = i / SEGMENTS, [x, y, a] = spot(f), w = thick(f);
          c.save(); c.translate(x, y); c.rotate(a);
          if (i % 2 === 0) { c.fillStyle = i % 4 ? gold : teal; c.beginPath(); c.moveTo(4 * k, -w * 0.8); c.quadraticCurveTo(-3 * k, -w - 9 * k, -11 * k, -w - 7 * k + Math.sin(t * 5 + i) * 2 * k); c.quadraticCurveTo(-6 * k, -w * 0.9, -5 * k, -w * 0.6); c.fill(); }
          if (i === SEGMENTS) { c.fillStyle = gold; for (const m of [-0.6, -0.1, 0.4]) { c.beginPath(); c.moveTo(3, 0); c.quadraticCurveTo(-14 * k, (m * 30 - 4) * k, -34 * k, (m * 44 + Math.sin(t * 4 + m) * 5) * k); c.quadraticCurveTo(-12 * k, (m * 12 + 5) * k, 3, 2); c.fill(); } }
          c.fillStyle = red; c.beginPath(); c.ellipse(0, 0, 6.5 * k, w, 0, 0, TAU); c.fill();
          c.fillStyle = gold; c.beginPath(); c.ellipse(0, w * 0.62, 5 * k, w * 0.34, 0, 0, TAU); c.fill();
          c.restore();
        }
        c.lineWidth = 1.2 * k; c.strokeStyle = gold;
        for (let i = 2; i < SEGMENTS - 6; i++) {
          const [x, y, a] = spot(i / SEGMENTS), w = thick(i / SEGMENTS);
          c.save(); c.translate(x, y); c.rotate(a); c.globalAlpha = 0.85;
          c.beginPath(); for (const m of i % 2 ? [-0.62, -0.06] : [-0.34, 0.2]) { c.moveTo(1.5 * k, m * w - w * 0.25); c.quadraticCurveTo(-4.5 * k, m * w, 1.5 * k, m * w + w * 0.25); } c.stroke();
          c.restore();
        }
        const [x, y, a] = spot(0);
        c.save(); c.translate(x, y); c.rotate(a * 0.7); c.scale(k * 1.15, k * 1.15);
        c.fillStyle = teal; for (let i = 0; i < 7; i++) { const b = 2.3 + i * 0.32, l = 25 + 4 * Math.sin(t * 5 + i); c.beginPath(); c.moveTo(-1, -6); c.quadraticCurveTo(Math.cos(b) * l * 0.6 - 4, Math.sin(b) * l * 0.6 + 3, Math.cos(b) * l - 6, Math.sin(b) * l); c.quadraticCurveTo(Math.cos(b) * l * 0.4, Math.sin(b) * l * 0.4 - 4, 2, 6); c.fill(); }
        c.fillStyle = gold; c.fill(HORNS);
        c.fillStyle = wine; c.fill(JAW);
        c.fillStyle = red; c.fill(FACE);
        c.fillStyle = gold; c.fill(BROW);
        c.fillStyle = colour('snow'); c.fill(TEETH); c.beginPath(); c.arc(13, -7, 3.3, 0, TAU); c.fill();
        c.fillStyle = '#120a14'; c.beginPath(); c.arc(14, -7, 1.6, 0, TAU); c.fill();
        c.strokeStyle = gold; c.lineWidth = 1.5; c.lineCap = 'round';
        for (const m of [-1, 1]) { c.beginPath(); c.moveTo(33, -3); c.bezierCurveTo(44, -10 * m - 6, 40 + 5 * Math.sin(t * 3), -24 * m, 20 + 6 * Math.sin(t * 2 + m), m > 0 ? -34 : 30); c.stroke(); }
        c.restore();
      });
      // The pearl it runs after.
      const [px, py] = at(head + 74 * k);
      shine(far, 'star', px, py - 6, 46 * k, 0.8);
      shine(far, 'star', px, py - 6, 20 * k, 1);
      for (let i = 0; i < 70; i++) {
        const age = mod(some(i + 1400) * 3 + t, 3), s = head - age * pace - some(i + 1431) * long * 0.9;
        if (s < 0) continue;
        const [x, y] = at(s);
        shine(far, 'gold', x + (some(i) - 0.5) * 20, y + 10 + age * 17, 2.4 + 3.4 * some(i + 5), (1 - age / 3) * (0.4 + 0.6 * Math.sin(t * 7 + i) ** 2));
      }
    }
    const FACE = new Path2D('M-6-12Q4-20 14-15Q22-12 27-10Q35-12 38-6Q38-1 32-1Q24 0 16 2Q10 8 0 10Q-10 4-6-12Z'), JAW = new Path2D('M4 4Q16 3 31 5Q34 8 29 10Q14 15 1 9Z'), HORNS = new Path2D('M4-14Q-4-30-20-33Q-13-27-10-20Q-18-24-23-23Q-10-17-2-9ZM10-15Q8-30-4-40Q0-28 3-14Z');
    const BROW = new Path2D('M5-12Q13-18 21-11Q13-13 7-9ZM29-9Q33-12 36-8Q33-6 29-6Z'), TEETH = new Path2D('M20 1l2 4 2-4.5zM27 0l1.5 4 2-4.3zM24 5.5l1.5-3 1.5 3zM15 5l1.5-3 1.5 3z');

    return {
      behind(t) {
        if (feast.stars) river(t);
        if (feast.bow) bow(t);
        if (feast.rise) rising(t);
        if (feast.dragon) dragon(t);
        if (feast.bats) bats(t);
      },
      before(t) {
        near.globalCompositeOperation = day.matches ? 'source-over' : 'lighter';
        if (feast.mist) mist(t);
        if (feast.fire) fires(t);
        if (feast.flies) flies(t);
        if (feast.fall) falling(t);
        if (feast.wings) wings(t);
      },
    };
  },
};
