"""Sirve web/ como ficheros estáticos sin caché del navegador (para desarrollo).

Uso: python scripts/servir_web.py [puerto]
"""
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"


class SinCache(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


if __name__ == "__main__":
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8010
    print(f"Sirviendo {WEB} en http://localhost:{puerto}")
    ThreadingHTTPServer(("", puerto), partial(SinCache, directory=str(WEB))).serve_forever()
