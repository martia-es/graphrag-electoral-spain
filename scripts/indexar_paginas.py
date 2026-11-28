"""Localiza en qué página de su PDF está la cita literal de cada propuesta.

Extrae el texto de cada página con pypdf (en caché) y puntúa cada página por la
fracción de 12-gramas de la cita (solo letras y dígitos, sin acentos) que contiene.
Uso desde el exportador: localizar(citas) -> {id: {"pagina": n, "puntuacion": p}}.
"""
import json
import re
import unicodedata
from pathlib import Path

from pypdf import PdfReader

RAIZ = Path(__file__).resolve().parent.parent
DOCS = RAIZ / "docs"
CACHE = RAIZ / "cache" / "paginas-pdf.json"
N = 12
UMBRAL = 0.5


def comprimir(texto):
    """Minúsculas, sin acentos y solo letras y dígitos: robusto a saltos de línea y guiones."""
    t = unicodedata.normalize("NFD", texto or "")
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in t if not unicodedata.combining(c)).lower())


def textos_paginas(pdf):
    ruta = DOCS / pdf
    firma = f"{ruta.stat().st_size}-{int(ruta.stat().st_mtime)}"
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    if cache.get(pdf, {}).get("firma") == firma:
        return cache[pdf]["paginas"]
    lector = PdfReader(str(ruta))
    paginas = []
    for pagina in lector.pages:
        try:
            paginas.append(pagina.extract_text() or "")
        except Exception:  # página con contenido que pypdf no sabe leer
            paginas.append("")
    cache[pdf] = {"firma": firma, "paginas": paginas}
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    return paginas


def shingles(texto, paso=1):
    c = comprimir(texto)
    return {c[i:i + N] for i in range(0, max(0, len(c) - N + 1), paso)}


def localizar(items):
    """items: lista de (id, pdf, cita). Devuelve {id: {"pagina": n (1-based) o None, "puntuacion": float}}."""
    por_pdf = {}
    for pid, pdf, cita in items:
        por_pdf.setdefault(pdf, []).append((pid, cita))
    resultado = {}
    for pdf, lista in por_pdf.items():
        if not (DOCS / pdf).exists():
            resultado.update({pid: {"pagina": None, "puntuacion": 0.0} for pid, _ in lista})
            continue
        paginas = [shingles(t) for t in textos_paginas(pdf)]
        for pid, cita in lista:
            sh = shingles(cita)
            if not sh:
                resultado[pid] = {"pagina": None, "puntuacion": 0.0}
                continue
            mejor, puntos = None, 0.0
            for i, pg in enumerate(paginas):
                p = len(sh & pg) / len(sh)
                if p > puntos:
                    mejor, puntos = i + 1, p
            resultado[pid] = {"pagina": mejor if puntos >= UMBRAL else None, "puntuacion": round(puntos, 2)}
    return resultado
