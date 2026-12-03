
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Очереди и события для обмена между GUI и фоновым воркером.
"""
import queue
import threading

# GUI -> worker (запросы)
request_queue: queue.Queue = queue.Queue()
# worker -> GUI (ответы)
response_queue: queue.Queue = queue.Queue()
# Сообщения для панели лога (строка или (уровень, строка))
log_queue: queue.Queue = queue.Queue()

# Управление текущей долгой операцией: скан, удаление, экспорт.
# Старые имена оставлены для совместимости с существующими экранами.
operation_paused = threading.Event()
operation_stop_requested = threading.Event()

# Пауза скана: is_set() = пользователь нажал «Пауза»
scan_paused = operation_paused
# Останов скана: is_set() = пользователь нажал «Стоп»
scan_stop_requested = operation_stop_requested
