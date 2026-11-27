import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from revision_propuestas import Revision, validar_ids


class RevisionPropuestasTest(unittest.TestCase):
    def test_ids_exigen_una_respuesta_por_propuesta(self):
        items = [{"id": "a"}, {"id": "b"}]
        def rev(id):
            return Revision(id=id, tipo="incierto", fidelidad="incierta", motivo="Sin evidencia suficiente")
        self.assertTrue(validar_ids(items, [rev("b"), rev("a")]))
        self.assertFalse(validar_ids(items, [rev("a"), rev("a")]))
        self.assertFalse(validar_ids(items, [rev("a")]))
        self.assertFalse(validar_ids(items, [rev("a"), rev("c")]))


if __name__ == "__main__":
    unittest.main()
