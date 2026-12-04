# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# TG Deleter - Desktop utility for managing Telegram messages
# Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)
# Licensed under the PolyForm Noncommercial License 1.0.0; see the LICENSE file.

"""
Проверка собранного .exe (tools/check_exe.py) на поддельном архиве.

Настоящий архив PyInstaller здесь не нужен: inspect() принимает любой объект с toc, extract и
open_embedded_archive. Все пути и имена в тестах выдуманные.
"""
import importlib.util
import os

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location("check_exe", os.path.join(REPO, "tools", "check_exe.py"))
check_exe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_exe)

HOME = "C:\\Users\\volchok"
PYZ = "PYZ.pyz"


class FakePyz:
    def __init__(self, modules):
        self._modules = modules
        self.toc = dict.fromkeys(modules)

    def extract(self, name):
        value = self._modules[name]
        if isinstance(value, Exception):
            raise value
        return value


class FakeArchive:
    """Записи архива: имя -> байты. Модули PYZ: имя -> объект кода."""

    def __init__(self, entries=None, modules=None):
        self._entries = dict(entries or {})
        self._pyz = FakePyz(modules or {})
        self.toc = dict.fromkeys(self._entries, (0, 0, 0, 0, "x"))
        self.toc[PYZ] = (0, 0, 0, 0, "z")

    def extract(self, name):
        value = self._entries[name]
        if isinstance(value, Exception):
            raise value
        return value

    def open_embedded_archive(self, name):
        assert name == PYZ
        return self._pyz


def module(source, filename="pkg\\mod.py"):
    return compile(source, filename, "exec")


def test_clean_archive_reports_nothing():
    archive = FakeArchive(
        entries={"customtkinter\\assets\\themes\\blue.json": b'{"CTk": {}}', "assets\\icon.ico": b"\x00\x00\x01\x00"},
        modules={"core": module("VERSION = '0.9.0'\n", "core.py"), "empty_namespace": None},
    )
    report = check_exe.inspect(archive, [HOME])
    assert report.found == {}
    assert report.unread == []
    assert report.entries == 3  # две записи и сам PYZ
    assert report.modules == 1  # пустой пакет-пространство имён модулем не считается


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16-le"])
@pytest.mark.parametrize(
    "spelling",
    ["C:\\Users\\volchok\\build\\x.py", "c:/users/VOLCHOK/build/x.py", "C:\\USERS\\VOLCHOK"],
)
def test_home_folder_is_found_in_any_spelling(encoding, spelling):
    data = b"\x01\x02junk" + spelling.encode(encoding) + b"\x00\x03"
    report = check_exe.inspect(FakeArchive(entries={"lib\\some.bin": data}), [HOME])
    assert list(report.found) == [f"path of this machine: {HOME}"]
    where, context = report.found[f"path of this machine: {HOME}"][0]
    assert where == "entry lib\\some.bin"
    assert "volchok" in context.lower()


def test_longer_name_is_another_folder():
    """C:\\Users\\volchok не должен находиться внутри C:\\Users\\volchok2 и C:\\Users\\volchok_old."""
    data = b"C:\\Users\\volchok2\\x.py\x00C:\\Users\\volchok_old\\y.py\x00" + "C:\\Users\\volchok3".encode("utf-16-le")
    report = check_exe.inspect(FakeArchive(entries={"a.bin": data}), [HOME])
    assert report.found == {}


def test_match_after_a_longer_name_still_counts():
    data = b"C:\\Users\\volchok2\\x.py\x00C:\\Users\\volchok\\y.py"
    report = check_exe.inspect(FakeArchive(entries={"a.bin": data}), [HOME])
    assert len(report.found[f"path of this machine: {HOME}"]) == 1


def test_non_ascii_folder_is_found():
    home = "C:\\Users\\Волчок"
    for encoding in ("utf-8", "utf-16-le"):
        data = b"\x00" + "c:\\users\\Волчок\\AppData".encode(encoding)
        report = check_exe.inspect(FakeArchive(entries={"a.bin": data}), [home])
        assert list(report.found) == [f"path of this machine: {home}"], encoding


def test_pyc_bundled_as_data_is_reported():
    """Сам по себе .pyc среди данных — уже находка: это случай сборки 0.9.0-beta.1."""
    archive = FakeArchive(entries={"customtkinter\\__pycache__\\__init__.cpython-312.pyc": b"\xcb\r\r\n" + b"\x00" * 12})
    report = check_exe.inspect(archive, [HOME])
    assert list(report.found) == [check_exe.PYC]
    assert report.found[check_exe.PYC][0][0] == "customtkinter\\__pycache__\\__init__.cpython-312.pyc"


def test_absolute_file_name_in_a_module():
    archive = FakeArchive(modules={"pkg.mod": module("def f():\n    return 1\n", "D:\\work\\pkg\\mod.py")})
    report = check_exe.inspect(archive, [HOME])
    assert list(report.found) == [check_exe.ABSOLUTE]
    assert report.found[check_exe.ABSOLUTE] == [("module pkg.mod", "D:\\work\\pkg\\mod.py")]


@pytest.mark.parametrize(
    ("filename", "expected"),
    [
        ("pkg\\mod.py", False),
        ("core.py", False),
        ("<frozen importlib._bootstrap>", False),
        ("C:\\x\\mod.py", True),
        ("c:/x/mod.py", True),
        ("/home/user/mod.py", True),
        ("\\\\server\\share\\mod.py", True),
    ],
)
def test_is_absolute(filename, expected):
    assert check_exe.is_absolute(filename) is expected


def test_path_in_a_nested_constant_of_a_module():
    source = "def outer():\n    def inner():\n        return ('x', 'C:/Users/volchok/secret.txt')\n    return inner\n"
    report = check_exe.inspect(FakeArchive(modules={"pkg.mod": module(source)}), [HOME])
    assert list(report.found) == [f"path of this machine: {HOME}"]
    assert report.found[f"path of this machine: {HOME}"][0][0] == "module pkg.mod"


def test_path_in_an_entry_name():
    archive = FakeArchive(entries={"C:\\Users\\volchok\\leak.txt": b"nothing here"})
    report = check_exe.inspect(archive, [HOME])
    assert report.found[f"path of this machine: {HOME}"][0][0] == "entry name C:\\Users\\volchok\\leak.txt"


def test_extra_words_ignore_case_and_need_no_boundary():
    archive = FakeArchive(entries={"a.bin": b"...SnowPaws..."}, modules={"m": module("NAME = 'лесной_чат'\n")})
    report = check_exe.inspect(archive, [HOME], ["snowpaw", "лесной_чат", "absent"])
    assert sorted(report.found) == ["word: snowpaw", "word: лесной_чат"]


def test_unreadable_entries_are_listed():
    archive = FakeArchive(entries={"broken.bin": OSError("bad zlib stream")}, modules={"m": ValueError("bad marshal")})
    report = check_exe.inspect(archive, [HOME])
    assert report.found == {}
    assert len(report.unread) == 2
    assert check_exe.show(report, "TGDeleter.exe", [HOME], []) == 2


def test_exit_codes(capsys):
    clean = check_exe.inspect(FakeArchive(entries={"a.bin": b"ok"}), [HOME])
    assert check_exe.show(clean, "TGDeleter.exe", [HOME], []) == 0
    assert "Clean" in capsys.readouterr().out

    dirty = check_exe.inspect(FakeArchive(entries={"a.bin": b"C:\\Users\\volchok\\x"}), [HOME])
    assert check_exe.show(dirty, "TGDeleter.exe", [HOME], []) == 1
    out = capsys.readouterr().out
    assert "FOUND path of this machine" in out
    assert "Clean" not in out


def test_missing_file_is_exit_code_2(tmp_path, capsys):
    assert check_exe.main([str(tmp_path / "nope.exe")]) == 2
    assert "no such file" in capsys.readouterr().out


def test_machine_paths(monkeypatch):
    monkeypatch.setattr(check_exe.os.path, "expanduser", lambda _: HOME)
    monkeypatch.setattr(check_exe, "_short_path", lambda _: "C:\\Users\\VOLCHO~1")
    assert check_exe.machine_paths(HOME + "\\Projects\\tg-deleter") == [HOME, "C:\\Users\\VOLCHO~1"]
    assert check_exe.machine_paths("D:\\src\\tg-deleter\\") == [HOME, "C:\\Users\\VOLCHO~1", "D:\\src\\tg-deleter"]
    monkeypatch.setattr(check_exe, "_short_path", lambda _: HOME.upper())
    assert check_exe.machine_paths("C:\\") == [HOME]  # корень диска не ищем, короткое имя совпало с длинным


def test_read_words(tmp_path):
    path = tmp_path / "words.txt"
    path.write_text("\ufeff# комментарий\nSnowPaw\n\n  лесной_чат  \n", encoding="utf-8")
    assert check_exe.read_words(str(path)) == ["SnowPaw", "лесной_чат"]
