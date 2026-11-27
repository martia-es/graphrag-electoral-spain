"""Extracción experimental de dos pasos; no escribe en el grafo."""
import json
from typing import List

from pydantic import BaseModel, Field

from extract_knowledge import validar_evidencias
from prompts import PropuestaItem, generar_prompt_extraccion_chunk


class Hallazgo(BaseModel):
    id: str = Field(description="Identificador único y corto dentro de este fragmento.")
    descripcion: str = Field(description="Afirmación o medida identificada, incluyendo sus condiciones.")


class Inventario(BaseModel):
    hallazgos: List[Hallazgo]


class Registro(BaseModel):
    id_hallazgo: str
    afirmacion: PropuestaItem


class Registros(BaseModel):
    registros: List[Registro]


def ejecutar_experimental(item, detectar, estructurar, reparar):
    """Inventaría, estructura y reintenta citas sin guardar ni marcar progreso."""
    base = generar_prompt_extraccion_chunk(item["partido"], item["text"],
                                           item.get("anterior") or "", item.get("siguiente") or "")
    inventario = detectar.invoke(base + "\nPASO 1: Enumera por separado todas las afirmaciones relevantes del fragmento principal. Asigna un id único a cada una. No inventes ni omitas acciones distintas.")
    ids = [h.id for h in inventario.hallazgos]
    if len(ids) != len(set(ids)):
        raise ValueError("El inventario contiene identificadores repetidos")
    if not ids:
        return {"inventario": [], "registros": [], "omitidos": [], "desconocidos": [], "errores": [], "reintentos": 0, "reintentos_estructura": 0}
    pedido = base + "\nPASO 2: Estructura cada hallazgo del inventario en exactamente un registro con el mismo id_hallazgo. No añadas identificadores nuevos.\nINVENTARIO:\n" + json.dumps(inventario.model_dump(), ensure_ascii=False)
    reintentos_estructura = 0
    try:
        resultado = estructurar.invoke(pedido)
    except ValueError:
        reintentos_estructura = 1
        resultado = estructurar.invoke(pedido + "\nLa respuesta anterior no cumplía el esquema. Devuelve todos los campos requeridos con tipos válidos.")
    recibidos = [r.id_hallazgo for r in resultado.registros]
    if not reintentos_estructura and (len(recibidos) != len(set(recibidos)) or set(recibidos) != set(ids)):
        reintentos_estructura = 1
        resultado = estructurar.invoke(pedido + "\nLa respuesta anterior no respetó los identificadores. Devuelve exactamente un registro por cada ID del inventario, sin repetir ni inventar identificadores.")
        recibidos = [r.id_hallazgo for r in resultado.registros]
    errores = []
    if len(recibidos) != len(set(recibidos)):
        errores.append("identificadores repetidos en el resultado")
    reintentos = 0
    registros = []
    for registro in resultado.registros:
        afirmacion = registro.afirmacion
        if registro.id_hallazgo not in ids:
            continue
        if validar_evidencias(afirmacion, item) is None:
            reintentos += 1
            reparacion = reparar.invoke(base + "\nCorrige únicamente las citas literales de esta afirmación. No cambies su significado. Cada cita debe pertenecer literalmente al fragmento que identifica:\n" + json.dumps(afirmacion.model_dump(), ensure_ascii=False))
            # No se acepta que el reintento cambie clasificación, resumen o acción.
            afirmacion = afirmacion.model_copy(update={"cita": reparacion.cita, "citas_contexto": reparacion.citas_contexto})
        valido = validar_evidencias(afirmacion, item) is not None
        if not valido:
            errores.append(f"citas inválidas en {registro.id_hallazgo}")
        registros.append({"id_hallazgo": registro.id_hallazgo, "afirmacion": afirmacion.model_dump(), "evidencia_valida": valido})
    return {"inventario": inventario.model_dump()["hallazgos"], "registros": registros,
            "omitidos": sorted(set(ids) - set(recibidos)), "desconocidos": sorted(set(recibidos) - set(ids)),
            "errores": errores, "reintentos": reintentos, "reintentos_estructura": reintentos_estructura}
