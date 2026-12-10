# Infraestructura como código para los labs (Terraform)

Cada directorio despliega la **infraestructura** del lab en su nube: la VM, las reglas de
firewall, la identidad de la máquina y la configuración de metadata. La aplicación (los
contenedores) no se despliega con Terraform: la instalas con docker compose después
(ver paso 3 de cada quickstart). Esa división es la práctica estándar.

```
terraform/
├── aws/      # EC2 + Security Group + rol IAM + IMDSv1/v2 toggle
├── azure/    # Azure VM + NSG + managed identity
└── gcp/      # Compute Engine + reglas de firewall VPC (tags) + service account
```

## Las "palancas" de los labs (variables)

El punto de tener la infra como código es que **las misconfiguraciones se activan y
desactivan como variables**: cambias el valor, `terraform apply`, y vuelves a atacar/escanear.

| Variable | Default | Qué hace al activarla | Lab |
|---|---|---|---|
| `open_app_ports` | `false` | Abre 8001-8005 a `0.0.0.0/0` (inseguro a propósito) | Lab de firewall (A1/Z1/G1) |
| `imdsv2_required` (AWS) | `true` | En `false` habilita IMDSv1 → el SSRF roba credenciales IAM | Lab A2 |
| `attach_iam_role` (AWS) | `true` | Adjunta rol IAM (S3 read-only) a la EC2 | Lab A2 |
| `allowed_cidr` | — | **Tu IP pública en /32** para SSH y el puerto 8080 | todos |

## Prerequisitos

- Terraform >= 1.5 (`brew install terraform`)
- Credenciales de la nube correspondiente:
  - **AWS:** `aws configure` (perfil con permisos EC2/IAM)
  - **Azure:** `az login`
  - **GCP:** `gcloud auth application-default login` + un proyecto con billing

## Quickstart (ejemplo con AWS; análogo en azure/ y gcp/)

> **Con CI/CD:** los workflows de GitHub Actions automatizan esto (auth OIDC + estado
> remoto + destroy nocturno). Setup en [../docs/ci-cd.md](../docs/ci-cd.md).

```bash
cd terraform/aws
terraform init

# terraform.tfvars (crea el archivo):
#   allowed_cidr = "TU.IP.PÚBLICA/32"      # curl ifconfig.me
#   ssh_key_name = "mi-keypair"            # opcional (para SSH)

terraform apply -var="open_app_ports=true"   # levanta todo, firewall INSEGURO a propósito

# la VM clona repo_url/repo_ref y levanta la app sola al arrancar;
# si el repo es privado, despliega a mano:
scp -r ../../lab ec2-user@$(terraform output -raw public_ip):~
ssh ec2-user@$(terraform output -raw public_ip)
#   cd lab && cp .env.example .env && docker compose up --build -d

# --- labs: cambia variables y re-aplica ---
terraform apply -var="open_app_ports=false"    # cierra el firewall, re-escanea
terraform apply -var="imdsv2_required=false"   # habilita IMDSv1, repite el SSRF

terraform destroy                              # limpieza total
```

> **Costo:** instancias de free tier (`t3.micro` / `Standard_B2s` / `e2-micro`).
> Aun así, ejecuta `terraform destroy` al terminar cada sesión.
> **Seguridad:** `open_app_ports=true` expone servicios vulnerables a Internet.
> Úsalo solo en cuentas de laboratorio y por el tiempo mínimo necesario.

Cada módulo imprime al final (`outputs`) la IP pública, la URL de la app y el comando SSH.
