"""
Adapter: DoclingDocumentLoader

Carga PDFs con Docling y los convierte a Markdown.
Usa un directorio de caché para evitar reconvertir el mismo PDF.
"""
from __future__ import annotations

from pathlib import Path

from docling.document_converter import DocumentConverter

from domain.ports.document_loader import DocumentLoader


class DoclingDocumentLoader(DocumentLoader):
    """
    Convierte PDFs a Markdown usando Docling.
    Si existe un fichero .md en `cache_dir` con el mismo stem, lo devuelve directamente.
    """

    def __init__(self, cache_dir: Path | None = None) -> None:
        self._converter = DocumentConverter()
        self._cache_dir = cache_dir

    def load(self, path: Path) -> str:
        if self._cache_dir is not None:
            cached = self._cache_dir / f"{path.stem}.md"
            if cached.exists():
                print(f"[Caché] Cargando markdown previo: {path.name}")
                return cached.read_text(encoding="utf-8")

        print(f"[Docling] Convirtiendo PDF: {path.name}...")
        result = self._converter.convert(path)
        markdown = result.document.export_to_markdown()

        if self._cache_dir is not None:
            self._cache_dir.mkdir(parents=True, exist_ok=True)
            cached.write_text(markdown, encoding="utf-8")

        return markdown
