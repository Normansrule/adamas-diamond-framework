// Motion layer on anime.js (MIT, pinned to 4.5.0; loaded from the CDN, copied into vendor/ for the offline app).
// Three rules keep it honest and accessible:
//   1. Motion only moves, fades and draws. It never changes text or numbers, and every helper puts the DOM back as it found it.
//   2. Content is visible without it: nothing is hidden by CSS, so a blocked CDN or a script error leaves a static page.
//   3. It stays off when the reader asks the system for reduced motion, or turns it off on the page (remembered per browser).
// The URL is written out in full: the offline build finds this exact string and points it at vendor/anime/.
export const ANIME_URL = 'https://cdn.jsdelivr.net/npm/animejs@4.5.0/dist/bundles/anime.esm.min.js';
export const ANIME_VERSION = '4.5.0';                     // a test checks the URL above names this version
const KEY = 'adamas-motion';

export function systemReduced(win = globalThis.window) {
  try { return !!(win && win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch { return false; }
}
export function motionOK(win = globalThis.window) {
  if (!win) return false;
  try { if (win.localStorage && win.localStorage.getItem(KEY) === 'off') return false; } catch { /* storage blocked */ }
  return !systemReduced(win);
}
export function setMotion(on, win = globalThis.window) {
  try { win.localStorage.setItem(KEY, on ? 'on' : 'off'); } catch { /* storage blocked: the choice lasts for this page */ }
}

let lib = null;
// The anime.js module, or null when motion is off or the library cannot load.
export function anime(win = globalThis.window) {
  if (!motionOK(win)) return Promise.resolve(null);
  return (lib ??= import(ANIME_URL).catch(() => null));
}

// The library only if it is ready within ms: an entrance that would start after the content has already been
// on screen for a while is skipped, so the page never blinks out and back in.
export async function animeSoon(ms = 300, win = globalThis.window) {
  const t0 = Date.now(), A = await anime(win);
  return A && Date.now() - t0 <= ms ? A : null;
}

// The stroked elements a draw-in can use: geometry anime.js can measure, without a dash pattern of its own (those fade).
// Dashes may come from an attribute, an inline style or a stylesheet class, so the computed style decides.
export function dashed(e) {
  if (e.getAttribute('stroke-dasharray') || (e.style && e.style.strokeDasharray)) return true;
  try { const d = getComputedStyle(e).strokeDasharray; return !!d && d !== 'none'; } catch { return false; }
}
export function drawable(root, max = 600) {
  const ok = [...root.querySelectorAll('line,path,polyline,rect')].filter(e => e.getAttribute('stroke') !== 'none' && !dashed(e));
  return ok.length > max ? ok.slice(0, max) : ok;
}

const SAVED = ['pathLength', 'stroke-dasharray', 'stroke-dashoffset'];
export function snapshot(els) { return els.map(e => [e, SAVED.map(a => e.getAttribute(a)), e.style.strokeLinecap]); }
export function restore(snap) {
  for (const [e, vals, cap] of snap) {
    SAVED.forEach((a, k) => vals[k] === null ? e.removeAttribute(a) : e.setAttribute(a, vals[k]));
    e.style.strokeLinecap = cap;
  }
}

// Draw the lines of an SVG in, then fade in what cannot be drawn (text, fills, dashed lines).
export async function drawIn(svgEl, { duration = 1100, gap = 3, delay = 0 } = {}) {
  const A = await animeSoon(); if (!A || !svgEl) return null;
  const lines = drawable(svgEl), snap = snapshot(lines);
  const drawn = new Set(lines);
  const rest = [...svgEl.querySelectorAll('text,circle,ellipse,polygon,line,path,polyline,rect')].filter(e => !drawn.has(e));
  const total = duration + gap * lines.length;
  if (rest.length) A.animate(rest, { opacity: [0, 1], duration: 500, delay: A.stagger(Math.min(4, 1200 / rest.length), { start: delay + total * 0.55 }), ease: 'out(2)', onComplete: () => clean(rest) });
  if (!lines.length) return null;
  return A.animate(A.svg.createDrawable(lines), { draw: ['0 0', '0 1'], duration, delay: A.stagger(gap, { start: delay }), ease: 'inOut(3)',
    onComplete: () => restore(snap) });
}

// Remove the inline styles an entrance leaves behind, so the element is styled only by its stylesheet again.
export function clean(targets) { for (const e of targets) { e.style.removeProperty('opacity'); e.style.removeProperty('transform'); } }

// Rise and fade a set of elements in, one after another.
export async function riseIn(targets, { y = 18, gap = 60, delay = 0, duration = 700, from = 'first' } = {}) {
  const A = await animeSoon(); if (!A || !targets || !targets.length) return null;
  return A.animate(targets, { opacity: [0, 1], y: [y, 0], duration, delay: A.stagger(gap, { start: delay, from }), ease: 'out(3)', onComplete: () => clean(targets) });
}

// Words of a heading slide up out of a clip, then the split is reverted so the heading is plain text again.
export async function wordsUp(el, { gap = 45, delay = 0, chars = false } = {}) {
  const A = await animeSoon(); if (!A || !el) return null;
  const split = A.splitText(el, chars ? { chars: { wrap: 'clip' } } : { words: { wrap: 'clip' } });
  const parts = chars ? split.chars : split.words;
  if (!parts.length) { split.revert(); return null; }
  return A.animate(parts, { y: ['105%', '0%'], duration: 750, delay: A.stagger(gap, { start: delay }), ease: 'out(4)', onComplete: () => split.revert() });
}

// A grid of cards appears from a point (the clicked filter, or the centre) outwards.
export async function gridIn(cards, cols, { from = 'center' } = {}) {
  const A = await animeSoon(); if (!A || !cards.length) return null;
  const rows = Math.ceil(cards.length / Math.max(1, cols));
  return A.animate(cards, { opacity: [0, 1], scale: [0.94, 1], y: [14, 0], duration: 520,
    delay: A.stagger(38, { grid: [Math.max(1, cols), rows], from }), ease: 'out(3)', onComplete: () => clean(cards) });
}

// Columns of a CSS grid, read from layout (1 when unknown, e.g. in tests).
export function gridCols(el) {
  try { const t = getComputedStyle(el).gridTemplateColumns; const n = t ? t.split(' ').filter(Boolean).length : 1; return n > 0 ? n : 1; } catch { return 1; }
}
