#!/usr/bin/env python3
"""
Motor de Consultas y Comparativas Electorales sobre el Grafo de Conocimiento (GraphRAG).
Permite hacer preguntas abiertas o comparativas entre partidos utilizando las propuestas,
los temas, los choques/coincidencias y los textos originales de los PDFs.

Uso:
    python src/query_graphrag.py "Compara las propuestas de vivienda entre PP, Sumar y Podemos"
    python src/query_graphrag.py "¿Qué medidas proponen en Sanidad?"
"""

import sys
from dotenv import load_dotenv
from neo4j import GraphDatabase
from langchain_anthropic import ChatAnthropic
from prompts import PROMPT_SISTEMA_GRAPHRAG

load_dotenv()


class GraphRAGQueryEngine:
    def __init__(self, uri="bolt://localhost:7687", auth=("", "")):
        self.driver = GraphDatabase.driver(uri, auth=auth)
        self.llm = ChatAnthropic(model="claude-haiku-5-5", max_tokens=4096)

    def close(self):
        self.driver.close()

    def responder_consulta(self, pregunta: str, con_evidencia: bool = False):
        """Recupera la evidencia del grafo y sintetiza una respuesta contrastada con el LLM.

        Con `con_evidencia=True` devuelve `{"respuesta", "propuestas"}` en lugar de solo el texto.
        """
        print(f"\n🔍 Consultando el Grafo para: '{pregunta}'...")

        with self.driver.session() as session:
            # 1. Identificar temas relevantes
            temas = session.run("MATCH (t:Tema) RETURN t.nombre AS nombre;").data()
            temas_detectados = [
                t["nombre"] for t in temas if t["nombre"].lower() in pregunta.lower()
            ]

            # 2. Recuperar propuestas y relaciones del grafo
            if temas_detectados:
                query_props = """
                MATCH (partido:Partido)-[:PROPONE]->(prop:Propuesta)-[:SOBRE_TEMA]->(tema:Tema)
                WHERE tema.nombre IN $temas
                OPTIONAL MATCH (prop)-[:MENCIONA]->(ent:Entidad)
                RETURN partido.nombre AS partido,
                       tema.nombre AS tema,
                       prop.id AS prop_id,
                       prop.texto AS texto,
                       collect(DISTINCT ent.nombre)[..4] AS entidades;
                """
                props_data = session.run(query_props, temas=temas_detectados).data()

                # Choques y acuerdos en esos temas
                query_rels = """
                MATCH (a:Propuesta)-[r:OPUESTA_A|COINCIDE_CON]->(b:Propuesta)
                MATCH (a)-[:SOBRE_TEMA]->(t:Tema)
                WHERE t.nombre IN $temas AND coalesce(r.revision_asistente, '') <> 'no_sustentada'
                RETURN a.partido AS partido_a,
                       a.texto AS texto_a,
                       type(r) AS relacion,
                       r.motivo AS motivo,
                       b.partido AS partido_b,
                       b.texto AS texto_b;
                """
                rels_data = session.run(query_rels, temas=temas_detectados).data()
            else:
                # Si no se nombra un tema exacto, buscar por palabras clave en las propuestas
                query_props = """
                MATCH (partido:Partido)-[:PROPONE]->(prop:Propuesta)-[:SOBRE_TEMA]->(tema:Tema)
                WHERE any(w IN split(toLower($pregunta), ' ') WHERE size(w) > 3 AND toLower(prop.texto) CONTAINS w)
                OPTIONAL MATCH (prop)-[:MENCIONA]->(ent:Entidad)
                RETURN partido.nombre AS partido,
                       tema.nombre AS tema,
                       prop.id AS prop_id,
                       prop.texto AS texto,
                       collect(DISTINCT ent.nombre)[..4] AS entidades
                LIMIT 25;
                """
                props_data = session.run(query_props, pregunta=pregunta).data()
                rels_data = []

        if not props_data:
            msg = "No se encontraron propuestas específicas en el grafo relacionadas con la consulta."
            return {"respuesta": msg, "propuestas": []} if con_evidencia else msg

        # 3. Formatear la evidencia del Grafo
        evidencia_partidos = {}
        for p in props_data:
            partido = p["partido"]
            evidencia_partidos.setdefault(partido, []).append(
                f"- [{p['tema']}] {p['texto']} (Conceptos: {', '.join(p['entidades'])})"
            )

        bloque_propuestas = ""
        for partido, lista in evidencia_partidos.items():
            bloque_propuestas += f"\n### {partido}:\n" + "\n".join(lista) + "\n"

        bloque_relaciones = ""
        if rels_data:
            bloque_relaciones = "\n### Relaciones Ideológicas Detectadas en el Grafo:\n"
            for r in rels_data:
                signo = "⚡ CONFLICTO / OPOSICIÓN" if r["relacion"] == "OPUESTA_A" else "🤝 COINCIDENCIA / ACUERDO"
                bloque_relaciones += (
                    f"- {signo}: [{r['partido_a']}] '{r['texto_a']}' vs "
                    f"[{r['partido_b']}] '{r['texto_b']}' -> Motivo: {r['motivo']}\n"
                )

        # 4. Sintetizar con el LLM
        prompt_final = f"""
{PROMPT_SISTEMA_GRAPHRAG}

PREGUNTA DEL USUARIO:
"{pregunta}"

EVIDENCIA ESTRUCTURADA DEL GRAFO DE CONOCIMIENTO:
{bloque_propuestas}
{bloque_relaciones}

INSTRUCCIONES DE RESPUESTA:
- Realiza una síntesis estructurada y rigurosa.
- Destaca primero los consensos o coincidencias (si existen).
- Luego contrasta las discrepancias o modelos enfrentados entre los partidos.
- Detalla las medidas clave de cada partido citando sus propuestas exactas.
"""
        respuesta = self.llm.invoke(prompt_final)
        if con_evidencia:
            return {"respuesta": respuesta.content, "propuestas": props_data}
        return respuesta.content


if __name__ == "__main__":
    consulta = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "¿Qué medidas proponen en materia de vivienda y en qué chocan los partidos?"
    )
    engine = GraphRAGQueryEngine()
    resultado = engine.responder_consulta(consulta)
    print("\n" + "=" * 60)
    print("📊 INFORME COMPARATIVO GENERADO POR GRAPHRAG:")
    print("=" * 60)
    print(resultado)
    engine.close()
