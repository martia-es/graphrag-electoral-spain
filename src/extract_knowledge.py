import os
import time
import argparse
import hashlib
import re
import sys
import json
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
from typing import Dict, List
from dotenv import load_dotenv
from neo4j import GraphDatabase
from langchain_anthropic import ChatAnthropic

from prompts import (
    ExtraccionPropuestas,
    AnalisisRelaciones,
    CitaContexto,
    generar_prompt_extraccion_chunk,
    generar_prompt_analisis_relaciones,
)

load_dotenv()

# 1. Configurar LLM para extracción y comparación.
MODEL_NAME = "claude-haiku-5-5"
llm = ChatAnthropic(model=MODEL_NAME, max_tokens=4096)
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
    """Selecciona fragmentos y vecinos válidos del mismo documento, sin duplicar filas."""
    query = """
    MATCH (c:Chunk)
    OPTIONAL MATCH (prev:Chunk)-[:NEXT]->(c)
    OPTIONAL MATCH (c)-[:NEXT]->(next:Chunk)
    WITH c,
         collect(DISTINCT {id: prev.id, text: prev.text, source: prev.source,
                           partido: prev.partido, indice: prev.chunk_index}) AS anteriores,
         collect(DISTINCT {id: next.id, text: next.text, source: next.source,
                           partido: next.partido, indice: next.chunk_index}) AS siguientes
    RETURN c.id AS id, c.partido AS partido, c.text AS text,
           c.seccion AS seccion, c.subseccion AS subseccion, c.source AS source,
           c.chunk_index AS indice, anteriores, siguientes
    ORDER BY c.partido, c.source, c.chunk_index, c.id
    """
    if limite is not None:
        query += " LIMIT $limite"
    rows = session.run(query, limite=limite).data()
    for row in rows:
        for nombre, paso in (("anterior", -1), ("siguiente", 1)):
            candidatos = row.pop("anteriores" if paso == -1 else "siguientes", [])
            vecino = vecino_valido(row, candidatos, paso)
            row[nombre] = vecino.get("text", "") if vecino else ""
            row[nombre + "_id"] = vecino.get("id") if vecino else None
    return rows


def vecino_valido(actual, candidatos, paso):
    """Solo usa un vecino inequívoco, secuencial y del mismo documento y partido."""
    if not actual.get("source") or actual.get("indice") is None:
        return None
    validos = {v["id"]: v for v in candidatos if v.get("id") and v.get("text")
               and v.get("source") == actual["source"] and v.get("partido") == actual.get("partido")
               and v.get("indice") == actual["indice"] + paso}
    return next(iter(validos.values())) if len(validos) == 1 else None


def normalizar_espacios(texto):
    return re.sub(r"\s+", " ", texto).strip()


def cita_verificable(cita, texto):
    """Permite variaciones de espacios, pero no paráfrasis ni citas vacías."""
    return bool(cita.strip()) and normalizar_espacios(cita) in normalizar_espacios(texto)


def validar_evidencias(prop, item):
    """Verifica cada cita en su fuente real; nunca concatena texto entre fragmentos."""
    if not cita_verificable(prop.cita, item.get("text") or ""):
        return None
    evidencia = [{"fragmento": "principal", "id": item["id"], "cita": prop.cita}]
    for cita in prop.citas_contexto:
        origen = cita.fragmento
        chunk_id = item.get(origen + "_id")
        if not chunk_id or not cita_verificable(cita.texto, item.get(origen) or ""):
            return None
        evidencia.append({"fragmento": origen, "id": chunk_id, "cita": cita.texto})
    return evidencia


def recuperar_cita_entre_fragmentos(prop, item):
    """Divide una cita literal que cruza una frontera, solo si es inequívoca."""
    if validar_evidencias(prop, item) is not None:
        return prop
    principal = normalizar_espacios(item.get("text") or "")
    cita = normalizar_espacios(prop.cita)
    candidatos = []
    for lado in ("anterior", "siguiente"):
        vecino = normalizar_espacios(item.get(lado) or "")
        if not vecino or not principal or not item.get(lado + "_id"):
            continue
        primero, segundo = (vecino, principal) if lado == "anterior" else (principal, vecino)
        # Los fragmentos pueden solaparse; conservar el mayor solapamiento literal.
        solape = next((n for n in range(min(len(primero), len(segundo)), 0, -1)
                       if primero.endswith(segundo[:n])), 0)
        unido = primero + ("" if solape else " ") + segundo[solape:]
        inicio = unido.find(cita)
        if inicio < 0 or unido.find(cita, inicio + 1) >= 0:
            continue
        fin = inicio + len(cita)
        inicio_segundo = len(primero) - solape if solape else len(primero) + 1
        parte_primero = unido[inicio:min(fin, len(primero))].strip()
        parte_segundo = unido[max(inicio, inicio_segundo):fin].strip()
        if not parte_primero or not parte_segundo or inicio >= inicio_segundo or fin <= len(primero):
            continue
        cita_principal, cita_vecino = ((parte_segundo, parte_primero) if lado == "anterior"
                                       else (parte_primero, parte_segundo))
        contextos = list(prop.citas_contexto)
        contextos.append(CitaContexto(fragmento=lado, texto=cita_vecino))
        corregida = prop.model_copy(update={"cita": cita_principal, "citas_contexto": contextos})
        if validar_evidencias(corregida, item) is not None:
            candidatos.append(corregida)
    return candidatos[0] if len(candidatos) == 1 else prop


def id_propuesta(partido, chunk_id, cita, accion):
    clave = "\x1f".join(normalizar_espacios(str(x)).casefold() for x in (partido, chunk_id, cita, accion))
    return "prop_" + hashlib.sha256(clave.encode("utf-8")).hexdigest()[:24]


def normalizar_tema(tema):
    temas = [*TOPICOS_CONFIG, "Otros"]
    return next((t for t in temas if t.casefold() == tema.strip().casefold()), "Otros")


def espera_limite(error):
    """Tiempo indicado por el proveedor para recuperar cuota, o un minuto si no consta."""
    if getattr(error, "status_code", None) != 429:
        return None
    headers = getattr(getattr(error, "response", None), "headers", {})
    try:
        if headers.get("retry-after"):
            return max(1, float(headers["retry-after"]) + 1)
    except (ValueError, TypeError):
        pass
    coincidencia = re.search(r"try again in\s+(?:(\d+)h)?(?:(\d+)m)?(?:(\d+(?:\.\d+)?)s)?", str(error), re.I)
    if not coincidencia or not any(coincidencia.groups()):
        return 60
    horas, minutos, segundos = coincidencia.groups()
    return max(1, int(horas or 0) * 3600 + int(minutos or 0) * 60 + float(segundos or 0) + 1)


def mostrar_progreso(fase, completados, total, detalle=""):
    porcentaje = 100.0 * completados / total if total else 0.0
    print(f"[{fase}] {porcentaje:.1f}% ({completados}/{total}){': ' + detalle if detalle else ''}", flush=True)


def extraer_propuestas(session, chunks: List[Dict], estado=None):
    """Ejecuta el LLM para extraer propuestas, temas y entidades de cada chunk seleccionado."""
    print(f"\n--- Extrayendo propuestas de {len(chunks)} fragmentos ---")
    propuesta_counter = 0
    afirmacion_counter = 0
    procesados = Counter()
    fallidos = []
    vacios = 0
    rechazadas = 0
    completados = set()
    if estado and Path(estado).exists():
        with open(estado, encoding="utf-8") as archivo:
            completados = {linea.strip() for linea in archivo if linea.strip()}
    reanudados = 0
    ya_completados = sum(
        1 for item in chunks if item.get("id") and item.get("partido") and (item.get("text") or "").strip()
        and hashlib.sha256(json.dumps([item["id"], item["partido"], item["text"]], ensure_ascii=False).encode()).hexdigest() in completados
    )
    mostrar_progreso("Extracción", ya_completados, len(chunks), f"{ya_completados} recuperados del progreso")

    for i, item in enumerate(chunks):
        texto = item.get("text") or ""
        partido = item.get("partido")
        chunk_id = item.get("id")

        if not chunk_id or not partido:
            fallidos.append((chunk_id, partido, "faltan id o partido"))
            continue
        if not texto.strip():
            vacios += 1
            mostrar_progreso("Extracción", ya_completados + sum(procesados.values()) + vacios, len(chunks), "fragmento vacío")
            continue

        clave = hashlib.sha256(json.dumps([chunk_id, partido, texto], ensure_ascii=False).encode()).hexdigest()
        if clave in completados:
            reanudados += 1
            continue

        prompt = generar_prompt_extraccion_chunk(partido, texto, item.get("anterior") or "", item.get("siguiente") or "")
        try:
            intento = 0
            while True:
                try:
                    res = extractor_llm.invoke(prompt)
                    break
                except Exception as error:
                    espera = espera_limite(error)
                    if espera is not None:
                        print(f"  Límite del proveedor: esperando {espera:.0f} segundos antes de reintentar {chunk_id}.", flush=True)
                        time.sleep(espera)
                        continue
                    intento += 1
                    if intento >= 3:
                        raise
                    time.sleep(2 ** (intento - 1))
            errores_fragmento = 0
            for prop in res.propuestas:
                prop = recuperar_cita_entre_fragmentos(prop, item)
                evidencias = validar_evidencias(prop, item)
                if not prop.texto.strip() or (prop.tipo_afirmacion == "compromiso" and not prop.accion.strip()) or evidencias is None:
                    print(f"  Cita no verificable en {chunk_id}; propuesta descartada.")
                    rechazadas += 1
                    errores_fragmento += 1
                    continue
                prop_id = id_propuesta(partido, chunk_id, prop.cita, prop.accion or prop.texto)
                tema = normalizar_tema(prop.tema)
                label = "Propuesta" if prop.tipo_afirmacion == "compromiso" else "Afirmacion"
                relacion = "PROPONE" if label == "Propuesta" else "EXPRESA"

                session.run(
                    f"""
                    MATCH (chunk:Chunk {{id: $chunk_id}})
                    MERGE (partido:Partido {{nombre: $partido}})
                    MERGE (tema:Tema {{nombre: $tema}})
                    MERGE (p:{label} {{id: $prop_id}})
                    SET p.texto = $texto, p.partido = $partido,
                        p.cita = $cita, p.accion = $accion, p.objetivo = $objetivo,
                        p.destinatarios = $destinatarios, p.instrumento = $instrumento,
                        p.ambito_territorial = $ambito_territorial, p.plazo = $plazo,
                        p.cuantia = $cuantia, p.version_extraccion = '3',
                        p.modelo_extraccion = $modelo_extraccion,
                        p.tipo_afirmacion = $tipo_afirmacion, p.evidencias_json = $evidencias_json,
                        p.contexto_anterior_id = $contexto_anterior_id,
                        p.contexto_siguiente_id = $contexto_siguiente_id
                    MERGE (partido)-[:{relacion}]->(p)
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
                    modelo_extraccion=MODEL_NAME,
                    contexto_anterior_id=item.get("anterior_id"),
                    contexto_siguiente_id=item.get("siguiente_id"),
                    tipo_afirmacion=prop.tipo_afirmacion,
                    evidencias_json=json.dumps(evidencias, ensure_ascii=False),
                )
                if label == "Propuesta":
                    propuesta_counter += 1
                else:
                    afirmacion_counter += 1

                for evidencia in evidencias[1:]:
                    session.run(f"""
                        MATCH (p:{label} {{id: $prop_id}}), (c:Chunk {{id: $evidencia_id}})
                        MERGE (p)-[r:CITA_CONTEXTO {{fragmento: $fragmento, cita: $cita}}]->(c)
                    """, prop_id=prop_id, evidencia_id=evidencia["id"],
                        fragmento=evidencia["fragmento"], cita=evidencia["cita"])

                for ent in prop.entidades:
                    ent_clean = ent.strip()
                    if 2 < len(ent_clean) < 80 and ent_clean.casefold() != tema.casefold():
                        session.run(
                            f"""
                            MATCH (p:{label} {{id: $prop_id}})
                            MERGE (e:Entidad {{nombre: $entidad}})
                            MERGE (p)-[:MENCIONA]->(e)
                            """,
                            prop_id=prop_id,
                            entidad=ent_clean,
                        )

            print(f"[{i+1}/{len(chunks)}] {partido} ({chunk_id}): {len(res.propuestas)} candidatas.")
            # Las citas no verificables ya se contabilizan en `rechazadas`; reintentar el fragmento no las arregla.
            if estado:
                Path(estado).parent.mkdir(parents=True, exist_ok=True)
                with open(estado, "a", encoding="utf-8") as archivo:
                    archivo.write(clave + "\n")
                    archivo.flush()
                    os.fsync(archivo.fileno())
            procesados[partido] += 1
            mostrar_progreso("Extracción", ya_completados + sum(procesados.values()) + vacios, len(chunks), f"{partido}; {len(fallidos)} pendientes por errores")
            time.sleep(0.3)  # Evitar rate limits de TPM
        except Exception as e:
            fallidos.append((chunk_id, partido, f"{type(e).__name__}: {e}"))
            print(f"[{i+1}/{len(chunks)}] Error en {partido}, fragmento {chunk_id}: {e}")
            mostrar_progreso("Extracción", ya_completados + sum(procesados.values()) + vacios, len(chunks), f"{len(fallidos)} fragmentos pendientes por errores")
            time.sleep(1.0)

    print(f"\nCobertura: {len(chunks)} fragmentos seleccionados; {sum(procesados.values())} procesados, "
          f"{reanudados} ya procesados, {vacios} vacíos, {len(fallidos)} fallidos; {rechazadas} candidatas descartadas.")
    for partido, cantidad in sorted(procesados.items()):
        print(f"  {partido}: {cantidad} fragmentos procesados")
    for chunk_id, partido, error in fallidos:
        print(f"  FALLIDO {partido} / {chunk_id}: {error}")
    print(f"Compromisos guardados: {propuesta_counter}; otras afirmaciones: {afirmacion_counter}.")
    return {"seleccionados": len(chunks), "procesados": dict(procesados), "vacios": vacios,
            "fallidos": fallidos, "rechazadas": rechazadas, "propuestas": propuesta_counter,
            "afirmaciones": afirmacion_counter,
            "reanudados": reanudados}


def construir_lotes_relaciones(propuestas, tema):
    """Prioriza pares de partidos distintos con concepto y vocabulario compartidos."""
    conceptos = defaultdict(list)
    stop = set("a al con de del el en es la las lo los más o para por que se su un una y sus como también".split())
    def palabras(p):
        return {w for w in re.findall(r"[^\W\d_]+", p["texto"].casefold()) if len(w) > 3 and w not in stop}
    for p in propuestas:
        for entidad in set(p.get("entidades") or []):
            if entidad and entidad.strip().casefold() != tema.casefold():
                conceptos[entidad.strip().casefold()].append(p)
    candidatos = {}
    for entidad, miembros in sorted(conceptos.items()):
        for a, b in combinations(miembros, 2):
            if a["partido"] == b["partido"] or a["id"] == b["id"]:
                continue
            wa, wb = palabras(a), palabras(b)
            comunes = wa & wb
            if len(comunes) < 2:
                continue
            score = len(comunes) / max(1, len(wa | wb))
            ids = tuple(sorted((a["id"], b["id"])))
            if ids not in candidatos or score > candidatos[ids][0]:
                candidatos[ids] = (score, entidad, [a, b])
    return [(entidad, lote) for _, entidad, lote in sorted(candidatos.values(), key=lambda x: (-x[0], x[1], x[2][0]["id"], x[2][1]["id"]))]


def clave_lote_relaciones(tema, lote):
    return hashlib.sha256(json.dumps([tema, sorted(p["id"] for p in lote)], ensure_ascii=False).encode()).hexdigest()


def generar_relaciones_interpartidistas(session, tema_filtro=None, max_lotes=30, estado=None):
    """Analiza una muestra acotada de candidatos agrupados por entidad compartida."""
    print("\n--- Analizando choques y coincidencias entre partidos por cada tema ---")

    temas = session.run("MATCH (t:Tema) RETURN t.nombre AS nombre;").data()
    relaciones_totales = 0
    errores = 0
    ruta_estado = Path(f"{estado}.relaciones") if estado else None
    lotes_hechos = set()
    if ruta_estado and ruta_estado.exists():
        lotes_hechos = {linea.strip() for linea in ruta_estado.read_text(encoding="utf-8").splitlines() if linea.strip()}
    temas_procesables = [t for t in temas if not tema_filtro or t["nombre"].casefold() == tema_filtro.casefold()]
    mostrar_progreso("Relaciones: temas", 0, len(temas_procesables))

    for indice_tema, t in enumerate(temas_procesables, 1):
        nombre_tema = t["nombre"]
        if tema_filtro and nombre_tema.casefold() != tema_filtro.casefold():
            continue
        query_props = """
        MATCH (partido:Partido)-[:PROPONE]->(pr:Propuesta)-[:SOBRE_TEMA]->(t:Tema {nombre: $tema})
        OPTIONAL MATCH (pr)-[:MENCIONA]->(e:Entidad)
        RETURN pr.id AS id, pr.texto AS texto, pr.cita AS cita, partido.nombre AS partido,
               collect(DISTINCT e.nombre) AS entidades;
        """
        props = session.run(query_props, tema=nombre_tema).data()
        partidos_en_tema = set(p["partido"] for p in props)

        # Solo comparar si hay al menos 2 partidos distintos en este tema
        if len(partidos_en_tema) < 2 or len(props) < 2:
            mostrar_progreso("Relaciones: temas", indice_tema, len(temas_procesables), f"{nombre_tema}: sin partidos suficientes")
            continue

        lotes = construir_lotes_relaciones(props, nombre_tema)
        seleccionados = lotes if max_lotes == 0 else lotes[:max_lotes]
        print(f"Tema '{nombre_tema}': {len(props)} propuestas, {len(lotes)} pares candidatos; se analizarán {len(seleccionados)}.")
        for indice_lote, (entidad, lote) in enumerate(seleccionados, 1):
          clave_lote = clave_lote_relaciones(nombre_tema, lote)
          if clave_lote in lotes_hechos:
              continue
          formato_lista = "\n".join(
              f"- [ID: '{p['id']}', Partido: '{p['partido']}']: {p['texto']} | Cita: {p.get('cita') or 'No disponible'}"
              for p in lote
          )
          candidatos = {p["id"]: p for p in lote}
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
                    SET r.motivo = CASE WHEN r.revision_asistente IS NULL THEN $motivo ELSE r.motivo END,
                        r.origen = CASE WHEN r.revision_asistente IS NULL THEN 'llm' ELSE r.origen END,
                        r.estado = CASE WHEN r.revision_asistente IS NULL THEN 'pendiente_revision' ELSE r.estado END,
                        r.modelo = CASE WHEN r.revision_asistente IS NULL THEN $modelo ELSE r.modelo END
                    """,
                    id_a=id_a,
                    id_b=id_b,
                    motivo=rel.motivo,
                    modelo=MODEL_NAME,
                )
                relaciones_totales += 1

            print(f"✓ {nombre_tema} / {entidad}: {len(analisis.relaciones)} relaciones candidatas.")
            if ruta_estado:
                with open(ruta_estado, "a", encoding="utf-8") as archivo:
                    archivo.write(clave_lote + "\n")
                    archivo.flush()
                    os.fsync(archivo.fileno())
            time.sleep(0.4)
          except Exception as e:
            errores += 1
            print(f"Error analizando {nombre_tema} / {entidad}: {e}")
          mostrar_progreso(f"Relaciones: {nombre_tema}", indice_lote, len(seleccionados), f"{errores} errores")

        mostrar_progreso("Relaciones: temas", indice_tema, len(temas_procesables), nombre_tema)

    print(f"\n✓ Fase de relaciones completada: {relaciones_totales} relaciones identificadas; revisión humana pendiente.")
    return {"relaciones": relaciones_totales, "errores": errores}


def ejecutar_pipeline_semantico(limite=None, relaciones=False, estado=None, max_lotes=30):
    with driver.session() as session:
        for p in PARTIDOS:
            session.run("MERGE (:Partido {nombre: $nombre})", nombre=p)
        chunks = seleccionar_chunks_equilibrados(session, limite)
        if not chunks:
            raise RuntimeError("No hay fragmentos indexados en Memgraph.")
        resultado = extraer_propuestas(session, chunks, estado=estado)
        if relaciones and not resultado["fallidos"]:
            resultado["relaciones"] = generar_relaciones_interpartidistas(session, max_lotes=max_lotes, estado=estado)
        return resultado


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrae propuestas con evidencia sin borrar el grafo existente.")
    parser.add_argument("--limite", type=int, help="Número máximo de fragmentos (piloto).")
    parser.add_argument("--relaciones", action="store_true", help="Ejecutar también el análisis comparativo experimental.")
    parser.add_argument("--estado", help="Archivo de progreso para reanudar una extracción interrumpida.")
    parser.add_argument("--solo-relaciones", action="store_true", help="Comparar propuestas ya guardadas sin volver a extraer.")
    parser.add_argument("--tema", help="Limitar el análisis de relaciones a un tema.")
    parser.add_argument("--max-lotes", type=int, default=30, help="Máximo de pares por tema (0: todos los candidatos; por defecto: 30).")
    args = parser.parse_args()
    if args.limite is not None and args.limite < 1:
        parser.error("--limite debe ser positivo")
    if args.max_lotes < 0:
        parser.error("--max-lotes debe ser mayor o igual que cero")
    try:
        if args.solo_relaciones:
            with driver.session() as session:
                relacion_resultado = generar_relaciones_interpartidistas(session, tema_filtro=args.tema, max_lotes=args.max_lotes, estado=args.estado)
            resultado = {"fallidos": [], "relaciones": relacion_resultado}
        else:
            resultado = ejecutar_pipeline_semantico(limite=args.limite, relaciones=args.relaciones, estado=args.estado, max_lotes=args.max_lotes)
    finally:
        driver.close()
    if resultado["fallidos"]:
        sys.exit("Extracción incompleta: revise los fragmentos fallidos y vuelva a ejecutar.")
    if resultado.get("relaciones", {}).get("errores"):
        sys.exit("Análisis de relaciones incompleto: revise los errores y vuelva a ejecutar.")
