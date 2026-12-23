// Shared behavior: navigation, spotlight cards, number tickers, scroll reveals (through the motion layer, motion.js),
// reading-level toggles, copy buttons.
import { anime, motionOK, riseIn } from './motion.js';
const BASE = document.documentElement.dataset.base || '.';
// Grouped navigation: [group, [[label, href, short description], ...]]. Labels double as boot(active) names.
export const NAV = [
  ['Learn', [['Course', 'course/index.html', 'Eight lessons with notebooks and graded checks'], ['Equations', 'action.html', 'Fourteen equations in action, animated and live'], ['Explorer', 'explorer.html', 'Every equation, nine live panels'],
    ['Gallery', 'gallery.html', 'All figures and animations'], ['Glossary', 'glossary.html', 'Every acronym, spelled out']]],
  ['Labs', [['Lattice', 'labs/lattice.html', 'Materials · crystal and NV center'], ['Heat', 'labs/heat.html', 'Materials · heat race'], ['Wafer', 'labs/wafer.html', 'Manufacturing · yield'],
    ['Fab', 'labs/fab.html', 'Manufacturing · process walkthrough'], ['Transistor', 'labs/transistor.html', 'Devices · I–V and ring oscillator'], ['Power', 'labs/power.html', 'Devices · EV inverter'],
    ['Chip', 'labs/cpu.html', 'Logic · program DIA-4'], ['Qubit', 'labs/qubit.html', 'Quantum · Bloch sphere'], ['Photon', 'labs/photon.html', 'Quantum · optical cycle'], ['Addressing', 'labs/addressing.html', 'Quantum · two qubits in one laser spot'], ['Gate bias', 'labs/bias.html', 'Quantum · why only CZ keeps the bias'], ['Entanglement', 'labs/entangle.html', 'Quantum · what shared pairs can and cannot send'],
    ['Error correction', 'labs/qec.html', 'Quantum · break the code'], ['Machine', 'labs/machine.html', 'Architecture · size a computer'], ['Stack', 'labs/stack.html', 'Architecture · chip stack'],
    ['Globe', 'labs/globe.html', 'Landscape · who is building it']]],
  ['Build', [['Build Ideas', 'ideas.html', 'Applications and builds from the library parts'], ['Tapeout', 'tapeout.html', 'What a diamond chip tapeout takes; the CMOS chip you can make now'], ['Blueprint', 'blueprint.html', 'The qubit tile as a schematic, not to scale'], ['Device Library', 'devices.html', '28 room-temperature quantum devices, evidence and build route'], ['Fab Journey', 'journey.html', 'Build it step by step, kitchen table to wafer'], ['Build program', 'build.html', 'P0 to P8, gates evaluated by code'], ['Process', 'process.html', '20-step cleanroom traveler'], ['Experiments', 'experiments.html', 'Ten experiments, US$100 and up'], ['Data Lab', 'datalab.html', 'Fit your own measurements']]],
  ['Trust', [['Confidence', 'confidence.html', 'Validation matrix and uncertainty'], ['Preprint', 'paper/adamas.pdf', 'PDF, every number generated'],
    ['Talk', 'talk.html', '12 animated slides with notes'], ['Poster', 'paper/poster.pdf', 'A0 with QR code']]],
];
export const LINKS = [['Home', 'index.html'], ...NAV.flatMap(([, items]) => items.map(([t, h]) => [t, h]))];
const LOGO = '<svg viewBox="0 0 32 32"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6ff3ff"/><stop offset="1" stop-color="#9d7bff"/></linearGradient></defs><path d="M8 4h16l6 8-14 17L2 12z" fill="url(#lg)"/><path d="M8 4l4 8 4-8 4 8 4-8M2 12h28M12 12l4 17 4-17" stroke="#05070d" stroke-width="1.2" fill="none" opacity=".5"/></svg>';

// Inline SVG icons (stroke drawings on a 24-unit grid, drawn for this site) instead of emoji and dingbat glyphs, which
// render differently on every platform and are read aloud by screen readers. Static markup uses data-icon="name"
// (before the label) or data-icon-end="name" (after it); boot() upgrades them. Scripts that relabel a button call label().
const ICONS = {
  play: '<path d="M7.5 5.5v13l10-6.5z" fill="currentColor"/>', pause: '<path d="M8.5 5.5v13M15.5 5.5v13" stroke-width="2.8"/>',
  stop: '<rect x="6.5" y="6.5" width="11" height="11" rx="1.5" fill="currentColor"/>', prev: '<path d="M14.5 6l-6 6 6 6"/>', next: '<path d="M9.5 6l6 6-6 6"/>',
  down: '<path d="M6 9.5l6 6 6-6"/>', download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>', plus: '<path d="M12 5v14M5 12h14"/>',
  print: '<path d="M7 9V4h10v5M7 17H5a1 1 0 0 1-1-1v-6a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1h-2M7 14h10v6H7z"/>',
  search: '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>', bolt: '<path d="M13 3L5 14h6l-1 7 8-11h-6z"/>',
  star: '<path d="M12 3.5l2.6 5.3 5.9.9-4.25 4.1 1 5.8L12 16.9l-5.25 2.7 1-5.8L3.5 9.7l5.9-.9z"/>',
};
export const icon = n => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${ICONS[n] || ''}</svg>`;
export function label(el, name, text, end = false) {
  if (!el) return; const t = String(text).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  el.innerHTML = end ? `${t} ${icon(name)}` : `${icon(name)} ${t}`;
}
function upgradeIcons(root = document) {
  root.querySelectorAll('[data-icon],[data-icon-end]').forEach(e => { if (e.querySelector('svg.icon')) return;
    const end = e.hasAttribute('data-icon-end'); label(e, end ? e.dataset.iconEnd : e.dataset.icon, e.textContent.trim(), end); });
}

export function mountNav(active) {
  const nav = document.createElement('nav'); nav.className = 'top'; nav.setAttribute('aria-label', 'Main');
  const group = NAV.find(([, items]) => items.some(([t]) => t === active));
  nav.innerHTML = `<a class="brand" href="${BASE}/index.html">${LOGO}ADAMAS</a>
    <button class="burger" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <div class="links">` + NAV.map(([g, items]) => `<div class="dd${group && group[0] === g ? ' on' : ''}"><button class="ddb" aria-expanded="false">${g} <i>${icon('down')}</i></button>
      <div class="ddm${items.length > 6 ? ' wide' : ''}">${items.map(([t, h, d]) => `<a href="${BASE}/${h}" class="${t === active ? 'on' : ''}"><b>${t === 'Chip' ? 'Diamond CPU' : t}</b><small>${d}</small></a>`).join('')}</div></div>`).join('') +
    `<button class="kbtn" id="openSearch" aria-label="Search (Ctrl K)">${icon('search')} Search <kbd>Ctrl K</kbd></button><a class="gh app" href="${BASE}/download.html">${icon('download')} App</a><a class="gh" href="https://github.com/Normansrule/adamas-diamond-framework">${icon('star')} GitHub</a></div>`;
  document.body.prepend(nav);
  const close = () => nav.querySelectorAll('.dd').forEach(d => { d.classList.remove('open'); d.querySelector('.ddb').setAttribute('aria-expanded', 'false'); });
  nav.querySelectorAll('.ddb').forEach(b => b.addEventListener('click', e => { e.stopPropagation(); const d = b.parentElement, was = d.classList.contains('open'); close(); if (!was) { d.classList.add('open'); b.setAttribute('aria-expanded', 'true'); } }));
  document.addEventListener('click', close); addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  const burger = nav.querySelector('.burger'); burger.addEventListener('click', e => { e.stopPropagation(); const o = nav.classList.toggle('mobile'); burger.setAttribute('aria-expanded', String(o)); });
  nav.querySelector('#openSearch').addEventListener('click', e => { e.stopPropagation(); import('./search.js').then(m => m.open(BASE)); });
  addEventListener('keydown', e => { if ((e.key === 'k' && (e.ctrlKey || e.metaKey)) || (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || ''))) { e.preventDefault(); import('./search.js').then(m => m.open(BASE)); } });
  const a = document.createElement('div'); a.className = 'aurora'; const g = document.createElement('div'); g.className = 'gridbg';
  document.body.prepend(g); document.body.prepend(a);
  mountFooter();
}

export function mountFooter() {
  if (document.querySelector('footer.site')) return;
  const f = document.createElement('footer'); f.className = 'site';
  f.innerHTML = `<div class="wrap fgrid">${NAV.map(([g, items]) => `<div><b>${g}</b>${items.slice(0, 7).map(([t, h]) => `<a href="${BASE}/${h}">${t === 'Chip' ? 'Diamond CPU' : t}</a>`).join('')}</div>`).join('')}
    <div><b>Project</b><a href="${BASE}/download.html">Desktop app</a><a href="https://github.com/Normansrule/adamas-diamond-framework">Source on GitHub</a><a href="https://github.com/Normansrule/adamas-diamond-framework/blob/main/CHANGELOG.md">Changelog</a>
    <a href="https://github.com/Normansrule/adamas-diamond-framework/blob/main/CITATION.cff">Cite this work</a><a href="https://github.com/Normansrule/adamas-diamond-framework/blob/main/references/REFERENCES.md">All references</a></div></div>
    <div class="wrap fnote">ADAMAS · MIT License · open research framework for diamond electronics and room-temperature quantum processors · every number is computed by the Python package and tested · press <kbd>Ctrl K</kbd> to search</div>`;
  document.body.appendChild(f);
}

export function spotlight() {
  document.addEventListener('pointermove', e => {
    for (const c of document.querySelectorAll('.card')) {
      const r = c.getBoundingClientRect(); c.style.setProperty('--mx', `${e.clientX - r.left}px`); c.style.setProperty('--my', `${e.clientY - r.top}px`);
    }
  });
}

export function ticker(el, to, { dur = 1600, fmt = x => Math.round(x).toLocaleString() } = {}) {
  const t0 = performance.now();
  const f = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 4); el.textContent = fmt(to * e); if (k < 1) requestAnimationFrame(f); };
  requestAnimationFrame(f);
}

// Sections marked .reveal rise in as they come into view. They are visible without this (no CSS hides them), and
// only sections that start below the screen move, triggered just before they enter it, so nothing blinks out.
export function reveal() {
  const els = [...document.querySelectorAll('.reveal')];
  if (!els.length || !motionOK() || !('IntersectionObserver' in window)) return;
  anime();                                               // start loading the library now, so it is ready on first scroll
  const below = els.filter(el => el.getBoundingClientRect().top > window.innerHeight);
  // A section already on screen when the observer fires (a restored scroll or a jump) is left as it is.
  const io = new IntersectionObserver(es => es.forEach(e => { if (!e.isIntersecting) return; io.unobserve(e.target);
    if (e.boundingClientRect.top >= window.innerHeight) riseIn([e.target], { y: 24, duration: 900 }); }),
    { rootMargin: '0px 0px 15% 0px' });
  below.forEach(el => io.observe(el));
}

export function onVisible(el, fn) {
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { fn(); io.disconnect(); } }), { threshold: .3 }); io.observe(el);
}

export function levels(root = document) {
  root.querySelectorAll('.levels').forEach(g => {
    const box = g.parentElement;
    g.querySelectorAll('button').forEach(b => b.onclick = () => {
      g.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
      box.querySelectorAll('.lvl').forEach(l => l.classList.toggle('on', l.dataset.l === b.dataset.l));
    });
    g.querySelector('button').click();
  });
}

export function copyButtons() {
  document.querySelectorAll('[data-copy]').forEach(b => b.onclick = async () => {
    const txt = document.getElementById(b.dataset.copy).innerText.replace(/^\$ /gm, '');
    try { await navigator.clipboard.writeText(txt); b.textContent = 'Copied'; setTimeout(() => b.textContent = 'Copy', 1400); } catch { b.textContent = 'Select and copy'; }
  });
}

export async function data(name = 'site.json') { const r = await fetch(`${BASE}/data/${name}`); return r.json(); }

export function scrollProgress() {
  const bar = document.createElement('div'); bar.className = 'scrollbar'; document.body.appendChild(bar);
  const f = () => { const h = document.documentElement, p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight); bar.style.transform = `scaleX(${p})`; };
  addEventListener('scroll', f, { passive: true }); f();
}

// Installable web app: register the service worker (works offline after the first visit) and keep the browser's
// install prompt so the Get-the-app page can offer an Install button. Skipped inside the desktop app (app:// scheme).
export let installPrompt = null;
export function pwa() {
  const L = window.location; if (typeof navigator === 'undefined' || !('serviceWorker' in navigator) || !L) return;
  if (!(L.protocol === 'https:' || L.hostname === 'localhost' || L.hostname === '127.0.0.1')) return;
  navigator.serviceWorker.register(`${BASE}/sw.js`).catch(() => {});
  addEventListener('beforeinstallprompt', e => { e.preventDefault(); installPrompt = e; document.dispatchEvent(new Event('adamas-installable')); });
}
export function boot(active) { mountNav(active); upgradeIcons(); spotlight(); levels(); copyButtons(); reveal(); scrollProgress(); pwa(); document.body.classList.add('ready');
  import('./glossary.js').then(m => { m.glossary(BASE); setTimeout(() => m.glossary(BASE), 1200); }).catch(() => {}); }

// small canvas helpers shared by labs
export function fitCanvas(c, h) {
  const dpr = Math.min(2, window.devicePixelRatio || 1), w = c.clientWidth; c.width = w * dpr; c.height = (h || c.clientHeight) * dpr;
  const g = c.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); return { g, w, h: h || c.clientHeight };
}
export function colormap(t) {          // 0..1 -> "inferno-like" rgb
  const s = [[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39], [252, 255, 164]];
  const x = Math.max(0, Math.min(.9999, t)) * (s.length - 1), i = Math.floor(x), f = x - i, a = s[i], b = s[i + 1];
  return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f];
}
