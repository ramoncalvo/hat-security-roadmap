#!/bin/bash
# Bootstrap de la VM en GCE (Debian 12): Docker + compose + despliegue de la app.
# Renderizado por Terraform (templatefile): repo_ref, repo_url, security_mode,
# jwt_secret, service_token y webhook_secret se interpolan al crear la instancia.
set -euxo pipefail

apt-get update
apt-get install -y docker.io docker-compose-v2 git
systemctl enable --now docker

# Agrega al primer usuario no-root al grupo docker (best effort: el usuario
# se crea en el primer login SSH; si falla, corre a mano:
#   sudo usermod -aG docker $USER && newgrp docker)
DEFAULT_USER=$(getent passwd 1000 | cut -d: -f1 || true)
if [ -n "$DEFAULT_USER" ]; then
  usermod -aG docker "$DEFAULT_USER" || true
fi

# --- Despliegue de la app desde git (el repo debe ser público) ---
APP_DIR=/opt/cloudsec-lab
git clone --depth 1 --branch "${repo_ref}" "${repo_url}" "$APP_DIR" || true

if [ -d "$APP_DIR/lab" ]; then
  cd "$APP_DIR/lab"
  {
    printf 'SECURITY_MODE=%s\n' "${security_mode}"
    printf 'JWT_SECRET=%s\n' "${jwt_secret}"
    printf 'SERVICE_TOKEN=%s\n' "${service_token}"
    printf 'WEBHOOK_SECRET=%s\n' "${webhook_secret}"
    printf 'FRONTEND_ORIGIN=http://localhost:8080\n'
    printf 'ALLOWED_FETCH_HOSTS=example.com\n'
  } > .env
  docker compose up --build -d
fi
