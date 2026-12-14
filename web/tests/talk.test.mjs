// Talk deck helpers and the motion layer's rules (reduced motion, no dash-pattern clobbering, one pinned version).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { JSDOM } from 'jsdom';
import { clamp, counter, fromHash, keyAction, chainParts, slideHTML } from '../assets/talk.js';
import { motionOK, anime, drawable, ANIME_VERSION, ANIME_URL } from '../assets/motion.js';

const fakeWin = ({ reduce = false, stored = null, throws = false } = {}) => ({
  matchMedia: q => { if (throws) throw new Error('no'); return { matches: reduce && q.includes('reduce') }; },
  localStorage: { getItem: () => stored, setItem() {} },
});

test('navigation helpers stay inside the deck', () => {
  assert.equal(clamp(-3, 12), 0); assert.equal(clamp(40, 12), 11); assert.equal(clamp(4, 12), 4);
  assert.equal(fromHash('#5', 12), 4); assert.equal(fromHash('#99', 12), 11); assert.equal(fromHash('#x', 12), 0); assert.equal(fromHash('', 12), 0);
  assert.equal(counter(2, 12), '03 / 12');
  assert.equal(keyAction('ArrowRight'), 'next'); assert.equal(keyAction(' '), 'next'); assert.equal(keyAction('ArrowLeft'), 'prev');
  assert.equal(keyAction('n'), 'notes'); assert.equal(keyAction('o'), 'overview'); assert.equal(keyAction('q'), null);
  assert.deepEqual(chainParts(' a → b → c '), ['a', 'b', 'c']); assert.equal(chainParts('a → b'), null);
});

test('a slide is labeled for screen readers and its label is escaped', () => {
  const h = slideHTML({ kind: 'frame', n: 3, title: 'A &lt;b&gt; "q"', html: '<p>x</p>', notes: null }, 12);
  const doc = new JSDOM(h).window.document, sec = doc.querySelector('section');
  assert.equal(sec.getAttribute('aria-roledescription'), 'slide');
  assert.equal(sec.getAttribute('aria-label'), '3 of 12: A &lt;b&gt; "q"');
  assert.ok(sec.hasAttribute('hidden'));
});

test('motion is off for reduced motion or when turned off, and on otherwise', async () => {
  assert.equal(motionOK(fakeWin()), true);
  assert.equal(motionOK(fakeWin({ reduce: true })), false);
  assert.equal(motionOK(fakeWin({ stored: 'off' })), false);
  assert.equal(motionOK(fakeWin({ throws: true })), true);
  assert.equal(motionOK(undefined), false);
  assert.equal(await anime(fakeWin({ reduce: true })), null);   // never loads the library when motion is off
});

test('draw-in skips dashed and unstroked lines, which keep their own pattern', () => {
  const doc = new JSDOM('<svg><line id="a" stroke="#000"/><line id="b" stroke="#000" stroke-dasharray="4 3"/><path id="c" style="stroke-dasharray:2"/><rect id="d" stroke="none"/><circle id="e"/></svg>').window.document;
  assert.deepEqual(drawable(doc.querySelector('svg')).map(e => e.id), ['a']);
  const W2 = new JSDOM('<style>.d{stroke-dasharray:2 1}</style><svg><line id="p" class="d" stroke="#000"/><line id="q" stroke="#000"/></svg>').window;
  globalThis.getComputedStyle = W2.getComputedStyle.bind(W2);          // dashes set by a stylesheet class count too
  try { assert.deepEqual(drawable(W2.document.querySelector('svg')).map(e => e.id), ['q']); } finally { delete globalThis.getComputedStyle; }
});

test('one pinned anime.js version everywhere: motion.js, package.json, and the offline vendor list', () => {
  const pkg = JSON.parse(fs.readFileSync(new URL('../package.json', import.meta.url)));
  assert.equal(pkg.devDependencies.animejs, ANIME_VERSION);
  assert.match(ANIME_VERSION, /^\d+\.\d+\.\d+$/);
  assert.ok(ANIME_URL.includes(`animejs@${ANIME_VERSION}/`));
  const site = fs.readFileSync(new URL('../../adamas/site.py', import.meta.url), 'utf8');
  assert.ok(site.includes(ANIME_URL), 'adamas/site.py VENDOR must list the same CDN URL');
  const src = fs.readFileSync(new URL('../assets/motion.js', import.meta.url), 'utf8');
  assert.ok(src.includes(`'${ANIME_URL}'`), 'motion.js must spell the URL out, or the offline build cannot rewrite it');
  assert.ok(fs.existsSync(new URL('../node_modules/animejs/dist/bundles/anime.esm.min.js', import.meta.url)) || !fs.existsSync(new URL('../node_modules', import.meta.url)));
});
