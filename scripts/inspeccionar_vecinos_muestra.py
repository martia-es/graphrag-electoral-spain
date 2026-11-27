"""Comprueba propuestas enlazadas a fragmentos vecinos de casos de cobertura."""
import json
from pathlib import Path
from neo4j import GraphDatabase

sample = json.loads(Path("cache/muestra-cobertura-fragmentos-20261127.json").read_text(encoding="utf-8"))["muestra"]
numbers = [3, 6, 10, 15, 24, 33, 36, 39, 43, 54, 57]
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
with driver.session() as session:
    for n in numbers:
        rows = session.run("""
            MATCH (c:Chunk {id: $id})
            MATCH (c)-[:NEXT]-(v:Chunk)
            OPTIONAL MATCH (p:Propuesta)-[:EXTRAIDA_DE]->(v)
            RETURN v.id AS id, collect(DISTINCT p.texto) AS propuestas
        """, id=sample[n-1]["id"]).data()
        print(json.dumps({"caso": n, "vecinos": rows}, ensure_ascii=False))
driver.close()
