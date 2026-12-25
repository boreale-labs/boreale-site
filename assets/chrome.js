// boreale-site (README.md), v4: what moves in the page chrome, loaded by each
// of Boréale's sites with `defer`, beside boreale.js. The aurora behind a
// home page's header, the header's row of links, the cards' glow and the
// sections' reveal; each does nothing on a page without its markup.
'use strict';

// The aurora behind a home page's header and hero (canvas#sky, Site.sky()):
// three soft curtains in the brand's colours under a few stars; they move
// only while the sky is in view, the page visible and the visitor has not
// asked for less motion. Without script, chrome.css's gradient stands in.
(function () {
  const canvas = document.getElementById('sky');
  if (!canvas || !canvas.getContext) return;
  const ctx = canvas.getContext('2d');
  // The curtains are drawn here at a quarter of the size, softened a little on
  // a second canvas of the same size, then scaled up onto the sky: blurring
  // each strip, or the full-size sky, would be slow.
  const glow = document.createElement('canvas');
  const gtx = glow.getContext('2d');
  const soft = document.createElement('canvas');
  const stx = soft.getContext('2d');
  const still = window.matchMedia('(prefers-reduced-motion: reduce)');
  const curtains = [
    { rgb: [0, 255, 204], y: 0.34, amp: 0.08, freq: 1.2, speed: 0.00012, height: 0.42, alpha: 0.34 },
    { rgb: [51, 187, 255], y: 0.26, amp: 0.06, freq: 1.7, speed: -0.00009, height: 0.34, alpha: 0.26 },
    { rgb: [138, 92, 255], y: 0.18, amp: 0.05, freq: 0.9, speed: 0.00007, height: 0.3, alpha: 0.26 },
  ];
  let w = 0, h = 0, stars = [];

  function size() {
    // One canvas pixel per CSS pixel, whatever the screen: on a phone, filling
    // a sky of 2 or 3 times as many pixels took 100 ms and more a frame
    // (Lighthouse's total blocking time); the curtains are soft, and only the
    // stars lose a little sharpness.
    const ratio = 1;
    w = canvas.clientWidth; h = canvas.clientHeight;
    canvas.width = Math.max(1, Math.round(w * ratio));
    canvas.height = Math.max(1, Math.round(h * ratio));
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    glow.width = Math.max(1, Math.round(w / 4));
    glow.height = Math.max(1, Math.round(h / 4));
    soft.width = glow.width; soft.height = glow.height;
    let seed = 7; // the same stars at each load
    const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    stars = Array.from({ length: Math.round((w * h) / 2600) }, () => ({
      x: random() * w, y: random() * h * 0.75, r: random() * 1.1 + 0.2, a: random() * 0.6 + 0.2,
    }));
  }

  function draw(t) {
    const gw = glow.width, gh = glow.height;
    gtx.globalCompositeOperation = 'source-over';
    gtx.clearRect(0, 0, gw, gh);
    gtx.globalCompositeOperation = 'lighter';
    const step = Math.max(2, gw / 120);
    for (const c of curtains) {
      const [r, g, b] = c.rgb;
      const phase = t * c.speed;
      for (let x = -step; x < gw + step; x += step) {
        const u = x / gw;
        const base = gh * (c.y + c.amp * Math.sin((u * c.freq + phase) * 2 * Math.PI) + 0.03 * Math.sin(u * 17 + phase * 20));
        const length = gh * c.height * (0.6 + 0.4 * Math.sin(u * 9 + phase * 11));
        const flicker = 0.65 + 0.35 * Math.sin(u * 31 + phase * 40);
        const fill = gtx.createLinearGradient(0, base - length, 0, base);
        fill.addColorStop(0, `rgba(${r}, ${g}, ${b}, 0)`);
        fill.addColorStop(0.75, `rgba(${r}, ${g}, ${b}, ${c.alpha * flicker * 0.6})`);
        fill.addColorStop(1, `rgba(${r}, ${g}, ${b}, ${c.alpha * flicker})`);
        gtx.fillStyle = fill;
        gtx.fillRect(x, base - length, step + 1, length);
      }
    }

    ctx.fillStyle = '#0b1424';
    ctx.fillRect(0, 0, w, h);
    stx.clearRect(0, 0, gw, gh);
    stx.filter = 'blur(0.8px)'; // where the browser can; scaling up softens it anyway
    stx.drawImage(glow, 0, 0);
    ctx.drawImage(soft, 0, 0, w, h);
    for (const s of stars) {
      ctx.fillStyle = `rgba(232, 238, 247, ${s.a})`;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 2 * Math.PI); ctx.fill();
    }
  }

  // The curtains drift slowly: 30 frames a second is plenty. Nothing moves
  // while the sky is scrolled out of view, the page hidden, or less motion asked.
  const FRAME = 1000 / 30;
  let frame = 0, last = 0, seen = true;
  function loop(t) {
    if (t - last >= FRAME - 1) { last = t; draw(t); }
    frame = requestAnimationFrame(loop);
  }
  function start() {
    cancelAnimationFrame(frame);
    if (still.matches || document.hidden || !seen) draw(last);
    else frame = requestAnimationFrame(loop);
  }

  size();
  start();
  let resizing = 0; // once per frame, however many resize events come
  window.addEventListener('resize', () => {
    cancelAnimationFrame(resizing);
    resizing = requestAnimationFrame(() => { size(); draw(last); });
  });
  document.addEventListener('visibilitychange', start);
  still.addEventListener('change', start);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((entries) => {
      seen = entries[entries.length - 1].isIntersecting;
      start();
    }).observe(canvas);
  }
})();

// The header's links on a phone, a row to scroll: its edge fades while there
// are more of them to scroll to.
(function () {
  const nav = document.querySelector('.top .nav');
  if (!nav) return;
  const fade = () => nav.classList.toggle('more', nav.scrollLeft + nav.clientWidth < nav.scrollWidth - 2);
  nav.addEventListener('scroll', fade, { passive: true });
  addEventListener('resize', fade);
  fade();
})();

// The landscape's header (landscape.header(), landscape.css): it follows the
// page, clear over the sky, frosted once the page has moved under it. Its
// links are a menu up to 1200px, closed by the one chosen and by a screen
// that has room for them again.
(function () {
  const top = document.querySelector('.top');
  const nav = top && top.querySelector('.nav[popover]');
  if (!nav) return;
  const stuck = () => top.classList.toggle('stuck', scrollY > 8);
  top.classList.add('live');
  addEventListener('scroll', stuck, { passive: true });
  stuck();
  if (!nav.hidePopover) return;
  const close = () => { if (nav.matches(':popover-open')) nav.hidePopover(); };
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) close(); });
  matchMedia('(min-width: 75.0625em)').addEventListener('change', close);
})();

// What moves in a home page's scene (landscape.js), once the page is there and
// has nothing else to do; not for a visitor who asked for less motion. With
// it, for all, what a feast lays there on its days (feasts.js).
(function () {
  if (!document.querySelector('.scene')) return;
  const less = matchMedia('(prefers-reduced-motion: reduce)');
  const own = document.currentScript.src;
  const asked = new Set();
  function add(name) {
    if (asked.has(name)) return;
    asked.add(name);
    const script = document.createElement('script');
    script.src = own.replace(/chrome\.js/, name);
    script.async = false;  // one after the other: the scene that moves asks which feast it is
    document.head.append(script);
  }
  function load() {
    add('feasts.js');
    if (!less.matches) add('landscape.js');
  }
  const idle = () => ('requestIdleCallback' in window ? requestIdleCallback(load, { timeout: 3000 }) : setTimeout(load, 200));
  // After the light has come up (landscape.css, s-light).
  const soon = () => setTimeout(idle, 1200);
  if (document.readyState === 'complete') soon(); else addEventListener('load', soon);
  less.addEventListener('change', load);
})();

// What a phone shows in less height (landscape.css): the footer's columns, the
// lists marked `fold` and what is marked `fold-one` open one by one under
// their names, which are plain titles again on a wider screen; a row to swipe
// takes the keyboard.
(function () {
  const phone = matchMedia('(max-width: 37.5em)');
  const parts = document.querySelectorAll('.footer-head .footer-cols > *, .fold > *, .fold-one');
  const rows = document.querySelectorAll('.swipe');
  // Still found by the browser's own search, where it can.
  const closed = 'onbeforematch' in document.body ? 'until-found' : '';
  const opened = new Set(); // Kept while the phone is turned.
  function fold(part) {
    const [name, ...texts] = part.children;
    const button = document.createElement('button');
    const words = document.createElement('span');
    button.type = 'button';
    button.className = 'fold-button';
    words.append(...name.childNodes);
    button.append(words);
    name.append(button);
    const open = (on) => {
      button.setAttribute('aria-expanded', on);
      if (on) opened.add(part); else opened.delete(part);
      for (const text of texts) {
        if (on) text.removeAttribute('hidden'); else text.setAttribute('hidden', closed);
      }
    };
    button.addEventListener('click', () => open(!opened.has(part)));
    for (const text of texts) text.onbeforematch = () => open(true);
    open(opened.has(part));
  }
  function unfold(part) {
    const [name, ...texts] = part.children;
    const button = name.querySelector('.fold-button');
    if (button) button.replaceWith(...button.firstChild.childNodes);
    for (const text of texts) text.removeAttribute('hidden');
  }
  // A row's name: the titles in it, or its section's.
  function titles(row) {
    const own = row.querySelectorAll('h2');
    const all = own.length ? own : (row.closest('section') || row).querySelectorAll('h2');
    return [...all].map((title) => title.textContent.trim()).join(', ');
  }
  function set() {
    for (const part of parts) {
      part.classList.toggle('folds', phone.matches);
      (phone.matches ? fold : unfold)(part);
    }
    for (const row of rows) {
      const name = phone.matches && titles(row);
      if (phone.matches) row.tabIndex = 0; else row.removeAttribute('tabindex');
      if (name) row.setAttribute('aria-label', name); else row.removeAttribute('aria-label');
      if (row.localName === 'div') {
        if (name) row.setAttribute('role', 'group'); else row.removeAttribute('role');
      }
    }
  }
  if (phone.matches) set();
  phone.addEventListener('change', set);
})();

// A screenshot's clip (landscape.shot()'s `clip`): a few silent seconds that
// take the picture's place, in the page's theme and for its width, until
// stopped or scrolled out of view. Fetched only then; without script, or with
// a key held, its link opens the video.
(function () {
  const phone = matchMedia('(max-width: 37.5em)');
  const dark = matchMedia('(prefers-color-scheme: dark)');
  for (const link of document.querySelectorAll('.shot-play')) {
    const picture = link.closest('.shot').querySelector('picture');
    const image = picture.querySelector('img');
    const label = link.textContent;
    let video = null;
    const stop = () => {
      if (!video) return;
      seen.disconnect();
      video.remove();
      video.removeAttribute('src');
      video.load();  // what is still coming is no longer wanted
      video = null;
      picture.hidden = false;
      link.classList.remove('playing');
      link.removeAttribute('aria-busy');
      link.textContent = label;
    };
    const seen = new IntersectionObserver((entries) => {
      if (!entries[entries.length - 1].isIntersecting) stop();
    });
    const play = () => {
      const { dark: night, phone: small, phoneDark } = link.dataset;
      const mine = video = document.createElement('video');
      video.muted = video.loop = video.playsInline = true;
      video.setAttribute('aria-label', image.alt);
      video.style.aspectRatio = `${image.clientWidth} / ${image.clientHeight}`;
      link.setAttribute('aria-busy', 'true');
      link.textContent = link.dataset.stop;
      link.classList.add('playing');
      // In the picture's place once it has something to show.
      video.addEventListener('playing', () => {
        if (video !== mine || picture.hidden) return;
        picture.hidden = true;
        picture.after(video);
        link.removeAttribute('aria-busy');
        seen.observe(link.closest('.shot'));
      });
      video.addEventListener('error', () => { if (video === mine) stop(); });
      const one = phone.matches && small ? (dark.matches && phoneDark) || small : dark.matches && night;
      video.src = one || link.href;
      video.play().catch(() => { if (video === mine) stop(); });
    };
    link.setAttribute('role', 'button');
    link.addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      if (video) stop(); else play();
    });
    link.addEventListener('keydown', (e) => {
      if (e.key !== ' ') return;
      e.preventDefault();
      link.click();
    });
    phone.addEventListener('change', stop);
    dark.addEventListener('change', stop);
  }
})();

// The cards' edge lit where the pointer is, and a home page's sections
// rising into view once (not with less motion asked).
(function () {
  for (const card of document.querySelectorAll('.card')) {
    card.addEventListener('pointermove', (e) => {
      const box = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${e.clientX - box.left}px`);
      card.style.setProperty('--my', `${e.clientY - box.top}px`);
    });
  }

  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const parts = document.querySelectorAll('.sky-home ~ main > .section, .sky-home ~ main > .band');
  const seen = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target); }
    }
  }, { rootMargin: '0px 0px -12% 0px' });
  for (const part of parts) {
    // Already in view at load (a link to a section): shown at once.
    if (part.getBoundingClientRect().top < innerHeight * 0.88) continue;
    part.classList.add('reveal');
    [...part.querySelectorAll('.card')].forEach((card, i) => card.style.setProperty('--i', i % 5));
    seen.observe(part);
  }
})();
