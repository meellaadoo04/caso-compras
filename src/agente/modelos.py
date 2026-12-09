"""Tipos de datos que comparten todas las capas (reglas, herramientas, repositorio, agente, API).

Son clases sencillas (dataclasses) sin lógica: solo guardan datos.
Con frozen=True son inmutables: nadie las modifica por error después de crearlas.

Este archivo no es obligatorio en el enunciado; se añade para que reglas.py
(que debe ser puro) no dependa de la capa de base de datos.
"""

from dataclasses import dataclass
from datetime import date
from enum import Enum


class Ruta(str, Enum):
    """Los 4 resultados posibles del motor de reglas."""

    RUTA_MENOR = "RUTA_MENOR"
    RUTA_LICITADA = "RUTA_LICITADA"
    BLOQUEADO = "BLOQUEADO"
    REVISION_MANUAL = "REVISION_MANUAL"


# ---------------------------------------------------------------------------
# Datos que vienen de la base de datos
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Unidad:
    id: str
    nombre: str
    sociedad: str  # cada unidad pertenece a una sola sociedad


@dataclass(frozen=True)
class Empleado:
    id: str
    nombre: str
    unidad_id: str
    rol: str


@dataclass(frozen=True)
class Proveedor:
    id: str
    nombre: str
    nif: str | None  # puede faltar: entonces el fraccionamiento no es evaluable
    categoria: str
    unidad_id: str  # unidad que dio de alta al proveedor (la única que lo "ve")


@dataclass(frozen=True)
class Contrato:
    id: str
    proveedor_id: str
    unidad_id: str
    categoria: str
    fecha_inicio: date
    fecha_fin: date
    estado: str  # "VIGENTE" o "VENCIDO"


@dataclass(frozen=True)
class Compra:
    id: str
    proveedor_id: str
    categoria: str
    unidad_id: str
    importe: float
    fecha: date


@dataclass(frozen=True)
class Parametros:
    umbral: float  # a partir de este importe (incluido) la ruta es licitada
    ventana_dias: int  # días hacia atrás en los que se suman las compras


# ---------------------------------------------------------------------------
# Datos que se crean durante una consulta
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Solicitud:
    """Lo que el empleado quiere comprar."""

    proveedor: str  # nombre o NIF tal como lo escribe el usuario
    categoria: str
    importe: float
    fecha: date


@dataclass(frozen=True)
class Decision:
    """Resultado del motor de reglas."""

    ruta: Ruta
    motivo: str
    pasos_requeridos: tuple[str, ...] = ()
    requiere_4_ofertas: bool = False


@dataclass(frozen=True)
class Borrador:
    """Borrador de correo. El agente NUNCA lo envía: solo lo genera."""

    creado: bool
    motivo: str
    asunto: str = ""
    cuerpo: str = ""
