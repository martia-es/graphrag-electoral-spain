"""
Modelos de dominio — GraphRAG Electoral.

Dataclasses puros: sin dependencias de infraestructura.
Los schemas Pydantic para la extracción LLM viven también aquí
porque forman parte del contrato del dominio, no de la infraestructura.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Literal
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. Dataclasses del dominio (entidades del grafo)
# ---------------------------------------------------------------------------

@dataclass
class Chunk:
    id: str
    text: str
    partido: str
    source: str
    doc_id: str
    titulo: str = ""
    seccion: str = ""
    subseccion: str = ""
    chunk_index: int = 0
    embedding: List[float] = field(default_factory=list)


@dataclass
class Documento:
    id: str
    source: str
    partido: str


@dataclass
class Propuesta:
    id: str
    texto: str
    partido: str
    cita: str
    accion: str
    tema: str
    objetivo: str = ""
    destinatarios: str = ""
    instrumento: str = ""
    ambito_territorial: str = ""
    plazo: str = ""
    cuantia: str = ""
    entidades: List[str] = field(default_factory=list)
    chunk_id: str = ""
    version_extraccion: str = "2"


@dataclass
class RelacionPropuestas:
    prop_a_id: str
    prop_b_id: str
    tipo: Literal["OPUESTA_A", "COINCIDE_CON"]
    motivo: str


# ---------------------------------------------------------------------------
# 2. Schemas Pydantic para structured output del LLM
# ---------------------------------------------------------------------------

class PropuestaItem(BaseModel):
    texto: str = Field(
        description=(
            "Explicación breve de la medida en lenguaje cotidiano, fiel a la cita; "
            "conserva condiciones y cifras relevantes."
        )
    )
    tema: str = Field(
        description=(
            "Tema general normalizado. Debe ser uno de los siguientes: "
            "'Vivienda', 'Fiscalidad', 'Sanidad', 'Educación', 'Empleo', "
            "'Pensiones', 'Seguridad', 'Medio Ambiente'."
        )
    )
    entidades: List[str] = Field(
        description=(
            "Entidades o conceptos clave (ej: 'IRPF', 'Alquiler', 'SMI', "
            "'Atención Primaria', 'Salud Mental', etc.)."
        )
    )
    cita: str = Field(description="Fragmento literal y continuo del texto que demuestra la medida.")
    accion: str = Field(description="Acción concreta propuesta, sin añadir información.")
    objetivo: str = Field(default="", description="Objetivo explícito, o cadena vacía si no consta.")
    destinatarios: str = Field(default="", description="Colectivo destinatario explícito, o cadena vacía.")
    instrumento: str = Field(default="", description="Instrumento o mecanismo explícito, o cadena vacía.")
    ambito_territorial: str = Field(default="", description="Ámbito territorial explícito, o cadena vacía.")
    plazo: str = Field(default="", description="Plazo explícito, o cadena vacía.")
    cuantia: str = Field(default="", description="Importe, porcentaje u otra cifra explícita, o cadena vacía.")


class ExtraccionPropuestas(BaseModel):
    propuestas: List[PropuestaItem]


class RelacionItem(BaseModel):
    prop_a_id: str = Field(description="ID de la primera propuesta")
    prop_b_id: str = Field(description="ID de la segunda propuesta")
    tipo: Literal["OPUESTA_A", "COINCIDE_CON"] = Field(
        description=(
            "OPUESTA_A si son medidas contradictorias o ideológicamente enfrentadas; "
            "COINCIDE_CON si plantean objetivos o medidas similares."
        )
    )
    motivo: str = Field(
        description="Explica con palabras cotidianas en qué coinciden o se oponen las dos medidas."
    )


class AnalisisRelaciones(BaseModel):
    relaciones: List[RelacionItem]
