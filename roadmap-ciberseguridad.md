# Roadmap de Ciberseguridad

Guía de progresión por equipos (Blue, Red, Purple y especializaciones) con las certificaciones, metodologías y prácticas más reconocidas de la industria en cada paso.

**Niveles de progresión:**

| Nivel | Descripción |
|---|---|
| **Fundamentos** | Base técnica común a todos los roles |
| **Entry / Junior** | 0–2 años de experiencia |
| **Mid** | 2–5 años de experiencia |
| **Senior** | 5+ años, referente técnico |
| **Líder** | Gestión, arquitectura, estrategia |

---

## 1. Fundamentos (base común)

Antes de elegir un equipo, todos los caminos comparten la misma base técnica.

### Habilidades

- **Redes:** modelo OSI, TCP/IP, DNS, HTTP/S, subnetting, análisis de tráfico (Wireshark)
- **Sistemas operativos:** Linux (administración, permisos, logs) y Windows (Active Directory básico, Event Viewer, registro)
- **Scripting:** Bash, Python, PowerShell
- **Seguridad básica:** triada CIA, tipos de ataque, criptografía básica (simétrica/asimétrica, hashing, TLS)
- **Virtualización y laboratorios:** VirtualBox/VMware, Docker, home labs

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

**Certificaciones:**

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | **GCIH (Certified Incident Handler)** | GIAC |
| Mid | CHFI (Computer Hacking Forensic Investigator) | EC-Council |
| Senior | **GCFA (Certified Forensic Analyst)** | GIAC |
| Senior | GCFE (Certified Forensic Examiner) | GIAC |

### 3.3 Threat Hunting

Búsqueda proactiva de amenazas que evadieron las defensas automáticas.

**Certificaciones:**

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | GCIH + dominio de MITRE ATT&CK | GIAC |
| Senior | GCFA / GMON | GIAC |

### 3.4 Detection Engineering

Diseño y mantenimiento de reglas de detección (SIEM, EDR, Sigma/YARA).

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

| Nivel | Certificación | Emisor | Notas |
|---|---|---|---|
| Entry | eJPT (Junior Penetration Tester) | INE | Práctica, ideal como primera cert ofensiva |
| Entry | PNPT (Practical Network Penetration Tester) | TCM Security | Muy práctica, buena relación costo/valor |
| Mid | CPTS (Certified Penetration Testing Specialist) | Hack The Box | Muy completa y exigente |
| Mid | **OSCP (Offensive Security Certified Professional)** | OffSec | **El estándar de la industria para pentesting** |

### 4.2 Active Directory y redes internas

| Nivel | Certificación | Emisor |
|---|---|---|
| Mid | CRTP (Certified Red Team Professional) | Altered Security |
| Mid–Senior | CRTE (Certified Red Team Expert) | Altered Security |

### 4.3 Red Team Operator (emulación de adversario)

| Nivel | Certificación | Emisor |
|---|---|---|
| Senior | CRTO (Certified Red Team Operator) | Zero-Point Security |
| Senior | OSEP (Experienced Penetration Tester) | OffSec |

### 4.4 Exploit Development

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
- MITRE ATT&CK en profundidad (mapeo de TTPs a detecciones)
- **Ciclo de validación continua:** emular TTP → verificar detección → ajustar regla → re-ejecutar (feedback loop Red↔Blue)
- **Métricas de cobertura:** % de técnicas ATT&CK con detección, tiempo medio de detección (MTTD)
- **MITRE Engenuity ATT&CK Evaluations:** referencia pública para comparar la capacidad de detección de los EDR del mercado
- Conocimiento tanto ofensivo como defensivo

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

| Certificación | Emisor | Nivel |
|---|---|---|
| AZ-500 (Azure Security Engineer) | Microsoft | Mid |
| AWS Certified Security – Specialty | AWS | Mid |
| Google Professional Cloud Security Engineer | Google Cloud | Mid |
| CCSP (Certified Cloud Security Professional) | (ISC)² | Senior |
| SC-100 (Cybersecurity Architect) | Microsoft | Senior |

**Prácticas y frameworks:** CIS Benchmarks, CSA Cloud Controls Matrix (CCM), Well-Architected Framework (pilar de seguridad), Zero Trust, herramientas CSPM/CNAPP.

### 6.2 AppSec / DevSecOps

| Certificación | Emisor | Nivel |
|---|---|---|
| GWAPT (Web Application Penetration Tester) | GIAC | Mid |
| Burp Suite Certified Practitioner | PortSwigger | Mid |
| OSWE (Web Expert) | OffSec | Senior |

**Prácticas y frameworks:** OWASP Top 10 y ASVS, OWASP SAMM, SSDLC (shift-left security), threat modeling con STRIDE, SAST/DAST/SCA integrados en el pipeline CI/CD.

### 6.3 Threat Intelligence

| Certificación | Emisor | Nivel |
|---|---|---|
| GCTI (Cyber Threat Intelligence) | GIAC | Mid–Senior |

**Prácticas y frameworks:** ciclo de inteligencia (dirección → recolección → procesamiento → análisis → difusión), Diamond Model, estándares STIX/TAXII para intercambio de inteligencia.

### 6.4 Malware Analysis / Reverse Engineering

| Certificación | Emisor | Nivel |
|---|---|---|
| GREM (Reverse Engineering Malware) | GIAC | Senior |

**Prácticas y frameworks:** análisis estático y dinámico, ejecución en sandboxes y VMs aisladas sin red, reglas YARA para clasificación y detección.

### 6.5 GRC / Auditoría (White Team)

| Certificación | Emisor | Nivel |
|---|---|---|
| ISO/IEC 27001 Lead Implementer / Lead Auditor | Varios (PECB, BSI) | Mid |
| CISA (Certified Information Systems Auditor) | ISACA | Mid–Senior |
| CRISC (Risk and Information Systems Controls) | ISACA | Mid–Senior |

**Prácticas y frameworks:** NIST CSF 2.0, ISO/IEC 27001 y 27005 (gestión de riesgo), CIS Controls v8, SOC 2, PCI DSS, COBIT, FAIR (cuantificación de riesgo financiero).

### 6.6 OT/ICS Security

| Certificación | Emisor | Nivel |
|---|---|---|
| GICSP (Global Industrial Cyber Security Professional) | GIAC | Mid |
| GRID (Response and Industrial Defense) | GIAC | Senior |

**Prácticas y frameworks:** IEC 62443, NIST SP 800-82 (seguridad en sistemas de control industrial), Modelo Purdue (segmentación de redes IT/OT).

---

## 7. Liderazgo y roles senior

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

## Notas finales

- **Las certificaciones abren puertas, los labs y la experiencia consiguen el trabajo.** Combina cada certificación con práctica en HTB, TryHackMe, Blue Team Labs, LetsDefend o un home lab.
- **GIAC/SANS es el gold standard técnico**, pero su costo es alto; muchos esperan a que su empleador lo patrocine.
- **MITRE ATT&CK** es el lenguaje común de todos los equipos: dominarlo beneficia a Blue, Red y Purple por igual.
- Revisa las rutas cada 6–12 meses: el campo cambia rápido (hoy: cloud, identidad, detección basada en IA).
