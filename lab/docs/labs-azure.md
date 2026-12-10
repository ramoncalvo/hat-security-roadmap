# Labs en Azure

Despliegue del lab en una Azure VM y ejercicios específicos de Azure:
Network Security Groups (NSG), IMDS con header obligatorio, Activity Log y
Microsoft Defender for Cloud.

> **Costo:** usa `B1s`/`B2s` (hay crédito de cuenta gratuita). **Detén la VM al
> terminar** (sección Limpieza). Nunca expongas esto con datos reales.

## 0. Despliegue

> **Opción automatizada (recomendada):** `terraform/azure` crea la VM, el NSG y la
> managed identity como código — ver [../terraform/README.md](../terraform/README.md).
> Los labs de abajo asumen despliegue manual para que entiendas cada pieza; con Terraform,
> los cambios de firewall se hacen con la variable `open_app_ports`.

1. Crea una VM Ubuntu 22.04 (`Standard_B2s`), con SSH solo desde tu IP.
2. En la VM:

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER && newgrp docker

git clone <este-repo> && cd hat-security-roadmap/lab
cp .env.example .env
docker compose up --build -d
```

3. En el NSG de la VM, abre 8080 solo a tu IP y entra a `http://<ip-publica>:8080`.

## Lab Z1 — NSG como firewall

Equivalente al lab de Security Groups en AWS, pero con reglas con **prioridad**:

1. `curl http://<ip>:8001/healthz` desde tu equipo → timeout (el NSG deniega por defecto).
2. Añade una regla de entrada: Allow TCP 8001-8005 desde `Any`, prioridad 300 → responden.
3. Escanea desde fuera: `python lab/simulations/port_scan.py --hosts <ip> --ports 8001-8005`.
4. **Corrige:** elimina la regla abierta y crea una **Deny** explícita a 8001-8005 con
   prioridad más baja que cualquier Allow. Re-escanea → cerrados.

**Qué aprendes:** el NSG evalúa por prioridad (menor número = antes); la denegación
implícita final (`DenyAllInbound`) es tu red de seguridad. Juega también con reglas a
nivel de **subnet** vs **NIC** para ver cómo se combinan.

## Lab Z2 — SSRF e IMDS de Azure (con header obligatorio)

1. Asigna a la VM una **Managed Identity** (System-assigned) con algún rol lector.
2. Intenta el ataque del SSRF:

```bash
curl 'http://<ip>:8080/api/catalog/fetch?url=http://169.254.169.254/metadata/instance?api-version=2021-02-01'
```

→ **Falla**: el IMDS de Azure exige el header `Metadata: true` y este SSRF (GET simple)
no puede añadirlo. Compara con AWS IMDSv1, que sí cayó con un GET pelado.

3. Dentro de la VM, verifica cómo SÍ se consulta legítimamente:

```bash
curl -H 'Metadata: true' 'http://169.254.169.254/metadata/instance?api-version=2021-02-01'
curl -H 'Metadata: true' 'http://169.254.169.254/metadata/identity/oauth2/token?api-version=2018-02-01&resource=https://management.azure.com/'
```

**Qué aprendes:** los headers obligatorios son una mitigación de SSRF por diseño
(no infalible si el SSRF permite controlar headers, pero frena al SSRF simple).
La defensa en profundidad sigue siendo necesaria: allowlist de salida + bloqueo de
169.254.169.254 en el modo hardened.

## Lab Z3 — Activity Log y Azure Policy

1. Abre **Activity Log** de la suscripción: filtra por tu identidad y localiza
   `Create or Update Network Security Group Rule` (tus cambios del Lab Z1, auditados).
2. (Opcional) Crea una **Azure Policy** en modo *Audit* que marque NSGs con
   entrada `Any` a puertos de administración (22/3389) y obsérvala en Compliance.

## Lab Z4 — Microsoft Defender for Cloud (opcional, free tier)

1. Activa Defender for Cloud (plan gratuito: CSPM básico).
2. Revisa **Recommendations**: verás alertas sobre el NSG abierto del Lab Z1,
   y puntuación de *Secure Score*.
3. Aplica la recomendación y observa cómo sube el score.

## Lab Z5 — Auditoría con Prowler

```bash
pipx install prowler
prowler azure --sp-env-auth   # o el método de auth que tengas configurado
```

## Limpieza (importante)

```bash
docker compose down -v
```
- Detén (o elimina) la VM, su disco, IP pública y NSG.
- Elimina la Managed Identity y la Policy si las creaste para el lab.
