"""Servicio de pedidos.

MODO VULNERABLE:
- IDOR: GET /orders/{id} devuelve pedidos de cualquier usuario
- GET /orders lista TODOS los pedidos de todos los usuarios
- PUT /orders/{id}/status (uso interno) sin autenticación servicio-a-servicio

MODO HARDENED:
- Autorización por recurso: solo el dueño o un admin ven cada pedido
- Recursos ajenos devuelven 404 (no se filtra ni su existencia)
- PUT de status exige X-Service-Token compartido entre servicios
"""
import logging
import os
import sqlite3
from datetime import datetime, timezone

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

SECURITY_MODE = os.getenv("SECURITY_MODE", "vulnerable")
VULN = SECURITY_MODE == "vulnerable"
JWT_SECRET = "secret123" if VULN else os.getenv("JWT_SECRET", "")
JWT_ALG = "HS256"
SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "")
DB_PATH = "/data/orders.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s service=orders %(message)s")
log = logging.getLogger("orders")

app = FastAPI(title="lab-orders", version="1.0.0")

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
        "CREATE TABLE IF NOT EXISTS orders ("
        "id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, product_id INTEGER NOT NULL, "
        "qty INTEGER NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL)"
    )
    if conn.execute("SELECT COUNT(*) AS c FROM orders").fetchone()["c"] == 0:
        now = datetime.now(timezone.utc).isoformat()
        conn.executemany(
            "INSERT INTO orders (user_id, product_id, qty, status, created_at) VALUES (?,?,?,?,?)",
            [(1, 1, 1, "paid", now), (2, 3, 2, "pending", now), (3, 4, 1, "pending", now)],
        )
        conn.commit()
        log.info("event=db.seed detail=pedidos iniciales creados")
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


class NewOrder(BaseModel):
    product_id: int
    qty: int = 1


class StatusUpdate(BaseModel):
    status: str


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "orders", "mode": SECURITY_MODE}


@app.post("/orders", status_code=201)
def create_order(order: NewOrder, user: dict = Depends(current_user)):
    conn = db()
    cur = conn.execute(
        "INSERT INTO orders (user_id, product_id, qty, status, created_at) VALUES (?,?,?,?,?)",
        (int(user["sub"]), order.product_id, order.qty, "pending", datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
    log.info("event=orders.create user=%s product=%s qty=%s", user["username"], order.product_id, order.qty)
    return {"id": cur.lastrowid, "status": "pending"}


@app.get("/orders")
def list_orders(user: dict = Depends(current_user)):
    conn = db()
    if VULN or user["role"] == "admin":
        # Vulnerable: Broken Object Level Authorization a nivel colección
        rows = conn.execute("SELECT * FROM orders ORDER BY id").fetchall()
    else:
        rows = conn.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY id", (int(user["sub"]),)).fetchall()
    conn.close()
    log.info("event=orders.list requester=%s count=%d", user["username"], len(rows))
    return [dict(r) for r in rows]


@app.get("/orders/{order_id}")
def get_order(order_id: int, user: dict = Depends(current_user)):
    conn = db()
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="pedido no encontrado")
    if not VULN and user["role"] != "admin" and row["user_id"] != int(user["sub"]):
        # Hardened: 404 para no filtrar la existencia de recursos ajenos
        log.warning("event=orders.read.denied requester=%s target=%s", user["username"], order_id)
        raise HTTPException(status_code=404, detail="pedido no encontrado")
    log.info("event=orders.read requester=%s target=%s owner=%s", user["username"], order_id, row["user_id"])
    return dict(row)


@app.put("/orders/{order_id}/status")
def update_status(
    order_id: int,
    body: StatusUpdate,
    x_service_token: str | None = Header(default=None),
):
    """Endpoint interno (lo llama payments). En vulnerable no pide credenciales."""
    if not VULN:
        if not SERVICE_TOKEN or x_service_token != SERVICE_TOKEN:
            log.warning("event=orders.status.denied target=%s", order_id)
            raise HTTPException(status_code=403, detail="token de servicio inválido")
    conn = db()
    cur = conn.execute("UPDATE orders SET status = ? WHERE id = ?", (body.status, order_id))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="pedido no encontrado")
    log.info("event=orders.status target=%s status=%s", order_id, body.status)
    return {"id": order_id, "status": body.status}
