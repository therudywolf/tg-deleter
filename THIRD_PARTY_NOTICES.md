# Third-party components

tg-deleter itself is under the PolyForm Noncommercial License 1.0.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)). The source in this repository does not contain the components below; it installs them from PyPI (`requirements.txt`). The Windows `.exe` and a Docker image built from this repository do contain them, each under its own licence.

Full licence texts of the versions inside a release `.exe` are attached to that release as `THIRD_PARTY_LICENSES.txt`.

| Component | Used for | Licence |
|---|---|---|
| [Pyrogram](https://github.com/pyrogram/pyrogram) | Telegram (MTProto) client | LGPL-3.0-or-later |
| [pystray](https://github.com/moses-palmer/pystray) | system-tray icon | LGPL-3.0-or-later |
| [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) | interface widgets | MIT |
| [Pillow](https://github.com/python-pillow/Pillow) | images, icon | MIT-CMU |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | reads an old `.env` once, on migration | BSD-3-Clause |
| darkdetect (CustomTkinter) | system light/dark theme | BSD-3-Clause |
| pyaes (Pyrogram) | AES fallback without TgCrypto | MIT |
| PySocks (Pyrogram) | proxy support | BSD |
| six (pystray) | Python 2/3 helpers | MIT |
| packaging (CustomTkinter) | version parsing | Apache-2.0 OR BSD-2-Clause |
| CPython 3.12, Tcl/Tk, OpenSSL, SQLite, libffi, Microsoft VC++ runtime | runtime inside the `.exe` | PSF-2.0, Tcl/Tk (BSD-style), Apache-2.0, public domain, MIT, Microsoft redistributable terms |
| PyInstaller bootloader | starts the `.exe` | GPL-2.0-or-later with the Bootloader exception, which allows any licence for the program it packs |
| [TgCrypto](https://github.com/pyrogram/tgcrypto) (optional, not in `requirements.txt`) | faster Telegram crypto | LGPL-3.0-or-later |

## The LGPL libraries

Pyrogram and pystray are licensed under the GNU Lesser General Public License v3 or later. They are used unmodified. You may replace them with another version or a modified copy: this program's source is available under [LICENSE](LICENSE), so run it from source with your own copy of the library (`pip install -r requirements.txt`, then `python script.py`) or rebuild the `.exe` with `.\build.ps1`.
