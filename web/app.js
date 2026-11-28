/* UI estática de programas electorales. Datos en data/ (scripts/exportar_sitio_estatico.py), PDF en docs/. */
const COLORS = { PP: '#2563EB', PSOE: '#DB2777', VOX: '#0D9488', Sumar: '#C2410C', Podemos: '#A16207', 'Frente Amplio': '#475569' };
const FALLBACK = ['#0369A1', '#B45309', '#4D7C0F', '#9D174D'];
const PDFJS = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js';
const PDFJS_WORKER = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
const PAGE = 5, PASO = 30, MAX_RES = 50, MAX_REL = 90, K_CONC = 20;

const state = {
  data: null, byId: {}, tema: null, a: null, b: null, gmodo: 'conceptos', gtipo: 'todas',
  abiertos: new Set(), ptab: null, ptema: '', pq: '', pmas: PASO,
  simTema: '*', simA: null, simB: null, q: '', sparty: '', stema: '',
};
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const color = (p) => COLORS[p] || FALLBACK[[...p].reduce((a, c) => a + c.charCodeAt(0), 0) % FALLBACK.length];
const dot = (p) => `<span class="dot" style="background:${color(p)}"></span>`;
const tagParty = (p) => `<span class="tag" style="--c:${color(p)}">${esc(p)}</span>`;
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
const chips = (arr, act) => `<span class="chips">${unicos(arr).map((e) => (act ? `<button type="button" class="tag plain" data-act="ent" data-v="${esc(e)}">${esc(e)}</button>` : `<span class="tag plain">${esc(e)}</span>`)).join('')}</span>`;
const select = (id, valor, opciones, vacio) => `<select id="${id}" data-sel="${id}" aria-label="${esc(id)}">${vacio !== undefined ? `<option value="">${esc(vacio)}</option>` : ''}${opciones.map((o) => `<option value="${esc(o)}"${o === valor ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select>`;
const selectKV = (id, valor, pares) => `<select id="${id}" data-sel="${id}" aria-label="${esc(id)}">${pares.map(([v, l]) => `<option value="${esc(v)}"${v === valor ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>`;
const nombresPartidos = () => state.data.partidos.map((p) => p.nombre);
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
  $('#side-parties').innerHTML = d.partidos.map((p) => `<button type="button" class="sideparty" data-act="goparty" data-v="${esc(p.nombre)}">${dot(p.nombre)}${esc(p.nombre)}<span class="n">${p.total_propuestas}</span></button>`).join('');
  render();
}

/* ---------- router ---------- */
function route() { const [r, id] = location.hash.replace(/^#\//, '').split('/'); return { r: r || 'tema', id: id ? decodeURIComponent(id) : null }; }
let gAnim = 0;
function render() {
  if (!state.data) return;
  const { r, id } = route();
  document.querySelectorAll('#nav .nav').forEach((a) => {
    const on = a.dataset.route === (r === 'propuesta' ? 'puntos' : r);
    a.classList.toggle('on', on);
    if (on) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
  });
  cancelAnimationFrame(gAnim); if (gRO) gRO.disconnect(); cerrarDetalle();
  if (r === 'propuesta') return propuesta(id);
  const view = { tema, comparar, similitud, puntos, buscar }[r] || tema;
  $('#view').innerHTML = view();
  if (r === 'tema' || !{ comparar: 1, similitud: 1, puntos: 1, buscar: 1 }[r]) (state.gmodo === 'conceptos' ? montarConceptos : montarRelaciones)();
}
window.addEventListener('hashchange', () => { render(); window.scrollTo(0, 0); });

/* =====================================================================
   1. TEMA: visión global de una temática
   ===================================================================== */
function tema() {
  const modos = [['conceptos', 'Conceptos por partido'], ['relaciones', 'Relaciones entre propuestas']];
  const tipos = [['todas', 'Coincidencias y oposiciones'], ['co', 'Solo coincidencias'], ['op', 'Solo oposiciones']];
  const rel = state.gmodo === 'relaciones';
  const nRel = relsGrafo().length;
  const ayuda = rel
    ? 'Cada partido es un nodo grande con sus propuestas alrededor. Las líneas entre propuestas son coincidencias (verde) u oposiciones (naranja) detectadas automáticamente.'
    : 'Cada punto es un concepto del tema. Queda más cerca de los partidos que más lo tratan: en medio, conceptos compartidos; junto a un partido, conceptos que casi solo menciona él. El grosor de la línea es el número de propuestas.';
  return page(`
    ${crumb('<span>Tema</span>')}
    ${head('Visión global de una temática', 'Elige un tema para ver cómo se reparten los partidos sus conceptos y qué relaciones hay entre sus propuestas.')}
    <div class="card toolbar"><label>Tema${select('tema', state.tema, nombresTemas())}</label><label>Vista${selectKV('gmodo', state.gmodo, modos)}</label>${rel ? `<label>Relaciones${selectKV('gtipo', state.gtipo, tipos)}</label><span class="muted" style="font-size:13px;align-self:center">${nRel > MAX_REL ? `Se muestran ${MAX_REL} de ${nRel}` : `${nRel} relaciones`}</span>` : ''}</div>
    <p class="lead" style="margin:0">${ayuda}</p>
    <section class="card" style="padding:0;overflow:hidden"><div class="gwrap"><canvas id="gc" role="img" aria-label="Grafo del tema ${esc(state.tema)}"></canvas></div>
      <div class="glegend">${rel ? '<span><i class="ln co"></i>Posible coincidencia</span><span><i class="ln op"></i>Posible oposición</span><span><i class="ln own"></i>Propuesta del partido</span>' : '<span><i class="ln own" style="border-top-width:3px"></i>Más propuestas = línea más gruesa</span><span>Pulsa un concepto para ver sus propuestas</span>'}</div></section>
    `);
}
const relsGrafo = () => debatesEn(state.tema).filter((x) => state.gtipo === 'todas' || (state.gtipo === 'co') === esCo(x));

function preparar(cv, alto) {
  const W = cv.clientWidth || 800, H = alto || Math.min(640, Math.max(420, W * 0.62)), dpr = window.devicePixelRatio || 1;
  cv.width = W * dpr; cv.height = H * dpr; cv.style.height = H + 'px';
  const ctx = cv.getContext('2d'); ctx.scale(dpr, dpr);
  const css = getComputedStyle(document.documentElement);
  return { W, H, ctx, v: (k) => css.getPropertyValue(k).trim() };
}
let gRO = null;
/* mantiene el grafo ajustado cuando el contenedor cambia de ancho (p. ej. al abrir el panel de detalle) */
function observar(cv, H, getW, aplicar, dibujar) {
  if (gRO) gRO.disconnect();
  const dpr = window.devicePixelRatio || 1;
  gRO = new ResizeObserver(() => {
    const nW = cv.parentElement.clientWidth;
    if (!nW || Math.abs(nW - getW()) < 2) return;
    aplicar(nW); cv.width = nW * dpr; cv.height = H * dpr; cv.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0); dibujar();
  });
  gRO.observe(cv.parentElement);
}
function cerrarDetalle() { document.body.classList.remove('det-open'); $('#detpanel').hidden = true; }
function ponerDetalle(html) {
  if (!html) return cerrarDetalle();
  $('#detbody').innerHTML = html; $('#detbody').scrollTop = 0;
  $('#detpanel').hidden = false; document.body.classList.add('det-open');
}

/* --- vista de conceptos --- */
function montarConceptos() {
  const cv = $('#gc'); if (!cv) return;
  let { W, H, ctx, v } = preparar(cv, Math.min(680, Math.max(460, $('#gc').clientWidth * 0.66)));
  const porPartido = conceptos(state.tema);
  const parties = nombresPartidos().filter((p) => porPartido[p].size);
  const total = new Map();
  parties.forEach((p) => porPartido[p].forEach((c, k) => { const t = total.get(k) || { n: 0, nombre: c.nombre, partes: {} }; t.n += c.n; t.partes[p] = c; total.set(k, t); }));
  const top = [...total.entries()].filter(([, t]) => t.n >= 2).sort((a, b) => b[1].n - a[1].n).slice(0, K_CONC);
  if (!top.length) { ctx.fillStyle = v('--muted'); ctx.font = '14px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('Este tema no tiene conceptos repetidos.', W / 2, H / 2); return; }
  const R = Math.min(W * 0.4, H * 0.42), cx = W / 2, cy = H / 2;
  const hubs = parties.map((p, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / parties.length; return { hub: true, partido: p, x: cx + R * Math.cos(a), y: cy + R * Math.sin(a), r: 13 }; });
  const hub = Object.fromEntries(hubs.map((h) => [h.partido, h]));
  const maxN = Math.max(...top.map(([, t]) => t.n));
  const nodos = top.map(([k, t]) => {
    const ps = Object.entries(t.partes), sw = ps.reduce((a, [, c]) => a + c.n, 0);
    const gx = ps.reduce((a, [p, c]) => a + hub[p].x * c.n, 0) / sw, gy = ps.reduce((a, [p, c]) => a + hub[p].y * c.n, 0) / sw;
    const dom = ps.sort((a, b) => b[1].n - a[1].n)[0][0];
    return { k, t, gx, gy, x: gx + (Math.random() - 0.5) * 30, y: gy + (Math.random() - 0.5) * 30, vx: 0, vy: 0, r: 5 + 9 * Math.sqrt(t.n / maxN), dom, partes: Object.entries(t.partes) };
  });
  const maxE = Math.max(...nodos.flatMap((n) => n.partes.map(([, c]) => c.n)));
  let sel = null, hov = null, it = 0;
  const dibujar = () => {
    ctx.clearRect(0, 0, W, H);
    nodos.forEach((n) => n.partes.forEach(([p, c]) => {
      const on = !sel || sel === n;
      ctx.globalAlpha = on ? (sel ? 0.9 : 0.35) : 0.05; ctx.strokeStyle = color(p); ctx.lineWidth = 0.6 + 4 * (c.n / maxE);
      ctx.beginPath(); ctx.moveTo(n.x, n.y); ctx.lineTo(hub[p].x, hub[p].y); ctx.stroke();
    }));
    ctx.globalAlpha = 1;
    hubs.forEach((h) => { ctx.beginPath(); ctx.arc(h.x, h.y, h.r, 0, 7); ctx.fillStyle = color(h.partido); ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = v('--card'); ctx.stroke(); ctx.fillStyle = v('--ink'); ctx.font = '600 12px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText(h.partido, h.x, h.y + h.r + 16); });
    ctx.font = '11px Inter, sans-serif';
    nodos.forEach((n) => {
      const on = !sel || sel === n; ctx.globalAlpha = on ? 1 : 0.2;
      ctx.beginPath(); ctx.arc(n.x, n.y, n.r + (n === hov ? 2 : 0), 0, 7); ctx.fillStyle = v('--card'); ctx.fill();
      ctx.lineWidth = n === sel ? 3 : 2; ctx.strokeStyle = color(n.dom); ctx.stroke();
      ctx.fillStyle = v('--ink'); ctx.textAlign = 'center'; ctx.fillText(n.t.nombre.length > 22 ? n.t.nombre.slice(0, 21) + '…' : n.t.nombre, n.x, n.y - n.r - 5);
    });
    ctx.globalAlpha = 1;
  };
  const paso = () => {
    const al = Math.max(0.03, 1 - it / 260);
    nodos.forEach((n) => { n.vx += (n.gx - n.x) * 0.06 * al; n.vy += (n.gy - n.y) * 0.06 * al; });
    for (let i = 0; i < nodos.length; i++) for (let j = i + 1; j < nodos.length; j++) {
      const a = nodos[i], b = nodos[j]; let dx = a.x - b.x, dy = a.y - b.y; const d2 = dx * dx + dy * dy || 0.01, mind = a.r + b.r + 44;
      if (d2 > mind * mind * 4) continue;
      const d = Math.sqrt(d2), f = (mind * mind * 0.9 / d2) * al; dx = (dx / d) * f; dy = (dy / d) * f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
    }
    nodos.forEach((n) => { n.vx *= 0.8; n.vy *= 0.8; n.x = Math.min(W - 30, Math.max(30, n.x + n.vx)); n.y = Math.min(H - 20, Math.max(24, n.y + n.vy)); });
    it++;
  };
  const bucle = () => { for (let k = 0; k < 3 && it < 260; k++) paso(); dibujar(); if (it < 260) gAnim = requestAnimationFrame(bucle); };
  bucle();
  observar(cv, H, () => W, (nW) => { const k = nW / W; W = nW; hubs.forEach((h) => { h.x *= k; }); nodos.forEach((n) => { n.x *= k; n.gx *= k; }); }, dibujar);
  const cerca = (e) => { const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, bd = 400; nodos.forEach((n) => { const d = (n.x - x) ** 2 + (n.y - y) ** 2; if (d < Math.max(bd, 0) && d < (n.r + 8) ** 2 + 100) { bd = d; best = n; } }); return best; };
  cv.addEventListener('mousemove', (e) => { const n = cerca(e); if (n !== hov) { hov = n; cv.style.cursor = n ? 'pointer' : 'default'; dibujar(); } });
  cv.addEventListener('click', (e) => {
    const n = cerca(e); sel = n && n !== sel ? n : null; dibujar();
    if (!sel) return ponerDetalle(null);
    ponerDetalle(`<h2 style="margin-bottom:4px">${esc(sel.t.nombre)}</h2><p class="lead" style="margin-bottom:12px">${sel.t.n} propuestas en ${esc(state.tema)}. <button type="button" class="tag plain" data-act="ent" data-v="${esc(sel.t.nombre)}">Buscar en todos los temas</button></p>`
      + sel.partes.sort((a, b) => b[1].n - a[1].n).map(([p, c]) => `<div class="fold"><div class="foldhead" style="cursor:default">${tagParty(p)}<span class="n">${c.n} propuestas</span></div><div class="foldbody">${c.ids.slice(0, 3).map((id) => fila(state.byId[id], '', false)).join('')}${c.n > 3 ? `<p class="more"><button type="button" class="btn" data-act="verpuntos" data-p="${esc(p)}" data-v="${esc(sel.t.nombre)}">Ver las ${c.n} en Puntos por partido</button></p>` : ''}</div></div>`).join(''));
  });
}

/* --- vista de relaciones entre propuestas --- */
function montarRelaciones() {
  const cv = $('#gc'); if (!cv) return;
  let { W, H, ctx, v } = preparar(cv);
  const rels = relsGrafo().slice(0, MAX_REL);
  const nodes = new Map(), links = [];
  if (!rels.length) { ctx.fillStyle = v('--muted'); ctx.font = '14px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText('No hay relaciones de este tipo en este tema.', W / 2, H / 2); return; }
  const parties = [...new Set(rels.flatMap((x) => [state.byId[x.source].partido, state.byId[x.target].partido]))];
  const R = Math.min(W, H) * 0.4, cx = W / 2, cy = H / 2;
  parties.forEach((pn, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / parties.length; nodes.set('P:' + pn, { id: 'P:' + pn, hub: true, partido: pn, x: cx + R * Math.cos(a), y: cy + R * Math.sin(a), vx: 0, vy: 0, r: 15 }); });
  const prop = (id) => {
    if (!nodes.has(id)) {
      const q = state.byId[id], h = nodes.get('P:' + q.partido);
      nodes.set(id, { id, partido: q.partido, texto: q.texto, x: h.x + (Math.random() - 0.5) * 60, y: h.y + (Math.random() - 0.5) * 60, vx: 0, vy: 0, r: 4.5 });
      links.push({ a: nodes.get(id), b: h, k: 'own' });
    }
    return nodes.get(id);
  };
  rels.forEach((x) => { const a = prop(x.source), b = prop(x.target); links.push({ a, b, k: esCo(x) ? 'co' : 'op', rel: x }); });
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
      if (n.hub) { ctx.fillStyle = v('--ink'); ctx.font = '600 12px Inter, sans-serif'; ctx.textAlign = 'center'; ctx.fillText(n.partido, n.x, n.y + n.r + 16); }
    });
    ctx.globalAlpha = 1;
  };
  const paso = () => {
    const al = Math.max(0.03, 1 - it / 300);
    for (let i = 0; i < props.length; i++) for (let j = i + 1; j < props.length; j++) {
      const a = props[i], b = props[j]; let dx = a.x - b.x, dy = a.y - b.y; const d2 = dx * dx + dy * dy || 0.01;
      if (d2 > 6000) continue;
      const f = (420 / d2) * al, d = Math.sqrt(d2); dx = (dx / d) * f; dy = (dy / d) * f; a.vx += dx; a.vy += dy; b.vx -= dx; b.vy -= dy;
    }
    links.forEach((l) => {
      const len = l.k === 'own' ? 45 : 140, k = l.k === 'own' ? 0.11 : 0.0012;
      const dx = l.b.x - l.a.x, dy = l.b.y - l.a.y, d = Math.hypot(dx, dy) || 0.01, f = (d - len) * k * al, fx = (dx / d) * f, fy = (dy / d) * f;
      if (!l.a.hub) { l.a.vx += fx; l.a.vy += fy; }
      if (!l.b.hub) { l.b.vx -= fx; l.b.vy -= fy; }
    });
    props.forEach((n) => { n.vx *= 0.82; n.vy *= 0.82; n.x = Math.min(W - 10, Math.max(10, n.x + n.vx)); n.y = Math.min(H - 10, Math.max(10, n.y + n.vy)); });
    it++;
  };
  const bucle = () => { for (let k = 0; k < 3 && it < 300; k++) paso(); dibujar(); if (it < 300) gAnim = requestAnimationFrame(bucle); };
  bucle();
  observar(cv, H, () => W, (nW) => { const k = nW / W; W = nW; arr.forEach((n) => { n.x *= k; }); }, dibujar);
  const cerca = (e) => { const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = null, bd = 144; arr.forEach((n) => { const d = (n.x - x) ** 2 + (n.y - y) ** 2; if (d < bd) { bd = d; best = n; } }); return best; };
  cv.addEventListener('mousemove', (e) => { const n = cerca(e); if (n !== hov) { hov = n; cv.style.cursor = n ? 'pointer' : 'default'; dibujar(); } });
  cv.addEventListener('click', (e) => {
    const n = cerca(e); sel = n && n !== sel ? n : null; dibujar();
    ponerDetalle(!sel ? null
      : sel.hub ? `<div class="meta">${tagParty(sel.partido)}</div><p style="margin:8px 0 0">${esc(sel.partido)}: ${links.filter((l) => l.k === 'own' && l.b === sel).length} propuestas en este grafo. <button type="button" class="tag plain" data-act="goparty" data-v="${esc(sel.partido)}">Ver todas sus propuestas</button></p>`
        : `<div class="meta">${tagParty(sel.partido)}</div><p style="margin:8px 0">${esc(sel.texto)}</p><a class="btn" href="${url(sel.id)}">Abrir propuesta ${chev}</a> <button type="button" class="btn" data-act="pdf" data-v="${esc(sel.id)}">${icoDoc} Ver en el programa</button>
         <div class="rows" style="margin-top:12px">${links.filter((l) => l.k !== 'own' && (l.a === sel || l.b === sel)).map((l) => { const o = l.a === sel ? l.b : l.a; return `<a class="row" href="${url(o.id)}"><span class="meta">${tagRel(l.rel)}${tagParty(o.partido)}</span><span class="x">${esc(o.texto)}</span></a>`; }).join('')}</div>`);
  });
}

/* =====================================================================
   2. COMPARAR: dos partidos, tema a tema
   ===================================================================== */
function resumenPar(a, b, t) {
  const ca = conceptos(t)[a], cb = conceptos(t)[b];
  const comunes = [...ca].filter(([k]) => cb.has(k)).map(([k, c]) => ({ nombre: c.nombre, na: c.n, nb: cb.get(k).n })).sort((x, y) => Math.min(y.na, y.nb) - Math.min(x.na, x.nb));
  const soloA = [...ca].filter(([k]) => !cb.has(k)).map(([, c]) => ({ nombre: c.nombre, n: c.n })).sort((x, y) => y.n - x.n);
  const soloB = [...cb].filter(([k]) => !ca.has(k)).map(([, c]) => ({ nombre: c.nombre, n: c.n })).sort((x, y) => y.n - x.n);
  const rels = debatesEn(t).filter((x) => { const s = state.byId[x.source]?.partido, g = state.byId[x.target]?.partido; return (s === a && g === b) || (s === b && g === a); });
  return { comunes, soloA, soloB, co: rels.filter(esCo), op: rels.filter((x) => !esCo(x)), na: propsDe(t).filter((p) => p.partido === a).length, nb: propsDe(t).filter((p) => p.partido === b).length };
}
function tarjetaRel(x) {
  const s = state.byId[x.source], g = state.byId[x.target], motivo = x.motivo_revision || x.motivo;
  return `<div class="rel"><div class="top">${tagRel(x)}${auto(x)}</div><div class="pair"><a href="${url(s.id)}"><small>${tagParty(s.partido)}</small>${esc(s.texto)}</a><a href="${url(g.id)}"><small>${tagParty(g.partido)}</small>${esc(g.texto)}</a></div>${motivo ? `<p class="why"><b>Por qué:</b> ${esc(motivo)}</p>` : ''}</div>`;
}
function comparar() {
  const { a, b } = state, temas = nombresTemas();
  const filas = temas.map((t) => ({ t, ...resumenPar(a, b, t) })).sort((x, y) => (y.co.length + y.op.length) - (x.co.length + x.op.length) || (y.na + y.nb) - (x.na + x.nb));
  const totCo = filas.reduce((s, f) => s + f.co.length, 0), totOp = filas.reduce((s, f) => s + f.op.length, 0);
  const cuerpo = (f) => {
    const lista = (arr, vacio) => (arr.length ? chips(arr.slice(0, 10).map((c) => `${c.nombre} (${c.n ?? c.na + '/' + c.nb})`)) : `<p class="empty" style="padding:0">${vacio}</p>`);
    const mas = (arr, k) => (arr.length > PAGE && !state.abiertos.has(f.t + k) ? `<p class="more"><button type="button" class="btn" data-act="masrel" data-v="${esc(f.t + k)}">Ver las ${arr.length}</button></p>` : '');
    const verRels = (arr, k) => (state.abiertos.has(f.t + k) ? arr : arr.slice(0, PAGE));
    return `<div class="foldbody cmpbody">
      <div><h3>En común</h3><p class="lead" style="margin-bottom:8px">Conceptos que tratan los dos (propuestas de ${esc(a)}/${esc(b)}):</p>${lista(f.comunes, 'No comparten conceptos en este tema.')}
        <div class="rels" style="margin-top:14px">${verRels(f.co, 'co').map(tarjetaRel).join('') || '<p class="empty" style="padding:0">No hay coincidencias detectadas entre sus propuestas.</p>'}</div>${mas(f.co, 'co')}</div>
      <div><h3>Dicen lo contrario</h3><div class="rels">${verRels(f.op, 'op').map(tarjetaRel).join('') || '<p class="empty" style="padding:0">No se han detectado oposiciones (el análisis automático detecta pocas).</p>'}</div>${mas(f.op, 'op')}
        <h3 style="margin-top:18px">Solo ${esc(a)}</h3>${lista(f.soloA, 'Nada exclusivo.')}<h3 style="margin-top:14px">Solo ${esc(b)}</h3>${lista(f.soloB, 'Nada exclusivo.')}</div>
      <div class="cmpacts"><button type="button" class="btn" data-act="verpuntos" data-p="${esc(a)}" data-v="${esc(f.t)}">Ver propuestas de ${esc(a)} en ${esc(f.t)}</button><button type="button" class="btn" data-act="verpuntos" data-p="${esc(b)}" data-v="${esc(f.t)}">Ver propuestas de ${esc(b)} en ${esc(f.t)}</button></div></div>`;
  };
  return page(`
    ${crumb('<span>Comparar</span>')}
    ${head('Comparar dos partidos', 'Elige dos partidos y abre cada tema para ver en qué coinciden y en qué se oponen.')}
    <div class="card toolbar"><label>Partido A${select('a', a, nombresPartidos())}</label><label>Partido B${select('b', b, nombresPartidos())}</label>
      <span class="muted" style="font-size:13px;align-self:center">${totCo} posibles coincidencias y ${totOp} posibles oposiciones en total</span></div>
    ${a === b ? '<div class="callout">' + info + '<span>Elige dos partidos distintos.</span></div>' : ''}
    <div class="callout">${info}<span>Las oposiciones son pocas porque el análisis automático prioriza pares con vocabulario parecido. Que no aparezca una oposición no significa que no exista.</span></div>
    <section class="card" style="padding-top:8px;padding-bottom:8px">${filas.map((f) => {
      const ab = state.abiertos.has('c:' + f.t);
      return `<div class="fold"><button type="button" class="foldhead" aria-expanded="${ab}" data-act="toggle" data-v="c:${esc(f.t)}">${chev}${esc(f.t)}<span class="resumen"><span class="tag plain">${f.comunes.length} conceptos comunes</span><span class="tag co">${f.co.length} coinciden</span><span class="tag op">${f.op.length} se oponen</span></span></button>${ab ? cuerpo(f) : ''}</div>`;
    }).join('')}</section>`);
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
  const lineas = pares.slice(0, 5).map(([x, y, s]) => { const [x1, y1] = xy(P.indexOf(x)), [x2, y2] = xy(P.indexOf(y)); return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="var(--blue)" stroke-opacity="${(0.15 + 0.6 * s).toFixed(2)}" stroke-width="${(1 + 4 * s).toFixed(1)}"/><text x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 4}" text-anchor="middle" class="svgt muted">${pct(s)}%</text>`; }).join('');
  const puntos = P.map((p, i) => { const [x, y] = xy(i); return `<g><circle cx="${x}" cy="${y}" r="${8 + 10 * Math.sqrt(S.n[p] / Math.max(...Object.values(S.n)))}" fill="${color(p)}" stroke="var(--card)" stroke-width="3"/><text x="${x}" y="${y + 34}" text-anchor="middle" class="svgt">${esc(p)}</text></g>`; }).join('');
  const matriz = `<div class="tablewrap"><table class="simtab"><thead><tr><th></th>${P.map((p) => `<th class="num">${esc(p)}</th>`).join('')}</tr></thead><tbody>${P.map((x) => `<tr><td>${tagParty(x)}</td>${P.map((y) => x === y ? '<td class="num muted">—</td>' : `<td class="num"><button type="button" class="cell${(x === a && y === b) || (x === b && y === a) ? ' on' : ''}" style="background:rgba(47,107,255,${(0.05 + 0.5 * S.sim[x][y]).toFixed(2)})" data-act="par" data-p="${esc(x)}" data-v="${esc(y)}">${pct(S.sim[x][y])}%</button></td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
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
          <p class="lab">Conceptos comunes</p>${w.conceptos.length ? chips(w.conceptos, true) : '<p class="empty" style="padding:0">Ninguno.</p>'}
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
    ${head(`${dot(p)} ${esc(p)}`, 'Todas las propuestas del partido, una a una. Cada una abre el programa original en el lateral con el párrafo subrayado.')}
    <div class="tabs" role="tablist" aria-label="Partidos">${nombresPartidos().map((x) => `<button type="button" class="tab" role="tab" aria-selected="${x === p}" data-act="ptab" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>
    <div class="card toolbar"><label>Tema${select('ptema', state.ptema, nombresTemas(), 'Todos')}</label><label style="flex:1;min-width:200px">Filtrar<input id="pq" type="search" autocomplete="off" placeholder="Palabra o concepto" value="${esc(state.pq)}" style="height:36px;font-size:14px;padding:0 12px"></label><span class="muted" style="font-size:13px;align-self:center">${lista.length} propuestas</span></div>
    <section class="card" id="plist">${lista.length ? `<div class="rows">${lista.slice(0, n).map((x) => fila(x, `<span>${esc(x.tema)}</span>`, false)).join('')}</div>${lista.length > n ? `<p class="more"><button type="button" class="btn" data-act="pmas">Mostrar ${Math.min(PASO, lista.length - n)} más</button></p>` : ''}` : '<p class="empty">No hay propuestas con estos filtros.</p>'}</section>`);
}

/* ---------- Buscar ---------- */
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
    ${crumb('<span>Buscar</span>')}
    ${head('Buscar propuestas', 'Encuentra qué propone cada partido sobre un concepto concreto.')}
    <div class="card toolbar" style="align-items:stretch;flex-direction:column;gap:14px">
      <div><label for="q" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Texto a buscar</label><input id="q" type="search" autocomplete="off" placeholder="Ej.: alquiler, IRPF, atención primaria" value="${esc(state.q)}"></div>
      <div class="toolbar"><label>Partido${select('sparty', state.sparty, nombresPartidos(), 'Todos')}</label><label>Tema${select('stema', state.stema, nombresTemas(), 'Todos')}</label></div>
    </div>
    <section class="card" id="results">${listaResultados()}</section>`);
}

/* ---------- Propuesta ---------- */
function resaltar(texto, cita) {
  const i = cita ? texto.indexOf(cita) : -1;
  if (i < 0) return esc(texto);
  return esc(texto.slice(0, i)) + '<mark>' + esc(cita) + '</mark>' + esc(texto.slice(i + cita.length));
}
const detalles = {};
async function detalle(id) {
  if (detalles[id]) return detalles[id];
  const r = await fetch('data/propuestas/' + encodeURIComponent(id) + '.json');
  if (!r.ok) throw new Error(r.status);
  return (detalles[id] = await r.json());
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
    <section class="card"><dl class="props"><dt>Partido</dt><dd>${tagParty(d.partido)}</dd><dt>Tema</dt><dd>${esc(d.tema)}</dd>${d.entidades.length ? `<dt>Conceptos</dt><dd>${chips(d.entidades, true)}</dd>` : ''}${fuente ? `<dt>Fuente</dt><dd>${esc(fuente)}</dd>` : ''}${campos.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('')}</dl></section>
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
    case 'ent': state.q = v; state.sparty = ''; state.stema = ''; location.hash = '#/buscar'; if (route().r === 'buscar') render(); return;
    case 'ptab': state.ptab = v; state.pmas = PASO; break;
    case 'pmas': state.pmas += PASO; break;
    case 'toggle': state.abiertos.has(v) ? state.abiertos.delete(v) : state.abiertos.add(v); break;
    case 'masrel': state.abiertos.add(v); break;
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
  if (k === 'simTema') { state.simA = null; }
  render();
});
document.addEventListener('input', (e) => {
  if (e.target.id === 'q') { state.q = e.target.value; $('#results').innerHTML = listaResultados(); }
  if (e.target.id === 'pq') { state.pq = e.target.value; state.pmas = PASO; const pos = e.target.selectionStart; render(); const i = $('#pq'); if (i) { i.focus(); i.setSelectionRange(pos, pos); } }
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') { if (!$('#pdfpanel').hidden) cerrarPdf(); else cerrarDetalle(); } });
$('#detclose').addEventListener('click', cerrarDetalle);
$('#pdfclose').addEventListener('click', cerrarPdf);
$('#pdfprev').addEventListener('click', () => visor.doc && irPagina(visor.pag - 1));
$('#pdfnext').addEventListener('click', () => visor.doc && irPagina(visor.pag + 1));
init();
