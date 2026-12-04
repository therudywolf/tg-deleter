# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""Русские числительные: «1 чат, 2 чата, 5 чатов» вместо «чат(ов)»."""


def plural(n, one, few, many) -> str:
    """Форма слова при числе n: 1, 21 -> one; 2-4, 22-24 -> few; 0, 5-20, 25-30 -> many (11-14 всегда many)."""
    n = abs(int(n))
    if 11 <= n % 100 <= 14:
        return many
    last = n % 10
    if last == 1:
        return one
    if 2 <= last <= 4:
        return few
    return many


def count(n, one, few, many) -> str:
    """«5 чатов»: число и согласованное с ним слово."""
    return "%d %s" % (n, plural(n, one, few, many))


def chats(n) -> str:
    """«1 чат», «2 чата», «5 чатов»."""
    return count(n, "чат", "чата", "чатов")


def in_chats(n) -> str:
    """«в 1 чате», «в 2 чатах»: после «в» слово стоит в предложном падеже."""
    return "в " + count(n, "чате", "чатах", "чатах")


def of_chats(n) -> str:
    """«из 1 чата», «из 5 чатов»: после «из» родительный падеж."""
    return "из " + count(n, "чата", "чатов", "чатов")


def messages(n) -> str:
    """«1 сообщение», «2 сообщения», «5 сообщений»."""
    return count(n, "сообщение", "сообщения", "сообщений")

