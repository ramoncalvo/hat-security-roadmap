# Hat Security Roadmap

Roadmap de ciberseguridad en español: rutas de progresión por equipos (Blue, Red, Purple y especializaciones), con temario detallado, certificaciones reconocidas, metodologías y términos de búsqueda para encontrar material de estudio.

## Contenido

El documento principal es **[roadmap-ciberseguridad.md](roadmap-ciberseguridad.md)**:

1. **Fundamentos** — redes, Linux, Windows/AD, scripting y conceptos de seguridad
2. **Mapa de equipos** — Security Color Wheel (Blue, Red, Purple, Yellow, Orange, Green, White)
3. **Blue Team** — SOC Analyst, Incident Response/DFIR, Threat Hunting, Detection Engineering
4. **Red Team** — Pentesting, Active Directory, Red Team Operator, Exploit Development
5. **Purple Team** — emulación de adversario y validación de detecciones
6. **Especializaciones** — Cloud Security, AppSec/DevSecOps, Threat Intelligence, Malware Analysis, GRC, OT/ICS
7. **Liderazgo** — Security Architect, Manager, CISO
8. **Tabla resumen** — certificación × rol × nivel
9. **Rutas de progresión** — ejemplos de cero a SOC Analyst, Pentester, Cloud Security y GRC
10. **Recursos de estudio** — plataformas de práctica, canales de YouTube, documentación oficial y tips de búsqueda

## Laboratorio práctico

**[lab/](lab/)** es una aplicación de microservicios deliberadamente configurable como
insegura (modo `vulnerable` / `hardened`) para practicar los temas del roadmap haciendo:

- Frontend + gateway nginx, servicio de autenticación JWT y 4 microservicios (users, catalog, orders, payments)
- Vulnerabilidades intencionales: JWT débil / `alg=none`, IDOR, SQLi, SSRF a metadata, PAN en logs, webhook sin firma
- Scripts de simulación: escaneo de puertos, fuerza bruta, explotación SSRF, exfiltración, tráfico legítimo
- 10 labs progresivos (L1–L10) en [lab/README.md](lab/README.md)
- Despliegue en **AWS, Azure y GCP** con [Terraform](lab/terraform/) (firewall e IMDS como variables)
  y guías por nube: [AWS](lab/docs/labs-aws.md) · [Azure](lab/docs/labs-azure.md) · [GCP](lab/docs/labs-gcp.md)
- CI/CD con GitHub Actions: validación en push, despliegue on-demand con OIDC (sin claves en secretos)
  y destroy nocturno — setup en [lab/docs/ci-cd.md](lab/docs/ci-cd.md)

```bash
cd lab && cp .env.example .env && docker compose up --build -d   # http://localhost:8080
```

### Estado del laboratorio

- ✅ **Verificado end-to-end en local** (dic 2026): los 6 servicios arrancan healthy.
  En modo `vulnerable` todos los ataques de L1–L6 funcionan (port scan, fuerza bruta,
  `alg=none`, IDOR, SQLi, SSRF); en modo `hardened` fallan como debe ser (401, `[]`, lockout 429).
- ✅ **CI operativo**: `ci.yml` corre en cada push que toca `lab/` (terraform fmt/validate
  en las 3 nubes, sintaxis Python, `docker compose config`).
- ✅ Variable `ALLOWED_CIDR` ya configurada en los settings del repo.
- ⏸️ **Pendiente — setup OIDC por nube** (una sola vez por nube, guía en
  [lab/docs/ci-cd.md](lab/docs/ci-cd.md)):
  - **AWS** — requiere `awscli` instalado y autenticado
  - **Azure** — la suscripción debe estar activa (no en estado *Warned*)
  - **GCP** — usar un proyecto dedicado/desechable para el lab, no uno de producción

## Características

- 📋 Temario "qué aprender" por cada rol y nivel
- 🎓 Certificaciones reconocidas de la industria (CompTIA, GIAC, OffSec, ISACA, Microsoft, AWS...)
- ☁️ Herramientas nativas de seguridad de AWS, Azure/Entra y GCP, más open source multi-nube
- 🛠️ Metodologías y frameworks (MITRE ATT&CK, PICERL, PTES, OWASP, Kill Chain...)
- 🔍 Términos de búsqueda sugeridos para encontrar material gratuito en internet y YouTube
- 💲 Rangos de costo aproximados de certificaciones

## ¿Para quién es?

Personas que quieren entrar a la ciberseguridad o profesionales que buscan cambiar de especialidad, con rutas claras desde cero hasta roles senior.

## Contribuir

¿Detectaste un recurso desactualizado o quieres sugerir una mejora? Abre un issue o un pull request.
