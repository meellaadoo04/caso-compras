# Despliegue del agente de compras en Azure.
# Este archivo solo "orquesta": decide los nombres y conecta los módulos entre sí.
# Cada módulo (en ./modules) se encarga de un trozo de la infraestructura.
#
# Orden lógico:
#   grupo de recursos -> identity -> (observability, container_registry, keyvault) -> container_app

data "azurerm_client_config" "actual" {}

locals {
  base = "${var.proyecto}-${var.entorno}"

  # Todos los nombres salen de aquí: así se ven juntos y siguen la misma convención.
  nombres = {
    grupo     = "rg-${local.base}"
    identidad = "id-${local.base}"
    log       = "log-${local.base}"
    appi      = "appi-${local.base}"
    keyvault  = "kv-${local.base}-${var.sufijo_unico}"
    acr       = replace("acr${var.proyecto}${var.entorno}${var.sufijo_unico}", "-", "")
    cae       = "cae-${local.base}"
    app       = "ca-${local.base}"
  }

  tags = merge(var.tags, {
    proyecto = var.proyecto
    entorno  = var.entorno
  })
}

resource "azurerm_resource_group" "principal" {
  name     = local.nombres.grupo
  location = var.ubicacion
  tags     = local.tags
}

# 1. Identidad de la aplicación (sin contraseñas). Se crea primero para poder darle permisos.
module "identity" {
  source         = "./modules/identity"
  nombre         = local.nombres.identidad
  ubicacion      = var.ubicacion
  grupo_recursos = azurerm_resource_group.principal.name
  tags           = local.tags
}

# 2. Logs y telemetría.
module "observability" {
  source               = "./modules/observability"
  nombre_log_analytics = local.nombres.log
  nombre_app_insights  = local.nombres.appi
  ubicacion            = var.ubicacion
  grupo_recursos       = azurerm_resource_group.principal.name
  tags                 = local.tags
}

# 3. Registro de imágenes. La identidad recibe el rol AcrPull (solo descargar).
module "container_registry" {
  source              = "./modules/container_registry"
  nombre              = local.nombres.acr
  ubicacion           = var.ubicacion
  grupo_recursos      = azurerm_resource_group.principal.name
  principal_id_lector = module.identity.principal_id
  tags                = local.tags
}

# 4. Key Vault. La identidad recibe el rol Key Vault Secrets User (solo leer secretos).
module "keyvault" {
  source              = "./modules/keyvault"
  nombre              = local.nombres.keyvault
  ubicacion           = var.ubicacion
  grupo_recursos      = azurerm_resource_group.principal.name
  tenant_id           = data.azurerm_client_config.actual.tenant_id
  principal_id_lector = module.identity.principal_id
  proteccion_purga    = var.keyvault_proteccion_purga
  tags                = local.tags
}

# 5. La aplicación (API en un contenedor).
module "container_app" {
  source                         = "./modules/container_app"
  nombre_entorno                 = local.nombres.cae
  nombre_app                     = local.nombres.app
  ubicacion                      = var.ubicacion
  grupo_recursos                 = azurerm_resource_group.principal.name
  log_analytics_id               = module.observability.log_analytics_id
  identidad_id                   = module.identity.id
  registro_servidor              = module.container_registry.login_server
  imagen                         = var.imagen_contenedor
  puerto                         = var.puerto_contenedor
  cpu                            = var.cpu
  memoria                        = var.memoria
  min_replicas                   = var.min_replicas
  max_replicas                   = var.max_replicas
  variables_entorno              = merge(var.datos_entorno, var.entorno_app)
  keyvault_uri                   = module.keyvault.vault_uri
  secretos                       = var.secretos_app
  app_insights_connection_string = module.observability.app_insights_connection_string
  tags                           = local.tags

  # Los permisos (roles) deben existir antes de que la app intente descargar la imagen o leer secretos.
  depends_on = [module.container_registry, module.keyvault]
}
