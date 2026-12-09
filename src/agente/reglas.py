"""Motor de reglas de negocio.

IMPORTANTE:
- Aquí NO hay LLM, ni base de datos, ni internet.
- Es una función "pura": con los mismos datos de entrada devuelve siempre la misma decisión.
- Por eso es fácil de probar y de explicar: lo que decide la ruta es código, no el modelo.

Orden de las reglas (la primera que se cumple, gana):
  1. Proveedor no identificado        -> REVISION_MANUAL (fail-closed)
  2. Proveedor en lista negra         -> BLOQUEADO
  3. Importe no válido                -> REVISION_MANUAL
  4. Sin parámetros (umbral/ventana)  -> REVISION_MANUAL
  5. Proveedor sin NIF                -> REVISION_MANUAL (no se puede evaluar el fraccionamiento)
  6. Importe >= umbral                -> RUTA_LICITADA
  7. Importe + compras previas >= umbral (fraccionamiento) -> RUTA_LICITADA
  8. Resto                            -> RUTA_MENOR (con o sin 4 ofertas según el contrato)
"""

from datetime import date, timedelta

from agente.modelos import (
    Compra,
    Contrato,
    Decision,
    Parametros,
    Proveedor,
    Ruta,
    Solicitud,
)

OFERTAS_MINIMAS = 4

# Cuando falta información preferimos parar y pedir revisión humana ("fail-closed").
PASO_REVISION = ("Un responsable de compras debe revisar la solicitud manualmente",)


def contrato_vigente(contrato: Contrato, fecha: date) -> bool:
    """Un contrato vale si su estado es VIGENTE y la fecha está dentro de sus fechas."""
    return contrato.estado == "VIGENTE" and contrato.fecha_inicio <= fecha <= contrato.fecha_fin


def evaluar_solicitud(
    solicitud: Solicitud,
    proveedor: Proveedor | None,
    en_lista_negra: bool,
    contratos: list[Contrato],
    compras_previas: list[Compra],
    parametros: Parametros | None,
) -> Decision:
    """Decide la ruta de compra. Recibe todos los datos ya preparados."""

    # REGLA 1: si no sabemos quién es el proveedor, no podemos evaluar nada.
    if proveedor is None:
        return Decision(
            Ruta.REVISION_MANUAL,
            "No se ha podido identificar al proveedor (no existe o no pertenece a tu unidad)",
            PASO_REVISION,
        )

    # REGLA 2: lista negra = rechazo duro. Va antes que cualquier otra regla.
    if en_lista_negra:
        return Decision(
            Ruta.BLOQUEADO,
            "El proveedor está en la lista negra: no hay ruta de compra posible",
        )

    # REGLA 3: un importe cero o negativo no tiene sentido.
    if solicitud.importe <= 0:
        return Decision(Ruta.REVISION_MANUAL, "El importe no es válido", PASO_REVISION)

    # REGLA 4: sin umbral ni ventana no se puede decidir.
    if parametros is None:
        return Decision(
            Ruta.REVISION_MANUAL,
            "No hay parámetros (umbral y ventana) para esta sociedad y categoría",
            PASO_REVISION,
        )

    # REGLA 5: sin NIF no sabemos si compras anteriores son del mismo proveedor,
    # así que el fraccionamiento no se puede evaluar.
    if not proveedor.nif:
        return Decision(
            Ruta.REVISION_MANUAL,
            "El proveedor no tiene NIF: no se puede evaluar el fraccionamiento",
            PASO_REVISION,
        )

    # --- Fraccionamiento: sumamos las compras previas dentro de la ventana ---
    # "desde" es la fecha más antigua que cuenta (los días de la ventana son inclusivos).
    desde = solicitud.fecha - timedelta(days=parametros.ventana_dias)
    importe_previo = sum(c.importe for c in compras_previas if desde <= c.fecha <= solicitud.fecha)
    total = solicitud.importe + importe_previo

    # REGLA 6: el importe por sí solo ya alcanza el umbral (25.000 exactos cuenta como licitada).
    if solicitud.importe >= parametros.umbral:
        return Decision(
            Ruta.RUTA_LICITADA,
            f"El importe ({solicitud.importe:.2f} EUR) alcanza el umbral ({parametros.umbral:.2f} EUR)",
            ("Iniciar el procedimiento de licitación",),
        )

    # REGLA 7: la suma con compras previas alcanza el umbral = fraccionamiento.
    if total >= parametros.umbral:
        return Decision(
            Ruta.RUTA_LICITADA,
            f"Fraccionamiento: {importe_previo:.2f} EUR previos en {parametros.ventana_dias} días "
            f"+ {solicitud.importe:.2f} EUR = {total:.2f} EUR, que alcanza el umbral "
            f"({parametros.umbral:.2f} EUR)",
            ("Iniciar el procedimiento de licitación",),
        )

    # REGLA 8: compra menor. Con contrato vigente no hacen falta 4 ofertas.
    if any(contrato_vigente(c, solicitud.fecha) for c in contratos):
        return Decision(
            Ruta.RUTA_MENOR,
            "Compra menor y existe contrato vigente del proveedor para la categoría",
            ("Tramitar la compra con el contrato vigente",),
            requiere_4_ofertas=False,
        )

    return Decision(
        Ruta.RUTA_MENOR,
        f"Compra menor sin contrato vigente: se necesitan {OFERTAS_MINIMAS} ofertas",
        (f"Solicitar al menos {OFERTAS_MINIMAS} ofertas", "Tramitar la compra con la oferta elegida"),
        requiere_4_ofertas=True,
    )
