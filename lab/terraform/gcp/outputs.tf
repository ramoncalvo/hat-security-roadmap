output "public_ip" {
  description = "IP externa de la VM"
  value       = google_compute_instance.lab.network_interface[0].access_config[0].nat_ip
}

output "app_url" {
  description = "URL del gateway (tras instalar la app con docker compose)"
  value       = "http://${google_compute_instance.lab.network_interface[0].access_config[0].nat_ip}:8080"
}

output "ssh_command" {
  description = "Comando SSH"
  value       = "gcloud compute ssh cloudsec-lab --zone ${var.zone} --project ${var.project_id}"
}

output "open_app_ports" {
  description = "Estado de la regla insegura"
  value       = var.open_app_ports ? "8001-8005 ABIERTOS a 0.0.0.0/0 (inseguro)" : "solo 22 y 8080 desde tu IP"
}
