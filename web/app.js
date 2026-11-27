/* UI GraphRAG electoral: SPA estática sin dependencias. Datos en data/ (scripts/exportar_sitio_estatico.py). */
const COLORS = { PP: '#2563EB', PSOE: '#DB2777', VOX: '#0D9488', Sumar: '#7C3AED', Podemos: '#A16207', 'Frente Amplio': '#475569' };
const FALLBACK = ['#0369A1', '#B45309', '#4D7C0F', '#9D174D'];

const state = { data: null, byId: {}, tema: null, party: null, prop: null, a: null, b: null, ptab: null, q: '', sparty: null, stema: null };
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const short = (s, n) => (s.length > n ? s.slice(0, n - 1).trimEnd() + '…' : s);
const color = (p) => COLORS[p] || FALLBACK[[...p].reduce((a, c) => a + c.charCodeAt(0), 0) % FALLBACK.length];
const dot = (p) => `<span class="dot" style="background:${color(p)}"></span>`;
const icoHome = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 11l8-7 8 7v9H4z"/></svg>';
const crumb = (...parts) => `<div class="crumb">${icoHome}${parts.map((p, i) => `<span aria-hidden="true">›</span>${i === parts.length - 1 ? `<b>${p}</b>` : p}`).join('')}</div>`;

/* ---------- datos derivados ---------- */
const propsDe = (tema) => state.data.propuestas.filter((p) => p.tema === tema);
const partidosEn = (props) => state.data.partidos.map((p) => p.nombre).filter((n) => props.some((p) => p.partido === n));
const debatesEn = (tema) => state.data.debates.filter((d) => state.byId[d.source]?.tema === tema);
const pill = (label, on, act, v) => `<button type="button" class="pill" aria-pressed="${on}" data-act="${act}" data-v="${esc(v ?? label)}">${esc(label)}</button>`;

async function init() {
  try {
    const r = await fetch('data/graph.json');
    if (!r.ok) throw new Error(r.status);
    state.data = await r.json();
  } catch (e) {
    $('#view').innerHTML = `<div class="err">No se pudo cargar el grafo. Genera los datos con scripts/exportar_sitio_estatico.py y sirve web/ con un servidor estático.</div>`;
    return;
  }
  const d = state.data;
  d.propuestas.forEach((p) => { state.byId[p.id] = p; });
  const names = d.partidos.map((p) => p.nombre);
  state.tema = [...d.temas].sort((a, b) => b.total_propuestas - a.total_propuestas)[0]?.nombre;
  state.a = names.includes('PP') ? 'PP' : names[0];
  state.b = names.includes('PSOE') ? 'PSOE' : names[1];
  state.ptab = state.a;
  $('#side-card').innerHTML = `<div class="ring">${names.length}</div><strong>Programas indexados</strong><span>${esc(names.join(', '))}</span>`;
  render();
}

/* ---------- router ---------- */
function route() { const [r, id] = location.hash.replace(/^#\//, '').split('/'); return { r: r || 'explorar', id: id ? decodeURIComponent(id) : null }; }
function render() {
  if (!state.data) return;
  const { r, id } = route();
  document.querySelectorAll('#nav .nav').forEach((a) => a.classList.toggle('on', a.dataset.route === (r === 'propuesta' ? 'partidos' : r)));
  const view = { explorar, comparar, partidos, buscar }[r];
  if (r === 'propuesta') return propuesta(id);
  $('#view').innerHTML = (view || explorar)();
}
window.addEventListener('hashchange', () => { state.party = null; state.prop = null; render(); window.scrollTo(0, 0); });

/* ---------- Explorar ---------- */
function explorar() {
  const d = state.data, t = state.tema;
  const props = propsDe(t), parties = partidosEn(props), deb = debatesEn(t);
  const nCo = deb.filter((x) => x.tipo === 'COINCIDE_CON').length, nOp = deb.length - nCo;
  const counts = Object.fromEntries(parties.map((p) => [p, props.filter((x) => x.partido === p).length]));
  const maxC = Math.max(1, ...Object.values(counts));
  const inDeb = new Set(deb.flatMap((x) => [x.source, x.target]));

  /* nodos de propuesta: hasta 3 por partido, priorizando las que participan en debates */
  const cx = 380, cy = 300, rp = 140;
  const rad = (a) => (a * Math.PI) / 180;
  const pPos = {};
  parties.forEach((p, i) => { const a = -90 + (i * 360) / parties.length; pPos[p] = { a, x: cx + rp * Math.cos(rad(a)), y: cy + rp * Math.sin(rad(a)) }; });
  const shown = [];
  parties.forEach((p) => {
    const mine = props.filter((x) => x.partido === p).sort((a, b) => inDeb.has(b.id) - inDeb.has(a.id)).slice(0, 3);
    mine.forEach((q, k) => {
      const spread = parties.length > 4 ? 20 : 26, a = pPos[p].a + (k - (mine.length - 1) / 2) * spread, r = 235 + (k % 2) * 36;
      shown.push({ ...q, x: cx + r * Math.cos(rad(a)), y: cy + r * Math.sin(rad(a)) });
    });
  });
  const sel = state.prop ? state.byId[state.prop] : null;
  const related = (q) => sel && (q.id === sel.id || q.entidades.some((e) => sel.entidades.includes(e)));
  const op = (q) => { let o = 1; if (state.party && state.party !== q.partido) o = 0.3; if (sel && !related(q)) o = Math.min(o, 0.25); return o; };

  const line = (x1, y1, x2, y2, css, o) => {
    const len = Math.hypot(x2 - x1, y2 - y1), ang = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
    return `<div class="edge" style="left:${x1}px;top:${y1}px;width:${len}px;transform:rotate(${ang}deg);opacity:${o};${css}"></div>`;
  };
  const edges = parties.map((p) => line(cx, cy, pPos[p].x, pPos[p].y, 'border-top:1.5px solid #F2CDB8', state.party && state.party !== p ? 0.3 : 1)).join('')
    + shown.map((q) => line(pPos[q.partido].x, pPos[q.partido].y, q.x, q.y, 'border-top:1.5px solid #F2CDB8', op(q))).join('')
    + deb.map((x) => {
      const a = shown.find((q) => q.id === x.source), b = shown.find((q) => q.id === x.target);
      if (!a || !b) return '';
      return line(a.x, a.y, b.x, b.y, x.tipo === 'COINCIDE_CON' ? 'border-top:2px solid #15803D' : 'border-top:2px dashed #BE123C', Math.min(op(a), op(b)));
    }).join('');

  const node = (o) => {
    const big = o.big, ps = big ? 48 : 36, ds = big ? 16 : 11;
    return `<button type="button" class="node ${o.on ? 'sel' : ''}" style="left:${o.x}px;top:${o.y}px;opacity:${o.op}" data-act="${o.act}" data-v="${esc(o.v)}" aria-pressed="${o.on}" aria-label="${esc(o.aria)}">
      <span class="halo" style="width:${ps}px;height:${ps}px;background:rgba(255,122,61,${o.on ? 0.38 : big ? 0.2 : 0.14});box-shadow:0 0 0 ${big ? 8 : 6}px rgba(255,122,61,${o.on ? 0.16 : 0.07})"><span class="pt" style="width:${ds}px;height:${ds}px;background:${o.color}"></span></span>
      <span class="lb" style="top:${big ? 48 : 40}px;font-size:${big ? 13 : 11}px;font-weight:${big ? 700 : 500}">${esc(o.label)}</span></button>`;
  };
  const nodes = parties.map((p) => node({ ...pPos[p], act: 'party', v: p, on: state.party === p, op: state.party && state.party !== p ? 0.3 : 1, color: color(p), big: true, label: p, aria: 'Partido ' + p })).join('')
    + shown.map((q) => node({ x: q.x, y: q.y, act: 'prop', v: q.id, on: state.prop === q.id, op: op(q), color: color(q.partido), big: false, label: short(q.texto, 24), aria: `Propuesta de ${q.partido}: ${q.texto}` })).join('');

  let tip = '';
  if (sel) tip = `<div class="tip"><b>${dot(sel.partido)} ${esc(sel.partido)}</b><span>${esc(sel.texto)}</span><a href="#/propuesta/${encodeURIComponent(sel.id)}">Abrir propuesta →</a></div>`;
  else if (state.party) tip = `<div class="tip"><b>${dot(state.party)} ${esc(state.party)}</b><span>${counts[state.party]} propuestas en ${esc(t)}</span></div>`;

  /* conceptos más repetidos en el tema */
  const ent = {};
  props.forEach((p) => p.entidades.forEach((e) => { ent[e] = (ent[e] || 0) + 1; }));
  const top = Object.entries(ent).sort((a, b) => b[1] - a[1]).slice(0, 5), maxE = Math.max(1, ...top.map((x) => x[1]));
  const pct = deb.length ? (nCo / deb.length) * 100 : 0;

  const listProps = state.party ? props.filter((x) => x.partido === state.party).slice(0, 6) : [];
  const mini = (arr) => arr.map((n) => `<i style="height:${Math.max(6, (n / Math.max(1, ...arr)) * 44)}px"></i>`).join('');

  return `
  <div class="topbar">${crumb('Explorar')}<div class="row"><a class="btn" href="#/comparar">Comparar</a><a class="btn pri" href="#/buscar">Buscar</a></div></div>
  <nav class="row" aria-label="Temas">${d.temas.map((x) => pill(x.nombre, x.nombre === t, 'tema')).join('')}</nav>
  <div class="kpis">
    <div class="card kpi"><span class="t">Propuestas en ${esc(t)}</span><div class="v"><span class="n">${props.length}</span><div class="mini">${mini(Object.values(counts))}</div></div><span class="s">${parties.length} partidos</span></div>
    <div class="card kpi"><span class="t">Coincidencias</span><div class="v"><span class="n">${nCo}</span><div class="mini">${mini([nCo, nOp])}</div></div><span class="s">Propuestas que coinciden entre partidos</span></div>
    <div class="card kpi"><span class="t">Choques</span><div class="v"><span class="n">${nOp}</span><div class="mini">${mini([nOp, nCo])}</div></div><span class="s">Propuestas enfrentadas entre partidos</span></div>
  </div>
  <section class="card" aria-label="Grafo" style="overflow:hidden">
    <div class="card-head"><h2>Grafo de ${esc(t)}</h2><a class="btn" href="#/comparar">Ver comparación</a></div>
    <div class="graph-body">
      <div class="stage-wrap"><div class="stage">
        <div class="ringline" style="width:280px;height:280px"></div><div class="ringline" style="width:500px;height:500px;border-color:#F0E4DA"></div>
        ${edges}<div class="center">${esc(t)}</div>${nodes}${tip}
      </div></div>
      <div class="panel">
        <span class="lab">Propuestas por partido</span><span class="big">${props.length}</span>
        <div>${parties.map((p) => `<button type="button" class="bar-row" aria-pressed="${state.party === p}" data-act="party" data-v="${esc(p)}"><span class="h"><span>${dot(p)}${esc(p)}</span><span>${counts[p]}</span></span><span class="track"><i style="width:${(counts[p] / maxC) * 100}%"></i></span></button>`).join('')}</div>
        <div class="plist">${listProps.map((q) => `<a href="#/propuesta/${encodeURIComponent(q.id)}"><span class="m">${dot(q.partido)}${esc(q.partido)}</span><span class="x">${esc(q.texto)}</span></a>`).join('')}</div>
      </div>
    </div>
    <div class="legend"><span><i style="border-top:2px solid #15803D"></i>Posible coincidencia</span><span><i style="border-top:2px dashed #BE123C"></i>Posible oposición</span><span>Relaciones generadas automáticamente, pendientes de revisión. Se muestran hasta 3 propuestas por partido.</span></div>
  </section>
  <section class="card" aria-label="Conceptos">
    <div class="card-head"><h2>Conceptos más repetidos en ${esc(t)}</h2><a class="btn" href="#/comparar">Comparar partidos</a></div>
    <div class="charts">
      <div class="cols">${top.length ? top.map(([n, c]) => `<div class="col"><b>${c}</b><div class="colbar"><i style="height:${(c / maxE) * 100}%"></i></div><span>${esc(n)}</span></div>`).join('') : '<p class="muted">Sin conceptos extraídos.</p>'}</div>
      <div class="donutbox"><div class="donut" style="background:conic-gradient(#FF7A3D 0 ${pct}%,#FFD9C4 ${pct}% 100%)"><div><b>${nCo}/${deb.length}</b><span>coinciden</span></div></div>
      <div class="leg"><span><i class="dot" style="background:#FF7A3D"></i>Coincidencias</span><span><i class="dot" style="background:#FFD9C4"></i>Choques</span></div></div>
    </div>
  </section>`;
}

/* ---------- Comparar ---------- */
function comparar() {
  const t = state.tema, a = state.a, b = state.b;
  const names = state.data.partidos.map((p) => p.nombre);
  const pa = propsDe(t).filter((p) => p.partido === a), pb = propsDe(t).filter((p) => p.partido === b);
  const shared = [...new Set(pa.flatMap((p) => p.entidades))].filter((e) => pb.some((p) => p.entidades.includes(e)));
  const rels = debatesEn(t).filter((x) => { const s = state.byId[x.source]?.partido, g = state.byId[x.target]?.partido; return (s === a && g === b) || (s === b && g === a); });
  const col = (p, props) => `<section class="card pcard" aria-label="${esc(p)}"><h2>${dot(p)}${esc(p)} <span class="muted" style="font-weight:400">· ${props.length} propuestas</span></h2>${props.length ? props.map((q) => `<a class="pitem" href="#/propuesta/${encodeURIComponent(q.id)}"><span class="x">${esc(q.texto)}</span><span class="tags">${q.entidades.map((e) => `<span class="chip">${esc(e)}</span>`).join('')}</span></a>`).join('') : '<p class="muted" style="padding:14px 0">Sin propuestas en este tema.</p>'}</section>`;
  const relHtml = rels.length ? rels.map((x) => {
    const s = state.byId[x.source], g = state.byId[x.target], co = x.tipo === 'COINCIDE_CON';
    return `<div class="rel"><span class="badge ${co ? 'co' : 'op'}">${x.revision_asistente === 'coincidencia_parcial' ? 'Coincidencia parcial' : co ? 'Posible coincidencia' : 'Posible oposición'}</span>${x.estado === 'pendiente_revision' ? '<small> · Pendiente de revisión humana</small>' : ''}<div class="pair"><div><small>${dot(s.partido)}${esc(s.partido)}</small>${esc(s.texto)}</div><div><small>${dot(g.partido)}${esc(g.partido)}</small>${esc(g.texto)}</div></div>${x.motivo_revision ? `<p class="why">${esc(x.motivo_revision)}</p>` : x.motivo ? `<p class="why">${esc(x.motivo)}</p>` : ''}</div>`;
  }).join('') : '<div class="rel"><p class="muted">El análisis del grafo no ha detectado choques ni coincidencias entre estos dos partidos en este tema.</p></div>';
  return `
  <div class="topbar">${crumb('Comparar')}<div class="row"><a class="btn" href="#/explorar">Ver grafo</a><a class="btn pri" href="#/buscar">Buscar</a></div></div>
  <section class="card sel-card">
    <div class="g"><span>Partido A</span><div class="row">${names.map((n) => pill(n, n === a, 'pa')).join('')}</div></div>
    <div class="g"><span>Partido B</span><div class="row">${names.map((n) => pill(n, n === b, 'pb')).join('')}</div></div>
    <div class="g"><span>Tema</span><div class="row">${state.data.temas.map((x) => pill(x.nombre, x.nombre === t, 'tema')).join('')}</div></div>
  </section>
  ${shared.length ? `<div class="row" style="align-items:center"><span style="font-size:13px;font-weight:600">Conceptos en común:</span>${shared.map((e) => `<span class="chip">${esc(e)}</span>`).join('')}</div>` : ''}
  <div class="two">${col(a, pa)}${col(b, pb)}</div>
  <section class="card" aria-label="Choques y coincidencias"><div class="card-head"><h2>Choques y coincidencias entre ${esc(a)} y ${esc(b)}</h2></div>${relHtml}</section>`;
}

/* ---------- Partidos ---------- */
function partidos() {
  const p = state.ptab, props = state.data.propuestas.filter((x) => x.partido === p);
  const byTema = {};
  props.forEach((x) => (byTema[x.tema] = byTema[x.tema] || []).push(x));
  return `
  <div class="topbar">${crumb('Partidos')}<a class="btn pri" href="#/comparar">Comparar con otro partido</a></div>
  <nav class="row" aria-label="Partidos">${state.data.partidos.map((x) => pill(x.nombre, x.nombre === p, 'ptab')).join('')}</nav>
  <section class="card hero"><span class="big dot" style="background:${color(p)}"></span><div style="flex:1 1 260px"><h1>${esc(p)}</h1><p class="muted" style="font-size:14px;margin-top:4px">${props.length} propuestas extraídas en ${Object.keys(byTema).length} temas</p></div></section>
  <section class="grid3" aria-label="Propuestas por tema">${Object.entries(byTema).map(([t, list]) => `<div class="card"><h2>${esc(t)} <span class="muted" style="font-weight:400;font-size:13px">· ${list.length}</span></h2>${list.map((q) => `<a class="pitem" href="#/propuesta/${encodeURIComponent(q.id)}"><span class="x">${esc(q.texto)}</span><span class="tags">${q.entidades.map((e) => `<span class="chip">${esc(e)}</span>`).join('')}</span></a>`).join('')}</div>`).join('')}</section>`;
}

/* ---------- Buscar ---------- */
const norm = (s) => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const MAX_RES = 50;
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
  if (!state.q.trim()) return '<p class="muted">Escribe una o varias palabras: se buscan en el texto de las propuestas y en sus conceptos.</p>';
  if (!total) return '<p class="muted">Sin resultados. Prueba con otras palabras o quita filtros.</p>';
  return `<p class="muted" style="font-size:13px;margin-bottom:4px">${total} resultados${total > MAX_RES ? ` (se muestran ${MAX_RES})` : ''}</p>`
    + items.map((q) => `<a class="pitem" href="#/propuesta/${encodeURIComponent(q.id)}"><span class="m" style="display:flex;gap:8px;align-items:center;font-size:12px;color:var(--muted)">${dot(q.partido)}${esc(q.partido)} · ${esc(q.tema)}</span><span class="x">${esc(q.texto)}</span><span class="tags">${q.entidades.map((e) => `<span class="chip">${esc(e)}</span>`).join('')}</span></a>`).join('');
}
function buscar() {
  return `
  <div class="topbar">${crumb('Buscar')}<a class="btn" href="#/explorar">Ver en el grafo</a></div>
  <section class="card sel-card">
    <div class="g"><span>Buscar</span><div class="askform" style="margin:0"><label for="q" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">Texto a buscar</label><input id="q" type="search" autocomplete="off" placeholder="Ej.: alquiler, IRPF, atención primaria" value="${esc(state.q)}"></div></div>
    <div class="g"><span>Partido</span><div class="row">${state.data.partidos.map((x) => pill(x.nombre, x.nombre === state.sparty, 'sparty')).join('')}</div></div>
    <div class="g"><span>Tema</span><div class="row">${state.data.temas.map((x) => pill(x.nombre, x.nombre === state.stema, 'stema')).join('')}</div></div>
  </section>
  <section class="card" aria-label="Resultados" style="padding:20px" id="results">${listaResultados()}</section>`;
}

/* ---------- Propuesta ---------- */
async function propuesta(id) {
  $('#view').innerHTML = '<p class="muted">Cargando propuesta…</p>';
  let d;
  try {
    const r = await fetch('data/propuestas/' + encodeURIComponent(id) + '.json');
    if (!r.ok) throw new Error(r.status);
    d = await r.json();
  } catch (e) { $('#view').innerHTML = '<div class="err">Propuesta no encontrada.</div>'; return; }
  if (route().r !== 'propuesta') return;
  let evidencias = [];
  try { evidencias = JSON.parse(d.evidencias_json || '[]'); } catch (_) { evidencias = []; }
  const rel = d.relaciones.map((x) => `<a class="pitem" href="#/propuesta/${encodeURIComponent(x.id)}"><span class="badge ${x.tipo === 'COINCIDE_CON' ? 'co' : 'op'}">${x.revision_asistente === 'coincidencia_parcial' ? 'Coincidencia parcial' : x.tipo === 'COINCIDE_CON' ? 'Posible coincidencia' : 'Posible oposición'}</span>${x.estado === 'pendiente_revision' ? '<span class="muted">Pendiente de revisión humana</span>' : ''}<span class="m" style="display:flex;gap:8px;align-items:center;font-size:12px;color:var(--muted)">${dot(x.partido)}${esc(x.partido)}</span><span class="x">${esc(x.texto)}</span>${x.motivo_revision || x.motivo ? `<span class="muted" style="font-size:13px">${esc(x.motivo_revision || x.motivo)}</span>` : ''}</a>`).join('');
  const af = d.afines.map((x) => `<a class="pitem" href="#/propuesta/${encodeURIComponent(x.id)}"><span class="m" style="display:flex;gap:8px;align-items:center;font-size:12px;color:var(--muted)">${dot(x.partido)}${esc(x.partido)}</span><span class="x">${esc(x.texto)}</span></a>`).join('');
  $('#view').innerHTML = `
  <div class="topbar">${crumb('<a href="#/partidos">Partidos</a>', 'Propuesta')}<a class="btn pri" href="#/comparar">Comparar en detalle</a></div>
  <section class="card hero" style="flex-direction:column;align-items:flex-start">
    <div class="row" style="align-items:center;font-size:13px;color:var(--muted)"><span style="display:inline-flex;gap:6px;align-items:center;color:var(--ink);font-weight:600">${dot(d.partido)}${esc(d.partido)}</span>·<span>Tema: ${esc(d.tema)}</span></div>
    <h1 style="font-size:26px;line-height:1.3;max-width:800px">${esc(d.texto)}</h1>
    <p class="muted">Explicación de la propuesta. Consulta el texto original para ver sus palabras exactas.</p>
    <div class="row">${d.entidades.map((e) => `<span class="chip">${esc(e)}</span>`).join('')}</div>
  </section>
  <div class="split">
    <section class="card" style="flex:2 1 420px" aria-label="Texto fuente"><h2 style="font-size:16px;font-weight:600">Texto original${d.titulo || d.seccion ? ' · ' + esc([d.titulo, d.seccion].filter(Boolean).join(' › ')) : ''}</h2>
      ${d.cita ? `<p><strong>Fragmento que apoya la explicación:</strong> «${esc(d.cita)}»</p>` : ''}
      ${evidencias.filter((e) => e.fragmento !== 'principal').map((e) => `<p><strong>Cita del fragmento ${e.fragmento === 'anterior' ? 'anterior' : 'siguiente'}:</strong> «${esc(e.cita)}»</p>`).join('')}
      <div class="srcbox">${d.anterior ? `<p>${esc(d.anterior)}</p>` : ''}${d.chunk ? `<p class="hl">${esc(d.chunk)}</p>` : '<p>Sin fragmento enlazado.</p>'}${d.siguiente ? `<p>${esc(d.siguiente)}</p>` : ''}</div></section>
    <aside style="flex:1 1 300px;display:flex;flex-direction:column;gap:16px;min-width:0">
      ${rel ? `<section class="card" style="padding:20px"><h2 style="font-size:16px;font-weight:600;margin-bottom:4px">Choques y coincidencias</h2>${rel}</section>` : ''}
      ${af ? `<section class="card" style="padding:20px"><h2 style="font-size:16px;font-weight:600;margin-bottom:4px">Otros partidos sobre los mismos conceptos</h2>${af}</section>` : ''}
    </aside>
  </div>`;
}

/* ---------- eventos ---------- */
document.addEventListener('click', (e) => {
  const el = e.target.closest('[data-act]');
  if (!el) return;
  const v = el.dataset.v, same = (k) => state[k] === v;
  switch (el.dataset.act) {
    case 'tema': state.tema = v; state.party = null; state.prop = null; break;
    case 'party': state.party = same('party') ? null : v; state.prop = null; break;
    case 'prop': state.prop = same('prop') ? null : v; break;
    case 'pa': state.a = v; break;
    case 'pb': state.b = v; break;
    case 'ptab': state.ptab = v; break;
    case 'sparty': state.sparty = same('sparty') ? null : v; break;
    case 'stema': state.stema = same('stema') ? null : v; break;
  }
  render();
});
document.addEventListener('input', (e) => {
  if (e.target.id !== 'q') return;
  state.q = e.target.value;
  $('#results').innerHTML = listaResultados();
});
init();
