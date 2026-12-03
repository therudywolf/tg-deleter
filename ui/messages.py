
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""Typed messages for worker <-> GUI communication."""
from dataclasses import dataclass
from typing import Any


@dataclass
class WorkerMsg:
    """Base class for all worker->GUI messages."""


@dataclass
class MeMsg(WorkerMsg):
    me_dict: dict
    session: str | None = None


@dataclass
class ScanProgressMsg(WorkerMsg):
    n: int
    title: str
    count: int | None = None


@dataclass
class ScanPlaceMsg(WorkerMsg):
    place: Any  # Place


@dataclass
class ScanDoneMsg(WorkerMsg):
    places: list
    stopped: bool
    session: str


@dataclass
class DeleteDoneMsg(WorkerMsg):
    chat_id: int
    deleted_ids: list[int]
    stopped: bool


@dataclass
class DeleteAllNoScanDoneMsg(WorkerMsg):
    chat_id: int
    count: int
    stopped: bool


@dataclass
class DeleteAllExceptDoneMsg(WorkerMsg):
    deleted_map: dict
    stopped: bool


@dataclass
class DeleteBatchProgressMsg(WorkerMsg):
    current: int
    total: int
    chat_id: int


@dataclass
class DeleteBatchDoneMsg(WorkerMsg):
    total_deleted: int
    chat_ids: list[int]
    stopped: bool


@dataclass
class DeleteOpStatusMsg(WorkerMsg):
    text: str


@dataclass
class ExportProgressMsg(WorkerMsg):
    kind: str
    payload: dict


@dataclass
class ExportDoneMsg(WorkerMsg):
    root: str
    manifest: dict
    stopped: bool


@dataclass
class ExportDialogsProgressMsg(WorkerMsg):
    n: int
    title: str


@dataclass
class ExportDialogsBatchMsg(WorkerMsg):
    batch: list


@dataclass
class ExportDialogsDoneMsg(WorkerMsg):
    dialogs: list
    stopped: bool
    session: str


@dataclass
class SwitchAccountDoneMsg(WorkerMsg):
    session: str


@dataclass
class LogMsg(WorkerMsg):
    text: str


@dataclass
class ErrorMsg(WorkerMsg):
    operation: str
    error: str


@dataclass
class FloodWaitMsg(WorkerMsg):
    seconds: int
    operation: str


@dataclass
class ConnectionStatusMsg(WorkerMsg):
    connected: bool


@dataclass
class UserResolvedMsg(WorkerMsg):
    user: Any  # TargetUser


@dataclass
class MemberChatsProgressMsg(WorkerMsg):
    n: int
    title: str
    total: int | None = None


@dataclass
class MemberChatFoundMsg(WorkerMsg):
    chat: Any  # MemberChat


@dataclass
class MemberChatsDoneMsg(WorkerMsg):
    chats: list
    stopped: bool
    session: str


@dataclass
class MemberDialogsProgressMsg(WorkerMsg):
    n: int
    title: str


@dataclass
class MemberDialogsBatchMsg(WorkerMsg):
    batch: list


@dataclass
class MemberDialogsDoneMsg(WorkerMsg):
    dialogs: list
    stopped: bool
    session: str


@dataclass
class MemberActionProgressMsg(WorkerMsg):
    action: str  # "remove" | "add"
    current: int
    total: int
    result: Any  # MemberActionResult


@dataclass
class MemberActionDoneMsg(WorkerMsg):
    action: str  # "remove" | "add"
    results: list
    stopped: bool


@dataclass
class AdminsProgressMsg(WorkerMsg):
    n: int
    total: int
    title: str


@dataclass
class AdminFoundMsg(WorkerMsg):
    admin: Any  # AdminContact


@dataclass
class AdminsDoneMsg(WorkerMsg):
    admins: list
    stopped: bool
