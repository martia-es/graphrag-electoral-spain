"""Muestreo reproducible de fragmentos con y sin propuestas enlazadas."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from neo4j import GraphDatabase

driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
try:
    with driver.session() as session:
        rows = session.run("""
            MATCH (c:Chunk)
            OPTIONAL MATCH (p:Propuesta)-[:EXTRAIDA_DE]->(c)
            WITH c, collect(DISTINCT {id: p.id, texto: p.texto, cita: p.cita}) AS propuestas
            OPTIONAL MATCH (prev:Chunk)-[:NEXT]->(c)
            OPTIONAL MATCH (c)-[:NEXT]->(next:Chunk)
            RETURN c.id AS id, c.partido AS partido, c.source AS fuente, c.chunk_index AS indice,
                   c.text AS texto, propuestas, collect(DISTINCT prev.text) AS anteriores,
                   collect(DISTINCT next.text) AS siguientes
            ORDER BY c.partido, c.id
        """).data()
finally:
    driver.close()

groups = defaultdict(list)
for row in rows:
    row["propuestas"] = [p for p in row["propuestas"] if p.get("id")]
    if not (row.get("texto") or "").strip():
        continue
    status = "con propuestas" if row["propuestas"] else "sin propuestas"
    groups[(row["partido"] or "Sin partido", status)].append(row)

sample = []
for (party, status), chunks in sorted(groups.items()):
    ranked = sorted(chunks, key=lambda c: hashlib.sha256(("cobertura-20261127:" + c["id"]).encode()).hexdigest())
    for row in ranked[:5]:
        sample.append({"estrato": {"partido": party, "estado": status, "total": len(chunks)}, **row})

result = {"total_fragmentos": len(rows), "fragmentos_no_vacios": sum(len(v) for v in groups.values()),
          "distribucion": [{"partido": k[0], "estado": k[1], "total": len(v)} for k, v in sorted(groups.items())],
          "muestra": sample}
path = Path("cache/muestra-cobertura-fragmentos-20261127.json")
path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print("Fragmentos:", len(rows), "no vacíos:", result["fragmentos_no_vacios"], "muestra:", len(sample))
for row in result["distribucion"]:
    print(row)
print("Muestra:", path)
