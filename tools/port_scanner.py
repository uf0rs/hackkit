"""Быстрый сканер портов на чистом socket (multithreading)."""

import socket
from concurrent.futures import ThreadPoolExecutor

from tools.ui import GREEN, RED, CYAN, YELLOW, c, prompt

TIMEOUT = 0.4
WORKERS = 200

COMMON_PORTS = [
    21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995,
    1433, 1521, 2049, 3306, 3389, 5432, 5900, 6379, 8080, 8443,
    8888, 9200, 11211, 27017,
]


def _check(host: str, port: int) -> int | None:
    try:
        with socket.create_connection((host, port), timeout=TIMEOUT):
            return port
    except (socket.timeout, ConnectionRefusedError, OSError):
        return None


def run() -> None:
    host = input(prompt(c("Хост или IP: ", CYAN))).strip()
    if not host:
        print("Пустой хост.")
        return

    raw = input(prompt(c("Порты (1-1024, 'common' или пусто): ", CYAN))).strip().lower()
    if raw in ("", "common"):
        ports = COMMON_PORTS
    else:
        try:
            a, b = raw.split("-")
            ports = range(int(a), int(b) + 1)
        except ValueError:
            print("Неверный формат. Используй 1-1024 или 'common'.")
            return

    print(c(f"Сканирую {host} ...", YELLOW))
    open_ports = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for res in pool.map(lambda p: _check(host, p), ports):
            if res:
                open_ports.append(res)
                print(c(f"  [+] открыт: {res}", GREEN, ))

    if open_ports:
        print(c(f"\nГотово. Открытых портов: {len(open_ports)}", YELLOW, ) + c(f" -> {sorted(open_ports)}", GREEN))
    else:
        print(c("\nОткрытых портов не найдено.", RED))
