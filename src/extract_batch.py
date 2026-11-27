"""Preparar, enviar y recuperar lotes de extracción sin repetir fragmentos completados."""
import argparse
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from groq import Groq

import extract_knowledge as pipeline
from prompts import ExtraccionPropuestas, generar_prompt_extraccion_chunk

ESTADO = Path("cache/regeneracion-20261125.progreso")
DIRECTORIO = Path("cache/batches")


def clave_chunk(chunk):
    datos = [chunk["id"], chunk["partido"], chunk["text"]]
    return hashlib.sha256(json.dumps(datos, ensure_ascii=False).encode()).hexdigest()


def pendientes(chunks, estado):
    completados = set(estado.read_text(encoding="utf-8").splitlines()) if estado.exists() else set()
    return [c for c in chunks if c.get("id") and c.get("partido") and (c.get("text") or "").strip()
            and clave_chunk(c) not in completados]


def solicitud(chunk):
    return {
        "custom_id": clave_chunk(chunk), "method": "POST", "url": "/v1/chat/completions",
        "body": {"model": "openai/gpt-oss-120b", "temperature": 0,
                 "messages": [{"role": "user", "content": generar_prompt_extraccion_chunk(
                     chunk["partido"], chunk["text"], chunk.get("anterior") or "", chunk.get("siguiente") or "")}],
                 "response_format": {"type": "json_schema", "json_schema": {
                     "name": "extraccion_propuestas", "schema": ExtraccionPropuestas.model_json_schema(), "strict": False}}},
    }


def enviar(args):
    DIRECTORIO.mkdir(parents=True, exist_ok=True)
    with pipeline.driver.session() as session:
        chunks = pendientes(pipeline.seleccionar_chunks_equilibrados(session), args.estado)
    if args.partido:
        chunks = [c for c in chunks if c["partido"] == args.partido]
    if args.contiene:
        chunks = [c for c in chunks if args.contiene.casefold() in c["text"].casefold()]
    chunks = chunks[:args.limite]
    if not chunks:
        raise SystemExit("No hay fragmentos pendientes que coincidan.")
    manifest = DIRECTORIO / (args.nombre + ".manifest.json")
    requests = DIRECTORIO / (args.nombre + ".jsonl")
    info = DIRECTORIO / (args.nombre + ".job.json")
    if any(p.exists() for p in (manifest, requests, info)):
        raise SystemExit("Ya existe ese nombre de lote; usa otro para evitar duplicados.")
    manifest.write_text(json.dumps({clave_chunk(c): c for c in chunks}, ensure_ascii=False, indent=2), encoding="utf-8")
    requests.write_text("".join(json.dumps(solicitud(c), ensure_ascii=False) + "\n" for c in chunks), encoding="utf-8")
    client = Groq()
    with requests.open("rb") as f:
        uploaded = client.files.create(file=(requests.name, f, "application/jsonl"), purpose="batch")
    # Conservar el identificador del fichero incluso si falla la creación del trabajo.
    info.write_text(json.dumps({"file_id": uploaded.id, "manifest": str(manifest), "estado": str(args.estado)}, indent=2), encoding="utf-8")
    batch = client.batches.create(input_file_id=uploaded.id, endpoint="/v1/chat/completions", completion_window="24h")
    info.write_text(json.dumps({"file_id": uploaded.id, "batch_id": batch.id, "manifest": str(manifest), "estado": str(args.estado)}, indent=2), encoding="utf-8")
    print(f"Lote {batch.id}: {len(chunks)} fragmentos enviados. Información: {info}")


def revisar(args):
    info = json.loads(args.job.read_text(encoding="utf-8"))
    client = Groq()
    batch = client.batches.retrieve(info["batch_id"])
    print(f"Estado: {batch.status}; peticiones: {batch.request_counts}")
    if not args.importar:
        return
    if batch.status not in {"completed", "expired", "cancelled", "failed"}:
        raise SystemExit("El lote aún no ha terminado; no se importó nada.")
    if not batch.output_file_id:
        raise SystemExit("El lote no tiene resultados para importar.")
    manifest = json.loads(Path(info["manifest"]).read_text(encoding="utf-8"))
    texto = client.files.content(batch.output_file_id).text
    salida = args.job.with_suffix(".output.jsonl")
    salida.write_text(texto, encoding="utf-8")
    exitos, errores = 0, []
    with pipeline.driver.session() as session:
        for line in texto.splitlines():
            registro = json.loads(line)
            custom_id = registro.get("custom_id")
            chunk = manifest.get(custom_id)
            try:
                if not chunk or registro.get("error") or registro["response"]["status_code"] != 200:
                    raise ValueError("respuesta fallida o identificador desconocido")
                contenido = registro["response"]["body"]["choices"][0]["message"]["content"]
                resultado = ExtraccionPropuestas.model_validate_json(contenido)
                # Comprobar que el fragmento indexado no ha cambiado desde la preparación.
                actual = session.run("MATCH (c:Chunk {id: $id}) RETURN c.id AS id, c.partido AS partido, c.text AS text", id=chunk["id"]).single()
                if not actual or clave_chunk(dict(actual)) != custom_id:
                    raise ValueError("el fragmento ya no coincide con el enviado")
                with patch.object(pipeline, "extractor_llm", SimpleNamespace(invoke=lambda _: resultado)), \
                     patch.object(pipeline, "MODEL_NAME", "openai/gpt-oss-120b"), patch.object(pipeline.time, "sleep"):
                    resumen = pipeline.extraer_propuestas(session, [chunk], estado=info["estado"])
                if resumen["fallidos"]:
                    raise ValueError(str(resumen["fallidos"]))
                exitos += 1
            except Exception as error:
                errores.append(f"{custom_id}: {error}")
    print(f"Importados o ya guardados: {exitos}; errores: {len(errores)}; resultados: {salida}")
    for error in errores:
        print(error)
    faltantes = set(manifest) - {json.loads(line).get("custom_id") for line in texto.splitlines()}
    print(f"No presentes en resultados: {len(faltantes)}")
    if errores or faltantes:
        raise SystemExit("Importación incompleta: los fragmentos sin resultado permanecen pendientes.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="comando", required=True)
    nuevo = sub.add_parser("enviar")
    nuevo.add_argument("--nombre", required=True)
    nuevo.add_argument("--limite", type=int, default=5)
    nuevo.add_argument("--partido")
    nuevo.add_argument("--contiene")
    nuevo.add_argument("--estado", type=Path, default=ESTADO)
    estado = sub.add_parser("revisar")
    estado.add_argument("job", type=Path)
    estado.add_argument("--importar", action="store_true")
    args = parser.parse_args()
    if args.comando == "enviar" and args.limite < 1:
        parser.error("--limite debe ser positivo")
    try:
        enviar(args) if args.comando == "enviar" else revisar(args)
    finally:
        pipeline.driver.close()


if __name__ == "__main__":
    main()
