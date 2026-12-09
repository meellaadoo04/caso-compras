output "log_analytics_id" {
  description = "ID del workspace de Log Analytics."
  value       = azurerm_log_analytics_workspace.this.id
}

output "app_insights_connection_string" {
  description = "Cadena de conexión de Application Insights."
  value       = azurerm_application_insights.this.connection_string
  sensitive   = true
}
