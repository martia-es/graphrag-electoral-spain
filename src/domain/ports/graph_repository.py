"""
Port: GraphRepository

Define el contrato para persistir y leer las entidades del grafo
(documentos, chunks, propuestas, temas, entidades, relaciones).
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List, Optional

from domain.model import Chunk, Propuesta, RelacionPropuestas


class GraphRepository(ABC):
    """Acceso de lectura/escritura al grafo de conocimiento."""

    # ------------------------------------------------------------------
    # Escritura
    # ------------------------------------------------------------------

    @abstractmethod
    def upsert_documento(self, doc_id: str, source: str, partido: str) -> None:
        """Crea o actualiza un nodo Documento."""
        ...

    @abstractmethod
    def upsert_chunk(self, chunk: Chunk, prev_chunk_id: Optional[str] = None) -> None:
        """
        Crea o actualiza un nodo Chunk y lo enlaza con su Documento.
        Si `prev_chunk_id` no es None, crea también la relación NEXT.
        """
        ...

    @abstractmethod
    def ensure_partidos(self, partidos: List[str]) -> None:
        """Crea los nodos Partido si no existen."""
        ...

    @abstractmethod
    def reset_semantic_layer(self) -> None:
        """
        Borra únicamente las propuestas, temas, entidades y relaciones semánticas
        (Propuesta, Tema, Entidad), preservando Documentos y Chunks.
        Recrea los índices y los nodos Partido.
        """
        ...

    @abstractmethod
    def upsert_propuesta(self, propuesta: Propuesta) -> None:
        """Crea o actualiza una Propuesta con todas sus relaciones."""
        ...

    @abstractmethod
    def upsert_relacion(self, relacion: RelacionPropuestas) -> None:
        """Crea o actualiza una relación OPUESTA_A / COINCIDE_CON entre propuestas."""
        ...

    # ------------------------------------------------------------------
    # Lectura
    # ------------------------------------------------------------------

    @abstractmethod
    def get_all_chunks(self, limit: Optional[int] = None) -> List[dict]:
        """
        Devuelve todos los chunks en orden estable.
        Cada elemento es un dict con: {id, partido, text, seccion, subseccion, source}.
        """
        ...

    @abstractmethod
    def get_propuestas_por_tema(self, temas: List[str]) -> List[dict]:
        """Devuelve propuestas filtradas por lista de temas."""
        ...

    @abstractmethod
    def get_relaciones_por_tema(self, temas: List[str]) -> List[dict]:
        """Devuelve relaciones OPUESTA_A / COINCIDE_CON en los temas dados."""
        ...

    @abstractmethod
    def get_todos_los_temas(self) -> List[dict]:
        """Devuelve todos los nodos Tema como {nombre}."""
        ...

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------

    @abstractmethod
    def close(self) -> None:
        """Cierra la conexión con la base de datos."""
        ...
