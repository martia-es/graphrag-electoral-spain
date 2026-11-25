"""Guardar la capa semántica y regenerarla a partir de todos los fragmentos indexados."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_knowledge import driver, ejecutar_pipeline_semantico


def main():
    backup_dir = Path(__file__).resolve().parents[1] / "cache" / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup = backup_dir / f"semantico-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}.json"
    with driver.session() as session:
        nodes = session.run("""
            MATCH (n) WHERE n:Propuesta OR n:Tema OR n:Entidad
            RETURN id(n) AS id, labels(n) AS labels, properties(n) AS propiedades
        """).data()
        relationships = session.run("""
            MATCH (a)-[r]->(b)
            WHERE a:Propuesta OR a:Tema OR a:Entidad OR b:Propuesta OR b:Tema OR b:Entidad
            RETURN id(a) AS origen, labels(a) AS etiquetas_origen, properties(a) AS propiedades_origen,
                   type(r) AS tipo, properties(r) AS propiedades,
                   id(b) AS destino, labels(b) AS etiquetas_destino, properties(b) AS propiedades_destino
        """).data()
        with backup.open("x", encoding="utf-8") as output:
            json.dump({"nodos": nodes, "relaciones": relationships}, output, ensure_ascii=False, indent=2)
        print(f"Copia de la capa semántica: {backup} ({len(nodes)} nodos, {len(relationships)} relaciones)", flush=True)
        session.run("MATCH (n) WHERE n:Propuesta OR n:Tema OR n:Entidad DETACH DELETE n").consume()
        print("Capa anterior eliminada. Comienza la extracción completa.", flush=True)

    result = ejecutar_pipeline_semantico(relaciones=True)
    if result["fallidos"]:
        raise SystemExit("Regeneración incompleta: revise los fragmentos fallidos indicados arriba.")


if __name__ == "__main__":
    try:
        main()
    finally:
        driver.close()
