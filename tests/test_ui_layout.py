# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Раскладка: ничего не обрезается ни при 1280x800, ни в минимальном окне.

Тесты живут в общем окне из gui_app; размер окна каждый тест задаёт сам и возвращает назад.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ctk = pytest.importorskip("customtkinter", reason="GUI-тесты требуют customtkinter")

from core import MemberChat, Place  # noqa: E402
from ui.app import MIN_HEIGHT, MIN_WIDTH  # noqa: E402
from ui.chat_card import ChatCard  # noqa: E402
from ui.confirm_dialog import ConfirmDialog  # noqa: E402
from ui.members_frame import MemberRow  # noqa: E402
from ui.widgets import PlaceholderEntry  # noqa: E402

SIZES = [(1280, 800), (MIN_WIDTH, MIN_HEIGHT)]
SCREENS = ["places", "export", "members", "settings"]


@pytest.fixture
def window(gui_app):
    """Окно нужного размера; после теста возвращается прежнее."""
    root = gui_app.root
    before = root.geometry()

    def resize(width, height):
        root.geometry("%dx%d" % (width, height))
        for _ in range(4):
            root.update_idletasks()
            root.update()

    yield resize
    root.geometry(before)
    root.update()
    gui_app._show_members()
    root.update()


def show(app, screen):
    {"places": app._show_places, "export": app._show_export,
     "members": app._show_members, "settings": app._show_settings}[screen]()
    app.root.update()


def widgets_of(widget, kind):
    found = []
    for child in widget.winfo_children():
        if isinstance(child, kind):
            found.append(child)
        found.extend(widgets_of(child, kind))
    return found


def clipped_buttons(container):
    """Кнопки, которые видны не целиком: упёрлись в край родителя или получили меньше места, чем просили."""
    bad = []
    for button in widgets_of(container, ctk.CTkButton):
        if not button.winfo_ismapped():
            continue
        parent = button.master
        x, width = button.winfo_x(), button.winfo_width()
        if x < 0 or x + width > parent.winfo_width() + 1 or width < button.winfo_reqwidth() - 1:
            bad.append((button.cget("text"), x, width, parent.winfo_width()))
    return bad


class TestNothingClipped:
    @pytest.mark.parametrize("size", SIZES, ids=["1280x800", "minimum"])
    @pytest.mark.parametrize("screen", SCREENS)
    def test_no_button_is_cut_off(self, gui_app, window, screen, size):
        window(*size)
        show(gui_app, screen)
        assert clipped_buttons(gui_app.root) == []

    @pytest.mark.parametrize("size", SIZES, ids=["1280x800", "minimum"])
    def test_sidebar_bottom_buttons_are_visible(self, gui_app, window, size):
        window(*size)
        sidebar = gui_app.sidebar
        bottom = sidebar.bottom
        assert bottom.winfo_ismapped()
        assert bottom.winfo_y() + bottom.winfo_height() <= sidebar.winfo_height() + 1
        texts = {b.cget("text") for b in widgets_of(bottom, ctk.CTkButton)}
        assert {"Сбросить кэш", "Выйти из аккаунта", "Удалить аккаунт", "Выход"} <= texts

    def test_sidebar_bottom_buttons_survive_the_default_600px_height(self, gui_app):
        """Окно ниже минимального: Tk ему не даст, но боковая панель сама должна держать кнопки."""
        sidebar = gui_app.sidebar
        sidebar.pack_forget()
        host = ctk.CTkFrame(gui_app.root, width=300, height=600)
        host.pack_propagate(False)
        host.place(x=0, y=0)
        try:
            small = type(sidebar)(host, on_quit=lambda: None, on_logout=lambda: None, on_clear_cache=lambda: None)
            small.place(x=0, y=0, relheight=1.0)
            for _ in range(4):
                gui_app.root.update_idletasks()
                gui_app.root.update()
            assert small.bottom.winfo_ismapped()
            assert small.bottom.winfo_y() + small.bottom.winfo_height() <= small.winfo_height() + 1
        finally:
            host.destroy()
            sidebar.pack(side="left", fill="y")
            gui_app.root.update()

    def test_minimum_is_enforced_by_the_window(self, gui_app):
        root = gui_app.root
        assert root.wm_minsize() == (root._apply_window_scaling(MIN_WIDTH), root._apply_window_scaling(MIN_HEIGHT))


class TestExportProgress:
    def test_progress_has_its_own_space_below_the_list(self, gui_app, window):
        window(MIN_WIDTH, MIN_HEIGHT)
        show(gui_app, "export")
        frame = gui_app.export_frame
        frame.dialogs = [Place(i, "Чат %d" % i, "Группа", []) for i in range(1, 40)]
        frame._apply_filter()
        frame.start_export_progress(3, 2)
        for _ in range(3):
            gui_app.root.update_idletasks()
            gui_app.root.update()
        list_bottom = frame.list_area.winfo_y() + frame.list_area.winfo_height()
        assert frame.export_progress.winfo_ismapped()
        assert frame.export_progress.winfo_y() >= list_bottom
        assert frame.progress_detail_label.winfo_y() >= frame.export_progress.winfo_y()
        frame.finish_export_progress(stopped=True)

    def test_disabled_accent_button_has_dark_text(self, gui_app):
        from ui.theme import ACCENT_TEXT_DISABLED

        assert gui_app.export_frame.load_btn.cget("text_color_disabled") == ACCENT_TEXT_DISABLED


class TestTableHeaders:
    """Заголовки колонок стоят над своими значениями, а не сдвинуты на ширину полосы прокрутки."""

    def _edge(self, widget):
        return widget.winfo_rootx() + widget.winfo_width()

    def _header_label(self, frame, text):
        for child in widgets_of(frame, ctk.CTkLabel):
            if child.cget("text") == text and child.master.cget("height") == 28:
                return child
        raise AssertionError(text)

    def test_members_headers_match_rows(self, gui_app, window):
        window(1280, 800)
        show(gui_app, "members")
        frame = gui_app.members_frame
        frame._items[frame.mode] = [
            MemberChat(-100 - i, "Чат %d" % i, "Супергруппа", "owner", "member", True, note="можно удалить")
            for i in range(3)
        ]
        frame._apply_filter()
        gui_app.root.update()
        row = widgets_of(frame.scroll, MemberRow)[0]
        status_value = [c for c in widgets_of(row, ctk.CTkLabel) if c.cget("text") == "можно удалить"][0]
        type_value = [c for c in widgets_of(row, ctk.CTkLabel) if c.cget("text") == "Супергруппа"][0]
        assert abs(self._edge(self._header_label(frame, "Статус")) - self._edge(status_value)) <= 2
        assert abs(self._edge(self._header_label(frame, "Тип")) - self._edge(type_value)) <= 2

    def test_export_headers_match_rows(self, gui_app, window):
        window(1280, 800)
        show(gui_app, "export")
        frame = gui_app.export_frame
        frame.dialogs = [Place(1, "Чат", "Группа", [])]
        frame._apply_filter()
        gui_app.root.update()
        card = widgets_of(frame.scroll, ChatCard)[0]
        type_value = [c for c in widgets_of(card, ctk.CTkLabel) if c.cget("text") == "Группа"][0]
        assert abs(self._edge(self._header_label(frame, "Тип")) - self._edge(type_value)) <= 2


class TestConfirmDialogWrap:
    def test_text_wraps_to_the_dialog_width(self, gui_app):
        dialog = ConfirmDialog(
            gui_app.root, "Тест", "Очень длинная сводка " * 12, items=["Чат"],
            note="Длинное пояснение, которое не должно обрезаться справа в узком окне. " * 3,
        )
        try:
            dialog.geometry("480x420")
            for _ in range(4):
                dialog.update_idletasks()
                dialog.update()
            width = dialog.winfo_width()
            for label in dialog._wrapped:
                assert int(label.cget("wraplength")) <= width
        finally:
            dialog.destroy()


class TestPlaceholder:
    def test_hint_shows_with_a_textvariable_and_goes_away_on_input(self, gui_app):
        root = gui_app.root
        var = ctk.StringVar()
        entry = PlaceholderEntry(root, placeholder_text="Название чата...", textvariable=var, width=200)
        entry.place(x=5, y=5)
        try:
            root.update()
            assert entry._hint_label.winfo_ismapped()
            var.set("абв")
            root.update()
            assert not entry._hint_label.winfo_ismapped()
            assert entry.get() == "абв"
            var.set("")
            root.update()
            assert entry._hint_label.winfo_ismapped()
            assert var.get() == ""  # подсказка не попала в значение
        finally:
            entry.destroy()

    def test_every_search_field_uses_it(self, gui_app):
        for frame in (gui_app.places_frame, gui_app.export_frame, gui_app.members_frame, gui_app.posts_frame):
            assert widgets_of(frame, PlaceholderEntry), frame


class TestWording:
    """Тексты без «чат(ов)», имя человека отдельной строкой, одно слово для экспорта."""

    def test_remove_confirmation_asks_first_and_names_the_person_on_its_own_line(self, gui_app):
        from core import TargetUser
        from ui.members_frame import MODE_REMOVE

        frame = gui_app.members_frame
        frame.reset()
        frame.target = TargetUser(user_id=1, username="maria_k_demo", first_name="Мария", last_name="К.")
        frame._items[MODE_REMOVE] = [
            MemberChat(-100 - i, "Чат %d" % i, "Группа", "owner", "member", True, note="можно удалить")
            for i in range(4)
        ]
        frame._selected[MODE_REMOVE] = {c.chat_id for c in frame._items[MODE_REMOVE]}
        gui_app.confirm.calls.clear()
        gui_app.confirm.answer = False
        try:
            frame._remove_selected()
        finally:
            gui_app.confirm.answer = True
            frame.reset()
        summary = gui_app.confirm.calls[-1]["summary"]
        assert summary.splitlines()[0] == "Удалить и забанить в 4 чатах?"
        assert "Мария К." in summary.splitlines()[1]
        assert "(ов)" not in summary

    def test_export_screen_says_export(self, gui_app):
        frame = gui_app.export_frame
        texts = {w.cget("text") for w in widgets_of(frame, ctk.CTkLabel)} | {
            w.cget("text") for w in widgets_of(frame, ctk.CTkCheckBox)} | {
            w.cget("text") for w in widgets_of(frame, ctk.CTkButton)}
        assert "Экспорт медиа:" in texts
        assert "Экспортировать выбранные" in texts
        assert "Аудио и голосовые" in texts
        assert not any("екап" in t for t in texts)
