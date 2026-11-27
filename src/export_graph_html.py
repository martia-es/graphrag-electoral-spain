#!/usr/bin/env python3
"""
Exportador de visualización 100% Grafo Interactivo para GraphRAG Electoral.
Requisitos:
- 100% Grafo interactivo en Canvas (sin tablas ni tableros).
- Clic fiable en cualquier nodo para abrir su panel de detalle completo.
- Panel lateral derecho para filtrar por Partidos y Topics (Temas).
- Modo de Comparativa entre 2 Partidos (subgrafos cara a cara con sus temas y choques).
"""

import sys
import json
from pathlib import Path
from neo4j import GraphDatabase

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "grafo.html"


def extraer_datos_grafo(uri="bolt://localhost:7687", auth=("", "")):
    driver = GraphDatabase.driver(uri, auth=auth)
    temas = {}
    partidos = {}
    propuestas = []
    debates = []
    entidades = {}

    with driver.session() as session:
        # 1. Partidos
        for r in session.run("MATCH (p:Partido) RETURN p.nombre AS nombre"):
            partidos[r["nombre"]] = {"nombre": r["nombre"], "total_propuestas": 0}

        # 2. Temas
        for r in session.run("MATCH (t:Tema) RETURN t.nombre AS nombre"):
            temas[r["nombre"]] = {"nombre": r["nombre"], "total_propuestas": 0}

        # 3. Propuestas
        query_props = """
        MATCH (partido:Partido)-[:PROPONE]->(pr:Propuesta)-[:SOBRE_TEMA]->(tema:Tema)
        OPTIONAL MATCH (pr)-[:MENCIONA]->(e:Entidad)
        RETURN pr.id AS id,
               pr.texto AS texto,
               partido.nombre AS partido,
               tema.nombre AS tema,
               collect(DISTINCT e.nombre)[..5] AS entidades;
        """
        for r in session.run(query_props):
            p_partido = r["partido"]
            t_tema = r["tema"]

            if p_partido in partidos:
                partidos[p_partido]["total_propuestas"] += 1
            if t_tema in temas:
                temas[t_tema]["total_propuestas"] += 1

            for e_nom in r["entidades"]:
                if e_nom not in entidades:
                    entidades[e_nom] = {"nombre": e_nom, "count": 0}
                entidades[e_nom]["count"] += 1

            propuestas.append({
                "id": r["id"],
                "texto": r["texto"],
                "partido": p_partido,
                "tema": t_tema,
                "entidades": r["entidades"],
            })

        # 4. Debates (OPUESTA_A y COINCIDE_CON)
        query_debates = """
        MATCH (a:Propuesta)-[r:OPUESTA_A|COINCIDE_CON]->(b:Propuesta)
        WHERE coalesce(r.revision_asistente, '') <> 'no_sustentada'
        RETURN a.id AS source,
               b.id AS target,
               type(r) AS tipo,
               r.motivo AS motivo,
               r.estado AS estado,
               r.revision_asistente AS revision_asistente,
               r.motivo_revision AS motivo_revision,
               a.partido AS partido_a,
               b.partido AS partido_b;
        """
        for r in session.run(query_debates):
            debates.append({
                "source": r["source"],
                "target": r["target"],
                "tipo": r["tipo"],
                "motivo": r["motivo"] or "",
                "estado": r["estado"] or "",
                "revision_asistente": r["revision_asistente"] or "",
                "motivo_revision": r["motivo_revision"] or "",
                "partido_a": r["partido_a"],
                "partido_b": r["partido_b"],
            })

    driver.close()
    return list(partidos.values()), list(temas.values()), propuestas, debates, list(entidades.values())


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Grafo de Conocimiento Electoral | GraphRAG</title>
  <style>
    :root {
      --bg: #0a0e17;
      --panel-bg: rgba(15, 23, 42, 0.92);
      --card-bg: rgba(30, 41, 59, 0.85);
      --border: rgba(255, 255, 255, 0.12);
      --text: #f8fafc;
      --text-muted: #94a3b8;
      --accent: #3b82f6;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background-color: var(--bg);
      color: var(--text);
      overflow: hidden;
      height: 100vh;
      width: 100vw;
    }

    /* Barra Superior */
    header {
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 56px;
      background: var(--panel-bg);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 20px;
      z-index: 30;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 16px;
      font-weight: 800;
      color: #fff;
    }
    .search-box {
      position: relative;
    }
    .search-box input {
      background: rgba(30, 41, 59, 0.85);
      border: 1px solid var(--border);
      color: #fff;
      padding: 7px 14px 7px 32px;
      border-radius: 8px;
      font-size: 13px;
      width: 280px;
      outline: none;
      transition: width 0.2s;
    }
    .search-box input:focus {
      border-color: var(--accent);
      width: 340px;
    }
    .search-icon {
      position: absolute;
      left: 10px;
      top: 50%;
      transform: translateY(-50%);
      font-size: 12px;
      color: var(--text-muted);
    }

    /* Canvas del Grafo */
    #canvas-container {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      cursor: grab;
    }
    #canvas-container.grabbing { cursor: grabbing; }
    canvas { display: block; width: 100%; height: 100%; }

    /* Panel Lateral Derecho: Filtros y Comparativa */
    .filter-panel {
      position: absolute;
      top: 70px;
      right: 20px;
      width: 320px;
      max-height: calc(100vh - 90px);
      background: var(--panel-bg);
      backdrop-filter: blur(20px);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 16px;
      overflow-y: auto;
      z-index: 25;
      box-shadow: 0 15px 35px rgba(0,0,0,0.5);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }
    .panel-section-title {
      font-size: 11px;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.6px;
      color: var(--text-muted);
      margin-bottom: 8px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .toggle-all-btn {
      background: transparent;
      border: none;
      color: var(--accent);
      font-size: 10px;
      cursor: pointer;
      font-weight: 600;
    }

    /* Caja de Comparativa Cara a Cara */
    .compare-card {
      background: rgba(30, 41, 59, 0.7);
      border: 1px solid rgba(59, 130, 246, 0.3);
      border-radius: 10px;
      padding: 12px;
    }
    .compare-card.active {
      border-color: #3b82f6;
      box-shadow: 0 0 14px rgba(59, 130, 246, 0.25);
    }
    .compare-toggle-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
    }
    .toggle-switch {
      position: relative;
      display: inline-block;
      width: 38px;
      height: 20px;
    }
    .toggle-switch input { opacity: 0; width: 0; height: 0; }
    .slider {
      position: absolute;
      cursor: pointer;
      top: 0; left: 0; right: 0; bottom: 0;
      background-color: #475569;
      transition: .2s;
      border-radius: 20px;
    }
    .slider:before {
      position: absolute;
      content: "";
      height: 14px; width: 14px;
      left: 3px; bottom: 3px;
      background-color: white;
      transition: .2s;
      border-radius: 50%;
    }
    input:checked + .slider { background-color: #3b82f6; }
    input:checked + .slider:before { transform: translateX(18px); }

    .compare-selectors {
      display: grid;
      grid-template-columns: 1fr 20px 1fr;
      align-items: center;
      gap: 6px;
      margin-top: 8px;
    }
    .compare-select {
      background: #0f172a;
      border: 1px solid var(--border);
      color: #fff;
      padding: 6px 8px;
      border-radius: 6px;
      font-size: 12px;
      font-weight: 600;
      outline: none;
      width: 100%;
    }

    /* Lista de Filtros de Selección */
    .filter-list {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .filter-item {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 5px 8px;
      border-radius: 6px;
      font-size: 12px;
      cursor: pointer;
      user-select: none;
      transition: background 0.15s;
    }
    .filter-item:hover { background: rgba(255, 255, 255, 0.05); }
    .filter-item input[type="checkbox"] {
      margin-right: 8px;
      accent-color: var(--accent);
      cursor: pointer;
    }
    .filter-left-lbl {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .item-badge {
      font-size: 10px;
      padding: 1px 6px;
      border-radius: 10px;
      background: rgba(255, 255, 255, 0.1);
      color: var(--text-muted);
    }
    .party-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

    /* Panel de Detalle Flotante (Izquierda) */
    .detail-drawer {
      position: absolute;
      bottom: 24px;
      left: 24px;
      width: 440px;
      max-height: calc(100vh - 120px);
      background: var(--panel-bg);
      backdrop-filter: blur(24px);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 22px;
      overflow-y: auto;
      z-index: 25;
      box-shadow: 0 25px 50px rgba(0, 0, 0, 0.6);
      display: none;
    }
    .detail-drawer.active { display: block; animation: popIn 0.2s cubic-bezier(0.16, 1, 0.3, 1); }
    @keyframes popIn {
      from { transform: scale(0.95); opacity: 0; }
      to { transform: scale(1); opacity: 1; }
    }
    .drawer-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 14px;
      padding-bottom: 12px;
      border-bottom: 1px solid var(--border);
    }
    .type-badge {
      font-size: 10px;
      font-weight: 800;
      text-transform: uppercase;
      padding: 3px 8px;
      border-radius: 6px;
      letter-spacing: 0.5px;
    }
    .drawer-title-text {
      font-size: 16px;
      font-weight: 700;
      color: #fff;
      margin-top: 6px;
      line-height: 1.4;
    }
    .close-btn {
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-size: 20px;
      cursor: pointer;
    }
    .debate-card {
      padding: 10px 12px;
      border-radius: 8px;
      margin-top: 8px;
      font-size: 12px;
      line-height: 1.4;
    }
    .debate-oppose {
      background: rgba(239, 68, 68, 0.15);
      border: 1px solid rgba(239, 68, 68, 0.35);
      color: #fca5a5;
    }
    .debate-agree {
      background: rgba(34, 197, 94, 0.15);
      border: 1px solid rgba(34, 197, 94, 0.35);
      color: #86efac;
    }
    .entity-chip {
      display: inline-block;
      background: rgba(139, 92, 246, 0.15);
      color: #c4b5fd;
      padding: 3px 7px;
      border-radius: 6px;
      font-size: 11px;
      margin: 2px 3px 0 0;
    }

    /* Leyenda inferior central */
    .legend-bar {
      position: absolute;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%);
      background: var(--panel-bg);
      backdrop-filter: blur(16px);
      border: 1px solid var(--border);
      padding: 8px 18px;
      border-radius: 30px;
      display: flex;
      gap: 16px;
      align-items: center;
      font-size: 12px;
      z-index: 20;
    }
    .legend-item { display: flex; align-items: center; gap: 6px; }

    /* Controles de Zoom Flotantes */
    .zoom-controls {
      position: absolute;
      bottom: 24px;
      right: 360px;
      display: flex;
      gap: 6px;
      z-index: 20;
    }
    .ctrl-btn {
      width: 36px;
      height: 36px;
      background: var(--panel-bg);
      backdrop-filter: blur(12px);
      border: 1px solid var(--border);
      color: #fff;
      border-radius: 8px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      transition: all 0.15s;
    }
    .ctrl-btn:hover { background: #334155; }
  </style>
</head>
<body>

  <!-- Cabecera -->
  <header>
    <div class="brand">
      <span>🗳️</span>
      <span>GraphRAG Electoral</span>
      <span style="font-size:11px; background:#1e293b; color:#94a3b8; padding:3px 8px; border-radius:6px;">100% Grafo</span>
    </div>

    <div class="search-box">
      <span class="search-icon">🔍</span>
      <input type="text" id="global-search" placeholder="Buscar en propuestas, partidos, IRPF..." />
    </div>
  </header>

  <!-- Canvas del Grafo -->
  <div id="canvas-container">
    <canvas id="graph-canvas"></canvas>
  </div>

  <!-- Panel Lateral Derecho de Filtros y Comparativa -->
  <aside class="filter-panel">
    <!-- SECCIÓN 1: COMPARADOR CARA A CARA ENTRE 2 PARTIDOS -->
    <div id="compare-container" class="compare-card">
      <div class="compare-toggle-row">
        <span style="font-size:12px; font-weight:700; color:#fff;">⚡ Cara a Cara (2 Partidos)</span>
        <label class="toggle-switch">
          <input type="checkbox" id="toggle-compare" />
          <span class="slider"></span>
        </label>
      </div>
      <div id="compare-selectors-box" class="compare-selectors" style="display:none;">
        <select id="select-party-a" class="compare-select"></select>
        <span style="text-align:center; font-size:11px; color:var(--text-muted); font-weight:800;">VS</span>
        <select id="select-party-b" class="compare-select"></select>
      </div>
      <div id="compare-help-text" style="font-size:11px; color:var(--text-muted); margin-top:6px; display:none;">
        Aísla los subgrafos de ambos partidos con sus temas comunes y debates directos.
      </div>
    </div>

    <!-- SECCIÓN 2: FILTRAR POR PARTIDOS -->
    <div id="party-filters-box">
      <div class="panel-section-title">
        <span>Partidos</span>
        <button id="toggle-all-parties" class="toggle-all-btn">Alternar todos</button>
      </div>
      <div id="party-filter-list" class="filter-list"></div>
    </div>

    <!-- SECCIÓN 3: FILTRAR POR TOPICS / TEMAS -->
    <div id="topic-filters-box">
      <div class="panel-section-title">
        <span>Topics / Temas</span>
        <button id="toggle-all-topics" class="toggle-all-btn">Alternar todos</button>
      </div>
      <div id="topic-filter-list" class="filter-list"></div>
    </div>
  </aside>

  <!-- Panel Flotante de Detalle (Clic en cualquier nodo) -->
  <aside id="detail-drawer" class="detail-drawer">
    <div class="drawer-top">
      <div>
        <span id="drawer-type-badge" class="type-badge">TEMA</span>
        <h2 id="drawer-title" class="drawer-title-text">Título</h2>
      </div>
      <button id="drawer-close-btn" class="close-btn">✕</button>
    </div>
    <div id="drawer-body-content"></div>
  </aside>

  <!-- Leyenda Inferior -->
  <div class="legend-bar">
    <div class="legend-item">
      <span style="width:12px; height:12px; border-radius:50%; background:#10b981; box-shadow:0 0 8px #10b981;"></span>
      <span><strong>Tema</strong></span>
    </div>
    <div class="legend-item">
      <span style="width:12px; height:12px; border-radius:50%; background:#f59e0b;"></span>
      <span><strong>Propuesta</strong> (color del partido)</span>
    </div>
    <div class="legend-item">
      <span style="width:18px; height:2px; border-top:2px dashed #ef4444;"></span>
      <span>⚡ <strong>Conflicto</strong></span>
    </div>
    <div class="legend-item">
      <span style="width:18px; height:2px; border-top:2px dotted #22c55e;"></span>
      <span>🤝 <strong>Acuerdo</strong></span>
    </div>
  </div>

  <!-- Controles de Zoom -->
  <div class="zoom-controls">
    <button id="btn-zoom-in" class="ctrl-btn" title="Acercar">➕</button>
    <button id="btn-zoom-out" class="ctrl-btn" title="Alejar">➖</button>
    <button id="btn-reset" class="ctrl-btn" title="Centrar">🎯</button>
  </div>

  <script>
    const PARTIDOS_DATA = __PARTIDOS_JSON__;
    const TEMAS_DATA = __TEMAS_JSON__;
    const PROPUESTAS_DATA = __PROPUESTAS_JSON__;
    const DEBATES_DATA = __DEBATES_JSON__;

    const PARTY_COLORS = {
      'PP': '#0056B3',
      'PSOE': '#E30613',
      'VOX': '#63BE21',
      'Sumar': '#E51C55',
      'Podemos': '#6B2D82',
      'Frente Amplio': '#00A896',
    };

    // Estado de filtros
    const selectedParties = new Set(PARTIDOS_DATA.map(p => p.nombre));
    const selectedTopics = new Set(TEMAS_DATA.map(t => t.nombre));
    let compareMode = false;
    let comparePartyA = 'PP';
    let comparePartyB = 'Podemos';
    let searchQuery = '';

    // Referencias DOM Filtros
    const partyFilterList = document.getElementById('party-filter-list');
    const topicFilterList = document.getElementById('topic-filter-list');
    const toggleCompare = document.getElementById('toggle-compare');
    const compareBox = document.getElementById('compare-container');
    const compareSelectorsBox = document.getElementById('compare-selectors-box');
    const compareHelp = document.getElementById('compare-help-text');
    const selectA = document.getElementById('select-party-a');
    const selectB = document.getElementById('select-party-b');

    // 1. Inicializar lista de Partidos en el panel derecho
    PARTIDOS_DATA.forEach(p => {
      const color = PARTY_COLORS[p.nombre] || '#3b82f6';
      const div = document.createElement('label');
      div.className = 'filter-item';
      div.innerHTML = `
        <div class="filter-left-lbl">
          <input type="checkbox" value="${p.nombre}" checked />
          <span class="party-dot" style="background:${color};"></span>
          <span>${p.nombre}</span>
        </div>
        <span class="item-badge">${p.total_propuestas}</span>
      `;
      div.querySelector('input').addEventListener('change', (e) => {
        if (e.target.checked) selectedParties.add(p.nombre);
        else selectedParties.delete(p.nombre);
        rebuildGraph();
      });
      partyFilterList.appendChild(div);

      // Opciones para el comparador
      const optA = document.createElement('option');
      optA.value = p.nombre;
      optA.textContent = p.nombre;
      if (p.nombre === comparePartyA) optA.selected = true;
      selectA.appendChild(optA);

      const optB = document.createElement('option');
      optB.value = p.nombre;
      optB.textContent = p.nombre;
      if (p.nombre === comparePartyB) optB.selected = true;
      selectB.appendChild(optB);
    });

    // 2. Inicializar lista de Temas en el panel derecho
    TEMAS_DATA.forEach(t => {
      const div = document.createElement('label');
      div.className = 'filter-item';
      div.innerHTML = `
        <div class="filter-left-lbl">
          <input type="checkbox" value="${t.nombre}" checked />
          <span>${t.nombre}</span>
        </div>
        <span class="item-badge">${t.total_propuestas}</span>
      `;
      div.querySelector('input').addEventListener('change', (e) => {
        if (e.target.checked) selectedTopics.add(t.nombre);
        else selectedTopics.delete(t.nombre);
        rebuildGraph();
      });
      topicFilterList.appendChild(div);
    });

    // Alternar todos los partidos
    document.getElementById('toggle-all-parties').addEventListener('click', () => {
      const allChecked = selectedParties.size === PARTIDOS_DATA.length;
      selectedParties.clear();
      partyFilterList.querySelectorAll('input').forEach(chk => {
        chk.checked = !allChecked;
        if (!allChecked) selectedParties.add(chk.value);
      });
      rebuildGraph();
    });

    // Alternar todos los temas
    document.getElementById('toggle-all-topics').addEventListener('click', () => {
      const allChecked = selectedTopics.size === TEMAS_DATA.length;
      selectedTopics.clear();
      topicFilterList.querySelectorAll('input').forEach(chk => {
        chk.checked = !allChecked;
        if (!allChecked) selectedTopics.add(chk.value);
      });
      rebuildGraph();
    });

    // Toggle Comparativa Cara a Cara
    toggleCompare.addEventListener('change', (e) => {
      compareMode = e.target.checked;
      compareBox.classList.toggle('active', compareMode);
      compareSelectorsBox.style.display = compareMode ? 'grid' : 'none';
      compareHelp.style.display = compareMode ? 'block' : 'none';
      document.getElementById('party-filters-box').style.opacity = compareMode ? '0.4' : '1';
      document.getElementById('party-filters-box').style.pointerEvents = compareMode ? 'none' : 'auto';
      rebuildGraph();
    });

    selectA.addEventListener('change', (e) => {
      comparePartyA = e.target.value;
      rebuildGraph();
    });
    selectB.addEventListener('change', (e) => {
      comparePartyB = e.target.value;
      rebuildGraph();
    });

    // Buscador
    document.getElementById('global-search').addEventListener('input', (e) => {
      searchQuery = e.target.value.toLowerCase();
      render();
    });

    // ========================================================
    // CONSTRUCCIÓN DEL GRAFO INTERACTIVO (CANVAS)
    // ========================================================
    const container = document.getElementById('canvas-container');
    const canvas = document.getElementById('graph-canvas');
    const ctx = canvas.getContext('2d');

    let width = container.clientWidth;
    let height = container.clientHeight;
    let scale = 0.8;
    let panX = width / 2;
    let panY = height / 2;
    let targetPanX = panX, targetPanY = panY, targetScale = scale;

    function resize() {
      width = container.clientWidth;
      height = container.clientHeight;
      canvas.width = width * window.devicePixelRatio;
      canvas.height = height * window.devicePixelRatio;
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
    }
    window.addEventListener('resize', resize);
    resize();

    let nodes = [];
    let edges = [];
    const nodeMap = new Map();
    let selectedNode = null;
    let hoveredNode = null;

    function rebuildGraph() {
      nodes = [];
      edges = [];
      nodeMap.clear();

      // Determinar qué partidos y temas están activos
      let activeParties = selectedParties;
      if (compareMode) {
        activeParties = new Set([comparePartyA, comparePartyB]);
      }

      // 1. Filtrar propuestas
      const activeProps = PROPUESTAS_DATA.filter(p => {
        if (!activeParties.has(p.partido)) return false;
        if (!selectedTopics.has(p.tema)) return false;
        return true;
      });

      // 2. Identificar qué temas tienen al menos una propuesta activa
      const activeTemasSet = new Set(activeProps.map(p => p.tema));

      if (compareMode) {
        // En modo cara a cara: Posicionamiento bipolar claro (A izquierda, B derecha, Temas al centro)
        const temasArray = Array.from(activeTemasSet);
        temasArray.forEach((temaName, idx) => {
          const y = (idx - (temasArray.length - 1) / 2) * 160;
          const temaNode = {
            id: temaName,
            label: temaName,
            type: 'Tema',
            x: 0,
            y: y,
            radius: 28,
            color: '#10b981',
          };
          nodes.push(temaNode);
          nodeMap.set(temaNode.id, temaNode);
        });

        // Separar propuestas de Partido A y Partido B
        const propsA = activeProps.filter(p => p.partido === comparePartyA);
        const propsB = activeProps.filter(p => p.partido === comparePartyB);

        propsA.forEach((p, idx) => {
          const temaNode = nodeMap.get(p.tema) || { y: 0 };
          const pY = temaNode.y + ((idx % 4) - 1.5) * 38;
          const pX = -260 - (Math.floor(idx / 4)) * 90;
          const node = {
            id: p.id,
            label: p.texto,
            partido: p.partido,
            tema: p.tema,
            entidades: p.entidades,
            type: 'Propuesta',
            x: pX,
            y: pY,
            radius: 12,
            color: PARTY_COLORS[p.partido] || '#0056B3',
          };
          nodes.push(node);
          nodeMap.set(node.id, node);
          if (nodeMap.has(p.tema)) {
            edges.push({ source: node, target: nodeMap.get(p.tema), type: 'SOBRE_TEMA' });
          }
        });

        propsB.forEach((p, idx) => {
          const temaNode = nodeMap.get(p.tema) || { y: 0 };
          const pY = temaNode.y + ((idx % 4) - 1.5) * 38;
          const pX = 260 + (Math.floor(idx / 4)) * 90;
          const node = {
            id: p.id,
            label: p.texto,
            partido: p.partido,
            tema: p.tema,
            entidades: p.entidades,
            type: 'Propuesta',
            x: pX,
            y: pY,
            radius: 12,
            color: PARTY_COLORS[p.partido] || '#6B2D82',
          };
          nodes.push(node);
          nodeMap.set(node.id, node);
          if (nodeMap.has(p.tema)) {
            edges.push({ source: node, target: nodeMap.get(p.tema), type: 'SOBRE_TEMA' });
          }
        });

      } else {
        // Modo Normal: Nodos de Tema colocados en círculo con sus propuestas ordenadas alrededor
        const temasArray = Array.from(activeTemasSet);
        const radiusTemas = Math.max(380, temasArray.length * 75);

        temasArray.forEach((temaName, tIdx) => {
          const angle = (tIdx / (temasArray.length || 1)) * Math.PI * 2;
          const tX = Math.cos(angle) * radiusTemas;
          const tY = Math.sin(angle) * radiusTemas;

          const temaNode = {
            id: temaName,
            label: temaName,
            type: 'Tema',
            x: tX,
            y: tY,
            radius: 28,
            color: '#10b981',
          };
          nodes.push(temaNode);
          nodeMap.set(temaNode.id, temaNode);

          // Propuestas de este tema
          const propsDelTema = activeProps.filter(p => p.tema === temaName);
          propsDelTema.forEach((p, pIdx) => {
            const pAngle = (pIdx / (propsDelTema.length || 1)) * Math.PI * 2;
            const pDist = 110 + (pIdx % 3) * 35;
            const pX = tX + Math.cos(pAngle) * pDist;
            const pY = tY + Math.sin(pAngle) * pDist;

            const node = {
              id: p.id,
              label: p.texto,
              partido: p.partido,
              tema: p.tema,
              entidades: p.entidades,
              type: 'Propuesta',
              x: pX,
              y: pY,
              radius: 11,
              color: PARTY_COLORS[p.partido] || '#f59e0b',
            };
            nodes.push(node);
            nodeMap.set(node.id, node);
            edges.push({ source: node, target: temaNode, type: 'SOBRE_TEMA' });
          });
        });
      }

      // 3. Añadir aristas de debate entre las propuestas activas
      DEBATES_DATA.forEach(d => {
        if (nodeMap.has(d.source) && nodeMap.has(d.target)) {
          edges.push({
            source: nodeMap.get(d.source),
            target: nodeMap.get(d.target),
            type: d.tipo,
            motivo: d.motivo,
          });
        }
      });

      render();
    }

    // ========================================================
    // RENDERIZADO EN CANVAS 2D
    // ========================================================
    function isHighlighted(n) {
      if (searchQuery.trim() !== '') {
        return (n.label && n.label.toLowerCase().includes(searchQuery)) ||
               (n.partido && n.partido.toLowerCase().includes(searchQuery));
      }
      if (hoveredNode || selectedNode) {
        const target = hoveredNode || selectedNode;
        if (n.id === target.id) return true;
        // Si hay una arista directa
        const isNeighbor = edges.some(e => 
          (e.source.id === target.id && e.target.id === n.id) ||
          (e.target.id === target.id && e.source.id === n.id)
        );
        return isNeighbor;
      }
      return true;
    }

    function render() {
      ctx.save();
      ctx.clearRect(0, 0, width, height);

      // Suavizado de cámara
      panX += (targetPanX - panX) * 0.15;
      panY += (targetPanY - panY) * 0.15;
      scale += (targetScale - scale) * 0.15;

      ctx.translate(panX, panY);
      ctx.scale(scale, scale);

      const hasFocus = (hoveredNode !== null || selectedNode !== null || searchQuery.trim() !== '');

      // 1. Dibujar Aristas
      edges.forEach(e => {
        const srcHigh = isHighlighted(e.source);
        const tgtHigh = isHighlighted(e.target);
        const activeEdge = srcHigh && tgtHigh;

        ctx.beginPath();
        ctx.moveTo(e.source.x, e.source.y);
        ctx.lineTo(e.target.x, e.target.y);

        if (hasFocus && !activeEdge) {
          ctx.strokeStyle = 'rgba(255, 255, 255, 0.02)';
          ctx.lineWidth = 0.5;
          ctx.setLineDash([]);
          ctx.stroke();
          return;
        }

        if (e.type === 'OPUESTA_A') {
          ctx.setLineDash([6, 4]);
          ctx.strokeStyle = '#ef4444';
          ctx.lineWidth = 2.4;
        } else if (e.type === 'COINCIDE_CON') {
          ctx.setLineDash([3, 3]);
          ctx.strokeStyle = '#22c55e';
          ctx.lineWidth = 2.2;
        } else {
          ctx.setLineDash([]);
          ctx.strokeStyle = activeEdge ? 'rgba(16, 185, 129, 0.5)' : 'rgba(16, 185, 129, 0.2)';
          ctx.lineWidth = 1.0;
        }
        ctx.stroke();
        ctx.setLineDash([]);
      });

      // 2. Dibujar Nodos
      nodes.forEach(n => {
        const high = isHighlighted(n);
        const isHover = (hoveredNode === n);
        const isSelected = (selectedNode === n);

        ctx.beginPath();
        const r = isHover || isSelected ? n.radius * 1.3 : n.radius;
        ctx.arc(n.x, n.y, r, 0, Math.PI * 2);

        if (hasFocus && !high) {
          ctx.fillStyle = 'rgba(51, 65, 85, 0.2)';
          ctx.fill();
          return;
        }

        ctx.fillStyle = n.color;
        if (n.type === 'Tema') {
          ctx.shadowColor = '#10b981';
          ctx.shadowBlur = high ? 24 : 12;
        } else if (high) {
          ctx.shadowColor = n.color;
          ctx.shadowBlur = 14;
        }
        ctx.fill();
        ctx.shadowBlur = 0;

        ctx.lineWidth = isSelected ? 3.5 : (isHover ? 2.5 : 1.5);
        ctx.strokeStyle = isSelected ? '#ffffff' : (isHover ? '#ffffff' : 'rgba(255,255,255,0.4)');
        ctx.stroke();

        // Texto del nodo
        if (high && (n.type === 'Tema' || isHover || isSelected || scale > 1.1)) {
          ctx.fillStyle = isSelected ? '#ffffff' : (isHover ? '#ffffff' : '#e2e8f0');
          ctx.font = n.type === 'Tema' ? 'bold 13px sans-serif' : '11px sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';

          if (n.type === 'Tema') {
            ctx.fillText(n.label, n.x, n.y + 1);
          } else {
            let short = n.label.length > 26 ? n.label.substring(0, 23) + '...' : n.label;
            ctx.fillText(`[${n.partido}] ${short}`, n.x, n.y + r + 12);
          }
        }
      });

      ctx.restore();
      requestAnimationFrame(render);
    }
    requestAnimationFrame(render);

    // ========================================================
    // DETECCIÓN DE CLIC ROBUSTA Y CONTROL DE RATÓN
    // ========================================================
    let isPanning = false;
    let isDraggingNode = false;
    let draggedNode = null;
    let startPanX = 0, startPanY = 0;
    let mouseDownPos = { x: 0, y: 0 };

    function getCanvasCoordinates(e) {
      const rect = canvas.getBoundingClientRect();
      const clientX = e.clientX || (e.touches && e.touches[0].clientX);
      const clientY = e.clientY || (e.touches && e.touches[0].clientY);
      return {
        screenX: clientX,
        screenY: clientY,
        x: (clientX - rect.left - panX) / scale,
        y: (clientY - rect.top - panY) / scale,
      };
    }

    function hitTest(x, y) {
      for (let i = nodes.length - 1; i >= 0; i--) {
        const n = nodes[i];
        const dx = n.x - x;
        const dy = n.y - y;
        const hitDistance = n.radius + 14; // Margen generoso para asegurar clic
        if (dx * dx + dy * dy <= hitDistance * hitDistance) {
          return n;
        }
      }
      return null;
    }

    canvas.addEventListener('mousedown', (e) => {
      mouseDownPos = { x: e.clientX, y: e.clientY };
      const pos = getCanvasCoordinates(e);
      const hit = hitTest(pos.x, pos.y);

      if (hit) {
        isDraggingNode = true;
        draggedNode = hit;
      } else {
        isPanning = true;
        startPanX = e.clientX - targetPanX;
        startPanY = e.clientY - targetPanY;
        container.classList.add('grabbing');
      }
    });

    window.addEventListener('mousemove', (e) => {
      const pos = getCanvasCoordinates(e);

      if (isDraggingNode && draggedNode) {
        draggedNode.x = pos.x;
        draggedNode.y = pos.y;
      } else if (isPanning) {
        targetPanX = e.clientX - startPanX;
        targetPanY = e.clientY - startPanY;
      } else {
        const hit = hitTest(pos.x, pos.y);
        canvas.style.cursor = hit ? 'pointer' : 'grab';
        if (hit !== hoveredNode) {
          hoveredNode = hit;
        }
      }
    });

    window.addEventListener('mouseup', (e) => {
      // Distinguir entre arrastre y clic estacionario
      const distMoved = Math.hypot(e.clientX - mouseDownPos.x, e.clientY - mouseDownPos.y);

      if (distMoved < 6) {
        // ¡Es un CLIC limpio!
        const pos = getCanvasCoordinates(e);
        const hit = hitTest(pos.x, pos.y);
        if (hit) {
          openDetail(hit);
        } else {
          // Clic en el fondo deselecciona
          closeDetail();
        }
      }

      isDraggingNode = false;
      draggedNode = null;
      isPanning = false;
      container.classList.remove('grabbing');
    });

    // Zoom con la rueda
    canvas.addEventListener('wheel', (e) => {
      e.preventDefault();
      const zoomFactor = 1.14;
      const mouse = getCanvasCoordinates(e);

      let newScale = e.deltaY < 0 ? targetScale * zoomFactor : targetScale / zoomFactor;
      newScale = Math.max(0.18, Math.min(newScale, 3.8));

      targetPanX = mouse.screenX - mouse.x * newScale;
      targetPanY = mouse.screenY - mouse.y * newScale;
      targetScale = newScale;
    }, { passive: false });

    // Botones de Zoom
    document.getElementById('btn-zoom-in').addEventListener('click', () => { targetScale = Math.min(targetScale * 1.3, 3.8); });
    document.getElementById('btn-zoom-out').addEventListener('click', () => { targetScale = Math.max(targetScale / 1.3, 0.18); });
    document.getElementById('btn-reset').addEventListener('click', () => {
      targetPanX = width / 2;
      targetPanY = height / 2;
      targetScale = 0.8;
      closeDetail();
    });

    // ========================================================
    // PANEL FLOTANTE DE DETALLE (AL HACER CLIC EN UN NODO)
    // ========================================================
    const detailDrawer = document.getElementById('detail-drawer');
    const drawerTypeBadge = document.getElementById('drawer-type-badge');
    const drawerTitle = document.getElementById('drawer-title');
    const drawerContent = document.getElementById('drawer-body-content');
    document.getElementById('drawer-close-btn').addEventListener('click', closeDetail);

    function closeDetail() {
      selectedNode = null;
      detailDrawer.classList.remove('active');
    }

    function openDetail(node) {
      selectedNode = node;
      detailDrawer.classList.add('active');

      drawerTypeBadge.textContent = node.type;
      drawerTypeBadge.style.background = node.color;
      drawerTypeBadge.style.color = '#fff';
      drawerTitle.textContent = node.label || node.id;

      let html = '';

      if (node.type === 'Propuesta') {
        html += `
          <div style="margin-top:10px; font-size:13px;">
            <div><span style="color:var(--text-muted);">Partido:</span> <strong style="color:${PARTY_COLORS[node.partido]};">${node.partido}</strong></div>
            <div style="margin-top:4px;"><span style="color:var(--text-muted);">Área:</span> <span style="color:#10b981; font-weight:700;">${node.tema}</span></div>
          </div>
        `;

        // Debates que tocan esta propuesta
        const debatesNode = DEBATES_DATA.filter(d => d.source === node.id || d.target === node.id);
        if (debatesNode.length > 0) {
          html += `<div style="margin-top:16px;"><h4 style="font-size:12px; text-transform:uppercase; color:var(--text-muted); margin-bottom:8px;">Debates Electorales Vinculados (${debatesNode.length}):</h4>`;
          debatesNode.forEach(d => {
            const isSource = (d.source === node.id);
            const otherId = isSource ? d.target : d.source;
            const otherParty = isSource ? d.partido_b : d.partido_a;
            const otherProp = PROPUESTAS_DATA.find(p => p.id === otherId);

            const isOppose = d.tipo === 'OPUESTA_A';
            const cardClass = isOppose ? 'debate-oppose' : 'debate-agree';
            const badgeTitle = isOppose ? '⚡ OPUESTA A' : '🤝 COINCIDE CON';

            html += `
              <div class="debate-card ${cardClass}">
                <div style="font-weight:700; font-size:11px;">${badgeTitle} (${otherParty})</div>
                <div style="margin-top:4px; font-weight:600; color:#fff;">"${otherProp ? otherProp.texto : 'Propuesta contraria'}"</div>
                <div style="font-size:11px; margin-top:4px; opacity:0.9;">Motivo: <em>${d.motivo}</em></div>
              </div>
            `;
          });
          html += `</div>`;
        }

        if (node.entidades && node.entidades.length > 0) {
          html += `
            <div style="margin-top:16px;">
              <h4 style="font-size:12px; text-transform:uppercase; color:var(--text-muted); margin-bottom:6px;">Conceptos y Entidades Clave:</h4>
              <div>${node.entidades.map(e => `<span class="entity-chip">${e}</span>`).join('')}</div>
            </div>
          `;
        }

      } else if (node.type === 'Tema') {
        const propsTema = PROPUESTAS_DATA.filter(p => p.tema === node.id && (compareMode ? (p.partido === comparePartyA || p.partido === comparePartyB) : selectedParties.has(p.partido)));
        html += `<div style="margin-top:14px;"><h4 style="font-size:12px; text-transform:uppercase; color:var(--text-muted); margin-bottom:10px;">Propuestas activas en este tema (${propsTema.length}):</h4>`;

        const byParty = {};
        propsTema.forEach(p => {
          byParty[p.partido] = byParty[p.partido] || [];
          byParty[p.partido].push(p);
        });

        for (let [party, list] of Object.entries(byParty)) {
          html += `<div style="margin-top:12px;"><strong style="color:${PARTY_COLORS[party] || '#3b82f6'};">${party}</strong> (${list.length}):</div>`;
          list.forEach(p => {
            html += `<div style="background:rgba(30,41,59,0.7); border:1px solid var(--border); padding:8px 10px; border-radius:6px; margin-top:6px; font-size:12px;">${p.texto}</div>`;
          });
        }
        html += `</div>`;
      }

      drawerContent.innerHTML = html;
    }

    // Inicializar grafo
    rebuildGraph();
  </script>
</body>
</html>
"""


def generar_html(output_path=OUTPUT_FILE):
    print("Conectando a Memgraph para extraer partidos, temas, propuestas y debates...")
    partidos, temas, propuestas, debates, entidades = extraer_datos_grafo()
    print(f"Extracción completada: {len(partidos)} partidos, {len(temas)} temas, {len(propuestas)} propuestas, {len(debates)} debates.")

    html_content = HTML_TEMPLATE.replace(
        "__PARTIDOS_JSON__", json.dumps(partidos, ensure_ascii=False)
    ).replace(
        "__TEMAS_JSON__", json.dumps(temas, ensure_ascii=False)
    ).replace(
        "__PROPUESTAS_JSON__", json.dumps(propuestas, ensure_ascii=False)
    ).replace(
        "__DEBATES_JSON__", json.dumps(debates, ensure_ascii=False)
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_content, encoding="utf-8")
    print(f"✓ Archivo HTML 100% Grafo generado en: {output_path}")
    return output_path


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else OUTPUT_FILE
    generar_html(out)
