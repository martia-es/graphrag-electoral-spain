"""
Adapter: MemgraphVectorIndex

Implementación del VectorIndex contra Memgraph.
Calcula embeddings con HuggingFace y los inserta usando el driver neo4j.
"""
from __future__ import annotations

from typing import List, Optional

from langchain_core.embeddings import Embeddings
from neo4j import GraphDatabase

from domain.model import Chunk
from domain.ports.vector_index import VectorIndex


class MemgraphVectorIndex(VectorIndex):
    """
    Indexa chunks con embeddings en Memgraph y permite búsqueda vectorial.
    Reutiliza la misma conexión en toda la vida del objeto.
    """

    def __init__(
        self,
        embeddings: Embeddings,
        uri: str = "bolt://localhost:7687",
        auth: tuple = ("", ""),
        index_name: str = "chunk_index",
    ) -> None:
        self._embeddings = embeddings
        self._driver = GraphDatabase.driver(uri, auth=auth)
        self._index_name = index_name

    def add_chunks(self, chunks: List[Chunk], batch_size: int = 64) -> None:
        """Calcula embeddings e inserta los chunks (actualiza el campo embedding del nodo)."""
        if not chunks:
            return

        texts = [c.text for c in chunks]
        embeddings_list = self._embeddings.embed_documents(texts)

        with self._driver.session() as s:
            for i in range(0, len(chunks), batch_size):
                for chunk, emb in zip(chunks[i : i + batch_size], embeddings_list[i : i + batch_size]):
                    s.run(
                        """
                        MERGE (c:Chunk {id: $chunk_id})
                        SET c.embedding = $embedding
                        """,
                        chunk_id=chunk.id,
                        embedding=emb,
                    )

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        partido: Optional[str] = None,
    ) -> List[dict]:
        query_emb = self._embeddings.embed_query(query)

        cypher = f"""
        CALL vector_search.search('{self._index_name}', $k, $query_vec)
        YIELD node, similarity
        """
        if partido:
            cypher += " WHERE node.partido = $partido "

        cypher += """
        RETURN node.id AS id,
               node.text AS text,
               node.partido AS partido,
               node.source AS source,
               node.titulo AS titulo,
               node.seccion AS seccion,
               node.subseccion AS subseccion,
               node.chunk_index AS chunk_index,
               similarity
        ORDER BY similarity DESC;
        """

        with self._driver.session() as s:
            return s.run(cypher, k=k, query_vec=query_emb, partido=partido).data()

    def close(self) -> None:
        self._driver.close()
