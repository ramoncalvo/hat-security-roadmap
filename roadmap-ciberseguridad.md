# Roadmap de Ciberseguridad

Guía completa de progresión por equipos (Blue, Red, Purple y especializaciones) con temario detallado, certificaciones, metodologías y términos de búsqueda para encontrar material de estudio en internet y YouTube.

**Niveles de progresión:**

| Nivel | Descripción |
|---|---|
| **Fundamentos** | Base técnica común a todos los roles |
| **Entry / Junior** | 0–2 años de experiencia |
| **Mid** | 2–5 años de experiencia |
| **Senior** | 5+ años, referente técnico |
| **Líder** | Gestión, arquitectura, estrategia |

> 💡 El símbolo 🔍 indica **términos de búsqueda sugeridos** para encontrar material de estudio (la mayoría del contenido de calidad está en inglés).

---

## 1. Fundamentos (base común)

Antes de elegir un equipo, todos los caminos comparten la misma base técnica. Dedícale de 2 a 4 meses según tu punto de partida.

### 1.1 Redes

**Temas:**

- Modelos OSI y TCP/IP: qué ocurre en cada capa
- Protocolos clave: TCP vs UDP, DNS, HTTP/S, DHCP, ARP, ICMP, SMB, LDAP, SSH, FTP
- Puertos y servicios comunes (22, 53, 80, 443, 445, 3389, 389/636...)
- Direccionamiento IP, subnetting y notación CIDR
- Análisis de tráfico con **Wireshark** y **tcpdump** (filtros, seguimiento de streams)

🔍 **Busca:** `"networking for cybersecurity full course"`, `"TCP/IP explained"`, `"subnetting practice"`, `"wireshark tutorial for beginners"`, `"common ports to memorize"`

### 1.2 Linux

**Temas:**

- Jerarquía del sistema de archivos (`/etc`, `/var/log`, `/home`, `/proc`)
- Usuarios, grupos y permisos (`chmod`, `chown`, `sudo`, SUID)
- Procesos y servicios (`ps`, `top`, `systemctl`, `cron`)
- Logs del sistema (`/var/log/auth.log`, `syslog`, `journalctl`)
- Comandos de red (`ss`, `netstat`, `curl`, `dig`)
- Gestión de paquetes (`apt`/`dnf`) y editores (`vim`/`nano`)

🔍 **Busca:** `"linux for hackers full course"`, `"linux command line crash course"`, `"linux permissions explained"`, `"overthewire bandit"` (juego gratuito para practicar por SSH)

### 1.3 Windows y Active Directory

**Temas:**

- Usuarios, grupos y permisos NTFS
- Registro de Windows, servicios y tareas programadas
- Event Viewer y Event IDs de seguridad
- Active Directory: dominios, OUs, GPOs, autenticación Kerberos vs NTLM
- PowerShell para administración

🔍 **Busca:** `"active directory full course"`, `"windows for cybersecurity"`, `"windows event logs explained"`, `"active directory home lab setup"`

### 1.4 Scripting

**Temas:**

- **Bash:** pipes, `grep`/`awk`/`sed`, loops y condicionales
- **Python:** archivos, parsing de logs, `requests`, sockets, automatización
- **PowerShell:** cmdlets, pipeline de objetos, scripts de administración

🔍 **Busca:** `"python for cybersecurity"`, `"bash scripting full course"`, `"powershell for beginners"`

### 1.5 Conceptos de seguridad

**Temas:**

- Triada CIA y AAA (autenticación, autorización, auditoría)
- Criptografía: simétrica vs asimétrica, hashing, TLS y certificados
- Tipos de malware y ataques comunes (phishing, MITM, DoS, SQLi, XSS...)
- Conceptos de riesgo, amenaza, vulnerabilidad y explotación

🔍 **Busca:** `"cyber security fundamentals course"`, `"cryptography explained simply"`, `"types of cyber attacks explained"`, `"how TLS works"`

### 1.6 Laboratorios

**Temas:**

- VirtualBox / VMware: crear VMs, redes internas y host-only
- Docker básico para levantar servicios y labs
- Home lab de seguridad (Windows + Linux + un SIEM gratuito)

🔍 **Busca:** `"cybersecurity home lab"`, `"build a SOC lab at home"`, `"virtualbox networking explained"`

### Certificaciones

| Certificación | Emisor | Enfoque |
|---|---|---|
| Google Cybersecurity Certificate | Google / Coursera | Introducción general al campo |
| Certified in Cybersecurity (CC) | (ISC)² | Conceptos de seguridad, examen económico |
| CompTIA Network+ | CompTIA | Redes (opcional si ya tienes base) |
| **CompTIA Security+** | CompTIA | **La certificación entry-level estándar de la industria** |

### Principios y prácticas base

- **Defense in Depth (defensa en profundidad):** capas de controles redundantes; si una falla, otra detiene
- **Least Privilege (mínimo privilegio):** solo los accesos estrictamente necesarios, por defecto
- **Zero Trust:** "nunca confíes, siempre verifica" (NIST SP 800-207)
- **Assume Breach:** diseñar y monitorear asumiendo que el atacante ya está dentro
- **Secure by Design:** integrar la seguridad desde el diseño, no como parche al final

---

## 2. Mapa de equipos (Security Color Wheel)

| Equipo | Color | Función |
|---|---|---|
| **Blue Team** | 🔵 | Defensa: monitoreo, detección, respuesta a incidentes, hardening |
| **Red Team** | 🔴 | Ofensiva: simula atacantes reales para probar las defensas |
| **Purple Team** | 🟣 | Colaboración: hace que Red y Blue trabajen juntos para mejorar detecciones |
| **Yellow Team** | 🟡 | Builders: desarrolladores y arquitectos que construyen sistemas seguros |
| **Orange Team** | 🟠 | Cultura: concienciación y entrenamiento del factor humano |
| **Green Team** | 🟢 | Desarrollo seguro: mejora el código y los procesos del Yellow Team |
| **White Team** | ⚪ | Gestión: GRC, políticas, auditoría, cumplimiento |

> Los roles más demandados y con rutas de certificación más claras son **Blue**, **Red** y **Purple**, más las especializaciones de la sección 6.

---

## 3. Blue Team (defensa)

Protege la organización: monitorea, detecta, responde y recupera.

### 3.1 SOC Analyst (Security Operations Center)

| Nivel | Rol | Qué hace |
|---|---|---|
| L1 (Entry) | SOC Analyst I | Triage de alertas, clasificación de eventos, escalado |
| L2 (Mid) | SOC Analyst II | Análisis profundo, investigación de incidentes, threat hunting básico |
| L3 (Senior) | SOC Analyst III | Incidentes complejos, hunting avanzado, mentoría, mejora de detecciones |

**Qué aprender:**

- Cómo funciona un SIEM (Splunk, Microsoft Sentinel, Wazuh/ELK): ingesta, correlación, alertas
- Fuentes de logs: Windows Event Logs, Sysmon, firewall, proxy, DNS, EDR
- Event IDs clave de Windows: **4624/4625** (logons), **4688** (creación de proceso), **4698/4702** (tareas programadas), **7045** (servicio instalado), **1102** (borrado de logs)
- Análisis de phishing: cabeceras de correo, URLs, adjuntos, uso de sandboxes
- Triage de alertas: falsos positivos, severidad, cuándo escalar
- Análisis básico de PCAPs

🔍 **Busca:** `"SOC analyst full course free"`, `"splunk tutorial for beginners"`, `"windows event logs for SOC analysts"`, `"phishing email analysis walkthrough"`, `"sysmon explained"`, `"letsdefend SOC path"`

**Certificaciones:**

| Nivel | Certificación | Emisor |
|---|---|---|
| Entry | CompTIA CySA+ | CompTIA |
| Entry | Microsoft SC-200 (Security Operations Analyst) | Microsoft |
| Entry | BTL1 (Blue Team Level 1) | Security Blue Team |
| Mid | GCIA (Intrusion Analyst) | GIAC |
| Mid | GMON (Continuous Monitoring) | GIAC |
| Mid | BTL2 (Blue Team Level 2) | Security Blue Team |
| Mid | Splunk Core Certified Power User | Splunk |

### 3.2 Incident Response / DFIR

Respuesta a incidentes y análisis forense digital.

**Qué aprender:**

- Ciclo PICERL en detalle y documentación de incidentes
- Adquisición y preservación de evidencia: cadena de custodia, imágenes con FTK Imager
- Artefactos forenses de Windows: MFT, Prefetch, ShimCache, Amcache, hives del registro, artefactos de navegador
- Forense de memoria con **Volatility**
- Timeline analysis y triage rápido (KAPE, EZ Tools de Eric Zimmerman)
- Triage básico de malware (extracción de IOCs, sandboxes)

🔍 **Busca:** `"DFIR full course"`, `"volatility memory forensics tutorial"`, `"windows forensic artifacts explained"`, `"eric zimmerman tools tutorial"`, `"13Cubed DFIR"` (canal de referencia), `"incident response tabletop"`

**Certificaciones:**

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | **GCIH (Certified Incident Handler)** | GIAC |
| Mid | CHFI (Computer Hacking Forensic Investigator) | EC-Council |
| Senior | **GCFA (Certified Forensic Analyst)** | GIAC |
| Senior | GCFE (Certified Forensic Examiner) | GIAC |

### 3.3 Threat Hunting

Búsqueda proactiva de amenazas que evadieron las defensas automáticas.

**Qué aprender:**

- Hunting por hipótesis basado en inteligencia y MITRE ATT&CK
- IOCs vs TTPs: por qué cazar comportamientos y no solo indicadores
- Consultas de hunting (KQL en Sentinel, SPL en Splunk), agregaciones y detección de outliers
- Detección de beaconing, túneles DNS, exfiltración y movimiento lateral

🔍 **Busca:** `"threat hunting full course"`, `"hypothesis driven threat hunting"`, `"threat hunting with KQL"`, `"DNS tunneling detection"`, `"MITRE ATT&CK hunting"`

**Certificaciones:**

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | GCIH + dominio de MITRE ATT&CK | GIAC |
| Senior | GCFA / GMON | GIAC |

### 3.4 Detection Engineering

Diseño y mantenimiento de reglas de detección (SIEM, EDR, Sigma/YARA).

**Qué aprender:**

- Ciclo de vida de una detección: inteligencia → lógica → testing → despliegue → tuning
- **Sigma** (reglas portables entre SIEMs), **YARA** (clasificación de malware), KQL/SPL según plataforma
- Testing de detecciones con Atomic Red Team
- Gestión de falsos positivos y métricas (precisión, cobertura ATT&CK)
- Detection-as-code: versionado de reglas en Git con CI/CD

🔍 **Busca:** `"detection engineering course"`, `"write sigma rules tutorial"`, `"detection as code"`, `"atomic red team walkthrough"`, `"KQL detection rules"`

**Certificaciones:** las de SOC L2/L3 + conocimiento profundo de MITRE ATT&CK, Sigma y telemetría de Windows/Linux. No existe aún una certificación dominante específica; pesan más la experiencia y los labs.

### Metodologías y frameworks del Blue Team

| Metodología / práctica | Uso |
|---|---|
| **SANS PICERL / NIST SP 800-61** | Ciclo de vida de respuesta a incidentes: Preparation → Identification → Containment → Eradication → Recovery → Lessons Learned |
| **Cyber Kill Chain (Lockheed Martin)** | 7 fases de un ataque; define en qué punto detectar e interrumpir al adversario |
| **Diamond Model of Intrusion Analysis** | Relaciona adversario, capacidad, infraestructura y víctima en cada evento |
| **Pyramid of Pain (David Bianco)** | Prioriza indicadores: hash < IP < dominio < TTPs (lo que más le cuesta cambiar al atacante) |
| **MITRE ATT&CK** | Matriz de tácticas y técnicas para mapear cobertura de detecciones y gaps |
| **Sigma / YARA** | Formatos estándar: reglas de detección genéricas (Sigma) y clasificación de malware (YARA) |
| **Threat hunting por hipótesis (TaHiTI)** | Metodología estructurada de hunting basada en inteligencia e hipótesis |
| **SOC-CMM** | Modelo de madurez para evaluar y mejorar las capacidades del SOC |

---

## 4. Red Team (ofensiva)

Simula adversarios reales para encontrar debilidades antes que los atacantes.

### 4.1 Pentester (web / infraestructura)

**Qué aprender:**

- Metodología: reconocimiento → escaneo → enumeración → explotación → post-explotación → reporte
- OSINT: Google dorks, Shodan, WHOIS, brechas filtradas, redes sociales
- Escaneo y enumeración: **Nmap** a fondo, enumeración de servicios (SMB, HTTP, SSH, DNS)
- Explotación: Metasploit, exploits públicos (Exploit-DB), fuerza bruta (Hydra)
- Web: **OWASP Top 10** (SQLi, XSS, IDOR, SSRF, bypass de autenticación, file upload) con **Burp Suite**
- Escalada de privilegios en Linux y Windows
- Pivoting y tunelización básicos
- Redacción de reportes profesionales (técnico + ejecutivo)

🔍 **Busca:** `"penetration testing full course"`, `"nmap full course"`, `"OSINT tutorial"`, `"linux privilege escalation"`, `"windows privilege escalation"`, `"burp suite full tutorial"`, `"OWASP top 10 hands on"`, `"ippsec walkthrough"` (referencia en walkthroughs)

| Nivel | Certificación | Emisor | Notas |
|---|---|---|---|
| Entry | eJPT (Junior Penetration Tester) | INE | Práctica, ideal como primera cert ofensiva |
| Entry | PNPT (Practical Network Penetration Tester) | TCM Security | Muy práctica, buena relación costo/valor |
| Mid | CPTS (Certified Penetration Testing Specialist) | Hack The Box | Muy completa y exigente |
| Mid | **OSCP (Offensive Security Certified Professional)** | OffSec | **El estándar de la industria para pentesting** |

### 4.2 Active Directory y redes internas

**Qué aprender:**

- Cómo funciona Kerberos (TGT, TGS) y NTLM en profundidad
- Ataques clásicos: **Kerberoasting**, AS-REP Roasting, Pass-the-Hash/Ticket, DCSync, abuso de delegación y de GPOs
- **BloodHound** para mapear rutas de ataque en el dominio
- Movimiento lateral: psexec, WinRM, RDP, WMI
- Mimikatz y extracción de credenciales
- Persistencia en dominio y abuso de confianzas

🔍 **Busca:** `"active directory attacks full course"`, `"kerberoasting explained"`, `"bloodhound tutorial"`, `"pass the hash explained"`, `"active directory attack lab"`

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | CRTP (Certified Red Team Professional) | Altered Security |
| Mid–Senior | CRTE (Certified Red Team Expert) | Altered Security |

### 4.3 Red Team Operator (emulación de adversario)

**Qué aprender:**

- Frameworks C2: Cobalt Strike, Mythic, Sliver, Havoc
- Infraestructura de operaciones: redirectors, dominios categorizados, perfiles de beacon
- Evasión de AV/EDR (conceptos): ofuscación, inyección, unhooking
- OPSEC: minimizar huella y evitar atribución
- Ingeniería social y phishing controlado (GoPhish)
- Emulación de TTPs de grupos reales con planes públicos (CTID: APT29, FIN6...)

🔍 **Busca:** `"red team operator course"`, `"C2 framework explained"`, `"mythic C2 tutorial"`, `"EDR evasion techniques"`, `"adversary emulation tutorial"`, `"red team infrastructure setup"`

| Nivel | Certificación | Emisor |
|---|---|---|
| Senior | CRTO (Certified Red Team Operator) | Zero-Point Security |
| Senior | OSEP (Experienced Penetration Tester) | OffSec |

### 4.4 Exploit Development

**Qué aprender:**

- C y punteros, gestión de memoria (stack vs heap)
- Assembly x86/x64 y depuradores (x64dbg, gdb, WinDbg)
- Buffer overflows y protecciones modernas (DEP, ASLR, stack canaries) con sus bypasses
- Fuzzing (AFL++, boofuzz)
- Desarrollo de shellcode

🔍 **Busca:** `"exploit development for beginners"`, `"buffer overflow walkthrough"`, `"LiveOverflow binary exploitation"` (canal de referencia), `"pwn.college"` (curso gratuito)

| Nivel | Certificación | Emisor |
|---|---|---|
| Senior | OSED (Exploit Developer) | OffSec |
| Senior | GXPN (Exploit Researcher and Advanced Penetration Tester) | GIAC |

### Metodologías y estándares del Red Team

| Metodología / estándar | Uso |
|---|---|
| **PTES** | Penetration Testing Execution Standard: fases de un pentest (pre-engagement → intel gathering → exploitation → post-exploitation → reporting) |
| **OWASP WSTG + Top 10** | Estándar de facto para testing de aplicaciones web |
| **NIST SP 800-115** | Guía técnica de planificación y ejecución de pruebas de seguridad |
| **OSSTMM** | Metodología abierta de medición de seguridad operacional |
| **MITRE ATT&CK + Adversary Emulation Plans** | Emulación de grupos reales (APT29, FIN7...) con TTPs documentadas |
| **Cyber Kill Chain** | Planificación de campañas de emulación por fases |
| **OPSEC** | Prácticas de sigilo: evitar detección y atribución durante la operación |
| **Rules of Engagement (RoE)** | Documento que delimita alcance, horarios y acciones permitidas; obligatorio en todo ejercicio |

---

## 5. Purple Team

Rol puente: usa las técnicas del Red Team (TTPs de MITRE ATT&CK) para validar y mejorar las detecciones del Blue Team.

### Habilidades y prácticas

- Emulación de adversario (Atomic Red Team, CALDERA)
- MITRE ATT&CK en profundidad: tácticas, técnicas, sub-técnicas y data sources
- **Ciclo de validación continua:** emular TTP → verificar detección → ajustar regla → re-ejecutar (feedback loop Red↔Blue)
- **Métricas de cobertura:** % de técnicas ATT&CK con detección, tiempo medio de detección (MTTD)
- **MITRE Engenuity ATT&CK Evaluations:** referencia pública para comparar la capacidad de detección de los EDR del mercado
- Conocimiento tanto ofensivo como defensivo

🔍 **Busca:** `"purple team exercise example"`, `"atomic red team tutorial"`, `"MITRE caldera tutorial"`, `"ATT&CK navigator tutorial"`, `"detection coverage mapping"`

### Certificaciones

No existe una certificación dominante exclusiva de Purple Team. La ruta recomendada es **combinar credenciales de ambos lados**:

| Combinación típica | Señal que da |
|---|---|
| OSCP + GCIH | Ofensiva + respuesta a incidentes |
| CRTO + GMON | Emulación de adversario + monitoreo |
| Cualquier cert de Red + BTL2 | Perfil purple muy completo |

---

## 6. Especializaciones

### 6.1 Cloud Security

**Qué aprender:**

- IAM en profundidad (roles, políticas, permisos excesivos) — la mayoría de brechas cloud nacen de IAM y misconfiguraciones
- Modelo de responsabilidad compartida
- Misconfiguraciones comunes: buckets públicos, metadata SSRF, claves expuestas en código
- Logging y detección: CloudTrail (AWS), Azure Activity Log / Entra ID, GCP Audit Logs
- Seguridad en contenedores y Kubernetes (conceptos)

🔍 **Busca:** `"AWS security full course"`, `"AZ-500 full course"`, `"cloud misconfiguration attacks"`, `"IAM explained"`, `"kubernetes security tutorial"`

| Certificación | Emisor | Nivel |
|---|---|---|
| AZ-500 (Azure Security Engineer) | Microsoft | Mid |
| AWS Certified Security – Specialty | AWS | Mid |
| Google Professional Cloud Security Engineer | Google Cloud | Mid |
| CCSP (Certified Cloud Security Professional) | (ISC)² | Senior |
| SC-100 (Cybersecurity Architect) | Microsoft | Senior |

**Prácticas y frameworks:** CIS Benchmarks, CSA Cloud Controls Matrix (CCM), Well-Architected Framework (pilar de seguridad), Zero Trust, herramientas CSPM/CNAPP.

#### Herramientas nativas de seguridad por nube

**AWS:**

| Herramienta | Función |
|---|---|
| IAM + IAM Access Analyzer | Identidad, y detección de accesos externos o excesivos |
| CloudTrail | Auditoría de todas las llamadas a la API |
| GuardDuty | Detección de amenazas (ML sobre logs) |
| Security Hub | Postura centralizada de seguridad (CSPM) y cumplimiento |
| Inspector | Gestión de vulnerabilidades (EC2, ECR, Lambda) |
| Macie | Descubrimiento de datos sensibles en S3 |
| Config | Inventario y cumplimiento de configuraciones |
| Detective | Investigación de incidentes (grafos de relaciones) |
| WAF + Shield | Protección de aplicaciones web y DDoS |
| KMS + Secrets Manager | Cifrado y gestión de secretos |
| Organizations + SCPs | Gobierno multi-cuenta |

**Microsoft Azure / Entra:**

| Herramienta | Función |
|---|---|
| Microsoft Entra ID (antes Azure AD) | Identidad: MFA, Conditional Access, PIM |
| Microsoft Defender for Cloud | CSPM/CNAPP y protección de cargas |
| Microsoft Sentinel | SIEM + SOAR nativo en la nube |
| Microsoft Defender XDR | Detección y respuesta unificada (endpoint, identidad, email, apps) |
| Azure Policy | Gobierno y cumplimiento de configuraciones |
| Key Vault | Claves, secretos y certificados |
| Azure Firewall + WAF + DDoS Protection | Protección de red y aplicaciones |
| Microsoft Purview | Gobierno y clasificación de datos |
| Azure Monitor / Log Analytics | Telemetría y consultas con KQL |

**Google Cloud (GCP):**

| Herramienta | Función |
|---|---|
| Cloud IAM + Policy Analyzer | Identidad y análisis de permisos |
| Security Command Center | Postura, amenazas y vulnerabilidades centralizadas |
| Cloud Audit Logs | Registros de auditoría (Admin Activity, Data Access) |
| Google Security Operations (Chronicle) | SIEM y análisis de amenazas |
| Cloud Armor | WAF y protección DDoS |
| VPC Service Controls | Perímetros de seguridad para datos |
| Cloud KMS + Secret Manager | Cifrado y gestión de secretos |
| Web Security Scanner | Escaneo de vulnerabilidades en aplicaciones web |
| Binary Authorization | Despliegue seguro de contenedores |
| Event Threat Detection | Detección de amenazas en logs (parte de SCC) |

**Open source multi-nube:**

| Herramienta | Función |
|---|---|
| Prowler | Auditoría de seguridad y benchmarks CIS (AWS/Azure/GCP) |
| ScoutSuite | Auditoría de configuración multi-nube |
| Pacu | Framework de explotación/post-explotación en AWS |
| Cloudsplaining | Detección de permisos IAM excesivos en AWS |

🔍 **Busca:** `"AWS security services overview"`, `"GuardDuty tutorial"`, `"Security Hub CIS benchmark"`, `"Microsoft Sentinel tutorial"`, `"Defender for Cloud walkthrough"`, `"Entra ID conditional access"`, `"Security Command Center GCP"`, `"Prowler tutorial"`, `"Pacu AWS exploitation"`

### 6.2 AppSec / DevSecOps

**Qué aprender:**

- OWASP Top 10 y ASVS en profundidad
- Revisión manual de código (secure code review) por lenguaje
- SAST/DAST/SCA y su integración en pipelines CI/CD
- Threat modeling con STRIDE por funcionalidad
- Gestión de secretos (vaults, detección de secretos en repos)

🔍 **Busca:** `"application security full course"`, `"secure code review tutorial"`, `"threat modeling STRIDE example"`, `"DevSecOps pipeline tutorial"`, `"OWASP ASVS explained"`

| Certificación | Emisor | Nivel |
|---|---|---|
| GWAPT (Web Application Penetration Tester) | GIAC | Mid |
| Burp Suite Certified Practitioner | PortSwigger | Mid |
| OSWE (Web Expert) | OffSec | Senior |

**Prácticas y frameworks:** OWASP Top 10 y ASVS, OWASP SAMM, SSDLC (shift-left security), threat modeling con STRIDE, SAST/DAST/SCA integrados en el pipeline CI/CD.

### 6.3 Threat Intelligence

**Qué aprender:**

- Ciclo de inteligencia completo: dirección → recolección → procesamiento → análisis → difusión
- Tipos de inteligencia: estratégica, operativa, táctica, técnica
- IOCs vs TTPs, estándares STIX/TAXII, plataformas MISP y OpenCTI
- OSINT aplicado a CTI y seguimiento de actores (leer reportes de vendors y The DFIR Report)
- Atribución y sus límites

🔍 **Busca:** `"cyber threat intelligence full course"`, `"MISP tutorial"`, `"OpenCTI tutorial"`, `"threat actor tracking"`, `"STIX TAXII explained"`

| Certificación | Emisor | Nivel |
|---|---|---|
| GCTI (Cyber Threat Intelligence) | GIAC | Mid–Senior |

**Prácticas y frameworks:** ciclo de inteligencia (dirección → recolección → procesamiento → análisis → difusión), Diamond Model, estándares STIX/TAXII para intercambio de inteligencia.

### 6.4 Malware Analysis / Reverse Engineering

**Qué aprender:**

- Setup seguro del laboratorio: VMs aisladas sin red, FLARE-VM + REMnux, INetSim
- Análisis estático: strings, cabeceras PE, hashes, firmas YARA
- Análisis dinámico: Procmon, Wireshark, Regshot, sandboxes (ANY.RUN, Hybrid Analysis)
- Ingeniería inversa básica: assembly, Ghidra, x64dbg
- Ofuscación y unpacking (conceptos)

🔍 **Busca:** `"malware analysis full course"`, `"FLARE-VM REMnux setup"`, `"Ghidra tutorial"`, `"malware traffic analysis exercises"` (sitio con PCAPs reales), `"ANY.RUN tutorial"`

| Certificación | Emisor | Nivel |
|---|---|---|
| GREM (Reverse Engineering Malware) | GIAC | Senior |

**Prácticas y frameworks:** análisis estático y dinámico, ejecución en sandboxes y VMs aisladas sin red, reglas YARA para clasificación y detección.

### 6.5 GRC / Auditoría (White Team)

**Qué aprender:**

- Gestión de riesgo: identificación, análisis (cualitativo y cuantitativo) y tratamiento
- Frameworks: ISO/IEC 27001 (controles del Anexo A), NIST CSF 2.0, CIS Controls v8
- Auditoría: evidencia, muestreo, hallazgos y redacción de reportes
- Cumplimiento: SOC 2, PCI DSS, GDPR / LFPDPPP (México)
- Redacción de políticas, procedimientos y programas de concienciación

🔍 **Busca:** `"GRC analyst full course"`, `"ISO 27001 implementation course"`, `"NIST CSF 2.0 explained"`, `"risk assessment example"`, `"SOC 2 explained"`

| Certificación | Emisor | Nivel |
|---|---|---|
| ISO/IEC 27001 Lead Implementer / Lead Auditor | Varios (PECB, BSI) | Mid |
| CISA (Certified Information Systems Auditor) | ISACA | Mid–Senior |
| CRISC (Risk and Information Systems Controls) | ISACA | Mid–Senior |

**Prácticas y frameworks:** NIST CSF 2.0, ISO/IEC 27001 y 27005 (gestión de riesgo), CIS Controls v8, SOC 2, PCI DSS, COBIT, FAIR (cuantificación de riesgo financiero).

### 6.6 OT/ICS Security

**Qué aprender:**

- Diferencias IT vs OT: disponibilidad y seguridad física (safety) por encima de confidencialidad
- Modelo Purdue y segmentación de redes industriales
- Protocolos industriales: Modbus, DNP3, OPC UA
- IEC 62443: zonas y conductos
- Monitoreo pasivo de redes OT

🔍 **Busca:** `"ICS OT security course"`, `"purdue model explained"`, `"IEC 62443 explained"`, `"modbus protocol security"`

| Certificación | Emisor | Nivel |
|---|---|---|
| GICSP (Global Industrial Cyber Security Professional) | GIAC | Mid |
| GRID (Response and Industrial Defense) | GIAC | Senior |

**Prácticas y frameworks:** IEC 62443, NIST SP 800-82 (seguridad en sistemas de control industrial), Modelo Purdue (segmentación de redes IT/OT).

---

## 7. Liderazgo y roles senior

**Qué aprender:**

- Construir y madurar un programa de seguridad (NIST CSF como hoja de ruta)
- Métricas que importan al negocio: MTTD, MTTR, cobertura, riesgo residual
- Traducir riesgo técnico a impacto de negocio para la dirección
- Presupuesto, contratación y gestión de vendors
- Tabletop exercises y planes de continuidad (BCP/DRP)

🔍 **Busca:** `"security program management"`, `"CISO first 90 days"`, `"tabletop exercise example"`, `"security metrics for executives"`

| Rol | Certificación | Emisor |
|---|---|---|
| Security Architect / Manager | **CISSP** | (ISC)² |
| Security Manager / Director | **CISM** | ISACA |
| Cloud Architect (seguridad) | CCSP / SC-100 | (ISC)² / Microsoft |

> CISSP y CISM requieren experiencia laboral verificable (5 y 5 años respectivamente, con exenciones parciales). Son certificaciones de gestión, no técnicas.

### Prácticas de gestión

- **NIST CSF 2.0 / ISO 27001:** marcos para estructurar y gobernar el programa de seguridad
- **Tabletop exercises:** simulacros de incidente con dirección y equipos técnicos
- **Modelos de madurez (C2M2, SOC-CMM):** medir el estado actual y planificar la evolución del programa
- **FAIR:** cuantificación de riesgo en términos financieros para la toma de decisiones
- **Métricas y KPIs:** MTTD, MTTR, cobertura ATT&CK, tasa de falsos positivos

---

## 8. Tabla resumen: certificación × rol × nivel

| Nivel | Blue Team | Red Team | Cloud | GRC / Gestión |
|---|---|---|---|---|
| **Fundamentos** | Security+, CC | Security+, CC | — | — |
| **Entry** | CySA+, SC-200, BTL1 | eJPT, PNPT | — | — |
| **Mid** | GCIA, GMON, GCIH, BTL2 | CPTS, OSCP, CRTP | AZ-500, AWS Security Specialty | ISO 27001 LA/LI |
| **Senior** | GCFA, GCFE, GREM, GCTI | CRTO, OSEP, OSWE, OSED, GXPN | CCSP, SC-100 | CISA, CRISC |
| **Líder** | CISSP, CISM | CISSP, CISM | CCSP | CISSP, CISM |

**Rangos de costo aproximados:**

- 💲 Económicas (~$200–500 USD): Security+, CySA+, eJPT, PNPT, BTL1, SC-200, AZ-500
- 💲💲 Medias (~$800–2,000 USD): OSCP, CRTP, CRTO, CPTS
- 💲💲💲 Altas ($6,000+ USD con training): todas las GIAC (GCIA, GCIH, GCFA, GREM, etc.)

---

## 9. Rutas de progresión ejemplo

### Ruta A: de cero a SOC Analyst

1. Fundamentos (redes, Linux, Windows) → **Security+**
2. Labs de detección (Blue Team Labs Online, LetsDefend, TryHackMe SOC) → **CySA+** o **BTL1**
3. Primer empleo SOC L1 → experiencia con SIEM (Splunk/Sentinel) → **SC-200**
4. A SOC L2 → **GCIH** o **GMON**
5. Especialización: DFIR (**GCFA**), Hunting o Detection Engineering

### Ruta B: de cero a Pentester

1. Fundamentos (redes, Linux, scripting Python/Bash) → **Security+**
2. Labs ofensivos (Hack The Box, TryHackMe) → **eJPT** o **PNPT**
3. Primer rol junior de pentesting → **OSCP**
4. Especialización: Active Directory (**CRTP**), Web (**OSWE**) o Red Team puro (**CRTO**)

### Ruta C: de cero a Cloud Security

1. Fundamentos + Security+
2. Fundamentos de una nube (AZ-900 / AWS Cloud Practitioner)
3. Rol de SOC o admin con exposición a cloud → **AZ-500** o **AWS Security Specialty**
4. Senior → **CCSP** o **SC-100**

### Ruta D: de cero a GRC / Auditoría

1. Fundamentos de seguridad → **Security+**
2. Conocimiento de frameworks (ISO 27001, NIST CSF, CIS Controls)
3. **ISO 27001 Lead Implementer/Auditor**
4. Senior → **CISA** o **CRISC** → gestión → **CISM**

---

## 10. Recursos para encontrar material de estudio

### Plataformas de práctica

| Plataforma | Enfoque | Costo |
|---|---|---|
| TryHackMe | Rutas guiadas (SOC, pentest, fundamentos) | Freemium |
| Hack The Box + HTB Academy | Máquinas y módulos estructurados | Freemium |
| LetsDefend | Simulación de SOC e IR | Freemium |
| Blue Team Labs Online | Detección, forense, hunting | Freemium |
| CyberDefenders | DFIR y threat intel | Freemium |
| PortSwigger Web Security Academy | Hacking web (del creador de Burp) | **Gratis** |
| OverTheWire / PicoCTF | Fundamentos en formato juego | **Gratis** |
| VulnHub | VMs vulnerables para practicar | **Gratis** |
| Malware-Traffic-Analysis.net | PCAPs de malware real con ejercicios | **Gratis** |
| Microsoft Learn | Labs oficiales de SC-200 / AZ-500 | **Gratis** |

### Canales de YouTube

| Canal | Enfoque |
|---|---|
| NetworkChuck | Fundamentos de redes y seguridad |
| John Hammond | CTFs, malware, blue/red team |
| IppSec | Walkthroughs de Hack The Box (ofensivo) |
| The Cyber Mentor (TCM) | Pentesting desde cero |
| LiveOverflow | Explotación y conceptos profundos |
| 13Cubed | DFIR y forense de memoria |
| HuskyHacks | Pentest y AD para principiantes |
| SANS / Black Hat / DEF CON (canales oficiales) | Charlas de conferencias |
| s4vitar (Hack4u) | Contenido en español, pentesting y AD |

### Documentación oficial de referencia

- **MITRE ATT&CK** (attack.mitre.org) — matriz de TTPs
- **OWASP** (owasp.org) — Top 10, WSTG, ASVS, Cheat Sheet Series
- **NIST** — SP 800-61 (IR), SP 800-115 (testing), CSF 2.0
- **The DFIR Report** (thedfirreport.com) — análisis de intrusiones reales
- **CISA** (cisa.gov) — avisos y guías
- **Paul Jerimy's Security Certification Roadmap** — mapa visual actualizado de certificaciones

### Tips de búsqueda

- **Busca en inglés:** hay mucho más material, más actualizado y de mayor profundidad
- Palabras clave que funcionan: `full course`, `crash course`, `hands on`, `walkthrough`, `explained`, `for beginners`
- Añade el año para filtrar material desactualizado: `"aws security 2026"`
- Operadores de Google útiles: `site:youtube.com "sigma rules"`, `filetype:pdf incident response playbook`
- Combina herramienta + caso de uso: `"sysmon detect powershell"`, `"KQL brute force detection"`, `"nmap smb enumeration"`

---

## Notas finales

- **Las certificaciones abren puertas, los labs y la experiencia consiguen el trabajo.** Combina cada certificación con práctica en HTB, TryHackMe, Blue Team Labs, LetsDefend o un home lab.
- **GIAC/SANS es el gold standard técnico**, pero su costo es alto; muchos esperan a que su empleador lo patrocine.
- **MITRE ATT&CK** es el lenguaje común de todos los equipos: dominarlo beneficia a Blue, Red y Purple por igual.
- **El inglés técnico es una herramienta más del roadmap:** la gran mayoría de documentación, cursos y reportes se publican primero (o solo) en inglés.
- Revisa las rutas cada 6–12 meses: el campo cambia rápido (hoy: cloud, identidad, detección basada en IA).
