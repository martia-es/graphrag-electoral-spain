import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from extraccion_dos_pasos import Hallazgo, Inventario, Registro, Registros, ejecutar_experimental
from prompts import PropuestaItem


class DosPasosTest(unittest.TestCase):
    def test_omision_en_segundo_paso_y_reparacion_de_cita(self):
        item = {"id": "c", "partido": "P", "text": "Mejoraremos la atención primaria."}
        hallazgos = Inventario(hallazgos=[Hallazgo(id="a", descripcion="Mejorar atención"), Hallazgo(id="b", descripcion="Otra medida")])
        original = PropuestaItem(texto="Mejorar atención", tema="Sanidad", entidades=[], accion="Mejorar", tipo_afirmacion="compromiso", cita="cita equivocada")
        reparada = original.model_copy(update={"cita": "Mejoraremos la atención primaria", "texto": "No debe sustituir el resumen"})
        resultado = ejecutar_experimental(item, Mock(invoke=Mock(return_value=hallazgos)),
            Mock(invoke=Mock(return_value=Registros(registros=[Registro(id_hallazgo="a", afirmacion=original)]))),
            Mock(invoke=Mock(return_value=reparada)))
        self.assertEqual(resultado["omitidos"], ["b"])
        self.assertEqual(resultado["reintentos"], 1)
        self.assertTrue(resultado["registros"][0]["evidencia_valida"])
        self.assertEqual(resultado["registros"][0]["afirmacion"]["texto"], "Mejorar atención")

    def test_identificadores_duplicados_no_se_aceptan(self):
        inventario = Inventario(hallazgos=[Hallazgo(id="a", descripcion="1"), Hallazgo(id="a", descripcion="2")])
        with self.assertRaises(ValueError):
            ejecutar_experimental({"partido": "P", "text": "Texto"}, Mock(invoke=Mock(return_value=inventario)), Mock(), Mock())

    def test_reintenta_la_estructura_si_faltan_identificadores(self):
        item = {"id": "c", "partido": "P", "text": "Primera medida. Segunda medida."}
        inventario = Inventario(hallazgos=[Hallazgo(id="a", descripcion="1"), Hallazgo(id="b", descripcion="2")])
        p = PropuestaItem(texto="Primera", tema="Otros", entidades=[], accion="Actuar", tipo_afirmacion="compromiso", cita="Primera medida")
        q = p.model_copy(update={"cita": "Segunda medida"})
        estructurar = Mock(invoke=Mock(side_effect=[Registros(registros=[Registro(id_hallazgo="a", afirmacion=p)]),
            Registros(registros=[Registro(id_hallazgo="a", afirmacion=p), Registro(id_hallazgo="b", afirmacion=q)])]))
        resultado = ejecutar_experimental(item, Mock(invoke=Mock(return_value=inventario)), estructurar, Mock())
        self.assertEqual(resultado["omitidos"], [])
        self.assertEqual(resultado["reintentos_estructura"], 1)


if __name__ == "__main__":
    unittest.main()
