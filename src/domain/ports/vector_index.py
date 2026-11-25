"""
Port: VectorIndex

Define el contrato para indexar chunks con embeddings y consultar por similitud.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from domain.model import Chunk


class VectorIndex(ABC):
    """Gestiona la indexación vectorial y la búsqueda por similitud."""

    @abstractmethod
    def add_chunks(self, chunks: List[Chunk], batch_size: int = 64) -> None:
        """Calcula embeddings e inserta los chunks en el índice."""
        ...

    @abstractmethod
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        partido: Optional[str] = None,
    ) -> List[dict]:
        """
        Devuelve los k chunks más similares a `query`.
        Cada elemento del resultado es un dict con al menos:
        {id, text, partido, source, similarity}.
        """
        ...
