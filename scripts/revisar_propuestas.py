"""Revisión asistida reanudable. Solo lee Memgraph y escribe archivos locales."""
import json
import os
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_knowledge import driver, espera_limite, llm
from revision_propuestas import Revisiones, preparar_prompt, validar_ids

SNAPSHOT = Path("cache/revision-propuestas-fuente-20261127.json")
RESULTADOS = Path("cache/revision-propuestas-20261127.jsonl")
ERRORES = Path("cache/revision-propuestas-errores-20261127.jsonl")


def cargar_fuente():
    if SNAPSHOT.exists():
        return json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    with driver.session() as session:
        rows = session.run("""
            MATCH (p:Propuesta)
            OPTIONAL MATCH (p)-[:EXTRAIDA_DE]->(c:Chunk)
            WITH p, collect(DISTINCT c) AS chunks
            RETURN p.id AS id, p.partido AS partido, p.texto AS explicacion, p.cita AS cita,
                   [c IN chunks | c.text] AS fragmentos
            ORDER BY p.id
        """).data()
    if any(not p.get("id") for p in rows) or len({p["id"] for p in rows}) != len(rows):
        raise ValueError("Faltan identificadores únicos de propuestas; no se inicia la revisión.")
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    with SNAPSHOT.open("x", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False)
    return rows


def cargar_resultados():
    if not RESULTADOS.exists():
        return {}
    rows = {}
    with RESULTADOS.open(encoding="utf-8") as f:
        for numero, linea in enumerate(f, 1):
            if not linea.strip():
                continue
            try:
                row = json.loads(linea)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Línea {numero} de resultados incompleta; revisar el archivo antes de reanudar") from exc
            if row["id"] in rows:
                raise ValueError(f"ID repetido en resultados: {row['id']}")
            rows[row["id"]] = row
    return rows


def append_rows(path, rows):
    with path.open("a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def main():
    try:
        source = cargar_fuente()
    finally:
        driver.close()
    done = cargar_resultados()
    source_ids = {x["id"] for x in source}
    if set(done) - source_ids:
        raise ValueError("Los resultados no corresponden a la instantánea guardada.")
    pending = [x for x in source if x["id"] not in done]
    print(f"Instantánea: {len(source)} propuestas; ya revisadas: {len(done)}; pendientes: {len(pending)}.", flush=True)
    chain = llm.with_structured_output(Revisiones, include_raw=True)
    successful, failed = len(done), 0
    for offset in range(0, len(pending), 6):
        group = pending[offset:offset + 6]
        for attempt in range(3):
            try:
                response = chain.invoke(preparar_prompt(group))
                parsed = response.get("parsed")
                if response.get("parsing_error") or not parsed or not validar_ids(group, parsed.revisiones):
                    raise ValueError("Respuesta estructurada incompleta o identificadores inválidos")
                usage = response["raw"].usage_metadata or {}
                append_rows(RESULTADOS, [{**r.model_dump(), "metodo": "clasificacion_automatica_haiku", "revision_humana": "pendiente", "uso_lote": usage} for r in parsed.revisiones])
                successful += len(group)
                print(f"Revisadas {successful}/{len(source)}; fallidas {failed}.", flush=True)
                break
            except Exception as exc:
                wait = espera_limite(exc)
                if wait is not None:
                    print(f"Límite de API; esperando {wait:.0f} segundos.", flush=True)
                    time.sleep(wait)
                elif attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    failed += len(group)
                    append_rows(ERRORES, [{"ids": [x["id"] for x in group], "error": type(exc).__name__}])
                    print(f"Lote fallido; {failed} propuestas pendientes para reintento.", flush=True)
        else:
            # Un límite de cuota persistente no debe marcar el lote como completado.
            if wait is not None:
                failed += len(group)
                append_rows(ERRORES, [{"ids": [x["id"] for x in group], "error": "limite_api"}])
    results = cargar_resultados()
    counts = Counter((r["tipo"], r["fidelidad"]) for r in results.values())
    print(f"Final: {len(results)}/{len(source)} revisadas automáticamente; {len(source)-len(results)} pendientes.", flush=True)
    print("Distribución:", dict(counts), flush=True)
    if len(results) != len(source):
        raise SystemExit("La revisión quedó incompleta; vuelve a ejecutar para reintentar los lotes pendientes.")


if __name__ == "__main__":
    main()
