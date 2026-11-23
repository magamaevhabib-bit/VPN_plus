# Инфраструктура

Основная сборка P0: [compose.lab.json](compose.lab.json), отдельные billing PG и Remnawave PG/Valkey/API, HTTPS edge и два gated Node со встроенным Xray. Команды и ограничения: [LOCAL_LAB](../docs/LOCAL_LAB.md). Контейнерный runtime пока недоступен, запущенный VPN не подтверждён.

Исходный [compose.local.json](compose.local.json) сохранён для отдельного PostgreSQL/pgvector DDL smoke check. Он и новый lab используют один loopback DB port; запускать один вариант.

Команды находятся в [DEVELOPMENT](../docs/DEVELOPMENT.md). Конфигурация проходит JSON parsing; фактическая Compose/DDL-проверка отмечается отдельно в отчёте этапа 0.

После локального ядра: выбрать независимые failure domains, заполнить [inventory template](../config/inventory.example.json), зафиксировать версии/digests, подготовить provisioning и инструкции Control-1/data nodes/external probes/backup. Размеры и цену VPS выбираем по целевой нагрузке и тесту N-1.

На будущих data nodes entitlement ledger и watchdog имеют свой persistent lifecycle. Перезапуск/restore control plane не разрешает откат tombstones или durable fencing counters.
