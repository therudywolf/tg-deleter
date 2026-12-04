# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Снимки окна для README: настоящий интерфейс на выдуманных данных.

Запуск из корня репозитория:

    venv\\Scripts\\python tools\\make_screenshots.py

Что делает скрипт:
  * подменяет папку данных приложения на временную (как tests/conftest.py), так что
    настоящие конфиги и сессии не читаются и не пишутся;
  * не запускает воркер и не создаёт клиент Pyrogram: сеть недоступна by design;
  * кормит окно теми же сообщениями, какие ему отправлял бы воркер (ui/messages.py);
  * снимает только клиентскую область окна через Win32 PrintWindow (PW_RENDERFULLCONTENT),
    рабочий стол и чужие окна в кадр не попадают;
  * пишет PNG в docs/img/. Данные и даты зафиксированы, повторный запуск даёт тот же набор.

Только Windows: нужны ctypes/user32 и шрифт Segoe UI Variable, как у самого приложения.
"""
import ctypes
import os
import random
import shutil
import sys
import tempfile
import time
from ctypes import wintypes

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(REPO, "docs", "img")
THEME = "dark"
sys.path.insert(0, REPO)

WIDTH, HEIGHT = 1280, 800
MAX_BYTES = 340 * 1024
FIXED_CACHE_STAMP = "15.01.2026 12:00"
SESSION_MAIN = "demo_main"
SESSION_WORK = "demo_work"
EXPORT_DEMO_PATH = r"D:\TG_Deleter_export_demo_main_2026-01-15_12-00"  # в кадр не попадает, см. отчёт

# DPI: до создания любых окон, чтобы 1 логический пиксель был ровно 1 физическим.
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Изоляция: подмена корня данных ДО импорта ui.*, иначе модули запомнят настоящий.
# ---------------------------------------------------------------------------
WORKDIR = tempfile.mkdtemp(prefix="tg_deleter_demo_")

import core  # noqa: E402

core.get_project_root = lambda: WORKDIR
core._api_config_cache = None
core._app_config_cache = None


def _no_network(*_a, **_k):
    raise RuntimeError("make_screenshots: подключение к Telegram запрещено")


core.Client = _no_network

import customtkinter as ctk  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ctk.deactivate_automatic_dpi_awareness()  # масштаб монитора не должен менять размер кадра
ctk.set_widget_scaling(1.0)
ctk.set_window_scaling(1.0)

import ui.app as uiapp  # noqa: E402
import ui.members_frame as uiapp_members  # noqa: E402
from core import (  # noqa: E402
    MemberChat,
    Place,
    TargetUser,
    _fill_member_note,
)
from ui.confirm_dialog import ConfirmDialog  # noqa: E402
from ui.members_frame import MODE_REMOVE  # noqa: E402
from ui.messages import (  # noqa: E402
    ConnectionStatusMsg,
    ExportDialogsBatchMsg,
    ExportDialogsDoneMsg,
    ExportProgressMsg,
    MeMsg,
    MemberChatsDoneMsg,
    ScanDoneMsg,
    UserResolvedMsg,
)

# ---------------------------------------------------------------------------
# Выдуманные данные
# ---------------------------------------------------------------------------

PHRASES = [
    "Ребята, во сколько встречаемся у метро?",
    "Скинул маршрут, посмотрите, пожалуйста",
    "Я возьму термос и бутерброды",
    "Спасибо, получилось!",
    "Завтра буду после шести, подойдёт?",
    "Отправил документы на почту",
    "Кто-нибудь видел мои перчатки?",
    "Ок, договорились",
    "Книгу дочитал, обсудим в субботу",
    "Привет! Как дела?",
    "Свет в подъезде опять не горит",
    "Принесу ключ на 17, не забудьте",
    "Фото с выходных уже в альбоме",
    "Не успеваю, перенесём на четверг?",
    "Поставил цепь и подтянул тормоза",
    "Склад закрывается в 18:00",
    "Отличная идея, поддерживаю",
    "Забрал посылку, всё целое",
    "Напомните адрес, пожалуйста",
    "Доехал нормально, отпишусь завтра",
    "Рецепт скину вечером",
    "Сегодня без дождя, берём палатку",
    "Увидимся на следующей неделе",
    "Проверьте, пожалуйста, накладную",
]

# (id, название, тип как его показывает приложение, сколько своих сообщений)
CHATS = [
    (-1001000000001, "Рабочий чат · отдел логистики", "Супергруппа", 1432),
    (-1001000000002, "Семейный чат", "Группа", 774),
    (100000001, "Мария К.", "Личный", 528),
    (-1001000000003, "Книжный клуб", "Супергруппа", 356),
    (-1001000000004, "Походы и горы", "Супергруппа", 214),
    (100000002, "Олег Смирнов", "Личный", 192),
    (-1001000000005, "Фотоклуб «Выдержка»", "Супергруппа", 118),
    (-1001000000006, "Дом 7, подъезд 3", "Группа", 87),
    (-1001000000007, "Гараж №12", "Группа", 63),
    (-1001000000008, "Соседи по двору", "Группа", 45),
    (-1001000000009, "Заметки о велосипедах", "Канал", 41),
    (-1001000000010, "Рецепты на неделю", "Группа", 29),
]
OPENED_CHAT = -1001000000004  # «Походы и горы»
TICKED_ON_MAIN = {-1001000000009, -1001000000007}  # Заметки о велосипедах, Гараж №12
HIGHLIGHT_ON_MAIN = -1001000000006  # Дом 7, подъезд 3


def make_messages(chat_id, count):
    """Сообщения от новых к старым: (id, превью, 'ГГГГ-ММ-ДД ЧЧ:ММ'), детерминированно."""
    rng = random.Random(chat_id)
    stamp = 13 * 24 * 60 + 22 * 60 + 10  # 2026-01-14 22:10 в минутах от 1 января
    pool = PHRASES[:]
    rng.shuffle(pool)
    out = []
    mid = 5000 + count * 3
    for i in range(count):
        day, rest = divmod(stamp, 24 * 60)
        hour, minute = divmod(rest, 60)
        out.append((mid, pool[i % len(pool)], "2026-01-%02d %02d:%02d" % (max(day + 1, 1), hour, minute)))
        mid -= rng.randint(1, 3)
        stamp -= rng.randint(20, 400)
        if stamp < 0:
            stamp += 14 * 24 * 60
    return out


def make_places():
    return [Place(chat_id=cid, title=title, type_str=kind, messages=make_messages(cid, n))
            for cid, title, kind, n in CHATS]


def make_avatar(path, letter, color):
    """Заглушка-аватарка: данные, а не интерфейс."""
    size = 128
    img = Image.new("RGB", (size, size), color)  # квадрат, как и настоящие фото в этом приложении
    draw = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype("segoeui.ttf", 64)
        box = draw.textbbox((0, 0), letter, font=fnt)
        draw.text(((size - (box[2] - box[0])) / 2 - box[0], (size - (box[3] - box[1])) / 2 - box[1]),
                  letter, font=fnt, fill="white")
    except Exception:
        pass
    img.save(path)


def seed_config():
    """Конфиг во временной папке: два аккаунта с профилями, поддельный api_id."""
    core.save_api_config({"api_id": 12345, "api_hash": "0" * 32, "theme": THEME})
    core.load_api_config()
    core.load_config()
    core.add_account(SESSION_MAIN)
    core.add_account(SESSION_WORK)
    core.set_current_session(SESSION_MAIN)
    for session, name, user, letter, color in (
        (SESSION_MAIN, "Демо Основной", "demo_main", "Д", "#2AABEE"),
        (SESSION_WORK, "Демо Рабочий", "demo_work", "Р", "#7E57C2"),
    ):
        avatar = os.path.join(WORKDIR, "avatar_%s.png" % session)
        make_avatar(avatar, letter, color)
        core.save_account_profile(session, {"display_name": name, "username": user, "avatar_path": avatar})
    return os.path.join(WORKDIR, "avatar_%s.png" % SESSION_MAIN)


# ---------------------------------------------------------------------------
# Снимок окна: PrintWindow(PW_RENDERFULLCONTENT) + обрезка по клиентской области
# ---------------------------------------------------------------------------

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
user32.GetAncestor.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
user32.GetWindowDC.argtypes = [wintypes.HWND]
user32.GetWindowDC.restype = wintypes.HDC
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT,
                            ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


def grab_client(widget):
    """Пиксели клиентской области окна, которому принадлежит widget, как PIL.Image (RGB)."""
    hwnd = user32.GetAncestor(wintypes.HWND(widget.winfo_id()), 2)  # GA_ROOT
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width, height = rect.right - rect.left, rect.bottom - rect.top
    client = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(client))
    origin = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(origin))
    off_x, off_y = origin.x - rect.left, origin.y - rect.top

    hdc_win = user32.GetWindowDC(hwnd)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_win)
    bitmap = gdi32.CreateCompatibleBitmap(hdc_win, width, height)
    old = gdi32.SelectObject(hdc_mem, bitmap)
    try:
        if not user32.PrintWindow(hwnd, hdc_mem, 2):  # PW_RENDERFULLCONTENT
            raise RuntimeError("PrintWindow не удался")
        info = BITMAPINFOHEADER()
        info.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        info.biWidth, info.biHeight = width, -height  # сверху вниз
        info.biPlanes, info.biBitCount, info.biCompression = 1, 32, 0
        buf = ctypes.create_string_buffer(width * height * 4)
        gdi32.GetDIBits(hdc_mem, bitmap, 0, height, buf, ctypes.byref(info), 0)
    finally:
        gdi32.SelectObject(hdc_mem, old)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(hdc_mem)
        user32.ReleaseDC(hwnd, hdc_win)
    img = Image.frombuffer("RGBA", (width, height), buf, "raw", "BGRA", 0, 1).convert("RGB")
    return img.crop((off_x, off_y, off_x + client.right, off_y + client.bottom))


def settle(root, seconds=0.8):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        root.update_idletasks()
        root.update()
        time.sleep(0.03)


def save_png(img, name):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, name)
    img.save(path, optimize=True)
    if os.path.getsize(path) > MAX_BYTES:
        img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
    print("%-12s %dx%d  %d KB" % (name, img.width, img.height, os.path.getsize(path) // 1024))


# ---------------------------------------------------------------------------
# Сценарий
# ---------------------------------------------------------------------------

def pump(app, seconds=0.3):
    """Дать очереди сообщений обработаться так же, как в рабочем приложении."""
    settle(app.root, seconds)


def feed(app, msg):
    """Сообщение воркера → тот же обработчик, что вызывает _check_queue."""
    app._msg_handlers[type(msg).__name__](msg)


def main():
    avatar_main = seed_config()
    # Ни один путь с этого ПК в кадр попасть не должен: время кэша фиксируем.
    uiapp.get_cache_mtime_str = lambda session=None: FIXED_CACHE_STAMP
    uiapp.App._start_worker = lambda self: None  # воркер = сеть, он не нужен

    app = uiapp.App()
    root = app.root
    try:
        root.geometry("%dx%d+30+20" % (WIDTH, HEIGHT))
        root.minsize(WIDTH, HEIGHT)
        settle(root, 1.2)

        # Профиль и статус подключения: то, что прислал бы воркер после входа.
        feed(app, MeMsg(me_dict={
            "first_name": "Демо", "last_name": "Основной", "username": "demo_main",
            "phone_number": "+79000000001", "avatar_path": avatar_main,
        }, session=SESSION_MAIN))
        feed(app, ConnectionStatusMsg(True))

        # --- 1. Главное окно после скана ---------------------------------
        places = make_places()
        app.places_frame._selected_chat_ids.update(TICKED_ON_MAIN)
        feed(app, ScanDoneMsg(places=places, stopped=False, session=SESSION_MAIN))
        settle(root, 0.6)
        card = next(w for w in app.places_frame.scroll.winfo_children()
                    if hasattr(w, "place") and w.place.chat_id == HIGHLIGHT_ON_MAIN)
        app.places_frame._on_card_click(card)
        settle(root, 0.6)
        save_png(grab_client(root), "main.png")

        # --- 1b. Чат открыт, часть сообщений отмечена --------------------
        opened = next(p for p in app.places if p.chat_id == OPENED_CHAT)
        app._open_place(opened)
        settle(root, 0.6)
        for idx in (1, 2, 5):
            app.posts_frame.check_vars[idx][1].set(True)
        settle(root, 0.6)
        save_png(grab_client(root), "messages.png")

        # --- 2. Участники --------------------------------------------------
        app._show_members()
        app.members_frame.user_var.set("@maria_k_demo")
        feed(app, UserResolvedMsg(user=TargetUser(
            user_id=100000001, username="maria_k_demo", first_name="Мария", last_name="К.",
            phone="+7 900 000-00-01",
        )))
        feed(app, MemberChatsDoneMsg(chats=[
            _fill_member_note(MemberChat(-1001000000004, "Походы и горы", "Супергруппа", "owner", "member", True)),
            _fill_member_note(MemberChat(-1001000000003, "Книжный клуб", "Супергруппа", "administrator", "member", True)),
            _fill_member_note(MemberChat(-1001000000007, "Гараж №12", "Группа", "member", "member", True, invited_by_me=True)),
            _fill_member_note(MemberChat(-1001000000008, "Соседи по двору", "Группа", "owner", "member", True)),
            _fill_member_note(MemberChat(-1001000000010, "Рецепты на неделю", "Группа", "owner", "member", True)),
            _fill_member_note(MemberChat(-1001000000009, "Заметки о велосипедах", "Канал", "owner", "member", True)),
            _fill_member_note(MemberChat(-1001000000006, "Дом 7, подъезд 3", "Группа", "member", "member", False)),
            _fill_member_note(MemberChat(-1001000000005, "Фотоклуб «Выдержка»", "Супергруппа", "administrator", "member", False)),
            _fill_member_note(MemberChat(-1001000000001, "Рабочий чат · отдел логистики", "Супергруппа", "member", "administrator", False)),
            _fill_member_note(MemberChat(-1001000000002, "Семейный чат", "Группа", "member", "owner", False)),
        ], stopped=False, session=SESSION_MAIN))
        # Отмечены не все: человек снимает галочки с лишнего.
        for cid in (-1001000000009, -1001000000010):
            app.members_frame._selected[MODE_REMOVE].discard(cid)
        app.members_frame._apply_filter()
        settle(root, 0.8)
        save_png(grab_client(root), "members.png")

        # --- 3. Экспорт, идёт выполнение ----------------------------------
        app._show_export()
        dialogs = [Place(cid, title, kind, []) for cid, title, kind, _n in CHATS]
        feed(app, ExportDialogsBatchMsg(batch=dialogs))
        feed(app, ExportDialogsDoneMsg(dialogs=dialogs, stopped=False, session=SESSION_MAIN))
        export = app.export_frame
        for cid in (-1001000000004, -1001000000003, -1001000000007, -1001000000009):
            export.selected_ids.add(cid)
        export.media_type_vars["videos"].set(False)  # «Видео» не нужны в этом бекапе
        export._apply_filter()
        total_chats, total_messages = 4, 1930
        feed(app, ExportProgressMsg("overall_start", {"total_chats": total_chats, "parallel_chats": 2}))
        feed(app, ExportProgressMsg("chat_start", {"title": "Книжный клуб", "chat_id": -1001000000003}))
        feed(app, ExportProgressMsg("chat_progress", {
            "title": "Книжный клуб", "chat_id": -1001000000003,
            "messages": 211, "chat_total_messages": 356, "media": 38,
        }))
        feed(app, ExportProgressMsg("overall_progress", {
            "total_chats": total_chats, "done_chats": 1, "done_messages": 784,
            "total_messages": total_messages, "total_messages_known": True,
            "title": "Книжный клуб", "parallel_chats": 2,
        }))
        settle(root, 1.0)
        save_png(grab_client(root), "export.png")
        # Серия кадров не нужна: останавливаем «операцию» без сети и показываем окно подтверждения.
        export.finish_export_progress(stopped=True)

        # --- 4. Диалог подтверждения (настоящий ConfirmDialog, не модальный) ---
        app._show_members()
        settle(root, 0.4)
        # Настоящий путь «Удалить из выбранных»: окно подтверждения строит приложение, мы лишь подменяем
        # модальный ask() на снимок и «Отмену». Тексты берутся из кода, а не из скрипта.
        def confirm_and_shoot(parent, title, summary, items=(), note="", danger=False,
                              ack_text=None, confirm_text="Продолжить"):
            dialog = ConfirmDialog(parent, title, summary, items=items, note=note, danger=danger,
                                   ack_text=ack_text, confirm_text=confirm_text)
            dialog.geometry("+60+60")  # размер по содержимому, как у настоящего окна
            settle(root, 1.0)
            dialog.ack_var.set(True)  # как после отметки: кнопка активна
            dialog._sync()
            settle(root, 0.6)
            save_png(grab_client(dialog), "confirm.png")
            dialog.destroy()
            return False

        uiapp_members.confirm_action = confirm_and_shoot
        app.members_frame._remove_selected()
        settle(root, 0.2)
    finally:
        app._closing = True
        try:
            root.destroy()
        except Exception:
            pass
        shutil.rmtree(WORKDIR, ignore_errors=True)


if __name__ == "__main__":
    if sys.platform != "win32":
        sys.exit("Скрипт снимает окно через Win32 и работает только в Windows.")
    # Необязательно: --theme light --out <папка> (например, чтобы посмотреть светлую тему, не трогая docs/img).
    args = sys.argv[1:]
    while args:
        flag = args.pop(0)
        if flag == "--theme" and args:
            THEME = args.pop(0)
        elif flag == "--out" and args:
            OUT_DIR = os.path.abspath(args.pop(0))
        else:
            sys.exit("Использование: make_screenshots.py [--theme dark|light] [--out ПАПКА]")
    main()
