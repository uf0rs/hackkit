"""Шифрование и расшифровка файлов (чистый стандартный модуль).

Схема: PBKDF2-HMAC-SHA256 (200k итераций) -> ключ,
потоковый шифр SHA-256 в режиме счётчика (CTR),
целостность — HMAC-SHA256 (encrypt-then-MAC).
"""

import hashlib
import hmac
import os

from tools.ui import GREEN, RED, YELLOW, c, prompt

MAGIC = b"HCK1"
SALT_LEN = 16
NONCE_LEN = 16
KEY_LEN = 32
PBKDF2_ROUNDS = 200_000
CHUNK = 65536


def _derive_keys(password: str, salt: bytes) -> tuple[bytes, bytes]:
    material = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ROUNDS, dklen=KEY_LEN * 2
    )
    return material[:KEY_LEN], material[KEY_LEN:]


def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        out += hashlib.sha256(enc_key + nonce + counter.to_bytes(8, "big")).digest()
        counter += 1
    return bytes(out[:length])


def encrypt_file(path: str, password: str) -> str:
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    enc_key, mac_key = _derive_keys(password, salt)

    out_path = path + ".hck"
    with open(path, "rb") as fin, open(out_path, "wb") as fout:
        fout.write(MAGIC + salt + nonce)
        counter = 0
        while True:
            chunk = fin.read(CHUNK)
            if not chunk:
                break
            ks = _keystream(enc_key, nonce + counter.to_bytes(8, "big"), len(chunk))
            fout.write(bytes(a ^ b for a, b in zip(chunk, ks)))
            counter += 1

    # HMAC по всему файлу кроме магии (encrypt-then-MAC)
    with open(out_path, "rb") as f:
        data = f.read()
    tag = hmac.new(mac_key, data[len(MAGIC):], hashlib.sha256).digest()
    with open(out_path, "ab") as f:
        f.write(tag)
    return out_path


def decrypt_file(path: str, password: str) -> str:
    with open(path, "rb") as f:
        data = f.read()

    if not data.startswith(MAGIC):
        raise ValueError("Не файл HackKit (.hck)")
    if len(data) < len(MAGIC) + SALT_LEN + NONCE_LEN + 32:
        raise ValueError("Файл повреждён или обрезан")

    body, tag = data[:-32], data[-32:]
    salt = data[len(MAGIC):len(MAGIC) + SALT_LEN]
    nonce = data[len(MAGIC) + SALT_LEN:len(MAGIC) + SALT_LEN + NONCE_LEN]
    enc_key, mac_key = _derive_keys(password, salt)

    if not hmac.compare_digest(hmac.new(mac_key, body[len(MAGIC):], hashlib.sha256).digest(), tag):
        raise ValueError("Неверный пароль или файл повреждён (HMAC не совпал)")

    payload = body[len(MAGIC) + SALT_LEN + NONCE_LEN:]
    out_path = path[:-4] if path.endswith(".hck") else path + ".dec"
    with open(out_path, "wb") as fout:
        counter = 0
        pos = 0
        while pos < len(payload):
            chunk = payload[pos:pos + CHUNK]
            pos += CHUNK
            ks = _keystream(enc_key, nonce + counter.to_bytes(8, "big"), len(chunk))
            fout.write(bytes(a ^ b for a, b in zip(chunk, ks)))
            counter += 1
    return out_path


def run() -> None:
    print(c("  1) Зашифровать файл", GREEN))
    print(c("  2) Расшифровать файл", GREEN))
    choice = input(prompt(c("Выбор [1]: ", YELLOW))).strip() or "1"
    path = input(prompt(c("Путь к файлу: ", YELLOW))).strip().strip('"')
    password = input(prompt(c("Пароль: ", YELLOW))).strip()
    if not password:
        print(c("Пустой пароль.", RED))
        return

    try:
        if choice == "2":
            out = decrypt_file(path, password)
        else:
            out = encrypt_file(path, password)
        print(c(f"Готово: {out}", GREEN))
    except ValueError as e:
        print(c(f"Ошибка: {e}", RED))
    except OSError as e:
        print(c(f"Не удалось открыть файл: {e}", RED))
