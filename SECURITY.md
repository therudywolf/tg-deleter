# Security / Безопасность

**[English](#english) | [Русский](#русский)**

<a name="english"></a>
## English

Report security issues privately, not in a public issue: a GitHub security advisory for this repository, or e-mail itsrudywolf@gmail.com, or Telegram t.me/rudy_wolf. Say what and where (file, version) and how to reproduce. No real tokens, keys, session files, chat exports or personal data in the report.

Only the latest release gets fixes.

What the app keeps on your machine, next to the program: `api_config.json` (your `api_id` and `api_hash`, plain text), `*.session` files (a session is a login: whoever holds the file controls that Telegram account), caches, a per-account journal of bans and invites, and `tg_deleter.log` (DEBUG level: chat titles, ids, your username, local paths). Exports contain private chats. Keep that folder private, do not sync it to shared storage, do not attach any of it to an issue. If a session file leaks, end that session in Telegram (Settings, Devices). The `api_hash` identifies your app registration, not your account, but keep it out of reports and screenshots too.

The repository holds no secrets. `.gitleaks.toml` and a pre-commit hook scan every commit, a workflow scans every push, and GitHub secret scanning with push protection is on.

<a name="русский"></a>
## Русский

О проблемах безопасности пишите лично, не в открытый issue: security advisory этого репозитория, почта itsrudywolf@gmail.com или Telegram t.me/rudy_wolf. Укажите что и где (файл, версия) и как воспроизвести. Реальные токены, ключи, файлы сессий, выгрузки чатов и личные данные в сообщение не вкладывайте.

Исправления выходят только для последнего релиза.

Что приложение хранит у вас, рядом с программой: `api_config.json` (ваши `api_id` и `api_hash`, открытым текстом), файлы `*.session` (сессия — это вход: у кого файл, тот управляет аккаунтом Telegram), кэши, журнал банов и приглашений по аккаунтам и `tg_deleter.log` (уровень DEBUG: названия чатов, id, ваш username, локальные пути). Выгрузки содержат личные чаты. Держите эту папку закрытой, не синхронизируйте её в общие хранилища, ничего из неё не прикладывайте к issue. Если файл сессии утёк, завершите эту сессию в Telegram (Настройки, Устройства). `api_hash` относится к вашему приложению, а не к аккаунту, но и его не показывайте в отчётах и на скриншотах.

В репозитории нет секретов. `.gitleaks.toml` и pre-commit-хук проверяют каждый коммит, workflow проверяет каждый push, сканирование секретов GitHub с защитой при push включено.
