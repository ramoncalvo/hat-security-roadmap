"""Servicio de autenticación del laboratorio.

Emite y verifica JWT. El comportamiento cambia según SECURITY_MODE:

MODO VULNERABLE (misconfiguraciones intencionales para practicar):
- Secreto JWT hardcodeado y débil: "secret123" (adivinable / en diccionarios)
- Acepta tokens forjados con alg=none (sin firma)
- Tokens con expiración de 30 días
- Registra credenciales en texto plano en los logs (NUNCA hacer esto)
- Sin bloqueo ante fuerza bruta y errores verbosos (permite enumerar usuarios)
- Mass assignment: el cliente puede autoregistrarse con role=admin

MODO HARDENED:
- Secreto desde JWT_SECRET (mínimo 32 chars, falla al arrancar si falta)
- Expiración de 15 minutos, PBKDF2 con salt por usuario
- Bloqueo temporal (5 min) tras 5 intentos fallidos
- Errores genéricos ("credenciales inválidas")
"""
import hashlib
import hmac
import logging
import os
import sqlite3
import time
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

# --------------------------------------------------------------------------
# Configuración según modo
# --------------------------------------------------------------------------
SECURITY_MODE = os.getenv("SECURITY_MODE", "vulnerable")
VULN = SECURITY_MODE == "vulnerable"
JWT_ALG = "HS256"

if VULN:
    JWT_SECRET = "secret123"                 # vulnerable: secreto débil hardcodeado
    TOKEN_TTL_MIN = 60 * 24 * 30             # vulnerable: 30 días
else:
    JWT_SECRET = os.getenv("JWT_SECRET", "")
    if len(JWT_SECRET) < 32:
        # Fail closed: en hardened no arrancamos con configuración insegura
        raise RuntimeError("SECURITY_MODE=hardened requiere JWT_SECRET de al menos 32 caracteres")
    TOKEN_TTL_MIN = 15

DB_PATH = "/data/auth.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s service=auth %(message)s")
log = logging.getLogger("auth")

app = FastAPI(title="lab-auth", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    # vulnerable: cualquier origen; hardened: solo el frontend
    allow_origins=["*"] if VULN else [os.getenv("FRONTEND_ORIGIN", "http://localhost:8080")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer = HTTPBearer(auto_error=False)

# Intentos fallidos en memoria (solo se usa en hardened): user -> [fallos, bloqueado_hasta]
_attempts: dict[str, list[float]] = {}


# --------------------------------------------------------------------------
# Persistencia (SQLite autocontenida)
# --------------------------------------------------------------------------
def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


def init_db() -> None:
    conn = db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS users ("
        "id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, "
        "salt TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL)"
    )
    if conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"] == 0:
        # Credenciales débiles A PROPÓSITO para los labs de fuerza bruta
        seed = [("admin", "admin123", "admin"), ("alice", "alice123", "user"), ("bob", "bob123", "user")]
        for username, password, role in seed:
            salt = os.urandom(8).hex()
            conn.execute(
                "INSERT INTO users (username, salt, password_hash, role) VALUES (?,?,?,?)",
                (username, salt, hash_password(password, salt), role),
            )
        conn.commit()
        log.info("event=db.seed detail=usuarios iniciales creados")
    conn.close()


init_db()


# --------------------------------------------------------------------------
# Modelos y helpers JWT
# --------------------------------------------------------------------------
class Credentials(BaseModel):
    username: str
    password: str
    role: str | None = None  # en vulnerable permite mass assignment (role=admin)


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "-"


def make_token(user_id: int, username: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "username": username,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=TOKEN_TTL_MIN)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def decode_token(token: str) -> dict:
    """Verifica el JWT. En modo vulnerable acepta también alg=none (token sin firmar)."""
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.PyJWTError:
        if VULN:
            # Vulnerabilidad intencional: firma no verificada
            return jwt.decode(token, options={"verify_signature": False, "verify_exp": False})
        raise HTTPException(status_code=401, detail="token inválido o expirado")


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status_code=401, detail="falta el token de autorización")
    return decode_token(creds.credentials)


# --------------------------------------------------------------------------
# Endpoints
# --------------------------------------------------------------------------
@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "auth", "mode": SECURITY_MODE}


@app.post("/register", status_code=201)
def register(creds: Credentials, request: Request):
    role = "user"
    if VULN and creds.role:
        # Vulnerabilidad: mass assignment — el cliente elige su propio rol
        role = creds.role
    salt = os.urandom(8).hex()
    conn = db()
    try:
        cur = conn.execute(
            "INSERT INTO users (username, salt, password_hash, role) VALUES (?,?,?,?)",
            (creds.username, salt, hash_password(creds.password, salt), role),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code=409, detail="el usuario ya existe")
    conn.close()
    log.info("event=auth.register user=%s role=%s src=%s", creds.username, role, client_ip(request))
    return {"id": cur.lastrowid, "username": creds.username, "role": role}


@app.post("/login")
def login(creds: Credentials, request: Request):
    ip = client_ip(request)

    if not VULN:
        att = _attempts.get(creds.username)
        if att and att[1] > time.time():
            log.warning("event=auth.login.blocked user=%s src=%s reason=lockout", creds.username, ip)
            raise HTTPException(status_code=429, detail="cuenta bloqueada temporalmente")

    if VULN:
        # Vulnerabilidad: credenciales en texto plano en los logs
        log.info("event=auth.login.attempt user=%s password=%s src=%s", creds.username, creds.password, ip)

    conn = db()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (creds.username,)).fetchone()
    conn.close()

    ok = row is not None and hmac.compare_digest(
        row["password_hash"], hash_password(creds.password, row["salt"])
    )
    if not ok:
        if VULN:
            # Vulnerabilidad: errores verbosos que permiten enumerar usuarios válidos
            detail = "el usuario no existe" if row is None else "contraseña incorrecta"
        else:
            detail = "credenciales inválidas"
            att = _attempts.setdefault(creds.username, [0, 0.0])
            att[0] += 1
            if att[0] >= 5:
                att[1] = time.time() + 300  # bloqueo de 5 minutos
                att[0] = 0
        log.warning("event=auth.login.fail user=%s src=%s reason=\"%s\"", creds.username, ip, detail)
        raise HTTPException(status_code=401, detail=detail)

    if not VULN:
        _attempts.pop(creds.username, None)
    log.info("event=auth.login.success user=%s role=%s src=%s", row["username"], row["role"], ip)
    return {
        "access_token": make_token(row["id"], row["username"], row["role"]),
        "token_type": "bearer",
        "expires_in": TOKEN_TTL_MIN * 60,
    }


@app.get("/me")
def me(user: dict = Depends(current_user)):
    return {"id": user["sub"], "username": user["username"], "role": user["role"]}
