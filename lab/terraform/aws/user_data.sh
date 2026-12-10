#!/bin/bash
# Bootstrap de la EC2 (Amazon Linux 2023): Docker + compose + despliegue de la app.
# Renderizado por Terraform (templatefile): repo_ref, repo_url, security_mode,
# jwt_secret, service_token y webhook_secret se interpolan al crear la instancia.
set -euxo pipefail

dnf install -y docker git
systemctl enable --now docker
usermod -aG docker ec2-user

mkdir -p /usr/local/lib/docker/cli-plugins
curl -sL https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64 \
  -o /usr/local/lib/docker/cli-plugins/docker-compose
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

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
