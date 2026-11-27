"""Detecta candidatos conservadores; nunca fusiona ni modifica nodos."""
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

from neo4j import GraphDatabase


def normalizar(valor):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", valor or "")).strip().casefold()


def agrupar_candidatos(rows):
    grupos = defaultdict(list)
    for row in rows:
        partido = normalizar(row.get("partido"))
        accion, cita, texto = (normalizar(row.get(k)) for k in ("accion", "cita", "texto"))
        if not partido:
            continue
        if accion and cita:
            grupos[("misma_cita_y_accion", partido, accion, cita)].append(row)
        if texto:
            grupos[("mismo_texto", partido, texto)].append(row)
    return [(clave[0], miembros) for clave, miembros in sorted(grupos.items()) if len(miembros) > 1]


def main():
    driver = GraphDatabase.driver("bolt://localhost:7687", auth=("", ""))
    try:
        with driver.session() as session:
            rows = session.run("""
                MATCH (p:Propuesta)
                OPTIONAL MATCH (p)-[:EXTRAIDA_DE]->(c:Chunk)
                RETURN p.id AS id, p.partido AS partido, p.texto AS texto, p.accion AS accion,
                       p.cita AS cita, p.tipo_afirmacion AS tipo, collect(DISTINCT c.id) AS fragmentos
                ORDER BY p.id
            """).data()
    finally:
        driver.close()
    groups = agrupar_candidatos(rows)
    path = Path("cache/candidatos-reconciliacion.json")
    path.write_text(json.dumps(groups, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Candidatos a reconciliación", "", "Detección conservadora por partido y coincidencia exacta normalizada de texto o de cita y acción. No se fusionó ningún nodo. La igualdad de cita por sí sola no es un duplicado. Los grupos pueden solaparse; revisar fuente, condiciones y relaciones antes de decidir.", ""]
    for i, (reason, members) in enumerate(groups, 1):
        lines += [f"## {i}. {members[0]['partido']} — {reason}", ""]
        for row in members:
            lines += [f"- `{row['id']}`: {row['texto']}", f"  - Acción: {row['accion'] or 'No registrada'}; fuente: {', '.join(x for x in row['fragmentos'] if x) or 'No disponible'}."]
        lines.append("")
    report = Path("docs/candidatos-reconciliacion.md")
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(groups)} grupos candidatos; datos: {path}; informe: {report}. Sin cambios en Memgraph.")


if __name__ == "__main__":
    main()
