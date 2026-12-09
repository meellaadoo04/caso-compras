"""API HTTP (FastAPI) con un único endpoint de negocio: POST /consulta.

FastAPI + Pydantic validan el JSON de entrada automáticamente:
si falta un campo o un tipo es incorrecto, devuelve 422 sin llegar a nuestro código.
"""

import os
from dataclasses import asdict
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from agente.agente import Agente, EmpleadoNoEncontrado, crear_llm_desde_entorno
from agente.modelos import Ruta, Solicitud
from agente.repositorio import RepositorioSQLite


class ConsultaEntrada(BaseModel):
    """JSON que recibe POST /consulta."""

    # extra="forbid": si alguien envía un campo no previsto (por ejemplo "unidad_id"), se rechaza.
    model_config = ConfigDict(extra="forbid")

    empleado_id: str = Field(min_length=1)
    mensaje: str = Field(default="", max_length=2000)  # texto libre: NO influye en la decisión
    proveedor: str = Field(min_length=1, max_length=200)  # nombre o NIF
    categoria: str = Field(min_length=1, max_length=100)
    importe: float = Field(gt=0)  # debe ser mayor que 0
    fecha: date | None = None  # si no se indica, se usa la de hoy
    aprobado_por_usuario: bool = False


class BorradorSalida(BaseModel):
    creado: bool
    motivo: str
    asunto: str
    cuerpo: str


class ConsultaSalida(BaseModel):
    """JSON que devuelve POST /consulta."""

    ruta: Ruta
    motivo: str
    pasos_requeridos: list[str]
    requiere_4_ofertas: bool
    respuesta: str  # texto redactado por el LLM
    borrador: BorradorSalida


def crear_app(agente: Agente | None = None) -> FastAPI:
    """Crea la aplicación. Los tests le pasan un agente con una base de datos de prueba."""
    if agente is None:
        ruta_bd = os.environ.get("RUTA_BD", "data/compras.db")
        agente = Agente(RepositorioSQLite(ruta_bd), crear_llm_desde_entorno())

    app = FastAPI(title="Agente de compras (caso ficticio)")

    @app.get("/salud")
    def salud() -> dict[str, str]:
        # Sirve para comprobar que la API está viva.
        return {"estado": "ok"}

    @app.post("/consulta", response_model=ConsultaSalida)
    def consulta(entrada: ConsultaEntrada) -> ConsultaSalida:
        solicitud = Solicitud(
            proveedor=entrada.proveedor,
            categoria=entrada.categoria,
            importe=entrada.importe,
            fecha=entrada.fecha or date.today(),
        )
        try:
            resultado = agente.responder(
                entrada.empleado_id, entrada.mensaje, solicitud, entrada.aprobado_por_usuario
            )
        except EmpleadoNoEncontrado:
            raise HTTPException(status_code=403, detail="Empleado no autorizado")

        return ConsultaSalida(
            ruta=resultado.decision.ruta,
            motivo=resultado.decision.motivo,
            pasos_requeridos=list(resultado.decision.pasos_requeridos),
            requiere_4_ofertas=resultado.decision.requiere_4_ofertas,
            respuesta=resultado.texto,
            borrador=BorradorSalida(**asdict(resultado.borrador)),
        )

    return app
