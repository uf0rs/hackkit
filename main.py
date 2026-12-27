#!/usr/bin/env python3
"""HackKit — утилиты для разведки и безопасности на чистом Python.

При запуске открывает Telegram-канал: https://t.me/HSIIHprime
Запуск: python main.py
"""

import sys
import webbrowser

from tools import ui

TGK_URL = "https://t.me/HSIIHprime"

MENU = [
    ("1", "Сканер портов", "tools.port_scanner"),
    ("2", "Сканер секретов в коде", "tools.secret_scanner"),
    ("3", "Генератор паролей", "tools.password_gen"),
    ("4", "Шифрование файлов", "tools.file_cipher"),
    ("5", "Генератор 2FA (TOTP)", "tools.totp"),
    ("6", "Проверка пароля на утечки", "tools.breach_check"),
    ("7", "Сканер поддоменов", "tools.subdomain_scan"),
    ("8", "OSINT по нику", "tools.nick_osint"),
]


def open_tgk() -> None:
    print(ui.c(f"  ▸ Открываю канал: {TGK_URL}", ui.MAGENTA))
    try:
        webbrowser.open(TGK_URL)
    except Exception as e:
        print(ui.c(f"  ! Не удалось открыть браузер: {e}", ui.RED))


def draw_header() -> None:
    print()
    print(ui.c("     HACKKIT  ·  T E R M I N A L   T O O L K I T   ·   v1.0", ui.YELLOW, ui.BOLD))
    print(ui.c(f"     {TGK_URL}", ui.DIM))


def draw_menu() -> None:
    lines = []
    for key, title, _ in MENU:
        num = ui.c(f" [{key}] ", ui.YELLOW, ui.BOLD)
        arrow = ui.c("▌ ", ui.MAGENTA)
        lines.append(f"{num}{arrow}{ui.c(title, ui.WHITE)}")
    lines.append("")
    lines.append(f"     {ui.c(' [0] ', ui.YELLOW, ui.BOLD)}{ui.c('Выход', ui.RED)}")
    print(ui.box(lines))


def main() -> None:
    # Кириллица не должна ломаться при перенаправлении вывода в файл/pipe
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ui.enable()

    print(ui.c("\n  HACKKIT BOOT ... SYSTEM READY", ui.GREEN, ui.BOLD))
    open_tgk()

    while True:
        draw_header()
        draw_menu()

        choice = input(ui.prompt(ui.c("Выбор: ", ui.BOLD))).strip()
        if choice == "0":
            print()
            print(ui.hr("─", ui.MAGENTA))
            print(ui.c("  GOODBYE! Подписывайся:", ui.YELLOW, ui.BOLD))
            print(ui.c(f"  {TGK_URL}", ui.CYAN, ui.BOLD))
            print(ui.hr("─", ui.MAGENTA))
            break

        entry = next(((k, t, m) for k, t, m in MENU if k == choice), None)
        if not entry:
            print(ui.c("  ! Нет такого пункта.", ui.RED))
            continue

        _, title, module_path = entry
        print()
        print(ui.c(f"  ┌─ {title} ", ui.CYAN, ui.BOLD) + ui.c("─" * max(0, 40 - len(title)), ui.CYAN))

        try:
            module = __import__(module_path, fromlist=["run"])
            module.run()
        except KeyboardInterrupt:
            print(ui.c("\n  Действие отменено.", ui.YELLOW))
        except Exception as e:
            print(ui.c(f"  Ошибка: {e}", ui.RED))

        input(ui.prompt(ui.c("[Enter — вернуться в меню]", ui.DIM)))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(ui.c("\n\n  Выход.", ui.YELLOW))
        sys.exit(0)
