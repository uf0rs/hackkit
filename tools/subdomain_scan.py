"""Сканер поддоменов: перебор слов из словаря через DNS-резолв."""

import socket
from concurrent.futures import ThreadPoolExecutor

from tools.ui import GREEN, RED, YELLOW, c, prompt

TIMEOUT = 2
WORKERS = 50

WORDS = [
    "www", "mail", "ftp", "webmail", "smtp", "pop", "ns1", "ns2", "dns",
    "mx", "blog", "dev", "staging", "api", "app", "admin", "portal", "test",
    "cdn", "static", "img", "media", "shop", "store", "forum", "wiki",
    "docs", "git", "gitlab", "jenkins", "ci", "vpn", "remote", "cloud",
    "db", "mysql", "redis", "elastic", "kibana", "grafana", "monitor",
    "status", "beta", "alpha", "demo", "internal", "intranet", "sso",
    "auth", "login", "mx1", "mx2", "autodiscover", "cpanel", "webdisk",
    "ns", "host", "server", "backend", "frontend", "node", "cdn1", "edge",
]


def _resolve(host: str) -> str | None:
    try:
        socket.setdefaulttimeout(TIMEOUT)
        ip = socket.gethostbyname(host)
        return f"{host} -> {ip}"
    except (socket.gaierror, socket.timeout, OSError):
        return None


def run() -> None:
    domain = input(prompt(c("Домен (example.com): ", YELLOW))).strip().lower().strip(".")
    if not domain or "." not in domain:
        print(c("Некорректный домен.", RED))
        return
    print(c(f"Перебираю {len(WORDS)} поддоменов {domain} ...", ))
    found = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        for res in pool.map(lambda w: _resolve(f"{w}.{domain}"), WORDS):
            if res:
                found.append(res)
                print(c(f"  [+] {res}", GREEN, ))
    print(c(f"\nГотово. Найдено: {len(found)}", YELLOW))
