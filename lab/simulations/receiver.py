"""Receptor C2 falso para la simulación de exfiltración.

Registra en stdout (y reconstruye en memoria) todo lo que exfil_sim.py envía.
Corre como el servicio `c2-receiver` del perfil `sim`.

Uso:
  python receiver.py --port 9000
"""
import argparse
import base64
import json
import logging
from http.server import BaseHTTPRequestHandler, HTTPServer

logging.basicConfig(level=logging.INFO, format="%(asctime)s c2 %(message)s")
log = logging.getLogger("c2")

received: dict[int, str] = {}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            payload = json.loads(body)
            received[payload["seq"]] = payload["data"]
            log.warning(
                "event=exfil.chunk path=%s seq=%s/%s bytes=%s",
                self.path, payload["seq"], payload["total"], len(payload["data"]),
            )
            if len(received) == payload["total"]:
                data = base64.b64decode("".join(received[k] for k in sorted(received)))
                log.warning("event=exfil.complete total_bytes=%d preview=\"%.120s\"", len(data), data.decode(errors="replace"))
                received.clear()
        except (json.JSONDecodeError, KeyError):
            log.info("event=exfil.raw path=%s body=\"%.200s\"", self.path, body.decode(errors="replace"))
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": true}')

    def log_message(self, fmt, *args):  # silencia el log por defecto de http.server
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=9000)
    args = parser.parse_args()
    log.info("event=c2.start port=%d", args.port)
    HTTPServer(("0.0.0.0", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
