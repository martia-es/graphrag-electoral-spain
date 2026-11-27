import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import extract_batch as batch


class BatchTest(unittest.TestCase):
    def test_excluye_solo_fragmentos_guardados(self):
        a = {"id": "a", "partido": "PSOE", "text": "Seguridad ciudadana"}
        b = {"id": "b", "partido": "PSOE", "text": "Seguridad rural"}
        with tempfile.TemporaryDirectory() as directory:
            estado = Path(directory) / "progreso"
            estado.write_text(batch.clave_chunk(a) + "\n", encoding="utf-8")
            self.assertEqual(batch.pendientes([a, b], estado), [b])
            self.assertNotEqual(batch.clave_chunk(a), batch.clave_chunk({**a, "text": "Texto cambiado"}))

    def test_peticion_conserva_fragmento_y_esquema_de_cita(self):
        chunk = {"id": "c", "partido": "PSOE", "text": "Más policías en barrios."}
        req = batch.solicitud(chunk)
        self.assertEqual(req["custom_id"], batch.clave_chunk(chunk))
        self.assertIn(chunk["text"], req["body"]["messages"][0]["content"])
        esquema = req["body"]["response_format"]["json_schema"]["schema"]
        self.assertIn("cita", esquema["$defs"]["PropuestaItem"]["properties"])


if __name__ == "__main__":
    unittest.main()
