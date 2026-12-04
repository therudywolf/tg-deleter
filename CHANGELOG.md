# Changelog

All notable changes to TG Deleter are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.9.0-beta.2] — 2026-12-04

Layout and wording fixes found while taking screenshots of the real window, and a rebuilt `.exe` that no longer
carries the path of its build folder.

### Fixed
- **Sidebar buttons disappeared in a window shorter than about 1170 px.** «Сбросить кэш», «Выйти из аккаунта»,
  «Удалить аккаунт» and «Выход» were squeezed out by a spacer packed before them. The sidebar column is now a grid:
  the bottom buttons always keep their place, the account list gives way first, and in a low window the avatar,
  username and phone fold away
- **«Чаты»: the row of action buttons was clipped** («Выбрать видимые» lost its left edge). It is now two rows:
  scan controls on top, selection and export below. «Открыть» and «Удалить в выбранных чатах» share one row so the
  list keeps more height. The scope hint wraps to the width of its block
- **Export: the progress bar and status line overlapped the last list row.** They now sit under the list
- **The disabled accent buttons («Сканировать», «Найти чаты», «Найти», «Загрузить чаты», «Показать баны», «Загрузить
  список») were unreadable**: grey text on bright blue. A disabled one now gets a muted background and readable text
  (`set_accent_enabled` in `ui/widgets.py`). During an export «Загрузить список» keeps its label and is simply disabled
  (it used to be renamed «Экспорт»)
- **Light theme: most buttons were unreadable** (light text on grey, 1.3-2.2:1). Button colours are now named
  (light, dark) pairs in `ui/theme.py`; light members were changed, dark ones are the old values. `tests/test_ui_contrast.py`
  checks every button on every screen in both themes (4.5:1 enabled, 3:1 disabled). The blue accent button with its
  light text stays at about 2:1 by design, and the test pins that value
- **Dark theme, imperceptible nudges** to meet the same limits: disabled grey text on grey buttons a bit lighter,
  «Пауза» disabled text light blue, text on «Удалить»/«Сбросить настройки» marginally lighter
- **Sidebar account list took a fixed chunk of height**, so at 1280x800 the profile was squeezed out. It now takes only
  the height its rows need, scrolls beyond the available space, and the profile stays visible at 1280x800 with
  up to two accounts; labels and section buttons are a little more compact
- **Table headers on «Участники» and «Экспорт» were ~17 px to the right of their columns.** The header now leaves room
  for the scrollbar
- **Confirmation dialogs cut off the note at the right** in a narrow window; the text now wraps to the dialog width
- **Placeholders in entry fields never appeared** («Название чата...», «Подстрока в превью сообщения...», the
  login and settings fields): customtkinter hides a placeholder when the field has a `textvariable`, and all of
  them do. `ui/widgets.py` draws the hint itself and leaves the variable alone
- Minimum window size is 1180x680 (was 720x500, where several screens were cut off); the default window is
  1280x800 (was 960x600)

### Changed
- Russian plurals instead of «чат(ов)»: «4 чата», «1 сообщение», «в 3 чатах» (`ui/plural.py`). In confirmations
  the question comes first and the person is on a line of their own, so no case form of the name is needed
- One word for one feature: the export controls say «Экспорт» (was «Бекап»): «Экспорт медиа», «Экспортировать
  выбранные», «Экспорт: чаты 1/4, …» in the status line
- «Аудио/voice» is now «Аудио и голосовые»

### Security
- **The `.exe` of 0.9.0-beta.1 carried the path of the folder it was built in.** `build_exe.py` added the whole
  `customtkinter` package folder as data, `__pycache__` included, and each of those 43 `.pyc` files holds the
  absolute path of the build folder (a temporary folder inside the Windows user profile). No keys, sessions or chat
  data were in the file. The build now takes only the data files of customtkinter (`--collect-data`): the same 10
  theme, font and icon files, no `.pyc`
- New `tools/check_exe.py` unpacks every entry of the built `.exe` and every module of its PYZ and looks for the
  home folder, the project folder, bundled `.pyc` files and absolute file names. `build_exe.py` runs it after each
  build and fails if anything is found. The check before the first release searched the raw bytes and the PYZ
  only, so it missed the compressed data entries

### Documentation
- README is in Russian by default (`README.md`); the English one is `README.en.md` (it was `README.md` in English
  plus `README.ru.md`). Both start with the download steps and screenshots
- New guide to every mode, the terminal, Docker and your own `.exe`: `docs/GUIDE.md` and `docs/GUIDE.en.md`
- Screenshots in `docs/img/` are taken from the real window by `tools/make_screenshots.py` on invented accounts
  and chats

## [0.9.0-beta.1] — 2026-12-03

First public release. The code below was finished on 2026-08-21; the Security and Documentation
entries are release preparation.

### Added
- **Участники screen**: find a person by `@username`, numeric ID, phone, or `t.me`
  link, then act on their chat membership in bulk
- **Remove from all chats**: discovers every chat you share with that person —
  fast via Telegram's common-chats list, or a full dialog sweep — checks your
  admin rights in each, and kicks or bans them from the ones you tick. Rows that
  you cannot act on (no admin rights, target is an admin or the owner) are
  labelled with the reason and left unchecked
- **Add to selected chats**: loads all your groups, supergroups, and channels with
  checkboxes and title search, then invites the person into everything you tick
- **«Кто может удалить»**: for the chats where your own rights fall short, the
  app collects those chats' administrators — Telegram shows admin lists to plain
  members too — and reports *people*, not chats: one admin usually covers dozens
  of chats. Each row opens a private chat with that person in one click, and the
  whole list copies to the clipboard as text ready to paste into a message
- **«Снять бан»**: every member operation is journalled per account, and the
  third mode replays that journal to show the bans you set and never lifted —
  tick and undo. Basic groups say plainly that there is no ban to lift there
- **Retry what failed**: after a run, a button appears offering exactly the
  chats that did not go through, with the same options as the original attempt
- **One progress strip** replaces the spinner and the second bar: stage,
  counter, elapsed time and a linear estimate of what is left, switching from
  indeterminate to a real bar the moment a total is known
- **Confirmations that show the work**: the dialog lists every affected chat,
  and a ban — or any batch over five chats — only proceeds after an explicit
  acknowledgement
- Per-chat result reporting for both operations: successes and Telegram's refusal
  reasons (privacy settings, missing rights, member limits) in plain Russian,
  mirrored into the log panel
- Pause / Stop, FloodWait countdowns, and inter-chat delays on member operations,
  matching the scan and export screens
- Tooltips on the search-scope selector, the ban checkbox, and every chat row
  (the row tip spells out both sides' status)
- 167 new tests: core coverage for user-query parsing, error descriptions, rights
  detection, ban vs. kick semantics and per-chat failure isolation, plus the
  project's first GUI tests — the Участники screen and the main window's worker
  message dispatch (233 tests total, up from 66)
- `tests/conftest.py` redirects `core.get_project_root` to a temporary directory
  for the whole run, so tests can no longer drop `api_config.json` or caches into
  the working tree, and hosts the single shared Tk window the GUI tests reuse
- The worker's request/response protocol is covered end to end (4% → 65%): a
  static contract test asserts every `request_queue.put` name has a branch, and
  a live harness drives each branch against a fake Telegram client
- `ruff` runs in CI ahead of the tests
- CI installs customtkinter and runs the suite under `xvfb-run`, so the GUI tests
  execute on Linux too; they skip themselves when no display is available
- Tests for the server-side scan and the no-scan deletion on a fake Telegram that counts requests the way the API
  does (`tests/fake_telegram.py`, `tests/test_scan_search.py`, 21 tests, among them "own messages under 10,000
  foreign ones"), and a before/after benchmark, `python -m tests.bench_big_history`

### Fixed
- Sidebar account avatars never loaded: the worker called `get_profile_photos`,
  which Pyrogram 2.x renamed to `get_chat_photos` *and* turned into an async
  generator. The resulting `AttributeError` was swallowed by a blanket
  `except Exception`, leaving only a DEBUG line. Fixed the call, and
  `AttributeError`/`TypeError` now log at exception level so the next API move
  is loud instead of silent
- Added a contract test asserting the Pyrogram `Client` methods the worker calls
  by name still exist, so a future rename fails in CI
- Chat rows no longer overflow the status column into the type column; long
  titles and statuses are ellipsised with the full text in a tooltip
- Column headers line up with the values under them
- **Chat search hung with no output.** Every worker operation first awaited
  `ensure_channels_ready()`, a full `get_dialogs()` sweep that populated
  `state.channel_ids` — a set nothing has read since the ownership check was
  rewritten. On a busy account that is minutes of silence before the first
  scan, delete, export, or member search of a session. The dead prefetch is
  gone from the worker (`fetch_and_set_my_channels` stays for the CLI)
- **Chat ids past 2^31 were classified as "unknown".** `pyrogram.utils.get_peer_type`
  still bounds basic groups by the 32-bit `MIN_CHAT_ID` and raises `ValueError`
  on the larger ids Telegram now hands out, so a basic group with an id like
  `-4123456789` fell through every type check. Peer kind is now derived from
  Telegram's own `-100…` encoding instead. This also means a plain kick from a
  modern supergroup actually lifts the ban afterwards, rather than silently
  leaving the person banned
- **Removal is now offered in basic groups where you invited the person.**
  Telegram lets any member of a regular group remove whoever they brought in,
  and reports `inviter_id` for exactly that reason; the screen marks such rows
  «вы пригласили» and ticks them. (Supergroups have no such rule — Telegram does
  not even expose who invited a plain member there.)
- Admins of basic groups are no longer read as having no rights: Pyrogram parses
  them without a `ChatPrivileges` object, which `can_restrict_members` took as a
  "no"
- **Common chats are no longer capped at 100.** Pyrogram asks `getCommonChats`
  for a single page and never turns it, so anyone sharing more than a hundred
  chats was silently truncated. The list is now walked page by page (verified
  live: a five-per-page walk returns the same set as the library's single call),
  with a page cap and a fallback to the old path if the raw call ever fails
- The full sweep starts from the common chats instead of re-checking them:
  the likely hits show up in the first seconds
- The member search now reports its stage before it hits the network
  («Спрашиваю Telegram про общие чаты…» → «Общих чатов: N. Проверяю права…»),
  so the screen is never silently busy, and says so when Telegram's
  common-chats page caps out at 100 and the full sweep is needed instead
- **The scan missed your messages in big chats.** At the default depth it read only the newest
  `max(100, 15 × depth)` = 150 messages of each chat and filtered them on the client, so a message of yours older
  than that, say under 10,000 messages of other people, was never found and the chat did not show up at all. With
  unlimited depth it read the whole history instead (about 100 requests per 10,000 messages) and then waited 2 s
  after every dialog. Groups, supergroups and private chats are now asked through Telegram's own search filtered
  by sender (`search_messages(from_user="me")`): a message is found at any depth, a chat where you wrote nothing
  costs one request, and "newest 10" now means the newest 10 of yours. Broadcast channels (their posts have no
  sender) and any chat where the search is refused are still read from the history, as before
- **"Без скана" was slow in big chats.** It read the whole history and deleted one message per request, pausing
  after each. It now takes your messages from the search 100 at a time and deletes them in batches of 100.
  FloodWait is waited out, messages that cannot be deleted are stepped over instead of retried forever, and a
  stopped or interrupted run continues when started again, because what is deleted no longer shows up in the search
- Measured on a fake Telegram at 0.35 s per request (request counts are exact, times are modelled). Twelve chats,
  four of them with 10,000 messages and 3 old messages of yours: the default scan finds 12 chats in 11 s instead
  of 6 chats in 33 s; unlimited depth takes 24 requests instead of 474 (14 s instead of 3.2 min); deleting 1,000
  messages in a 10,000-message chat takes 21 requests instead of 1,100 (9 s instead of 9.8 min). Not yet run against
  a live account

### Changed
- Version aligned to `0.9.0-beta.1` across `VERSION`, `core.py`, `ui/__init__.py`, and `pyproject.toml`
- The pause between chats in a scan that goes through the search is `max(delay between deletions, 0.4 s)`. The
  "delay between chats" setting still applies to channels, to chats read from the history and to deletion across
  several chats
- The scan screen says that only chats from the dialog list are scanned and that groups you left are not
- `pytest-asyncio` loop scope is set in `pyproject.toml` (drops its deprecation warning); the build
  requires `setuptools>=77`, which the SPDX `license` string needs
- Project URLs and package description follow the repository name `tg-deleter`
- **Licence: PolyForm Noncommercial 1.0.0** instead of AGPL-3.0-only (source-available, noncommercial use only).
  `LICENSE` holds the text, `NOTICE` the Required Notice, `THIRD_PARTY_NOTICES.md` lists the bundled components;
  source headers and `pyproject.toml` follow
- Workflows use current action versions (Node 20 is gone from GitHub runners); the secret-scan
  workflow needs `pull-requests: read` and pins gitleaks 8.30.1

### Security
- Test fixtures, comments and the CLI prompt use synthetic names, chat titles and ids only
- `.gitignore` also covers rotated log files (`tg_deleter.log.1` to `.3`, which hold chat titles and
  ids), `*.exe` and the export file names; `.dockerignore` covers the ban and invite journal and logs
- `.gitleaks.toml` adds rules for a Telegram `api_hash` and for session strings, and has no allowlist
- `SECURITY.md` in English and Russian: private reporting and what the app stores on disk

### Documentation
- README in English and Russian (`README.ru.md`), each statement checked against the code
- `docs/STATUS.md` with the pre-publication checklist
- CONTRIBUTING: pre-commit setup and the privacy rule for fixtures

## [0.8.0-beta.1] — 2026-05-29

### Added
- **Background mode**: closing the window now minimizes TG Deleter to the system
  tray (pystray) and keeps the worker connected; restore or quit from the tray
  menu, or quit fully from the sidebar
- Branded app icon (`assets/`) embedded in the window, taskbar, and `.exe`, with a
  reproducible generator (`assets/make_icon.py`)
- Auto-builder: `build.ps1` bootstraps a venv, installs dependencies + PyInstaller,
  and produces a single windowed `TGDeleter.exe` with the icon and tray bundled
- Persistent rotating file logging (`tg_deleter.log`, 5 MB × 3) wired up at GUI
  startup — previously the rotating handler existed but was never enabled, so the
  windowed `.exe` produced no diagnostics
- Continuous-integration workflow running the test suite on Python 3.10 and 3.13
- Unit tests for chat-type classification (incl. bots), media-export gating, and
  enum rendering in exported text (64 tests total)

### Fixed
- Capped chat message-list rendering to keep the UI responsive on very large histories
- Login dialog disconnects a stale client before retrying, preventing session-file locks
- Cancelled export tasks are awaited after Stop, removing pending-task warnings
- Added an inter-delete delay in the per-message fallback path to reduce cascading FloodWait
- Bounded the per-cycle GUI event drain so fast scans no longer stall the window
- Saved appearance theme is now applied on startup, not only within the session
- Worker reconnect uses exponential backoff (5→60 s) instead of a fixed 5 s retry
- Sidebar connection indicator clears when the worker loses its session
- Window geometry is validated against the current screen before being restored
- Bot chats are now reachable under the "Личка" section filter

### Changed
- Version aligned to `0.8.0-beta.1` across `VERSION`, `core.py`, `ui/__init__.py`, and `pyproject.toml`
- README rewritten in the active RudyWolf project style; added `pystray` runtime dependency
- `TgCrypto` offered as an optional `performance` extra for faster Telegram crypto

### Removed
- Dead `export_media_types_filter` config key and the stale `FINAL_STATUS.txt` artifact
- Unused `ui/navigator.py` module (navigation is handled directly in `ui/app.py`)
- Stray debug output dumps (`cli_*.txt`, `gui_*.txt`) from the working tree

## [0.7.0-beta.1] — 2026-05-12

### Added
- Parallel streaming export for selected chats/channels with per-chat message limits
- Per-account export folders with `messages.jsonl`, `messages.html`, optional media, and `manifest.json`
- Dedicated exporter mode in the sidebar without requiring message history scan
- Per-run media type selection for backups (photos, videos, files, audio/voice, stickers/GIFs, other attachments)
- Determinate backup progress indicators
- Export settings persistence (parallel chat count, media download toggle)
- Connection status indicator in sidebar
- 24-hour avatar cache for Pyrogram 2.x compatibility
- Hotkey support (`Ctrl+S` scan, `Escape` stop, `F5` refresh cache)
- Window geometry persistence
- Log rotation (1000 lines) with dedicated `ui/logging_config.py`
- 47 comprehensive unit tests for `core.py`
- `pyproject.toml` with `[project.scripts]` entry point
- AGPL-3.0-only license headers in all source files
- `.gitattributes` for consistent line endings across platforms
- Live progress indicators with FloodWait countdown in status bar

### Changed
- **Core refactoring**: Thread-safe `AppState` replaces module-level globals; batch deletion (100 msgs/request)
- **Worker separation**: Extracted to `ui/worker.py` with typed dataclass messages (`ui/messages.py`)
- **Config system**: Read-only config view via `MappingProxyType` for safer access patterns
- **UI dispatch**: Message dispatch table in `_check_queue` for cleaner event handling
- **Search debounce**: Increased to 300 ms for improved performance
- **Phone validation**: Enforces 7-15 digit format
- **Avatar rendering**: Now loads through Pillow for better compatibility
- **Type annotations**: Full type hints across all modules for better IDE support

### Fixed
- Fixed avatar download for Pyrogram 2.x (`get_profile_photos` API changes)
- Fixed `--login` creating two redundant Pyrogram clients
- Fixed fire-and-forget avatar task leaking unhandled exceptions
- Fixed O(N²) performance in `remove_deleted_ids` (list → set)
- Fixed tooltip `after`-callback leak on rapid hover
- Fixed worker spamming "session not authorized" every 2 seconds
- Fixed double client disconnect in `LoginDialog`
- Fixed UI flicker from unnecessary `pack` / `pack_forget` at init
- Fixed account identity leakage between switched accounts
- Fixed scan cache reads/writes to use explicit session keys
- Fixed mass-delete operations cancellable by account switch/close

### Security
- No hardcoded credentials in source code; all API keys loaded from config files
- Session files and API configs properly excluded via `.gitignore`
- Improved path traversal protection in session name validation

### Documentation
- Enhanced README with Docker examples, privacy policy, and development setup
- Added CONTRIBUTING.md with privacy rules and development guidelines
- Added SECURITY.md for responsible disclosure procedures
- Added RELEASE_NOTES.md and CHANGELOG.md for version history
- Added comprehensive inline documentation with docstrings
- Added type hints for better code discoverability

## [0.1.0] — Initial Release

### Added
- Multi-account support with Pyrogram session switching
- Smart chat scan with filters (groups, channels, private chats)
- Selective message deletion with batch API calls
- Parallel export to JSON and HTML formats
- Dark/Light/System theming via CustomTkinter
- CLI mode for headless operations
- Docker support for containerized deployments
- Windows executable build support via PyInstaller

---

**Security Notice**: If you committed a real Telegram session file, `api_hash` or personal data to a fork of this repository, end the session in Telegram (Settings, Devices) and report it as described in [SECURITY.md](SECURITY.md).
