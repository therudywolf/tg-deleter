
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Единые константы темы и шрифты для TG Deleter UI.
"""
import sys
import customtkinter as ctk

# Тема: тёмная, акцент в стиле Telegram Desktop
ctk.set_default_color_theme("dark-blue")

_DEFAULT_APPEARANCE = "dark"


def set_theme(mode: str = "dark"):
    """Set appearance mode: 'dark', 'light', or 'system'."""
    valid = {"dark", "light", "system"}
    mode = mode.lower() if mode.lower() in valid else _DEFAULT_APPEARANCE
    ctk.set_appearance_mode(mode)


def get_current_theme() -> str:
    return ctk.get_appearance_mode().lower()


set_theme(_DEFAULT_APPEARANCE)

FONT_FAMILY = "Segoe UI Variable" if sys.platform == "win32" else None

# Отступы и скругления
PAD = 16
PAD_SM = 8
RADIUS = 8
BTN_RADIUS = 8
SIDEBAR_WIDTH = 260

# Акцент Telegram-синий
ACCENT = "#2AABEE"
ACCENT_HOVER = "#229ED9"
DANGER = ("#C62828", "#8B0000")
DANGER_HOVER = ("#E53935", "#B71C1C")

# Сайдбар: фон и граница (TG Desktop dark)
SIDEBAR_BG = ("#E8E8E8", "#182533")
SIDEBAR_BORDER = ("#DEDEDE", "#2B5278")

# Фон карточек и списков
CARD_BG = ("gray85", "gray20")
SCROLL_FRAME_BG = ("gray90", "gray17")
ROW_BG = ("gray92", "gray22")
ROW_HOVER = ("gray78", "gray27")
# Ширина полосы прокрутки списка: шапка таблицы отступает на неё справа, иначе заголовки не попадают в колонки.
SCROLLBAR_GUTTER = 17
# Текст выключенной кнопки на акцентном фоне: серый по умолчанию на голубом почти не читается.
ACCENT_TEXT_DISABLED = ("#0B3550", "#0B3550")
PANEL_BG = ("gray92", "gray18")
BORDER = ("gray82", "gray27")
TEXT_MUTED = ("gray40", "gray65")
ACTIVE_BG = ("#2AABEE", "#2AABEE")

# Вторичные кнопки
BTN_SECONDARY = ("gray65", "gray30")
BTN_SECONDARY_DANGER = ("gray60", "gray35")


def font(size: int = 14, weight: str = "normal"):
    """Шрифт с учётом Win11 (Segoe UI)."""
    if FONT_FAMILY:
        return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)
    return ctk.CTkFont(size=size, weight=weight)
