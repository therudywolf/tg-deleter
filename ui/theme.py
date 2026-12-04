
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
DANGER = ("#B71C1C", "#8B0000")
DANGER_HOVER = ("#8E1515", "#B71C1C")
# Текст выключенной красной кнопки: прежний серый по умолчанию (в светлой теме светлее фона не бывает, берём белёсый).
BTN_TEXT_DISABLED_ON_DANGER = ("#F3C9C9", "gray60")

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
PANEL_BG = ("gray92", "gray18")
BORDER = ("gray82", "gray27")
TEXT_MUTED = ("gray40", "gray65")
ACTIVE_BG = ("#2AABEE", "#2AABEE")

# Кнопки. Каждая константа - пара (светлая, тёмная). Тёмные члены равны тому, что рисовала тема customtkinter
# до этого (по умолчанию и вручную заданные серые), поэтому тёмная тема выглядит как раньше. Светлые подобраны
# так, чтобы текст читался: контраст по WCAG проверяет tests/test_ui_contrast.py.
_BTN_DEFAULT = ctk.ThemeManager.theme["CTkButton"]
_DARK_TEXT = _BTN_DEFAULT["text_color"][1]
_DARK_HOVER = _BTN_DEFAULT["hover_color"][1]
_DARK_FG = _BTN_DEFAULT["fg_color"][1]

# Текст на нейтральных кнопках: в светлой теме тёмный, в тёмной прежний светлый.
BTN_TEXT = ("gray10", _DARK_TEXT)
# Текст на акцентной и красной кнопках: светлый в обеих темах (акцент не перекрашиваем).
BTN_TEXT_ON_COLOR = (_DARK_TEXT, _DARK_TEXT)
# Текст выключенной нейтральной кнопки. В тёмной теме gray60 давал 2,5-3,0 на gray30/gray35, взяли чуть светлее.
BTN_TEXT_DISABLED = ("gray35", "gray70")
# Текст чуть светлее обычного для самых тёмных серых фонов (gray40): иначе 4,48 при пороге 4,5.
BTN_TEXT_ON_TERTIARY = ("gray10", "#E6ECF3")

# Вторичные кнопки
BTN_SECONDARY = ("gray78", "gray30")
BTN_SECONDARY_HOVER = ("gray70", _DARK_HOVER)
BTN_SECONDARY_DANGER = ("gray72", "gray35")
# Тихие кнопки: Стоп, нижние кнопки сайдбара.
BTN_QUIET = ("gray72", "gray35")
BTN_QUIET_HOVER = ("gray64", "gray40")
# Третичные: Удалить, Сбросить настройки, крестик у аккаунта.
BTN_TERTIARY = ("gray68", "gray40")
BTN_TERTIARY_HOVER = ("gray60", "gray45")
# Навигация и разделы, когда не выбраны.
BTN_NAV = ("gray82", "gray30")
BTN_NAV_HOVER = ("gray74", "gray35")
BTN_SECTION = ("gray80", "gray25")
BTN_SECTION_HOVER = ("gray72", _DARK_HOVER)

# Выключенная акцентная кнопка: приглушённый фон и читаемый текст.
ACCENT_MUTED = ("#BFE0F2", "#24506B")
ACCENT_MUTED_TEXT = ("#3D5A6C", "#9CC4DE")


def secondary_style(**extra):
    """Параметры вторичной кнопки: фон, наведение, текст и текст выключенной."""
    return dict(fg_color=BTN_SECONDARY, hover_color=BTN_SECONDARY_HOVER, text_color=BTN_TEXT,
                text_color_disabled=BTN_TEXT_DISABLED, **extra)


def quiet_style(**extra):
    return dict(fg_color=BTN_QUIET, hover_color=BTN_QUIET_HOVER, text_color=BTN_TEXT,
                text_color_disabled=BTN_TEXT_DISABLED, **extra)


def tertiary_style(**extra):
    return dict(fg_color=BTN_TERTIARY, hover_color=BTN_TERTIARY_HOVER, text_color=BTN_TEXT_ON_TERTIARY,
                text_color_disabled=BTN_TEXT_DISABLED, **extra)


def danger_style(**extra):
    return dict(fg_color=DANGER, hover_color=DANGER_HOVER, text_color=BTN_TEXT_ON_COLOR,
                text_color_disabled=BTN_TEXT_DISABLED_ON_DANGER, **extra)


def pause_style(**extra):
    """Пауза: синяя кнопка темы по умолчанию, но с тёмно-синим фоном и в светлой теме."""
    return dict(fg_color=(_DARK_FG, _DARK_FG), hover_color=(_DARK_HOVER, _DARK_HOVER), text_color=BTN_TEXT_ON_COLOR,
                text_color_disabled=("#B5C9DE", "#B5C9DE"), **extra)


_SEGMENT = ctk.ThemeManager.theme["CTkSegmentedButton"]
# Переключатель режимов: выбранная часть тёмно-синяя и в светлой теме (светлый #3B8ED0 с белым текстом даёт 2,1).
SEGMENT_SELECTED = (_SEGMENT["selected_color"][1], _SEGMENT["selected_color"][1])
SEGMENT_SELECTED_HOVER = (_SEGMENT["selected_hover_color"][1], _SEGMENT["selected_hover_color"][1])
# У переключателя один цвет текста на все части, поэтому в светлой теме части тёмные, как в тёмной.
SEGMENT_UNSELECTED = (_SEGMENT["unselected_color"][1], _SEGMENT["unselected_color"][1])
SEGMENT_UNSELECTED_HOVER = (_SEGMENT["unselected_hover_color"][1], _SEGMENT["unselected_hover_color"][1])
SEGMENT_BG = (_SEGMENT["fg_color"][1], _SEGMENT["fg_color"][1])


def segment_style():
    """Переключатель режимов: в светлой теме те же тёмные цвета, что в тёмной."""
    return {
        "selected_color": SEGMENT_SELECTED, "selected_hover_color": SEGMENT_SELECTED_HOVER,
        "unselected_color": SEGMENT_UNSELECTED, "unselected_hover_color": SEGMENT_UNSELECTED_HOVER,
        "fg_color": SEGMENT_BG, "text_color": BTN_TEXT_ON_COLOR,
    }


def accent_style(**extra):
    return dict(fg_color=ACCENT, hover_color=ACCENT_HOVER, text_color=BTN_TEXT_ON_COLOR,
                text_color_disabled=ACCENT_MUTED_TEXT, **extra)


def font(size: int = 14, weight: str = "normal"):
    """Шрифт с учётом Win11 (Segoe UI)."""
    if FONT_FAMILY:
        return ctk.CTkFont(family=FONT_FAMILY, size=size, weight=weight)
    return ctk.CTkFont(size=size, weight=weight)
