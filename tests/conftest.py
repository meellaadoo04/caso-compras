"""Preparación común de los tests (pytest carga este archivo automáticamente).

Los tests que usan base de datos la generan con generate_data.py (semilla fija),
así que los resultados son siempre los mismos y no hacen falta credenciales ni internet.
"""

import sys
from pathlib import Path

import pytest

# generate_data.py no es un paquete instalado: añadimos su carpeta para poder importarlo.
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "data" / "seed"))

import generate_data as datos  # noqa: E402

from agente.agente import Agente, LLMDoble  # noqa: E402
from agente.herramientas import Herramientas  # noqa: E402
from agente.repositorio import RepositorioSQLite  # noqa: E402


@pytest.fixture(scope="session")
def repo(tmp_path_factory):
    """Base de datos de prueba, generada una sola vez para toda la sesión de tests."""
    ruta = tmp_path_factory.mktemp("bd") / "compras_test.db"
    datos.generar(ruta)
    return RepositorioSQLite(ruta)


@pytest.fixture
def herramientas_a(repo):
    """Herramientas de un empleado de la unidad A."""
    return Herramientas(repo, repo.obtener_empleado(datos.EMPLEADO_A))


@pytest.fixture
def herramientas_b(repo):
    """Herramientas de un empleado de la unidad B."""
    return Herramientas(repo, repo.obtener_empleado(datos.EMPLEADO_B))


@pytest.fixture
def agente(repo):
    """Agente con el LLM de pruebas (no necesita credenciales)."""
    return Agente(repo, LLMDoble())
