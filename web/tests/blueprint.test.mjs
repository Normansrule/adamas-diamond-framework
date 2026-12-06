// Blueprint sheets: the browser renderer draws every block, wire and label that adamas.blueprint lays out.
import { test } from 'node:test';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
import { sheetSVG, labelAnchor } from '../assets/blueprint.js';
const G = JSON.parse(readFileSync(new URL('./blueprint_golden.json', import.meta.url)));

test('label anchors match Python', () => {
  G.sheets.forEach((sh, i) => (sh.wires || []).forEach((w, k) => {
    const [x, y, v] = labelAnchor(w), [px, py, pv] = G.anchors[i][k];
    assert.ok(Math.abs(x - px) < 1e-9 && Math.abs(y - py) < 1e-9 && v === pv, `${w.from}->${w.to}`);
  }));
});
test('every device block links to its Device Library entry and every wire is drawn', () => {
  for (const sh of G.sheets) {
    const svg = sheetSVG(sh, G.w, G.h, 'devices.html', G.wire_kinds);
    for (const b of sh.blocks.filter(b => b.device && !['metal', 'frame'].includes(b.kind))) {
      const m = svg.match(new RegExp(`<a href="devices\\.html#${b.device}"[^>]*data-bp="${b.id}"[^>]*>(.*?)</a>`));
      assert.ok(m, b.id);
      if (b.badge && b.kind === 'block') assert.ok(m[1].includes(`class="bp-badge-t" text-anchor="middle">${b.badge}</text>`), `badge of ${b.id}`);
    }
    assert.strictEqual((svg.match(/<polyline /g) || []).length, (sh.wires || []).length);
    assert.ok(svg.includes('NOT TO SCALE'));
    assert.ok(!/undefined|NaN/.test(svg));
  }
});
test('status badges and accessible names come from the data', () => {
  const sh = G.sheets[0], svg = sheetSVG(sh, G.w, G.h, 'devices.html', G.wire_kinds);
  for (const b of sh.blocks.filter(b => b.badge && !b.device)) assert.ok(svg.includes(`aria-label="${b.lines.join(' ')}, ${b.status}"`), b.id);
  assert.ok(svg.includes('QDL-11, cryogenic: open in the Device Library'));
  assert.ok(svg.includes(`PARTS LIST: ${sh.parts.length} Device Library entries`));
});
test('sheet 2 draws its plan view, labeled strips, cut line and computed dimensions', () => {
  const sh = G.sheets[1], svg = sheetSVG(sh, G.w, G.h);
  for (const st of sh.plan.strips) assert.ok(svg.includes(`data-strip="${st.id}"`));
  assert.ok(svg.includes('class="bp-cut"') && (svg.match(/class="bp-a"/g) || []).length === 2);
  for (const d of sh.dims) assert.ok(svg.includes(d.text.replace('≤', '≤')));
  assert.strictEqual((svg.match(/class="bp-dim"/g) || []).length, sh.dims.length);
});
test('sheet 2 prints each layer thickness from the traveler, also in the accessible names', () => {
  const sh = G.sheets[1], svg = sheetSVG(sh, G.w, G.h);
  for (const b of sh.blocks.filter(b => b.kind === 'layer')) {
    assert.ok(svg.includes(`data-thick="${b.id}">${b.thick.replace(/&/g, '&amp;')}</text>`), b.id);
    assert.ok(svg.includes(`, ${b.thick}: open in the Device Library`), `name of ${b.id}`);
  }
  for (const b of sh.blocks.filter(b => b.kind === 'metal'))
    assert.ok(svg.includes(`aria-label="${b.lines.join(' ')}, ${b.status}, ${b.thick}"`), `name of metal ${b.id}`);
  assert.ok(svg.includes('50 to 100 nm (S03)') && svg.includes('Ti/Au 20/130 nm (S16, example)'));
  assert.strictEqual(sh.thicknesses.length, sh.blocks.length);
  assert.ok(sh.nv_cap.inside && sh.nv_cap.margin_nm > 0);
});
