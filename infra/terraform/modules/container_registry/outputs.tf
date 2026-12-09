output "id" {
  description = "ID del ACR."
  value       = azurerm_container_registry.this.id
}

output "login_server" {
  description = "Dirección del registro (por ejemplo nombre.azurecr.io)."
  value       = azurerm_container_registry.this.login_server
}
