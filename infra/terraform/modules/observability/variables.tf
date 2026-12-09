variable "nombre_log_analytics" {
  description = "Nombre del workspace de Log Analytics."
  type        = string
}

variable "nombre_app_insights" {
  description = "Nombre de Application Insights."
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

variable "retencion_dias" {
  description = "Días que se conservan los logs."
  type        = number
  default     = 30
}

variable "tags" {
  description = "Etiquetas."
  type        = map(string)
  default     = {}
}
