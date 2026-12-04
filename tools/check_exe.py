# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Проверка собранного TGDeleter.exe: нет ли внутри следов машины, на которой его собрали.

Запуск из корня репозитория, тем же Python, которым шла сборка (нужен PyInstaller):

    venv/Scripts/python tools/check_exe.py [TGDeleter.exe] [--words ФАЙЛ]

Однофайловая сборка PyInstaller — это архив со сжатыми записями, поэтому поиск по сырым байтам
.exe ничего не находит. Скрипт распаковывает каждую запись архива и каждый модуль вложенного PYZ
и смотрит имена записей, содержимое файлов и строки объектов кода. Ищет:

  * домашнюю папку пользователя и папку проекта (с любым слэшем, в UTF-8 и UTF-16);
  * скомпилированные .pyc, положенные в сборку как данные: в них записан полный путь папки,
    где их компилировали (так сборка 0.9.0-beta.1 унесла с собой путь своей папки);
  * абсолютные имена файлов в модулях сборки;
  * слова из ФАЙЛА, по одному в строке: всё остальное, чего в выпуске быть не должно.

Код выхода: 0 чисто, 1 что-то найдено, 2 архив не удалось прочитать целиком.
build_exe.py запускает проверку после каждой сборки.
"""
import argparse
import os
import sys
import types

PYC = "compiled .pyc bundled as data (it holds the path of the folder it was compiled in)"
ABSOLUTE = "absolute file name in a bundled module"
SHOWN = 3


def _short_path(path):
    """Короткое имя Windows (C:\\Users\\LONGNA~1): временные папки часто записаны именно так."""
    if os.name != "nt":
        return None
    try:
        import ctypes

        buf = ctypes.create_unicode_buffer(1024)
        size = ctypes.windll.kernel32.GetShortPathNameW(path, buf, len(buf))
        return buf.value if 0 < size < len(buf) else None
    except Exception:
        return None


def _inside(path, folder):
    """True, если path — это folder или лежит в нём (без учёта регистра и вида слэша)."""
    path = path.replace("/", "\\").lower()
    folder = folder.replace("/", "\\").lower()
    return path == folder or path.startswith(folder + "\\")


def machine_paths(root=None):
    """Папки этой машины, которым нечего делать в выпуске: домашняя и папка проекта."""
    home = os.path.expanduser("~")
    paths = []
    for path in (home, _short_path(home), root):
        if not path:
            continue
        path = path.rstrip("\\/")
        if len(path) <= 3:  # «C:» или «/»: совпадёт с чем угодно
            continue
        if any(_inside(path, known) for known in paths):
            continue
        paths.append(path)
    return paths


def needles(text, is_path):
    """
    Байтовые образцы для пути или слова: UTF-8 и UTF-16, для пути оба вида слэша.

    Образец и данные проходят через один и тот же bytes.lower(), поэтому регистр латиницы не важен.
    Возвращает список пар (байты, ширина символа в байтах).
    """
    spellings = {text.replace("/", "\\"), text.replace("\\", "/")} if is_path else {text}
    found = []
    for spelling in sorted(spellings):
        for variant in (spelling, spelling.lower()):
            for encoding, width in (("utf-8", 1), ("utf-16-le", 2)):
                item = (variant.encode(encoding).lower(), width)
                if item not in found:
                    found.append(item)
    return found


def _continues_name(tail, width):
    """Следующий символ продолжает имя: тогда C:\\Users\\al нашёлся внутри C:\\Users\\alice."""
    if len(tail) < width:
        return False
    if width == 2 and tail[1:2] != b"\x00":
        return False
    char = tail[:1]
    return char.isalnum() or char in (b"_", b"-")


def find(low, pattern, width, is_path):
    """Смещение первого совпадения в данных, приведённых к нижнему регистру, или -1."""
    start = 0
    while True:
        i = low.find(pattern, start)
        if i < 0 or not is_path:
            return i
        end = i + len(pattern)
        if not _continues_name(low[end:end + width], width):
            return i
        start = i + 1


def _context(data, i, length):
    """Кусок вокруг совпадения, пригодный для печати."""
    piece = data[max(0, i - 40):i + length + 40].replace(b"\x00", b"")
    text = piece.decode("utf-8", "replace")
    return "".join(c if c.isprintable() else " " for c in text).strip()


def is_absolute(filename):
    """Полный путь Windows или POSIX. Имена вида <frozen importlib._bootstrap> сюда не попадают."""
    if filename.startswith(("/", "\\")):
        return True
    return len(filename) > 2 and filename[1] == ":" and filename[0].isalpha() and filename[2] in "\\/"


def code_strings(code, strings, files):
    """Собрать строки объекта кода и всех вложенных: имена, константы, co_filename."""
    files.add(code.co_filename)
    strings.append(code.co_filename)
    strings.append(code.co_name)
    strings.extend(code.co_names)
    for const in code.co_consts:
        if isinstance(const, str):
            strings.append(const)
        elif isinstance(const, bytes):
            strings.append(const.decode("latin-1"))
        elif isinstance(const, types.CodeType):
            code_strings(const, strings, files)
        elif isinstance(const, (tuple, frozenset)):
            strings.extend(item for item in const if isinstance(item, str))


class Report:
    """Что нашлось в архиве."""

    def __init__(self):
        self.entries = 0
        self.modules = 0
        self.unread = []
        self.found = {}

    def add(self, what, where, context=""):
        self.found.setdefault(what, []).append((where, context))


def inspect(archive, paths=(), words=()):
    """
    Пройти архив PyInstaller и собрать всё, чего в выпуске быть не должно.

    archive — CArchiveReader или объект с тем же набором: toc, extract, open_embedded_archive.
    """
    targets = [(f"path of this machine: {path}", needles(path, True), True) for path in paths]
    targets += [(f"word: {word}", needles(word, False), False) for word in words]
    report = Report()

    def scan(where, data):
        low = data.lower()
        for what, patterns, is_path in targets:
            for pattern, width in patterns:
                i = find(low, pattern, width, is_path)
                if i >= 0:
                    report.add(what, where, _context(data, i, len(pattern)))
                    break

    for name in archive.toc:
        report.entries += 1
        scan(f"entry name {name}", name.encode("utf-8"))
        if archive.toc[name][4] == "z":
            _inspect_pyz(archive.open_embedded_archive(name), name, scan, report)
            continue
        if name.lower().endswith((".pyc", ".pyo")):
            report.add(PYC, name)
        try:
            scan(f"entry {name}", archive.extract(name))
        except Exception as exc:
            report.unread.append(f"{name}: {exc}")
    return report


def _inspect_pyz(pyz, pyz_name, scan, report):
    """Модули вложенного архива PYZ: строки кода и имена файлов."""
    for module in pyz.toc:
        try:
            code = pyz.extract(module)
        except Exception as exc:
            report.unread.append(f"{pyz_name}: {module}: {exc}")
            continue
        if isinstance(code, tuple):  # старые версии PyInstaller отдавали (is_package, code)
            code = code[1]
        if code is None:
            continue
        report.modules += 1
        if not isinstance(code, types.CodeType):
            scan(f"module {module}", bytes(code))
            continue
        strings, files = [], set()
        code_strings(code, strings, files)
        scan(f"module {module}", "\0".join(strings).encode("utf-8", "replace"))
        for filename in sorted(files):
            if is_absolute(filename):
                report.add(ABSOLUTE, f"module {module}", filename)


def read_words(path):
    """Слова из файла: по одному в строке, пустые строки и строки с # пропускаются."""
    with open(path, encoding="utf-8-sig") as handle:
        lines = [line.strip() for line in handle]
    return [line for line in lines if line and not line.startswith("#")]


def show(report, exe, paths, words):
    """Напечатать итог и вернуть код выхода."""
    print(f"{os.path.basename(exe)}: {report.entries} archive entries, {report.modules} modules in the PYZ")
    looked = [f"{len(paths)} folder(s) of this machine", "bundled .pyc", "absolute file names"]
    if words:
        looked.append(f"{len(words)} extra word(s)")
    print("Looked for: " + ", ".join(looked))
    for what, places in report.found.items():
        print(f"FOUND {what}: {len(places)} place(s)")
        for where, context in places[:SHOWN]:
            print(f"    {where}" + (f" :: {context}" if context else ""))
        if len(places) > SHOWN:
            print(f"    ... and {len(places) - SHOWN} more")
    if report.unread:
        print(f"Could not read {len(report.unread)} entries, the check is incomplete:")
        for line in report.unread[:SHOWN]:
            print(f"    {line}")
    if report.found:
        return 1
    if report.unread:
        return 2
    print("Clean: nothing from this machine inside.")
    return 0


def main(argv=None):
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    parser = argparse.ArgumentParser(description="Look inside a built TGDeleter.exe for traces of the build machine.")
    parser.add_argument("exe", nargs="?", default=os.path.join(root, "TGDeleter.exe"), help="default: TGDeleter.exe in the project root")
    parser.add_argument("--words", metavar="FILE", help="extra words to look for, one per line (# starts a comment)")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass

    if not os.path.isfile(args.exe):
        print(f"{args.exe}: no such file")
        return 2
    try:
        words = read_words(args.words) if args.words else []
    except OSError as exc:
        print(f"{args.words}: {exc}")
        return 2
    try:
        from PyInstaller.archive.readers import CArchiveReader
    except ImportError:
        print("PyInstaller is not installed for this Python: run the check with the Python that built the exe.")
        return 2
    paths = machine_paths(root)
    try:
        report = inspect(CArchiveReader(args.exe), paths, words)
    except Exception as exc:
        print(f"{args.exe}: cannot read the archive: {exc}")
        return 2
    return show(report, args.exe, paths, words)


if __name__ == "__main__":
    sys.exit(main())
