// Tapeout track (v0.62.0): draws the data of adamas.tapeout. Every number and label comes from the site data;
// this file only lays it out. The cross-section is a schematic, not to scale.
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const st = s => `<span class="st ${esc(s)}">${esc(s)}</span>`;
const refs = r => r.map(x => `[${esc(x)}]`).join(' ');

// Where an ADAMAS id leads on the site (unknown ids are shown as plain text).
export function link(id) {
  const to = /^QDL-\d+$/.test(id) ? `devices.html#${id}` : /^S\d+/.test(id) ? 'process.html' : /^P\d$/.test(id) ? 'build.html'
    : /^M\d+$/.test(id) ? 'build.html#atlas' : id === 'A1' ? 'experiments.html' : null;
  return to ? `<a href="${to}">${esc(id)}</a>` : esc(id);
}

export function needCard(n, D) {
  return `<article class="card need" data-id="${esc(n.id)}"><div class="meta">${esc(n.id)} · ${esc(D.access[n.access])}</div>
    <h3>${esc(n.need)} ${st(n.label)}</h3>
    <div class="cols"><div><p class="k">Silicon CMOS today</p><p>${esc(n.silicon)}</p></div>
    <div><p class="k">Diamond NV circuit today</p><p>${esc(n.diamond)}</p></div></div>
    <p class="ref">${refs(n.refs)} · ADAMAS: ${n.adamas.map(link).join(', ')}</p></article>`;
}

// Blocks on the chip and off it for one option.
export function split(D, opt) {
  const on = D.blocks.filter(b => b.on_chip[opt]), off = D.blocks.filter(b => !b.on_chip[opt]);
  return { on, off };
}
export function blockChip(b, opt) {
  const where = b.on_chip[opt] ? `on chip ${st(b.label)}` : `off chip: ${esc(b.off_chip)}`;
  return `<li class="blk" data-b="${esc(b.id)}"><b>${esc(b.name)}</b><span>${esc(b.what)}</span>${b.design ? `<span class="ref">Design: ${esc(b.design)} <a href="#seqH">below</a></span>` : ''}<span class="ref">${where}${b.refs.length ? ' · shown on chip by ' + refs(b.refs) : ' · not shown on an NV chip'}</span></li>`;
}

export function costHTML(D, opt) {
  const o = D.options[opt], p = D.plan[opt];
  const fee = opt === 'A' ? `${p.fee_eur.toLocaleString('en-US')} EUR` : `${p.fee_eur[0].toLocaleString('en-US')} to ${p.fee_eur[1].toLocaleString('en-US')} EUR`;
  const how = opt === 'A'
    ? `${p.size} analog project (${p.tiles} tiles), ${p.analog_pins} analog pins (ADAMAS choices); a sequencer at the maximum clock steps in ${p.step_ns} ns`
    : `a ${p.area_mm2} mm² die like [ibrahim2021], billed at ${p.billed_mm2} mm²`;
  return `<p class="meta">Option ${opt} · ${esc(o.name)} ${st(o.label)}</p><p class="fee">${fee}</p>
    <p class="ref">shuttle fee computed from [${esc(o.price_ref)}]: ${esc(how)}</p><p>${esc(o.why)}</p>${o.caveat ? `<p class="ref">${esc(o.caveat)}</p>` : ''}`;
}

// Cross-section of the proposed stack, schematic and not to scale. In A the filter is a separate sheet and the microwave
// comes from a loop on the board; in B both are in the chip's top metal.
export function stackSVG(D, opt) {
  const onB = id => D.blocks.find(b => b.id === id).on_chip[opt];
  const filterOn = onB('filter'), mwOn = onB('mwsource');
  const L = [];
  const lab = (x, y, t, cls = '') => L.push(`<text x="${x}" y="${y}" class="${cls}">${esc(t)}</text>`);
  const R = 318;                                            // right-hand label column
  L.push('<line x1="64" y1="14" x2="160" y2="74" class="beam"/>'); lab(70, 10, 'Green laser, off chip');
  L.push('<rect x="110" y="74" width="170" height="24" class="dia"/>'); lab(R, 90, 'Diamond, NV layer');
  for (let k = 0; k < 7; k++) L.push(`<circle cx="${130 + k * 22}" cy="93" r="2.4" class="nv"/>`);
  for (let k = 0; k < 3; k++) L.push(`<line x1="${152 + k * 44}" y1="97" x2="${152 + k * 44}" y2="150" class="red"/>`);
  if (!filterOn) { L.push('<rect x="110" y="102" width="170" height="8" class="sheet"/>'); lab(R, 109, 'Long-pass filter, off chip'); }
  L.push('<rect x="80" y="116" width="230" height="58" class="die"/>'); lab(R, 160, opt === 'A' ? 'CMOS die (sky130A)' : 'CMOS die (XH018)');
  if (filterOn) {
    for (let k = 0; k < 15; k++) L.push(`<line x1="${114 + k * 11}" y1="122" x2="${120 + k * 11}" y2="122" class="metal"/>`);
    lab(R, 122, 'Top metal: grating filter'); lab(R, 133, 'and microwave wires');
  }
  L.push('<rect x="120" y="150" width="140" height="12" class="pd"/>'); lab(124, 171, 'Photodiode', 'in small');
  L.push('<rect x="268" y="146" width="36" height="22" class="box"/>'); lab(270, 160, 'Amp+seq', 'in small');
  if (mwOn) { L.push('<rect x="86" y="146" width="28" height="22" class="box"/>'); lab(90, 160, 'PLL', 'in small'); }
  L.push('<rect x="20" y="182" width="290" height="16" class="board"/>'); lab(R, 194, 'Board');
  if (!mwOn) {
    L.push('<path d="M104 80 C 74 80, 74 100, 104 100" class="loop"/>'); L.push('<line x1="77" y1="90" x2="77" y2="182" class="loop"/>');
    L.push('<rect x="230" y="185" width="70" height="10" class="box"/>'); lab(234, 193, 'ADF4351', 'in small');
    lab(4, 56, 'Loop antenna,'); lab(4, 67, 'off chip');
  }
  return `<svg class="stack" viewBox="0 0 470 205" role="img" aria-label="Cross-section of option ${opt}, schematic and not to scale">${L.join('')}</svg>`;
}

export function bomRows(D) {
  return D.bom.map(r => `<tr><td>${esc(r.item)}</td><td class="num">${r.price.toLocaleString('en-US')} ${esc(r.currency)}</td><td class="ref">[${esc(r.source)}]</td><td>${esc(r.note)}</td></tr>`).join('');
}

// Timing diagram of one sequencer shot (v0.63.0), drawn from the Python model's output changes, which a test checks
// against the Verilog simulation. Lengths are short illustrative values, not the real program.
const ROWS4 = [['Laser gate', 0], ['Microwave gate', 1], ['Signal window', 2], ['Reference window', 3]];
export function levels(changes, bit, n) {
  const out = []; let v = 0, j = 0;
  for (let t = 0; t < n; t++) { while (j < changes.length && changes[j][0] === t) { const b = changes[j][1]; v = +b[b.length - 1 - bit]; j++; } out.push(v); }
  return out;
}
export function segLabels(demo) {
  const p = demo.params;
  const T = p.pi / 3, cp = n => n === 7 * T ? '7T' : n === 5 * T ? '5T' : n === T ? 'T' : null;   // CORPSE π (v0.68.0)
  return demo.segments.map(([l, m, n], i) => i === 0 ? 'laser' : i === 1 ? 'wait' : p.mode === 0 ? 'τ' : !m ? 'τ'
    : n === p.pi / 2 ? 'π/2' : p.corpse && cp(n) ? cp(n) : n === p.pi ? 'π' : 'τ');
}
export function timingSVG(name, demo) {
  const ROWS = demo.segments.some(s => s[3]) ? [...ROWS4, ['Phase −x', 6]] : ROWS4;
  const n = demo.steps, X0 = 120, W = 470, dx = W / n, H = 30, top = 26, L = [];
  const x = t => (X0 + t * dx).toFixed(1);
  let t = 1;                                   // registered outputs: the shot starts one step after run
  segLabels(demo).forEach((s, i) => { const len = demo.segments[i][2];
    L.push(`<text x="${x(t + len / 2)}" y="14" class="seglab">${esc(s)}</text><line x1="${x(t)}" y1="18" x2="${x(t)}" y2="${top + ROWS.length * H}" class="tick"/>`); t += len; });
  ROWS.forEach(([name, bit], r) => {
    const y0 = top + r * H + H - 6, y1 = top + r * H + 8, lv = levels(demo.changes, bit, n);
    let d = `M${x(0)} ${lv[0] ? y1 : y0}`;
    lv.forEach((v, k) => { const y = v ? y1 : y0; d += ` L${x(k)} ${y} L${x(k + 1)} ${y}`; });
    L.push(`<text x="4" y="${y0 - 4}" class="rowlab">${esc(name)}</text><path d="${d}" class="wave w${bit}"/>`);
  });
  return `<svg class="timing" viewBox="0 0 600 ${top + ROWS.length * H + 6}" role="img" aria-label="${esc(name)}: one shot of the sequencer, illustrative lengths">${L.join('')}</svg>`;
}
