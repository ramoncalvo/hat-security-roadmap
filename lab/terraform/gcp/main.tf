terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

# --------------------------------------------------------------------------
# Identidad: service account de la VM (objetivo del lab de SSRF a metadata)
# --------------------------------------------------------------------------
resource "google_service_account" "lab" {
  account_id   = "cloudsec-lab-vm"
  display_name = "CloudSec Lab VM"
}

resource "google_project_iam_member" "storage_viewer" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.lab.email}"
}

# --------------------------------------------------------------------------
# Firewall de VPC: se aplican por network tag "lab-frontend"
# --------------------------------------------------------------------------
resource "google_compute_firewall" "base" {
  name        = "cloudsec-lab-base"
  network     = "default"
  target_tags = ["lab-frontend"]

  source_ranges = [var.allowed_cidr]
  allow {
    protocol = "tcp"
    ports    = ["22", "8080"]
  }
}

# PALANCA DE LAB: regla insegura a propósito (open_app_ports=true)
resource "google_compute_firewall" "open_app_ports" {
  count = var.open_app_ports ? 1 : 0

  name        = "cloudsec-lab-inseguro"
  network     = "default"
  target_tags = ["lab-frontend"]
  description = "INSEGURO - microservicios expuestos a Internet (lab de firewall)"

  source_ranges = ["0.0.0.0/0"]
  allow {
    protocol = "tcp"
    ports    = ["8001-8005"]
  }
}

# --------------------------------------------------------------------------
# Secretos de la app: si no se proporcionan, se generan aleatorios
# --------------------------------------------------------------------------
resource "random_password" "jwt" {
  length  = 48
  special = false
}

resource "random_password" "service" {
  length  = 32
  special = false
}

resource "random_password" "webhook" {
  length  = 32
  special = false
}

locals {
  jwt_secret     = var.jwt_secret != "" ? var.jwt_secret : random_password.jwt.result
  service_token  = var.service_token != "" ? var.service_token : random_password.service.result
  webhook_secret = var.webhook_secret != "" ? var.webhook_secret : random_password.webhook.result
}

# --------------------------------------------------------------------------
# Instancia
# --------------------------------------------------------------------------
resource "google_compute_instance" "lab" {
  name         = "cloudsec-lab"
  machine_type = var.machine_type
  zone         = var.zone
  tags         = ["lab-frontend"]

  boot_disk {
    initialize_params {
      image = "debian-cloud/debian-12"
    }
  }

  network_interface {
    network = "default"
    access_config {} # IP externa efímera
  }

  service_account {
    email  = google_service_account.lab.email
    scopes = ["cloud-platform"]
  }

  metadata_startup_script = templatefile("${path.module}/startup.sh", {
    repo_url       = var.repo_url
    repo_ref       = var.repo_ref
    security_mode  = var.security_mode
    jwt_secret     = local.jwt_secret
    service_token  = local.service_token
    webhook_secret = local.webhook_secret
  })

  labels = {
    lab = "cloudsec"
  }
}
