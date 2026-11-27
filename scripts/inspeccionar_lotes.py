"""Muestra una muestra de candidatos para revisar la selección de relaciones."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_knowledge import construir_lotes_relaciones, driver

with driver.session() as session:
    props = session.run("""
        MATCH (partido:Partido)-[:PROPONE]->(pr:Propuesta)-[:SOBRE_TEMA]->(:Tema {nombre: $tema})
        OPTIONAL MATCH (pr)-[:MENCIONA]->(e:Entidad)
        RETURN pr.id AS id, pr.texto AS texto, pr.cita AS cita, partido.nombre AS partido,
               collect(DISTINCT e.nombre) AS entidades
    """, tema="Seguridad").data()
    lotes = construir_lotes_relaciones(props, "Seguridad")
    for entidad, lote in lotes:
        if entidad in {"policía nacional", "guardia civil", "seguridad ciudadana", "ciberdelincuencia"}:
            print(f"\n{entidad}: {len(lote)} propuestas")
            for p in lote:
                print(f"  {p['partido']}: {p['texto']}")
driver.close()
