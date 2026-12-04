# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""Склонение «число + существительное» в пользовательских текстах."""
import pytest

from ui.plural import chats, in_chats, messages, of_chats, plural


@pytest.mark.parametrize("n, expected", [
    (0, "many"), (1, "one"), (2, "few"), (4, "few"), (5, "many"), (9, "many"),
    (11, "many"), (12, "many"), (14, "many"), (15, "many"), (20, "many"),
    (21, "one"), (22, "few"), (25, "many"), (101, "one"), (111, "many"), (112, "many"),
    (121, "one"), (1000, "many"), (1001, "one"),
])
def test_plural_forms(n, expected):
    assert plural(n, "one", "few", "many") == expected


def test_chats_and_messages():
    assert [chats(n) for n in (1, 2, 5, 11, 21)] == ["1 чат", "2 чата", "5 чатов", "11 чатов", "21 чат"]
    assert [messages(n) for n in (1, 2, 5, 12, 22)] == [
        "1 сообщение", "2 сообщения", "5 сообщений", "12 сообщений", "22 сообщения"]


def test_prepositional_and_genitive():
    assert [in_chats(n) for n in (1, 2, 4, 11, 21)] == ["в 1 чате", "в 2 чатах", "в 4 чатах", "в 11 чатах", "в 21 чате"]
    assert [of_chats(n) for n in (1, 2, 5, 21)] == ["из 1 чата", "из 2 чатов", "из 5 чатов", "из 21 чата"]
