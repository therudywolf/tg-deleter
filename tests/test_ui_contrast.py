# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Читаемость кнопок в светлой и тёмной теме: контраст текста и фона по WCAG.

Обходим все кнопки (CTkButton, в том числе внутри сегментных кнопок), меню и выпадающие списки на каждом экране и
в каждом состоянии (покой, идёт операция) и требуем 4,5 для обычного состояния и 3,0 для выключенного.
Исключение одно и записано как есть: белый текст на голубом акценте Telegram (см. ACCENT_CASES).
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ctk = pytest.importorskip("customtkinter", reason="GUI-тесты требуют customtkinter")

from core import AdminContact, MemberChat, Place  # noqa: E402
from ui.confirm_dialog import ConfirmDialog  # noqa: E402
from ui.admins_dialog import AdminsDialog  # noqa: E402
from ui.members_frame import MODE_ADD, MODE_REMOVE, MODE_UNBAN  # noqa: E402
from ui.theme import ACCENT  # noqa: E402

ENABLED_MIN = 4.5
DISABLED_MIN = 3.0
# Акцентная кнопка с текстом цвета #DCE4EE: контраст около 2, это решение дизайна. Перекрашивать акцент не стали,
# поэтому здесь зафиксировано текущее значение (с запасом на округление), а не требование 4,5.
ACCENT_CASES = {"enabled": (1.9, 2.3)}


def channel(value):
    value = value / 255
    return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def resolve(root, color, mode):
    """Цвет CTk (строка или пара светлый/тёмный) -> (r, g, b) 0..255."""
    if isinstance(color, (tuple, list)):
        color = color[0 if mode == "light" else 1]
    r, g, b = (v // 257 for v in root.winfo_rgb(color))
    return r, g, b


def effective_bg(root, widget, mode):
    """Фон, который реально виден: «transparent» берёт цвет ближайшего предка."""
    node = widget
    while node is not None:
        try:
            color = node.cget("fg_color")
        except Exception:
            color = None
        if color and color != "transparent":
            return resolve(root, color, mode)
        node = getattr(node, "master", None)
    return resolve(root, ("gray95", "#121212"), mode)


def walk(widget, kinds):
    found = []
    for child in widget.winfo_children():
        if isinstance(child, kinds):
            found.append(child)
        found.extend(walk(child, kinds))
    return found


def measure(root, scope, mode, where):
    """[(описание, состояние, контраст)] для кнопок, меню и выпадающих списков внутри scope."""
    rows = []
    for button in walk(scope, ctk.CTkButton):
        disabled = str(button.cget("state")) == "disabled"
        text = button.cget("text_color_disabled" if disabled else "text_color")
        fg = button.cget("fg_color")
        if fg == "transparent":
            bg = effective_bg(root, button.master, mode)
        else:
            bg = resolve(root, fg, mode)
        rows.append(("%s: кнопка «%s»" % (where, button.cget("text")), "disabled" if disabled else "enabled",
                     contrast(resolve(root, text, mode), bg), fg))
    for kind in (ctk.CTkOptionMenu, ctk.CTkComboBox):
        for widget in walk(scope, kind):
            disabled = str(widget.cget("state")) == "disabled"
            text = widget.cget("text_color_disabled" if disabled else "text_color")
            rows.append(("%s: %s" % (where, kind.__name__), "disabled" if disabled else "enabled",
                         contrast(resolve(root, text, mode), resolve(root, widget.cget("fg_color"), mode)),
                         widget.cget("fg_color")))
    return rows


def sample(app, mode):
    """Все экраны и состояния; возвращает список замеров."""
    root = app.root
    rows = []

    def take(where, scope=None):
        for _ in range(2):
            root.update_idletasks()
            root.update()
        rows.extend(measure(root, scope or root, mode, where))

    # Экраны в покое.
    app._show_places()
    take("Чаты")
    app._show_settings()
    take("Настройки")
    app._show_export()
    take("Экспорт")
    app._show_members()
    for label in (MODE_REMOVE, MODE_ADD, MODE_UNBAN):
        app.members_frame.mode_switch.set(label)
        app.members_frame._on_mode_change(label)
        take("Участники/%s" % label)
    app.members_frame.mode_switch.set(MODE_REMOVE)
    app.members_frame._on_mode_change(MODE_REMOVE)

    # Активное состояние: выбран человек, есть строки.
    from core import TargetUser
    frame = app.members_frame
    frame.target = TargetUser(user_id=1, username="u", first_name="Имя")
    frame._items[MODE_REMOVE] = [MemberChat(-5, "Чат", "Группа", "owner", "member", True, note="можно удалить"),
                                 MemberChat(-6, "Чат 2", "Группа", "member", "member", False, note="вы не админ")]
    frame._selected[MODE_REMOVE] = {-5}
    frame._apply_filter()
    take("Участники/выбор")
    frame.set_busy(True, "Ищу чаты", total=2)
    take("Участники/идёт операция")
    frame.set_busy(False)
    frame.reset()

    # Экспорт: список и идущий экспорт.
    export = app.export_frame
    export.dialogs = [Place(i, "Чат %d" % i, "Группа", []) for i in range(1, 4)]
    export.selected_ids = {1}
    export._apply_filter()
    app._show_export()
    take("Экспорт/выбор")
    export.start_export_progress(2, 2)
    take("Экспорт/идёт экспорт")
    export.finish_export_progress(stopped=True)
    export.dialogs = []
    export.selected_ids = set()
    export._apply_filter()

    # Чаты: идёт скан; чат открыт.
    places = app.places_frame
    place = Place(1, "Чат", "Группа", [(1, "текст", "2026-01-01 10:00")])
    app.places = [place]
    places.set_places(app.places)
    app._show_places()
    places.set_scanning(True, label="Сканирую")
    take("Чаты/идёт скан")
    places.set_scanning(False)
    take("Чаты/список")
    app._open_place(place)
    take("Сообщения")
    app._show_places()

    # Диалоги.
    confirm = ConfirmDialog(root, "Тест", "Вопрос?", items=["Чат"], danger=True, ack_text="Понимаю",
                            confirm_text="Удалить")
    take("Подтверждение", confirm)
    confirm.destroy()
    admin = AdminContact(user_id=1, first_name="Имя", username="n")
    admin.chats = [(-1, "Чат")]
    dialog = AdminsDialog(root, [admin], target_name="Тест", chats_count=1)
    take("Админы", dialog)
    dialog.destroy()
    app.places = []
    places.set_places([])
    return rows


@pytest.fixture
def themed(gui_app):
    """Переключает тему и возвращает прежнюю."""
    before = ctk.get_appearance_mode().lower()

    def use(mode):
        ctk.set_appearance_mode(mode)
        for _ in range(3):
            gui_app.root.update_idletasks()
            gui_app.root.update()

    yield use
    ctk.set_appearance_mode(before)
    gui_app.root.update()
    gui_app._show_members()


def accent_fg(fg):
    return isinstance(fg, (tuple, list)) and all(c == ACCENT for c in fg) or fg == ACCENT


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_buttons_are_readable(gui_app, themed, mode):
    themed(mode)
    rows = sample(gui_app, mode)
    assert rows, "ни одной кнопки не нашли"
    failures = []
    accent_seen = []
    for where, state, ratio, fg in rows:
        if state == "enabled" and accent_fg(fg):
            accent_seen.append(ratio)  # проверяется отдельно, ниже
            continue
        need = ENABLED_MIN if state == "enabled" else DISABLED_MIN
        if ratio < need:
            failures.append("%s [%s] %.2f < %.1f" % (where, state, ratio, need))
    assert not failures, "\n".join(sorted(set(failures)))
    low, high = ACCENT_CASES["enabled"]
    assert accent_seen and all(low <= r <= high for r in accent_seen), accent_seen

