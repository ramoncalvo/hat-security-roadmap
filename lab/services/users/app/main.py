"""Servicio de perfiles de usuario.

MODO VULNERABLE:
- IDOR/BOLA: cualquier token válido puede leer el perfil de cualquier usuario
- GET /users (listado completo) accesible para cualquier usuario autenticado

MODO HARDENED:
- Solo el propio usuario o un admin pueden leer un perfil (autorización por recurso)
- GET /users requiere rol admin
"""
import logging
import os
import sqlite3

import jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

SECURITY_MODE = os.getenv("SECURITY_MODE", "vulnerable")
VULN = SECURITY_MODE == "vulnerable"
JWT_SECRET = "secret123" if VULN else os.getenv("JWT_SECRET", "")
JWT_ALG = "HS256"
DB_PATH = "/data/users.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s service=users %(message)s")
log = logging.getLogger("users")

app = FastAPI(title="lab-users", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if VULN else [os.getenv("FRONTEND_ORIGIN", "http://localhost:8080")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bearer = HTTPBearer(auto_error=False)


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = db()
    conn.execute(
        "CREATE TABLE IF NOT EXISTS profiles ("
        "id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, "
        "email TEXT NOT NULL, full_name TEXT NOT NULL, role TEXT NOT NULL)"
    )
    if conn.execute("SELECT COUNT(*) AS c FROM profiles").fetchone()["c"] == 0:
        # IDs alineados con los usuarios semilla del servicio auth
        seed = [
            (1, "admin", "admin@lab.local", "Administrador del lab", "admin"),
            (2, "alice", "alice@lab.local", "Alice García", "user"),
            (3, "bob", "bob@lab.local", "Bob Pérez", "user"),
        ]
        conn.executemany(
            "INSERT INTO profiles (id, username, email, full_name, role) VALUES (?,?,?,?,?)", seed
        )
        conn.commit()
        log.info("event=db.seed detail=perfiles iniciales creados")
    conn.close()


init_db()


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.PyJWTError:
        if VULN:
            return jwt.decode(token, options={"verify_signature": False, "verify_exp": False})
        raise HTTPException(status_code=401, detail="token inválido o expirado")


def current_user(creds: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    if creds is None:
        raise HTTPException(status_code=401, detail="falta el token de autorización")
    return decode_token(creds.credentials)


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "users", "mode": SECURITY_MODE}


@app.get("/users/{user_id}")
def get_user(user_id: int, user: dict = Depends(current_user)):
    if not VULN and user["role"] != "admin" and user["sub"] != str(user_id):
        # Hardened: autorización contra el dueño del recurso en CADA petición
        log.warning("event=users.read.denied requester=%s target=%s", user["username"], user_id)
        raise HTTPException(status_code=403, detail="no autorizado")

    conn = db()
    row = conn.execute(
        "SELECT id, username, email, full_name, role FROM profiles WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="usuario no encontrado")
    log.info("event=users.read requester=%s target=%s", user["username"], user_id)
    return dict(row)


@app.get("/users")
def list_users(user: dict = Depends(current_user)):
    if not VULN and user["role"] != "admin":
        log.warning("event=users.list.denied requester=%s", user["username"])
        raise HTTPException(status_code=403, detail="se requiere rol admin")

    conn = db()
    rows = conn.execute("SELECT id, username, email, full_name, role FROM profiles").fetchall()
    conn.close()
    # En vulnerable esto es Broken Function Level Authorization: cualquier usuario lista todo
    log.info("event=users.list requester=%s role=%s count=%d", user["username"], user["role"], len(rows))
    return [dict(r) for r in rows]
