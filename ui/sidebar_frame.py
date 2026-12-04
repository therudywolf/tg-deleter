
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Левая панель: аккаунты (список с аватаркой и именем), профиль, навигация, кнопки выхода и кэша.
"""
import os
import time
import customtkinter as ctk
from tkinter import messagebox, simpledialog
from PIL import Image

from core import get_current_session, get_accounts_list, add_account, remove_account, get_account_profile, get_project_root, set_current_session, get_api_id, get_api_hash
from ui.login_dialog import LoginDialog
from ui.theme import PAD, PAD_SM, BTN_RADIUS, RADIUS, SIDEBAR_WIDTH, ACCENT, ACCENT_HOVER, SIDEBAR_BG, SIDEBAR_BORDER, ACTIVE_BG, font
from ui.theme import accent_style, quiet_style, tertiary_style, BTN_NAV, BTN_NAV_HOVER, BTN_TEXT, BTN_TEXT_ON_COLOR

_PROJECT_ROOT = get_project_root()
AVATAR_SIZE_SMALL = 36
ACCOUNTS_MIN_HEIGHT = 112  # список аккаунтов ужимается до двух строк, но не меньше
LABEL_HEIGHT = 20  # подписи сайдбара ниже 28 по умолчанию: иначе профиль не помещается в 800 px
NAV_BUTTON_HEIGHT = 32
ACCOUNT_ROW_STEP = AVATAR_SIZE_SMALL + 8 + 4  # строка аккаунта (44) и отступы по 2 сверху и снизу
ACCOUNTS_LIST_SLACK = 4  # запас на рамку списка, чтобы последняя строка не обрезалась


def _get_cached_avatar(session_name: str) -> str | None:
    """Return avatar path if it exists and is less than 24h old."""
    profile = get_account_profile(session_name)
    avatar_path = profile.get("avatar_path")
    if not avatar_path:
        return None
    if not os.path.isabs(avatar_path):
        avatar_path = os.path.join(_PROJECT_ROOT, avatar_path)
    try:
        resolved = os.path.realpath(avatar_path)
        if not resolved.startswith(os.path.realpath(_PROJECT_ROOT)):
            return None
    except (OSError, ValueError):
        return None
    if not os.path.isfile(avatar_path):
        return None
    age = time.time() - os.path.getmtime(avatar_path)
    if age > 86400:
        return None
    return avatar_path


def _avatar_image(path, size):
    img = Image.open(path)
    img.load()
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))


class SidebarFrame(ctk.CTkFrame):
    """Левая панель: меню аккаунтов с аватарками, профиль, Чаты, Сбросить кэш, Выйти из аккаунта, Удалить аккаунт, Выход."""

    def __init__(self, parent, on_quit=None, on_switch_account=None, on_show_chats=None, on_show_export=None, on_show_members=None, on_show_settings=None, on_show_log=None, on_clear_cache=None, on_logout=None, **kw):
        kw.pop("width", None)
        super().__init__(parent, width=SIDEBAR_WIDTH, fg_color=SIDEBAR_BG, corner_radius=0,
                         border_width=1, border_color=SIDEBAR_BORDER, **kw)
        self.pack_propagate(False)
        self.grid_propagate(False)
        self.on_quit = on_quit
        self.on_switch_account = on_switch_account
        self.on_show_chats = on_show_chats
        self.on_show_export = on_show_export
        self.on_show_members = on_show_members
        self.on_show_settings = on_show_settings
        self.on_show_log = on_show_log
        self.on_clear_cache = on_clear_cache
        self.on_logout = on_logout
        self._updating_account = False
        self._nav_buttons = {}
        self._log_active = False

        # Колонка на grid: строка со списком аккаунтов растягивается и ужимается, поэтому нижние кнопки
        # остаются видны при любой высоте окна, а при нехватке места уступает именно список аккаунтов.
        self.grid_columnconfigure(0, weight=1)
        self._row = 0
        self._compact = False
        self._full_height = None
        self._placed = []  # (виджет, вертикальные отступы) для расчёта высоты, когда видно всё

        def place(widget, row_weight=0, minsize=0, **grid):
            grid.setdefault("sticky", "ew")
            widget.grid(row=self._row, column=0, **grid)
            pady = grid.get("pady", 0)
            self._placed.append((widget, sum(pady) if isinstance(pady, tuple) else 2 * pady))
            self.grid_rowconfigure(self._row, weight=row_weight, minsize=minsize)
            self._row += 1

        place(ctk.CTkLabel(self, text="Аккаунты", font=font(12, "bold"), anchor="w", height=LABEL_HEIGHT), padx=PAD, pady=(PAD, PAD_SM))
        self.accounts_scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", height=160)
        # У полосы прокрутки своя высота по умолчанию (200), она не даёт списку стать ниже: обнуляем, высоту
        # списка задаёт _on_resize.
        self.accounts_scroll._scrollbar.configure(height=0)
        place(self.accounts_scroll, sticky="ew", padx=PAD_SM, pady=(0, PAD_SM))
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        place(btn_row, padx=PAD_SM)
        ctk.CTkButton(btn_row, text="Добавить", command=self._add_account, corner_radius=BTN_RADIUS, height=32, **accent_style(), width=100).pack(side="left", padx=(0, 4))
        ctk.CTkButton(btn_row, text="Удалить", command=self._remove_selected_account, corner_radius=BTN_RADIUS, height=32, **tertiary_style(), width=70).pack(side="left")
        self._refresh_accounts_list()
        self._sep_top = ctk.CTkFrame(self, height=1, fg_color=("gray70", "gray35"))
        place(self._sep_top, padx=PAD, pady=PAD_SM)
        self.avatar_frame = ctk.CTkFrame(self, width=64, height=64, corner_radius=32, fg_color=("gray75", "gray30"))
        self.avatar_frame.pack_propagate(False)
        place(self.avatar_frame, sticky="", pady=(PAD_SM, PAD_SM))
        self.avatar_placeholder = ctk.CTkLabel(self.avatar_frame, text="?", font=font(24))
        self.avatar_placeholder.pack(expand=True)
        self.name_label = ctk.CTkLabel(self, text="Загрузка…", font=font(14, "bold"), wraplength=SIDEBAR_WIDTH - PAD * 2, height=22)
        place(self.name_label, padx=PAD, pady=(0, 2))
        self.username_label = ctk.CTkLabel(self, text="", font=font(12), text_color="gray", wraplength=SIDEBAR_WIDTH - PAD * 2, height=LABEL_HEIGHT)
        place(self.username_label, padx=PAD, pady=(0, 2))
        self.phone_label = ctk.CTkLabel(self, text="", font=font(11), text_color="gray", wraplength=SIDEBAR_WIDTH - PAD * 2, height=LABEL_HEIGHT)
        place(self.phone_label, padx=PAD, pady=(0, 2))
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent", height=LABEL_HEIGHT)
        place(self.status_frame, padx=PAD, pady=(0, 2))
        self.status_dot = ctk.CTkLabel(self.status_frame, text="●", font=font(10), text_color=("gray60", "gray50"), width=16, height=LABEL_HEIGHT)
        self.status_dot.pack(side="left")
        self.status_text = ctk.CTkLabel(self.status_frame, text="Не подключён", font=font(11), text_color="gray", height=LABEL_HEIGHT)
        self.status_text.pack(side="left", padx=(2, 0))
        self._sep_nav = ctk.CTkFrame(self, height=1, fg_color=("gray70", "gray35"))
        place(self._sep_nav, padx=PAD, pady=PAD_SM)
        place(ctk.CTkLabel(self, text="Разделы", font=font(12, "bold"), anchor="w", height=LABEL_HEIGHT), padx=PAD, pady=(0, PAD_SM))

        def nav_button(key, text, command, **extra):
            btn = ctk.CTkButton(
                self, text=text, command=command, corner_radius=BTN_RADIUS, height=NAV_BUTTON_HEIGHT, anchor="w",
                fg_color=extra.pop("fg_color", BTN_NAV),
                hover_color=extra.pop("hover_color", BTN_NAV_HOVER),
                text_color=extra.pop("text_color", BTN_TEXT),
            )
            place(btn, padx=PAD_SM, pady=2)
            self._nav_buttons[key] = btn

        nav_button("chats", "Чаты", self._on_chats_click, **accent_style())
        if self.on_show_export:
            nav_button("export", "Экспорт", self.on_show_export)
        if self.on_show_members:
            nav_button("members", "Участники", self.on_show_members)
        if self.on_show_settings:
            nav_button("settings", "Настройки", self.on_show_settings)
        if self.on_show_log:
            nav_button("log", "Лог", self._on_log_click)
        self.btn_chats = self._nav_buttons["chats"]

        # Пустая растягиваемая строка: прижимает нижние кнопки ко дну, когда список короче доступного места.
        self.grid_rowconfigure(self._row, weight=1)
        self._row += 1
        self.bottom = ctk.CTkFrame(self, fg_color="transparent")
        place(self.bottom, padx=PAD_SM, pady=PAD_SM)
        if self.on_clear_cache:
            ctk.CTkButton(self.bottom, text="Сбросить кэш", command=self.on_clear_cache, corner_radius=BTN_RADIUS, height=32, **quiet_style()).pack(fill="x", pady=2)
        if self.on_logout:
            ctk.CTkButton(self.bottom, text="Выйти из аккаунта", command=self.on_logout, corner_radius=BTN_RADIUS, height=32, **quiet_style()).pack(fill="x", pady=2)
        ctk.CTkButton(self.bottom, text="Удалить аккаунт", command=self._remove_current_account, corner_radius=BTN_RADIUS, height=32, **tertiary_style()).pack(fill="x", pady=2)
        if self.on_quit:
            ctk.CTkButton(self.bottom, text="Выход", command=self.on_quit, corner_radius=BTN_RADIUS, height=36, **quiet_style()).pack(fill="x", pady=(4, 0))

        # В низком окне профиль сворачивается до имени и статуса: нижние кнопки и разделы важнее аватарки.
        self._compact_widgets = (self._sep_top, self.avatar_frame, self.username_label, self.phone_label)
        self.bind("<Configure>", self._on_resize, add="+")

    def _on_resize(self, event=None):
        """Раскладка по высоте: список аккаунтов занимает ровно столько, сколько нужно его строкам.

        Остальные блоки имеют фиксированную высоту. Список получает оставшееся место, но не больше своих
        строк и не меньше минимума (две строки); дальше он прокручивается. Если и минимум не помещается,
        профиль сворачивается до имени и статуса: нижние кнопки и разделы важнее аватарки.
        Считаем каждый раз, потому что подписи профиля меняют высоту, когда приходят данные аккаунта.
        """
        scale = self._apply_widget_scaling

        def others(with_profile):
            return sum(
                widget.winfo_reqheight() + scale(pad)
                for widget, pad in self._placed
                if widget is not self.accounts_scroll and (with_profile or widget not in self._compact_widgets)
            )

        # Внешняя рамка списка выше холста внутри на свои отступы: учитываем их в высоте списка.
        frame_extra = self.accounts_scroll._parent_frame.winfo_reqheight() - self.accounts_scroll._parent_canvas.winfo_reqheight()
        rows = max(1, len(self.accounts_scroll.winfo_children()))
        need = scale(rows * ACCOUNT_ROW_STEP + ACCOUNTS_LIST_SLACK)
        floor = min(need, scale(ACCOUNTS_MIN_HEIGHT))
        height = self.winfo_height()
        self._full_height = others(True) + frame_extra + floor
        compact = height < self._full_height
        if compact != self._compact:
            self._compact = compact
            for widget in self._compact_widgets:
                if compact:
                    widget.grid_remove()
                else:
                    widget.grid()
        room = height - others(not compact) - frame_extra
        target = max(floor, min(need, room))
        self.accounts_scroll.configure(height=round(self._reverse_widget_scaling(target)))

    def _on_chats_click(self):
        if self.on_show_chats:
            self.on_show_chats()

    def _on_log_click(self):
        self._log_active = not self._log_active
        if "log" in self._nav_buttons:
            btn = self._nav_buttons["log"]
            if self._log_active:
                btn.configure(fg_color=ACTIVE_BG, hover_color=ACCENT_HOVER, text_color=BTN_TEXT_ON_COLOR)
            else:
                btn.configure(fg_color=BTN_NAV, hover_color=BTN_NAV_HOVER, text_color=BTN_TEXT)
        if self.on_show_log:
            self.on_show_log()

    def set_connection_status(self, connected: bool):
        """Update the connection indicator dot and text."""
        if connected:
            self.status_dot.configure(text_color=("#00C853", "#00E676"))
            self.status_text.configure(text="Подключён")
        else:
            self.status_dot.configure(text_color=("gray60", "gray50"))
            self.status_text.configure(text="Не подключён")

    def set_active_section(self, key):
        for section, btn in self._nav_buttons.items():
            if not btn.winfo_exists():
                continue
            if section == "log":
                continue
            if section == key:
                btn.configure(fg_color=ACTIVE_BG, hover_color=ACCENT_HOVER, text_color=BTN_TEXT_ON_COLOR)
            else:
                btn.configure(fg_color=BTN_NAV, hover_color=BTN_NAV_HOVER, text_color=BTN_TEXT)

    def _refresh_accounts_list(self):
        for w in self.accounts_scroll.winfo_children():
            w.destroy()
        current = get_current_session()
        for session_name in get_accounts_list():
            profile = get_account_profile(session_name)
            display_name = (profile.get("display_name") or "").strip() or (profile.get("username") and f"@{profile.get('username')}") or session_name[:20] + ("…" if len(session_name) > 20 else "")
            avatar_path = _get_cached_avatar(session_name)
            is_current = session_name == current
            row = ctk.CTkFrame(self.accounts_scroll, fg_color=(ACCENT, ACCENT) if is_current else ("gray78", "gray28"), corner_radius=RADIUS, height=AVATAR_SIZE_SMALL + 8, cursor="hand2")
            row.pack_propagate(False)
            row.pack(fill="x", pady=2)
            avatar_canvas = ctk.CTkFrame(row, width=AVATAR_SIZE_SMALL, height=AVATAR_SIZE_SMALL, corner_radius=AVATAR_SIZE_SMALL // 2, fg_color=("gray70", "gray35"))
            avatar_canvas.pack_propagate(False)
            avatar_canvas.pack(side="left", padx=PAD_SM, pady=4)
            if avatar_path and os.path.isfile(avatar_path):
                try:
                    img = _avatar_image(avatar_path, AVATAR_SIZE_SMALL)
                    lbl = ctk.CTkLabel(avatar_canvas, text="", image=img)
                    lbl.image = img
                    lbl.pack(expand=True)
                except Exception:
                    pl = ctk.CTkLabel(avatar_canvas, text=(display_name[0].upper() if display_name and display_name != "?" else "?"), font=font(14))
                    pl.pack(expand=True)
            else:
                pl = ctk.CTkLabel(avatar_canvas, text=(display_name[0].upper() if display_name and display_name != "?" else "?"), font=font(14))
                pl.pack(expand=True)
            text_label = ctk.CTkLabel(row, text=display_name[:24] + ("…" if len(display_name) > 24 else ""), anchor="w", font=font(12))
            text_label.pack(side="left", fill="x", expand=True, padx=(0, PAD_SM))
            row.bind("<Button-1>", lambda e, n=session_name: self._on_account_click(n))
            text_label.bind("<Button-1>", lambda e, n=session_name: self._on_account_click(n))
            del_btn = ctk.CTkButton(row, text="×", width=28, height=28, corner_radius=BTN_RADIUS, command=lambda n=session_name: self._remove_account(n), **tertiary_style())
            del_btn.pack(side="right", padx=2, pady=4)
            del_btn.bind("<Button-1>", lambda e: "break")
            row.session_name = session_name
        self.after_idle(self._on_resize)

    def _remove_current_account(self):
        """Удалить текущий аккаунт из списка (с подтверждением по display_name)."""
        current = get_current_session()
        if not current:
            messagebox.showinfo("Аккаунты", "Нет выбранного аккаунта.")
            return
        profile = get_account_profile(current)
        display_name = (profile.get("display_name") or "").strip() or current
        if not messagebox.askyesno("Удалить аккаунт", f'Удалить аккаунт «{display_name}» из списка? Файл сессии не удаляется.'):
            return
        self._remove_account(current)

    def _on_account_click(self, session_name):
        if self._updating_account or not self.on_switch_account:
            return
        if (session_name or "").strip() != get_current_session():
            self.on_switch_account((session_name or "").strip())

    def _add_account(self):
        api_id = get_api_id()
        api_hash = get_api_hash()
        if not api_id or not api_hash:
            messagebox.showwarning("Аккаунт", "Сначала введите API ID и API Hash в разделе Настройки.", parent=self.winfo_toplevel())
            return
        LoginDialog(
            self.winfo_toplevel(),
            api_id=api_id,
            api_hash=api_hash,
            on_success=self._on_login_success,
        )

    def _on_login_success(self, session_name: str):
        """Вызывается из LoginDialog после успешной авторизации."""
        add_account(session_name)
        set_current_session(session_name)
        self._refresh_accounts_list()
        if self.on_switch_account:
            self.on_switch_account(session_name)

    def _remove_selected_account(self):
        accounts = get_accounts_list()
        if len(accounts) == 0:
            messagebox.showinfo("Аккаунты", "Нет аккаунтов для удаления.")
            return
        name = simpledialog.askstring("Удалить аккаунт", "Имя сессии для удаления из списка:", initialvalue=get_current_session() or (accounts[0] if accounts else ""), parent=self.winfo_toplevel())
        if name and name.strip():
            self._remove_account(name.strip())

    def _remove_account(self, session_name):
        if session_name not in get_accounts_list():
            return
        was_current = get_current_session() == session_name
        remove_account(session_name)
        if was_current:
            next_list = get_accounts_list()
            next_session = next_list[0] if next_list else None
            set_current_session(next_session)
        self._refresh_accounts_list()
        if not get_accounts_list():
            self.update_profile(None, None)
        elif was_current and self.on_switch_account:
            self.on_switch_account(get_current_session())

    def set_account(self, session_name):
        self._updating_account = True
        try:
            self._refresh_accounts_list()
        finally:
            self._updating_account = False

    def update_profile(self, me_dict, session=None):
        """Обновить блок профиля из словаря get_me."""
        self.after_idle(self._on_resize)  # подписи меняют высоту: пересчитать, помещается ли профиль целиком
        if session is not None:
            self.set_account(session)
        for w in self.avatar_frame.winfo_children():
            w.destroy()
        avatar_path = (me_dict or {}).get("avatar_path") if me_dict else None
        if avatar_path and os.path.isfile(avatar_path):
            try:
                img = _avatar_image(avatar_path, 64)
                lbl = ctk.CTkLabel(self.avatar_frame, text="", image=img)
                lbl.image = img
                lbl.pack(expand=True)
            except Exception:
                self.avatar_placeholder = ctk.CTkLabel(self.avatar_frame, text="?", font=font(24))
                self.avatar_placeholder.pack(expand=True)
        else:
            self.avatar_placeholder = ctk.CTkLabel(self.avatar_frame, text="?", font=font(24))
            self.avatar_placeholder.pack(expand=True)
        if not me_dict:
            self.name_label.configure(
                text="Добавьте аккаунт" if not get_accounts_list() else "Не в сети"
            )
            self.username_label.configure(text="")
            self.phone_label.configure(text="")
            self.set_connection_status(False)
            return
        first = (me_dict.get("first_name") or "").strip()
        last = (me_dict.get("last_name") or "").strip()
        name = f"{first} {last}".strip() or "Без имени"
        self.name_label.configure(text=name)
        username = me_dict.get("username")
        self.username_label.configure(text=f"@{username}" if username else "")
        phone = me_dict.get("phone_number") or ""
        if len(phone) > 6:
            phone = phone[:4] + "*" * (len(phone) - 6) + phone[-2:]
        self.phone_label.configure(text=phone)
        self.set_connection_status(True)
