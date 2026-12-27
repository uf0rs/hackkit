"""Проверка пароля на утечки через Have I Been Pwned (k-анонимность).

Отправляется только первые 5 символов SHA-1 хэша — сам пароль не уходит.
Требуется интернет.
"""

import hashlib
import urllib.request

from tools.ui import GREEN, RED, YELLOW, c, prompt

API = "https://api.pwnedpasswords.com/range/{}"


def check(password: str) -> int:
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix, suffix = sha1[:5], sha1[5:]
    req = urllib.request.Request(
        API.format(prefix), headers={"User-Agent": "HackKit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = resp.read().decode("utf-8", errors="ignore")
    for line in body.splitlines():
        h, _, count = line.partition(":")
        if h == suffix:
            return int(count)
    return 0


def run() -> None:
    password = input(prompt(c("Пароль для проверки: ", YELLOW))).strip()
    if not password:
        print(c("Пустой пароль.", RED))
        return
    print(c("Проверяю (отправляется только хэш-префикс)...", ))
    try:
        count = check(password)
    except Exception as e:
        print(c(f"Ошибка сети: {e}", RED))
        return
    if count:
        print(c(f"[!] ПАРОЛЬ УТЕК {count} раз(а) — немедленно смени его!", RED, ))
    else:
        print(c("[OK] Пароль не найден в известных утечках.", GREEN, ))
    print(c("Подсказка: используй длинные уникальные пароли (менеджер паролей).", YELLOW))
