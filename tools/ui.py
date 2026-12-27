"""Ретро-стиль HackKit: ANSI-цвета, рамки, баннер (без внешних библиотек)."""

import os

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"


def enable() -> None:
    """Включает ANSI-цвета в Windows-консоли и терминалах."""
    if os.name == "nt":
        os.system("")  # включает VT-обработку в cmd/PowerShell
        try:
            import ctypes
            k32 = ctypes.windll.kernel32
            handle = k32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_uint32()
            if k32.GetConsoleMode(handle, ctypes.byref(mode)):
                k32.SetConsoleMode(handle, mode.value | 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        except Exception:
            pass


def c(text, *codes) -> str:
    """Окрашивает текст: c('текст', RED, BOLD)."""
    if not codes:
        return str(text)
    return "".join(codes) + str(text) + RESET


# ── ASCII-буквы в духе 80-х (ANSI Shadow) ───────────────────────────
_LETTERS = {
    "H": ["██╗  ██╗", "██║ ██╔╝", "█████╔╝ ", "██╔═██╗ ", "██║  ██╗", "╚═╝  ╚═╝"],
    "A": ["██╗ ██╗", "██║██╔╝", "█████╔╝", "██╔═██╗", "██║  ██╗", "╚═╝  ╚═╝"],
    "C": ["██████╗", "██╔══██╗", "██║", "██║", "╚██████╔╝", " ╚═════╝"],
    "K": ["██╗  ██╗", "██║ ██╔╝", "█████╔╝ ", "██╔═██╗ ", "██║  ██╗", "╚═╝  ╚═╝"],
    "I": ["██╗", "██║", "██║", "██║", "██║", "╚═╝"],
    "T": ["██████╗", "╚════██╗", "  ████╔╝", "  ██╔██╗ ", " ██╔╝ ██╗", " ╚═╝  ╚═╝"],
}

_ROW_COLORS = [MAGENTA, MAGENTA, CYAN, CYAN, YELLOW, YELLOW]


def banner(word: str = "HACKKIT") -> str:
    """Собирает градиентный ASCII-баннер из слова HACKKIT."""
    rows = []
    for row in range(6):
        parts = []
        for ch in word:
            art = _LETTERS[ch]
            width = max(len(r) for r in art)
            parts.append(art[row].ljust(width))
        line = "  ".join(parts).rstrip()
        rows.append(c(line, _ROW_COLORS[row]))
    return "\n".join(rows)


def box(lines: list[str]) -> str:
    """Рисует рамку вокруг строк меню."""
    inner_w = max((_visible_len(x) for x in lines), default=0) + 3
    top = c("┌" + "─" * inner_w + "┐", CYAN)
    bottom = c("└" + "─" * inner_w + "┘", CYAN)
    body = []
    for line in lines:
        pad = inner_w - _visible_len(line) - 1
        body.append(c("│", CYAN) + " " + line + " " * max(pad, 0) + c("│", CYAN))
    return "\n".join([top] + body + [bottom])


def visible_len(text: str) -> int:
    """Длина строки без ANSI-последовательностей."""
    out, i = 0, 0
    while i < len(text):
        if text[i] == "\033":
            j = text.find("m", i)
            if j == -1:
                break
            i = j + 1
        else:
            out += 1
            i += 1
    return out


_visible_len = visible_len  # обратная совместимость


def hr(ch: str = "═", color: str = DIM, width: int = 46) -> str:
    return c(ch * width, color)


def prompt(text: str) -> str:
    return c(" ▸ ", MAGENTA, BOLD) + text
