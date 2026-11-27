"""Prueba sin escrituras la extracción con contexto en casos de la revisión."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extract_knowledge import driver, seleccionar_chunks_equilibrados, extractor_llm, validar_evidencias
from prompts import generar_prompt_extraccion_chunk

sample = json.loads(Path("cache/muestra-cobertura-fragmentos-20261127.json").read_text(encoding="utf-8"))["muestra"]
with driver.session() as session:
    chunks = {row["id"]: row for row in seleccionar_chunks_equilibrados(session)}
driver.close()
for number in (6, 10, 21, 25, 57):
    row = chunks[sample[number - 1]["id"]]
    response = extractor_llm.invoke(generar_prompt_extraccion_chunk(
        row["partido"], row["text"], row["anterior"], row["siguiente"]))
    print(json.dumps({"caso": number, "id": row["id"], "anterior_id": row["anterior_id"],
        "siguiente_id": row["siguiente_id"], "propuestas": [
            {"texto": p.texto, "tipo": p.tipo_afirmacion, "cita": p.cita,
             "citas_contexto": [c.model_dump() for c in p.citas_contexto],
             "evidencias_validas": validar_evidencias(p, row) is not None}
            for p in response.propuestas]}, ensure_ascii=False), flush=True)
