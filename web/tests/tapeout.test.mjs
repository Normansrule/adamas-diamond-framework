// Tapeout track: cards, block lists, costs and the cross-section are drawn from the data of adamas.tapeout.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { needCard, split, blockChip, costHTML, stackSVG, bomRows, link, levels, segLabels, timingSVG } from '../assets/tapeout.js';
const D = JSON.parse(readFileSync(new URL('./tapeout_golden.json', import.meta.url)));

test('each need shows both sides, its label, access and every source', () => {
  for (const n of D.needs) {
    const h = needCard(n, D);
    assert.ok(h.includes(`data-id="${n.id}"`) && h.includes(`<span class="st ${n.label}">`), n.id);
    assert.ok(h.includes(D.access[n.access]), n.id);
    for (const r of n.refs) assert.ok(h.includes(`[${r}]`), `${n.id} cites ${r}`);
    assert.ok(!/undefined|NaN/.test(h), n.id);
  }
  assert.ok(needCard(D.needs.find(n => n.id === 'T6'), D).includes('Cryogenic only'));
});

test('the option switch moves the microwave source and filter onto the die, never the laser', () => {
  const a = split(D, 'A'), b = split(D, 'B'), ids = l => l.map(x => x.id);
  assert.ok(ids(a.off).includes('mwsource') && ids(b.on).includes('mwsource'));
  assert.ok(ids(a.off).includes('filter') && ids(b.on).includes('filter'));
  assert.ok(ids(a.off).includes('laser') && ids(b.off).includes('laser'));
  assert.equal(a.on.length + a.off.length, D.blocks.length);
  for (const x of a.off) assert.ok(blockChip(x, 'A').includes('off chip: ') && !blockChip(x, 'A').includes('off chip: <'), x.id);
  assert.ok(blockChip(D.blocks.find(x => x.id === 'frontend'), 'A').includes('not shown on an NV chip'));
});

test('costs are the computed fees and the cross-section follows the option', () => {
  assert.ok(costHTML(D, 'A').includes(`${D.plan.A.fee_eur} EUR`) && costHTML(D, 'A').includes('[tinytapeout2026]'));
  assert.ok(costHTML(D, 'B').includes('10,800 to 11,260 EUR') && costHTML(D, 'B').includes('[europractice2026]'));
  for (const o of ['A', 'B']) assert.ok(costHTML(D, o).includes('st proposed'));
  assert.ok(stackSVG(D, 'A').includes('Long-pass filter, off chip') && stackSVG(D, 'A').includes('ADF4351'));
  assert.ok(!stackSVG(D, 'B').includes('ADF4351') && stackSVG(D, 'B').includes('PLL') && stackSVG(D, 'B').includes('Top metal'));
  for (const o of ['A', 'B']) assert.ok(stackSVG(D, o).includes('not to scale'));
});

test('bill of materials shows each price in its own currency and links resolve', () => {
  const h = bomRows(D);
  assert.ok(h.includes('360 EUR') && h.includes('865 USD') && h.includes('6,495 USD') && !/total/i.test(h));
  assert.ok(link('QDL-27').includes('devices.html#QDL-27') && link('M52').includes('build.html#atlas') && link('S06').includes('process.html'));
  assert.equal(link('S01–S19').includes('<a'), true);
  assert.equal(link('PDK-0'), 'PDK-0');
});


const Q = JSON.parse(readFileSync(new URL('./nvseq_golden.json', import.meta.url)));
test('the sequencer timing diagram follows the simulated output changes', () => {
  for (const [name, d] of Object.entries(Q.demos)) {
    const p = d.params, laser = levels(d.changes, 0, d.steps), mw = levels(d.changes, 1, d.steps), sig = levels(d.changes, 2, d.steps);
    assert.equal(laser[0], 0, name);                                   // registered outputs: the shot starts at step 1
    assert.equal(laser.slice(1, 1 + p.init).every(v => v === 1), true, name);
    assert.equal(sig.slice(1, 1 + p.win).every(v => v === 1) && sig[1 + p.win] === 0, true, name);
    const mwSteps = mw.reduce((a, b) => a + b, 0);
    assert.equal(mwSteps, d.segments.filter(s => s[1]).reduce((a, s) => a + s[2], 0), name);
    const h = timingSVG(name, d);
    assert.ok(h.includes('illustrative') && !/NaN|undefined/.test(h), name);
  }
  assert.deepEqual(segLabels(Q.demos['Hahn echo']), ['laser', 'wait', 'π/2', 'τ', 'π', 'τ', 'π/2']);
  assert.deepEqual(segLabels(Q.demos['Ramsey']), ['laser', 'wait', 'π/2', 'τ', 'π/2']);
  assert.deepEqual(segLabels(Q.demos['Rabi']), ['laser', 'wait', 'τ']);
  assert.deepEqual(segLabels(Q.demos['Hahn echo with a CORPSE π']), ['laser', 'wait', 'π/2', 'τ', '7T', '5T', 'T', 'τ', 'π/2']);
  const c = Q.demos['Hahn echo with a CORPSE π'], ph = levels(c.changes, 6, c.steps);
  assert.equal(ph.reduce((a, b) => a + b, 0), 5 * c.params.pi / 3);            // the phase output is high for the 5T turn only
  assert.ok(timingSVG('c', c).includes('Phase −x') && !timingSVG('e', Q.demos['Hahn echo']).includes('Phase −x'));
  assert.equal(Q.results.flip_flops, 195);
});
