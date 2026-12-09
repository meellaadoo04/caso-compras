# DECISIONES

Documento corto con las decisiones tomadas, sus trade-offs, los supuestos y lo que haría con más tiempo.

## 1. Principio de diseño

**Las reglas son código; el modelo de lenguaje solo redacta.** Un LLM no es fiable para decisiones de cumplimiento (puede equivocarse o ser manipulado con un texto). Por eso:

- `reglas.py` es una función pura (sin LLM, sin base de datos, sin red): mismos datos, misma decisión. Se prueba con tests rápidos.
- El agente sigue un **pipeline fijo en código** (empleado → decidir ruta → borrador → redactar). El LLM recibe la decisión *ya tomada*. No elige herramientas.
- La respuesta JSON lleva la decisión estructurada (fuente de verdad) y, aparte, el texto del LLM (solo forma).

*Trade-off:* un agente con tool-calling real sería más flexible para conversar, pero más difícil de probar, de auditar y de defender. Aquí la prioridad es el control.

## 2. Decisiones principales

| Tema | Decisión | Por qué / trade-off |
|---|---|---|
| Fuente de datos | **SQLite** detrás de la interfaz `Repositorio` | Viene con Python, no necesita cuenta ni instalación, el enunciado lo permite. Databricks sería el destino real: bastaría otra clase con los mismos métodos. No sirve para concurrencia ni escrituras. |
| Permisos | El filtro por unidad está en el **repositorio** (SQL) y la unidad sale del empleado en la BD | Un prompt no es un control de seguridad. Las herramientas no reciben la unidad como argumento, así que el modelo no puede ampliarla. La API rechaza campos no previstos (`extra="forbid"`). |
| Lista negra | Se consulta **sin filtrar por unidad** | Es un control de seguridad: un bloqueo debe aplicarse siempre. Si el proveedor no existe, se trata como bloqueado (fail-closed). |
| Fraccionamiento | Se suma por **NIF** y en **todas las unidades**, en una ventana de 60 días (inclusive) | Evita dar de alta dos veces al mismo proveedor o comprar desde otra unidad para saltarse el umbral. Sin NIF no se puede garantizar que sea el mismo proveedor → `REVISION_MANUAL`. |
| Datos incompletos | Siempre `REVISION_MANUAL` (fail-closed) | Proveedor no encontrado/no visible, sin NIF, sin parámetros o importe inválido: parar y pedir revisión humana es más seguro que decidir con datos a medias. |
| Orden de reglas | Lista negra antes que datos incompletos | Un proveedor bloqueado y sin NIF debe ser `BLOQUEADO`, que es la respuesta más firme. |
| Borrador | `aprobado_por_usuario` es un booleano del JSON, no se deduce del texto | El texto del usuario nunca puede "aprobar". En el código no existe ninguna función que envíe correos. No se crea borrador si la decisión es `BLOQUEADO` o `REVISION_MANUAL`. |
| Importes | `float` | Simplicidad. En producción usaría `Decimal` o céntimos enteros para evitar errores de redondeo. |
| LLM | Interfaz `LLM` con dos implementaciones: doble determinista (por defecto) y Azure OpenAI (variables de entorno) | Los tests no necesitan credenciales. Si el LLM real falla, se devuelve el texto fijo: la decisión no depende de él. |
| `modelos.py` | Archivo añadido sobre la estructura pedida | Evita que `reglas.py` dependa de la capa de base de datos. |
| Endpoint | `POST /consulta` con campos estructurados + `mensaje` libre | Extraer importe y proveedor de texto libre exigiría un LLM y no sería testeable sin credenciales. |

## 3. Terraform

| Tema | Decisión | Por qué |
|---|---|---|
| Servicio | **Azure Container Apps** | Ejecuta un contenedor sin gestionar servidores, escala a cero y soporta identidades administradas y referencias a Key Vault. |
| Módulos | `identity`, `observability`, `container_registry`, `keyvault`, `container_app` | Cada uno hace una cosa y se reutiliza. La raíz solo decide nombres y conecta módulos. |
| Entornos | Mismo código; cambian `envs/<entorno>/*.tfvars` y `backend.hcl` | Evita copiar y pegar y que dev y pre se desalineen. Estados separados por entorno. |
| Identidad | **User-assigned managed identity** | Se crea antes que la app, así se le dan permisos antes de arrancar; no hay contraseñas. |
| RBAC mínimo | Solo `AcrPull` (ACR) y `Key Vault Secrets User` (Key Vault) | La identidad puede descargar imágenes y leer secretos; nada más. |
| Secretos | Ningún valor en código ni en tfvars. `secretos_app` solo contiene **nombres**; el Container App referencia el secreto de Key Vault (`key_vault_secret_id`) | El valor lo carga una persona o un pipeline aparte. |
| Estado | Backend `azurerm` en Azure Storage, con configuración parcial (`backend.hcl`) | Estado compartido, con bloqueo y fuera del repositorio. La cuenta de almacenamiento no la crea este código (es un paso previo, único). |
| SQLite en Azure | La BD va **dentro de la imagen** (solo demo) | Es de solo lectura y los datos son ficticios. En un sistema real la fuente de datos sería externa (Databricks) y se accedería con variables y la identidad. |

## 4. Supuestos

- Cada unidad pertenece a **una sola sociedad**; los parámetros (umbral, ventana) se buscan por sociedad y categoría.
- Un proveedor pertenece a la unidad que lo dio de alta (`proveedores.unidad_id`). Ese es el significado de "ver solo proveedores de su unidad".
- "Contrato vigente" = estado `VIGENTE` y fecha de la solicitud entre inicio y fin.
- Con ruta licitada, el contrato vigente no cambia el resultado (el enunciado solo lo relaciona con las 4 ofertas).
- "Aprobado por el usuario" significa que el usuario ha visto la decisión y pide generar el borrador.
- La identidad del usuario (`empleado_id`) llega en el JSON. En producción vendría de un token validado (Microsoft Entra ID), no de un campo que el cliente pueda inventar.
- Los datos de ejemplo están calculados respecto a una "fecha de hoy" fija (2026-06-30), para que sean reproducibles.

## 5. Qué haría con más tiempo

1. **Autenticación real**: validar el token de Entra ID y sacar de él al empleado.
2. **Databricks** (tabla Delta con catálogo y esquema propios) como adaptador de `Repositorio`, con el proveedor `databricks` en Terraform.
3. **Auditoría**: guardar cada decisión (entrada, datos usados, regla aplicada) para poder explicarla después.
4. **`Decimal` para los importes** y fechas con zona horaria.
5. **Observabilidad en el código**: instrumentar la API con OpenTelemetry hacia Application Insights (la infraestructura ya existe).
6. **Terraform**: red privada y endpoints privados para Key Vault y ACR, `terraform plan` en un pipeline de CI, tests de los módulos y un script que cree el backend de estado.
7. **Tests**: pruebas basadas en propiedades para el fraccionamiento (por ejemplo, con Hypothesis) y pruebas de contrato contra el LLM real.
8. **Límites y abuso**: limitar peticiones por usuario y guardar un registro de intentos de inyección.
