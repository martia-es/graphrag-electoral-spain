import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from reconciliar_duplicados import agrupar_candidatos


class ReconciliacionTest(unittest.TestCase):
    def test_misma_cita_no_fusiona_acciones_distintas_ni_partidos(self):
        rows = [
            {"id": "a", "partido": "A", "cita": "Mejorar empleo y formación", "accion": "Mejorar empleo", "texto": "Más empleo"},
            {"id": "b", "partido": "A", "cita": "Mejorar empleo y formación", "accion": "Mejorar formación", "texto": "Más formación"},
            {"id": "c", "partido": "B", "cita": "Mejorar empleo y formación", "accion": "Mejorar empleo", "texto": "Más empleo"},
        ]
        self.assertEqual(agrupar_candidatos(rows), [])
        rows.append({**rows[0], "id": "d"})
        self.assertTrue(agrupar_candidatos(rows))


if __name__ == "__main__":
    unittest.main()
