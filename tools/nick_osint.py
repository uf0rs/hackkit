"""OSINT по нику: проверяет, занят ли никнейм на популярных площадках."""

import urllib.request
import urllib.error

from tools.ui import GREEN, RED, YELLOW, c, prompt

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) HackKit/1.0"}

# (название, URL-шаблон). Большинство сайтов отдают 404 для свободных ников.
SITES = [
    ("GitHub", "https://github.com/{}"),
    ("Telegram", "https://t.me/{}"),
    ("YouTube", "https://www.youtube.com/@{}"),
    ("TikTok", "https://www.tiktok.com/@{}"),
    ("Instagram", "https://www.instagram.com/{}/"),
    ("Reddit", "https://www.reddit.com/user/{}"),
    ("Pinterest", "https://www.pinterest.com/{}/"),
    ("Medium", "https://medium.com/@{}"),
    ("Habr", "https://habr.com/ru/users/{}/"),
    ("Patreon", "https://www.patreon.com/{}"),
    ("Ko-fi", "https://ko-fi.com/{}"),
    ("About.me", "https://about.me/{}"),
    ("Keybase", "https://keybase.io/{}"),
    ("Dev.to", "https://dev.to/{}"),
    ("Twitter/X", "https://x.com/{}"),
]


def probe(nick: str) -> list[tuple[str, str]]:
    results = []
    for name, tpl in SITES:
        url = tpl.format(nick)
        try:
            req = urllib.request.Request(url, headers=UA, method="GET")
            with urllib.request.urlopen(req, timeout=8) as resp:
                code = resp.status
        except urllib.error.HTTPError as e:
            code = e.code
        except Exception:
            results.append((name, "нет ответа"))
            continue

        if code == 200:
            results.append((name, "ЗАНЯТО"))
        elif code in (404, 410):
            results.append((name, "свободно"))
        elif code in (403, 429):
            results.append((name, "заблокировано (антибот)"))
        else:
            results.append((name, f"HTTP {code}"))
    return results


def run() -> None:
    nick = input(prompt(c("Никнейм: ", YELLOW))).strip().lstrip("@")
    if not nick:
        print(c("Пустой ник.", RED))
        return
    print(c(f"Проверяю '{nick}' на {len(SITES)} площадках...\n", ))
    taken = 0
    for site, status in probe(nick):
        if status == "ЗАНЯТО":
            mark, color = "[+]", RED
            taken += 1
        elif status == "свободно":
            mark, color = "[ ]", GREEN
        else:
            mark, color = "[?]", YELLOW
        print(f"  {c(mark, color)} {c(f'{site:<12}', YELLOW)} {c(status, color)}")
    print(c(f"\nЗанято мест: {taken}/{len(SITES)}", YELLOW))
