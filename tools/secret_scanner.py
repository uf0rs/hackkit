"""Сканер секретов в файлах: ищет ключи, токены и пароли в коде."""

import os
import re

from tools.ui import RED, YELLOW, c, prompt

PATTERNS = [
    ("AWS Access Key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub Token", re.compile(r"gh[pousr]_[A-Za-z0-9]{36}")),
    ("Slack Token", re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}")),
    ("Private Key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("Google API Key", re.compile(r"AIza[0-9A-Za-z_\-]{35}")),
    ("JWT", re.compile(r"eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("Generic Secret", re.compile(
        r"(?:password|passwd|secret|api[_-]?key|token|auth)\s*[:=]\s*[\"'][^\"']{6,}[\"']",
        re.IGNORECASE)),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", ".idea", ".vscode"}
MAX_FILE_SIZE = 1_000_000  # 1 МБ


def scan(root: str) -> int:
    found = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            path = os.path.join(dirpath, name)
            try:
                if os.path.getsize(path) > MAX_FILE_SIZE:
                    continue
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for lineno, line in enumerate(f, 1):
                        for label, rx in PATTERNS:
                            if rx.search(line):
                                snippet = line.strip()[:80]
                                print(c(f"  [!] {label} | {path}:{lineno}", RED, ))
                                print(c(f"      {snippet}", YELLOW))
                                found += 1
            except OSError:
                continue
    return found


def run() -> None:
    root = input(prompt(c("Каталог для скана (точка = текущий): ", YELLOW))).strip() or "."
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        print(c("Каталог не найден.", RED))
        return
    print(c(f"Ищу секреты в {root} ...", YELLOW))
    found = scan(root)
    print(c(f"\nГотово. Найдено совпадений: {found}", YELLOW, ))
