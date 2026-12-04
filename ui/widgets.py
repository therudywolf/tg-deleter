# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Общие виджеты.

CTkEntry не показывает placeholder_text, если к полю привязана textvariable (см. _activate_placeholder
в customtkinter), а все поля поиска и ввода здесь работают через переменные. PlaceholderEntry рисует
подсказку поверх пустого поля отдельной подписью и ничего не вставляет в текст, поэтому переменная и её
трассировки работают как раньше.
"""
import tkinter

import customtkinter as ctk

from ui.theme import ACCENT, ACCENT_MUTED, ACCENT_MUTED_TEXT


class PlaceholderEntry(ctk.CTkEntry):
    """CTkEntry, у которого placeholder_text виден и вместе с textvariable."""

    def __init__(self, master, *args, placeholder_text=None, textvariable=None, **kw):
        super().__init__(master, *args, textvariable=textvariable, **kw)
        self._hint_text = placeholder_text or ""
        self._hint_var = textvariable
        self._hint_trace = None
        self._hint_focused = False
        self._hint_label = tkinter.Label(
            self._entry, text=self._hint_text, anchor="w", borderwidth=0, padx=0, pady=0, cursor="xterm",
        )
        self._hint_label.bind("<Button-1>", lambda _e: self._entry.focus_set())
        self.bind("<FocusIn>", self._on_hint_focus_in)
        self.bind("<FocusOut>", self._on_hint_focus_out)
        if textvariable is not None:
            self._hint_trace = textvariable.trace_add("write", self._sync_hint)
        self._restyle_hint()
        self._sync_hint()

    def _on_hint_focus_in(self, _event=None):
        self._hint_focused = True
        self._sync_hint()

    def _on_hint_focus_out(self, _event=None):
        self._hint_focused = False
        self._sync_hint()

    def _sync_hint(self, *_args):
        try:
            # Трассировка переменной срабатывает раньше, чем Tk обновит само поле, поэтому читаем переменную.
            text = self._hint_var.get() if self._hint_var is not None else self._entry.get()
            show = bool(self._hint_text) and not self._hint_focused and not text
            if show:
                self._hint_label.place(x=1, rely=0.5, anchor="w")
            else:
                self._hint_label.place_forget()
        except tkinter.TclError:
            pass  # поле уже уничтожено, а переменная ещё живёт

    def _restyle_hint(self):
        try:
            self._hint_label.configure(
                bg=self._entry.cget("bg"),
                fg=self._apply_appearance_mode(self._placeholder_text_color),
                font=self._entry.cget("font"),
            )
        except tkinter.TclError:
            pass

    def _draw(self, *args, **kwargs):
        super()._draw(*args, **kwargs)
        if hasattr(self, "_hint_label"):
            self._restyle_hint()

    def destroy(self):
        if self._hint_trace is not None and self._hint_var is not None:
            try:
                self._hint_var.trace_remove("write", self._hint_trace)
            except tkinter.TclError:
                pass
            self._hint_trace = None
        super().destroy()


def set_accent_enabled(button, enabled: bool, **configure):
    """Включает или выключает акцентную кнопку и меняет её вид.

    У CTkButton нет цвета фона для выключенного состояния, только цвет текста, поэтому голубая кнопка
    без подмены выглядела бы живой. Выключенная получает приглушённый фон и читаемый текст.
    Дополнительные параметры (например, text) уходят в configure как есть.
    """
    button.configure(
        state="normal" if enabled else "disabled",
        fg_color=ACCENT if enabled else ACCENT_MUTED,
        text_color_disabled=ACCENT_MUTED_TEXT,
        **configure,
    )
