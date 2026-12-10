"""Catálogo de productos.

MODO VULNERABLE:
- /search concatena el input directamente en el SQL (inyección explotable;
  existe una tabla `secrets` con una flag para practicar UNION-based SQLi)
- /fetch?url= realiza peticiones a CUALQUIER URL (SSRF): metadata de la nube
  (169.254.169.254), servicios internos, etc.

MODO HARDENED:
- /search usa consultas parametrizadas
- /fetch valida esquema, bloquea IPs privadas/loopback/link-local/reservadas
  (incluye resolución DNS para evitar bypasses) y aplica allowlist de hosts
"""
import ipaddress
import logging
import os
import socket
import sqlite3
import urllib.error
import urllib.request
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Query

SECURITY_MODE = os.getenv("SECURITY_MODE", "vulnerable")
VULN = SECURITY_MODE == "vulnerable"
DB_PATH = "/data/catalog.db"
ALLOWED_FETCH_HOSTS = {
    h.strip().lower() for h in os.getenv("ALLOWED_FETCH_HOSTS", "example.com").split(",") if h.strip()
}

logging.basicConfig(level=logging.INFO, format="%(asctime)s service=catalog %(message)s")
log = logging.getLogger("catalog")

app = FastAPI(title="lab-catalog", version="1.0.0")


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS products ("
        "id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT, price REAL NOT NULL)"
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS secrets (id INTEGER PRIMARY KEY, flag TEXT NOT NULL, note TEXT)"
    )
    if conn.execute("SELECT COUNT(*) AS c FROM products").fetchone()["c"] == 0:
        products = [
            ("Laptop Pro 14", "Laptop de alto rendimiento", 1299.99),
            ("Mouse inalámbrico", "Mouse ergonómico", 24.50),
            ("Teclado mecánico", "Switches silenciosos", 89.90),
            ("Monitor 27\"", "Panel IPS 144Hz", 329.00),
            ("Hub USB-C", "7 puertos + HDMI", 45.00),
        ]
        conn.executemany(
            "INSERT INTO products (name, description, price) VALUES (?,?,?)", products
        )
        secrets = [
            ("FLAG{union_sqli_funciona}", "Dato que nunca debería filtrarse por /search"),
            ("AKIAIOSFODNN7EXAMPLE", "Credencial de ejemplo filtrada (clave de documentación de AWS)"),
        ]
        conn.executemany("INSERT INTO secrets (flag, note) VALUES (?,?)", secrets)
        conn.commit()
        log.info("event=db.seed detail=productos y secrets creados")
    conn.close()


init_db()


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "catalog", "mode": SECURITY_MODE}


@app.get("/products")
def list_products():
    conn = db()
    rows = conn.execute("SELECT id, name, description, price FROM products").fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.get("/search")
def search(q: str = Query(..., min_length=1)):
    conn = db()
    try:
        if VULN:
            # Vulnerabilidad: concatenación directa del input en la consulta.
            # Payload de ejemplo: ' UNION SELECT id, flag, note, 0 FROM secrets-- -
            query = f"SELECT id, name, description, price FROM products WHERE name LIKE '%{q}%'"
            log.warning("event=catalog.search query=\"%s\"", query)
            rows = conn.execute(query).fetchall()
        else:
            # Hardened: consulta parametrizada, el input nunca se interpreta como SQL
            rows = conn.execute(
                "SELECT id, name, description, price FROM products WHERE name LIKE ?",
                (f"%{q}%",),
            ).fetchall()
    except sqlite3.Error as exc:
        conn.close()
        if VULN:
            # Vulnerabilidad: errores verbosos que filtran el SQL interno
            raise HTTPException(status_code=500, detail=f"error SQL: {exc}")
        raise HTTPException(status_code=400, detail="búsqueda inválida")
    conn.close()
    return [dict(r) for r in rows]


def _is_forbidden_host(hostname: str) -> bool:
    """Hardened: resuelve el host y rechaza IPs privadas/loopback/link-local/reservadas."""
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(hostname))
    except (socket.gaierror, ValueError):
        return True
    return ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast


@app.get("/fetch")
def fetch(url: str = Query(...)):
    """Obtiene una URL remota. En vulnerable es un SSRF sin restricciones."""
    if not VULN:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise HTTPException(status_code=400, detail="URL inválida")
        host = parsed.hostname.lower()
        if host not in ALLOWED_FETCH_HOSTS:
            log.warning("event=catalog.fetch.denied url=%s reason=allowlist", url)
            raise HTTPException(status_code=403, detail="host no permitido")
        if _is_forbidden_host(host):
            log.warning("event=catalog.fetch.denied url=%s reason=ip_interna", url)
            raise HTTPException(status_code=403, detail="destino bloqueado")

    # En vulnerable llegamos aquí sin validar nada: SSRF puro
    log.info("event=catalog.fetch url=%s mode=%s", url, SECURITY_MODE)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "lab-catalog/1.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            body = resp.read(4096).decode("utf-8", errors="replace")
    except (urllib.error.URLError, ValueError, TimeoutError) as exc:
        raise HTTPException(status_code=502, detail=f"no se pudo obtener la URL: {exc}")
    return {"url": url, "status": resp.status, "body": body}
