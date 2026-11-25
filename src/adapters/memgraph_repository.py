"""
Adapter: MemgraphGraphRepository

Implementación del GraphRepository contra Memgraph/Neo4j.
Encapsula toda la lógica Cypher y el driver de base de datos.
"""
from __future__ import annotations

from typing import List, Optional

from neo4j import GraphDatabase

from domain.model import Chunk, Propuesta, RelacionPropuestas
from domain.ports.graph_repository import GraphRepository

PARTIDOS_DEFAULT = ["PP", "PSOE", "VOX", "Sumar", "Podemos", "Frente Amplio"]


class MemgraphGraphRepository(GraphRepository):
    """
    Implementación de GraphRepository usando Memgraph (protocolo Bolt / neo4j driver).
    Una única instancia gestiona su propia conexión.
    """

    def __init__(self, uri: str = "bolt://localhost:7687", auth: tuple = ("", "")) -> None:
        self._driver = GraphDatabase.driver(uri, auth=auth)
        self._init_schema()

    # ------------------------------------------------------------------
    # Inicialización
    # ------------------------------------------------------------------

    def _init_schema(self) -> None:
        with self._driver.session() as s:
            s.run("CREATE INDEX ON :Chunk(id);")
            s.run("CREATE INDEX ON :Document(id);")

            existing = s.run("SHOW INDEX INFO;").data()
            has_vector_idx = any(
                idx.get("index type") == "label+property_vector"
                and idx.get("label") == ":Chunk"
                and idx.get("property") == "embedding"
                for idx in existing
            )
            if not has_vector_idx:
                s.run(
                    """
                    CREATE VECTOR INDEX chunk_index ON :Chunk(embedding)
                    WITH CONFIG {
                        "dimension": 1024,
                        "capacity": 20000,
                        "metric": "cos"
                    };
                    """
                )

    # ------------------------------------------------------------------
    # Escritura
    # ------------------------------------------------------------------

    def upsert_documento(self, doc_id: str, source: str, partido: str) -> None:
        with self._driver.session() as s:
            s.run(
                """
                MERGE (d:Document {id: $doc_id})
                SET d.source = $source, d.partido = $partido
                """,
                doc_id=doc_id,
                source=source,
                partido=partido,
            )

    def upsert_chunk(self, chunk: Chunk, prev_chunk_id: Optional[str] = None) -> None:
        with self._driver.session() as s:
            s.run(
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
                doc_id=chunk.doc_id,
                chunk_id=chunk.id,
                text=chunk.text,
                partido=chunk.partido,
                source=chunk.source,
                titulo=chunk.titulo,
                seccion=chunk.seccion,
                subseccion=chunk.subseccion,
                chunk_index=chunk.chunk_index,
                embedding=chunk.embedding,
            )
            if prev_chunk_id is not None:
                s.run(
                    """
                    MATCH (c1:Chunk {id: $prev_id}), (c2:Chunk {id: $curr_id})
                    MERGE (c1)-[:NEXT]->(c2)
                    """,
                    prev_id=prev_chunk_id,
                    curr_id=chunk.id,
                )

    def ensure_partidos(self, partidos: List[str]) -> None:
        with self._driver.session() as s:
            for nombre in partidos:
                s.run("MERGE (:Partido {nombre: $nombre})", nombre=nombre)

    def reset_semantic_layer(self) -> None:
        print("Limpiando capa semántica previa en Memgraph...")
        with self._driver.session() as s:
            s.run("MATCH (n) WHERE n:Propuesta OR n:Tema OR n:Entidad DETACH DELETE n;")
            s.run("CREATE INDEX ON :Partido(nombre);")
            s.run("CREATE INDEX ON :Tema(nombre);")
            s.run("CREATE INDEX ON :Propuesta(id);")
            s.run("CREATE INDEX ON :Entidad(nombre);")
            for nombre in PARTIDOS_DEFAULT:
                s.run("MERGE (:Partido {nombre: $nombre});", nombre=nombre)
        print("✓ Índices y partidos listos.")

    def upsert_propuesta(self, propuesta: Propuesta) -> None:
        with self._driver.session() as s:
            s.run(
                """
                MATCH (chunk:Chunk {id: $chunk_id})
                MERGE (partido:Partido {nombre: $partido})
                MERGE (tema:Tema {nombre: $tema})
                MERGE (p:Propuesta {id: $prop_id})
                SET p.texto = $texto, p.partido = $partido,
                    p.cita = $cita, p.accion = $accion, p.objetivo = $objetivo,
                    p.destinatarios = $destinatarios, p.instrumento = $instrumento,
                    p.ambito_territorial = $ambito_territorial, p.plazo = $plazo,
                    p.cuantia = $cuantia, p.version_extraccion = $version
                MERGE (partido)-[:PROPONE]->(p)
                MERGE (p)-[:SOBRE_TEMA]->(tema)
                MERGE (p)-[:EXTRAIDA_DE]->(chunk)
                """,
                chunk_id=propuesta.chunk_id,
                partido=propuesta.partido,
                tema=propuesta.tema,
                prop_id=propuesta.id,
                texto=propuesta.texto,
                cita=propuesta.cita,
                accion=propuesta.accion,
                objetivo=propuesta.objetivo,
                destinatarios=propuesta.destinatarios,
                instrumento=propuesta.instrumento,
                ambito_territorial=propuesta.ambito_territorial,
                plazo=propuesta.plazo,
                cuantia=propuesta.cuantia,
                version=propuesta.version_extraccion,
            )
            for ent in propuesta.entidades:
                ent_clean = ent.strip()
                if 2 < len(ent_clean) < 80 and ent_clean.casefold() != propuesta.tema.casefold():
                    s.run(
                        """
                        MATCH (p:Propuesta {id: $prop_id})
                        MERGE (e:Entidad {nombre: $entidad})
                        MERGE (p)-[:MENCIONA]->(e)
                        """,
                        prop_id=propuesta.id,
                        entidad=ent_clean,
                    )

    def upsert_relacion(self, relacion: RelacionPropuestas) -> None:
        with self._driver.session() as s:
            s.run(
                f"""
                MATCH (a:Propuesta {{id: $id_a}}), (b:Propuesta {{id: $id_b}})
                WHERE a.partido <> b.partido
                MERGE (a)-[r:{relacion.tipo}]->(b)
                SET r.motivo = $motivo, r.origen = 'llm', r.estado = 'pendiente_revision'
                """,
                id_a=relacion.prop_a_id,
                id_b=relacion.prop_b_id,
                motivo=relacion.motivo,
            )

    # ------------------------------------------------------------------
    # Lectura
    # ------------------------------------------------------------------

    def get_all_chunks(self, limit: Optional[int] = None) -> List[dict]:
        query = """
        MATCH (c:Chunk)
        RETURN c.id AS id, c.partido AS partido, c.text AS text,
               c.seccion AS seccion, c.subseccion AS subseccion, c.source AS source
        ORDER BY c.partido, c.source, c.chunk_index, c.id
        """
        if limit is not None:
            query += " LIMIT $limit"
        with self._driver.session() as s:
            return s.run(query, limit=limit).data()

    def get_propuestas_por_tema(self, temas: List[str]) -> List[dict]:
        with self._driver.session() as s:
            return s.run(
                """
                MATCH (partido:Partido)-[:PROPONE]->(prop:Propuesta)-[:SOBRE_TEMA]->(tema:Tema)
                WHERE tema.nombre IN $temas
                OPTIONAL MATCH (prop)-[:MENCIONA]->(ent:Entidad)
                RETURN partido.nombre AS partido,
                       tema.nombre AS tema,
                       prop.id AS prop_id,
                       prop.texto AS texto,
                       collect(DISTINCT ent.nombre)[..4] AS entidades
                """,
                temas=temas,
            ).data()

    def get_relaciones_por_tema(self, temas: List[str]) -> List[dict]:
        with self._driver.session() as s:
            return s.run(
                """
                MATCH (a:Propuesta)-[r:OPUESTA_A|COINCIDE_CON]->(b:Propuesta)
                MATCH (a)-[:SOBRE_TEMA]->(t:Tema)
                WHERE t.nombre IN $temas
                RETURN a.partido AS partido_a,
                       a.texto AS texto_a,
                       type(r) AS relacion,
                       r.motivo AS motivo,
                       b.partido AS partido_b,
                       b.texto AS texto_b
                """,
                temas=temas,
            ).data()

    def get_todos_los_temas(self) -> List[dict]:
        with self._driver.session() as s:
            return s.run("MATCH (t:Tema) RETURN t.nombre AS nombre;").data()

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------

    def close(self) -> None:
        self._driver.close()
