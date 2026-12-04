# TG Deleter

[Русский](README.md) · **English**

[![Release](https://img.shields.io/github/v/release/therudywolf/tg-deleter?include_prereleases)](https://github.com/therudywolf/tg-deleter/releases/latest)
[![Tests](https://github.com/therudywolf/tg-deleter/actions/workflows/tests.yml/badge.svg)](https://github.com/therudywolf/tg-deleter/actions/workflows/tests.yml)
[![License: PolyForm Noncommercial 1.0.0](https://img.shields.io/badge/license-PolyForm%20NC%201.0.0-orange)](LICENSE)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4)

A Windows app for your own Telegram accounts: it deletes your messages, removes a person from the chats you share, and saves chats to disk. It runs on your PC and talks only to Telegram. The interface is in Russian.

![Main window: the chats where the scan found your messages](docs/img/main.png)

## Download

1. Download [`TGDeleter.exe`](https://github.com/therudywolf/tg-deleter/releases/latest/download/TGDeleter.exe): one file, about 24 MB, nothing to install. Put it in a folder you can write to: the program keeps its config, sessions and log next to itself.
2. Create your own app at <https://my.telegram.org/apps> and copy its `api_id` and `api_hash`. The program has no keys of its own.
3. Start it, open «Настройки» (Settings), paste both values and press «Сохранить» (Save). Then add an account in the sidebar: phone, code, and the 2FA password if you have one.

The file is not code-signed, so SmartScreen or an antivirus may warn; the SHA-256 sum is next to it in the [release](https://github.com/therudywolf/tg-deleter/releases/latest). This is a beta: the new scan was tested against a fake Telegram client, not yet against a live account.

## What it does

- **Scan.** Finds the chats where you wrote something, however deep: in groups and private chats Telegram's own search picks out your messages by sender, so they are found under thousands of other people's.
- **Delete.** Selected messages, a whole chat, every scanned chat, or straight away without a scan. Filters by text and by date. Before each batch the program checks again that the messages are yours.
- **Members.** Finds a person and removes them from every chat you share, with or without a ban; lifts your bans; adds them to the chats you tick. Where you lack the rights, it lists the admins who have them.
- **Export.** Chats are written to disk as they are read: `messages.jsonl`, `messages.html` and `media/`, several chats in parallel.
- **Several accounts** in one window, each with its own cache and ban journal.
- **Pause and Stop** in every long run, a FloodWait countdown, tray mode, dark and light themes.
- **Terminal.** One chat can be cleaned from the command line, in Docker too.

| Messages of a chat | Members |
|---|---|
| ![An open chat: your messages, text search, date range and the delete buttons](docs/img/messages.png) | ![The «Участники» screen: the chats shared with a person and what can be done in each](docs/img/members.png) |
| **Export** | **Confirmation** |
| ![The export screen: chosen chats, media kinds, a run in progress](docs/img/export.png) | ![Confirmation with the list of chats the run will touch](docs/img/confirm.png) |

Before every run that deletes or bans, the program shows the list of chats it will touch. The accounts and chats in the pictures are invented. Each mode in detail: [docs/GUIDE.en.md](docs/GUIDE.en.md).

## What is not here

- **Keys.** The repository and the `.exe` carry no `api_id` or `api_hash`. You enter your own; they are saved to `api_config.json` next to the program, in plain text.
- **Telemetry.** The program talks only to Telegram. A `t.me` link is handed to your browser or Telegram client.
- **Your data in git.** Everything the program writes next to itself is listed in `.gitignore`; the file list is in [SECURITY.md](SECURITY.md).

A `.session` file is a login: whoever has it controls the account. If one leaks, end that session in Telegram (Settings, Devices).

## Use with care

Deleted messages cannot be restored. Telegram may limit an account that invites people in bulk, and a person can be added only if their privacy settings allow it. The program asks for confirmation and spaces its requests, but the account stays your responsibility. Follow Telegram's [API Terms of Service](https://core.telegram.org/api/terms). The project is not affiliated with Telegram.

## Run from source

Needs Python 3.10 or newer.

```powershell
git clone https://github.com/therudywolf/tg-deleter.git
cd tg-deleter
.\run.bat
```

`run.bat` creates `venv\`, installs the requirements and opens the window. `.\build.ps1` builds your own `.exe`. Running by hand, the terminal mode and Docker are in the [guide](docs/GUIDE.en.md#terminal-and-docker).

## Checks

```bash
pip install -e ".[dev]"
ruff check .
pytest
```

The tests run against a fake Telegram client. CI runs `ruff` and `pytest` on Python 3.10 and 3.13 and scans for secrets with `gitleaks`. What was checked by hand, and the scan measurements: [docs/STATUS.md](docs/STATUS.md) (in Russian). Changes: [CHANGELOG.md](CHANGELOG.md).

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE). The source is available, but this is not open source.

- You may run, read, change, fork and share it for noncommercial purposes, keeping the licence text and the line from [NOTICE](NOTICE).
- Only with the author's written permission: selling it, putting it into a paid product or service, using it for a company's business.

[LICENSE](LICENSE) is the text that counts; the summary above is not legal advice. Third-party components: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Contributions: [CONTRIBUTING.md](CONTRIBUTING.md). Security: [SECURITY.md](SECURITY.md).
