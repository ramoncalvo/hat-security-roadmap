output "public_ip" {
  description = "IP pública de la VM"
  value       = azurerm_public_ip.lab.ip_address
}

output "app_url" {
  description = "URL del gateway (tras instalar la app con docker compose)"
  value       = "http://${azurerm_public_ip.lab.ip_address}:8080"
}

output "ssh_command" {
  description = "Comando SSH"
  value       = "ssh ${var.admin_username}@${azurerm_public_ip.lab.ip_address}"
}

output "open_app_ports" {
  description = "Estado de la regla insegura"
  value       = var.open_app_ports ? "8001-8005 ABIERTOS a Internet (inseguro)" : "solo 22 y 8080 desde tu IP"
}
