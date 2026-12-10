output "public_ip" {
  description = "IP pública de la instancia"
  value       = aws_instance.lab.public_ip
}

output "app_url" {
  description = "URL del gateway (tras instalar la app con docker compose)"
  value       = "http://${aws_instance.lab.public_ip}:8080"
}

output "ssh_command" {
  description = "Comando SSH (requiere ssh_key_name)"
  value       = var.ssh_key_name != null ? "ssh ec2-user@${aws_instance.lab.public_ip}" : "configura var.ssh_key_name para SSH"
}

output "imds_mode" {
  description = "Modo de metadata configurado"
  value       = var.imdsv2_required ? "IMDSv2 requerido (seguro)" : "IMDSv1 habilitado (vulnerable a SSRF)"
}

output "open_app_ports" {
  description = "Estado de la regla insegura"
  value       = var.open_app_ports ? "8001-8005 ABIERTOS a 0.0.0.0/0 (inseguro)" : "solo 22 y 8080 desde tu IP"
}
