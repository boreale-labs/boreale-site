// boreale-site (docs/reference.md, "The simulators' page"): the menu of Boréale's
// sites, for a page that no build makes: an app's simulator, in the visitor's
// language only once it runs. With it, the words these pages have in common:
// an element's data-boreale (its text) or data-boreale-label (its aria-label)
// names one. The content is sites.json, beside it (written by
// tools/simulator_sites.py from the library's sites.json and catalogs); where
// the menu opens is boreale.js'.
'use strict';

const BorealeSites = {
  SCHEMA: 1,

  // Fills `menu` (the popover #sites) in `language` (a catalog's name: fr, en-US...),
  // the site `here` marked and leading to `home`. A file that is missing or newer
  // leaves what the page has.
  async fill(menu, { here, language, home }) {
    let data;
    try {
      const res = await fetch('sites.json');
      data = await res.json();
    } catch { return false; }
    if (data?.schema !== BorealeSites.SCHEMA) return false;
    const texts = { ...data.texts['en-US'], ...data.texts[language] };
    const folder = language === 'en-US' ? '' : `${language.toLowerCase()}/`;
    const tag = data.groups.flatMap((g) => g.sites).find((s) => s.key === here)?.utm ?? here;
    const visit = `utm_source=${tag}&utm_medium=nav`;
    const el = (name, attributes, ...children) => {
      const node = document.createElement(name);
      for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v);
      node.append(...children);
      return node;
    };
    const site = (s) => {
      const link = s.key === here ? { href: home, 'aria-current': 'true' }
        : { href: `${s.url}${folder}?${visit}`, referrerpolicy: 'strict-origin' };
      const words = el('span', {}, el('strong', {}, s.name), el('small', {}, texts[`sites_${s.key}`]));
      const badge = s.status ? [el('em', { class: `status ${s.status}` }, texts[`sites_${s.status}`])] : [];
      return el('li', {}, el('a', link, el('img', { src: `marks/${s.key}.svg`, alt: '', width: 36, height: 36 }), words, ...badge));
    };
    const groups = data.groups.map((g) => el('div', { class: 'sites-group' },
      ...(g.title ? [el('p', { class: 'sites-title' }, texts[g.title])] : []), el('ul', {}, ...g.sites.map(site))));
    const legal = el('p', { class: 'sites-legal' }, el('a', { href: `https://boreale.dev/${folder}legal/?${visit}`, referrerpolicy: 'strict-origin' }, texts.chrome_legal));
    menu.setAttribute('aria-label', texts.sites_label);
    menu.replaceChildren(...groups, legal);
    const button = menu.closest('.switcher')?.querySelector('.switch');
    button?.setAttribute('aria-label', `${button.querySelector('.name')?.textContent ?? here} · ${texts.sites_label}`);
    for (const node of document.querySelectorAll('[data-boreale]')) node.textContent = texts[node.dataset.boreale];
    for (const node of document.querySelectorAll('[data-boreale-label]')) node.setAttribute('aria-label', texts[node.dataset.borealeLabel]);
    return true;
  },
};
if (typeof module === 'object' && module.exports) module.exports = BorealeSites;
