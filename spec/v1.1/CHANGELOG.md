# Исправления после независимого GPT-ревью

03.11.2026. Пакет 1.0 → 1.1. Исходный отчёт GPT-6 Astra сохранён в REVIEW_GPT.md; его findings описывают состояние до правок. Повторная проверка добавляется reviewer в конец отчёта. Ни одна правка спецификации не означает готовность production.

| Finding | Что изменено | Где | Проверка реализации |
|---|---|---|---|
| F01 | Единый confirmed_at anchor, независимые delivery/grant lifecycle, N/M выдача и renewal | PRODUCT, PAYMENTS, DATA_MODEL, SQL | P04/P05/P09 |
| F02 | Полные refunds только по конкретному payment/grant; unallocated не меняет права; audit проекции | PAYMENTS, SQL grant_events | P06/P07/P10 |
| F03 | Запрет mid-period смены тарифа, повторная проверка под lock | PRODUCT, PAYMENTS | P08 |
| F04 | 15-минутная authorization lease, 60-секундное обновление, scheduler supervision, monotonic time/fail-closed | PAYMENTS, ARCHITECTURE, policy | C02/C05 |
| F05 | Hash для проверки + зашифрованный token_secret_ref для повторной выдачи | PAYMENTS, DATA_MODEL, SQL, env | C06 |
| F06 | Stable availability groups, атомарные group/node leases, durable fence и signed recovery epoch | EXECUTOR_CONTRACT, SQL, AUTO_REPAIR | R01/R04/R09 |
| F07 | Canonical RepairPlan/ExecutorCommand, typed args, immutable registry hashes, risk floors/deadlines | EXECUTOR_CONTRACT, schemas | R02/R10 |
| F08 | Отдельный watchdog и operation-specific rollback процесса/шаблона/ресурсов | EXECUTOR_CONTRACT, AUTO_REPAIR, runbook schema | R05/R06/R07/R11 |
| F09 | Typed compatibility/provenance, hash payload без собственного hash, source revoke → recipes/cache | MODEL_AND_RAG, runbook schema | M01/M02/M06/O04 |
| F10 | Матрица client/version и отдельное доказательство manual/automatic fallback | CLIENT_COMPATIBILITY, AUTO_REPAIR | C04/O02 |

Дополнительно: составные FK связывают allocation с правильным order, grant с order/user/plan, credential с subscription/device; нет тихой смены чужих прав. Для полного refund SQL связывает сумму с исходным payment и запрещает второй полный refund на тот же payment.

Рекомендации по развитию: сначала продажи с shadow-диагностикой и операторским ремонтом; R1 отдельным релизом после аварийных тестов. Для снижения риска 15-минутного отключения при отказе Control-1 — сначала измерить надёжность и restore, затем при необходимости резервировать управление. Не ослаблять отзыв незаметно: любой иной lease — явное продуктовое решение. Огромную RAG-библиотеку расширять по измеренным пробелам поиска и проверенным сетям.

Уточнение при повторном ревью F07: RepairPlan включает decision_id/model_response_sha256; единый idempotency business key — (operation_id, step_id), независимо от transport command_id.
