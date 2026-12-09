variable "nombre_entorno" {
  description = "Nombre del entorno de Container Apps."
  type        = string
}

variable "nombre_app" {
  description = "Nombre del Container App."
  type        = string
}

variable "ubicacion" {
  description = "Región de Azure."
  type        = string
}

variable "grupo_recursos" {
  description = "Grupo de recursos donde se crea."
  type        = string
}

variable "log_analytics_id" {
  description = "ID del workspace de Log Analytics donde se envían los logs."
  type        = string
}

variable "identidad_id" {
  description = "ID de la identidad administrada asignada por el usuario."
  type        = string
}

variable "registro_servidor" {
  description = "Dirección del Container Registry (por ejemplo nombre.azurecr.io)."
  type        = string
}

variable "imagen" {
  description = "Imagen de contenedor completa."
  type        = string
}

variable "puerto" {
  description = "Puerto en el que escucha la API."
  type        = number
}

variable "cpu" {
  description = "CPU del contenedor."
  type        = number
}

variable "memoria" {
  description = "Memoria del contenedor."
  type        = string
}

variable "min_replicas" {
  description = "Mínimo de réplicas."
  type        = number
}

variable "max_replicas" {
  description = "Máximo de réplicas."
  type        = number
}

variable "variables_entorno" {
  description = "Variables de entorno no secretas."
  type        = map(string)
  default     = {}
}

variable "keyvault_uri" {
  description = "URL del Key Vault de donde se leen los secretos."
  type        = string
}

variable "secretos" {
  description = "Clave = nombre de la variable de entorno; valor = nombre del secreto en Key Vault."
  type        = map(string)
  default     = {}
}

variable "app_insights_connection_string" {
  description = "Cadena de conexión de Application Insights."
  type        = string
  sensitive   = true
}

variable "tags" {
  description = "Etiquetas."
  type        = map(string)
  default     = {}
}
