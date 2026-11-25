"""
Port: TextSplitter

Define el contrato para dividir texto Markdown en Chunks del dominio.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from domain.model import Chunk


class TextSplitter(ABC):
    """Divide texto en Chunks con metadatos."""

    @abstractmethod
    def split(
        self,
        text: str,
        doc_id: str,
        source: str,
        partido: str,
    ) -> List[Chunk]:
        """
        Divide `text` en fragmentos y devuelve una lista de Chunk.
        `doc_id`, `source` y `partido` se propagan a los metadatos de cada chunk.
        """
        ...
