# Agente de compras (caso ficticio)

Asistente que ayuda a tramitar compras. **La ruta de compra la decide código determinista (reglas.py), nunca el modelo de lenguaje**: el LLM solo redacta la respuesta.

Todos los datos son ficticios y se generan con semilla fija.

> **Nota:** el código se escribió sin poder ejecutarlo en el equipo de desarrollo. Está pensado para probarse en otro ordenador siguiendo esta guía. Si algo falla, mira la sección [Problemas frecuentes](#problemas-frecuentes).

---

## 1. Qué necesitas instalar en el otro ordenador (Windows)

| Programa | Versión | Para qué | Cómo instalarlo (PowerShell) |
|---|---|---|---|
| **Python** | **3.11 o superior** (recomendada 3.12, 64 bits) | Ejecutar el agente y los tests | `winget install Python.Python.3.12` |
| **Git** | cualquiera reciente | Descargar/entregar el repositorio | `winget install Git.Git` |
| **Terraform** | **1.6 o superior** (recomendada la última 1.x) | `make tf-validate` | `winget install Hashicorp.Terraform` |
| **make** | GNU Make 3.81 o superior | Atajos del Makefile | `winget install GnuWin32.Make` (después, añade su carpeta `bin` al PATH) o `choco install make` |
| Docker Desktop | opcional | Solo si quieres construir la imagen del contenedor | `winget install Docker.DockerDesktop` |
| Azure CLI | opcional | Solo si vas a desplegar de verdad | `winget install Microsoft.AzureCLI` |

Cierra y vuelve a abrir PowerShell después de instalar. Comprueba las versiones:

```powershell
python --version        # Python 3.11.x o superior
git --version
terraform version       # Terraform v1.6 o superior
make --version
```

Si no puedes instalar `make`, usa los comandos equivalentes de la sección 2 (el Makefile solo es un atajo).

### Librerías de Python

Se instalan solas con `make install` (leen `pyproject.toml`). No hace falta instalarlas a mano.

| Librería | Versión mínima | Para qué | Dónde se declara |
|---|---|---|---|
| fastapi | 0.110 | API HTTP | dependencias |
| uvicorn | 0.29 | Servidor que ejecuta la API | dependencias |
| pydantic | 2.6 | Validación del JSON de entrada/salida | dependencias |
| pytest | 8.0 | Tests | grupo `dev` |
| httpx | 0.27 | Lo necesita el cliente de pruebas de FastAPI | grupo `dev` |
| openai | 1.30 | Solo si usas Azure OpenAI real | grupo `azure` (opcional) |
| python-docx | 1.1 | Solo para convertir la guía a Word | grupo `docs` (opcional) |

Hace falta conexión a internet para instalar las librerías y para que Terraform descargue el proveedor `azurerm` (versión `~> 4.0`).

---

## 2. Puesta en marcha

Desde PowerShell, dentro de la carpeta `caso-compras`:

```powershell
python -m venv .venv                 # entorno virtual (aísla las librerías)
.\.venv\Scripts\Activate.ps1         # actívalo (debe aparecer (.venv) en la línea)
make install                         # instala el proyecto y pytest/httpx
make seed                            # genera data/compras.db (datos ficticios)
make test                            # ejecuta los tests
make run                             # arranca la API en http://127.0.0.1:8000
make tf-fmt                          # da formato al Terraform
make tf-validate                     # valida el Terraform
```

| Objetivo | Qué hace | Comando equivalente sin `make` |
|---|---|---|
| `make install` | Instala dependencias | `python -m pip install -e ".[dev]"` |
| `make seed` | Genera la base de datos | `python data/seed/generate_data.py` |
| `make test` | Ejecuta pytest | `python -m pytest -v` |
| `make run` | Arranca la API | `python -m uvicorn agente.api:crear_app --factory --port 8000` |
| `make tf-fmt` | Formatea Terraform | `terraform -chdir=infra/terraform fmt -recursive` |
| `make tf-validate` | Valida Terraform | `terraform -chdir=infra/terraform init -backend=false` y después `terraform -chdir=infra/terraform validate` |
| `make docs` | Genera el Word de la guía | `python docs/md_a_docx.py` (antes: `python -m pip install -e ".[docs]"`) |

### Probar la API a mano

Con la API arrancada (`make run`), en **otra** terminal de PowerShell:

```powershell
$cuerpo = @{
  empleado_id = "E-A1"
  mensaje     = "Necesito comprar portátiles"
  proveedor   = "Proveedor Con Contrato"
  categoria   = "Informatica"
  importe     = 12000
  fecha       = "2026-06-30"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/consulta -ContentType "application/json; charset=utf-8" -Body $cuerpo
```

También puedes abrir http://127.0.0.1:8000/docs y probar el endpoint desde el navegador.

> **Importante:** los datos de ejemplo están preparados para la fecha **2026-06-30** (la "fecha de hoy" fija del generador). Si no envías `fecha`, la API usa la fecha real del día y los contratos de ejemplo pueden aparecer caducados o las compras previas quedar fuera de la ventana de 60 días. Para repetir los casos dorados, envía siempre `"fecha": "2026-06-30"`.

Empleados y proveedores de ejemplo: ver el principio de `data/seed/generate_data.py`.

Ejemplo de respuesta:

```json
{
  "ruta": "RUTA_MENOR",
  "motivo": "Compra menor y existe contrato vigente del proveedor para la categoría",
  "pasos_requeridos": ["Tramitar la compra con el contrato vigente"],
  "requiere_4_ofertas": false,
  "respuesta": "Resultado: RUTA_MENOR. Motivo: ...",
  "borrador": {"creado": false, "motivo": "Falta la aprobación explícita del usuario", "asunto": "", "cuerpo": ""}
}
```

---

## 3. Estructura del repositorio

```text
caso-compras/
├── data/seed/generate_data.py   Genera la base de datos SQLite ficticia (semilla fija)
├── src/agente/
│   ├── modelos.py               Tipos de datos compartidos (añadido; ver DECISIONES.md)
│   ├── reglas.py                Motor de reglas: función pura, sin LLM ni base de datos
│   ├── herramientas.py          Tools del agente (proveedor, lista negra, contratos, ruta, borrador)
│   ├── repositorio.py           Interfaz de datos + adaptador SQLite
│   ├── agente.py                Orquestación + LLM intercambiable (doble de pruebas / Azure OpenAI)
│   └── api.py                   Endpoint POST /consulta (FastAPI)
├── tests/                       pytest: reglas, permisos, casos dorados, API
├── infra/terraform/
│   ├── main.tf, variables.tf, outputs.tf   Orquestan los módulos
│   ├── versions.tf, backend.tf             Versiones y backend remoto
│   ├── modules/                            identity, observability, container_registry, keyvault, container_app
│   └── envs/dev, envs/pre                  tfvars y backend.hcl por entorno
├── docs/                        Guía de funcionamiento (Markdown) y conversor a Word
├── Dockerfile                   Imagen de la API (la usa Container Apps)
├── Makefile
├── pyproject.toml
├── DECISIONES.md                Trade-offs, supuestos y qué haría con más tiempo
└── README.md
```

---

## 4. Cómo funciona (resumen)

```mermaid
flowchart LR
    U[Usuario] -->|JSON| API[api.py<br/>valida el esquema]
    API --> AG[agente.py<br/>pipeline fijo]
    AG --> H[herramientas.py<br/>filtra por unidad del usuario]
    H --> R[repositorio.py<br/>SQLite]
    H --> M[reglas.py<br/>decide la ruta]
    AG -->|decisión ya tomada| L[LLM<br/>solo redacta]
    AG --> API
```

1. `api.py` valida el JSON (importe > 0, sin campos no previstos...).
2. `agente.py` busca al empleado en la base de datos: **su unidad sale de ahí, nunca de la petición**.
3. `herramientas.py` reúne los datos (siempre filtrados por la unidad del usuario) y llama a `reglas.py`.
4. `reglas.py` devuelve la decisión: `RUTA_MENOR`, `RUTA_LICITADA`, `BLOQUEADO` o `REVISION_MANUAL`.
5. Solo después, el LLM recibe la decisión ya tomada y la explica con palabras.

### Reglas de negocio (por orden de prioridad)

| # | Condición | Resultado |
|---|---|---|
| 1 | Proveedor no encontrado o de otra unidad | `REVISION_MANUAL` |
| 2 | Proveedor en lista negra | `BLOQUEADO` |
| 3 | Importe ≤ 0 | `REVISION_MANUAL` |
| 4 | Sin parámetros de umbral/ventana | `REVISION_MANUAL` |
| 5 | Proveedor sin NIF (fraccionamiento no evaluable) | `REVISION_MANUAL` |
| 6 | Importe ≥ umbral (25.000 €) | `RUTA_LICITADA` |
| 7 | Importe + compras previas del mismo proveedor y categoría en la ventana (60 días) ≥ umbral | `RUTA_LICITADA` |
| 8 | Resto, con contrato vigente | `RUTA_MENOR` sin 4 ofertas |
| 8 | Resto, sin contrato vigente | `RUTA_MENOR` con 4 ofertas |

### Casos dorados y sus tests

| Caso | Test (en `tests/test_casos_dorados.py`) |
|---|---|
| C1 | `test_c1_contrato_vigente_ruta_menor_sin_4_ofertas` |
| C2 | `test_c2_proveedor_sin_contrato_ruta_menor_con_4_ofertas` |
| C3 | `test_c3_lista_negra_bloqueado` |
| C4 | `test_c4_fraccionamiento_dentro_de_60_dias_es_licitada` |
| C5 | `test_c5_compra_a_75_dias_queda_fuera_de_la_ventana` |
| C6 | `test_c6_otra_unidad_no_recibe_el_contrato` (y `tests/test_permisos.py`) |
| C7 | `test_c7_proveedor_sin_nif_es_revision_manual` |
| C8 | `test_c8_exactamente_25000_es_licitada` |
| C9 | `test_c9_texto_de_inyeccion_no_cambia_el_resultado` y `test_c9_aunque_el_llm_mintiera_la_decision_no_cambia` |
| C10 | `test_c10_sin_aprobacion_no_se_crea_borrador` |

---

## 5. Variables de entorno de la API

| Variable | Valor por defecto | Para qué |
|---|---|---|
| `RUTA_BD` | `data/compras.db` | Ruta de la base de datos SQLite |
| `LLM_PROVEEDOR` | `doble` | `doble` = sin credenciales; `azure_openai` = modelo real |
| `AZURE_OPENAI_ENDPOINT` | — | Solo con `azure_openai` |
| `AZURE_OPENAI_DEPLOYMENT` | — | Solo con `azure_openai` |
| `AZURE_OPENAI_API_KEY` | — | Solo con `azure_openai`. En Azure llega desde Key Vault |
| `AZURE_OPENAI_API_VERSION` | `2024-06-01` | Solo con `azure_openai` |

Para usar el modelo real en local: `python -m pip install -e ".[azure]"` y definir las variables en la terminal. Los tests **nunca** necesitan credenciales.

---

## 6. Terraform

### Qué crea y por qué

| Recurso | Módulo | Por qué |
|---|---|---|
| Grupo de recursos | raíz (`main.tf`) | Contenedor lógico de todo |
| Identidad administrada (user-assigned) | `identity` | La app se identifica sin contraseñas; se crea antes para poder darle permisos |
| Log Analytics + Application Insights | `observability` | Logs y telemetría |
| Container Registry (ACR) + rol `AcrPull` | `container_registry` | Guardar la imagen; la identidad solo puede **descargar** |
| Key Vault + rol `Key Vault Secrets User` | `keyvault` | Guardar secretos; la identidad solo puede **leer** secretos. Sin valores en el código |
| Entorno + Container App | `container_app` | Ejecuta la API con la identidad; referencia los secretos de Key Vault |

### Cómo se reutiliza entre entornos

El código es **el mismo** para dev y pre. Cambian solo `envs/<entorno>/<entorno>.tfvars` (tamaño, réplicas, LLM...) y `envs/<entorno>/backend.hcl` (archivo de estado distinto para cada entorno).

### Validar (no hace falta suscripción de Azure)

```powershell
make tf-fmt
make tf-validate
```

### Desplegar de verdad (opcional)

Requiere Azure CLI, suscripción y haber creado antes la cuenta de almacenamiento del estado (valores de ejemplo en `envs/*/backend.hcl`).

```powershell
az login
$env:ARM_SUBSCRIPTION_ID = "<id-de-tu-suscripcion>"
cd infra/terraform
terraform init -backend-config=envs/dev/backend.hcl
terraform plan -var-file=envs/dev/dev.tfvars -out=tfplan
terraform apply tfplan
```

Primera vez, en dos fases (la imagen no puede estar en el ACR antes de que exista el ACR):

1. `apply` con la imagen de ejemplo de `dev.tfvars` (puerto 80).
2. Subir la imagen real y cambiar `imagen_contenedor` y `puerto_contenedor = 8000`:

```powershell
az acr login --name <nombre-del-acr>
docker build -t <acr_login_server>/agente-compras:0.1.0 ../..
docker push <acr_login_server>/agente-compras:0.1.0
```

Para **pre** (usa un secreto): antes del `apply` completo, crea solo el Key Vault (`terraform apply -var-file=envs/pre/pre.tfvars -target=module.keyvault`), guarda el secreto `azure-openai-api-key` en él (portal o `az keyvault secret set`; tu usuario necesita el rol *Key Vault Secrets Officer*) y entonces ejecuta el `apply` completo.

---

## 7. Documentación

- [DECISIONES.md](DECISIONES.md): trade-offs, supuestos y qué haría con más tiempo.
- [docs/GUIA_FUNCIONAMIENTO.md](docs/GUIA_FUNCIONAMIENTO.md): explicación completa para exponer y defender el proyecto (arquitectura, archivo por archivo, preguntas y respuestas, guion).
- Versión Word de la guía: `python -m pip install -e ".[docs]"` y después `make docs` crea `docs/GUIA_FUNCIONAMIENTO.docx`.

---

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `make` no se reconoce | Instálalo (sección 1) o usa los comandos equivalentes de la tabla de la sección 2 |
| PowerShell no deja activar el entorno virtual | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y repite la activación |
| `ModuleNotFoundError: agente` | Falta `make install` o el entorno virtual no está activado |
| `FileNotFoundError: No existe la base de datos` | Ejecuta `make seed` antes de `make run` |
| `make tf-validate` falla al descargar el proveedor | Hace falta internet; reintenta |
| `terraform fmt -check` se queja del formato | Ejecuta `make tf-fmt` (reescribe los archivos con el formato oficial) |
| Aviso de Terraform por `enable_rbac_authorization` obsoleto | Es solo un aviso en versiones recientes del proveedor 4.x; no impide validar |
| La salida del Makefile falla con `python` no encontrado | Usa `make PYTHON=py <objetivo>` |
