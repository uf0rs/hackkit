"""Генератор TOTP (2FA) кодов — как Google Authenticator, но в терминале."""

import base64
import hmac
import hashlib
import secrets
import string
import time

from tools.ui import GREEN, RED, YELLOW, c, prompt

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"  # base32


def generate_secret(length: int = 32) -> str:
    return "".join(secrets.choice(ALPHABET) for _ in range(length))


def totp(secret_b32: str, t: int | None = None, step: int = 30, digits: int = 6) -> str:
    key = base64.b32decode(secret_b32.upper() + "=" * (-len(secret_b32) % 8))
    counter = int(time.time() if t is None else t) // step
    msg = counter.to_bytes(8, "big")
    h = hmac.new(key, msg, hashlib.sha1).digest()
    offset = h[-1] & 0x0F
    code = (int.from_bytes(h[offset:offset + 4], "big") & 0x7FFFFFFF) % (10 ** digits)
    return f"{code:0{digits}d}"


def run() -> None:
    print(c("  1) Сгенерировать новый секрет (для сайта/сервиса)", GREEN))
    print(c("  2) Показать код по секрету", GREEN))
    choice = input(prompt(c("Выбор [1]: ", YELLOW))).strip() or "1"

    if choice == "1":
        secret = generate_secret()
        print(c(f"\n  Секрет (добавь его в приложении 2FA): ", YELLOW) + c(secret, YELLOW, ))
        print(c("  Сохрани секрет в безопасном месте!\n", RED))

    secret = input(prompt(c("Base32-секрет: ", YELLOW))).strip().upper() if choice == "2" else secret
    if not secret:
        print(c("Пустой секрет.", RED))
        return

    print(c("\n  Ctrl+C — выход.\n", ))
    try:
        while True:
            left = 30 - int(time.time()) % 30
            print(c("\r  Код: ", ) + c(totp(secret), YELLOW, ) + c(f"   осталось {left:2d} сек ", ), end="", flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        print(c("\nВыход.", YELLOW))
