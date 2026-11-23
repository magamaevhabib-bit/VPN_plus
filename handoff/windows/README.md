# Передача проекта Codex на Windows

Дата подготовки: 04.11.2026. Цель — развернуть локальный P0 стенд Xray/Remnawave на ПК Windows и продолжить его сетевую проверку.

## Что сделать владельцу

1. Перенести один `vpnplus-windows-kit-2026-11-04.zip` на ПК. Sidecar `.sha256`, если он получен отдельно, можно использовать для дополнительной сверки; для запуска он не требуется.
2. Распаковать в новую папку и проверить встроенный HANDOFF-MANIFEST по [DEPLOYMENT](DEPLOYMENT.md).
3. Открыть папку в Codex и поручить начать с [единого руководства](ALL_IN_ONE.md). В нём объединены задание, архитектура, команды, приёмка, диагностика и известные ограничения. Отдельный [CODEX_TASK](CODEX_TASK.md) сохранён для быстрого копирования.

Если Codex пока не установлен/не авторизован, сначала выполнить его штатную настройку по официальной документации. В этот архив не входят агент, его учётная запись или Docker/WSL installers.

## Документы

| Файл | Назначение |
|---|---|
| [ALL_IN_ONE.md](ALL_IN_ONE.md) | Единый документ передачи; остальные документы включены в него по разделам |
| [CODEX_TASK.md](CODEX_TASK.md) | Полное задание агенту; контекст предыдущего чата не нужен |
| [DEPLOYMENT.md](DEPLOYMENT.md) | Windows/WSL setup, проверка пакета, команды запуска/остановки |
| [ACCEPTANCE.md](ACCEPTANCE.md) | Уровни готовности и конкретные доказательства |
| [TROUBLESHOOTING.md](TROUBLESHOOTING.md) | Диагностика типовых ошибок без сброса данных |
| [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md) | Формат итогового отчёта Windows-агента |

## Что уже есть в проекте

Выбраны Remnawave backend 3.4.8, Node 3.4.4 с bundled Xray v26.10.31. Есть REST adapter, адаптированный MIT invoice builder Remnashop, 15 in-process tests и Compose на 7 services. Исходная спецификация, ADR, план разработки, лицензия донора и первичные source references входят в архив.

Bootstrap создаёт локального admin и получает настоящий node certificate payload. Создание config profile/inbounds, регистрация узлов, squads/hosts и synthetic tunnel ещё предстоит реализовать. Нужны именно эти следующие шаги; один container start не закрывает задачу.

## Что подготовлено для Windows

Основной путь — WSL2 Ubuntu с Linux Docker CLI, предоставленным Docker Desktop integration. Проект размещается в Linux filesystem (`~/work/vpnplus`), чтобы Unix permissions действительно защищали локальный state/TLS. Нативный Windows Python не используется для lab scripts с `/dev/null`, Unix sockets и chmod.

Это выбор среды данного проекта. Codex поддерживает и native Windows: [официальная документация OpenAI](https://learn.chatgpt.com/docs/windows/windows-sandbox). Работа Codex с WSL описана [отдельно](https://learn.chatgpt.com/docs/windows/wsl).

## Переносимое содержимое

Внутри ZIP одна папка `vpnplus-windows-kit/`. `HANDOFF-MANIFEST.sha256` позволяет проверить файлы после распаковки. Включён исходный reference ZIP для проверки его hash, но повторно распаковывать его поверх проекта не нужно. Импорт `spec/v1.1` уже выполнен с исключением `.env` и должен сохраняться побайтно.

Runtime, сгенерированные credentials/TLS private keys, `.git`, `.venv`, caches, dumps и локальный inventory не поставляются. Новые локальные значения создаются командой `make lab-init` внутри WSL. Docker images скачиваются на ПК отдельно; это не offline-дистрибутив образов.
