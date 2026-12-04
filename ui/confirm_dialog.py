# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Подтверждение операции, которая затрагивает других людей.

Обычное «вы уверены?» скрывает, что именно произойдёт. Здесь видно список
чатов целиком, а для необратимых действий кнопка разблокируется только после
явной отметки — случайным двойным Enter такое не проскочит.
"""
import customtkinter as ctk

from ui.plural import chats
from ui.theme import (
    PAD,
    PAD_SM,
    RADIUS,
    BTN_RADIUS,
    ACCENT,
    ACCENT_HOVER,
    BTN_SECONDARY,
    SCROLL_FRAME_BG,
    TEXT_MUTED,
    DANGER,
    DANGER_HOVER,
    font,
)

ITEMS_SHOWN = 200
WRAP_DEFAULT = 640
WRAP_MIN = 200


class ConfirmDialog(ctk.CTkToplevel):
    """Модальное окно: что именно произойдёт и с чем."""

    def __init__(self, parent, title, summary, items=(), note="", danger=False,
                 ack_text=None, confirm_text="Продолжить"):
        super().__init__(parent)
        self.result = False
        self._ack_text = ack_text

        self.title(title)
        self.minsize(460, 240)
        self.transient(parent)
        self.resizable(True, True)

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=PAD, pady=(PAD, PAD_SM))
        # Подписи переносятся по ширине окна, а не по фиксированным пикселям: иначе в узком окне хвост строки обрезается.
        self._wrapped = []
        summary_label = ctk.CTkLabel(body, text=summary, anchor="w", justify="left", font=font(14),
                                     wraplength=WRAP_DEFAULT)
        summary_label.pack(fill="x")
        self._wrapped.append(summary_label)
        if note:
            note_label = ctk.CTkLabel(body, text=note, anchor="w", justify="left", font=font(12),
                                      text_color=TEXT_MUTED, wraplength=WRAP_DEFAULT)
            note_label.pack(fill="x", pady=(PAD_SM, 0))
            self._wrapped.append(note_label)
        self.bind("<Configure>", self._rewrap, add="+")

        items = list(items)
        if items:
            ctk.CTkLabel(body, text="Затронет %s:" % chats(len(items)), anchor="w",
                         font=font(12, "bold"), text_color=TEXT_MUTED).pack(fill="x", pady=(PAD_SM, 2))
            self.scroll = ctk.CTkScrollableFrame(body, fg_color=SCROLL_FRAME_BG, corner_radius=RADIUS,
                                                 height=180)
            self.scroll.pack(fill="both", expand=True)
            for title_text in items[:ITEMS_SHOWN]:
                ctk.CTkLabel(self.scroll, text="• %s" % title_text, anchor="w",
                             font=font(12)).pack(fill="x", padx=PAD_SM, pady=1)
            if len(items) > ITEMS_SHOWN:
                ctk.CTkLabel(self.scroll, text="…и ещё %s" % (len(items) - ITEMS_SHOWN), anchor="w",
                             font=font(12), text_color=TEXT_MUTED).pack(fill="x", padx=PAD_SM, pady=1)
        else:
            self.scroll = None

        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=PAD, pady=(0, PAD))

        self.ack_var = ctk.BooleanVar(value=not ack_text)
        if ack_text:
            self.ack_check = ctk.CTkCheckBox(
                bottom, text=ack_text, variable=self.ack_var, command=self._sync,
                font=font(12),
            )
            self.ack_check.pack(fill="x", pady=(0, PAD_SM))
        else:
            self.ack_check = None

        buttons = ctk.CTkFrame(bottom, fg_color="transparent")
        buttons.pack(fill="x")
        self.confirm_btn = ctk.CTkButton(
            buttons, text=confirm_text, command=self._confirm, corner_radius=BTN_RADIUS,
            width=190, height=36,
            fg_color=DANGER if danger else ACCENT,
            hover_color=DANGER_HOVER if danger else ACCENT_HOVER,
        )
        self.confirm_btn.pack(side="right")
        ctk.CTkButton(
            buttons, text="Отмена", command=self._cancel, corner_radius=BTN_RADIUS,
            width=120, height=36, fg_color=BTN_SECONDARY,
        ).pack(side="right", padx=(0, PAD_SM))

        self._sync()
        self.bind("<Escape>", lambda _e: self._cancel())
        self.protocol("WM_DELETE_WINDOW", self._cancel)

    def _rewrap(self, event=None):
        if event is not None and event.widget is not self:
            return
        # winfo_width в пикселях экрана, wraplength у CTkLabel задаётся в логических: переводим.
        width = self._reverse_window_scaling(self.winfo_width()) - 2 * PAD - 2
        for label in self._wrapped:
            label.configure(wraplength=max(WRAP_MIN, width))

    def _sync(self):
        self.confirm_btn.configure(state="normal" if self.ack_var.get() else "disabled")

    def _confirm(self):
        if not self.ack_var.get():
            return
        self.result = True
        self.destroy()

    def _cancel(self):
        self.result = False
        self.destroy()

    def ask(self) -> bool:
        """Показать модально и вернуть решение пользователя."""
        try:
            self.grab_set()
        except Exception:
            pass
        try:
            self.lift()
            self.focus_force()
        except Exception:
            pass
        self.wait_window()
        return self.result


def confirm_action(parent, title, summary, items=(), note="", danger=False,
                   ack_text=None, confirm_text="Продолжить") -> bool:
    """Спросить подтверждение. True — пользователь согласился."""
    return ConfirmDialog(
        parent, title, summary, items=items, note=note, danger=danger,
        ack_text=ack_text, confirm_text=confirm_text,
    ).ask()
