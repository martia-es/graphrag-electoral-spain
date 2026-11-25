"""
Port: DocumentLoader

Define el contrato para cargar un documento (PDF u otro formato)
y devolver su contenido como texto Markdown.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path


class DocumentLoader(ABC):
    """Carga un documento desde disco y lo convierte a texto Markdown."""

    @abstractmethod
    def load(self, path: Path) -> str:
        """
        Lee el archivo en `path` y devuelve su contenido como Markdown.
        Puede usar caché interna si lo necesita el adapter.
        """
        ...
