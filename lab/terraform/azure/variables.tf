variable "location" {
  description = "Región de Azure"
  type        = string
  default     = "eastus"
}

variable "allowed_cidr" {
  description = "Tu IP pública en notación /32 (acceso SSH y puerto 8080). Ej: 203.0.113.7/32"
  type        = string
}

variable "vm_size" {
  description = "Tamaño de la VM (Standard_B2s es económico)"
  type        = string
  default     = "Standard_B2s"
}

variable "admin_username" {
  description = "Usuario administrador de la VM"
  type        = string
  default     = "azureuser"
}

variable "ssh_public_key_path" {
  description = "Ruta a tu clave pública SSH"
  type        = string
  default     = "~/.ssh/id_rsa.pub"
}

variable "open_app_ports" {
  description = "PALANCA DE LAB: true abre los puertos 8001-8005 a Internet (inseguro a propósito)"
  type        = bool
  default     = false
}

# --------------------------------------------------------------------------
# Despliegue de la app (lo ejecuta cloud-init al arrancar la VM)
# --------------------------------------------------------------------------
variable "repo_url" {
  description = "Repo git a clonar en la VM (debe ser público; contiene el directorio lab/)"
  type        = string
  default     = "https://github.com/ramoncalvo/hat-security-roadmap.git"
}

variable "repo_ref" {
  description = "Rama o ref de git a clonar"
  type        = string
  default     = "main"
}

variable "security_mode" {
  description = "Modo de la app: vulnerable | hardened"
  type        = string
  default     = "vulnerable"

  validation {
    condition     = contains(["vulnerable", "hardened"], var.security_mode)
    error_message = "security_mode debe ser \"vulnerable\" o \"hardened\"."
  }
}

variable "jwt_secret" {
  description = "Secreto JWT para modo hardened (vacío = se genera uno aleatorio)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "service_token" {
  description = "Token servicio-a-servicio (vacío = se genera uno aleatorio)"
  type        = string
  default     = ""
  sensitive   = true
}

variable "webhook_secret" {
  description = "Secreto HMAC del webhook (vacío = se genera uno aleatorio)"
  type        = string
  default     = ""
  sensitive   = true
}
