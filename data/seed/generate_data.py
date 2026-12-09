"""Generador de datos FICTICIOS y reproducibles.

Crea una base de datos SQLite con las tablas: unidades, empleados, proveedores,
contratos, compras y parametros.

Uso:
    python data/seed/generate_data.py                 -> crea data/compras.db
    python data/seed/generate_data.py otra/ruta.db    -> crea la base de datos en otra ruta

Reproducible = misma semilla + misma "fecha de hoy" fija => siempre los mismos datos.
Por eso NO usamos date.today(): los tests no pueden depender del día en que se ejecutan.

Los datos tienen dos partes:
  1. ESCENARIO: datos fijos y con nombre claro que preparan los casos dorados (C1..C10).
  2. RELLENO: datos aleatorios (con la semilla fija) para que la base de datos parezca real.
     El relleno usa sus propios proveedores y no afecta a los casos dorados.

Todo es inventado: nombres, NIF (empiezan por "FK", así no pueden ser reales) e importes.
"""

import random
import sqlite3
import sys
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

SEMILLA = 42
FECHA_HOY = date(2026, 6, 30)  # "hoy" simulado, fijo

RAIZ = Path(__file__).resolve().parents[2]
RUTA_BD_POR_DEFECTO = RAIZ / "data" / "compras.db"

# --- Nombres que usan los tests para referirse a los datos del escenario -------------
UNIDAD_A = "U-A"
UNIDAD_B = "U-B"
EMPLEADO_A = "E-A1"  # empleado de la unidad A
EMPLEADO_B = "E-B1"  # empleado de la unidad B
CATEGORIA = "Informatica"

PROV_CONTRATO = "Proveedor Con Contrato"  # C1, C6: contrato vigente en la unidad A
PROV_NUEVO = "Proveedor Nuevo"  # C2, C8: sin contrato ni histórico
PROV_BLOQUEADO = "Proveedor Bloqueado"  # C3, C9: en lista negra
PROV_FRACCIONADO = "Proveedor Fraccionado"  # C4: compra de 20.000 hace 40 días
PROV_FUERA_VENTANA = "Proveedor Fuera de Ventana"  # C5: compra de 20.000 hace 75 días
PROV_SIN_NIF = "Proveedor Sin NIF"  # C7: sin NIF
PROV_VENCIDO = "Proveedor Contrato Vencido"  # extra: contrato caducado
PROV_ENTRE_UNIDADES = "Proveedor Entre Unidades"  # extra: la otra compra la hizo la unidad B
PROV_UNIDAD_B = "Proveedor De La Unidad B"  # extra: control de permisos

CATEGORIAS = ["Informatica", "Servicios", "Material"]

ESQUEMA = """
CREATE TABLE unidades (
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, sociedad TEXT NOT NULL
);
CREATE TABLE empleados (
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, unidad_id TEXT NOT NULL, rol TEXT NOT NULL
);
CREATE TABLE proveedores (
    id TEXT PRIMARY KEY, nombre TEXT NOT NULL, nif TEXT, categoria TEXT NOT NULL,
    unidad_id TEXT NOT NULL, en_lista_negra INTEGER NOT NULL
);
CREATE TABLE contratos (
    id TEXT PRIMARY KEY, proveedor_id TEXT NOT NULL, unidad_id TEXT NOT NULL,
    categoria TEXT NOT NULL, fecha_inicio TEXT NOT NULL, fecha_fin TEXT NOT NULL,
    estado TEXT NOT NULL
);
CREATE TABLE compras (
    id TEXT PRIMARY KEY, proveedor_id TEXT NOT NULL, categoria TEXT NOT NULL,
    unidad_id TEXT NOT NULL, importe REAL NOT NULL, fecha TEXT NOT NULL
);
CREATE TABLE parametros (
    sociedad TEXT NOT NULL, categoria TEXT NOT NULL, umbral REAL NOT NULL,
    ventana_dias INTEGER NOT NULL, PRIMARY KEY (sociedad, categoria)
);
"""


def _dia(dias_desde_hoy: int) -> str:
    """Fecha en texto ISO, relativa a FECHA_HOY (negativo = pasado)."""
    return (FECHA_HOY + timedelta(days=dias_desde_hoy)).isoformat()


def _datos_escenario() -> dict[str, list[tuple]]:
    """Datos fijos que preparan los casos dorados."""
    unidades = [
        (UNIDAD_A, "Unidad A", "SOC-1"),
        (UNIDAD_B, "Unidad B", "SOC-2"),
    ]
    empleados = [
        (EMPLEADO_A, "Lucia Roble", UNIDAD_A, "comprador"),
        (EMPLEADO_B, "Marcos Fuente", UNIDAD_B, "comprador"),
    ]
    # (id, nombre, nif, categoria, unidad_id, en_lista_negra)
    proveedores = [
        ("P-CONTRATO", PROV_CONTRATO, "FK0000001A", CATEGORIA, UNIDAD_A, 0),
        ("P-NUEVO", PROV_NUEVO, "FK0000002B", CATEGORIA, UNIDAD_A, 0),
        ("P-BLOQUEADO", PROV_BLOQUEADO, "FK0000003C", CATEGORIA, UNIDAD_A, 1),
        ("P-FRACCIONADO", PROV_FRACCIONADO, "FK0000004D", CATEGORIA, UNIDAD_A, 0),
        ("P-VENTANA", PROV_FUERA_VENTANA, "FK0000005E", CATEGORIA, UNIDAD_A, 0),
        ("P-SIN-NIF", PROV_SIN_NIF, None, CATEGORIA, UNIDAD_A, 0),
        ("P-VENCIDO", PROV_VENCIDO, "FK0000007G", CATEGORIA, UNIDAD_A, 0),
        # Mismo NIF registrado en dos unidades: es el mismo proveedor real.
        ("P-ENTRE-A", PROV_ENTRE_UNIDADES, "FK0000008H", CATEGORIA, UNIDAD_A, 0),
        ("P-ENTRE-B", PROV_ENTRE_UNIDADES, "FK0000008H", CATEGORIA, UNIDAD_B, 0),
        ("P-UNIDAD-B", PROV_UNIDAD_B, "FK0000009J", CATEGORIA, UNIDAD_B, 0),
    ]
    # (id, proveedor_id, unidad_id, categoria, fecha_inicio, fecha_fin, estado)
    contratos = [
        ("C-001", "P-CONTRATO", UNIDAD_A, CATEGORIA, _dia(-300), _dia(65), "VIGENTE"),
        ("C-002", "P-VENCIDO", UNIDAD_A, CATEGORIA, _dia(-400), _dia(-10), "VENCIDO"),
        ("C-003", "P-UNIDAD-B", UNIDAD_B, CATEGORIA, _dia(-100), _dia(200), "VIGENTE"),
    ]
    # (id, proveedor_id, categoria, unidad_id, importe, fecha)
    compras = [
        ("K-001", "P-FRACCIONADO", CATEGORIA, UNIDAD_A, 20000.0, _dia(-40)),  # C4: dentro de 60 días
        ("K-002", "P-VENTANA", CATEGORIA, UNIDAD_A, 20000.0, _dia(-75)),  # C5: fuera de 60 días
        ("K-003", "P-ENTRE-B", CATEGORIA, UNIDAD_B, 20000.0, _dia(-10)),  # la hizo la unidad B
    ]
    return {
        "unidades": unidades,
        "empleados": empleados,
        "proveedores": proveedores,
        "contratos": contratos,
        "compras": compras,
    }


def _parametros() -> list[tuple]:
    """Umbral y ventana por sociedad y categoría. Casi todos 25.000 EUR y 60 días."""
    filas = []
    for sociedad in ("SOC-1", "SOC-2"):
        for categoria in CATEGORIAS:
            if sociedad == "SOC-2" and categoria == "Material":
                filas.append((sociedad, categoria, 15000.0, 30))  # ejemplo de parámetros distintos
            else:
                filas.append((sociedad, categoria, 25000.0, 60))
    return filas


def _relleno(rng: random.Random) -> dict[str, list[tuple]]:
    """Datos aleatorios (pero reproducibles) para que la base de datos no esté casi vacía."""
    nombres = ["Elena", "Pablo", "Sara", "Hugo", "Irene", "Diego", "Nuria", "Tomas"]
    apellidos = ["Campos", "Vidal", "Soler", "Ibarra", "Neira", "Lago", "Brea", "Ortigal"]
    empresas = ["Alfa", "Beta", "Gamma", "Delta", "Sigma", "Omega", "Zenit", "Nubia"]
    sectores = ["Sistemas", "Servicios", "Suministros", "Logistica"]
    unidades = [UNIDAD_A, UNIDAD_B]

    empleados = [
        (f"E-{i:03d}", f"{rng.choice(nombres)} {rng.choice(apellidos)}", rng.choice(unidades),
         rng.choice(["comprador", "responsable"]))
        for i in range(1, 11)
    ]

    proveedores = []
    nifs_usados: set[str] = set()
    for i in range(1, 21):
        nif = f"FK{rng.randint(1000000, 9999999)}Z"
        while nif in nifs_usados:  # evitamos NIF repetidos
            nif = f"FK{rng.randint(1000000, 9999999)}Z"
        nifs_usados.add(nif)
        proveedores.append((
            f"P-{i:03d}",
            f"{rng.choice(empresas)} {rng.choice(sectores)} {i} S.L.",
            nif,
            rng.choice(CATEGORIAS),
            rng.choice(unidades),
            1 if rng.random() < 0.15 else 0,  # ~15% en lista negra
        ))

    contratos = []
    for i, prov in enumerate(rng.sample(proveedores, 8), start=1):
        inicio = rng.randint(-500, -30)
        fin = inicio + rng.randint(200, 700)
        estado = "VIGENTE" if fin >= 0 else "VENCIDO"
        contratos.append((f"C-1{i:02d}", prov[0], prov[4], prov[3], _dia(inicio), _dia(fin), estado))

    compras = []
    for i in range(1, 41):
        prov = rng.choice(proveedores)
        compras.append((f"K-1{i:02d}", prov[0], prov[3], prov[4], float(rng.randrange(500, 24000, 100)),
                        _dia(-rng.randint(0, 365))))

    return {"empleados": empleados, "proveedores": proveedores, "contratos": contratos, "compras": compras}


def generar(ruta_bd: str | Path = RUTA_BD_POR_DEFECTO, semilla: int = SEMILLA) -> Path:
    """Crea (o recrea) la base de datos y devuelve su ruta."""
    ruta = Path(ruta_bd)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if ruta.exists():
        ruta.unlink()  # empezamos siempre desde cero

    rng = random.Random(semilla)  # generador aleatorio propio con semilla fija
    escenario = _datos_escenario()
    relleno = _relleno(rng)

    with closing(sqlite3.connect(ruta)) as con:
        con.executescript(ESQUEMA)
        con.executemany("INSERT INTO unidades VALUES (?,?,?)", escenario["unidades"])
        con.executemany("INSERT INTO empleados VALUES (?,?,?,?)", escenario["empleados"] + relleno["empleados"])
        con.executemany("INSERT INTO proveedores VALUES (?,?,?,?,?,?)", escenario["proveedores"] + relleno["proveedores"])
        con.executemany("INSERT INTO contratos VALUES (?,?,?,?,?,?,?)", escenario["contratos"] + relleno["contratos"])
        con.executemany("INSERT INTO compras VALUES (?,?,?,?,?,?)", escenario["compras"] + relleno["compras"])
        con.executemany("INSERT INTO parametros VALUES (?,?,?,?)", _parametros())
        con.commit()
    return ruta


if __name__ == "__main__":
    destino = Path(sys.argv[1]) if len(sys.argv) > 1 else RUTA_BD_POR_DEFECTO
    print(f"Base de datos creada en: {generar(destino)}")
