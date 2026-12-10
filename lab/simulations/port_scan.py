"""Escáner de puertos TCP (connect scan) para labs de firewall y detección.

Genera el patrón clásico de reconocimiento que deberían detectar los
controles de red (GuardDuty, Defender for Cloud, SCC Event Threat Detection)
y sirve para verificar reglas de Security Groups / NSG / firewall de VPC:
escanea antes y después de cambiar una regla y compara resultados.

Uso:
  python port_scan.py                                   # objetivos del lab, puertos comunes
  python port_scan.py --hosts 10.0.0.5 --ports 22,80,443,8001-8005
  python port_scan.py --hosts frontend,auth --ports 1-1024 --fast
"""
import argparse
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor

DEFAULT_HOSTS = "frontend,auth,users,catalog,orders,payments"
DEFAULT_PORTS = "22,80,443,3000,3306,5432,6379,8001-8005,8080,9000,27017"


def parse_ports(spec: str) -> list[int]:
    ports = set()
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            lo, hi = part.split("-", 1)
            ports.update(range(int(lo), int(hi) + 1))
        elif part:
            ports.add(int(part))
    return sorted(p for p in ports if 1 <= p <= 65535)


def try_connect(host: str, port: int, timeout: float) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return sock.connect_ex((host, port)) == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--hosts", default=DEFAULT_HOSTS, help="lista separada por comas")
    parser.add_argument("--ports", default=DEFAULT_PORTS, help="ej: 22,80,8001-8005")
    parser.add_argument("--fast", action="store_true", help="timeout agresivo (más ruido, más rápido)")
    parser.add_argument("--all", action="store_true", help="mostrar también puertos cerrados")
    args = parser.parse_args()

    timeout = 0.3 if args.fast else 0.8
    ports = parse_ports(args.ports)
    started = time.time()
    total_open = 0

    for host in [h.strip() for h in args.hosts.split(",") if h.strip()]:
        try:
            ip = socket.gethostbyname(host)
        except socket.gaierror:
            print(f"[!] {host}: no se pudo resolver")
            continue
        print(f"\n=== {host} ({ip}) — {len(ports)} puertos ===")
        with ThreadPoolExecutor(max_workers=64) as pool:
            results = dict(zip(ports, pool.map(lambda p: try_connect(ip, p, timeout), ports)))
        open_ports = [p for p, ok in results.items() if ok]
        total_open += len(open_ports)
        for port, ok in sorted(results.items()):
            if ok:
                print(f"  {port:>5}/tcp  OPEN")
            elif args.all:
                print(f"  {port:>5}/tcp  closed")
        if not open_ports:
            print("  (ningún puerto abierto)")

    elapsed = time.time() - started
    print(f"\n[+] Escaneo completado en {elapsed:.1f}s — {total_open} puertos abiertos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
