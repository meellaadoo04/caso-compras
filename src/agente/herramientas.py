"""Herramientas (tools) que puede usar el agente.

Cada herramienta es un método con una tarea concreta. La clase se crea UNA VEZ POR PETICIÓN
con el empleado ya identificado en la base de datos:

    herramientas = Herramientas(repositorio, empleado)

Así la unidad de negocio sale SIEMPRE del empleado (dato verificado), nunca de un texto del
usuario ni del modelo de lenguaje. Ninguna herramienta recibe la unidad como argumento,
por lo que el modelo no puede ampliar su ámbito de datos.

NOTA: aquí no existe ninguna función para enviar correos. El borrador solo es texto.
"""

from agente import reglas
from agente.modelos import Borrador, Contrato, Decision, Empleado, Proveedor, Ruta, Solicitud
from agente.repositorio import Repositorio


class Herramientas:
    def __init__(self, repositorio: Repositorio, empleado: Empleado) -> None:
        self._repo = repositorio
        self._empleado = empleado

    def buscar_proveedor(self, nombre_o_nif: str) -> Proveedor | None:
        """Busca un proveedor por nombre o NIF, solo entre los de la unidad del usuario."""
        return self._repo.buscar_proveedor(nombre_o_nif.strip(), self._empleado.unidad_id)

    def comprobar_lista_negra(self, proveedor_id: str) -> bool:
        """True si el proveedor está bloqueado."""
        return self._repo.esta_en_lista_negra(proveedor_id)

    def buscar_contratos(self, proveedor_id: str, categoria: str) -> list[Contrato]:
        """Contratos del proveedor en la categoría, filtrados por la unidad del usuario."""
        return self._repo.buscar_contratos(proveedor_id, categoria, self._empleado.unidad_id)

    def evaluar_ruta(self, solicitud: Solicitud) -> Decision:
        """Reúne los datos con las otras herramientas y se los pasa al motor de reglas."""
        proveedor = self.buscar_proveedor(solicitud.proveedor)

        # Valores por defecto: si no hay proveedor, el motor de reglas pedirá revisión manual.
        en_lista_negra = False
        contratos: list[Contrato] = []
        compras_previas = []

        if proveedor is not None:
            en_lista_negra = self.comprobar_lista_negra(proveedor.id)
            contratos = self.buscar_contratos(proveedor.id, solicitud.categoria)
            if proveedor.nif:
                compras_previas = self._repo.compras_por_nif(proveedor.nif, solicitud.categoria)

        # Los parámetros (umbral y ventana) dependen de la sociedad de la unidad del usuario.
        parametros = None
        unidad = self._repo.obtener_unidad(self._empleado.unidad_id)
        if unidad is not None:
            parametros = self._repo.obtener_parametros(unidad.sociedad, solicitud.categoria)

        return reglas.evaluar_solicitud(
            solicitud, proveedor, en_lista_negra, contratos, compras_previas, parametros
        )

    def crear_borrador(self, solicitud: Solicitud, aprobado_por_usuario: bool) -> Borrador:
        """Genera el texto de un borrador de correo. NO envía nada."""
        # Sin aprobación explícita del usuario no se crea nada.
        if not aprobado_por_usuario:
            return Borrador(creado=False, motivo="Falta la aprobación explícita del usuario")

        # Volvemos a decidir con el motor de reglas (es determinista, da siempre lo mismo).
        decision = self.evaluar_ruta(solicitud)
        if decision.ruta not in (Ruta.RUTA_MENOR, Ruta.RUTA_LICITADA):
            return Borrador(creado=False, motivo=f"No se crea borrador porque la decisión es {decision.ruta.value}")

        asunto = f"Solicitud de compra - {solicitud.proveedor} - {solicitud.importe:.2f} EUR"
        lineas = [
            "Hola,",
            "",
            "Solicito tramitar la siguiente compra:",
            f"- Proveedor: {solicitud.proveedor}",
            f"- Categoría: {solicitud.categoria}",
            f"- Importe: {solicitud.importe:.2f} EUR",
            f"- Fecha: {solicitud.fecha.isoformat()}",
            "",
            f"Ruta según las reglas de compras: {decision.ruta.value}",
            f"Motivo: {decision.motivo}",
            "Pasos requeridos:",
        ]
        lineas += [f"  {n}. {paso}" for n, paso in enumerate(decision.pasos_requeridos, start=1)]
        lineas += ["", "(Borrador generado automáticamente. Revísalo y envíalo tú: el agente no envía correos.)"]

        return Borrador(creado=True, motivo="Borrador generado, no se ha enviado nada", asunto=asunto, cuerpo="\n".join(lineas))
