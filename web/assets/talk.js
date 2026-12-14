// The talk as an animated web deck. Slide content comes from data/talk.json, which adamas.talk converts from
// paper/talk.tex with every number filled by the package, so the deck and the PDF share one source.
// Pure helpers are exported for tests; mountDeck() wires the page. Motion comes from motion.js and is optional.
import { anime, animeSoon, gridCols, motionOK, setMotion, systemReduced, snapshot, restore } from './motion.js';

export const clamp = (i, n) => Math.max(0, Math.min(n - 1, i | 0));
export const pad2 = k => String(k).padStart(2, '0');
export const counter = (i, n) => `${pad2(i + 1)} / ${pad2(n)}`;
export function fromHash(hash, n) {          // "#5" → slide index 4; anything else → 0
  const m = /^#(\d+)$/.exec(hash || ''); return m ? clamp(+m[1] - 1, n) : 0;
}
export function keyAction(key) {
  return ({ ArrowRight: 'next', PageDown: 'next', ' ': 'next', ArrowLeft: 'prev', PageUp: 'prev', Home: 'first', End: 'last',
    n: 'notes', N: 'notes', o: 'overview', O: 'overview', Escape: 'close', f: 'full', F: 'full' })[key] || null;
}
export function chainParts(text) {           // "materials → process → …" → ["materials", "process", …]
  const parts = String(text).split('→').map(s => s.trim()).filter(Boolean); return parts.length > 2 ? parts : null;
}
const strip = h => String(h).replace(/<[^>]+>/g, '');
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// Decorative diamond outline for the title slide (aria-hidden, not data).
const GEM = `<svg class="tk-gem" viewBox="0 0 200 170" aria-hidden="true" focusable="false"><g fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round">
<path d="M50 10h100l40 45-90 105L10 55z"/><path d="M10 55h180"/><path d="M50 10l25 45 25-45 25 45 25-45"/><path d="M75 55l25 105 25-105"/></g></svg>`;

export function slideHTML(s, n) {
  const notes = s.notes ? `<div class="tk-notes-body"><p><b>Say.</b> ${s.notes.say}</p><p><b>Likely question.</b> ${s.notes.ask}</p></div>` : '';
  const head = s.kind === 'title'
    ? `<div class="tk-titlepage">${GEM}<h1 class="tk-h">${s.title}</h1><p class="tk-sub">${s.subtitle}</p><p class="tk-by">${s.author}</p><p class="tk-inst">${s.institute}</p><p class="tk-date">${s.date}</p></div>`
    : `<header class="tk-head"><span class="tk-num">${pad2(s.n)}</span><h2 class="tk-h">${s.title}</h2><svg class="tk-rule" viewBox="0 0 400 4" preserveAspectRatio="none" aria-hidden="true"><line x1="0" y1="2" x2="400" y2="2" stroke="currentColor" stroke-width="3"/></svg></header><div class="tk-body">${s.html}</div>`;
  return `<section class="tk-slide${s.kind === 'title' ? ' is-title' : ''}" role="group" aria-roledescription="slide" aria-label="${s.n} of ${n}: ${esc(strip(s.title))}" hidden>${head}<template class="tk-notes-src">${notes}</template></section>`;
}

// Slide 3's "a → b → c" line becomes a chain of chips with connectors.
function chainify(root) {
  root.querySelectorAll('.tk-center').forEach(c => {
    const parts = chainParts(c.textContent); if (!parts) return;
    c.classList.add('tk-chain'); c.setAttribute('aria-label', parts.join(', then '));
    c.innerHTML = parts.map((p, k) => `<span class="tk-step">${k ? '<span class="tk-link" aria-hidden="true"><svg viewBox="0 0 30 10"><line x1="0" y1="5" x2="30" y2="5" stroke="currentColor" stroke-width="2"/></svg></span>' : ''}<span class="tk-chip">${esc(p)}</span></span>`).join('');
  });
}

const STYLED = '.tk-fig, .tk-fig img, .tk-chip, .tk-link, li, tr, p, .tk-num, em.hl, .tk-h';
function clearStyles(el) {
  for (const e of [el, ...el.querySelectorAll(STYLED)]) for (const k of ['transform', 'opacity', 'clip-path', 'letter-spacing', 'background-size']) e.style.removeProperty(k);
}

// One entrance runs at a time. stop() puts the slide back exactly as the static page renders it: the timeline is
// reverted, split headings are un-split, and the drawn lines get their own attributes back.
let live = null;
function stop() {
  if (!live) return; const L = live; live = null;
  try { L.tl && L.tl.revert(); } catch { /* already finished */ }
  L.splits.forEach(x => x.revert()); restore(L.snap); clearStyles(L.el);
}

async function enter(el, dir, first, isCurrent) {
  const A = await (first ? animeSoon(400) : anime()); if (!A || !isCurrent()) return;
  stop();
  const { stagger, createTimeline, svg, splitText } = A;
  const lines = [...el.querySelectorAll('.tk-rule line, .tk-gem path')];
  const L = live = { el, splits: [], snap: snapshot(lines), tl: null };
  const tl = L.tl = createTimeline({ defaults: { ease: 'out(3)' } });
  tl.add(el, { opacity: [0, 1], x: [dir * 36, 0], duration: 420 });
  const h = el.querySelector('.tk-h');
  if (h && el.classList.contains('is-title')) {
    // A gradient title is text clipped to a background, which goes blank if its letters move on their own:
    // wipe the whole heading in and let its tracking settle instead.
    tl.add(h, { clipPath: ['inset(0% 100% 0% 0%)', 'inset(0% 0% 0% 0%)'], letterSpacing: ['0.08em', '-0.02em'], duration: 1300, ease: 'inOut(4)' }, 60);
  } else if (h) {
    const split = splitText(h, { words: { wrap: 'clip' } }); L.splits.push(split);
    tl.add(split.words, { y: ['110%', '0%'], duration: 700, ease: 'out(4)', delay: stagger(45) }, 80);
  }
  const rule = el.querySelector('.tk-rule line'); if (rule) tl.add(svg.createDrawable(rule), { draw: ['0 0', '0 1'], duration: 700, ease: 'inOut(3)' }, 200);
  const gem = el.querySelectorAll('.tk-gem path'); if (gem.length) tl.add(svg.createDrawable(gem), { draw: ['0 0', '0 1'], duration: 1400, ease: 'inOut(3)', delay: stagger(120) }, 0);
  const items = el.querySelectorAll('.tk-pts > li, .tk-table tr, .tk-sub, .tk-by, .tk-inst, .tk-date, .tk-num');
  if (items.length) tl.add(items, { opacity: [0, 1], y: [16, 0], duration: 560, delay: stagger(70) }, 320);
  const chips = el.querySelectorAll('.tk-chip, .tk-link'); if (chips.length) tl.add(chips, { opacity: [0, 1], scale: [0.7, 1], duration: 480, delay: stagger(70), ease: 'outBack(1.6)' }, 300);
  const figs = el.querySelectorAll('.tk-fig');
  if (figs.length) tl.add(figs, { clipPath: ['inset(0% 100% 0% 0%)', 'inset(0% 0% 0% 0%)'], duration: 900, ease: 'inOut(4)', delay: stagger(150) }, 260);
  const imgs = el.querySelectorAll('.tk-fig img'); if (imgs.length) tl.add(imgs, { scale: [1.08, 1], duration: 1400, ease: 'out(3)' }, 260);
  const hl = el.querySelectorAll('em.hl'); if (hl.length) tl.add(hl, { backgroundSize: ['0% 100%', '100% 100%'], duration: 600, delay: stagger(110) }, 700);
  tl.then(() => { if (live === L) { live = null; L.splits.forEach(x => x.revert()); restore(L.snap); clearStyles(el); } });
}

export function mountDeck(D, $ = id => document.getElementById(id)) {
  const S = D.slides, n = S.length, stage = $('stage');
  stage.innerHTML = S.map(s => slideHTML(s, n)).join('');
  chainify(stage);
  const els = [...stage.querySelectorAll('.tk-slide')];
  $('ovgrid').innerHTML = S.map((s, k) => `<button class="tk-mini" data-k="${k}" id="mini${k}"><span>${pad2(k + 1)}</span>${esc(strip(s.title))}</button>`).join('');
  let cur = -1, seq = 0;
  function go(i, fromHashChange = false) {
    i = clamp(i, n); if (i === cur) return;
    stop();
    const dir = i > cur ? 1 : -1; if (cur >= 0) els[cur].hidden = true;
    cur = i; els[i].hidden = false;
    $('count').textContent = counter(i, n);
    $('bar').style.transform = `scaleX(${(i + 1) / n})`;
    $('live').textContent = `Slide ${i + 1} of ${n}: ${strip(S[i].title)}`;
    $('notesBody').innerHTML = els[i].querySelector('.tk-notes-src').innerHTML || '<p>No notes for this slide.</p>';
    $('prev').disabled = i === 0; $('next').disabled = i === n - 1;
    document.querySelectorAll('.tk-mini').forEach((b, k) => b.classList.toggle('on', k === i));
    if (!fromHashChange) { try { window.history.replaceState(null, '', `#${i + 1}`); } catch { /* file:// */ } }
    const token = ++seq; enter(els[i], dir, token === 1, () => token === seq);
  }
  let shown = false;   // the first key press or click brings the whole deck into view
  const act = a => { if (!shown) { shown = true; const r = $('deck').getBoundingClientRect(); if (r.top < 0 || r.bottom > window.innerHeight) $('deck').scrollIntoView?.({ block: 'start', behavior: motionOK() ? 'smooth' : 'auto' }); }
    return actions(a); };
  const actions = a => ({ next: () => go(cur + 1), prev: () => go(cur - 1), first: () => go(0), last: () => go(n - 1),
    notes: () => toggleNotes(), overview: () => toggleOverview(), close: () => toggleOverview(false), full: () => full() })[a]?.();
  function toggleNotes(on) {
    const p = $('notes'), show = on ?? p.hidden; p.hidden = !show; $('notesBtn').setAttribute('aria-pressed', show);
    if (show) anime().then(A => A && A.animate(p, { x: [40, 0], opacity: [0, 1], duration: 380, ease: 'out(3)' }));
  }
  function toggleOverview(on) {
    const o = $('overview'), show = on ?? o.hidden; o.hidden = !show; $('ovwBtn').setAttribute('aria-pressed', show);
    if (show) {
      const cols = gridCols($('ovgrid'));
      anime().then(A => A && A.animate(o.querySelectorAll('.tk-mini'), { opacity: [0, 1], scale: [0.8, 1], duration: 480, ease: 'out(3)',
        delay: A.stagger(35, { grid: [cols, Math.ceil(n / cols)], from: cur }) }));
      o.querySelector('.tk-mini.on')?.focus();
    } else if (o.contains(document.activeElement)) $('ovwBtn').focus();
  }
  function full() { const d = document; if (d.fullscreenElement) d.exitFullscreen?.(); else $('deck').requestFullscreen?.()?.catch?.(() => {}); }
  $('next').onclick = () => act('next'); $('prev').onclick = () => act('prev');
  $('notesBtn').onclick = () => act('notes'); $('ovwBtn').onclick = () => act('overview'); $('fullBtn').onclick = () => act('full');
  $('ovgrid').onclick = e => { const b = e.target.closest('.tk-mini'); if (b) { toggleOverview(false); go(+b.dataset.k); } };
  const mb = $('motionBtn'), paint = () => {
    if (systemReduced()) { mb.disabled = true; mb.setAttribute('aria-pressed', 'false'); mb.textContent = 'Motion off (system setting)'; return; }
    const on = motionOK(); mb.setAttribute('aria-pressed', on); mb.textContent = on ? 'Motion on' : 'Motion off';
  };
  mb.onclick = () => { setMotion(!motionOK()); if (!motionOK()) stop(); paint(); }; paint();
  // Keys that scroll the page (Space, Page Up/Down, Home, End) only drive the deck when focus is inside it or it is
  // full screen; the arrow and letter keys also work from the page body while the deck is on screen.
  const SCROLL_KEYS = new Set([' ', 'PageUp', 'PageDown', 'Home', 'End']);
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    if (e.key === ' ' && e.target.tagName === 'BUTTON') return;
    const a = keyAction(e.key); if (!a) return;
    const deck = $('deck'), full = !!document.fullscreenElement, inside = deck.contains(e.target);
    if (!full && !inside && (e.target !== document.body || SCROLL_KEYS.has(e.key))) return;
    const r = deck.getBoundingClientRect(); if (!full && !inside && (r.bottom <= 0 || r.top >= window.innerHeight)) return;
    if (!$('overview').hidden && /^(next|prev|first|last)$/.test(a)) return;   // the overview is open: pick a slide there
    e.preventDefault(); act(a);
  });
  let x0 = null;
  stage.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener('touchend', e => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null; if (Math.abs(dx) > 50) act(dx < 0 ? 'next' : 'prev'); });
  window.addEventListener('hashchange', () => go(fromHash(window.location.hash, n), true));
  go(fromHash(window.location.hash, n));
  return { go, get index() { return cur; }, n };
}
