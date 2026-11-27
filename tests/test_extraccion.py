import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import extract_knowledge as pipeline
from prompts import CitaContexto, ExtraccionPropuestas, PropuestaItem


class ExtraccionTest(unittest.TestCase):
    def test_recupera_cita_partida_con_solapamiento_sin_aceptar_vecino_solo(self):
        item = {"id": "c2", "text": "definitivo a los pisos turísticos que expulsan a vecinas y vecinos.",
                "anterior": "pondremos freno definitivo a los pisos turísticos que expulsan a",
                "anterior_id": "c1"}
        prop = PropuestaItem(texto="Limitar pisos turísticos", tema="Vivienda", entidades=[],
            cita="pondremos freno definitivo a los pisos turísticos que expulsan a vecinas y vecinos",
            accion="Limitar pisos turísticos")
        corregida = pipeline.recuperar_cita_entre_fragmentos(prop, item)
        self.assertIsNotNone(pipeline.validar_evidencias(corregida, item))
        self.assertEqual(corregida.cita, "definitivo a los pisos turísticos que expulsan a vecinas y vecinos")
        self.assertEqual(prop.citas_contexto, [])
        solo_vecino = prop.model_copy(update={"cita": "pondremos freno"})
        self.assertIsNone(pipeline.validar_evidencias(pipeline.recuperar_cita_entre_fragmentos(solo_vecino, item), item))

    def test_no_recupera_cita_con_contexto_inventado(self):
        item = {"id": "c1", "text": "Vamos a", "siguiente": "construir casas", "siguiente_id": "c2"}
        prop = PropuestaItem(texto="Construir casas", tema="Vivienda", entidades=[],
            cita="Vamos a construir casas", accion="Construir casas",
            citas_contexto=[CitaContexto(fragmento="siguiente", texto="texto inventado")])
        self.assertIsNone(pipeline.validar_evidencias(pipeline.recuperar_cita_entre_fragmentos(prop, item), item))

    def test_solo_se_guarda_propuesta_con_cita_del_fragmento(self):
        def propuesta(cita):
            return PropuestaItem(texto="Ampliar atención primaria", tema="Sanidad",
                                 entidades=["Sanidad", "IRPF"], cita=cita,
                                 accion="Ampliar atención primaria", tipo_afirmacion="compromiso")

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

    def test_lotes_siempre_cruzan_partidos_y_conceptos(self):
        propuestas = [
            {"id": str(i), "partido": partido, "texto": "Mejorar las condiciones laborales de la policía", "entidades": ["Policía", "Seguridad"]}
            for i, partido in enumerate(["A"] * 15 + ["B"] * 5 + ["C"] * 3)
        ]
        lotes = pipeline.construir_lotes_relaciones(propuestas, "Seguridad")
        self.assertTrue(lotes)
        for entidad, lote in lotes:
            self.assertEqual(entidad, "policía")
            self.assertGreaterEqual(len({p["partido"] for p in lote}), 2)
            self.assertEqual(len(lote), 2)

    def test_vecinos_solo_del_mismo_documento_y_secuencia_inequivoca(self):
        actual = {"id": "c2", "source": "a.pdf", "partido": "PSOE", "indice": 2}
        valido = {"id": "c1", "source": "a.pdf", "partido": "PSOE", "indice": 1, "text": "Texto anterior"}
        otro_doc = {**valido, "id": "otro", "source": "b.pdf"}
        self.assertEqual(pipeline.vecino_valido(actual, [valido, otro_doc], -1), valido)
        self.assertIsNone(pipeline.vecino_valido(actual, [otro_doc], -1))
        self.assertIsNone(pipeline.vecino_valido(actual, [valido, {**valido, "id": "duplicado"}], -1))

    def test_contexto_se_envia_pero_no_admite_cita_solo_del_vecino(self):
        resultado = ExtraccionPropuestas(propuestas=[PropuestaItem(
            texto="Construir hospitales", tema="Sanidad", entidades=[],
            cita="Construiremos hospitales", accion="Construir hospitales", tipo_afirmacion="compromiso")])
        llm = Mock(invoke=Mock(return_value=resultado))
        session = Mock()
        with patch.object(pipeline, "extractor_llm", llm), patch.object(pipeline.time, "sleep"):
            resumen = pipeline.extraer_propuestas(session, [{"id": "c2", "partido": "PP",
                "text": "Mejoraremos el acceso.", "anterior": "Construiremos hospitales",
                "siguiente": "En todas las provincias."}])
        prompt = llm.invoke.call_args.args[0]
        self.assertIn("Construiremos hospitales", prompt)
        self.assertIn("En todas las provincias", prompt)
        self.assertEqual(resumen["rechazadas"], 1)
        session.run.assert_not_called()

    def test_propuesta_valida_registra_identificadores_de_contexto(self):
        resultado = ExtraccionPropuestas(propuestas=[PropuestaItem(
            texto="Mejorar el acceso", tema="Sanidad", entidades=[],
            cita="Mejoraremos el acceso", accion="Mejorar el acceso", tipo_afirmacion="compromiso")])
        session = Mock()
        with patch.object(pipeline, "extractor_llm", Mock(invoke=Mock(return_value=resultado))), \
             patch.object(pipeline.time, "sleep"):
            pipeline.extraer_propuestas(session, [{"id": "c2", "partido": "PP",
                "text": "Mejoraremos el acceso.", "anterior": "Texto anterior",
                "anterior_id": "c1", "siguiente": "Texto posterior", "siguiente_id": "c3"}])
        params = session.run.call_args.kwargs
        self.assertEqual(params["contexto_anterior_id"], "c1")
        self.assertEqual(params["contexto_siguiente_id"], "c3")

    def test_medida_cortada_con_citas_individuales_verificadas(self):
        prop = PropuestaItem(texto="Garantizar la independencia del fiscal", tema="Seguridad", entidades=[],
            cita="independencia del fiscal", accion="Garantizar independencia", tipo_afirmacion="compromiso",
            citas_contexto=[CitaContexto(fragmento="anterior", texto="Garantizaremos la")])
        item = {"id": "c2", "partido": "PP", "text": "independencia del fiscal",
                "anterior": "Garantizaremos la", "anterior_id": "c1"}
        session = Mock()
        with patch.object(pipeline, "extractor_llm", Mock(invoke=Mock(return_value=ExtraccionPropuestas(propuestas=[prop])))), \
             patch.object(pipeline.time, "sleep"):
            result = pipeline.extraer_propuestas(session, [item])
        self.assertEqual(result["fallidos"], [])
        self.assertEqual(session.run.call_count, 2)
        self.assertEqual(session.run.call_args.kwargs["evidencia_id"], "c1")
        prop.citas_contexto[0].texto = "cita inventada"
        self.assertIsNone(pipeline.validar_evidencias(prop, item))

    def test_hecho_pasado_se_guarda_como_afirmacion_no_propuesta(self):
        prop = PropuestaItem(texto="Ya construimos centros", tema="Sanidad", entidades=[],
            cita="Ya construimos centros", accion="Construir centros", tipo_afirmacion="hecho_realizado")
        session = Mock()
        with patch.object(pipeline, "extractor_llm", Mock(invoke=Mock(return_value=ExtraccionPropuestas(propuestas=[prop])))), \
             patch.object(pipeline.time, "sleep"):
            pipeline.extraer_propuestas(session, [{"id": "c1", "partido": "PP", "text": "Ya construimos centros"}])
        query = session.run.call_args.args[0]
        self.assertIn("p:Afirmacion", query)
        self.assertIn("[:EXPRESA]", query)
        self.assertNotIn("[:PROPONE]", query)


if __name__ == "__main__":
    unittest.main()
