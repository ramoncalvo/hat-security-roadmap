# CI/CD del lab con GitHub Actions

Automatización incluida en `.github/workflows/`:

| Workflow | Cuándo corre | Qué hace |
|---|---|---|
| `ci.yml` | push / PR que toque `lab/` | Valida Terraform (fmt + validate ×3 nubes), sintaxis Python y `docker compose config`. Sin credenciales |
| `deploy.yml` | manual (Run workflow) | `apply`/`destroy` en la nube elegida, con las palancas del lab como inputs |
| `nightly-destroy.yml` | 06:00 UTC diario + manual | Destruye el lab en las nubes configuradas (red de seguridad de costos) |
| `lab-terraform.yml` | (no corre solo) | Workflow reutilizable con la lógica de auth + terraform |

La autenticación contra las nubes usa **OIDC**: el workflow recibe un token firmado por
GitHub y lo intercambia por credenciales temporales. **No hay claves de nube guardadas
como secretos** — que es justamente la práctica correcta (y el contrapunto del lab L3/L6).

## Flujo

```
Push ─▶ ci.yml (validación)
Tú ──▶ deploy.yml (cloud=aws, action=apply, open_app_ports=true, ...)
        └─▶ lab-terraform.yml: auth OIDC ─▶ terraform apply ─▶ VM arranca,
             clona el repo y levanta docker compose sola ─▶ URL en el resumen del job
Cron ─▶ nightly-destroy.yml (destroy en todas las nubes configuradas)
```

## Setup inicial (una sola vez por nube)

Necesitas dos cosas por nube: **(a)** un rol/identidad que GitHub pueda asumir vía OIDC
y **(b)** un bucket para el estado remoto de Terraform. Luego defines **variables** en
el repo (Settings → Secrets and variables → Actions → pestaña *Variables*).

> Los permisos de abajo son amplios (Contributor/Editor) porque es un **lab en cuenta
> desechable**. En un entorno real acotarías las políticas a los recursos del módulo.

### AWS

```bash
# (a) Proveedor OIDC de GitHub (una vez por cuenta)
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1

# (a) Rol que solo puede asumirse desde ESTE repo
cat > trust.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"},
    "Action": "sts:AssumeRoleWithWebIdentity",
    "Condition": {"StringLike": {"token.actions.githubusercontent.com:sub": "repo:ramoncalvo/hat-security-roadmap:*"}}
  }]
}
EOF
aws iam create-role --role-name github-actions-lab --assume-role-policy-document file://trust.json
aws iam attach-role-policy --role-name github-actions-lab --policy-arn arn:aws:iam::aws:policy/AmazonEC2FullAccess
aws iam attach-role-policy --role-name github-actions-lab --policy-arn arn:aws:iam::aws:policy/IAMFullAccess

# (b) Bucket para el estado (nombre único global)
aws s3 mb s3://<TU-BUCKET-TFSTATE> --region us-east-1
aws s3api put-bucket-versioning --bucket <TU-BUCKET-TFSTATE> \
  --versioning-configuration Status=Enabled
```

Variables del repo: `AWS_ROLE_ARN` = `arn:aws:iam::<ACCOUNT_ID>:role/github-actions-lab`,
`AWS_REGION` = `us-east-1`, `AWS_TF_STATE_BUCKET` = `<TU-BUCKET-TFSTATE>`.

### Azure

```bash
# (a) App registration + credencial federada hacia el repo
az ad app create --display-name github-actions-lab
APP_ID=$(az ad app list --display-name github-actions-lab --query '[0].appId' -o tsv)
az ad sp create --id $APP_ID
az ad app federated-credential create --id $APP_ID --parameters '{
  "name": "repo-main",
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:ramoncalvo/hat-security-roadmap:ref:refs/heads/main",
  "audiences": ["api://AzureADTokenExchange"]
}'
az role assignment create --assignee $APP_ID --role Contributor \
  --scope /subscriptions/<SUBSCRIPTION_ID>

# (b) Storage para el estado
az group create -n tfstate-rg -l eastus
az storage account create -n <SA_TFSTATE> -g tfstate-rg --sku Standard_LRS
az storage container create -n tfstate --account-name <SA_TFSTATE>
```

Variables del repo: `AZURE_CLIENT_ID` = `$APP_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID`,
`AZURE_TF_STATE_RG` = `tfstate-rg`, `AZURE_TF_STATE_SA` = `<SA_TFSTATE>`,
`AZURE_TF_STATE_CONTAINER` = `tfstate`.

### GCP

```bash
PROJECT=<TU-PROYECTO>

# (a) Workload Identity Pool + provider + service account
gcloud iam workload-identity-pools create github --location=global --project $PROJECT
gcloud iam workload-identity-pools providers create-oidc github-provider \
  --workload-identity-pool=github --location=global --project $PROJECT \
  --issuer-uri=https://token.actions.githubusercontent.com \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository=='ramoncalvo/hat-security-roadmap'"
gcloud iam service-accounts create github-actions-lab --project $PROJECT
for R in roles/compute.admin roles/iam.serviceAccountAdmin roles/iam.serviceAccountUser roles/resourcemanager.projectIamAdmin; do
  gcloud projects add-iam-policy-binding $PROJECT \
    --member="serviceAccount:github-actions-lab@$PROJECT.iam.gserviceaccount.com" --role=$R
done
gcloud iam service-accounts add-iam-policy-binding \
  github-actions-lab@$PROJECT.iam.gserviceaccount.com --project $PROJECT \
  --role=roles/iam.workloadIdentityUser \
  --member="principalSet://iam.googleapis.com/projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github/attribute.repository/ramoncalvo/hat-security-roadmap"

# (b) Bucket para el estado
gcloud storage buckets create gs://<TU-BUCKET-TFSTATE> --project $PROJECT
```

Variables del repo: `GCP_PROJECT_ID`, `GCP_WIF_PROVIDER` =
`projects/<PROJECT_NUMBER>/locations/global/workloadIdentityPools/github/providers/github-provider`,
`GCP_SERVICE_ACCOUNT` = `github-actions-lab@$PROJECT.iam.gserviceaccount.com`,
`GCP_TF_STATE_BUCKET` = `<TU-BUCKET-TFSTATE>`.

### Común (todas las nubes)

| Tipo | Nombre | Para qué |
|---|---|---|
| Variable | `ALLOWED_CIDR` | Tu IP pública `/32` (default del input `allowed_cidr`) |
| Secreto (opcional) | `LAB_JWT_SECRET`, `LAB_SERVICE_TOKEN`, `LAB_WEBHOOK_SECRET` | Valores fijos para modo hardened; si faltan, Terraform genera aleatorios |

> **El repo debe ser público** para que la VM lo clone en el arranque (user-data).
> Si es privado: hazlo público, o despliega la app a mano por SSH/scp como antes.

## Uso

Desde la pestaña **Actions → deploy-lab → Run workflow**, o por CLI:

```bash
# levantar el lab en AWS con el firewall INSEGURO para el lab A1
gh workflow run deploy.yml -f cloud=aws -f action=apply -f open_app_ports=true

# cerrar los puertos tras el escaneo
gh workflow run deploy.yml -f cloud=aws -f action=apply -f open_app_ports=false

# habilitar IMDSv1 para el lab A2 de SSRF
gh workflow run deploy.yml -f cloud=aws -f action=apply -f imdsv2_required=false

# destruir todo
gh workflow run deploy.yml -f cloud=aws -f action=destroy
```

## Lab bonus: por qué no van secretos en user-data

El `.env` de la app se escribe vía user-data/startup script. En AWS, el **user-data es
legible por el servicio de metadata**: despliega con `imdsv2_required=false` y explota el
SSRF del lab (`/api/catalog/fetch?url=http://169.254.169.254/latest/user-data/`) — verás
el `.env` completo, incluido el `JWT_SECRET`. Mitigaciones reales: IMDSv2, y que el
bootstrap obtenga secretos de un gestor (Secrets Manager / Key Vault / Secret Manager)
con la identidad de la VM en vez de recibirlos en texto plano.
