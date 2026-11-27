import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import extract_knowledge as pipeline
from prompts import ExtraccionPropuestas


class ProgresoTest(unittest.TestCase):
    def test_reanuda_desde_checkpoint_y_cuenta_porcentaje(self):
        chunks = [{"id": "1", "partido": "PP", "text": "Uno"}, {"id": "2", "partido": "PP", "text": "Dos"}]
        clave = hashlib.sha256(json.dumps(["1", "PP", "Uno"], ensure_ascii=False).encode()).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            estado = Path(folder) / "progreso"
            estado.write_text(clave + "\n", encoding="utf-8")
            out = io.StringIO()
            llm = Mock(invoke=Mock(return_value=ExtraccionPropuestas(propuestas=[])))
            with contextlib.redirect_stdout(out), patch.object(pipeline, "extractor_llm", llm), patch.object(pipeline.time, "sleep"):
                result = pipeline.extraer_propuestas(Mock(), chunks, estado=str(estado))
            self.assertIn("[Extracción] 50.0% (1/2)", out.getvalue())
            self.assertIn("[Extracción] 100.0% (2/2)", out.getvalue())
            self.assertEqual(result["reanudados"], 1)
            self.assertEqual(llm.invoke.call_count, 1)
            self.assertEqual(len(estado.read_text(encoding="utf-8").splitlines()), 2)

    def test_fallo_no_se_marca_como_terminado(self):
        chunks = [{"id": "1", "partido": "PP", "text": "Uno"}, {"id": "2", "partido": "PP", "text": "Dos"}]
        llm = Mock(invoke=Mock(side_effect=[ExtraccionPropuestas(propuestas=[]), RuntimeError("fallo"), RuntimeError("fallo"), RuntimeError("fallo")]))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), patch.object(pipeline, "extractor_llm", llm), patch.object(pipeline.time, "sleep"):
            result = pipeline.extraer_propuestas(Mock(), chunks)
        self.assertEqual(len(result["fallidos"]), 1)
        self.assertNotIn("[Extracción] 100.0%", out.getvalue())
        self.assertIn("[Extracción] 50.0% (1/2)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
