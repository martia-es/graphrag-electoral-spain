"""Exporta el grafo de Memgraph a ficheros JSON para la UI estática (web/).

Genera web/data/graph.json y web/data/propuestas/<shard>.json (256 ficheros con varias propuestas cada uno). Tras ejecutarlo, web/ se
puede servir con cualquier servidor de ficheros estáticos; no necesita API ni Memgraph.

Uso: python scripts/exportar_sitio_estatico.py
"""
import json
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

from neo4j import GraphDatabase

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))
from export_graph_html import extraer_datos_grafo  # noqa: E402
sys.path.insert(0, str(RAIZ / "scripts"))
from indexar_paginas import localizar  # noqa: E402

URI = os.getenv("MEMGRAPH_URI", "bolt://localhost:7687")
DESTINO = RAIZ / "web" / "data"
MAX_AFINES = 8


def shard(pid):
    """Fichero que agrupa varias propuestas; debe coincidir con shardDe() en web/app.js."""
    return f"{sum(ord(c) for c in pid) % 256:02x}"


def escribir(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def detalle_propuestas(session):
    base = {}
    filas = session.run("""
        MATCH (pr:Propuesta)
        OPTIONAL MATCH (pr)-[:SOBRE_TEMA]->(t:Tema)
        OPTIONAL MATCH (pr)-[:MENCIONA]->(e:Entidad)
        OPTIONAL MATCH (pr)-[:EXTRAIDA_DE]->(c:Chunk)
        OPTIONAL MATCH (prev:Chunk)-[:NEXT]->(c)
        OPTIONAL MATCH (c)-[:NEXT]->(nx:Chunk)
        RETURN pr.id AS id, pr.texto AS texto, pr.partido AS partido, t.nombre AS tema,
               pr.cita AS cita, pr.accion AS accion, pr.objetivo AS objetivo,
               pr.destinatarios AS destinatarios, pr.instrumento AS instrumento,
               pr.ambito_territorial AS ambito_territorial, pr.plazo AS plazo,
               pr.cuantia AS cuantia, pr.evidencias_json AS evidencias_json,
               collect(DISTINCT e.nombre) AS entidades,
               c.text AS chunk, c.titulo AS titulo, c.seccion AS seccion,
               c.chunk_index AS chunk_index, c.source AS source,
               prev.text AS anterior, nx.text AS siguiente
    """)
    for fila in filas:
        if fila["texto"] is not None:
            base.setdefault(fila["id"], dict(fila))  # una propuesta con varios temas conserva el primero
    return base


def main():
    driver = GraphDatabase.driver(URI, auth=("", ""))
    partidos, temas, propuestas, debates, entidades = extraer_datos_grafo(URI)
    with driver.session() as session:
        detalle = detalle_propuestas(session)
        relaciones = session.run("""
            MATCH (a:Propuesta)-[r:OPUESTA_A|COINCIDE_CON]->(b:Propuesta)
            WHERE coalesce(r.revision_asistente, '') <> 'no_sustentada'
            RETURN a.id AS a, b.id AS b, type(r) AS tipo, r.motivo AS motivo, r.estado AS estado,
                   r.revision_asistente AS revision_asistente, r.motivo_revision AS motivo_revision
        """).data()
    driver.close()

    por_propuesta = defaultdict(list)
    for r in relaciones:
        for propia, otra in ((r["a"], r["b"]), (r["b"], r["a"])):
            if otra in detalle:
                por_propuesta[propia].append({
                    "tipo": r["tipo"], "motivo": r["motivo"], "estado": r["estado"],
                    "revision_asistente": r["revision_asistente"], "motivo_revision": r["motivo_revision"],
                    "id": otra, "texto": detalle[otra]["texto"], "partido": detalle[otra]["partido"],
                })

    por_entidad = defaultdict(list)
    for pid, d in detalle.items():
        for e in d["entidades"]:
            por_entidad[e].append(pid)

    paginas = localizar([(pid, d["source"], d["cita"]) for pid, d in detalle.items() if d["source"] and d["cita"]])

    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    (DESTINO / "propuestas").mkdir(parents=True)
    docs_web = RAIZ / "web" / "docs"
    docs_web.mkdir(exist_ok=True)
    for pdf in {d["source"] for d in detalle.values() if d["source"]}:
        shutil.copy2(RAIZ / "docs" / pdf, docs_web / pdf)

    escribir(DESTINO / "graph.json", {
        "partidos": partidos, "temas": temas, "propuestas": propuestas,
        "debates": debates, "entidades": entidades,
    })
    por_shard = defaultdict(dict)
    for pid, d in detalle.items():
        afines, vistos = [], set()
        for e in d["entidades"]:
            for otro in por_entidad[e]:
                if otro not in vistos and detalle[otro]["partido"] != d["partido"]:
                    vistos.add(otro)
                    afines.append({"id": otro, "texto": detalle[otro]["texto"], "partido": detalle[otro]["partido"]})
        por_shard[shard(pid)][pid] = {
            **d, "afines": afines[:MAX_AFINES], "relaciones": por_propuesta.get(pid, []),
            "pdf": f"docs/{d['source']}" if d["source"] else None,
            "pagina": paginas.get(pid, {}).get("pagina"),
        }
    for nombre, grupo in por_shard.items():
        escribir(DESTINO / "propuestas" / f"{nombre}.json", grupo)

    tamano = sum(f.stat().st_size for f in DESTINO.rglob("*.json")) / 1e6
    con_pagina = sum(1 for v in paginas.values() if v["pagina"])
    print(f"{len(detalle)} propuestas, {len(debates)} relaciones; {tamano:.1f} MB en {DESTINO}; "
          f"página localizada en {con_pagina}/{len(paginas)}")


if __name__ == "__main__":
    main()
