# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Крошечный поддельный Telegram для тестов скана и удаления и для замера (tests/bench_big_history.py).

Считает запросы так, как их считал бы настоящий API: история и поиск отдают по 100 сообщений за запрос
(поиск, как в Pyrogram, делает ещё один пустой запрос, если результатов меньше запрошенного), удаление — один
запрос на вызов. Время модельное: latency секунд на запрос, никто не спит.
"""
from collections import Counter

from pyrogram.errors import FloodWait

PAGE = 100


class FakeUser:
    def __init__(self, uid, first="Имя"):
        self.id = uid
        self.first_name = first
        self.last_name = ""
        self.username = None


class FakeMsg:
    def __init__(self, mid, out=False, me_id=1):
        self.id = mid
        self.out = out
        self.outgoing = out
        self.from_user = FakeUser(me_id if out else 2)
        self.text = "сообщение %s" % mid
        self.caption = None
        self.date = None
        self.media = None


class FakeChat:
    def __init__(self, chat_id, title, chat_type):
        self.id = chat_id
        self.title = title
        self.type = chat_type


class FakeDialog:
    def __init__(self, chat):
        self.chat = chat


def make_history(total, own_ids=()):
    """Сообщения чата от новых к старым: id от total до 1, своими считаются own_ids."""
    own = set(own_ids)
    return [FakeMsg(i, out=(i in own)) for i in range(total, 0, -1)]


class FakeTelegram:
    ME = 1

    def __init__(self, latency=0.35):
        self.latency = latency
        self.chats = {}
        self.history = {}           # chat_id -> [FakeMsg], от новых к старым
        self.requests = Counter()   # dialogs / history / search / get_messages / delete
        self.seconds = 0.0          # модельное время запросов и пауз
        self.delete_calls = []      # [(chat_id, [ids])] по вызовам delete_messages
        self.refuse = set()         # id, которые не удаляются: вызов с ними падает
        self.keep_silently = set()  # id, которые «удаляются» без последствий
        self.search_hides = set()   # чаты, где поиск по отправителю ничего не видит (как посты канала)
        self.search_error = None    # исключение, которое бросает поиск
        self.search_flood = []      # секунды FloodWait для ближайших запросов поиска
        self.delete_flood = []      # секунды FloodWait для ближайших вызовов удаления
        self.after_delete = None    # колбэк после успешного вызова удаления

    def add_chat(self, chat_id, title, chat_type, messages):
        self.chats[chat_id] = FakeChat(chat_id, title, chat_type)
        self.history[chat_id] = list(messages)

    def _request(self, kind):
        self.requests[kind] += 1
        self.seconds += self.latency

    # --- чтение ---

    def get_dialogs(self):
        async def gen():
            for i, chat in enumerate(self.chats.values()):
                if i % PAGE == 0:
                    self._request("dialogs")
                yield FakeDialog(chat)

        return gen()

    def get_chat_history(self, chat_id, limit=0, offset=0, **kw):
        async def gen():
            messages = self.history[chat_id]
            total = min(limit or len(messages), len(messages))
            for i in range(total):
                if i % PAGE == 0:
                    self._request("history")
                yield messages[i]

        return gen()

    def search_messages(self, chat_id, query="", offset=0, filter=None, limit=0, from_user=None):
        """Серверный фильтр по отправителю; алгоритм листания тот же, что у pyrogram.Client.search_messages."""
        async def gen():
            current = 0
            total = abs(limit) or (1 << 31) - 1
            page = min(PAGE, total)
            position = offset
            while True:
                if self.search_flood:
                    raise FloodWait(value=self.search_flood.pop(0))
                if self.search_error is not None:
                    raise self.search_error
                self._request("search")
                if chat_id in self.search_hides:
                    mine = []
                else:
                    mine = [m for m in self.history[chat_id] if m.out]
                chunk = mine[position:position + page]
                if not chunk:
                    return
                position += len(chunk)
                for message in chunk:
                    yield message
                    current += 1
                    if current >= total:
                        return

        return gen()

    async def get_messages(self, chat_id, message_ids):
        self._request("get_messages")
        by_id = {m.id: m for m in self.history[chat_id]}
        return [by_id[i] for i in message_ids if i in by_id]

    # --- удаление ---

    async def delete_messages(self, chat_id, message_ids):
        self._request("delete")
        ids = message_ids if isinstance(message_ids, list) else [message_ids]
        if self.delete_flood:
            raise FloodWait(value=self.delete_flood.pop(0))
        if any(i in self.refuse for i in ids):
            raise RuntimeError("MESSAGE_DELETE_FORBIDDEN")
        self.delete_calls.append((chat_id, list(ids)))
        gone = set(ids) - self.keep_silently
        self.history[chat_id] = [m for m in self.history[chat_id] if m.id not in gone]
        if self.after_delete is not None:
            self.after_delete()
        return len(ids)

    # --- удобства для проверок ---

    def own_left(self, chat_id):
        return {m.id for m in self.history[chat_id] if m.out}

    def batch_sizes(self):
        return [len(ids) for _cid, ids in self.delete_calls]
