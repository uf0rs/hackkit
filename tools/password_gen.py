"""Генератор паролей и парольных фраз на secrets (криптостойкий)."""

import math
import secrets
import string

from tools.ui import GREEN, YELLOW, c, prompt

LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"

# Частые слова для парольных фраз (diceware-стиль).
WORDS = [
    "apple", "river", "stone", "cloud", "tiger", "eagle", "storm", "ocean",
    "flame", "frost", "grape", "lemon", "mango", "pearl", "quest", "raven",
    "sugar", "thorn", "unity", "vivid", "wheat", "zephyr", "amber", "blaze",
    "cider", "dawn", "ember", "fable", "glide", "harbor", "ivory", "jewel",
    "karma", "lunar", "maple", "nova", "orbit", "prism", "quill", "ridge",
    "sage", "timber", "ultra", "vortex", "willow", "yonder", "atlas", "brisk",
    "copper", "delta", "echo", "flux", "glyph", "helix", "index", "jasper",
    "krypton", "lumen", "magnet", "nimbus", "onyx", "pixel", "quartz", "radar",
    "sonic", "terra", "umbra", "vector", "waltz", "xenon", "yacht", "zenith",
]


def entropy_bits(pool_size: int, length: int) -> float:
    return length * math.log2(pool_size) if pool_size > 1 else 0.0


def run() -> None:
    print(c("  1) Случайный пароль", GREEN))
    print(c("  2) Парольная фраза (4-6 слов)", GREEN))
    choice = input(prompt(c("Выбор [1]: ", YELLOW))).strip() or "1"

    if choice == "2":
        n = input(prompt(c("Сколько слов [4]: ", YELLOW))).strip()
        n = int(n) if n.isdigit() else 4
        n = max(3, min(n, 8))
        words = [secrets.choice(WORDS) for _ in range(n)]
        pwd = "-".join(words)
        pool = len(WORDS)
    else:
        length = input(prompt(c("Длина [16]: ", YELLOW))).strip()
        length = int(length) if length.isdigit() else 16
        length = max(8, min(length, 128))
        pool_chars = LOWERCASE + UPPERCASE + DIGITS + SYMBOLS
        # Гарантируем по одному символу из каждой группы
        pwd_list = [
            secrets.choice(LOWERCASE),
            secrets.choice(UPPERCASE),
            secrets.choice(DIGITS),
            secrets.choice(SYMBOLS),
        ]
        pwd_list += [secrets.choice(pool_chars) for _ in range(length - 4)]
        secrets.SystemRandom().shuffle(pwd_list)
        pwd = "".join(pwd_list)
        pool = len(pool_chars)

    bits = entropy_bits(pool, len(pwd.split("-")) if choice == "2" else len(pwd))
    print(c(f"\n  Пароль: ", GREEN) + c(pwd, GREEN, ))
    print(c(f"  Энтропия: ~{bits:.0f} бит", YELLOW))
