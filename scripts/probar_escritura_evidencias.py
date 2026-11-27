"""Prueba de integración Memgraph con rollback; no conserva nodos."""
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import extract_knowledge as pipeline
from prompts import CitaContexto, ExtraccionPropuestas, PropuestaItem

with pipeline.driver.session() as session:
    item = next(c for c in pipeline.seleccionar_chunks_equilibrados(session)
                if c.get("anterior_id") and len(c["text"].strip()) > 30)
    prop = PropuestaItem(texto="Prueba temporal", tema="Otros", entidades=[],
        cita=item["text"].strip()[:30], accion="Prueba temporal", tipo_afirmacion="estudio",
        citas_contexto=[CitaContexto(fragmento="anterior", texto=item["anterior"].strip()[-30:])])
    tx = session.begin_transaction()
    try:
        with patch.object(pipeline, "extractor_llm", Mock(invoke=Mock(return_value=ExtraccionPropuestas(propuestas=[prop])))), patch.object(pipeline.time, "sleep"):
            resultado = pipeline.extraer_propuestas(tx, [item])
        if resultado["fallidos"] or resultado["afirmaciones"] != 1:
            raise RuntimeError("No se pudo guardar la afirmación en la transacción de prueba")
        prop_id = pipeline.id_propuesta(item["partido"], item["id"], prop.cita, prop.accion)
        check = tx.run("""
            MATCH (a:Afirmacion {id: $id})-[r:CITA_CONTEXTO]->(c:Chunk)
            RETURN a.tipo_afirmacion AS tipo, c.id AS id_contexto, r.cita AS cita
        """, id=prop_id).single()
        if not check or check["tipo"] != "estudio" or check["id_contexto"] != item["anterior_id"]:
            raise RuntimeError("No se ha conservado correctamente la evidencia adicional")
        print("Afirmación y cita adicional verificadas en Memgraph; rollback a continuación.")
    finally:
        tx.rollback()
pipeline.driver.close()
