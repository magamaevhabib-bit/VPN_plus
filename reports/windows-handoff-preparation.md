# Подготовка передачи на Windows — 04.11.2026

Подготовлены инструкции владельцу и задание Windows-агенту Codex, deployment runbook, матрица уровней готовности, troubleshooting и шаблон отчёта. Основной execution path — WSL2 Ubuntu + Docker Desktop Linux containers. Нативный Windows-путь lab.py с npipe, Windows ACL и отсутствующим /dev/null не заявляется поддержанным.

Исходный код платформы не менялся ради снятия security guards; добавлены только curated ZIP builder, verifier, .gitattributes и ссылки на handoff. Reference/spec hashes сохраняются. В ZIP исключены runtime/TLS private keys/state, .git/.venv/caches, .env/secrets, dumps и local inventory. Оригинальный reference ZIP включён как opaque provenance artifact для source hash check, без повторного раскрытия его содержимого.

## Проверки подготовки

- Make check: PASS — source hashes, 20 JSON, 43 приёмочных ID, guards и 110 local links.
- Make test: 15 PASS in-process; тесты не запускали настоящие API/VPN.
- Make lab-config: PASS — Compose parsed без старта контейнеров.
- Python syntax: PASS (`compileall` для scripts/backend/tests).
- Сборка curated ZIP/CRC: PASS; точный состав текущей сборки записан во встроенном transfer manifest.
- Распакованная временная копия: verify_handoff, make check, make test и lab-config прошли.
- Изменение README распакованной копии обнаружено manifest verifier; SHA-256 sidecar совпал.
- Проверка списка entries: runtime/state/keys/.env/.git/.venv/caches/dumps отсутствуют. Reference ZIP включён только как непрозрачный исходный artifact, не как извлечённые runtime файлы.
- Фактический Windows/WSL/Docker запуск: не выполнялся; Windows-ПК не подключён к этой сессии.

Все проверки подготовки выполнены на Mac. Готовность пакета передачи не равна INFRA_READY или VPN_SMOKE_PASSED на Windows. Встроенный manifest следует проверить до правок на целевом ПК; после новых правок несовпадение source hash ожидаемо и должно быть объяснено.

## Единый комплект для Google Drive

По запросу владельца документы объединены в handoff/windows/ALL_IN_ONE.md. Он включается вместе с исходниками в один ZIP. Внешний sidecar checksum теперь необязателен: transfer manifest находится внутри. Достаточность относится к передаче задания агенту; готового автоматического wiring и production функций в пакете не заявляется. На целевом ПК дополнительно нужны WSL2/Docker и загрузка образов.

## Первичные источники

Проверены 04.11.2026: [Microsoft WSL install](https://learn.microsoft.com/en-us/windows/wsl/install), [Docker Desktop Windows](https://docs.docker.com/desktop/setup/install/windows-install/), [Docker WSL integration](https://docs.docker.com/desktop/features/wsl/), [Docker WSL filesystem practices](https://docs.docker.com/desktop/features/wsl/best-practices/), [OpenAI Windows sandbox](https://learn.chatgpt.com/docs/windows/windows-sandbox), [OpenAI WSL](https://learn.chatgpt.com/docs/windows/wsl).

Для части про Codex использован навык OpenAI Docs; публичные страницы OpenAI были найдены и открыты. Локальный SearXNG не был доступен, использован поиск по официальному домену; страницы Microsoft/Docker открывались напрямую.
