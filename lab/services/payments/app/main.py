"""Servicio de pagos simulado.

MODO VULNERABLE:
- Registra el número de tarjeta (PAN) completo en los logs (grave: PCI DSS)
- /webhook acepta cualquier petición sin verificar su autenticidad

MODO HARDENED:
- Solo se registra el PAN enmascarado (últimos 4 dígitos)
- /webhook exige firma HMAC-SHA256 del cuerpo con WEBHOOK_SECRET
  (cabecera X-Signature), verificada en tiempo constante
"""
import hashlib
import hmac
import json
import logging
import os
import sqlite3
import urllib.request

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

import jwt

SECURITY_MODE = os.getenv("SECURITY_MODE", "vulnerable")
VULN = SECURITY_MODE == "vulnerable"
JWT_SECRET = "secret123" if VULN else os.getenv("JWT_SECRET", "")
JWT_ALG = "HS256"
SERVICE_TOKEN = os.getenv("SERVICE_TOKEN", "")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "")
ORDERS_URL = os.getenv("ORDERS_URL", "http://orders:8004")
DB_PATH = "/data/payments.db"

logging.basicConfig(level=logging.INFO, format="%(asctime)s service=payments %(message)s")
log = logging.getLogger("payments")

app = FastAPI(title="lab-payments", version="1.0.0")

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
        "CREATE TABLE IF NOT EXISTS payments ("
        "id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL, last4 TEXT NOT NULL, "
        "amount REAL NOT NULL, status TEXT NOT NULL)"
    )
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


class Payment(BaseModel):
    order_id: int
    card_number: str
    cvv: str
    amount: float


def set_order_paid(order_id: int) -> None:
    """Notifica a orders que el pedido quedó pagado (best effort)."""
    try:
        req = urllib.request.Request(
            f"{ORDERS_URL}/orders/{order_id}/status",
            data=json.dumps({"status": "paid"}).encode(),
            method="PUT",
            headers={"Content-Type": "application/json", "X-Service-Token": SERVICE_TOKEN},
        )
        urllib.request.urlopen(req, timeout=5).read()
    except Exception as exc:  # noqa: BLE001 - best effort, el pago ya se registró
        log.warning("event=payments.notify.fail order=%s error=\"%s\"", order_id, exc)


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "payments", "mode": SECURITY_MODE}


@app.post("/pay", status_code=201)
def pay(payment: Payment, user: dict = Depends(current_user)):
    if not payment.card_number.isdigit() or len(payment.card_number) != 16:
        raise HTTPException(status_code=400, detail="número de tarjeta inválido")
    if not payment.cvv.isdigit() or len(payment.cvv) != 3:
        raise HTTPException(status_code=400, detail="cvv inválido")

    if VULN:
        # Vulnerabilidad grave: PAN completo en logs (violación de PCI DSS)
        log.info(
            "event=payments.process card=%s cvv=%s amount=%s user=%s",
            payment.card_number, payment.cvv, payment.amount, user["username"],
        )
    else:
        log.info(
            "event=payments.process card=****%s amount=%s user=%s",
            payment.card_number[-4:], payment.amount, user["username"],
        )

    conn = db()
    cur = conn.execute(
        "INSERT INTO payments (order_id, last4, amount, status) VALUES (?,?,?,?)",
        (payment.order_id, payment.card_number[-4:], payment.amount, "approved"),
    )
    conn.commit()
    conn.close()
    log.info("event=payments.approved order=%s payment_id=%s", payment.order_id, cur.lastrowid)
    set_order_paid(payment.order_id)
    return {"payment_id": cur.lastrowid, "order_id": payment.order_id, "status": "approved"}


@app.post("/webhook")
async def webhook(request: Request, x_signature: str | None = Header(default=None)):
    """Webhook de confirmación de pago (lo llamaría la pasarela externa)."""
    body = await request.body()
    if not VULN:
        # Hardened: verificación HMAC-SHA256 del cuerpo, en tiempo constante
        expected = hmac.new(WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()
        if not x_signature or not hmac.compare_digest(expected, x_signature):
            log.warning("event=payments.webhook.denied reason=firma_invalida")
            raise HTTPException(status_code=401, detail="firma inválida")

    try:
        payload = json.loads(body or b"{}")
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="cuerpo JSON inválido")

    order_id = int(payload.get("order_id", 0))
    log.info("event=payments.webhook order=%s mode=%s", order_id, SECURITY_MODE)
    if order_id:
        set_order_paid(order_id)
    return {"received": True, "order_id": order_id}
