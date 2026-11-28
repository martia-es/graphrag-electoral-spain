/* UI estática de programas electorales. Datos en data/ (scripts/exportar_sitio_estatico.py), PDF en docs/. */
/* Colores de partido: ninguno es naranja (reservado al acento de la interfaz) */
const PARTY_LABELS = { Sumar: 'Por un Mundo Más Justo (M+J)' };
const COLORS = { PP: '#2563EB', PSOE: '#BE123C', VOX: '#0D9488', Sumar: '#C026D3', Podemos: '#7C3AED', 'Frente Amplio': '#475569' };
const FALLBACK = ['#0369A1', '#4D7C0F', '#0E7490', '#6D28D9'];
const PDFJS = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';
const PDFJS_WORKER = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
const PAGE = 5, PASO = 30, MAX_RES = 50, MAX_REL = 90, K_CONC = 20;

const state = {
  data: null, byId: {}, tema: null, a: null, b: null, gmodo: 'conceptos', gtipo: 'todas',
  cmpTema: null, cmpTab: 'comunes', cmpOpen: new Set(), cmpMas: 12, ptab: null, ptema: '', pq: '', pmas: PASO,
  simTema: '*', simA: null, simB: null, gK: 40, gRel: 120, gHide: new Set(),
};
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const color = (p) => COLORS[p] || FALLBACK[[...p].reduce((a, c) => a + c.charCodeAt(0), 0) % FALLBACK.length];
const dot = (p) => `<span class="dot" style="background:${color(p)}"></span>`;
const labelParty = (p) => PARTY_LABELS[p] || p;
const tagParty = (p) => `<span class="tag" style="--c:${color(p)}">${esc(labelParty(p))}</span>`;
const url = (id) => '#/propuesta/' + encodeURIComponent(id);
const norm = (s) => String(s ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const chev = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
const icoDoc = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/></svg>';
const info = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/></svg>';
const crumb = (...p) => `<nav class="crumb" aria-label="Ruta">${p.join('<span aria-hidden="true">/</span>')}</nav>`;
const page = (html) => `<div class="page">${html}</div>`;
const head = (t, l) => `<div class="head"><h1>${t}</h1>${l ? `<p class="lead">${l}</p>` : ''}</div>`;

/* ---------- datos derivados ---------- */
const propsDe = (tema) => state.data.propuestas.filter((p) => p.tema === tema);
const unicas = () => Object.values(state.byId);
const debatesEn = (tema) => state.data.debates.filter((d) => state.byId[d.source]?.tema === tema);
const esCo = (x) => x.tipo === 'COINCIDE_CON';
const nombreRel = (x) => (x.revision_asistente === 'coincidencia_parcial' ? 'Coincidencia parcial' : esCo(x) ? 'Posible coincidencia' : 'Posible oposición');
const tagRel = (x) => `<span class="tag ${esCo(x) ? 'co' : 'op'}">${nombreRel(x)}</span>`;
const auto = (x) => (x.estado === 'pendiente_revision' ? '<span>Detectada automáticamente, sin revisión humana</span>' : '');
const unicos = (arr) => { const v = new Set(); return arr.filter((e) => { const k = e.toLowerCase(); return v.has(k) ? false : v.add(k); }); };
const chips = (arr, act, partido) => `<span class="chips">${unicos(arr).map((e) => (act ? `<button type="button" class="tag plain" data-act="ent" data-v="${esc(e)}"${partido ? ` data-p="${esc(partido)}"` : ''} title="Ver propuestas con este concepto">${esc(e)}</button>` : `<span class="tag plain">${esc(e)}</span>`)).join('')}</span>`;
const select = (id, valor, opciones, vacio) => `<select id="${id}" data-sel="${id}" aria-label="${esc(id)}">${vacio !== undefined ? `<option value="">${esc(vacio)}</option>` : ''}${opciones.map((o) => `<option value="${esc(o)}"${o === valor ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select>`;
const selectKV = (id, valor, pares) => `<select id="${id}" data-sel="${id}" aria-label="${esc(id)}">${pares.map(([v, l]) => `<option value="${esc(v)}"${v === valor ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>`;
const nombresPartidos = () => state.data.partidos.map((p) => p.nombre);
const opcionesPartidos = () => nombresPartidos().map((p) => [p, labelParty(p)]);
const nombresTemas = () => state.data.temas.map((t) => t.nombre);

/* conceptos por partido y tema: Map(clave -> {n, nombre, ids}) */
const memoConc = {};
function conceptos(tema) {
  if (memoConc[tema]) return memoConc[tema];
  const out = {};
  nombresPartidos().forEach((p) => { out[p] = new Map(); });
  propsDe(tema).forEach((q) => unicos(q.entidades).forEach((e) => {
    const k = norm(e).trim(); if (!k) return;
    const m = out[q.partido]; const c = m.get(k) || { n: 0, nombre: e, ids: [] }; c.n++; c.ids.push(q.id); m.set(k, c);
  }));
  return (memoConc[tema] = out);
}

/* fila de propuesta con acceso al PDF */
function fila(q, extra = '', conPartido = true) {
  return `<div class="prow"><a class="rowlink" href="${url(q.id)}">${conPartido || extra ? `<span class="meta">${conPartido ? tagParty(q.partido) : ''}${extra}</span>` : ''}<span class="x">${esc(q.texto)}</span>${q.entidades?.length ? chips(q.entidades) : ''}</a><button type="button" class="btn sm" data-act="pdf" data-v="${esc(q.id)}">${icoDoc} Ver en el programa</button></div>`;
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
  const porPartido = {};
  unicas().forEach((p) => { porPartido[p.partido] = (porPartido[p.partido] || 0) + 1; });
  d.partidos.forEach((x) => { x.total_propuestas = porPartido[x.nombre] || 0; });
  state.total = unicas().length;
  const names = nombresPartidos();
  state.tema = [...d.temas].filter((t) => t.nombre !== 'Otros').sort((a, b) => b.total_propuestas - a.total_propuestas)[0]?.nombre;
  state.a = names.includes('PP') ? 'PP' : names[0];
  state.b = names.includes('PSOE') ? 'PSOE' : names[1];
  state.ptab = state.a;
  render();
}

/* ---------- router ---------- */
function route() { const [r, id] = location.hash.replace(/^#\//, '').split('/'); return { r: r || 'tema', id: id ? decodeURIComponent(id) : null }; }
function render() {
  if (!state.data) return;
  const { r, id } = route();
  document.querySelectorAll('#nav .nav').forEach((a) => {
    const on = a.dataset.route === (r === 'propuesta' ? 'puntos' : r);
    a.classList.toggle('on', on);
    if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  if (gRO) gRO.disconnect(); if (cy) { cy.destroy(); cy = null; } cerrarDetalle();
  if (r === 'propuesta') return propuesta(id);
  const view = { tema, comparar, similitud, puntos }[r] || tema;
  $('#view').innerHTML = view();
  if (r === 'tema' || !{ comparar: 1, similitud: 1, puntos: 1 }[r]) montarGrafo();
}
window.addEventListener('hashchange', () => { render(); window.scrollTo(0, 0); });

/* =====================================================================
   1. TEMA: visión global de una temática
   ===================================================================== */
const CY_URL = 'https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.30.2/cytoscape.min.js';
let cy = null, cyLib = null, gRO = null;
function cargarCy() {
  if (window.cytoscape) return Promise.resolve(window.cytoscape);
  if (cyLib) return cyLib;
  return (cyLib = new Promise((ok, ko) => {
    const sc = document.createElement('script'); sc.src = CY_URL;
    sc.onload = () => ok(window.cytoscape);
    sc.onerror = () => { cyLib = null; ko(new Error('No se pudo cargar Cytoscape.js (¿sin conexión?)')); };
    document.head.appendChild(sc);
  }));
}
const relsGrafo = () => debatesEn(state.tema).filter((x) => state.gtipo === 'todas' || (state.gtipo === 'co') === esCo(x));
function cerrarDetalle() { document.body.classList.remove('det-open'); $('#detpanel').hidden = true; }
function ponerDetalle(html) {
  if (!html) return cerrarDetalle();
  $('#detbody').innerHTML = html; $('#detbody').scrollTop = 0;
  $('#detpanel').hidden = false; document.body.classList.add('det-open');
}
const rango = (id, min, max, paso, valor) => `<span class="rng"><input type="range" min="${min}" max="${max}" step="${paso}" value="${valor}" data-sel="${id}" aria-label="${id}"><output>${valor}</output></span>`;

function tema() {
  const rel = state.gmodo === 'relaciones';
  const modos = [['conceptos', 'Conceptos por partido'], ['relaciones', 'Relaciones entre propuestas']];
  const tipos = [['todas', 'Coincidencias y oposiciones'], ['co', 'Solo coincidencias'], ['op', 'Solo oposiciones']];
  const nRel = relsGrafo().length, mx = Number(state.gRel);
  const ayuda = rel
    ? 'Cada cuadrado es un partido; los puntos pequeños, sus propuestas. Las líneas entre propuestas son coincidencias (verde) u oposiciones (negro discontinuo) detectadas automáticamente.'
    : 'Cada círculo es un concepto del tema y queda más cerca de los partidos que más lo tratan: en medio, los compartidos; junto a un partido, los que casi solo menciona él. Más grueso = más propuestas.';
  return page(`
    ${crumb('<span>Tema</span>')}
    ${head('Visión global de una temática', 'Rueda para acercar, arrastra el fondo para moverte y los nodos para recolocarlos.')}
    <div class="card toolbar"><label>Tema${select('tema', state.tema, nombresTemas())}</label><label>Vista${selectKV('gmodo', state.gmodo, modos)}</label>
      ${rel ? `<label>Relaciones${selectKV('gtipo', state.gtipo, tipos)}</label><label>Máximo${rango('gRel', 30, 400, 10, state.gRel)}</label>` : `<label>Conceptos mostrados${rango('gK', 10, 100, 5, state.gK)}</label>`}
      <label style="flex:1;min-width:160px">Buscar en el grafo<input id="gsearch" type="search" autocomplete="off" placeholder="Concepto o texto"></label></div>
    <div class="chips" id="gparties" aria-label="Partidos visibles">${nombresPartidos().map((p) => `<button type="button" class="tag plain gp" style="--c:${color(p)}" data-act="gparty" data-v="${esc(p)}" aria-pressed="${!state.gHide.has(p)}" title="Mostrar u ocultar">${esc(labelParty(p))}</button>`).join('')}${rel ? `<span class="muted" style="font-size:13px;align-self:center;margin-left:8px">${nRel > mx ? `Se muestran ${mx} de ${nRel} relaciones` : `${nRel} relaciones`}</span>` : ''}</div>
    <section class="card" style="padding:0;overflow:hidden"><div class="gwrap"><div id="cy" role="img" aria-label="Grafo del tema ${esc(state.tema)}"></div>
      <div class="gtools"><button type="button" class="btn sm" data-act="cyzoom" data-v="in" aria-label="Acercar">+</button><button type="button" class="btn sm" data-act="cyzoom" data-v="out" aria-label="Alejar">−</button><button type="button" class="btn sm" data-act="cyzoom" data-v="fit">Ajustar</button></div>
      <div id="cytip" class="cytip" hidden></div></div>
      <div class="glegend"><span style="flex:1 1 100%;color:var(--ink)">${ayuda}</span>${rel ? '<span><i class="ln co"></i>Posible coincidencia</span><span><i class="ln op"></i>Posible oposición</span><span><i class="ln own"></i>Propuesta del partido</span>' : '<span><i class="ln own" style="border-top-width:3px"></i>Línea más gruesa = más propuestas</span>'}<span>Pulsa un nodo para ver su detalle</span></div></section>`);
}

/* ---------- datos del grafo ---------- */
const VW = 1000, VH = 720;
function datosConceptos(v) {
  const porPartido = conceptos(state.tema), parties = nombresPartidos().filter((p) => porPartido[p].size);
  const total = new Map();
  parties.forEach((p) => porPartido[p].forEach((c, k) => { const t = total.get(k) || { n: 0, nombre: c.nombre, partes: {} }; t.n += c.n; t.partes[p] = c; total.set(k, t); }));
  const top = [...total.entries()].filter(([, t]) => t.n >= 2).sort((a, b) => b[1].n - a[1].n).slice(0, Number(state.gK));
  if (!top.length) return null;
  const cx = VW / 2, cyy = VH / 2, R = 330;
  const hub = {};
  parties.forEach((p, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / parties.length; hub[p] = { x: cx + R * Math.cos(a), y: cyy + R * Math.sin(a) }; });
  const maxN = Math.max(...top.map(([, t]) => t.n));
  const nodos = top.map(([k, t]) => {
    const ps = Object.entries(t.partes), sw = ps.reduce((a, [, c]) => a + c.n, 0);
    const gx = ps.reduce((a, [p, c]) => a + hub[p].x * c.n, 0) / sw, gy = ps.reduce((a, [p, c]) => a + hub[p].y * c.n, 0) / sw;
    return { k, t, gx, gy, x: gx + (Math.random() - 0.5) * 30, y: gy + (Math.random() - 0.5) * 30, vx: 0, vy: 0, r: 6 + 16 * Math.sqrt(t.n / maxN), dom: ps.slice().sort((a, b) => b[1].n - a[1].n)[0][0], ps };
  });
  for (let it = 0; it < 260; it++) {
    const al = Math.max(0.03, 1 - it / 240);
    nodos.forEach((n) => { n.vx += (n.gx - n.x) * 0.06 * al; n.vy += (n.gy - n.y) * 0.06 * al; });
    for (let i = 0; i < nodos.length; i++) for (let j = i + 1; j < nodos.length; j++) {
      const a = nodos[i], b = nodos[j]; let dx = a.x - b.x, dy = a.y - b.y; const d2 = dx * dx + dy * dy || 0.01, mind = a.r + b.r + 30;
      if (d2 > mind * mind * 4) continue;
      const d = Math.sqrt(d2), f = (mind * mind * 0.9 / d2) * al; dx = (dx / d) * f; dy = (dy / d) * f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
    }
    nodos.forEach((n) => { n.vx *= 0.8; n.vy *= 0.8; n.x += n.vx; n.y += n.vy; });
  }
  const maxE = Math.max(...nodos.flatMap((n) => n.ps.map(([, c]) => c.n)));
  const elements = [
    ...parties.map((p) => ({ data: { id: 'P:' + p, tipo: 'hub', partido: p, label: labelParty(p), color: color(p) }, position: hub[p] })),
    ...nodos.map((n) => ({ data: { id: 'C:' + n.k, tipo: 'concepto', label: n.t.nombre.length > 26 ? n.t.nombre.slice(0, 25) + '…' : n.t.nombre, n: n.t.n, color: color(n.dom) }, position: { x: n.x, y: n.y } })),
    ...nodos.flatMap((n) => n.ps.map(([p, c]) => ({ data: { id: `E:${p}:${n.k}`, source: 'P:' + p, target: 'C:' + n.k, w: c.n, color: color(p) } }))),
  ];
  const estilos = [
    { selector: 'node[tipo="concepto"]', style: { width: `mapData(n, 1, ${Math.max(maxN, 2)}, 14, 44)`, height: `mapData(n, 1, ${Math.max(maxN, 2)}, 14, 44)`, 'background-color': v('--bg'), 'border-width': 2.5, 'border-color': 'data(color)', label: 'data(label)', 'text-valign': 'top', 'text-margin-y': -5 } },
    { selector: 'edge', style: { width: `mapData(w, 1, ${Math.max(maxE, 2)}, 0.8, 7)`, 'line-color': 'data(color)', opacity: 0.4 } },
  ];
  const info = new Map(nodos.map((n) => ['C:' + n.k, n.t]));
  return { elements, estilos, info, tooltip: (d) => (d.tipo === 'concepto' ? `${info.get(d.id).nombre} · ${d.n} propuestas` : d.label) };
}

function datosRelaciones(v) {
  const rels = relsGrafo().slice(0, Number(state.gRel));
  if (!rels.length) return null;
  const parties = [...new Set(rels.flatMap((x) => [state.byId[x.source].partido, state.byId[x.target].partido]))];
  const cx = VW / 2, cyy = VH / 2, R = 340, hub = {};
  const nodes = new Map(), links = [];
  parties.forEach((p, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / parties.length; hub[p] = { id: 'P:' + p, hub: true, partido: p, label: labelParty(p), x: cx + R * Math.cos(a), y: cyy + R * Math.sin(a) }; nodes.set('P:' + p, hub[p]); });
  const prop = (id) => {
    if (!nodes.has(id)) { const q = state.byId[id], h = hub[q.partido]; nodes.set(id, { id, partido: q.partido, texto: q.texto, x: h.x + (Math.random() - 0.5) * 70, y: h.y + (Math.random() - 0.5) * 70, vx: 0, vy: 0 }); links.push({ a: nodes.get(id), b: h, k: 'own' }); }
    return nodes.get(id);
  };
  rels.forEach((x) => { const a = prop(x.source), b = prop(x.target); links.push({ a, b, k: esCo(x) ? 'co' : 'op', rel: x }); });
  const props = [...nodes.values()].filter((n) => !n.hub);
  for (let it = 0; it < 300; it++) {
    const al = Math.max(0.03, 1 - it / 280);
    for (let i = 0; i < props.length; i++) for (let j = i + 1; j < props.length; j++) {
      const a = props[i], b = props[j]; let dx = a.x - b.x, dy = a.y - b.y; const d2 = dx * dx + dy * dy || 0.01;
      if (d2 > 7000) continue;
      const d = Math.sqrt(d2), f = (480 / d2) * al; dx = (dx / d) * f; dy = (dy / d) * f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
    }
    links.forEach((l) => {
      const len = l.k === 'own' ? 50 : 150, k = l.k === 'own' ? 0.11 : 0.0012;
      const dx = l.b.x - l.a.x, dy = l.b.y - l.a.y, d = Math.hypot(dx, dy) || 0.01, f = (d - len) * k * al, fx = (dx / d) * f, fy = (dy / d) * f;
      if (!l.a.hub) { l.a.vx += fx; l.a.vy += fy; }
      if (!l.b.hub) { l.b.vx -= fx; l.b.vy -= fy; }
    });
    props.forEach((n) => { n.vx *= 0.82; n.vy *= 0.82; n.x += n.vx; n.y += n.vy; });
  }
  const elements = [
    ...[...nodes.values()].map((n) => (n.hub ? { data: { id: n.id, tipo: 'hub', partido: n.partido, label: labelParty(n.partido), color: color(n.partido) }, position: { x: n.x, y: n.y } }
      : { data: { id: n.id, tipo: 'prop', partido: n.partido, texto: n.texto, label: '', color: color(n.partido) }, position: { x: n.x, y: n.y } })),
    ...links.map((l, i) => ({ data: { id: 'L' + i, source: l.a.id, target: l.b.id, rel: l.rel || null }, classes: l.k })),
  ];
  const estilos = [
    { selector: 'node[tipo="prop"]', style: { width: 10, height: 10, 'background-color': 'data(color)', label: '' } },
    { selector: 'edge', style: { width: 1.6, 'line-color': v('--line2'), opacity: 0.8 } },
    { selector: 'edge.own', style: { width: 1, 'line-color': v('--line2'), opacity: 0.9 } },
    { selector: 'edge.co', style: { width: 2, 'line-color': v('--co'), opacity: 0.75 } },
    { selector: 'edge.op', style: { width: 2, 'line-color': v('--op'), 'line-style': 'dashed', opacity: 0.85 } },
  ];
  return { elements, estilos, info: null, tooltip: (d) => (d.tipo === 'hub' ? labelParty(d.partido) : (d.texto || '').slice(0, 170) + ((d.texto || '').length > 170 ? '…' : '')) };
}

/* ---------- detalle al pulsar un nodo ---------- */
function detalleConcepto(t) {
  return `<h2 style="margin-bottom:4px">${esc(t.nombre)}</h2><p class="lead" style="margin-bottom:12px">${t.n} propuestas en ${esc(state.tema)}.</p>`
    + Object.entries(t.partes).sort((a, b) => b[1].n - a[1].n).map(([p, c]) => `<div class="fold"><div class="foldhead" style="cursor:default">${tagParty(p)}<span class="n">${c.n} propuestas</span></div><div class="foldbody">${c.ids.slice(0, 3).map((id) => fila(state.byId[id], '', false)).join('')}${c.n > 3 ? `<p class="more"><button type="button" class="btn" data-act="ent" data-p="${esc(p)}" data-v="${esc(t.nombre)}">Ver las ${c.n} en Puntos por partido</button></p>` : ''}</div></div>`).join('');
}
function detalleNodo(n) {
  const d = n.data();
  if (d.tipo === 'hub') return `<div class="meta">${tagParty(d.partido)}</div><p style="margin:8px 0 0">${esc(labelParty(d.partido))}: ${n.connectedEdges('.own').length} propuestas en este grafo. <button type="button" class="tag plain" data-act="goparty" data-v="${esc(d.partido)}">Ver todas sus propuestas</button></p>`;
  const rels = n.connectedEdges('.co, .op').map((e) => { const o = e.source().id() === n.id() ? e.target() : e.source(); const x = e.data('rel'); return `<a class="row" href="${url(o.id())}"><span class="meta">${tagRel(x)}${tagParty(o.data('partido'))}</span><span class="x">${esc(o.data('texto'))}</span></a>`; }).join('');
  return `<div class="meta">${tagParty(d.partido)}</div><p style="margin:8px 0">${esc(d.texto)}</p><a class="btn" href="${url(d.id)}">Abrir propuesta ${chev}</a> <button type="button" class="btn" data-act="pdf" data-v="${esc(d.id)}">${icoDoc} Ver en el programa</button>${rels ? `<h3 style="margin-top:20px">Relaciones</h3><div class="rows">${rels}</div>` : ''}`;
}

/* ---------- montaje con Cytoscape ---------- */
async function montarGrafo() {
  const cont = $('#cy'); if (!cont) return;
  let cytoscape;
  try { cytoscape = await cargarCy(); } catch (e) { cont.innerHTML = `<div class="err" style="margin:20px">${esc(e.message)}</div>`; return; }
  if ($('#cy') !== cont) return;
  const css = getComputedStyle(document.documentElement), v = (k) => css.getPropertyValue(k).trim();
  const datos = state.gmodo === 'conceptos' ? datosConceptos(v) : datosRelaciones(v);
  if (!datos) { cont.innerHTML = '<p class="empty" style="padding:24px">No hay datos de este tipo en este tema.</p>'; return; }
  const base = [
    { selector: 'node', style: { 'font-family': 'Inter, system-ui, sans-serif', 'font-size': 11, color: v('--ink'), 'min-zoomed-font-size': 9, 'text-wrap': 'ellipsis', 'text-max-width': 120, 'text-background-color': v('--bg'), 'text-background-opacity': 0.75, 'text-background-padding': 1 } },
    { selector: 'node[tipo="hub"]', style: { shape: 'rectangle', width: 26, height: 26, 'background-color': 'data(color)', label: 'data(label)', 'font-weight': 600, 'font-size': 13, 'text-valign': 'bottom', 'text-margin-y': 7, 'min-zoomed-font-size': 0, 'z-index': 20 } },
  ];
  const resalte = [
    { selector: '.dim', style: { opacity: 0.07, 'text-opacity': 0.1 } },
    { selector: 'node.sel, node.hit', style: { 'border-width': 4, 'border-color': v('--accent') } },
    { selector: 'node[tipo="hub"].sel', style: { 'border-width': 4, 'border-color': v('--accent') } },
  ];
  cy = cytoscape({ container: cont, elements: datos.elements, style: [...base, ...datos.estilos, ...resalte], layout: { name: 'preset' }, minZoom: 0.15, maxZoom: 4, boxSelectionEnabled: false });
  cy.fit(undefined, 40);
  let sel = null;
  const enfocar = (n) => { cy.elements().removeClass('dim'); if (n) cy.elements().not(n.closedNeighborhood()).addClass('dim'); };
  const aplicarOcultos = () => cy.nodes().forEach((n) => { const p = n.data('partido'); if (p && state.gHide.has(p)) n.hide(); else n.show(); });
  aplicarOcultos();
  const tip = $('#cytip');
  const mostrarTip = (e) => { const d = e.target.data(); tip.textContent = datos.tooltip(d); tip.hidden = false; const r = e.renderedPosition; tip.style.left = Math.min(r.x + 14, cont.clientWidth - 330) + 'px'; tip.style.top = r.y + 14 + 'px'; };
  cy.on('mouseover', 'node', (e) => { cont.style.cursor = 'pointer'; enfocar(e.target); mostrarTip(e); });
  cy.on('mouseout', 'node', () => { cont.style.cursor = 'default'; enfocar(sel); tip.hidden = true; });
  cy.on('drag pan zoom', () => { tip.hidden = true; });
  cy.on('tap', 'node', (e) => {
    const n = e.target; cy.nodes().removeClass('sel');
    if (sel && sel.id() === n.id()) { sel = null; enfocar(null); return ponerDetalle(null); }
    sel = n; n.addClass('sel'); enfocar(n);
    ponerDetalle(datos.info && datos.info.has(n.id()) ? detalleConcepto(datos.info.get(n.id())) : detalleNodo(n));
  });
  cy.on('tap', (e) => { if (e.target === cy) { sel = null; cy.nodes().removeClass('sel'); enfocar(null); ponerDetalle(null); } });
  gRO = new ResizeObserver(() => cy && cy.resize()); gRO.observe(cont);
  const buscarNodo = (txt) => {
    cy.nodes().removeClass('hit'); const q = norm(txt).trim(); if (!q) return cy.animate({ fit: { eles: cy.elements(':visible'), padding: 40 }, duration: 250 });
    const hits = cy.nodes().filter((n) => norm((n.data('label') || '') + ' ' + (n.data('texto') || '')).includes(q));
    if (!hits.length) return;
    hits.addClass('hit'); cy.animate({ fit: { eles: hits, padding: 90 }, duration: 300 });
  };
  cy.scratch('api', { aplicarOcultos, buscarNodo });
  const caja = $('#gsearch'); if (caja && caja.value) buscarNodo(caja.value);
}

/* =====================================================================
   2. COMPARAR: dos partidos, tema a tema
   ===================================================================== */
function resumenPar(a, b, t) {
  const ca = conceptos(t)[a], cb = conceptos(t)[b];
  const comunes = [...ca].filter(([k]) => cb.has(k)).map(([k, c]) => ({ k, nombre: c.nombre, na: c.n, nb: cb.get(k).n, idsA: c.ids, idsB: cb.get(k).ids }))
    .sort((x, y) => Math.min(y.na, y.nb) - Math.min(x.na, x.nb) || (y.na + y.nb) - (x.na + x.nb));
  const solo = (m, o) => [...m].filter(([k]) => !o.has(k)).map(([k, c]) => ({ k, nombre: c.nombre, n: c.n, ids: c.ids })).sort((x, y) => y.n - x.n);
  const rels = debatesEn(t).filter((x) => { const s = state.byId[x.source]?.partido, g = state.byId[x.target]?.partido; return (s === a && g === b) || (s === b && g === a); });
  return { comunes, soloA: solo(ca, cb), soloB: solo(cb, ca), co: rels.filter(esCo), op: rels.filter((x) => !esCo(x)), na: propsDe(t).filter((p) => p.partido === a).length, nb: propsDe(t).filter((p) => p.partido === b).length };
}
const ladoRel = (x, a) => { const s = state.byId[x.source], g = state.byId[x.target]; return s.partido === a ? [s, g] : [g, s]; };
const PASO_CMP = 12, VER_CMP = 5;
const botonPdf = (id) => `<button type="button" class="btn sm" data-act="pdf" data-v="${esc(id)}">${icoDoc} Ver en el programa</button>`;
function listaProps(ids, partido, concepto) {
  const vis = ids.slice(0, VER_CMP).map((id) => fila(state.byId[id], '', false)).join('');
  const resto = ids.length - VER_CMP;
  return vis + (resto > 0 ? `<p class="more" style="margin-top:8px"><button type="button" class="btn sm" data-act="ent" data-p="${esc(partido)}" data-v="${esc(concepto)}">Ver las ${ids.length} en Puntos por partido</button></p>` : '');
}
function comparar() {
  const { a, b } = state, temas = nombresTemas();
  const res = Object.fromEntries(temas.map((t) => [t, resumenPar(a, b, t)]));
  const orden = temas.slice().sort((x, y) => (res[y].co.length + res[y].op.length) - (res[x].co.length + res[x].op.length) || (res[y].na + res[y].nb) - (res[x].na + res[x].nb));
  if (!state.cmpTema || !temas.includes(state.cmpTema)) state.cmpTema = orden[0];
  const t = state.cmpTema, R = res[t], tab = state.cmpTab;
  const tagA = tagParty(a), tagB = tagParty(b);
  const pestanas = [['comunes', 'Conceptos en común', R.comunes.length], ['co', 'Coinciden', R.co.length], ['op', 'Se oponen', R.op.length], ['excl', 'Solo uno de los dos', R.soloA.length + R.soloB.length]];
  const mas = (total, mostrados) => (total > mostrados ? `<p class="more"><button type="button" class="btn" data-act="cmpmas">Mostrar ${Math.min(PASO_CMP, total - mostrados)} más</button></p>` : '');
  const filaConcepto = (c, clave, ncols) => {
    const abierto = state.cmpOpen.has(clave);
    return `<div class="cc"><button type="button" class="cchead${ncols === 2 ? '' : ' uno'}" aria-expanded="${abierto}" data-act="cmpconc" data-v="${esc(clave)}">${chev}<span class="ccn">${esc(c.nombre)}</span>${ncols === 2 ? `<span class="ccv">${c.na}</span><span class="ccv">${c.nb}</span>` : `<span class="ccv">${c.n}</span>`}</button>${abierto ? (ncols === 2
      ? `<div class="ccbody dos"><div><p class="colp">${tagA}</p>${listaProps(c.idsA, a, c.nombre)}</div><div><p class="colp">${tagB}</p>${listaProps(c.idsB, b, c.nombre)}</div></div>`
      : `<div class="ccbody">${listaProps(c.ids, c.partido, c.nombre)}</div>`) : ''}</div>`;
  };
  let cuerpo = '';
  if (tab === 'comunes') {
    const n = Math.min(R.comunes.length, state.cmpMas);
    cuerpo = R.comunes.length
      ? `<p class="lead" style="margin-bottom:12px">Conceptos que tratan los dos partidos en este tema. Los números son sus propuestas; pulsa un concepto para leerlas lado a lado.</p><div class="cchdr"><span></span><span>Concepto</span><span class="ccv">${tagA}</span><span class="ccv">${tagB}</span></div>${R.comunes.slice(0, n).map((c) => filaConcepto(c, 'c:' + c.k, 2)).join('')}${mas(R.comunes.length, n)}`
      : '<p class="empty">No comparten conceptos en este tema.</p>';
  } else if (tab === 'co' || tab === 'op') {
    const arr = tab === 'co' ? R.co : R.op, n = Math.min(arr.length, state.cmpMas);
    cuerpo = arr.length
      ? `<p class="lead" style="margin-bottom:12px">${tab === 'co' ? 'Pares de propuestas que persiguen algo parecido.' : 'Pares de propuestas que plantean cosas contrarias.'} Detectados automáticamente, sin revisión humana.</p><div class="pairhdr"><span>${tagA}</span><span>${tagB}</span></div>${arr.slice(0, n).map((x) => {
        const [p, q] = ladoRel(x, a), motivo = x.motivo_revision || x.motivo;
        return `<div class="pairrow"><div><a class="pt" href="${url(p.id)}">${esc(p.texto)}</a>${botonPdf(p.id)}</div><div><a class="pt" href="${url(q.id)}">${esc(q.texto)}</a>${botonPdf(q.id)}</div>${motivo ? `<p class="why"><b>Por qué:</b> ${esc(motivo)}</p>` : ''}</div>`;
      }).join('')}${mas(arr.length, n)}`
      : `<p class="empty">${tab === 'co' ? 'No se han detectado coincidencias entre las propuestas de estos partidos en este tema.' : 'No se han detectado oposiciones. El análisis automático detecta pocas, así que su ausencia no prueba que no existan.'}</p>`;
  } else {
    const col = (p, arr, otro) => `<div><div class="pairhdr" style="grid-template-columns:1fr"><span>${tagParty(p)} <span class="muted">· ${arr.length} conceptos que no aparecen en ${esc(otro)}</span></span></div>${arr.length ? arr.slice(0, state.cmpMas).map((c) => filaConcepto({ ...c, partido: p }, 'x:' + p + ':' + c.k, 1)).join('') + mas(arr.length, Math.min(arr.length, state.cmpMas)) : '<p class="empty">Ninguno.</p>'}</div>`;
    cuerpo = `<p class="lead" style="margin-bottom:12px">Conceptos que solo trata uno de los dos partidos en este tema.</p><div class="cmpcols">${col(a, R.soloA, b)}${col(b, R.soloB, a)}</div>`;
  }
  return page(`
    ${crumb('<span>Comparar</span>')}
    ${head('Comparar dos partidos', 'Elige dos partidos y un tema. Los resultados se muestran siempre con los dos partidos en columnas paralelas.')}
    <div class="card toolbar"><label>Partido A${selectKV('a', a, opcionesPartidos())}</label><button type="button" class="btn sm" data-act="cmpswap" aria-label="Intercambiar partidos" title="Intercambiar">⇄</button><label>Partido B${selectKV('b', b, opcionesPartidos())}</label></div>
    ${a === b ? `<div class="callout">${info}<span>Elige dos partidos distintos.</span></div>` : ''}
    <div class="cmplayout">
      <nav class="temalist" aria-label="Temas"><div class="tlh"><span>Tema</span><span class="tlc"><span title="Coinciden">Coinc.</span><span title="Se oponen">Opon.</span></span></div>${orden.map((x) => `<button type="button" class="tl${x === t ? ' on' : ''}" data-act="cmptema" data-v="${esc(x)}"><span class="tln">${esc(x)}</span><span class="tlc"><span class="co">${res[x].co.length}</span><span>${res[x].op.length}</span></span></button>`).join('')}</nav>
      <section class="cmpmain" aria-label="Resultados de ${esc(t)}">
        <div class="head"><h2 style="font-size:20px">${esc(t)}</h2><p class="lead">${tagA} ${R.na} propuestas · ${tagB} ${R.nb} propuestas · <button type="button" class="tag plain" data-act="verpuntos" data-p="${esc(a)}" data-v="${esc(t)}">Ver las de ${esc(a)}</button> <button type="button" class="tag plain" data-act="verpuntos" data-p="${esc(b)}" data-v="${esc(t)}">Ver las de ${esc(b)}</button></p></div>
        <div class="tabs" role="tablist" aria-label="Qué comparar">${pestanas.map(([v, l, n]) => `<button type="button" class="tab" role="tab" aria-selected="${v === tab}" data-act="cmptab" data-v="${v}">${l} <span class="muted">${n}</span></button>`).join('')}</div>
        <div class="cmpbody2">${cuerpo}</div>
      </section>
    </div>`);
}

/* =====================================================================
   3. SIMILITUD entre partidos (TF-IDF + coseno + MDS)
   ===================================================================== */
const STOP = new Set('para como pero sobre entre desde hasta tambien mediante traves sera seran todas todos cada sin muy asi donde cuando esta este esto estos estas ellos ellas sus los las del una uno unos unas que por con mas son han ser sido tiene tienen tener hacer favor ademas dentro segun cada otras otros esta propuesta propone medidas medida'.split(' '));
const palabras = (p) => p._w || (p._w = (norm(p.texto).match(/[a-z0-9]{4,}/g) || []).filter((w) => !STOP.has(w)));
const memoSim = {};
function similitud_scope(scope) {
  if (memoSim[scope]) return memoSim[scope];
  const parties = nombresPartidos(), N = parties.length;
  const props = scope === '*' ? unicas() : propsDe(scope);
  const cont = Object.fromEntries(parties.map((p) => [p, new Map()]));
  props.forEach((q) => {
    const m = cont[q.partido]; if (!m) return;
    palabras(q).forEach((w) => m.set(w, (m.get(w) || 0) + 1));
    unicos(q.entidades).forEach((e) => { const k = 'c:' + norm(e).trim(); m.set(k, (m.get(k) || 0) + 2); });
  });
  const df = new Map();
  parties.forEach((p) => cont[p].forEach((_, t) => df.set(t, (df.get(t) || 0) + 1)));
  const vec = {};
  parties.forEach((p) => { const w = new Map(); cont[p].forEach((c, t) => w.set(t, Math.log(1 + c) * Math.log((N + 1) / df.get(t)))); vec[p] = w; });
  const nrm = Object.fromEntries(parties.map((p) => [p, Math.sqrt([...vec[p].values()].reduce((s, x) => s + x * x, 0)) || 1]));
  const sim = {};
  parties.forEach((x) => { sim[x] = {}; parties.forEach((y) => { let d = 0; const [s, l] = vec[x].size < vec[y].size ? [vec[x], vec[y]] : [vec[y], vec[x]]; s.forEach((wx, t) => { const wy = l.get(t); if (wy) d += wx * wy; }); sim[x][y] = d / (nrm[x] * nrm[y]); }); });
  return (memoSim[scope] = { parties, vec, sim, n: Object.fromEntries(parties.map((p) => [p, props.filter((q) => q.partido === p).length])) });
}
function mds(parties, sim) {
  const n = parties.length, D = parties.map((x) => parties.map((y) => (x === y ? 0 : 1 - sim[x][y])));
  const mx = Math.max(...D.flat()) || 1;
  let X = parties.map((_, i) => [Math.cos((2 * Math.PI * i) / n), Math.sin((2 * Math.PI * i) / n)]);
  for (let it = 0; it < 400; it++) {
    X = X.map((xi, i) => {
      let sx = 0, sy = 0;
      X.forEach((xj, j) => { if (i === j) return; const dx = xi[0] - xj[0], dy = xi[1] - xj[1], dist = Math.hypot(dx, dy) || 1e-6, t = D[i][j] / mx * 2; sx += xj[0] + (t * dx) / dist; sy += xj[1] + (t * dy) / dist; });
      return [sx / (n - 1), sy / (n - 1)];
    });
  }
  const xs = X.map((p) => p[0]), ys = X.map((p) => p[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  return X.map(([x, y]) => [(x - x0) / ((x1 - x0) || 1), (y - y0) / ((y1 - y0) || 1)]);
}
function porQue(scope, a, b) {
  const S = similitud_scope(scope), va = S.vec[a], vb = S.vec[b], comunes = [];
  va.forEach((wa, t) => { const wb = vb.get(t); if (wb) comunes.push([t, Math.min(wa, wb)]); });
  comunes.sort((x, y) => y[1] - x[1]);
  const etiqueta = (t) => (t.startsWith('c:') ? t.slice(2) : t);
  const dif = (v1, v2) => [...v1].map(([t, w]) => [t, w - (v2.get(t) || 0)]).filter(([, d]) => d > 0).sort((x, y) => y[1] - x[1]).slice(0, 8).map(([t]) => etiqueta(t));
  return { conceptos: comunes.filter(([t]) => t.startsWith('c:')).slice(0, 10).map(([t]) => etiqueta(t)), palabras: comunes.filter(([t]) => !t.startsWith('c:')).slice(0, 10).map(([t]) => t), soloA: dif(va, vb), soloB: dif(vb, va) };
}
const pct = (x) => Math.round(x * 100);
function similitud() {
  const sc = state.simTema, S = similitud_scope(sc), P = S.parties;
  const pares = P.flatMap((x, i) => P.slice(i + 1).map((y) => [x, y, S.sim[x][y]])).sort((p, q) => q[2] - p[2]);
  if (!state.simA || !state.simB || state.simA === state.simB) { state.simA = pares[0][0]; state.simB = pares[0][1]; }
  const { simA: a, simB: b } = state;
  const pos = mds(P, S.sim), VW = 560, VH = 340, m = 60;
  const xy = (i) => [m + pos[i][0] * (VW - 2 * m), m + pos[i][1] * (VH - 2 * m)];
  const lineas = pares.slice(0, 5).map(([x, y, s]) => { const [x1, y1] = xy(P.indexOf(x)), [x2, y2] = xy(P.indexOf(y)); return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="var(--accent)" stroke-opacity="${(0.15 + 0.6 * s).toFixed(2)}" stroke-width="${(1 + 4 * s).toFixed(1)}"/><text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 4}" text-anchor="middle" class="svgt muted">${pct(s)}%</text>`; }).join('');
  const puntos = P.map((p, i) => { const [x, y] = xy(i); return `<g><circle cx="${x}" cy="${y}" r="${8 + 10 * Math.sqrt(S.n[p] / Math.max(...Object.values(S.n)))}" fill="${color(p)}" stroke="var(--bg)" stroke-width="3"/><text x="${x}" y="${y + 34}" text-anchor="middle" class="svgt">${esc(labelParty(p))}</text></g>`; }).join('');
  const matriz = `<div class="tablewrap"><table class="simtab"><thead><tr><th></th>${P.map((p) => `<th class="num">${esc(labelParty(p))}</th>`).join('')}</tr></thead><tbody>${P.map((x) => `<tr><td>${tagParty(x)}</td>${P.map((y) => x === y ? '<td class="num muted">—</td>' : `<td class="num"><button type="button" class="cell${(x === a && y === b) || (x === b && y === a) ? ' on' : ''}" style="background:rgba(217,72,15,${(0.05 + 0.5 * S.sim[x][y]).toFixed(2)})" data-act="par" data-p="${esc(x)}" data-v="${esc(y)}">${pct(S.sim[x][y])}%</button></td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const temas = nombresTemas(), sims = temas.map((t) => ({ t, s: similitud_scope(t).sim[a][b] }));
  const maxS = Math.max(...sims.map((x) => x.s), 0.01);
  const barras = sims.slice().sort((x, y) => y.s - x.s).map((x) => `<button type="button" class="bar${state.simTema === x.t ? ' on' : ''}" data-act="simtema" data-v="${esc(x.t)}"><span class="bl">${esc(x.t)}</span><span class="bt"><i style="width:${(100 * x.s / maxS).toFixed(0)}%"></i></span><span class="bv">${pct(x.s)}%</span></button>`).join('');
  const w = porQue(sc, a, b);
  return page(`
    ${crumb('<span>Similitud</span>')}
    ${head('Similitud entre partidos', 'Cuánto se parecen los programas por el vocabulario y los conceptos que usan. Cuanto más cerca están dos partidos en el mapa, más se parecen.')}
    <div class="card toolbar"><label>Ámbito${selectKV('simTema', sc, [['*', 'Todos los temas'], ...nombresTemas().map((t) => [t, t])])}</label>
      <span class="muted" style="font-size:13px;align-self:center">Método: TF-IDF sobre palabras y conceptos, similitud coseno y mapa por escalado multidimensional.</span></div>
    <div class="simgrid">
      <section class="card"><h2>Mapa de proximidad</h2><p class="lead" style="margin-bottom:6px">Las líneas marcan los 5 pares más parecidos.</p><svg viewBox="0 0 ${VW} ${VH}" class="svgmap" role="img" aria-label="Mapa de proximidad entre partidos">${lineas}${puntos}</svg></section>
      <section class="card"><h2>Matriz de similitud</h2><p class="lead" style="margin-bottom:6px">Pulsa una celda para ver por qué.</p>${matriz}</section>
    </div>
    <section class="card"><h2>${tagParty(a)} y ${tagParty(b)}: ${pct(S.sim[a][b])}% de similitud ${sc === '*' ? 'global' : 'en ' + esc(sc)}</h2>
      <div class="simgrid" style="margin-top:14px">
        <div><h3>Por temática</h3><p class="lead" style="margin-bottom:8px">En qué temas se parecen más. Pulsa uno para ver el detalle.</p><div class="bars">${barras}</div></div>
        <div><h3>Por qué se parecen</h3><p class="lead" style="margin-bottom:8px">Lo que más pesa en los dos programas${sc === '*' ? '' : ' en ' + esc(sc)}.</p>
          <p class="lab">Conceptos comunes</p>${w.conceptos.length ? chips(w.conceptos) : '<p class="empty" style="padding:0">Ninguno.</p>'}
          <p class="lab">Palabras comunes</p>${chips(w.palabras)}
          <p class="lab">Más de ${esc(a)}</p>${chips(w.soloA)}<p class="lab">Más de ${esc(b)}</p>${chips(w.soloB)}</div>
      </div></section>`);
}

/* =====================================================================
   4. PUNTOS POR PARTIDO (con enlace al PDF)
   ===================================================================== */
function puntos() {
  const p = state.ptab, q = norm(state.pq).trim();
  let lista = state.ptema ? propsDe(state.ptema).filter((x) => x.partido === p) : unicas().filter((x) => x.partido === p);
  if (q) lista = lista.filter((x) => q.split(/\s+/).every((t) => norm(x.texto).includes(t) || norm(x.entidades.join(' ')).includes(t)));
  const n = Math.min(lista.length, state.pmas);
  return page(`
    ${crumb('<span>Puntos por partido</span>')}
    ${head(`${dot(p)} ${esc(labelParty(p))}`, 'Todas las propuestas del partido, una a una. Cada una abre el programa original en el lateral con el párrafo subrayado.')}
    <div class="tabs" role="tablist" aria-label="Partidos">${nombresPartidos().map((x) => `<button type="button" class="tab" role="tab" aria-selected="${x === p}" data-act="ptab" data-v="${esc(x)}">${esc(labelParty(x))}</button>`).join('')}</div>
    <div class="card toolbar"><label>Tema${select('ptema', state.ptema, nombresTemas(), 'Todos')}</label><label style="flex:1;min-width:200px">Filtrar<input id="pq" type="search" autocomplete="off" placeholder="Palabra o concepto" value="${esc(state.pq)}" style="height:36px;font-size:14px;padding:0 12px"></label><span class="muted" style="font-size:13px;align-self:center">${lista.length} propuestas</span></div>
    <section class="card" id="plist">${lista.length ? `<div class="rows">${lista.slice(0, n).map((x) => fila(x, `<span>${esc(x.tema)}</span>`, false)).join('')}</div>${lista.length > n ? `<p class="more"><button type="button" class="btn" data-act="pmas">Mostrar ${Math.min(PASO, lista.length - n)} más</button></p>` : ''}` : '<p class="empty">No hay propuestas con estos filtros.</p>'}</section>`);
}

/* ---------- Propuesta ---------- */
function resaltar(texto, cita) {
  const i = cita ? texto.indexOf(cita) : -1;
  if (i < 0) return esc(texto);
  return esc(texto.slice(0, i)) + '<mark>' + esc(cita) + '</mark>' + esc(texto.slice(i + cita.length));
}
const detalles = {}, shards = {};
const shardDe = (id) => ([...id].reduce((a, c) => a + c.charCodeAt(0), 0) % 256).toString(16).padStart(2, '0');
async function detalle(id) {
  const k = shardDe(id);
  if (!shards[k]) {
    shards[k] = fetch('data/propuestas/' + k + '.json').then((r) => { if (!r.ok) { delete shards[k]; throw new Error(r.status); } return r.json(); });
  }
  const d = (await shards[k])[id];
  if (!d) throw new Error('Propuesta no encontrada');
  return d;
}
async function propuesta(id) {
  $('#view').innerHTML = page('<p class="muted">Cargando propuesta…</p>');
  let d;
  try { d = await detalle(id); } catch (e) { $('#view').innerHTML = page('<div class="err">Propuesta no encontrada.</div>'); return; }
  if (route().r !== 'propuesta') return;
  let evidencias = [];
  try { evidencias = JSON.parse(d.evidencias_json || '[]'); } catch (_) { evidencias = []; }
  const campos = [['Acción', d.accion], ['Objetivo', d.objetivo], ['Destinatarios', d.destinatarios], ['Instrumento', d.instrumento], ['Ámbito', d.ambito_territorial], ['Plazo', d.plazo], ['Cuantía', d.cuantia]].filter(([, v]) => v && String(v).trim());
  const fuente = [d.titulo, d.seccion].filter(Boolean).join(' › ');
  const rel = d.relaciones.map((x) => `<a class="row" href="${url(x.id)}"><span class="meta">${tagRel(x)}${tagParty(x.partido)}${auto(x)}</span><span class="x">${esc(x.texto)}</span>${x.motivo_revision || x.motivo ? `<span class="muted" style="font-size:14px">${esc(x.motivo_revision || x.motivo)}</span>` : ''}</a>`).join('');
  const af = d.afines.map((x) => `<a class="row" href="${url(x.id)}"><span class="meta">${tagParty(x.partido)}</span><span class="x">${esc(x.texto)}</span></a>`).join('');
  const extra = evidencias.filter((e) => e.fragmento !== 'principal').map((e) => `<p><b>Cita del fragmento ${e.fragmento === 'anterior' ? 'anterior' : 'siguiente'}:</b> «${esc(e.cita)}»</p>`).join('');
  $('#view').innerHTML = page(`
    ${crumb('<a href="#/puntos" data-act="goparty" data-v="' + esc(d.partido) + '">Puntos por partido</a>', '<span>Propuesta</span>')}
    <div class="head"><h1 class="long">${esc(d.texto)}</h1><p><button type="button" class="btn pri" data-act="pdf" data-v="${esc(d.id)}">${icoDoc} Ver en el programa${d.pagina ? ' (pág. ' + d.pagina + ')' : ''}</button></p></div>
    <section class="card"><dl class="props"><dt>Partido</dt><dd>${tagParty(d.partido)}</dd><dt>Tema</dt><dd>${esc(d.tema)}</dd>${d.entidades.length ? `<dt>Conceptos</dt><dd>${chips(d.entidades, true, d.partido)}</dd>` : ''}${fuente ? `<dt>Fuente</dt><dd>${esc(fuente)}</dd>` : ''}${campos.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('')}</dl></section>
    <div class="callout">${info}<span>La explicación de arriba es un resumen automático. Las palabras exactas del partido están en el texto original, más abajo.</span></div>
    <section class="card"><h2 style="margin-bottom:12px">Texto original</h2>
    ${d.cita ? `<div class="quote">«${esc(d.cita)}»</div>` : ''}${extra}
    <div class="srcbox">${d.anterior ? `<p class="ctx">${esc(d.anterior)}</p>` : ''}${d.chunk ? `<p>${resaltar(d.chunk, d.cita)}</p>` : '<p>Sin fragmento enlazado.</p>'}${d.siguiente ? `<p class="ctx">${esc(d.siguiente)}</p>` : ''}</div></section>
    ${rel ? `<section class="card"><h2>Relaciones con otros partidos</h2><div class="rows">${rel}</div></section>` : ''}
    ${af ? `<section class="card"><h2>Otros partidos sobre los mismos conceptos</h2><div class="rows">${af}</div></section>` : ''}`);
}

/* =====================================================================
   Visor de PDF lateral (PDF.js) con la cita subrayada
   ===================================================================== */
const visor = { doc: null, url: null, pag: 1, total: 0, cita: null, objetivo: null, token: 0, lib: null };
function cargarPdfJs() {
  if (visor.lib) return visor.lib;
  return (visor.lib = new Promise((ok, ko) => {
    if (window.pdfjsLib) return ok(window.pdfjsLib);
    const s = document.createElement('script'); s.src = PDFJS;
    s.onload = () => { window.pdfjsLib.GlobalWorkerOptions.workerSrc = PDFJS_WORKER; ok(window.pdfjsLib); };
    s.onerror = () => { visor.lib = null; ko(new Error('No se pudo cargar PDF.js (¿sin conexión?)')); };
    document.head.appendChild(s);
  }));
}
const aviso = (t) => { $('#pdfmsg').textContent = t || ''; $('#pdfmsg').hidden = !t; };
function cerrarPdf() { document.body.classList.remove('pdf-open'); $('#pdfpanel').hidden = true; visor.token++; }
async function abrirPdf(id) {
  let d;
  try { d = await detalle(id); } catch (e) { return; }
  if (!d.pdf) return;
  document.body.classList.add('pdf-open'); $('#pdfpanel').hidden = false;
  $('#pdftitle').textContent = `${d.partido} · ${d.source}`;
  $('#pdfcita').innerHTML = d.cita ? `<b>Cita:</b> «${esc(d.cita)}»` : '';
  aviso('Cargando el programa…'); $('#pdfpages').innerHTML = '';
  try {
    const lib = await cargarPdfJs();
    if (visor.url !== d.pdf) { if (visor.doc) await visor.doc.destroy(); visor.doc = null; visor.doc = await lib.getDocument(d.pdf).promise; visor.url = d.pdf; }
    visor.total = visor.doc.numPages; visor.cita = d.cita; visor.objetivo = d.pagina || null;
    await irPagina(d.pagina || 1);
    aviso(d.pagina ? '' : 'No se pudo localizar la página exacta; se abre el inicio del documento. Usa la cita de arriba para buscarla.');
  } catch (e) { aviso('No se pudo abrir el PDF: ' + (e.message || e)); }
}
async function irPagina(n) {
  const token = ++visor.token;
  visor.pag = Math.min(Math.max(1, n), visor.total);
  $('#pdfnum').textContent = `Página ${visor.pag} de ${visor.total}`;
  const pg = await visor.doc.getPage(visor.pag);
  const cont = $('#pdfbody'), ancho = Math.max(280, cont.clientWidth - 24);
  const vp0 = pg.getViewport({ scale: 1 }), escala = ancho / vp0.width, vp = pg.getViewport({ scale: escala }), dpr = window.devicePixelRatio || 1;
  const cv = document.createElement('canvas'); cv.width = vp.width * dpr; cv.height = vp.height * dpr; cv.style.width = vp.width + 'px'; cv.style.height = vp.height + 'px';
  await pg.render({ canvasContext: cv.getContext('2d'), viewport: vp, transform: dpr !== 1 ? [dpr, 0, 0, dpr, 0, 0] : null }).promise;
  if (token !== visor.token) return;
  const wrap = document.createElement('div'); wrap.className = 'pdfpage'; wrap.style.width = vp.width + 'px'; wrap.appendChild(cv);
  $('#pdfpages').replaceChildren(wrap);
  if (visor.cita && visor.pag === visor.objetivo) {
    const tc = await pg.getTextContent(); if (token !== visor.token) return;
    const rects = rectsCita(tc.items, vp, visor.cita);
    rects.forEach((r) => { const h = document.createElement('div'); h.className = 'hl'; h.style.cssText = `left:${r.x}px;top:${r.y}px;width:${r.w}px;height:${r.h}px`; wrap.appendChild(h); });
    if (rects.length) cont.scrollTo({ top: Math.max(0, rects[0].y - 120), behavior: 'smooth' });
    else aviso('Página localizada, pero no se pudo subrayar el párrafo exacto. La cita está arriba.');
  } else cont.scrollTo({ top: 0 });
}
function rectsCita(items, vp, cita) {
  const sq = (c) => norm(c).replace(/[^a-z0-9]/g, '');
  let texto = ''; const mapa = [];
  items.forEach((it, i) => { for (let j = 0; j < it.str.length; j++) { const c = sq(it.str[j]); if (c) { mapa.push([i, j]); texto += c; } } });
  const q = sq(cita); if (!q || !texto) return [];
  let ini = texto.indexOf(q), fin = ini + q.length - 1;
  if (ini < 0) {
    const k = Math.min(28, q.length), a = texto.indexOf(q.slice(0, k));
    const b = a >= 0 ? texto.indexOf(q.slice(-k), a) : -1;
    if (a < 0 || b < 0) return [];
    ini = a; fin = b + k - 1;
  }
  const por = new Map();
  for (let p = ini; p <= fin; p++) { const [i, j] = mapa[p]; const r = por.get(i) || [j, j]; r[0] = Math.min(r[0], j); r[1] = Math.max(r[1], j); por.set(i, r); }
  const out = [];
  por.forEach(([j0, j1], i) => {
    const it = items[i]; if (!it.width) return;
    const tx = window.pdfjsLib.Util.transform(vp.transform, it.transform), len = it.str.length || 1, w = it.width * vp.scale;
    const h = Math.hypot(tx[2], tx[3]) || it.height * vp.scale;
    out.push({ x: tx[4] + (j0 / len) * w, y: tx[5] - h * 0.85, w: ((j1 - j0 + 1) / len) * w, h: h * 1.1 });
  });
  return out;
}

/* ---------- eventos ---------- */
document.addEventListener('click', (e) => {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const v = el.dataset.v;
  switch (el.dataset.act) {
    case 'pdf': e.preventDefault(); abrirPdf(v); return;
    case 'goparty': state.ptab = v; state.ptema = ''; state.pq = ''; state.pmas = PASO; location.hash = '#/puntos'; if (route().r === 'puntos') render(); return;
    case 'verpuntos': state.ptab = el.dataset.p; const esTema = nombresTemas().includes(v); state.ptema = esTema ? v : ''; state.pq = esTema ? '' : v; state.pmas = PASO; location.hash = '#/puntos'; if (route().r === 'puntos') render(); return;
    case 'ent': state.ptab = el.dataset.p || state.ptab; state.ptema = ''; state.pq = v; state.pmas = PASO; location.hash = '#/puntos'; if (route().r === 'puntos') render(); return;
    case 'cyzoom': if (cy) { const c = { x: cy.width() / 2, y: cy.height() / 2 }; if (v === 'fit') cy.animate({ fit: { eles: cy.elements(':visible'), padding: 40 }, duration: 250 }); else cy.animate({ zoom: { level: cy.zoom() * (v === 'in' ? 1.35 : 1 / 1.35), renderedPosition: c }, duration: 150 }); } return;
    case 'gparty': state.gHide.has(v) ? state.gHide.delete(v) : state.gHide.add(v); el.setAttribute('aria-pressed', !state.gHide.has(v)); if (cy) cy.scratch('api').aplicarOcultos(); return;
    case 'ptab': state.ptab = v; state.pmas = PASO; break;
    case 'pmas': state.pmas += PASO; break;
    case 'cmptema': state.cmpTema = v; state.cmpOpen = new Set(); state.cmpMas = PASO_CMP; break;
    case 'cmptab': state.cmpTab = v; state.cmpMas = PASO_CMP; break;
    case 'cmpconc': state.cmpOpen.has(v) ? state.cmpOpen.delete(v) : state.cmpOpen.add(v); break;
    case 'cmpmas': state.cmpMas += PASO_CMP; break;
    case 'cmpswap': [state.a, state.b] = [state.b, state.a]; state.cmpOpen = new Set(); break;
    case 'par': state.simA = el.dataset.p; state.simB = v; break;
    case 'simtema': state.simTema = v; break;
  }
  render();
});
document.addEventListener('change', (e) => {
  const k = e.target.dataset.sel;
  if (!k) return;
  state[k] = e.target.value;
  if (k === 'ptema') state.pmas = PASO;
  if (k === 'a' || k === 'b') { state.cmpOpen = new Set(); state.cmpMas = PASO_CMP; }
  if (k === 'simTema') { state.simA = null; }
  render();
});
document.addEventListener('input', (e) => {
  if (e.target.type === 'range' && e.target.nextElementSibling) e.target.nextElementSibling.textContent = e.target.value;
  if (e.target.id === 'gsearch' && cy) cy.scratch('api').buscarNodo(e.target.value);
  if (e.target.id === 'pq') { state.pq = e.target.value; state.pmas = PASO; const pos = e.target.selectionStart; render(); const i = $('#pq'); if (i) { i.focus(); i.setSelectionRange(pos, pos); } }
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (!$('#pdfpanel').hidden) cerrarPdf(); else cerrarDetalle(); } });
$('#detclose').addEventListener('click', cerrarDetalle);
$('#pdfclose').addEventListener('click', cerrarPdf);
$('#pdfprev').addEventListener('click', () => visor.doc && irPagina(visor.pag - 1));
$('#pdfnext').addEventListener('click', () => visor.doc && irPagina(visor.pag + 1));
init();
