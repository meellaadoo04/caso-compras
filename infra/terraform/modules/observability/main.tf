# Módulo: observabilidad.
# - Log Analytics: almacén central de logs.
# - Application Insights: telemetría de la aplicación (peticiones, errores, tiempos),
#   conectado a ese mismo almacén ("workspace-based").

resource "azurerm_log_analytics_workspace" "this" {
  name                = var.nombre_log_analytics
  location            = var.ubicacion
  resource_group_name = var.grupo_recursos
  sku                 = "PerGB2018"
  retention_in_days   = var.retencion_dias
  tags                = var.tags
}

resource "azurerm_application_insights" "this" {
  name                = var.nombre_app_insights
  location            = var.ubicacion
  resource_group_name = var.grupo_recursos
  workspace_id        = azurerm_log_analytics_workspace.this.id
  application_type    = "web"
  tags                = var.tags
}
