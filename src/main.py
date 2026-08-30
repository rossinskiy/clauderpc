import time
import random
import threading
import sys
import os

import psutil
from pypresence import Presence, DiscordNotFound
import pystray
from PIL import Image, ImageDraw

# --- Config ---------------------------------------------------------------

CLIENT_ID = os.environ.get("CLAUDERPC_CLIENT_ID", "1542188687335489699")

# Windows process name for Claude Desktop
PROCESS_NAME = "claude.exe"

PHRASES = [
    "Вайбкодит в Claude",
    "Спорит с ИИ и проигрывает",
    "Пишет баги вместе с Claude",
    "Просит Claude всё переписать",
    "Читает 500 строк, понимает 5",
    "Доверяет свою карьеру нейросети",
    "В третий раз просит 'исправь как надо'",
    "Копипастит с уверенным видом",
    "Ревьюит код, который сам не писал",
    "Говорит 'это временное решение'",
    "Уже час чинит то, что сам сломал",
    "Просит Claude объяснить его же код",
    "Гуглит то, что Claude только что объяснил",
    "Пишет промпт длиннее самого кода",
    "Верит, что это последний баг",
    "Открыл 20 вкладок с одной ошибкой",
    "Спрашивает Claude 'а точно так можно?'",
    "Переименовывает переменные в 4 утра",
    "Считает себя тимлидом нейросети",
    "Дебажит код, который вчера работал",
    "Просит 'сделай красиво' без деталей",
    "Строит промпт-инженерную карьеру",
    "Не читает документацию принципиально",
    "Заставляет Claude писать тесты, которые не читает",
    "Уверен, что это баг фреймворка",
    "Медитирует над стектрейсом",
    "Просит объяснить 'по-простому' в третий раз",
    "Меняет архитектуру в последний момент",
    "Пишет TODO и забывает про них",
    "Делает git commit -m 'fix'",
    "Просит Claude придумать имя переменной",
    "Спорит с линтером и проигрывает",
    "Открыл issue сам себе",
    "Тестирует в продакшене, как настоящий воин",
    "Пишет код без единого комментария",
    "Просит рефакторинг и жалеет об этом",
    "Уже 3 часа чинит опечатку",
    "Считает баг фичей",
    "Просит написать API, которого не существует",
    "Доказывает Claude, что он не прав",
    "Копирует код со Stack Overflow из 2013",
    "Строит микросервисы для одного скрипта",
    "Пишет 'это временно' в третий раз за неделю",
    "Просит объяснить регулярку и жалеет",
    "Задизайнил базу данных за пять минут",
    "Не помнит, зачем нужен этот файл",
    "Спрашивает 'а без ИИ так можно было?'",
    "Пишет код быстрее, чем думает",
    "Забыл, что уже это спрашивал",
    "Считает себя senior после недели с Claude",
    "Просит переписать на другом языке 'на всякий случай'",
    "Дебажит без единой распечатки в консоль",
    "Пишет промпт заново в пятый раз",
    "Уверен, что баг был всегда",
    "Просит 'просто исправь, не объясняй'",
    "Читает changelog и грустит",
    "Открыл терминал и забыл зачем",
    "Пишет unit-тест на unit-тест",
    "Уже забыл, что делает эта функция",
    "Считает, что рефакторинг — это переименование",
    "Просит Claude придумать план и не следует ему",
    "Дебажит на удачу",
    "Пишет код с надеждой, что заработает",
    "Открыл 15 файлов ради одной строки",
    "Уверен, что это последний рефакторинг",
    "Просит объяснить ошибку своими словами",
    "Пишет комментарий длиннее кода",
    "Считает себя архитектором после одного проекта",
    "Дебажит чужой код в 2 ночи",
    "Просит написать документацию и не читает её",
    "Уверен, что кэш ни при чём",
    "Пишет функцию на 200 строк 'на скорую руку'",
    "Ищет баг там, где его нет",
    "Просит объяснить, зачем нужен этот паттерн",
    "Считает, что 'работает' значит 'готово'",
    "Дебажит через console.log('тут')",
    "Пишет код и сразу жалеет",
    "Уверен, что это не его баг",
    "Просит Claude угадать, что он имел в виду",
    "Открыл PR без описания",
    "Считает мердж конфликты личным оскорблением",
    "Пишет код под кофе номер пять",
    "Уверен, что тесты — это для слабаков",
    "Просит объяснить асинхронность в десятый раз",
]

PHRASE_ROTATE_SECONDS = 60
POLL_SECONDS = 15

# --- State -----------------------------------------------------------------

_stop_event = threading.Event()
_rpc = None
_connected = False
_start_time = None


def is_claude_running() -> bool:
    for proc in psutil.process_iter(["name"]):
        try:
            name = proc.info["name"] or ""
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        if name.lower() == PROCESS_NAME:
            return True
    return False


def connect_rpc():
    global _rpc, _connected
    if _connected:
        return
    try:
        _rpc = Presence(CLIENT_ID)
        _rpc.connect()
        _connected = True
    except Exception:
        _connected = False


def disconnect_rpc():
    global _rpc, _connected
    if _rpc and _connected:
        try:
            _rpc.clear()
            _rpc.close()
        except Exception:
            pass
    _connected = False


def worker():
    global _start_time, _connected
    was_running = False
    last_phrase_switch = 0
    current_phrase = random.choice(PHRASES)

    while not _stop_event.is_set():
        running = is_claude_running()

        if running and not was_running:
            _start_time = int(time.time())
            connect_rpc()

        if not running and was_running:
            disconnect_rpc()
            _start_time = None

        if running:
            now = time.time()
            if now - last_phrase_switch >= PHRASE_ROTATE_SECONDS:
                current_phrase = random.choice(PHRASES)
                last_phrase_switch = now

            if not _connected:
                connect_rpc()

            if _connected:
                try:
                    _rpc.update(
                        state=current_phrase,
                        details="Claude Desktop открыт",
                        start=_start_time,
                        large_image="claude_logo",
                        large_text="Claude",
                    )
                except Exception:
                    _connected = False
        was_running = running
        _stop_event.wait(POLL_SECONDS)

    disconnect_rpc()


def make_icon_image():
    img = Image.new("RGB", (64, 64), (88, 101, 242))
    d = ImageDraw.Draw(img)
    d.ellipse((8, 8, 56, 56), fill=(255, 255, 255))
    d.ellipse((20, 20, 44, 44), fill=(88, 101, 242))
    return img


def on_quit(icon, item):
    _stop_event.set()
    icon.stop()


def main():
    t = threading.Thread(target=worker, daemon=True)
    t.start()

    icon = pystray.Icon(
        "ClaudeRPC",
        make_icon_image(),
        "Claude Discord RPC",
        menu=pystray.Menu(pystray.MenuItem("Выход", on_quit)),
    )
    icon.run()


if __name__ == "__main__":
    main()
