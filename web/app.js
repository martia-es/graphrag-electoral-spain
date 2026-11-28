/* UI estática de programas electorales. Datos en data/ (scripts/exportar_sitio_estatico.py). */
const COLORS = { PP: '#2563EB', PSOE: '#DB2777', VOX: '#0D9488', Sumar: '#C2410C', Podemos: '#A16207', 'Frente Amplio': '#475569' };
const FALLBACK = ['#0369A1', '#B45309', '#4D7C0F', '#9D174D'];
const PAGE = 8, MAS = 20, MAX_RES = 50;

const state = { data: null, byId: {}, tema: null, a: null, b: null, ptab: null, abiertos: null, mas: {}, verTodo: false, q: '', sparty: '', stema: '', gtipo: 'todas' };
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const color = (p) => COLORS[p] || FALLBACK[[...p].reduce((a, c) => a + c.charCodeAt(0), 0) % FALLBACK.length];
const dot = (p) => `<span class="dot" style="background:${color(p)}"></span>`;
const tagParty = (p) => `<span class="tag" style="--c:${color(p)}">${esc(p)}</span>`;
const url = (id) => '#/propuesta/' + encodeURIComponent(id);
const chev = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
const info = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>';
const crumb = (...p) => `<nav class="crumb" aria-label="Ruta">${p.join('<span aria-hidden="true">/</span>')}</nav>`;
const page = (html) => `<div class="page">${html}</div>`;

/* ---------- datos derivados ---------- */
const propsDe = (tema) => state.data.propuestas.filter((p) => p.tema === tema);
const debatesEn = (tema) => state.data.debates.filter((d) => state.byId[d.source]?.tema === tema);
const esCo = (x) => x.tipo === 'COINCIDE_CON';
const nombreRel = (x) => (x.revision_asistente === 'coincidencia_parcial' ? 'Coincidencia parcial' : esCo(x) ? 'Posible coincidencia' : 'Posible oposición');
const tagRel = (x) => `<span class="tag ${esCo(x) ? 'co' : 'op'}">${nombreRel(x)}</span>`;
const auto = (x) => (x.estado === 'pendiente_revision' ? '<span>Detectada automáticamente, sin revisión humana</span>' : '');
const unicos = (arr) => { const v = new Set(); return arr.filter((e) => { const k = e.toLowerCase(); return v.has(k) ? false : v.add(k); }); };
const chips = (arr, act) => `<span class="chips">${unicos(arr).map((e) => (act ? `<button type="button" class="tag plain" data-act="ent" data-v="${esc(e)}">${esc(e)}</button>` : `<span class="tag plain">${esc(e)}</span>`)).join('')}</span>`;
const select = (id, valor, opciones, vacio) => `<select id="${id}" data-sel="${id}" aria-label="${esc(id)}">${vacio ? `<option value="">${esc(vacio)}</option>` : ''}${opciones.map((o) => `<option value="${esc(o)}"${o === valor ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select>`;

function fila(q, extra = '', conPartido = true) {
  return `<a class="row" href="${url(q.id)}">${conPartido || extra ? `<span class="meta">${conPartido ? tagParty(q.partido) : ''}${extra}</span>` : ''}<span class="x">${esc(q.texto)}</span>${q.entidades?.length ? chips(q.entidades) : ''}</a>`;
}

async function init() {
  try {
    const r = await fetch('data/graph.json');
    if (!r.ok) throw new Error(r.status);
    state.data = await r.json();
  } catch (e) {
    $('#view').innerHTML = page('<div class="err">No se pudieron cargar los datos. Genera <b>web/data</b> con <code>make sitio</code> y sirve <b>web/</b> con un servidor estático (<code>make web</code>).</div>');
    return;
  }
  const d = state.data;
  d.propuestas.forEach((p) => { state.byId[p.id] = p; });
  /* una propuesta con varios temas aparece una vez por tema: los totales cuentan IDs únicos */
  const porPartido = {};
  Object.values(state.byId).forEach((p) => { porPartido[p.partido] = (porPartido[p.partido] || 0) + 1; });
  d.partidos.forEach((x) => { x.total_propuestas = porPartido[x.nombre] || 0; });
  state.total = Object.keys(state.byId).length;
  const names = d.partidos.map((p) => p.nombre);
  state.tema = [...d.temas].sort((a, b) => b.total_propuestas - a.total_propuestas)[0]?.nombre;
  state.a = names.includes('PP') ? 'PP' : names[0];
  state.b = names.includes('PSOE') ? 'PSOE' : names[1];
  state.ptab = state.a;
  $('#side-parties').innerHTML = d.partidos.map((p) => `<button type="button" class="sideparty" data-act="goparty" data-v="${esc(p.nombre)}">${dot(p.nombre)}${esc(p.nombre)}<span class="n">${p.total_propuestas}</span></button>`).join('');
  render();
}

/* ---------- router ---------- */
function route() { const [r, id] = location.hash.replace(/^#\//, '').split('/'); return { r: r || 'explorar', id: id ? decodeURIComponent(id) : null }; }
function render() {
  if (!state.data) return;
  const { r, id } = route();
  document.querySelectorAll('#nav .nav').forEach((a) => {
    const on = a.dataset.route === (r === 'propuesta' ? 'partidos' : r);
    a.classList.toggle('on', on);
    if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  cancelAnimationFrame(gAnim);
  if (r === 'propuesta') return propuesta(id);
  const view = { explorar, grafo, comparar, partidos, buscar }[r] || explorar;
  $('#view').innerHTML = view();
  if (r === 'grafo') montarGrafo();
}
window.addEventListener('hashchange', () => { render(); window.scrollTo(0, 0); });

/* ---------- Resumen ---------- */
function explorar() {
  const d = state.data;
  const temas = [...d.temas].sort((a, b) => b.total_propuestas - a.total_propuestas);
  const partidos = d.partidos.map((p) => p.nombre);
  const cuenta = {};
  d.propuestas.forEach((p) => { const k = p.partido + '|' + p.tema; cuenta[k] = (cuenta[k] || 0) + 1; });
  const maxCol = Object.fromEntries(temas.map((t) => [t.nombre, Math.max(1, ...partidos.map((p) => cuenta[p + '|' + t.nombre] || 0))]));
  const matriz = `<div class="tablewrap"><table><thead><tr><th>Partido</th>${temas.map((t) => `<th class="num">${esc(t.nombre)}</th>`).join('')}<th class="num">Total</th></tr></thead><tbody>${d.partidos.map((p) => `<tr><td><button type="button" class="tag" style="--c:${color(p.nombre)}" data-act="goparty" data-v="${esc(p.nombre)}">${esc(p.nombre)}</button></td>${temas.map((t) => {
    const n = cuenta[p.nombre + '|' + t.nombre] || 0;
    return `<td class="num"><button type="button" class="cell${n ? '' : ' zero'}" style="background:rgba(47,107,255,${(0.04 + 0.2 * n / maxCol[t.nombre]).toFixed(2)})" data-act="cell" data-p="${esc(p.nombre)}" data-v="${esc(t.nombre)}" aria-label="${esc(p.nombre)}, ${esc(t.nombre)}: ${n} propuestas">${n}</button></td>`;
  }).join('')}<td class="num"><b>${p.total_propuestas}</b></td></tr>`).join('')}</tbody></table></div>`;
  const rel = temas.map((t) => { const deb = debatesEn(t.nombre), co = deb.filter(esCo).length; return { t: t.nombre, n: t.total_propuestas, co, op: deb.length - co }; });
  const tablaRel = `<div class="tablewrap"><table><thead><tr><th>Tema</th><th class="num">Propuestas</th><th class="num">Posibles coincidencias</th><th class="num">Posibles oposiciones</th><th></th></tr></thead><tbody>${rel.map((x) => `<tr><td>${esc(x.t)}</td><td class="num">${x.n}</td><td class="num"><span class="tag co">${x.co}</span></td><td class="num"><span class="tag op">${x.op}</span></td><td class="num"><button type="button" class="btn" data-act="cmp" data-v="${esc(x.t)}">Comparar ${chev}</button></td></tr>`).join('')}</tbody></table></div>`;
  const conceptos = [...d.entidades].sort((a, b) => b.count - a.count).slice(0, 14);
  const nCo = d.debates.filter(esCo).length;
  const kpi = (t, v, s) => `<div class="card kpi"><div class="t">${t}</div><div class="v">${v}</div><div class="s">${s}</div></div>`;
  return page(`
    ${crumb('<span>Resumen</span>')}
    <div class="head"><h1>Programas electorales 2026</h1><p class="lead">Propuestas extraídas de los programas de ${partidos.length} partidos y organizadas por tema.</p></div>
    <div class="kpis">${kpi('Propuestas', state.total, 'en todos los programas')}${kpi('Partidos', partidos.length, partidos.join(', '))}${kpi('Posibles coincidencias', nCo, 'entre partidos distintos')}${kpi('Posibles oposiciones', d.debates.length - nCo, 'entre partidos distintos')}</div>
    <div class="callout">${info}<span>Las propuestas y las relaciones entre partidos las genera un modelo de lenguaje a partir del texto de cada programa. Cada propuesta enlaza con su fragmento original. Las relaciones no han pasado revisión humana.</span></div>
    <section class="card"><h2>Propuestas por partido y tema</h2><p class="lead">Pulsa un número para ver esas propuestas.</p>${matriz}</section>
    <section class="card"><h2>Dónde coinciden y dónde chocan</h2><p class="lead">Relaciones detectadas entre propuestas de partidos distintos, por tema.</p>${tablaRel}</section>
    <section class="card"><h2>Conceptos más frecuentes</h2><p class="lead" style="margin-bottom:12px">Pulsa un concepto para buscarlo.</p>${chips(conceptos.map((c) => c.nombre), true)}</section>`);
}

/* ---------- Grafo ---------- */
let gAnim = 0;
const MAX_REL = 90;
const relsGrafo = () => debatesEn(state.tema).filter((x) => state.gtipo === 'todas' || (state.gtipo === 'co') === esCo(x));
function grafo() {
  const total = relsGrafo().length;
  const tipos = [['todas', 'Coincidencias y oposiciones'], ['co', 'Solo coincidencias'], ['op', 'Solo oposiciones']];
  return page(`
    ${crumb('<a href="#/explorar">Resumen</a>', '<span>Grafo</span>')}
    <div class="head"><h1>Grafo de relaciones</h1><p class="lead">Cada partido es un nodo grande con sus propuestas agrupadas alrededor. Las líneas entre propuestas son coincidencias (verde) u oposiciones (naranja) detectadas automáticamente. Pulsa un punto para ver su texto.</p></div>
    <div class="card toolbar"><label>Tema${select('tema', state.tema, state.data.temas.map((x) => x.nombre))}</label><label>Relaciones<select id="gtipo" data-sel="gtipo">${tipos.map(([v, l]) => `<option value="${v}"${v === state.gtipo ? ' selected' : ''}>${l}</option>`).join('')}</select></label><span class="muted" style="font-size:13px;align-self:center">${total > MAX_REL ? `Se muestran ${MAX_REL} de ${total} relaciones` : `${total} relaciones`}</span></div>
    <section class="card" style="padding:0;overflow:hidden"><div class="gwrap"><canvas id="gc" role="img" aria-label="Grafo de propuestas relacionadas entre partidos"></canvas></div>
      <div class="glegend"><span><i class="ln co"></i>Posible coincidencia</span><span><i class="ln op"></i>Posible oposición</span><span><i class="ln own"></i>Propuesta del partido</span></div></section>
    <section class="card" id="gdet"><p class="empty">Pulsa un punto del grafo para ver la propuesta.</p></section>`);
}
function montarGrafo() {
  const cv = $('#gc');
  if (!cv) return;
  const css = getComputedStyle(document.documentElement), v = (k) => css.getPropertyValue(k).trim();
  const rels = relsGrafo().slice(0, MAX_REL);
  const W = cv.clientWidth || 800, H = Math.min(640, Math.max(420, W * 0.62)), dpr = window.devicePixelRatio || 1;
  cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + 'px';
  const ctx = cv.getContext('2d'); ctx.scale(dpr, dpr);
  const nodes = new Map(), links = [];
  if (!rels.length) { ctx.fillStyle = v('--muted'); ctx.font = '14px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('No hay relaciones de este tipo en este tema.', W / 2, H / 2); return; }
  const parties = [...new Set(rels.flatMap((x) => [state.byId[x.source].partido, state.byId[x.target].partido]))];
  const R = Math.min(W, H) * 0.4, cx = W / 2, cy = H / 2;
  parties.forEach((pn, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / parties.length; nodes.set('P:' + pn, { id: 'P:' + pn, hub: true, partido: pn, x: cx + R * Math.cos(a), y: cy + R * Math.sin(a), vx: 0, vy: 0, r: 15 }); });
  const prop = (id) => {
    if (!nodes.has(id)) {
      const q = state.byId[id], h = nodes.get('P:' + q.partido);
      nodes.set(id, { id, partido: q.partido, texto: q.texto, x: h.x + (Math.random() - 0.5) * 60, y: h.y + (Math.random() - 0.5) * 60, vx: 0, vy: 0, r: 4.5, deg: 0 });
      links.push({ a: nodes.get(id), b: h, k: 'own' });
    }
    return nodes.get(id);
  };
  rels.forEach((x) => { const a = prop(x.source), b = prop(x.target); a.deg++; b.deg++; links.push({ a, b, k: esCo(x) ? 'co' : 'op', rel: x }); });
  const arr = [...nodes.values()], props = arr.filter((n) => !n.hub);
  let sel = null, hov = null, it = 0;
  const vecinos = (n) => new Set(links.filter((l) => l.k !== 'own' && (l.a === n || l.b === n)).flatMap((l) => [l.a, l.b]));
  const dibujar = () => {
    ctx.clearRect(0, 0, W, H);
    const vecs = sel ? vecinos(sel) : null, vivo = (n) => !sel || n === sel || vecs.has(n) || n.hub;
    links.forEach((l) => {
      const on = !sel || l.a === sel || l.b === sel;
      ctx.globalAlpha = on ? 1 : 0.08; ctx.beginPath(); ctx.moveTo(l.a.x, l.a.y); ctx.lineTo(l.b.x, l.b.y);
      if (l.k === 'own') { ctx.strokeStyle = v('--line'); ctx.lineWidth = 1; ctx.setLineDash([]); }
      else { ctx.globalAlpha = on ? (sel ? 1 : 0.55) : 0.06; ctx.strokeStyle = l.k === 'co' ? '#16A34A' : '#EA580C'; ctx.lineWidth = on && sel ? 2.5 : 1.4; ctx.setLineDash(l.k === 'op' ? [5, 4] : []); }
      ctx.stroke();
    });
    ctx.setLineDash([]);
    arr.forEach((n) => {
      ctx.globalAlpha = vivo(n) ? 1 : 0.25; ctx.beginPath(); ctx.arc(n.x, n.y, n === sel ? 8 : n.r + (n === hov ? 2 : 0), 0, 7);
      ctx.fillStyle = color(n.partido); ctx.fill();
      if (n.hub || n === sel) { ctx.lineWidth = 3; ctx.strokeStyle = v('--card'); ctx.stroke(); }
      if (n.hub) { ctx.fillStyle = v('--ink'); ctx.font = '600 12px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillText(n.partido, n.x, n.y + n.r + 16); }
    });
    ctx.globalAlpha = 1;
  };
  const paso = () => {
    const alpha = Math.max(0.03, 1 - it / 300);
    for (let i = 0; i < props.length; i++) for (let j = i + 1; j < props.length; j++) {
      const a = props[i], b = props[j]; let dx = a.x - b.x, dy = a.y - b.y, d2 = dx * dx + dy * dy || 0.01;
      if (d2 > 6000) continue;
      const f = (420 / d2) * alpha, d = Math.sqrt(d2); dx = (dx / d) * f; dy = (dy / d) * f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
    }
    links.forEach((l) => {
      const len = l.k === 'own' ? 45 : 140, k = l.k === 'own' ? 0.11 : 0.0012;
      const dx = l.b.x - l.a.x, dy = l.b.y - l.a.y, d = Math.hypot(dx, dy) || 0.01, f = (d - len) * k * alpha;
      const fx = (dx / d) * f, fy = (dy / d) * f;
      if (!l.a.hub) { l.a.vx += fx; l.a.vy += fy; }
      if (!l.b.hub) { l.b.vx -= fx; l.b.vy -= fy; }
    });
    props.forEach((n) => {  n.vx *= 0.82; n.vy *= 0.82; n.x = Math.min(W - 10, Math.max(10, n.x + n.vx)); n.y = Math.min(H - 10, Math.max(10, n.y + n.vy)); });
    it++;
  };
  const bucle = () => { for (let k = 0; k < 3 && it < 300; k++) paso(); dibujar(); if (it < 300) gAnim = requestAnimationFrame(bucle); };
  bucle();
  const cerca = (e) => {
    const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, bd = 144;
    arr.forEach((n) => { const d = (n.x - x) ** 2 + (n.y - y) ** 2; if (d < bd) { bd = d; best = n; } });
    return best;
  };
  cv.addEventListener('mousemove', (e) => { const n = cerca(e); if (n !== hov) { hov = n; cv.style.cursor = n ? 'pointer' : 'default'; dibujar(); } });
  cv.addEventListener('click', (e) => {
    const n = cerca(e); sel = n && n !== sel ? n : null; dibujar();
    $('#gdet').innerHTML = !sel ? '<p class="empty">Pulsa un punto del grafo para ver la propuesta.</p>'
      : sel.hub ? `<div class="meta">${tagParty(sel.partido)}</div><p style="margin:8px 0 0">${esc(sel.partido)}: ${links.filter((l) => l.k === 'own' && l.b === sel).length} propuestas en este grafo. <a class="tag plain" href="#/partidos" data-act="goparty" data-v="${esc(sel.partido)}">Ver todas sus propuestas</a></p>`
      : `<div class="meta">${tagParty(sel.partido)}</div><p style="margin:8px 0">${esc(sel.texto)}</p><a class="btn" href="${url(sel.id)}">Abrir propuesta ${chev}</a>
         <div class="rows" style="margin-top:12px">${links.filter((l) => l.k !== 'own' && (l.a === sel || l.b === sel)).map((l) => { const o = l.a === sel ? l.b : l.a; return `<a class="row" href="${url(o.id)}"><span class="meta">${tagRel(l.rel)}${tagParty(o.partido)}</span><span class="x">${esc(o.texto)}</span></a>`; }).join('')}</div>`;
  });
}

/* ---------- Comparar ---------- */
function comparar() {
  const { tema: t, a, b } = state;
  const names = state.data.partidos.map((p) => p.nombre);
  const pa = propsDe(t).filter((p) => p.partido === a), pb = propsDe(t).filter((p) => p.partido === b);
  const rels = debatesEn(t).filter((x) => { const s = state.byId[x.source]?.partido, g = state.byId[x.target]?.partido; return (s === a && g === b) || (s === b && g === a); });
  const nRel = state.verTodo ? rels.length : Math.min(rels.length, PAGE);
  const relHtml = rels.length ? `<div class="rels">${rels.slice(0, nRel).map((x) => {
    const s = state.byId[x.source], g = state.byId[x.target];
    const motivo = x.motivo_revision || x.motivo;
    return `<div class="rel"><div class="top">${tagRel(x)}${auto(x)}</div><div class="pair"><a href="${url(s.id)}"><small>${tagParty(s.partido)}</small>${esc(s.texto)}</a><a href="${url(g.id)}"><small>${tagParty(g.partido)}</small>${esc(g.texto)}</a></div>${motivo ? `<p class="why"><b>Por qué:</b> ${esc(motivo)}</p>` : ''}</div>`;
  }).join('')}</div>` : '<div class="card"><p class="empty">No se han detectado coincidencias ni oposiciones entre estos dos partidos en este tema.</p></div>';
  const columna = (p, arr) => {
    const n = state.verTodo ? arr.length : Math.min(arr.length, PAGE);
    return `<div class="kcol"><div class="khead">${tagParty(p)} ${arr.length} propuestas</div>${arr.length ? arr.slice(0, n).map((q) => fila(q, '', false)).join('') : '<p class="empty">Sin propuestas en este tema.</p>'}</div>`;
  };
  const hayMas = rels.length > PAGE || pa.length > PAGE || pb.length > PAGE;
  return page(`
    ${crumb('<a href="#/explorar">Resumen</a>', '<span>Comparar</span>')}
    <div class="head"><h1>Comparar partidos</h1><p class="lead">Elige dos partidos y un tema para ver qué proponen y cómo se relacionan.</p></div>
    <div class="card toolbar"><label>Partido A${select('a', a, names)}</label><label>Partido B${select('b', b, names)}</label><label>Tema${select('tema', t, state.data.temas.map((x) => x.nombre))}</label></div>
    <div class="head"><h2>Coincidencias y oposiciones <span class="muted" style="font-weight:400">· ${rels.length}</span></h2></div>
    ${relHtml}
    <div class="head"><h2>Propuestas de cada partido</h2></div>
    <div class="board">${columna(a, pa)}${columna(b, pb)}</div>
    ${hayMas ? `<p class="more" style="margin:0"><button type="button" class="btn" data-act="todo">${state.verTodo ? 'Mostrar menos' : 'Mostrar todo'}</button></p>` : ''}`);
}

/* ---------- Partidos ---------- */
function partidos() {
  const p = state.ptab, props = state.data.propuestas.filter((x) => x.partido === p);
  const porTema = {};
  props.forEach((x) => (porTema[x.tema] = porTema[x.tema] || []).push(x));
  const temas = Object.entries(porTema).sort((x, y) => y[1].length - x[1].length);
  if (!state.abiertos) state.abiertos = new Set(temas.length ? [temas[0][0]] : []);
  const secciones = temas.map(([t, lista]) => {
    const abierto = state.abiertos.has(t), key = p + '|' + t, n = state.mas[key] || 10;
    const cuerpo = abierto ? `<div class="foldbody"><div class="rows">${lista.slice(0, n).map((q) => fila(q, '', false)).join('')}</div>${lista.length > n ? `<p class="more"><button type="button" class="btn" data-act="more" data-v="${esc(key)}">Mostrar ${Math.min(MAS, lista.length - n)} más</button></p>` : ''}</div>` : '';
    return `<div class="fold"><button type="button" class="foldhead" aria-expanded="${abierto}" data-act="toggle" data-v="${esc(t)}">${chev}${esc(t)}<span class="n">${lista.length} propuestas</span></button>${cuerpo}</div>`;
  }).join('');
  return page(`
    ${crumb('<a href="#/explorar">Resumen</a>', '<span>Partidos</span>')}
    <div class="head"><h1>${dot(p)} ${esc(p)}</h1><p class="lead">${new Set(props.map((x) => x.id)).size} propuestas en ${temas.length} temas. Abre un tema para ver el detalle.</p></div>
    <div class="tabs" role="tablist" aria-label="Partidos">${state.data.partidos.map((x) => `<button type="button" class="tab" role="tab" aria-selected="${x.nombre === p}" data-act="ptab" data-v="${esc(x.nombre)}">${esc(x.nombre)}</button>`).join('')}</div>
    <section class="card" style="padding-top:8px;padding-bottom:8px">${secciones}</section>`);
}

/* ---------- Buscar ---------- */
const norm = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
function resultadosBusqueda() {
  const tokens = norm(state.q).split(/\s+/).filter(Boolean);
  if (!tokens.length) return { total: 0, items: [] };
  const hits = [];
  for (const p of state.data.propuestas) {
    if ((state.sparty && p.partido !== state.sparty) || (state.stema && p.tema !== state.stema)) continue;
    p._t = p._t ?? norm(p.texto); p._e = p._e ?? norm(p.entidades.join(' '));
    if (!tokens.every((t) => p._t.includes(t) || p._e.includes(t))) continue;
    hits.push({ p, score: tokens.reduce((a, t) => a + (p._e.includes(t) ? 2 : 0) + (p._t.includes(t) ? 1 : 0), 0) });
  }
  hits.sort((a, b) => b.score - a.score);
  return { total: hits.length, items: hits.slice(0, MAX_RES).map((h) => h.p) };
}
function listaResultados() {
  const { total, items } = resultadosBusqueda();
  if (!state.q.trim()) return '<p class="empty">Escribe una o varias palabras. Se buscan en el texto de las propuestas y en sus conceptos, sin distinguir acentos.</p>';
  if (!total) return '<p class="empty">Sin resultados. Prueba con otras palabras o quita los filtros.</p>';
  return `<p class="muted" style="font-size:13px;margin:0">${total} resultados${total > MAX_RES ? ` (se muestran ${MAX_RES})` : ''}</p><div class="rows">${items.map((q) => fila(q, `<span>${esc(q.tema)}</span>`)).join('')}</div>`;
}
function buscar() {
  return page(`
    ${crumb('<a href="#/explorar">Resumen</a>', '<span>Buscar</span>')}
    <div class="head"><h1>Buscar propuestas</h1><p class="lead">Encuentra qué propone cada partido sobre un concepto concreto.</p></div>
    <div class="card toolbar" style="align-items:stretch;flex-direction:column;gap:14px">
      <div><label for="q" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Texto a buscar</label><input id="q" type="search" autocomplete="off" placeholder="Ej.: alquiler, IRPF, atención primaria" value="${esc(state.q)}"></div>
      <div class="toolbar"><label>Partido${select('sparty', state.sparty, state.data.partidos.map((x) => x.nombre), 'Todos')}</label><label>Tema${select('stema', state.stema, state.data.temas.map((x) => x.nombre), 'Todos')}</label></div>
    </div>
    <section class="card" id="results">${listaResultados()}</section>`);
}

/* ---------- Propuesta ---------- */
function resaltar(texto, cita) {
  const i = cita ? texto.indexOf(cita) : -1;
  if (i < 0) return esc(texto);
  return esc(texto.slice(0, i)) + '<mark>' + esc(cita) + '</mark>' + esc(texto.slice(i + cita.length));
}
async function propuesta(id) {
  $('#view').innerHTML = page('<p class="muted">Cargando propuesta…</p>');
  let d;
  try {
    const r = await fetch('data/propuestas/' + encodeURIComponent(id) + '.json');
    if (!r.ok) throw new Error(r.status);
    d = await r.json();
  } catch (e) { $('#view').innerHTML = page('<div class="err">Propuesta no encontrada.</div>'); return; }
  if (route().r !== 'propuesta') return;
  let evidencias = [];
  try { evidencias = JSON.parse(d.evidencias_json || '[]'); } catch (_) { evidencias = []; }
  const campos = [['Acción', d.accion], ['Objetivo', d.objetivo], ['Destinatarios', d.destinatarios], ['Instrumento', d.instrumento], ['Ámbito', d.ambito_territorial], ['Plazo', d.plazo], ['Cuantía', d.cuantia]].filter(([, v]) => v && String(v).trim());
  const fuente = [d.titulo, d.seccion].filter(Boolean).join(' › ');
  const rel = d.relaciones.map((x) => `<a class="row" href="${url(x.id)}"><span class="meta">${tagRel(x)}${tagParty(x.partido)}${auto(x)}</span><span class="x">${esc(x.texto)}</span>${x.motivo_revision || x.motivo ? `<span class="muted" style="font-size:14px">${esc(x.motivo_revision || x.motivo)}</span>` : ''}</a>`).join('');
  const af = d.afines.map((x) => `<a class="row" href="${url(x.id)}"><span class="meta">${tagParty(x.partido)}</span><span class="x">${esc(x.texto)}</span></a>`).join('');
  const extra = evidencias.filter((e) => e.fragmento !== 'principal').map((e) => `<p><b>Cita del fragmento ${e.fragmento === 'anterior' ? 'anterior' : 'siguiente'}:</b> «${esc(e.cita)}»</p>`).join('');
  $('#view').innerHTML = page(`
    ${crumb('<a href="#/partidos">Partidos</a>', `<a href="#/partidos" data-act="goparty" data-v="${esc(d.partido)}">${esc(d.partido)}</a>`, '<span>Propuesta</span>')}
    <div class="head"><h1 class="long">${esc(d.texto)}</h1></div>
    <section class="card"><dl class="props"><dt>Partido</dt><dd>${tagParty(d.partido)}</dd><dt>Tema</dt><dd>${esc(d.tema)}</dd>${d.entidades.length ? `<dt>Conceptos</dt><dd>${chips(d.entidades, true)}</dd>` : ''}${fuente ? `<dt>Fuente</dt><dd>${esc(fuente)}</dd>` : ''}${campos.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('')}</dl></section>
    <div class="callout">${info}<span>La explicación de arriba es un resumen automático. Las palabras exactas del partido están en el texto original, más abajo.</span></div>
    <section class="card"><h2 style="margin-bottom:12px">Texto original</h2>
    ${d.cita ? `<div class="quote">«${esc(d.cita)}»</div>` : ''}${extra}
    <div class="srcbox">${d.anterior ? `<p class="ctx">${esc(d.anterior)}</p>` : ''}${d.chunk ? `<p>${resaltar(d.chunk, d.cita)}</p>` : '<p>Sin fragmento enlazado.</p>'}${d.siguiente ? `<p class="ctx">${esc(d.siguiente)}</p>` : ''}</div></section>
    ${rel ? `<section class="card"><h2>Relaciones con otros partidos</h2><div class="rows">${rel}</div></section>` : ''}
    ${af ? `<section class="card"><h2>Otros partidos sobre los mismos conceptos</h2><div class="rows">${af}</div></section>` : ''}`);
}

/* ---------- eventos ---------- */
document.addEventListener('click', (e) => {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const v = el.dataset.v;
  switch (el.dataset.act) {
    case 'goparty': state.ptab = v; state.abiertos = null; location.hash = '#/partidos'; if (route().r === 'partidos') render(); return;
    case 'cell': state.ptab = el.dataset.p; state.abiertos = new Set([v]); location.hash = '#/partidos'; if (route().r === 'partidos') render(); return;
    case 'cmp': state.tema = v; state.verTodo = false; location.hash = '#/comparar'; return;
    case 'ent': state.q = v; state.sparty = ''; state.stema = ''; location.hash = '#/buscar'; if (route().r === 'buscar') render(); return;
    case 'ptab': state.ptab = v; state.abiertos = null; break;
    case 'toggle': state.abiertos.has(v) ? state.abiertos.delete(v) : state.abiertos.add(v); break;
    case 'more': state.mas[v] = (state.mas[v] || 10) + MAS; break;
    case 'todo': state.verTodo = !state.verTodo; break;
  }
  render();
});
document.addEventListener('change', (e) => {
  const k = e.target.dataset.sel;
  if (!k) return;
  state[k] = e.target.value; state.verTodo = false;
  render();
});
document.addEventListener('input', (e) => {
  if (e.target.id !== 'q') return;
  state.q = e.target.value;
  $('#results').innerHTML = listaResultados();
});
init();
