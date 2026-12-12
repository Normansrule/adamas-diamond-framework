// Build Ideas (v0.60.0): one card per idea of adamas.ideas. Every field comes from the site data; this file only draws it.
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const st = s => `<span class="st ${s}">${s}</span>`;
export const pick = (D, dom, str) => D.ideas.filter(i => (!dom || i.domain === dom) && (!str || i.structure === str));
export function card(i, D) {
  const a = i.anchor, sname = D.structures[i.structure].split(':')[0], refs = r => r.map(x => '[' + esc(x) + ']').join(' ');
  const gaps = i.flow_gaps.length ? `<p class="warn">The ${esc(i.flow.replace('_', ' '))} flow skips ${esc(i.flow_gaps.join(', '))}; this build adds them.${i.flow_conflicts.length ? ' Then: ' + i.flow_conflicts.map(esc).join('; ') + ' (to solve first).' : ''}</p>` : '';
  const ext = i.extras.map(x => `<li>Extension step ${esc(x.id)} after ${esc(x.after)}: ${esc(x.title)} ${st(x.label)} <span class="ref">${refs(x.refs)}</span></li>`).join('');
  return `<article class="card idea" data-id="${esc(i.id)}"><div class="meta">${esc(i.id)} · ${esc(i.domain)} · ${esc(sname)}</div>
    <h2>${esc(i.title)} ${st(esc(i.label))}</h2><p>${esc(i.what)}</p>${i.cryogenic ? '<p class="warn">One part works only at cryogenic temperature.</p>' : ''}${i.caveat ? `<p class="warn">${esc(i.caveat)}</p>` : ''}${gaps}
    <ul><li>Rests on: ${esc(a.use)} (<a href="devices.html#${esc(a.device)}">${esc(a.device)}</a>) ${st(esc(a.label))} <span class="ref">${refs(a.refs)}</span></li>
    <li>Parts: ${i.parts_status.map(p => `<a href="devices.html#${esc(p.device)}" title="${esc(p.name)}">${esc(p.device)}</a> ${st(esc(p.status))}`).join(', ')}</li>
    <li>Route: ${esc(i.route.join(', ')) || 'assembly only'} <span class="ref">(<a href="process.html">traveler</a> variants: ${esc(i.variants.join(', '))})</span></li>${ext}
    <li>Machines: <span class="ref">${esc(i.atlas.join(', ')) || '—'}</span></li>
    <li>First test: ${esc(i.first_test)}</li></ul></article>`;
}
