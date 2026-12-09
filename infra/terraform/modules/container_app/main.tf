# Módulo: aplicación.
# - Entorno de Container Apps: la "plataforma" donde corren los contenedores; envía sus logs a Log Analytics.
# - Container App: ejecuta la API con la identidad administrada del usuario.
#
# Cómo accede a los secretos: el Container App declara cada secreto como una REFERENCIA a Key Vault
# (key_vault_secret_id) y lo lee con su identidad. En el código Terraform solo hay NOMBRES de
# secretos, nunca valores.

locals {
  # Nombre del secreto dentro del Container App: minúsculas y guiones.
  # Ejemplo: AZURE_OPENAI_API_KEY -> azure-openai-api-key
  nombres_secretos = { for clave in keys(var.secretos) : clave => lower(replace(clave, "_", "-")) }
}

resource "azurerm_container_app_environment" "this" {
  name                       = var.nombre_entorno
  location                   = var.ubicacion
  resource_group_name        = var.grupo_recursos
  log_analytics_workspace_id = var.log_analytics_id
  tags                       = var.tags
}

resource "azurerm_container_app" "this" {
  name                         = var.nombre_app
  container_app_environment_id = azurerm_container_app_environment.this.id
  resource_group_name          = var.grupo_recursos
  revision_mode                = "Single"
  tags                         = var.tags

  # La app se identifica con la identidad administrada creada por el usuario.
  identity {
    type         = "UserAssigned"
    identity_ids = [var.identidad_id]
  }

  # Descarga la imagen del ACR con esa identidad (rol AcrPull), sin usuario ni contraseña.
  registry {
    server   = var.registro_servidor
    identity = var.identidad_id
  }

  # Un secreto del Container App por cada secreto de Key Vault.
  dynamic "secret" {
    for_each = var.secretos
    content {
      name                = local.nombres_secretos[secret.key]
      identity            = var.identidad_id
      key_vault_secret_id = "${trimsuffix(var.keyvault_uri, "/")}/secrets/${secret.value}"
    }
  }

  ingress {
    external_enabled = true
    target_port      = var.puerto

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    min_replicas = var.min_replicas
    max_replicas = var.max_replicas

    container {
      name   = "api"
      image  = var.imagen
      cpu    = var.cpu
      memory = var.memoria

      # Variables de entorno normales (datos, configuración...).
      dynamic "env" {
        for_each = var.variables_entorno
        content {
          name  = env.key
          value = env.value
        }
      }

      # Variables de entorno cuyo valor viene de un secreto de Key Vault.
      dynamic "env" {
        for_each = var.secretos
        content {
          name        = env.key
          secret_name = local.nombres_secretos[env.key]
        }
      }

      # Se pasa aparte (no dentro del mapa anterior) porque es un valor sensible.
      env {
        name  = "APPLICATIONINSIGHTS_CONNECTION_STRING"
        value = var.app_insights_connection_string
      }
    }
  }
}
