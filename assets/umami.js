// Umami Cloud's tracker (MIT, https://github.com/umami-software/umami), copied
// from https://cloud.umami.is/script.js on 2026-10-28 so that the page loads
// no script from another site; it sends its counts to gateway.umami.is.
// No cookie: its only storage is "umami.disabled", which turns it off.
// Copy it again from that address when Umami changes it: the last line alone,
// under borealeSeen(), which is ours.

// What a count may say, whatever the page (Site.audience()'s data-before-send
// names it, and the tracker calls it before each send): the page's path and
// the tags of our own links, never what follows them (a form's link or a code
// lives in the address, after "?" or "#"; a title may repeat it), the page's
// theme, and of a gesture its name and one short word on it, `what`, read
// again here whoever sends it. In this file so that the tracker never runs
// without it.
(function () {
  'use strict';
  const TAGS = ['utm_source', 'utm_medium', 'utm_campaign'];
  // The sites a link out may name; any other is "other": a visitor's own server is one.
  const KNOWN = ['github.com', 'gitlab.com', 'codeberg.org', 'gbatemp.net', 'ko-fi.com', 'umami.is', 'cnil.fr', 'home-assistant.io',
    'hacs.xyz', 'npmjs.com', 'pypi.org', 'crates.io', 'nuget.org', 'pub.dev', 'pkg.go.dev', 'steampowered.com', 'gog.com', 'epicgames.com',
    'nintendo.com', 'nintendo-europe.com', 'nintendo.co.jp', 'playstation.com', 'xbox.com', 'microsoft.com', 'apple.com', 'google.com',
    'ea.com', 'ubisoft.com', 'itch.io', 'humblebundle.com', 'igdb.com', 'howlongtobeat.com', 'protondb.com', 'pcgamingwiki.com',
    'wikipedia.org', 'wikidata.org', 'youtube.com', 'youtube-nocookie.com', 'youtu.be', 'twitch.tv'];
  const MOST = 60;   // gestures a page may count: each costs from the plan's month, a loop must not spend it
  // The site's own filter, if it has one: told what is left, it may leave the
  // count out (null) or add to it what it knows to be harmless.
  const own = document.currentScript && document.currentScript.getAttribute('data-site-before-send');
  const title = document.title;   // the page's, before a script writes a name in it
  let last = null, gestures = 0;

  const read = (value) => { try { return new URL(value, location.href); } catch (e) { return null; } };
  const page = (url) => {
    const tags = new URLSearchParams([...url.searchParams].filter(([name]) => TAGS.includes(name))).toString();
    return url.pathname + (tags ? `?${tags}` : '');
  };
  // A server at home (an address, a name without a domain): nobody else's business.
  const home = (host) => !host.includes('.') || /^[\d.]+$/.test(host) || /\.(local|localdomain|lan|home|internal|arpa)\.?$/i.test(host);
  // The page before: ours as the page itself, another site by its name alone.
  const before = (value) => {
    const url = value ? read(value) : null;
    if (!url || !/^https?:$/.test(url.protocol)) return '';
    if (url.origin === location.origin) return page(url);
    return home(url.hostname) ? '' : `${url.origin}/`;
  };
  const theme = () => (document.documentElement && document.documentElement.dataset.theme)
    || (window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark');
  const known = (host) => KNOWN.some((one) => host === one || host.endsWith(`.${one}`));

  // A word a visitor may have typed: short, and nothing in it that looks like
  // an address (e-mail, link, server), a number to call, a code or a token. A
  // game's own id (16 digits, 01...) is no secret. null: not to be sent.
  const word = (value) => {
    const text = String(value).normalize('NFC').replace(/\s+/g, ' ').trim().toLowerCase();
    if (text.length < 2 || text.length > 80) return null;
    if (/[@\\<>{}]|:\/\/|www\.|^\/|(^|[^a-z0-9])[a-z0-9-]+\.[a-z]{2,}(?![a-z])/.test(text)) return null;
    if (/\d{1,3}(\.\d{1,3}){3}|[\da-f]*:[\da-f]*:|:\d{2,5}(?!\d)/.test(text)) return null;
    const plain = text.replace(/(^|[^a-z0-9])0[0-9a-f]{15}(?![a-z0-9])/g, '$1');
    if (plain.replace(/\D/g, '').length > 8) return null;
    if (/[a-z0-9+=_-]{24,}/.test(plain) || /(?=[a-z]*\d)(?=\d*[a-z])[a-z0-9]{12,}/.test(plain)) return null;
    if (/(^| )(?=[a-z-]*\d)[a-z0-9]{4}(-[a-z0-9]{4})+( |$)/.test(plain)) return null;
    return text;
  };
  // What a gesture is about, by its name: a link's site, a script's line, a search's words, else a name of the page's own.
  const about = (name, value) => {
    if (value === undefined || value === null || typeof value === 'object') return undefined;
    if (name === 'outbound' || name === 'download') {
      const [host, ...rest] = String(value).split('/');
      if (!known(host)) return 'other';
      return [host, ...rest.filter((part) => /^[\w.+~-]{1,60}$/.test(part)).slice(0, 3)].join('/');
    }
    if (name === 'error') return /^[\w.-]{1,40}(:\d{1,6})?$/.test(value) ? String(value) : undefined;
    if (name === 'section' || name.startsWith('read-')) return /^[\w-]{1,60}$/.test(value) ? String(value) : undefined;
    if (name === 'search' || name === 'search-none') return word(value);
    const text = String(value).trim();            // the page's own word: a filter, a screen, a file's name
    return /^[\p{L}\p{N} _.,=+/-]{1,80}$/u.test(text) ? text : undefined;
  };

  window.borealeSeen = function (type, sent) {
    if (type !== 'event' || !sent) return null;   // pages and named gestures, nothing else
    const url = read(sent.url);
    if (!url) return null;
    let told = Object.assign({}, sent, { url: page(url), referrer: before(sent.referrer), title,
      tag: theme() });
    delete told.data;
    delete told.id;
    // Umami tells visits apart by the network address and the browser's name: with
    // the site's in it, a visitor of two of our sites is two visits, never one followed.
    if (navigator.userAgent) told.userAgent = `${navigator.userAgent} ${location.hostname}`;
    if (told.name) {
      if (!/^[a-z][a-z0-9-]{1,39}$/.test(told.name) || gestures >= MOST) return null;
      const what = about(told.name, sent.data && sent.data.what);
      if (what === null) return null;             // a search that looks private: not even that it was made
      if (what !== undefined) told.data = { what };
    }
    if (own) told = typeof window[own] === 'function' ? window[own](type, told) : null;
    if (!told) return null;
    if (told.name) { gestures++; return told; }
    if (told.url === last) return null;           // the same page still: a search being typed
    last = told.url;
    return told;
  };

  // A gesture, for a site's own script: borealeCount("compare", "switch"). `what` is a
  // word of the page's own, never a text the visitor wrote, but for a search's (below).
  const count = window.borealeCount = (name, what) => {
    try { if (window.umami) window.umami.track(name, what === undefined ? undefined : { what: String(what) }); } catch (e) { /* counting never breaks the page */ }
  };

  // ---- The gestures every site counts, read from the page itself. Nothing is
  // read in an element marked data-audience="private", nor in a field that does not ask for it.
  const on = (name, act, where = document) => where.addEventListener(name, (event) => {
    try { act(event); } catch (e) { /* idem */ }
  }, { capture: true, passive: true });
  const kept = (one) => !one || !one.closest || one.closest('[data-audience="private"]');
  // Where on the page: the nearest name the page gives.
  const place = (one) => { const at = one.closest('[id]'); return at ? at.id : undefined; };

  // A search field (data-audience="search"): what was typed counts once done
  // with, on Enter, on a press elsewhere or as the page is left; data-audience-found="0"
  // on the field, put there by the site: nothing was found.
  let typed = null, told = '';
  const searched = () => {
    if (!typed) return;
    const { field, text } = typed;
    typed = null;
    if (text.trim().length < 2 || text === told) return;
    told = text;
    count(field.dataset.audienceFound === '0' ? 'search-none' : 'search', text);
  };
  on('input', (event) => {
    const field = event.target;
    if (!field.matches || !field.matches('input[data-audience="search"]') || kept(field)) return;
    typed = { field, text: field.value };
  });
  on('submit', searched);

  // A choice in a form or a box marked data-audience="filter" (a list, a box to
  // tick, a button among several): "platform=switch". Never a text's field.
  on('change', (event) => {
    const one = event.target;
    if (one.matches && one.matches('input[data-audience="search"]')) { searched(); return; }
    if (!one.matches || !one.matches('select, input[type="checkbox"], input[type="radio"]') || !one.closest('[data-audience="filter"]') || kept(one)) return;
    const value = one.type === 'checkbox' ? (one.hasAttribute('value') ? `${one.value}${one.checked ? '' : ' off'}` : (one.checked ? 'on' : 'off')) : one.value;
    count('filter', `${one.name || one.id || 'choice'}=${value || 'all'}`);
  });

  on('click', (event) => {
    const one = event.target;
    if (!one.closest) return;
    if (typed && one !== typed.field) searched();
    if (kept(one)) return;
    const marked = one.closest('[data-audience]:not([data-audience="search"], [data-audience="filter"])');
    if (marked) {                                 // data-audience="name" or "name:what"
      const [name, ...what] = marked.dataset.audience.split(':');
      count(name, what.length ? what.join(':') : undefined);
    }
    const summary = one.closest('summary');
    if (summary && !summary.parentElement.open) {
      const all = [...document.querySelectorAll('summary')];
      count('unfold', summary.parentElement.id || `${place(summary) || 'page'}-${all.indexOf(summary) + 1}`);
    }
    const link = one.closest('a[href]');
    if (!link) return;
    if (link.dataset.lang) { count('language', link.dataset.lang); return; }
    if (link.classList.contains('shot-play')) count('watch', place(link));
    const url = read(link.getAttribute('href'));
    if (!url || !/^https?:$/.test(url.protocol)) return;
    const file = /\.(nro|nsp|ovl|zip|7z|kip|bin|json|exe|dmg|apk|whl|gz)$/i.test(url.pathname) || link.hasAttribute('download');
    const ours = url.origin === location.origin;
    if (ours && file) count('download-here', url.pathname.split('/').pop().replace(/\.[^.]*$/, ''));
    if (ours || /(^|\.)boreale\.dev$/.test(url.hostname)) return;   // a page of ours counts itself
    // GitHub's own words in a path are left out: owner, repository, and what is there (releases, issues, a file's name).
    const path = url.pathname.split('/').filter(Boolean);
    const github = url.hostname === 'github.com';
    count(file ? 'download' : 'outbound', [url.hostname.replace(/^www\./, ''),
      ...(github ? [...path.slice(0, 2), ...(file ? path.slice(-1) : path.slice(2, 3))] : [])].join('/'));
  });

  // How far a page longer than the screen was read, once, as it is left:
  // read-25 to read-100, and the last section reached.
  let far = 0, leaving = false;
  const root = document.documentElement;
  const reach = () => { far = Math.max(far, (window.scrollY || 0) + (window.innerHeight || 0)); };
  const leave = () => {
    searched();
    if (leaving || root.scrollHeight < 1.5 * window.innerHeight) return;
    leaving = true;
    reach();
    const part = Math.min(100, Math.floor(4 * (far + 8) / root.scrollHeight) * 25);
    const sections = [...document.querySelectorAll('main section[id], main h2[id]')]
      .filter((one) => one.getClientRects().length && !kept(one) && one.getBoundingClientRect().top + window.scrollY < far - 80);
    count(`read-${Math.max(part, 0)}`, sections.length ? sections[sections.length - 1].id : undefined);
  };
  on('scroll', reach, window);
  on('visibilitychange', () => { if (document.visibilityState === 'hidden') leave(); });
  on('pagehide', leave, window);

  // A script of ours that fails: the file and the line, never the message, which may quote the page.
  let failed = 0;
  const wrong = (where) => { if (failed++ < 3) count('error', where); };
  window.addEventListener('error', (event) => {
    const url = event.filename ? read(event.filename) : null;
    if (url && url.origin === location.origin) wrong(`${url.pathname.split('/').pop() || 'page'}:${event.lineno || 0}`);
  });
  window.addEventListener('unhandledrejection', (event) => { if (!event.reason || event.reason.name !== 'AbortError') wrong('promise'); });

  // The footer's button: not to be counted on this site any more, or again. The tracker reads the same key.
  const KEY = 'umami.disabled';
  const stopped = () => { try { return !!localStorage.getItem(KEY); } catch (e) { return false; } };
  const button = () => {
    const one = document.querySelector('.count-choice');
    if (!one) return;
    const name = () => { one.textContent = stopped() ? one.dataset.on : one.dataset.off; };
    one.addEventListener('click', () => {
      try { if (stopped()) localStorage.removeItem(KEY); else localStorage.setItem(KEY, '1'); } catch (e) { return; }
      name();
    });
    name();
    one.hidden = false;
  };
  const ready = () => {
    button();
    if (/\/404\.html$/.test(location.pathname) || root.hasAttribute('data-lost') || document.querySelector('.not-found')) count('lost');
  };
  // Deferred: the page is read already, and the tracker is there once this file has run.
  document.addEventListener('DOMContentLoaded', ready);
})();

!function(){"use strict";function e(e,t=2e3){return e.slice(0,t).replace(/https?:\/\/[^\s)]+/g,e=>{try{const t=e.match(/:\d+:\d+$/)?.[0]||"",n=new URL(t?e.slice(0,-t.length):e);return`${n.origin}${n.pathname}${t}`}catch{return"[url]"}}).replace(/[\w.+-]+@[\w.-]+\.[a-z]{2,}/gi,"[email]").replace(/\beyJ[\w-]+\.[\w-]+\.[\w-]+\b/g,"[token]").replace(/\b(password|secret|token|authorization|api[_-]?key)\s*[:=]\s*[^\s,;]+/gi,"$1=[redacted]").slice(0,t)}function t(t){try{return e(new URL(t,"https://localhost").pathname,500)}catch{return"/"}}function n(t={}){return Object.fromEntries(Object.entries(t).slice(0,20).filter(([e])=>!/password|secret|token|authorization|cookie|email|api.?key/i.test(e)).map(([t,n])=>[e(t,50),e(String(n),200)]))}function a(){if("function"==typeof crypto.randomUUID)return crypto.randomUUID();const e=crypto.getRandomValues(new Uint8Array(16));e[6]=15&e[6]|64,e[8]=63&e[8]|128;const t=Array.from(e,e=>e.toString(16).padStart(2,"0")).join("");return`${t.slice(0,8)}-${t.slice(8,12)}-${t.slice(12,16)}-${t.slice(16,20)}-${t.slice(20)}`}function r(r){const i=new WeakMap,o=[];let c=!1,s=!1,l=0,d=0,f=0;async function u(u,p={},m=!0){try{if(!r.enabled||s||r.disabled()||o.length>=20)return;const h=Date.now();if(h<l)return;const y=Math.floor(h/6e4);if(d!==y&&(d=y,f=0),f>=20)return;if(u&&"object"==typeof u){if(h-(i.get(u)||0)<1e3)return;i.set(u,h)}f++;const g=r.context(),b=r.cache(),v=u&&"object"==typeof u?u:null,w="string"==typeof v?.message?v.message:"string"==typeof u?u:"Non-Error exception",k={version:1,website:g.website,eventId:a(),timestamp:h,name:e("string"==typeof v?.name?v.name:"Error",200)||"Error",message:e(w),stack:e("string"==typeof v?.stack?v.stack:"",16e3),handled:m,url:t(g.url),id:g.id,screen:g.screen,language:g.language,release:e(p.release||r.release,100),environment:e(p.environment||r.environment,50),tags:n(p.tags),...p.fingerprint?.length?{fingerprint:p.fingerprint.slice(0,5).map(t=>e(t,200))}:{}};let S;s=!0;try{S=r.beforeSend(k)}finally{s=!1}const T=await S;if(!T||r.disabled())return;o.push({payload:{...T,website:k.website,eventId:k.eventId,timestamp:h,version:1},cache:b}),async function(){if(!c){c=!0;try{for(;o.length;){const e=o.shift();if(!e||r.disabled())continue;const t=JSON.stringify({type:"error",payload:e.payload});if(!((new TextEncoder).encode(t).byteLength>48e3))for(let n=0;n<3&&!r.disabled();n++){try{const n=await fetch(r.endpoint,{method:"POST",keepalive:!0,credentials:"omit",body:t,headers:{"Content-Type":"application/json",...e.cache?{"x-umami-cache":e.cache}:{}}});if(n.ok){const t=await n.json();t.cache&&r.cache()===e.cache&&r.context().id===e.payload.id&&r.updateCache(t.cache);break}if(429===n.status){o.length=0;const e=Number(n.headers.get("Retry-After"))||60;l=Date.now()+1e3*Math.max(1,Math.min(e,300));break}if(n.status<500)break}catch{}n<2&&await new Promise(e=>setTimeout(e,1e3*2**n))}}}finally{c=!1}}}().catch(()=>{})}catch{}}return r.enabled&&(window.addEventListener("error",e=>{e.message&&u(e.error||{name:"Error",message:e.message,stack:e.filename?`at ${e.filename}:${e.lineno}:${e.colno}`:""},{},!1)}),window.addEventListener("unhandledrejection",e=>{u(e.reason,{},!1)})),{captureException:(e,t)=>u(e,t)}}(e=>{const{screen:{width:t,height:n},navigator:{language:a,doNotTrack:i,msDoNotTrack:o},location:c,document:s,history:l,top:d,doNotTrack:f}=e,{currentScript:u,referrer:p}=s,m=e.umamiConfig||{};if(!u&&!m.websiteId)return;const{hostname:h,href:y,origin:g}=c;let b;try{b=y.startsWith("data:")?void 0:e.localStorage}catch{}const v="data-",w="false",k="true",S=u?u.getAttribute.bind(u):()=>null,T=e=>{const t=S(`${v}${e}`);if(null!=t)return t;const n=m[(e=>e.replace(/-([a-z])/g,e=>e[1].toUpperCase()))(e)];return null==n||"function"==typeof n?null:Array.isArray(n)?n.join(","):String(n)},$=()=>{const t=T("before-send"),n=t?e[t]:m.beforeSend;return"function"==typeof n?n:void 0},x=T("website-id"),E=T("host-url"),j=T("distinct-id")||void 0,M=T("tag")||void 0,I=T("auto-track")!==w,A=T("do-not-track")===k,L=T("exclude-search")===k,O=T("exclude-hash")===k,N=T("domains")||"",U=T("fetch-credentials")||"omit",R=T("performance")===k,C=T("auto-pageview")!==w,D=N.split(",").map(e=>e.trim()),P=`${(E||"https://gateway.umami.is").replace(/\/$/,"")}/api/send`,z=`${t}x${n}`,_=/data-umami-event-([\w-_]+)/,J=`${v}umami-event`,K=300,W=e=>{if(!e)return e;try{const t=new URL(e,c.href);return L&&(t.search=""),O&&(t.hash=""),t.toString()}catch{return e}},B=()=>{return{website:x,screen:z,language:a,title:s.title,hostname:h,url:ee,referrer:(e=te,e===g||e?.startsWith(`${g}/`)?e.slice(g.length):e),tag:M,id:re||void 0};var e},V=(e,t,n)=>{n&&("function"==typeof Z&&Z(),te=ee,ee=W(n),ee!==te&&C&&setTimeout(H,K))},q=()=>ae||!x||b?.getItem("umami.disabled")||"umami.disabled"===e.name&&d!==e||N&&!D.includes(h)||A&&(()=>{const e=f||i||o;return 1===e||"1"===e||"yes"===e})(),F=async(e,t="event")=>{if(q())return;const n=$();if("function"==typeof n&&(e=await Promise.resolve(n(t,e))),e)try{const n=await fetch(P,{keepalive:!0,method:"POST",body:JSON.stringify({type:t,payload:e}),headers:{"Content-Type":"application/json","x-umami-website-id":x,"x-umami-hostname":h,...void 0!==Y&&{"x-umami-cache":Y}},credentials:U}),a=await n.json();a&&(ae=!!a.disabled,Y=a.cache)}catch{}},G=()=>{ne||(ne=!0,C&&H(),(()=>{const e=(e,t,n)=>{const a=e[t];return(...t)=>{const r=a.apply(e,t);return n.apply(null,t),r}};l.pushState=e(l,"pushState",V),l.replaceState=e(l,"replaceState",V)})(),(()=>{const e=async e=>{const t=e.getAttribute(J);if(t){const n={};return e.getAttributeNames().forEach(t=>{const a=t.match(_);a&&(n[a[1]]=e.getAttribute(t))}),H(t,n)}};s.addEventListener("click",t=>{const n=t.target;if(!n||"function"!=typeof n.closest)return;const a=n.closest(`[${J}]`);if(a){if("A"===a.tagName&&a.href){const{href:n,target:r}=a,i="_blank"===r||t.ctrlKey||t.shiftKey||t.metaKey||t.button&&1===t.button;return i||t.preventDefault(),e(a).finally(()=>{i||(("_top"===r?d.location:c).href=n)})}return e(a)}},!0)})(),R&&X())},H=(e,t)=>F("string"==typeof e?{...B(),name:e,data:t}:"object"==typeof e?{...e}:"function"==typeof e?e(B()):B()),Q=(e,t)=>{const n="string"==typeof e?e:e.id;return void 0!==n&&(re=n),F({...B(),data:"object"==typeof e?e:t},"identify")},X=()=>{const t={};let n,a=!1,r=!0,i=0,o=0;const c=(e,t)=>{try{new PerformanceObserver(e=>{e.getEntries().forEach(t)}).observe({type:e,buffered:!0})}catch{}};c("navigation",e=>{i=e.activationStart||0,t.ttfb=Math.max(e.responseStart-i,0)}),c("paint",e=>{"first-contentful-paint"===e.name&&(t.fcp=Math.max(e.startTime-i,0))}),c("largest-contentful-paint",e=>{t.lcp=Math.max(e.startTime-i,0)});let l=0,d=[];c("layout-shift",e=>{if(!e.hadRecentInput){const n=d[d.length-1],a=d[0];n&&e.startTime-n.startTime-n.duration<1e3&&e.startTime-a.startTime<5e3?(l+=e.value,d.push(e)):(l=e.value,d=[e]),l>(t.cls||0)&&(t.cls=l)}});let f,u={};const p=e=>{e.forEach(e=>{if(e.interactionId){const t=u[e.interactionId];(!t||e.duration>t)&&(u[e.interactionId]=e.duration)}})};try{f=new PerformanceObserver(e=>p(e.getEntries())),f.observe({type:"event",buffered:!0,durationThreshold:40})}catch{}const m=t=>{try{return e.performance?.getEntriesByType?.(t)||[]}catch{return[]}},h=()=>{a||((()=>{if(r){if(void 0===t.ttfb){const e=m("navigation")?.[0];e&&(t.ttfb=Math.max(e.responseStart-(e.activationStart||0),0))}if(void 0===t.fcp){const e=m("paint")?.find(e=>"first-contentful-paint"===e.name);e&&(t.fcp=Math.max(e.startTime-i,0))}if(void 0===t.lcp){const e=m("largest-contentful-paint"),n=e?.[e.length-1];n&&(t.lcp=Math.max(n.startTime-i,0))}}})(),(()=>{f&&p(f.takeRecords());const e=Object.values(u).sort((e,t)=>t-e);if(e.length){const n=Math.floor(.02*Math.max(e.length,10));t.inp=e[Math.min(n,e.length-1)]}})(),t.duration=Math.round(performance.now()-o),a=!0,n&&clearTimeout(n),F({...B(),...t},"performance"))};Z=()=>{h(),r=!1,Object.keys(t).forEach(e=>{delete t[e]}),i=0,o=performance.now(),l=0,d=[],u={},a=!1,n&&clearTimeout(n),n=setTimeout(h,1e4)},n=setTimeout(h,1e4),s.addEventListener("visibilitychange",()=>{"hidden"===s.visibilityState&&h()}),e.addEventListener("pagehide",h)};let Y,Z,ee=W(y),te=W(p),ne=!1,ae=!1,re=j;if(!e.umami){const t=r({endpoint:P,enabled:T("errors")===k,disabled:()=>!!q(),context:B,cache:()=>Y,updateCache:e=>{Y=e},release:T("release")||"",environment:T("environment")||"production",beforeSend:async e=>{const t=$();return"function"==typeof t?t("error",e):e}});e.umami={track:H,identify:Q,getSession:()=>({cache:Y,website:x}),...t}}j&&Q(j),I&&!q()&&("complete"===s.readyState?G():s.addEventListener("readystatechange",G,!0))})(window)}();

