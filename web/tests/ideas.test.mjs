// Build Ideas: every card is drawn from the data of adamas.ideas, with its status, sources, route and warnings.
import { test } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { card, pick } from '../assets/ideas.js';
const D = JSON.parse(readFileSync(new URL('./ideas_golden.json', import.meta.url)));

test('each card shows the idea as proposed, what it rests on with its sources, and links every part', () => {
  for (const i of D.ideas) {
    const h = card(i, D);
    assert.ok(h.includes(`data-id="${i.id}"`) && h.includes('<span class="st proposed">proposed</span>'), i.id);
    assert.ok(h.includes(`<span class="st ${i.anchor.label}">`), `anchor label of ${i.id}`);
    for (const r of i.anchor.refs) assert.ok(h.includes(`[${r}]`), `${i.id} cites ${r}`);
    for (const p of i.parts) assert.ok(h.includes(`href="devices.html#${p}"`), `${i.id} links ${p}`);
    assert.strictEqual(h.includes('cryogenic temperature'), i.cryogenic, i.id);
    assert.ok(!/undefined|NaN/.test(h), i.id);
  }
});
test('a build that adds NV steps to a transistor flow shows the steps and the broken process rule', () => {
  const b = D.ideas.find(i => i.id === 'B02'), h = card(b, D);
  assert.ok(h.includes('skips S06, S07, S18') && h.includes('S08 hydrogen') && h.includes('to solve first'));
});
test('filters by domain and structure', () => {
  assert.strictEqual(pick(D, null, null).length, D.ideas.length);
  for (const d of D.domains) assert.ok(pick(D, d, null).every(i => i.domain === d));
  assert.ok(pick(D, 'computing', 'stack').every(i => i.domain === 'computing' && i.structure === 'stack'));
  assert.ok(pick(D, 'computing', null).length > 0);
});
