# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Замер «до и после» на поддельном Telegram: прежний обход истории против серверного фильтра по отправителю.

Запуск из корня репо:  python -m tests.bench_big_history [--latency 0.35]

Запросы считаются точно (по правилам настоящего API: по 100 сообщений на запрос), время модельное:
latency секунд на запрос плюс паузы, которые код ставит сам. Ничего не спит и в сеть не ходит.
Это модель, а не замер живого Telegram: цифры показывают разницу в числе запросов и пауз, а не гарантию скорости.
"""
import argparse
import asyncio

from pyrogram.enums import ChatType

import core
from tests.fake_telegram import FakeTelegram, make_history

BIG = 10_000


def build_scan_world(tg):
    """Четыре больших супергруппы со своими старыми сообщениями, шесть небольших чатов, две лички."""
    for i in range(4):
        tg.add_chat(-1001000000001 - i, "Большая группа %s" % (i + 1), ChatType.SUPERGROUP,
                    make_history(BIG + 3, own_ids=(3, 5, 9)))
    for i in range(6):
        tg.add_chat(-1002000000001 - i, "Небольшой чат %s" % (i + 1), ChatType.SUPERGROUP,
                    make_history(500, own_ids=range(10, 500, 25)))
    for i in range(2):
        tg.add_chat(1000 + i, "Личка %s" % (i + 1), ChatType.PRIVATE, make_history(2_000, own_ids=(7, 8, 9, 10, 11)))


async def run_scan(latency, depth, use_search):
    tg = FakeTelegram(latency=latency)
    build_scan_world(tg)
    install(tg)
    if not use_search:
        core._can_search_own = lambda client, chat=None: False
    try:
        places = await core.scan_all_dialogs(max_my_messages_per_chat=depth)
    finally:
        core._can_search_own = ORIGINAL_CAN_SEARCH
        core.set_app(None)
    return tg, places


async def run_delete(latency, use_search):
    """Одна большая группа: 10 000 сообщений, 1 000 из них свои, равномерно."""
    tg = FakeTelegram(latency=latency)
    chat_id = -1001000000001
    tg.add_chat(chat_id, "Большая группа", ChatType.SUPERGROUP, make_history(BIG, own_ids=range(5, BIG + 1, 10)))
    install(tg)
    try:
        if use_search:
            deleted = await core.delete_all_my_in_chat_no_scan(chat_id)
        else:
            deleted = await core._delete_own_via_history(tg, chat_id)
    finally:
        core.set_app(None)
    return tg, deleted


def install(tg):
    async def fake_sleep(seconds, pause_event=None, stop_event=None, step=0.2):
        tg.seconds += seconds
        return True

    core._sleep_responsive = fake_sleep
    core.set_me_from_dict({"id": FakeTelegram.ME, "username": "me"})
    core.set_app(tg)


def minutes(seconds):
    return "%.0f с" % seconds if seconds < 120 else "%.1f мин" % (seconds / 60)


def row(label, tg, found):
    r = tg.requests
    return "| %s | %s | %s | %s | %s | %s |" % (
        label, found, r["history"], r["search"], r["delete"], minutes(tg.seconds))


async def main(latency):
    global ORIGINAL_CAN_SEARCH
    ORIGINAL_CAN_SEARCH = core._can_search_own
    original_sleep = core._sleep_responsive
    header = "| способ | найдено | запросов истории | запросов поиска | запросов удаления | время (модель) |\n|---|---|---|---|---|---|"
    print("Модель: %.2f с на запрос; 12 диалогов: 4 группы по %s сообщений (своих 3, самые старые), "
          "6 чатов по 500 (своих 20), 2 лички по 2 000 (своих 5)\n" % (latency, BIG))
    try:
        for depth, name in ((10, "глубина «10 моих на чат» (по умолчанию)"), (None, "«Без ограничения»")):
            print("Скан, %s" % name)
            print(header)
            for use_search, label in ((False, "прежний: читать историю"), (True, "серверный фильтр")):
                tg, places = await run_scan(latency, depth, use_search)
                found = "%s чатов, %s сообщений" % (len(places), sum(len(p.messages) for p in places))
                print(row(label, tg, found))
            print()
        print("«Без скана»: группа на %s сообщений, 1 000 своих, равномерно" % BIG)
        print(header)
        for use_search, label in ((False, "прежний: история и по одному"), (True, "страницы своих и пачки по 100")):
            tg, deleted = await run_delete(latency, use_search)
            print(row(label, tg, "%s удалено" % deleted))
    finally:
        core._sleep_responsive = original_sleep
        core._can_search_own = ORIGINAL_CAN_SEARCH


ORIGINAL_CAN_SEARCH = None

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--latency", type=float, default=0.35, help="модельное время одного запроса, с")
    args = parser.parse_args()
    asyncio.run(main(args.latency))
