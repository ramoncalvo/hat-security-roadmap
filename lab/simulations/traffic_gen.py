"""Generador de tráfico legítimo (baseline).

Simula usuarios normales: login, navegación del catálogo, creación y pago de
pedidos. Sirve para tener ruido "bueno" en los logs y en las métricas de red
antes de lanzar los ataques: así practicas distinguir normal de anómalo.

Uso:
  python traffic_gen.py                          # 20 rondas contra la red docker
  python traffic_gen.py --base http://localhost:8080 --rounds 50 --delay 0.5
"""
import argparse
import json
import random
import sys
import time
import urllib.error
import urllib.request

USERS = [("alice", "alice123"), ("bob", "bob123")]


def request(method: str, url: str, body: dict | None = None, token: str | None = None) -> int:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except urllib.error.URLError:
        return -1


def login(base: str, username: str, password: str) -> str | None:
    req = urllib.request.Request(
        f"{base}/api/auth/login",
        data=json.dumps({"username": username, "password": password}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())["access_token"]
    except (urllib.error.URLError, KeyError, json.JSONDecodeError):
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", default="http://frontend", help="URL del gateway (nginx)")
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--delay", type=float, default=1.0)
    args = parser.parse_args()

    print(f"[*] Generando tráfico legítimo contra {args.base} ({args.rounds} rondas)")
    for i in range(1, args.rounds + 1):
        username, password = random.choice(USERS)
        token = login(args.base, username, password)
        if not token:
            print(f"  [{i}] login de {username} falló")
            time.sleep(args.delay)
            continue

        request("GET", f"{args.base}/api/catalog/products")
        request("GET", f"{args.base}/api/catalog/search?q={random.choice(['mouse', 'teclado', 'monitor'])}")
        order_status = request(
            "POST", f"{args.base}/api/orders/orders",
            body={"product_id": random.randint(1, 5), "qty": random.randint(1, 3)}, token=token,
        )
        request("GET", f"{args.base}/api/orders/orders", token=token)
        if random.random() < 0.5:
            request(
                "POST", f"{args.base}/api/payments/pay",
                body={"order_id": random.randint(1, 5), "card_number": "4111111111111111",
                      "cvv": "123", "amount": round(random.uniform(20, 500), 2)},
                token=token,
            )
        print(f"  [{i}] {username}: navegación + pedido (HTTP {order_status})")
        time.sleep(args.delay)

    print("[+] Tráfico generado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
