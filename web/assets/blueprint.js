// Blueprint sheets (v0.56.0; layer thicknesses from the traveler in v0.57.0): draws the sheets of adamas.blueprint (site data "blueprint") as SVG. The geometry, status
// badges, numbers and label positions all come from Python; this file only draws them. Figures 67 and 68 use the same
// geometry; the web sheet leaves the parts list's numbers to the table under it.
// Every block that stands for a Device Library entry is a link to that entry, with its status in the accessible name.
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const STYLE = { mw: 'bp-w', dc: 'bp-w thin', green: 'bp-w dashdot', red: 'bp-w dashed', spin: 'bp-w dotted spin', link: 'bp-w longdash' };
const f1 = x => (+x).toFixed(1);

// Twin of adamas.blueprint.label_anchor: [x, y, vertical]. Vertical labels start 1.5 mm right of x; others are centered
// below. A hand-placed lab [left end, middle height] comes back as if it sat right of a vertical segment.
export function labelAnchor(w) {
  if (w.lab) return [w.lab[0] - 1.5, w.lab[1], true];
  let best = null, len = -1;
  for (let k = 0; k + 1 < w.points.length; k++) {
    const [a, b] = [w.points[k], w.points[k + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (l > len) { len = l; best = [a, b]; }
  }
  const [[x0, y0], [x1, y1]] = best;
  return [(x0 + x1) / 2, (y0 + y1) / 2, x0 === x1];
}

function block(b, href) {
  const { x, y, w, h } = b;
  if (b.kind === 'frame') return `<g class="bp-frame" aria-hidden="true"><rect x="${x}" y="${y}" width="${w}" height="${h}"/><text x="${x + 3}" y="${y + 5.2}">${esc(b.lines.join('  ·  '))}</text></g>`;
  const dashed = b.status === 'proposed' || b.status === 'cryogenic', cls = `bp-b ${b.kind}${dashed ? ' dashed' : ''}`;
  let t;
  if (b.kind === 'layer') t = `<text x="${x + 3}" y="${y + h / 2 + 0.9}" class="bp-t">${esc(b.lines[0])}${b.device ? `<tspan class="bp-id">   ${b.device} [${b.badge}]</tspan>` : ''}</text>`
    + (b.thick ? `<text x="${x + w - 3}" y="${y + h / 2 + 0.7}" class="bp-id" text-anchor="end" data-thick="${b.id}">${esc(b.thick)}</text>` : '');
  else if (b.kind === 'metal') t = `<text x="${x + w / 2}" y="${y + h / 2 + 0.8}" class="bp-t small" text-anchor="middle">${esc(b.lines[0])}</text>`;
  else {
    const lines = [...b.lines, ...(b.device ? [b.device] : [])];
    t = lines.map((s, k) => `<text x="${x + w / 2}" y="${f1(y + h / 2 + (k - (lines.length - 1) / 2) * 3.3 + 0.9)}" class="${k >= b.lines.length ? 'bp-id' : 'bp-t'}" text-anchor="middle">${esc(s)}</text>`).join('');
    if (b.badge) t += `<rect x="${x + w - 5}" y="${y}" width="5" height="4.6" class="bp-badge"/><text x="${x + w - 2.5}" y="${y + 3.4}" class="bp-badge-t" text-anchor="middle">${b.badge}</text>`;
  }
  const g = `<rect x="${x}" y="${y}" width="${w}" height="${h}"/>${t}`;
  if (!b.device || b.kind === 'metal') return `<g class="${cls}" role="img" aria-label="${esc(b.lines.join(' ') + (b.status ? ', ' + b.status : '') + (b.thick ? ', ' + b.thick : ''))}">${g}</g>`;
  const name = `${b.lines.join(' ')}, ${b.device}${b.status ? ', ' + b.status : ''}${b.thick ? ', ' + b.thick : ''}: open in the Device Library`;
  return `<a href="${href}#${b.device}" class="${cls}" aria-label="${esc(name)}" data-bp="${b.id}"><title>${esc(name)}</title>${g}</a>`;
}

function wire(w) {
  const pts = w.points.map(p => p.join(',')).join(' ');
  let s = `<g aria-hidden="true"><polyline points="${pts}" class="${STYLE[w.kind]}${w.proposed ? ' proposed' : ''}" data-wire="${w.from}-${w.to}"/>`;
  if (w.label && w.label.length) {
    const tag = [...w.label, ...(w.device ? [`${w.device} [${w.badge}]`] : [])], [lx, ly, v] = labelAnchor(w);
    s += tag.map((t, k) => v ? `<text x="${f1(lx + 1.5)}" y="${f1(ly + (k - (tag.length - 1) / 2) * 2.8 + 0.7)}" class="bp-wl">${esc(t)}</text>`
      : `<text x="${f1(lx)}" y="${f1(ly + 3.3 + 2.6 * k)}" class="bp-wl" text-anchor="middle">${esc(t)}</text>`).join('');
  }
  return s + '</g>';
}

function titleBlock(tb) {
  const rh = tb.h / tb.rows.length;
  return `<g class="bp-tb" role="group" aria-label="Title block"><rect x="${tb.x}" y="${tb.y}" width="${tb.w}" height="${tb.h}"/>` + tb.rows.map(([lab, val], k) => {
    const y = tb.y + k * rh;
    return `${k ? `<line x1="${tb.x}" x2="${tb.x + tb.w}" y1="${f1(y)}" y2="${f1(y)}"/>` : ''}<text x="${tb.x + 2}" y="${f1(y + rh / 2 + 0.7)}" class="bp-k">${esc(lab)}</text><text x="${tb.x + 19}" y="${f1(y + rh / 2 + 0.7)}" class="bp-v${lab === 'SCALE' ? ' strong' : ''}">${esc(val)}</text>`;
  }).join('') + '</g>';
}

// One sheet as an SVG string. href is the Device Library page relative to the page that shows the sheet.
export function sheetSVG(sheet, W = 420, H = 297, href = 'devices.html', kinds = null, notes = []) {
  let s = `<svg viewBox="0 0 ${W} ${H}" class="bp-sheet" role="group" aria-labelledby="bpT${sheet.id}"><title id="bpT${sheet.id}">${esc(sheet.title)}, sheet ${sheet.id}, not to scale</title>`;
  s += '<defs><marker id="bpArr" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L6 3 0 6z" class="bp-arr"/></marker></defs>';
  s += `<g aria-hidden="true"><rect width="${W}" height="${H}" class="bp-bg"/><g class="bp-grid">`;
  for (let g = 10; g <= W - 10; g += 10) s += `<line x1="${g}" x2="${g}" y1="10" y2="${H - 10}"/>`;
  for (let g = 10; g <= H - 10; g += 10) s += `<line y1="${g}" y2="${g}" x1="10" x2="${W - 10}"/>`;
  s += `</g><rect x="6" y="6" width="${W - 12}" height="${H - 12}" class="bp-border"/><rect x="10" y="10" width="${W - 20}" height="${H - 20}" class="bp-border thin"/>`;
  s += `<text x="18" y="23" class="bp-title">${esc(sheet.title)}</text><text x="${W - 18}" y="23" class="bp-nts" text-anchor="end">NOT TO SCALE</text></g>`;
  if (sheet.plan) {
    const p = sheet.plan;
    s += `<g role="group" aria-label="Plan view with the cut line A–A"><g class="bp-frame"><rect x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}"/><text x="${p.x + 3}" y="${p.y + 5}">${esc(p.title)}</text></g>`;
    for (const st of p.strips) { const [y0, y1] = st.full ? [p.y + 8, p.y + p.h - 2] : [p.cut_y - 8, p.cut_y + 8]; s += `<rect x="${st.x}" y="${y0}" width="${st.w}" height="${y1 - y0}" class="bp-b"/><text x="${st.x + st.w / 2}" y="${y0 + 3.6}" class="bp-t small" text-anchor="middle" data-strip="${st.id}">${esc(st.text)}</text>`; }
    for (const n of p.nvs) s += `<circle cx="${n.x}" cy="${n.y}" r="1.1" class="bp-nv"/>`;
    s += `<line x1="${p.x - 4}" x2="${p.x + p.w + 4}" y1="${p.cut_y}" y2="${p.cut_y}" class="bp-cut"/>` + [p.x - 7, p.x + p.w + 7].map(x => `<text x="${x}" y="${p.cut_y + 1.4}" class="bp-a" text-anchor="middle">A</text>`).join('') + '</g>';
  }
  s += (sheet.wires || []).map(wire).join('') + sheet.blocks.map(b => block(b, href)).join('');
  for (const n of sheet.nvs || []) s += `<circle cx="${n.x}" cy="${n.y}" r="1.6" class="bp-nv"><title>NV center</title></circle>`;
  for (const d of sheet.dims || []) {
    if ('y0' in d) s += `<line x1="${d.x}" x2="${d.x}" y1="${d.y0}" y2="${d.y1}" class="bp-dim" marker-start="url(#bpArr)" marker-end="url(#bpArr)"/><text x="${d.x - 2}" y="${d.y1 + 0.8}" class="bp-dt" text-anchor="end">${esc(d.text)}</text>`;
    else s += `<line x1="${d.x0}" x2="${d.x1}" y1="${d.y}" y2="${d.y}" class="bp-dim" marker-start="url(#bpArr)" marker-end="url(#bpArr)"/><text x="${(d.x0 + d.x1) / 2}" y="${d.y + 4}" class="bp-dt" text-anchor="middle">${esc(d.text)}</text>`;
  }
  for (const c of sheet.callouts || []) s += c.text.map((t, k) => `<text x="${c.x}" y="${f1(c.y + 3 * k + 0.7)}" class="bp-wl">${k ? '  ' : '◀ '}${esc(t)}</text>`).join('');
  if (sheet.dims) {
    s += `<text x="18" y="249" class="bp-k strong">DIMENSIONS (computed; the drawing is NOT TO SCALE, layers and depths are drawn large to be read)</text>`;
    for (const d of sheet.dims) d.note_lines.forEach((t, j) => { s += `<text x="18" y="${f1(d.note_y + 3.2 * j + 0.7)}" class="bp-wl">${esc(t)}</text>`; });
  }
  if (sheet.parts && kinds) {
    s += `<text x="18" y="211" class="bp-k strong">PARTS LIST: ${sheet.parts.length} Device Library entries, in the table below the sheet</text>`;
    sheet.parts.forEach((r, k) => { s += `<text x="${18 + 76 * Math.floor(k / 9)}" y="${218 + 6.4 * (k % 9)}" class="bp-wl">[${r.badge}] ${esc(r.device)} ${esc(r.name.length > 30 ? r.name.slice(0, 29) + '…' : r.name)}</text>`; });
    s += `<text x="246" y="211" class="bp-k strong">LINES</text>`;
    Object.entries(kinds).forEach(([k, m], j) => { const y = 215 + 6 * j;
      s += `<line x1="246" x2="256" y1="${y}" y2="${y}" class="${STYLE[k]}"/><text x="258" y="${y + 0.7}" class="bp-wl">${esc(m)}</text>`; });
    notes.forEach((t, j) => { s += `<text x="246" y="${f1(215 + 6 * Object.keys(kinds).length + 1.7 + 3 * j)}" class="bp-wl">${esc(t)}</text>`; });
  }
  if (sheet.title_block) s += titleBlock(sheet.title_block);
  return s + '</svg>';
}
