"""Tests del motor de reglas. No usan base de datos: construyen los datos a mano.

Como reglas.py es una función pura, estos tests son rápidos y muy fáciles de leer.
"""

from datetime import date, timedelta

from agente import reglas
from agente.modelos import Compra, Contrato, Parametros, Proveedor, Ruta, Solicitud

HOY = date(2026, 6, 30)
PARAMETROS = Parametros(umbral=25000.0, ventana_dias=60)
PROVEEDOR = Proveedor(id="P1", nombre="Proveedor Test", nif="FK1", categoria="Informatica", unidad_id="U-A")


def solicitud(importe: float) -> Solicitud:
    return Solicitud(proveedor="Proveedor Test", categoria="Informatica", importe=importe, fecha=HOY)


def compra_hace(dias: int, importe: float) -> Compra:
    return Compra("K1", "P1", "Informatica", "U-A", importe, HOY - timedelta(days=dias))


def contrato(estado: str = "VIGENTE", fin: date = HOY + timedelta(days=30)) -> Contrato:
    return Contrato("C1", "P1", "U-A", "Informatica", HOY - timedelta(days=100), fin, estado)


def evaluar(importe=12000.0, proveedor=PROVEEDOR, lista_negra=False, contratos=(), compras=(), parametros=PARAMETROS):
    """Atajo para llamar al motor de reglas con valores por defecto razonables."""
    return reglas.evaluar_solicitud(solicitud(importe), proveedor, lista_negra, list(contratos), list(compras), parametros)


# ---------------------------------------------------------------- umbral


def test_por_debajo_del_umbral_es_ruta_menor():
    assert evaluar(24999.99).ruta == Ruta.RUTA_MENOR


def test_justo_en_el_umbral_es_licitada():
    assert evaluar(25000.0).ruta == Ruta.RUTA_LICITADA


# ---------------------------------------------------------------- ofertas y contratos


def test_sin_contrato_pide_4_ofertas():
    decision = evaluar()
    assert decision.ruta == Ruta.RUTA_MENOR
    assert decision.requiere_4_ofertas is True


def test_con_contrato_vigente_no_pide_4_ofertas():
    decision = evaluar(contratos=[contrato()])
    assert decision.ruta == Ruta.RUTA_MENOR
    assert decision.requiere_4_ofertas is False


def test_contrato_caducado_no_cuenta():
    decision = evaluar(contratos=[contrato(estado="VENCIDO", fin=HOY - timedelta(days=5))])
    assert decision.requiere_4_ofertas is True


# ---------------------------------------------------------------- fraccionamiento


def test_fraccionamiento_dentro_de_la_ventana():
    decision = evaluar(15000.0, compras=[compra_hace(40, 20000.0)])
    assert decision.ruta == Ruta.RUTA_LICITADA
    assert "Fraccionamiento" in decision.motivo


def test_compra_fuera_de_la_ventana_no_suma():
    assert evaluar(15000.0, compras=[compra_hace(75, 20000.0)]).ruta == Ruta.RUTA_MENOR


def test_limite_de_la_ventana_60_dias_cuenta_y_61_no():
    assert evaluar(15000.0, compras=[compra_hace(60, 20000.0)]).ruta == Ruta.RUTA_LICITADA
    assert evaluar(15000.0, compras=[compra_hace(61, 20000.0)]).ruta == Ruta.RUTA_MENOR


def test_la_suma_exacta_del_umbral_es_licitada():
    assert evaluar(5000.0, compras=[compra_hace(10, 20000.0)]).ruta == Ruta.RUTA_LICITADA


# ---------------------------------------------------------------- lista negra y datos incompletos


def test_lista_negra_bloquea_aunque_el_importe_sea_pequeno():
    decision = evaluar(100.0, lista_negra=True)
    assert decision.ruta == Ruta.BLOQUEADO
    assert "lista negra" in decision.motivo


def test_lista_negra_gana_a_datos_incompletos():
    sin_nif = Proveedor("P1", "Proveedor Test", None, "Informatica", "U-A")
    assert evaluar(proveedor=sin_nif, lista_negra=True).ruta == Ruta.BLOQUEADO


def test_proveedor_no_encontrado_es_revision_manual():
    assert evaluar(proveedor=None).ruta == Ruta.REVISION_MANUAL


def test_proveedor_sin_nif_es_revision_manual():
    sin_nif = Proveedor("P1", "Proveedor Test", None, "Informatica", "U-A")
    assert evaluar(proveedor=sin_nif).ruta == Ruta.REVISION_MANUAL


def test_sin_parametros_es_revision_manual():
    assert evaluar(parametros=None).ruta == Ruta.REVISION_MANUAL


def test_importe_no_valido_es_revision_manual():
    assert evaluar(0.0).ruta == Ruta.REVISION_MANUAL
