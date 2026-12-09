output "grupo_recursos" {
  description = "Nombre del grupo de recursos."
  value       = azurerm_resource_group.principal.name
}

output "url_api" {
  description = "URL pública de la API."
  value       = module.container_app.url
}

output "acr_login_server" {
  description = "Dirección del registro donde subir la imagen de contenedor."
  value       = module.container_registry.login_server
}

output "keyvault_uri" {
  description = "URL del Key Vault (aquí se cargan los secretos a mano o desde un pipeline)."
  value       = module.keyvault.vault_uri
}

output "identidad_client_id" {
  description = "Client ID de la identidad administrada de la app."
  value       = module.identity.client_id
}
