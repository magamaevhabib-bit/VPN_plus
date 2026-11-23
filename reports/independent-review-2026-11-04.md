# Независимое ревью — 04.11.2026

По явному запросу владельца создан отдельный read-only сабагент с моделью **GPT-6 Astra**, заданной через model override при запуске. Основной автор изменений — Codex. Ревьюер не редактировал файлы и не делегировал работу дальше. Имя модели фиксируется по параметру запуска; отдельная аппаратная аттестация runtime не выполнялась.

Проверены прежняя рекомендация, выбранные source versions и текущие adapter/Compose/launcher изменения. Это независимое проектное и code review, а не сетевые испытания.

## Найденные слабые места и реакция

| ID | Наблюдение GPT-6 Astra | Что изменено / что остаётся |
|---|---|---|
| Q01 | ACK backend означает запись/событие, не применение узлом | Receipt awaiting_node_evidence; active/applied не заявляются |
| Q02 | Full sync панели конфликтует с наивным sidecar expiry | В ADR принят единый enforcement boundary; hook/fork и crash/reboot proof остаются gate |
| Q03 | Core можно заменить двумя механизмами; default image version недостаточен | CUSTOM_CORE_URL отсутствует; custom geodata запрещена условиями PoC; actual path/version/hash и OCI lock требуются |
| Q04 | Старый remnapy не испытан, официальный SDK archived | Использован небольшой typed REST adapter к source contract 3.4.8; blanket claim о поломке SDK удалён |
| Q05 | Remnawave приносит отдельные queues/processes и seed flushdb | Отдельные panel DB/Valkey; наши grants/outbox в своей PostgreSQL |
| Q06 | Исходный verify смотрел image tag, который может измениться после запуска | Теперь inspect actual container .Image/Config.Image и RepoDigests immutable image ID; evidence содержит UTC timestamp и stand |
| Q07 | Корректный id ответа не доказывает нужные expiry/status/squads | Добавлены проверки семантики проекции и тест игнорируемого expiry; inactive EXPIRED/LIMITED отдельно от durable tombstone |
| Q08 | create edge мог затронуть dependencies и снова запустить seed | Добавлен --no-deps при пересоздании edge |
| Q09 | Общий node payload и mutable image tags ограничивают доказательства | Явно отмечены shared identity PoC и незакрытые OCI/binary digest gates |
| Q10 | Literal VPN UUID в username мог попасть в lookup URL и журналы | Разделены credential record id и secret VLESS UUID; username хеширован с префиксом назначения, секрет исключён из repr; добавлен тест |

## Альтернативное решение для качества

Ревьюер предложил короткий contract-first P0 без полного Remnashop runtime: наш ledger/outbox → typed direct API adapter → Remnawave как проекция; его PG/Valkey изолированы. Два Node используются для partial delivery, а enforcement проектируется как одна граница всех startup/full-sync/restart/rollback путей. Этот вариант принят в [ADR-0001](../docs/adr/0001-remnawave.md).

Он требует меньше переделки чужого биллинга, чем полный fork магазина, и сохраняет confirmed_at/grant/refund контракты. Цена — собственные транзакции и node enforcement. Если upstream не предоставляет нужного hook, потребуется оценить узкий Node fork/extension; одного периодического удаления credentials недостаточно.

## Незакрытые условия

Runtime backend/node/core, actual OCI digests, trusted binary checksum, авторизация bootstrap, регистрация узлов, tunnel proof, per-user lease/tombstones, stale revision после revoke, clock rollback/reboot, завершение открытых сессий и конфликт watchdog с s6 не проверены на реальном стенде. Ни один из 43 продуктовых сценариев этим ревью не закрыт.

Финальный read-only проход по согласованности docs и кода завершён GPT-6 Astra: замечания Q06–Q08 подтверждены как исправленные; материально опасных новых регрессий в объёме reviewed P0 preparation не обнаружено. После этого ревьюер отдельно проверил delta разделения device credentials, одобрил mapping и выявил Q10. Предложенное им разделение идентификатора/секрета и хеширование применены; запуск новых тестов выполнен основным агентом. Результаты команд ревьюер принял из его отчёта; runtime повторно не запускал. Закрыта только подготовка, продуктовые gates остаются открыты. Текущие результаты: [отчёт совместимости](compatibility-2026-11-04.md).
