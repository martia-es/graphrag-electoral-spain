from typing import List, Optional, Dict, Any
from neo4j import GraphDatabase
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


class MemgraphStore:
    """
    Abstracción de alto nivel para gestionar documentos y embeddings en Memgraph.
    Implementa:
    - Indexación vectorial nativa (bge-m3, 1024 dims).
    - Grafo estructural (Document -> Chunk y Chunk -> NEXT -> Chunk).
    - Búsqueda por similitud vectorial y expansión de contexto por grafo.
    """

    def __init__(
        self,
        uri: str = "bolt://localhost:7687",
        auth: tuple = ("", ""),
        embeddings: Optional[Embeddings] = None,
        index_name: str = "chunk_index",
        dimension: int = 1024,
    ):
        self.driver = GraphDatabase.driver(uri, auth=auth)
        self.embeddings = embeddings
        self.index_name = index_name
        self.dimension = dimension
        self.init_schema()

    def close(self):
        self.driver.close()

    def init_schema(self):
        """Crea índices para búsquedas rápidas y el índice vectorial."""
        with self.driver.session() as session:
            # Índices tradicionales
            session.run("CREATE INDEX ON :Chunk(id);")
            session.run("CREATE INDEX ON :Document(id);")

            # Índice vectorial nativo de Memgraph
            existing = session.run("SHOW INDEX INFO;").data()
            has_vector_idx = any(
                idx.get("index type") == "label+property_vector"
                and idx.get("label") == ":Chunk"
                and idx.get("property") == "embedding"
                for idx in existing
            )
            if not has_vector_idx:
                session.run(
                    f"""
                    CREATE VECTOR INDEX {self.index_name} ON :Chunk(embedding)
                    WITH CONFIG {{
                        "dimension": {self.dimension},
                        "capacity": 20000,
                        "metric": "cos"
                    }};
                    """
                )

    def add_documents(self, documents: List[Document], batch_size: int = 64):
        """
        Calcula embeddings e inserta documentos, chunks y relaciones en Memgraph.
        """
        if not documents:
            return

        # 1. Calcular embeddings por lotes
        texts = [doc.page_content for doc in documents]
        if self.embeddings:
            embeddings_list = self.embeddings.embed_documents(texts)
        else:
            raise ValueError("No se configuró un modelo de embeddings en MemgraphStore.")

        # 2. Inserción en Memgraph
        with self.driver.session() as session:
            prev_chunk_id = None
            current_doc_id = None

            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i : i + batch_size]
                batch_embs = embeddings_list[i : i + batch_size]

                for doc, emb in zip(batch_docs, batch_embs):
                    meta = doc.metadata
                    doc_id = meta.get("doc_id", meta.get("source", "default_doc"))
                    chunk_id = meta.get("chunk_id", f"{doc_id}_{meta.get('chunk_index', 0)}")
                    partido = meta.get("partido", "Desconocido")
                    source = meta.get("source", "")
                    titulo = meta.get("Titulo", "")
                    seccion = meta.get("Seccion", "")
                    subseccion = meta.get("Subseccion", "")
                    chunk_index = meta.get("chunk_index", 0)

                    # Crear / actualizar Documento si cambió
                    if doc_id != current_doc_id:
                        session.run(
                            """
                            MERGE (d:Document {id: $doc_id})
                            SET d.source = $source,
                                d.partido = $partido
                            """,
                            doc_id=doc_id,
                            source=source,
                            partido=partido,
                        )
                        current_doc_id = doc_id
                        prev_chunk_id = None  # Reset de secuencia para nuevo documento

                    # Crear nodo Chunk y enlazar con Document
                    session.run(
                        """
                        MATCH (d:Document {id: $doc_id})
                        MERGE (c:Chunk {id: $chunk_id})
                        SET c.text = $text,
                            c.partido = $partido,
                            c.source = $source,
                            c.titulo = $titulo,
                            c.seccion = $seccion,
                            c.subseccion = $subseccion,
                            c.chunk_index = $chunk_index,
                            c.embedding = $embedding
                        MERGE (d)-[:HAS_CHUNK]->(c)
                        """,
                        doc_id=doc_id,
                        chunk_id=chunk_id,
                        text=doc.page_content,
                        partido=partido,
                        source=source,
                        titulo=titulo,
                        seccion=seccion,
                        subseccion=subseccion,
                        chunk_index=chunk_index,
                        embedding=emb,
                    )

                    # Crear relación secuencial NEXT
                    if prev_chunk_id is not None:
                        session.run(
                            """
                            MATCH (c1:Chunk {id: $prev_id}), (c2:Chunk {id: $curr_id})
                            MERGE (c1)-[:NEXT]->(c2)
                            """,
                            prev_id=prev_chunk_id,
                            curr_id=chunk_id,
                        )
                    prev_chunk_id = chunk_id

    def similarity_search(
        self, query: str, k: int = 5, partido: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Búsqueda vectorial en Memgraph con filtrado opcional por metadatos (ej. partido).
        Devuelve los chunks más relevantes con su similitud de coseno.
        """
        if not self.embeddings:
            raise ValueError("Se requiere modelo de embeddings para similarity_search.")

        query_emb = self.embeddings.embed_query(query)

        query_cypher = f"""
        CALL vector_search.search('{self.index_name}', $k, $query_vec)
        YIELD node, similarity
        """
        if partido:
            query_cypher += " WHERE node.partido = $partido "

        query_cypher += """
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

        with self.driver.session() as session:
            results = session.run(
                query_cypher,
                k=k,
                query_vec=query_emb,
                partido=partido,
            ).data()

        return results

    def get_chunk_with_neighbors(self, chunk_id: str) -> Dict[str, Any]:
        """
        Aprovecha la estructura de grafo para obtener el chunk actual
        junto con el chunk anterior y el siguiente (GraphRAG context expansion).
        """
        cypher = """
        MATCH (c:Chunk {id: $chunk_id})
        OPTIONAL MATCH (prev:Chunk)-[:NEXT]->(c)
        OPTIONAL MATCH (c)-[:NEXT]->(next:Chunk)
        RETURN c.text AS current_text,
               c.partido AS partido,
               c.seccion AS seccion,
               prev.text AS prev_text,
               next.text AS next_text
        """
        with self.driver.session() as session:
            res = session.run(cypher, chunk_id=chunk_id).single()
            if res:
                return dict(res)
            return {}
