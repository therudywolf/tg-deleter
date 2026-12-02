# tg-deleter

Desktop tool (formerly TG-Deleter) to find and delete your own Telegram messages across multiple accounts and to archive whole chats (text and media) to disk. Everything runs locally: API credentials and session files stay on your machine, exported chats are written to a folder you pick. Python 3.10+, Windows and Linux, AGPL-3.0-only. Current state: [docs/STATUS.md](docs/STATUS.md).

## What it does

- Multi-account: switch between Pyrogram sessions on the fly; per-account avatar, profile and scan cache.
- Scan: finds only your messages across groups, channels and private chats, with depth limits to keep the API happy.
- Deletion: ownership is re-checked right before every delete; batches of up to 100 messages per request. Delete by message, by chat, "everything except this one", or skip-scan for huge histories.
- Member management: remove a person from every chat where you have the rights, or add them to the chats you tick. Find them by `@username`, ID, phone or `t.me` link. Where your rights fall short, the app finds the admins who can remove them and links to their DMs.
- Streaming export: selected chats go to `messages.jsonl`, `messages.html`, optional `media/` and a `manifest.json` summary; large chats never need to fit in memory.
- Background mode: closing the window keeps the app running in the system tray (reopen or quit from the tray menu).
- Live control: pause or stop any scan, delete or export; FloodWait countdowns show in the status bar.
- Theming and hotkeys: Dark / Light / System; `Ctrl+S` scan, `Esc` stop, `F5` refresh cache.
- CLI mode: headless login and per-chat cleanup for scripts and Docker.

## Quick start

Requirements: Python 3.10+ and Telegram API credentials (`api_id` / `api_hash`) from <https://my.telegram.org/apps>.

| OS | What to run |
|----|-------------|
| Windows | `run.bat` |
| Linux / macOS | `python script.py` (after the manual setup below) |

`run.bat` creates a virtual environment, installs dependencies and launches the GUI. On launch open «Настройки», paste `api_id` / `api_hash`, then add an account from the left sidebar.

Manual setup:

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
cp api_config.example.json api_config.json
python script.py
```

Optional, much faster Telegram crypto (prebuilt wheel on most platforms): `pip install TgCrypto`.

## Background mode

The close button (x) does not quit: the app minimizes to the system tray and the worker stays connected, so long scans, deletions and exports keep running. Tray menu: «Открыть» restores the window, «Выход» quits. The sidebar «Выход» button also quits fully.

## Members: remove from chats, add to chats

Open «Участники» in the sidebar and find the person by `@username`, numeric ID, `+phone` or `t.me/...` link.

«Удалить из чатов». Search mode:

| Mode | What it does |
|----|-------------|
| «Общие чаты (быстро)» | asks Telegram for your chats in common with that person, walking every page |
| «Все диалоги (долго)» | starts from the common chats, then walks every remaining dialog; thorough, but slow and FloodWait-prone |

Every chat found gets a row with the person's status, your status and whether removal is possible. Chats where you can act are ticked automatically; the rest show the reason (no admin rights, target is an admin or the owner) and stay unticked, though you can tick them by hand and let Telegram decide. «Забанить, чтобы не вернулся» is on by default; untick it to kick without a ban so the person can rejoin via an invite link.

«Кто может удалить». For chats where you lack rights, the app collects their administrators (Telegram shows admin lists to plain members too) and reports people rather than chats; one admin typically covers dozens of chats. Each row opens a private chat in one click, «Копировать список» copies the list as text.

«Снять бан». Every removal and invite is written to a per-account journal, so this mode lists the bans you set and never lifted and undoes them. With nobody selected it shows every ban still standing, whose it is and when it happened. A basic group has no ban to lift; the row says so.

Whatever the mode, the confirmation lists the affected chats in full, a ban or any batch over five chats needs explicit acknowledgement, one strip shows stage, counter, elapsed time and estimate, and failures can be retried on their own with one button.

«Добавить в чаты». «Загрузить чаты» loads all your groups, supergroups and channels; filter or search by title, tick the ones you want, press «Добавить в выбранные».

Both operations run one chat at a time with a delay, honour Pause / Stop, wait out FloodWait and finish with a per-chat report, including Telegram's reason for every refusal. Adding people is subject to their privacy settings, and mass invites can get an account limited by Telegram's anti-spam.

## Export

1. Open «Экспорт» in the sidebar.
2. «Загрузить список» fetches all dialogs (no history scan needed).
3. Pick which media to download: photos, videos, files, audio/voice, stickers/GIFs, other.
4. Filter or search and tick one or more chats.
5. «Запустить бекап выбранных» and choose an output folder.

A timestamped `TG_Deleter_export_*` folder is created per run, with `messages.jsonl`, `messages.html`, optional `media/` and `manifest.json` for each chat. Exports can contain private data; do not put them in the repo root.

## CLI mode

```bash
python script.py login my_account            # interactive phone + code login
python script.py cli --chat-id -1001234567890
```

## Docker (CLI only)

```bash
docker build -t tg-deleter .
docker run -it -v $(pwd):/app tg-deleter login my_account
docker run -it -v $(pwd):/app tg-deleter cli --chat-id -1001234567890
```

The volume mount preserves session files and configs between runs.

## Build a Windows .exe

```powershell
.\build.ps1
```

The script bootstraps a venv, installs dependencies and PyInstaller, generates the app icon if needed and produces a single windowed `TGDeleter.exe` in the project root (tray support and bundled icon). Build artifacts, sessions, configs, caches and exports are gitignored.

## Project structure

```
core.py            Telegram logic: config, scan, delete, streaming export
script.py          Entry point: GUI by default, `cli` / `login` subcommands
gui.py             Thin re-export of ui.app.run_gui
ui/                CustomTkinter GUI
  app.py           Main window, queue dispatch, tray / background mode
  worker.py        Background asyncio + Pyrogram thread
  tray.py          System-tray icon (pystray)
  *_frame.py       Screens: chats, posts, export, members, settings, sidebar
  admins_dialog.py Who-can-remove window with one-click links to their DMs
  confirm_dialog.py Confirmation that lists the affected chats
  progress_strip.py Stage, counter, elapsed time and estimate in one strip
assets/            App icon + generator (make_icon.py)
tests/             pytest suite: core logic + GUI (conftest.py isolates the data dir)
```

## Checks

```bash
pip install -e ".[dev]"
pytest
```

The suite covers `core.py` logic plus the GUI: the «Участники» screen and the main window's worker-message dispatch. GUI tests need `customtkinter` and a display; without either they skip themselves. Nothing in the suite writes to the working tree: `tests/conftest.py` points the app's data directory at a temporary folder. The workflow in `.github/workflows` runs the suite on Python 3.10 and 3.13 under `xvfb-run`; Actions are not paid for private repos, so run it locally.

## Not in git

Credentials, session databases, caches and exports stay local and are gitignored. Never attach them to issues or PRs. If an API hash or `.session` file is ever exposed, rotate it. See [SECURITY.md](SECURITY.md).

## Licence

[AGPL-3.0-only](LICENSE), 2024-2026 TG Deleter contributors. Contributions: [CONTRIBUTING.md](CONTRIBUTING.md); by contributing you agree your work is licensed under AGPL-3.0-only.
