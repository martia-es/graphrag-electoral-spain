import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import extract_knowledge as pipeline
from prompts import ExtraccionPropuestas, PropuestaItem


class ExtraccionTest(unittest.TestCase):
    def test_solo_se_guarda_propuesta_con_cita_del_fragmento(self):
        def propuesta(cita):
            return PropuestaItem(texto="Ampliar atención primaria", tema="Sanidad",
                                 entidades=["Sanidad", "IRPF"], cita=cita,
                                 accion="Ampliar atención primaria")

        resultado = ExtraccionPropuestas(propuestas=[
            propuesta("ampliar\nla atención primaria"),
            propuesta("abrir diez hospitales"),
        ])
        session = Mock()
        with patch.object(pipeline, "extractor_llm", Mock(invoke=Mock(return_value=resultado))), \
             patch.object(pipeline.time, "sleep"):
            pipeline.extraer_propuestas(session, [{"id": "c1", "partido": "PP",
                                                   "text": "Vamos a ampliar la atención primaria."}])
        calls = session.run.call_args_list
        self.assertEqual(len(calls), 2)  # propuesta y entidad específica
        self.assertEqual(calls[0].kwargs["cita"], "ampliar\nla atención primaria")
        self.assertEqual(calls[1].kwargs["entidad"], "IRPF")

    def test_identidad_y_categoria(self):
        self.assertEqual(pipeline.id_propuesta("PP", "c1", "Una  cita", "Acción"),
                         pipeline.id_propuesta("PP", "c1", "Una cita", "Acción"))
        self.assertNotEqual(pipeline.id_propuesta("PP", "c1", "Una cita", "Acción"),
                            pipeline.id_propuesta("PP", "c2", "Una cita", "Acción"))
        self.assertEqual(pipeline.normalizar_tema("medio ambiente"), "Medio Ambiente")
        self.assertEqual(pipeline.normalizar_tema("Tema desconocido"), "Otros")

    def test_cobertura_y_reintentos_sin_ocultar_errores(self):
        resultado_vacio = ExtraccionPropuestas(propuestas=[])
        llm = Mock()
        llm.invoke.side_effect = [RuntimeError("temporal"), resultado_vacio,
                                  RuntimeError("fallo"), RuntimeError("fallo"), RuntimeError("fallo")]
        chunks = [{"id": "1", "partido": "PSOE", "text": "Seguridad ciudadana"},
                  {"id": "2", "partido": "PSOE", "text": "Otro fragmento"},
                  {"id": "3", "partido": "PP", "text": " "}]
        with patch.object(pipeline, "extractor_llm", llm), patch.object(pipeline.time, "sleep"):
            resultado = pipeline.extraer_propuestas(Mock(), chunks)
        self.assertEqual(resultado["seleccionados"], 3)
        self.assertEqual(resultado["procesados"], {"PSOE": 1})
        self.assertEqual(resultado["vacios"], 1)
        self.assertEqual(resultado["fallidos"][0][0], "2")
        self.assertEqual(llm.invoke.call_count, 5)

    def test_seleccion_sin_filtro_tematico_ni_limite_por_defecto(self):
        session = Mock()
        session.run.return_value.data.return_value = []
        pipeline.seleccionar_chunks_equilibrados(session)
        query = session.run.call_args.args[0]
        self.assertNotIn("WHERE", query)
        self.assertNotIn("LIMIT", query)


if __name__ == "__main__":
    unittest.main()
