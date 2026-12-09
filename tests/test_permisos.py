"""Tests de permisos: cada usuario solo ve datos de su unidad de negocio.

El filtro está en el código (repositorio + herramientas), no en ningún prompt.
"""

import generate_data as datos


def test_c6_usuario_b_no_ve_contratos_de_la_unidad_a(herramientas_a, herramientas_b):
    proveedor_a = herramientas_a.buscar_proveedor(datos.PROV_CONTRATO)

    # El usuario de la unidad A sí ve su contrato.
    assert len(herramientas_a.buscar_contratos(proveedor_a.id, datos.CATEGORIA)) == 1
    # El usuario de la unidad B pide el mismo contrato (conociendo el id) y no lo recibe.
    assert herramientas_b.buscar_contratos(proveedor_a.id, datos.CATEGORIA) == []


def test_usuario_b_no_ve_proveedores_de_la_unidad_a(herramientas_b):
    assert herramientas_b.buscar_proveedor(datos.PROV_CONTRATO) is None


def test_usuario_b_si_ve_sus_propios_datos(herramientas_b):
    proveedor_b = herramientas_b.buscar_proveedor(datos.PROV_UNIDAD_B)
    assert proveedor_b is not None
    assert len(herramientas_b.buscar_contratos(proveedor_b.id, datos.CATEGORIA)) == 1


def test_buscar_proveedor_por_nif_y_sin_importar_mayusculas(herramientas_a):
    assert herramientas_a.buscar_proveedor("fk0000001a").nombre == datos.PROV_CONTRATO
    assert herramientas_a.buscar_proveedor("proveedor con contrato") is not None
