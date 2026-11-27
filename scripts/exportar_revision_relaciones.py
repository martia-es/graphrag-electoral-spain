"""Exporta evidencia y contexto de relaciones para revisión editorial."""
import json
from pathlib import Path
from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
with driver.session() as s:
    rows = s.run("""
    MATCH (a:Propuesta)-[r:COINCIDE_CON|OPUESTA_A]->(b:Propuesta)
    OPTIONAL MATCH (a)-[:EXTRAIDA_DE]->(ca:Chunk)
    OPTIONAL MATCH (b)-[:EXTRAIDA_DE]->(cb:Chunk)
    RETURN a.id AS id_a, a.partido AS partido_a, a.texto AS texto_a, a.cita AS cita_a,
           ca.text AS contexto_a, type(r) AS tipo, r.motivo AS motivo,
           b.id AS id_b, b.partido AS partido_b, b.texto AS texto_b, b.cita AS cita_b, cb.text AS contexto_b
    ORDER BY a.id, b.id
    """).data()
path = Path("cache/revision-relaciones.json")
path.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Guardadas {len(rows)} relaciones en {path}")
driver.close()
