# Labs en GCP

Despliegue del lab en Compute Engine y ejercicios específicos de GCP:
reglas de firewall de VPC con network tags, metadata server con header
obligatorio, Cloud Audit Logs y Security Command Center.

> **Costo:** una `e2-micro` entra en el free tier (regiones elegibles).
> **Detén o borra la VM al terminar** (sección Limpieza).

## 0. Despliegue

> **Opción automatizada (recomendada):** `terraform/gcp` crea la VM, las reglas de
> firewall y la service account como código — ver [../terraform/README.md](../terraform/README.md).
> Los labs de abajo asumen despliegue manual para que entiendas cada pieza; con Terraform,
> los cambios de firewall se hacen con la variable `open_app_ports`.

1. Crea una VM `e2-micro` Debian/Ubuntu. Asígnale el network tag `lab-frontend`.
2. En la VM:

```bash
sudo apt update && sudo apt install -y docker.io docker-compose-v2
sudo usermod -aG docker $USER && newgrp docker

git clone <este-repo> && cd hat-security-roadmap/lab
cp .env.example .env
docker compose up --build -d
```

3. Crea una regla de firewall: entrada, targets = tag `lab-frontend`, TCP 8080
   desde tu IP (`x.x.x.x/32`). Entra a `http://<ip-externa>:8080`.

## Lab G1 — Reglas de firewall de VPC (con tags)

La particularidad de GCP: las reglas se aplican por **network tags**, no por VM suelta.

1. `curl http://<ip>:8001/healthz` desde tu equipo → falla (denegación implícita).
2. Crea una regla Allow TCP 8001-8005, target tag `lab-frontend`, source `0.0.0.0/0`
   (¡mal, a propósito!) → responden todos.
3. Escanea desde fuera: `python lab/simulations/port_scan.py --hosts <ip> --ports 8001-8005`.
4. **Corrige:** borra la regla abierta. Opcional avanzado: crea una regla **egress**
   que limite a dónde puede salir la VM (base del anti-exfiltración del Lab G4).

**Qué aprendes:** modelo de firewall global de VPC, prioridades, tags como mecanismo
de segmentación (aplicar reglas a "roles" de instancia en vez de a IPs).

## Lab G2 — SSRF y metadata server (header obligatorio)

1. Asigna a la VM una **service account** con algún rol (p. ej. Storage Object Viewer).
2. Intenta el ataque por SSRF:

```bash
curl 'http://<ip>:8080/api/catalog/fetch?url=http://metadata.google.internal/computeMetadata/v1/instance/'
```

→ **Falla**: el metadata server de GCP exige `Metadata-Flavor: Google`
(o `X-Google-Metadata-Request: True` en legado) y el SSRF simple no envía headers.

3. Dentro de la VM, la consulta legítima:

```bash
curl -H 'Metadata-Flavor: Google' http://metadata.google.internal/computeMetadata/v1/instance/
curl -H 'Metadata-Flavor: Google' \
  http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token
```

**Qué aprendes:** misma lección que en Azure — headers obligatorios como mitigación
de SSRF simple. Contrasta con AWS IMDSv1. La lección transversal: nunca depender de
un solo control; el modo hardened de catalog bloquea además rangos internos y aplica allowlist.

## Lab G3 — Cloud Audit Logs

1. Abre **Logging → Explorador de registros** y filtra `protoPayload.@type="type.googleapis.com/cloud.audit.AuditLog"`.
2. Localiza tus propios eventos: creación de la VM (`v1.compute.instances.insert`)
   y de reglas de firewall (`v1.compute.firewalls.insert` del Lab G1).
3. Actividad: identifica qué cuenta de servicio/correo hizo cada cambio y desde dónde.

**Qué aprendes:** Admin Activity está siempre activo (no se puede desactivar);
Data Access se habilita por servicio. Es tu fuente de "quién cambió qué".

## Lab G4 — Exfiltración y egress filtering

1. Con la VM sin reglas de egress restrictivas, ejecuta la simulación:

```bash
docker compose --profile sim up -d c2-receiver
docker compose --profile sim run --rm sim exfil_sim.py --chunks 12
docker compose logs c2-receiver
```

2. Crea una regla **egress Deny** a `0.0.0.0/0` excepto lo necesario (p. ej. solo 443
   a APIs de Google), y repite: la exfiltración a destinos arbitrarios muere.

## Lab G5 — Security Command Center (opcional) y Prowler

1. SCC Premium tiene trial; el nivel estándar ya muestra hallazgos básicos
   (p. ej. firewall abierto a 0.0.0.0/0 del Lab G1).
2. Auditoría externa:

```bash
pipx install prowler
prowler gcp --project-id <tu-proyecto>
```

## Limpieza (importante)

```bash
docker compose down -v
```
- Borra la VM, las reglas de firewall creadas y desasigna la service account.
- Revisa que no queden IPs estáticas ni discos huérfanos (generan cargos).
