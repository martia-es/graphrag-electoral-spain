import os
import time
import argparse
import hashlib
import re
import sys
import json
from pathlib import Path
from collections import Counter
from typing import Dict, List
from dotenv import load_dotenv
from neo4j import GraphDatabase
from langchain_groq import ChatGroq

from prompts import (
    ExtraccionPropuestas,
    AnalisisRelaciones,
    generar_prompt_extraccion_chunk,
    generar_prompt_analisis_relaciones,
)

load_dotenv()

# 1. Configurar LLMs con Groq
llm = ChatGroq(model_name="openai/gpt-oss-120b", temperature=0)
extractor_llm = llm.with_structured_output(ExtraccionPropuestas)
analyzer_llm = llm.with_structured_output(AnalisisRelaciones)

# 2. Conectar a Memgraph
driver = GraphDatabase.driver(os.getenv("MEMGRAPH_URI", "bolt://localhost:7687"), auth=("", ""))

PARTIDOS = ["PP", "PSOE", "VOX", "Sumar", "Podemos", "Frente Amplio"]

TOPICOS_CONFIG = {
    "Vivienda": ["vivienda", "alquiler", "hipoteca", "desahucio", "suelo", "inmobiliari"],
    "Sanidad": ["sanidad", "salud", "médic", "hospital", "atención primaria", "salud mental", "listas de espera"],
    "Educación": ["educación", "escuela", "colegio", "universidad", "formación profesional", "docente", "becas"],
    "Fiscalidad": ["impuesto", "fiscal", "irpf", "iva", "sociedades", "tribut", "cuota"],
    "Empleo": ["empleo", "trabajo", "laboral", "salario", "smi", "contrato", "jornada"],
    "Pensiones": ["pensión", "pensiones", "jubilación", "seguridad social", "pensionistas"],
    "Medio Ambiente": ["clima", "renovable", "energía eléctrica", "agua", "sequía", "ecológic", "emisiones"],
    "Seguridad": ["seguridad", "policía", "delito", "justicia", "frontera", "guardia civil"],
}


def reiniciar_capa_semantica(session):
    """Borra únicamente las propuestas, temas, entidades y relaciones semánticas previas."""
    print("Limpiando capa semántica previa en Memgraph...")
    session.run("MATCH (n) WHERE n:Propuesta OR n:Tema OR n:Entidad DETACH DELETE n;")
    
    # Crear / asegurar índices
    session.run("CREATE INDEX ON :Partido(nombre);")
    session.run("CREATE INDEX ON :Tema(nombre);")
    session.run("CREATE INDEX ON :Propuesta(id);")
    session.run("CREATE INDEX ON :Entidad(nombre);")

    for p in PARTIDOS:
        session.run("MERGE (:Partido {nombre: $nombre});", nombre=p)
    print("✓ Índices y partidos listos.")


def seleccionar_chunks_equilibrados(session, limite=None) -> List[Dict]:
    """Selecciona todos los fragmentos en orden estable; límite opcional para pilotos."""
    query = """
    MATCH (c:Chunk)
    RETURN c.id AS id, c.partido AS partido, c.text AS text,
           c.seccion AS seccion, c.subseccion AS subseccion, c.source AS source
    ORDER BY c.partido, c.source, c.chunk_index, c.id
    """
    if limite is not None:
        query += " LIMIT $limite"
    return session.run(query, limite=limite).data()


def normalizar_espacios(texto):
    return re.sub(r"\s+", " ", texto).strip()


def cita_verificable(cita, texto):
    """Permite variaciones de espacios, pero no paráfrasis ni citas vacías."""
    return bool(cita.strip()) and normalizar_espacios(cita) in normalizar_espacios(texto)


def id_propuesta(partido, chunk_id, cita, accion):
    clave = "\x1f".join(normalizar_espacios(str(x)).casefold() for x in (partido, chunk_id, cita, accion))
    return "prop_" + hashlib.sha256(clave.encode("utf-8")).hexdigest()[:24]


def normalizar_tema(tema):
    temas = [*TOPICOS_CONFIG, "Otros"]
    return next((t for t in temas if t.casefold() == tema.strip().casefold()), "Otros")


def espera_limite(error):
    """Tiempo indicado por Groq para recuperar cuota, o un minuto si no consta."""
    if getattr(error, "status_code", None) != 429:
        return None
    coincidencia = re.search(r"try again in\s+(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?", str(error), re.I)
    if not coincidencia or not any(coincidencia.groups()):
        return 60
    horas, minutos, segundos = coincidencia.groups()
    return max(1, int(horas or 0) * 3600 + int(minutos or 0) * 60 + float(segundos or 0) + 1)


def extraer_propuestas(session, chunks: List[Dict], estado=None):
    """Ejecuta el LLM para extraer propuestas, temas y entidades de cada chunk seleccionado."""
    print(f"\n--- Extrayendo propuestas de {len(chunks)} fragmentos ---")
    propuesta_counter = 0
    procesados = Counter()
    fallidos = []
    vacios = 0
    rechazadas = 0
    completados = set()
    if estado and Path(estado).exists():
        with open(estado, encoding="utf-8") as archivo:
            completados = {linea.strip() for linea in archivo if linea.strip()}
    reanudados = 0

    for i, item in enumerate(chunks):
        texto = item.get("text") or ""
        partido = item.get("partido")
        chunk_id = item.get("id")

        if not chunk_id or not partido:
            fallidos.append((chunk_id, partido, "faltan id o partido"))
            continue
        if not texto.strip():
            vacios += 1
            continue

        clave = hashlib.sha256(json.dumps([chunk_id, partido, texto], ensure_ascii=False).encode()).hexdigest()
        if clave in completados:
            reanudados += 1
            continue

        prompt = generar_prompt_extraccion_chunk(partido, texto)
        try:
            intento = 0
            while True:
                try:
                    res = extractor_llm.invoke(prompt)
                    break
                except Exception as error:
                    espera = espera_limite(error)
                    if espera is not None:
                        print(f"  Límite de Groq: esperando {espera:.0f} segundos antes de reintentar {chunk_id}.", flush=True)
                        time.sleep(espera)
                        continue
                    intento += 1
                    if intento >= 3:
                        raise
                    time.sleep(2 ** (intento - 1))
            for prop in res.propuestas:
                if not prop.texto.strip() or not prop.accion.strip() or not cita_verificable(prop.cita, texto):
                    print(f"  Cita no verificable en {chunk_id}; propuesta descartada.")
                    rechazadas += 1
                    continue
                prop_id = id_propuesta(partido, chunk_id, prop.cita, prop.accion)
                tema = normalizar_tema(prop.tema)

                session.run(
                    """
                    MATCH (chunk:Chunk {id: $chunk_id})
                    MERGE (partido:Partido {nombre: $partido})
                    MERGE (tema:Tema {nombre: $tema})
                    MERGE (p:Propuesta {id: $prop_id})
                    SET p.texto = $texto, p.partido = $partido,
                        p.cita = $cita, p.accion = $accion, p.objetivo = $objetivo,
                        p.destinatarios = $destinatarios, p.instrumento = $instrumento,
                        p.ambito_territorial = $ambito_territorial, p.plazo = $plazo,
                        p.cuantia = $cuantia, p.version_extraccion = '2'
                    MERGE (partido)-[:PROPONE]->(p)
                    MERGE (p)-[:SOBRE_TEMA]->(tema)
                    MERGE (p)-[:EXTRAIDA_DE]->(chunk)
                    """,
                    partido=partido,
                    chunk_id=chunk_id,
                    tema=tema,
                    prop_id=prop_id,
                    texto=prop.texto,
                    cita=prop.cita, accion=prop.accion, objetivo=prop.objetivo,
                    destinatarios=prop.destinatarios, instrumento=prop.instrumento,
                    ambito_territorial=prop.ambito_territorial, plazo=prop.plazo,
                    cuantia=prop.cuantia,
                )
                propuesta_counter += 1

                for ent in prop.entidades:
                    ent_clean = ent.strip()
                    if 2 < len(ent_clean) < 80 and ent_clean.casefold() != tema.casefold():
                        session.run(
                            """
                            MATCH (p:Propuesta {id: $prop_id})
                            MERGE (e:Entidad {nombre: $entidad})
                            MERGE (p)-[:MENCIONA]->(e)
                            """,
                            prop_id=prop_id,
                            entidad=ent_clean,
                        )

            print(f"[{i+1}/{len(chunks)}] {partido} ({chunk_id}): {len(res.propuestas)} candidatas.")
            procesados[partido] += 1
            if estado:
                Path(estado).parent.mkdir(parents=True, exist_ok=True)
                with open(estado, "a", encoding="utf-8") as archivo:
                    archivo.write(clave + "\n")
            time.sleep(0.3)  # Evitar rate limits de TPM
        except Exception as e:
            fallidos.append((chunk_id, partido, f"{type(e).__name__}: {e}"))
            print(f"[{i+1}/{len(chunks)}] Error en {partido}, fragmento {chunk_id}: {e}")
            time.sleep(1.0)

    print(f"\nCobertura: {len(chunks)} fragmentos seleccionados; {sum(procesados.values())} procesados, "
          f"{reanudados} ya procesados, {vacios} vacíos, {len(fallidos)} fallidos; {rechazadas} candidatas descartadas.")
    for partido, cantidad in sorted(procesados.items()):
        print(f"  {partido}: {cantidad} fragmentos procesados")
    for chunk_id, partido, error in fallidos:
        print(f"  FALLIDO {partido} / {chunk_id}: {error}")
    print(f"Propuestas guardadas: {propuesta_counter}.")
    return {"seleccionados": len(chunks), "procesados": dict(procesados), "vacios": vacios,
            "fallidos": fallidos, "rechazadas": rechazadas, "propuestas": propuesta_counter,
            "reanudados": reanudados}


def generar_relaciones_interpartidistas(session):
    """Detecta contradicciones (OPUESTA_A) y coincidencias (COINCIDE_CON) entre partidos."""
    print("\n--- Analizando choques y coincidencias entre partidos por cada tema ---")

    temas = session.run("MATCH (t:Tema) RETURN t.nombre AS nombre;").data()
    relaciones_totales = 0

    for t in temas:
        nombre_tema = t["nombre"]
        query_props = """
        MATCH (partido:Partido)-[:PROPONE]->(pr:Propuesta)-[:SOBRE_TEMA]->(t:Tema {nombre: $tema})
        RETURN pr.id AS id, pr.texto AS texto, partido.nombre AS partido;
        """
        props = session.run(query_props, tema=nombre_tema).data()
        partidos_en_tema = set(p["partido"] for p in props)

        # Solo comparar si hay al menos 2 partidos distintos en este tema
        if len(partidos_en_tema) < 2 or len(props) < 2:
            continue

        formato_lista = "\n".join(
            [f"- [ID: '{p['id']}', Partido: '{p['partido']}']: {p['texto']}" for p in props[:15]]
        )
        candidatos = {p["id"]: p for p in props[:15]}
        if len(props) > 15:
            print(f"  Aviso: solo se comparan 15 de {len(props)} propuestas de {nombre_tema}.")

        prompt = generar_prompt_analisis_relaciones(nombre_tema, formato_lista)
        try:
            analisis = analyzer_llm.invoke(prompt)
            for rel in analisis.relaciones:
                a, b = candidatos.get(rel.prop_a_id), candidatos.get(rel.prop_b_id)
                if not a or not b or a["partido"] == b["partido"] or not rel.motivo.strip():
                    continue
                id_a, id_b = sorted((rel.prop_a_id, rel.prop_b_id))
                session.run(
                    f"""
                    MATCH (a:Propuesta {{id: $id_a}}), (b:Propuesta {{id: $id_b}})
                    WHERE a.partido <> b.partido
                    MERGE (a)-[r:{rel.tipo}]->(b)
                    SET r.motivo = $motivo, r.origen = 'llm', r.estado = 'pendiente_revision'
                    """,
                    id_a=id_a,
                    id_b=id_b,
                    motivo=rel.motivo,
                )
                relaciones_totales += 1

            print(f"✓ Tema '{nombre_tema}': {len(analisis.relaciones)} relaciones ideológicas generadas.")
            time.sleep(0.4)
        except Exception as e:
            print(f"Error analizando relaciones para el tema {nombre_tema}: {e}")

    print(f"\n✓ Fase de relaciones ideológicas completada: {relaciones_totales} aristas generadas.")


def ejecutar_pipeline_semantico(limite=None, relaciones=False, estado=None):
    with driver.session() as session:
        for p in PARTIDOS:
            session.run("MERGE (:Partido {nombre: $nombre})", nombre=p)
        chunks = seleccionar_chunks_equilibrados(session, limite)
        resultado = extraer_propuestas(session, chunks, estado=estado)
        if relaciones and not resultado["fallidos"]:
            generar_relaciones_interpartidistas(session)
        return resultado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrae propuestas con evidencia sin borrar el grafo existente.")
    parser.add_argument("--limite", type=int, help="Número máximo de fragmentos (piloto).")
    parser.add_argument("--relaciones", action="store_true", help="Ejecutar también el análisis comparativo experimental.")
    parser.add_argument("--estado", help="Archivo de progreso para reanudar una extracción interrumpida.")
    args = parser.parse_args()
    if args.limite is not None and args.limite < 1:
        parser.error("--limite debe ser positivo")
    try:
        resultado = ejecutar_pipeline_semantico(limite=args.limite, relaciones=args.relaciones, estado=args.estado)
    finally:
        driver.close()
    if resultado["fallidos"]:
        sys.exit("Extracción incompleta: revise los fragmentos fallidos y vuelva a ejecutar.")
