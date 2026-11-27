"""Recupera ejemplos de citas repetidas sin modificar el grafo."""
import json
from pathlib import Path
from neo4j import GraphDatabase

data = json.loads(Path("cache/muestra-calidad-20261127.json").read_text(encoding="utf-8"))
groups = list(data["candidatos_duplicados"].values())[:5]
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
with driver.session() as session:
    for group in groups:
        rows = session.run("""
            MATCH (p:Propuesta) WHERE p.id IN $ids
            OPTIONAL MATCH (p)-[:EXTRAIDA_DE]->(c:Chunk)
            RETURN p.id AS id, p.partido AS partido, p.texto AS texto, p.accion AS accion,
                   collect(DISTINCT c.id) AS fragmentos ORDER BY id
        """, ids=group).data()
        print(json.dumps(rows, ensure_ascii=False))
driver.close()
