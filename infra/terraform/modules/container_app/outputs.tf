output "url" {
  description = "URL pública de la API."
  value       = "https://${azurerm_container_app.this.ingress[0].fqdn}"
}
