# tg-deleter

**English** · [Русский](README.ru.md)

[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20Noncommercial%201.0.0-orange)](LICENSE)
[![Release](https://img.shields.io/github/v/release/therudywolf/tg-deleter?include_prereleases)](https://github.com/therudywolf/tg-deleter/releases)
[![Tests](https://github.com/therudywolf/tg-deleter/actions/workflows/tests.yml/badge.svg)](https://github.com/therudywolf/tg-deleter/actions/workflows/tests.yml)

Desktop app for your own Telegram accounts: deletes your messages, removes a person from the chats you share with them, saves chats to disk. Python, CustomTkinter and Pyrogram; the interface is in Russian. A terminal mode handles one chat. Everything runs on your PC and talks to Telegram only. Not affiliated with Telegram. Source-available under the PolyForm Noncommercial License: free for noncommercial use, not open source.

## What it does

- **Accounts.** Several Pyrogram sessions in one window, switched from the sidebar. Each account has its own profile, scan cache and ban journal. Login is phone, code, then the 2FA password if one is set.
- **Scan.** Lists the chats (groups, channels, private) where you wrote something. In groups and private chats Telegram itself picks out your messages (a search filtered by sender), so one is found however deep in the history it lies, under any number of other people's messages, and a chat where you wrote nothing costs one request. By default the newest 10 of your messages per chat are kept; the other options are 50 and all. Posts in broadcast channels have no sender, so channels are still read from the history, newest first. Only chats in your dialog list are scanned: a group you left is not there, join it again to clean it. A scan result can be saved as CSV or JSON. Numbers: [Checks](#checks).
- **Delete.** Selected messages, everything in the open chat, everything in all other scanned chats (the open one stays), or a no-scan run. No-scan takes your messages from Telegram 100 at a time and deletes them in batches of 100; a stopped run continues when you start it again. You can filter by text and by a `YYYY-MM-DD` date range. Deleting from a scan goes in batches of up to 100 messages per request; before each batch the app fetches those messages again and drops any that are not provably yours. No-scan checks the author of every message in the search result.
- **Members.** Find a person by `@username`, numeric ID, `+phone` or `t.me` link, then:
  - remove them from the chats you share, with or without a ban. Quick search asks Telegram for the common chats and pages through all of them; the full search also walks every dialog;
  - for chats where you lack the rights, list the admins who have them; one click opens a DM with each;
  - undo the bans you set, from a per-account journal (`member_actions_<session>.jsonl`);
  - add them to the groups and channels you tick.

  Every run shows the affected chats first. A ban, or more than 5 chats, needs a tick in the confirmation. Failed chats can be retried on their own.
- **Export.** Selected chats are written to disk as they are read, so a large chat never has to fit in memory. Each run makes a `TG_Deleter_export_<session>_<time>/` folder with one `manifest.json` and, per chat, `messages.jsonl`, `messages.html` (newest first) and `media/`. Media is optional, by kind: photos, videos, files, audio/voice, stickers/GIF, other. 1 to 6 chats run in parallel (default 2).
- **Control.** Pause and Stop work in every long run; FloodWait waits are shown in the status bar. `Ctrl+S` starts a scan, `Esc` stops, `F5` refreshes the cache. Theme: Dark, Light or System.
- **Tray.** The close button hides the window to the system tray and keeps the worker connected. «Выход» in the tray menu or in the sidebar quits. Without a tray backend, the close button quits.
- **CLI.** `login <session>` and a terminal menu for one chat: scan, delete by ID, delete all, delete without a scan.

## What is not here

- **No keys.** The repo and the `.exe` carry no `api_id` or `api_hash`. You create your own app at <https://my.telegram.org/apps> and enter the values on first start. They go to `api_config.json` next to the program, in plain text.
- **No telemetry.** The code makes no network calls except Pyrogram's connection to Telegram. A `t.me` link is handed to your browser or Telegram client.
- **Nothing local in git.** The app writes these next to itself, and all of them are in `.gitignore`: `api_config.json`, `config.json`, `accounts_profiles.json`, `*.session`, `scan_cache_<session>.json`, `window_state.json`, `member_actions_<session>.jsonl`, `temp/`, `tg_deleter.log` with its rotated copies (DEBUG level: chat titles, ids, your username, local paths), and the export folders.

A `.session` file is a login: whoever has it controls the account. If one leaks, end that session in Telegram (Settings, Devices). More in [SECURITY.md](SECURITY.md).

## Use with care

Deleted messages cannot be restored. Telegram may limit an account that invites people in bulk, and adding a person works only if their privacy settings allow it. The «Участники» screen asks for confirmation and spaces its requests (at least 0.5 s between removals, 1 s between invites), but the account stays your responsibility. Follow Telegram's [API Terms of Service](https://core.telegram.org/api/terms).

## Quick start

Needs Python 3.10 or newer and an `api_id` / `api_hash` pair. Written and used on Windows. The test suite also passes on Linux (Ubuntu in CI, a Debian container under xvfb); nothing else was tried by hand there.

```powershell
git clone https://github.com/therudywolf/tg-deleter.git
cd tg-deleter
.\run.bat
```

`run.bat` creates `venv\`, installs `requirements.txt` and starts the GUI. On first start open «Настройки», enter `api_id` and `api_hash`, press «Сохранить», then add an account in the sidebar.

Other systems, or by hand:

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python script.py
```

Optional, faster Telegram crypto: `pip install TgCrypto`.

### Windows .exe

```powershell
.\build.ps1
```

Creates `venv\`, installs the requirements and PyInstaller, and writes a single windowed `TGDeleter.exe` (about 24 MB, icon and tray included) to the project root. Release builds are attached to [Releases](https://github.com/therudywolf/tg-deleter/releases) with a SHA-256 sum. The `.exe` is not code-signed, so SmartScreen or an antivirus may warn. It keeps its config, sessions and log in its own folder: put it somewhere you can write, not in `Program Files`.

### CLI and Docker

```bash
python script.py login my_account            # phone and code in the terminal
python script.py cli --chat-id -1001234567890
```

The CLI reads `api_config.json`; create it first: `cp api_config.example.json api_config.json` and fill in `api_id` and `api_hash`. The same two commands run in Docker (CLI only). The image holds code and dependencies, no data; the repo folder is mounted over `/app`, so `api_config.json` and the sessions survive between runs:

```bash
docker build -t tg-deleter .
docker run -it -v "$(pwd):/app" tg-deleter login my_account
docker run -it -v "$(pwd):/app" tg-deleter cli --chat-id -1001234567890
```

## Repository layout

```
core.py            Telegram logic: config, scan, delete, members, export
script.py          Entry point: GUI by default, `cli` and `login` subcommands
gui.py             Re-export of ui.app.run_gui
ui/                CustomTkinter interface
  app.py           Main window, queue dispatch, tray and background mode
  worker.py        Background asyncio + Pyrogram thread
  *_frame.py       Screens: chats, messages, export, members, settings, sidebar
  *_dialog.py      Login, confirmation, "who can remove"
  progress_strip.py  One strip for stage, counter, time and estimate
assets/            App icon and its generator (make_icon.py)
tests/             pytest suite; conftest.py points the app's data folder at a temp dir
build.ps1, build_exe.py   Windows .exe build (PyInstaller)
run.bat            Windows launcher
```

## Checks

```bash
pip install -e ".[dev]"
ruff check .
pytest        # 350 tests, about 1 to 2 minutes
python -m tests.bench_big_history     # before/after of the scan on a fake Telegram
```

The benchmark counts requests exactly and models the time at 0.35 s per request; it is not a measurement of the real Telegram. On 12 chats, four of them with 10,000 messages and 3 old messages of yours, the default scan finds 12 chats in 11 s (the old history walk: 6 chats in 33 s). With unlimited depth it takes 24 requests instead of 474. Deleting 1,000 messages in a 10,000-message chat with the no-scan mode takes 21 requests instead of 1,100. The search filter itself has not yet been run against a live account.

GUI tests share one Tk window and skip themselves without `customtkinter` or a display. The suite writes nothing into the working tree. [The workflow](.github/workflows/tests.yml) runs `ruff` and `pytest` on Python 3.10 and 3.13 under `xvfb-run`; a second workflow runs `gitleaks` on pushes to `main` and on pull requests. Changes: [CHANGELOG.md](CHANGELOG.md).

## Licence

[PolyForm Noncommercial License 1.0.0](LICENSE). The source is available, but this is not an open-source licence.

In plain words:

- You may run, read, change, fork and share it for any noncommercial purpose: personal use, study, hobby projects, research, and use by charities, schools, public research bodies and government institutions.
- Keep the licence text and the notice from [NOTICE](NOTICE) with every copy and with the changes you share: `Required Notice: Copyright (c) 2026 Rudy Wolf (https://github.com/therudywolf)`.
- Commercial use needs the author's written permission: selling it, putting it into a paid product or service, using it for a company's business.

[LICENSE](LICENSE) is the text that counts; this summary is not legal advice. Third-party components keep their own licences: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Contributions: [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).
