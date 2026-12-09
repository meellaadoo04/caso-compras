"""Acceso a los datos.

- `Repositorio` es la INTERFAZ: lista qué operaciones necesita el resto del código.
- `RepositorioSQLite` es el ADAPTADOR: la implementación concreta con SQLite.

Si mañana los datos están en Databricks, solo habría que escribir otra clase con los
mismos métodos. Ni las reglas, ni las herramientas, ni el agente cambiarían.

Todos los métodos son de LECTURA (solo SELECT).
Los métodos que reciben `unidad_id` filtran por ella: así los permisos se aplican aquí, en código.
"""

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Protocol

from agente.modelos import Compra, Contrato, Empleado, Parametros, Proveedor, Unidad


class Repositorio(Protocol):
    """Interfaz: lo que el resto del código puede pedirle a la capa de datos."""

    def obtener_empleado(self, empleado_id: str) -> Empleado | None: ...

    def obtener_unidad(self, unidad_id: str) -> Unidad | None: ...

    def buscar_proveedor(self, nombre_o_nif: str, unidad_id: str) -> Proveedor | None: ...

    def esta_en_lista_negra(self, proveedor_id: str) -> bool: ...

    def buscar_contratos(self, proveedor_id: str, categoria: str, unidad_id: str) -> list[Contrato]: ...

    def compras_por_nif(self, nif: str, categoria: str) -> list[Compra]: ...

    def obtener_parametros(self, sociedad: str, categoria: str) -> Parametros | None: ...


class RepositorioSQLite:
    """Implementación del repositorio sobre un archivo SQLite."""

    def __init__(self, ruta_bd: str | Path) -> None:
        # Si el archivo no existe, sqlite3 crearía uno vacío sin avisar. Mejor avisar.
        if not Path(ruta_bd).exists():
            raise FileNotFoundError(f"No existe la base de datos '{ruta_bd}'. Ejecuta primero: make seed")
        self._ruta = str(ruta_bd)

    def _consultar(self, sql: str, parametros: tuple = ()) -> list[sqlite3.Row]:
        # Abrimos y cerramos una conexión por consulta. Es lo más simple y evita
        # problemas cuando FastAPI atiende varias peticiones a la vez.
        # Los "?" son parámetros: evitan la inyección SQL.
        with closing(sqlite3.connect(self._ruta)) as conexion:
            conexion.row_factory = sqlite3.Row
            return conexion.execute(sql, parametros).fetchall()

    # ------------------------------------------------------------------ empleados y unidades

    def obtener_empleado(self, empleado_id: str) -> Empleado | None:
        filas = self._consultar(
            "SELECT id, nombre, unidad_id, rol FROM empleados WHERE id = ?",
            (empleado_id,),
        )
        if not filas:
            return None
        f = filas[0]
        return Empleado(id=f["id"], nombre=f["nombre"], unidad_id=f["unidad_id"], rol=f["rol"])

    def obtener_unidad(self, unidad_id: str) -> Unidad | None:
        filas = self._consultar("SELECT id, nombre, sociedad FROM unidades WHERE id = ?", (unidad_id,))
        if not filas:
            return None
        f = filas[0]
        return Unidad(id=f["id"], nombre=f["nombre"], sociedad=f["sociedad"])

    # ------------------------------------------------------------------ proveedores

    def buscar_proveedor(self, nombre_o_nif: str, unidad_id: str) -> Proveedor | None:
        # PERMISOS: solo buscamos entre los proveedores de la unidad del usuario.
        filas = self._consultar(
            """
            SELECT id, nombre, nif, categoria, unidad_id
            FROM proveedores
            WHERE unidad_id = ?
              AND (lower(nombre) = lower(?) OR lower(nif) = lower(?))
            """,
            (unidad_id, nombre_o_nif, nombre_o_nif),
        )
        if not filas:
            return None
        f = filas[0]
        return Proveedor(
            id=f["id"],
            nombre=f["nombre"],
            nif=f["nif"],
            categoria=f["categoria"],
            unidad_id=f["unidad_id"],
        )

    def esta_en_lista_negra(self, proveedor_id: str) -> bool:
        # La lista negra es un control de seguridad: NO se filtra por unidad.
        filas = self._consultar("SELECT en_lista_negra FROM proveedores WHERE id = ?", (proveedor_id,))
        if not filas:
            return True  # si no podemos comprobarlo, lo tratamos como bloqueado (fail-closed)
        return bool(filas[0]["en_lista_negra"])

    # ------------------------------------------------------------------ contratos

    def buscar_contratos(self, proveedor_id: str, categoria: str, unidad_id: str) -> list[Contrato]:
        # PERMISOS: solo contratos de la unidad del usuario.
        filas = self._consultar(
            """
            SELECT id, proveedor_id, unidad_id, categoria, fecha_inicio, fecha_fin, estado
            FROM contratos
            WHERE proveedor_id = ? AND categoria = ? AND unidad_id = ?
            """,
            (proveedor_id, categoria, unidad_id),
        )
        return [
            Contrato(
                id=f["id"],
                proveedor_id=f["proveedor_id"],
                unidad_id=f["unidad_id"],
                categoria=f["categoria"],
                fecha_inicio=date.fromisoformat(f["fecha_inicio"]),
                fecha_fin=date.fromisoformat(f["fecha_fin"]),
                estado=f["estado"],
            )
            for f in filas
        ]

    # ------------------------------------------------------------------ compras

    def compras_por_nif(self, nif: str, categoria: str) -> list[Compra]:
        # Buscamos por NIF (no por id) y en TODAS las unidades: así no se puede evitar el
        # umbral dando de alta al mismo proveedor dos veces o comprando desde otra unidad.
        # El usuario no ve estas compras; solo las usa el motor de reglas.
        filas = self._consultar(
            """
            SELECT c.id, c.proveedor_id, c.categoria, c.unidad_id, c.importe, c.fecha
            FROM compras c
            JOIN proveedores p ON p.id = c.proveedor_id
            WHERE p.nif = ? AND c.categoria = ?
            """,
            (nif, categoria),
        )
        return [
            Compra(
                id=f["id"],
                proveedor_id=f["proveedor_id"],
                categoria=f["categoria"],
                unidad_id=f["unidad_id"],
                importe=f["importe"],
                fecha=date.fromisoformat(f["fecha"]),
            )
            for f in filas
        ]

    # ------------------------------------------------------------------ parámetros

    def obtener_parametros(self, sociedad: str, categoria: str) -> Parametros | None:
        filas = self._consultar(
            "SELECT umbral, ventana_dias FROM parametros WHERE sociedad = ? AND categoria = ?",
            (sociedad, categoria),
        )
        if not filas:
            return None
        return Parametros(umbral=filas[0]["umbral"], ventana_dias=filas[0]["ventana_dias"])
