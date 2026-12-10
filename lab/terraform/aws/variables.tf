variable "aws_region" {
  description = "Región de AWS"
  type        = string
  default     = "us-east-1"
}

variable "allowed_cidr" {
  description = "Tu IP pública en notación /32 (acceso SSH y puerto 8080). Ej: 203.0.113.7/32"
  type        = string
}

variable "instance_type" {
  description = "Tipo de instancia (t3.micro entra en free tier)"
  type        = string
  default     = "t3.micro"
}

variable "ssh_key_name" {
  description = "Nombre de un key pair existente en EC2 (necesario para SSH/scp)"
  type        = string
  default     = null
}

variable "open_app_ports" {
  description = "PALANCA DE LAB: true abre los puertos 8001-8005 a 0.0.0.0/0 (inseguro a propósito)"
  type        = bool
  default     = false
}

variable "imdsv2_required" {
  description = "PALANCA DE LAB: true exige IMDSv2 (mitiga SSRF); false habilita IMDSv1 (vulnerable)"
  type        = bool
  default     = true
}

variable "attach_iam_role" {
  description = "Adjuntar rol IAM (S3 read-only) a la instancia, para el lab de robo de credenciales vía SSRF"
  type        = bool
  default     = true
}

# --------------------------------------------------------------------------
# Despliegue de la app (lo ejecuta el user_data al arrancar la VM)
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
