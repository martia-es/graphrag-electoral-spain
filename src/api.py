#!/usr/bin/env python3
"""
API + UI web del GraphRAG electoral.

Uso:
    uv run uvicorn api:app --app-dir src --reload
    # abrir http://localhost:8000
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from neo4j import GraphDatabase
from pydantic import BaseModel

from export_graph_html import extraer_datos_grafo
from query_graphrag import GraphRAGQueryEngine

load_dotenv()

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
MEMGRAPH_URI = os.getenv("MEMGRAPH_URI", "bolt://localhost:7687")

app = FastAPI(title="GraphRAG Electoral")
_driver = None
_engine = None


def driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(MEMGRAPH_URI, auth=("", ""))
    return _driver


def engine():
    global _engine
    if _engine is None:
        _engine = GraphRAGQueryEngine(uri=MEMGRAPH_URI)
    return _engine


class Pregunta(BaseModel):
    pregunta: str


@app.get("/api/graph")
def graph():
    """Partidos, temas, propuestas, entidades y relaciones entre propuestas."""
    partidos, temas, propuestas, debates, entidades = extraer_datos_grafo(MEMGRAPH_URI)
    return {
        "partidos": partidos,
        "temas": temas,
        "propuestas": propuestas,
        "debates": debates,
        "entidades": entidades,
    }


@app.get("/api/propuesta/{prop_id}")
def propuesta(prop_id: str):
    """Detalle de una propuesta: chunk de origen con vecinos, relaciones y propuestas afines."""
    with driver().session() as s:
        base = s.run(
            """
            MATCH (pr:Propuesta {id: $id})
            OPTIONAL MATCH (pr)-[:SOBRE_TEMA]->(t:Tema)
            OPTIONAL MATCH (pr)-[:MENCIONA]->(e:Entidad)
            OPTIONAL MATCH (pr)-[:EXTRAIDA_DE]->(c:Chunk)
            OPTIONAL MATCH (prev:Chunk)-[:NEXT]->(c)
            OPTIONAL MATCH (c)-[:NEXT]->(nx:Chunk)
            RETURN pr.texto AS texto, pr.partido AS partido, t.nombre AS tema,
                   pr.cita AS cita, pr.accion AS accion, pr.objetivo AS objetivo,
                   pr.destinatarios AS destinatarios, pr.instrumento AS instrumento,
                   pr.ambito_territorial AS ambito_territorial, pr.plazo AS plazo,
                   pr.cuantia AS cuantia, pr.evidencias_json AS evidencias_json,
                   collect(DISTINCT e.nombre) AS entidades,
                   c.text AS chunk, c.titulo AS titulo, c.seccion AS seccion,
                   c.chunk_index AS chunk_index, c.source AS source,
                   prev.text AS anterior, nx.text AS siguiente
            """,
            id=prop_id,
        ).single()
        if base is None or base["texto"] is None:
            raise HTTPException(404, "Propuesta no encontrada")
        afines = s.run(
            """
            MATCH (pr:Propuesta {id: $id})-[:MENCIONA]->(e:Entidad)<-[:MENCIONA]-(o:Propuesta)
            WHERE o.partido <> pr.partido
            RETURN DISTINCT o.id AS id, o.texto AS texto, o.partido AS partido
            LIMIT 8
            """,
            id=prop_id,
        ).data()
        relaciones = s.run(
            """
            MATCH (pr:Propuesta {id: $id})-[r:OPUESTA_A|COINCIDE_CON]-(o:Propuesta)
            WHERE coalesce(r.revision_asistente, '') <> 'no_sustentada'
            RETURN type(r) AS tipo, r.motivo AS motivo, r.estado AS estado,
                   r.revision_asistente AS revision_asistente, r.motivo_revision AS motivo_revision,
                   o.id AS id, o.texto AS texto, o.partido AS partido
            """,
            id=prop_id,
        ).data()
    return {"id": prop_id, **base.data(), "afines": afines, "relaciones": relaciones}


@app.post("/api/ask")
def ask(body: Pregunta):
    texto = body.pregunta.strip()
    if not texto:
        raise HTTPException(400, "Pregunta vacía")
    try:
        return engine().responder_consulta(texto, con_evidencia=True)
    except Exception as exc:  # LLM o Memgraph no disponibles
        raise HTTPException(502, f"No se pudo consultar el grafo: {exc}")


@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


app.mount("/", StaticFiles(directory=WEB_DIR), name="web")
