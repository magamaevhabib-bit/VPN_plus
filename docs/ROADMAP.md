# Этапы разработки

Движемся к первому работающему пользовательскому пути: покупка → личная ссылка → VPN → продление/истечение/отзыв. 04.11.2026 выбраны Xray внутри Remnawave Node, отдельный Remnawave control plane и нужные MIT-компоненты Remnashop; [ADR-0001](adr/0001-remnawave.md). Перед расширением продукта выполняем P0 совместимости. Номера основных этапов соответствуют [исходному плану](../spec/v1.1/IMPLEMENTATION_PLAN.md).

| Этап | Что сделать | Проверяемый результат | Зависит от |
|---|---|---|---|
| 0. Подготовка | Импорт, архитектура, backlog, локальные проверки, inventory, конфигурация БД | `make check`; честный отчёт о готовности runtime | Исходный ZIP |
| 1. P0 и ядро | Remnawave+2 Node, REST contract и node evidence; затем наш backend/worker, миграции, grants/outbox | P0: runtime/core/partial delivery/enforcement gates; ядро: один период на charge, crash/retry/concurrency | Локальный runtime, отдельные billing PG и Remnawave PG/Valkey |
| 2. Telegram | Выбранные UI/locale/Stars-компоненты Remnashop → наши application services; order binding, ссылка/QR, продление/возврат | P01–P10 и C01–C06; чужой billing/scheduler не запускаются | Ядро, notices, защищённое тестовое окружение |
| 3. Мониторинг | Полная VPN-проба, подписи/replay, network scope, coalescing, внешняя проверка Control-1 | H01–H05; отказ туннеля при открытом порте обнаруживается | Тестовые узлы и разрешённые probe targets |
| 4. RAG / NACE | Keyword retrieval, provenance, approved lifecycle, mock/реальный adapter, оценка модели | M01–M06; отдельные calibration и holdout; shadow | Инциденты, разрешённые источники и API |
| 5. Ремонт | Canonical plan, leases/fences, registry, checkpoint/watchdog, rollback, аудит | R01–R11; shadow, затем отдельный релиз R1 | Мониторинг, policy, проверенные runbooks |
| 6. Четыре узла | 2+2 в независимых failure domains, два маршрута VPN+, client matrix, нагрузка N-1 | C04/O02 и измерения целевых операторов | VPS, география, клиентские приложения |
| 7. Выпуск | Backup/restore, сверка платежей, инструкции оператора/клиента, ограничения тарифов | Обязательные P/C/H/O; M при наличии модели; R перед её изменениями | Готовые пользовательские функции и evidence |

Разработку протоколов ремонта можно вести до покупки VPS. Приёмка реального ремонта, N-1, клиентского failover и VPN+ требует сетевого стенда. Продажи допускаются с shadow-диагностикой и ручным ремонтом; автоматический R1 не является условием первой продажи.

Детальный P0/B-101a–g и транзакционные задачи: [STAGE_1](STAGE_1.md). Два локальных Node позволяют испытать partial delivery, но не подтверждают независимость провайдеров. Перед продажами обязательна единая enforcement boundary, сохраняющая lease и tombstones при full sync/restart; при отсутствии upstream hook оценить узкий Node fork. Гарантии исходного ТЗ молча не ослабляются.

## Работы после ядра

| ID | Задача | Контракт / проверка |
|---|---|---|
| B-201 | Bot update dedupe и webhook authentication | P01/P02; Bot API |
| B-202 | Invoice → pre-checkout → successful payment | P01–P04/P07/P08 |
| B-203 | Статус, ссылка/QR, помощь, повторный показ URL | C01/C06; token_secret_ref |
| B-204 | Full refund по charge и восстановление после сбоя | P06/P10/O01 |
| B-205 | URL/credential rotation и локальный expiry | C02/C03/C05 |
| B-301 | Probe transport + DNS/HTTPS через настоящий туннель | H01; CONNECTION_HEALTH |
| B-302 | Подписанные события, freshness, replay protection | H02/H03 |
| B-303 | Scope, incident state, hysteresis и coalescing | H04/H05 |
| B-304 | Внешнее наблюдение Control-1 | O01; независимое размещение |
| B-401 | Source registry, лицензии, immutable runbooks | M01/M02/M06/O04 |
| B-402 | Keyword retrieval и фильтры версий/scope | M02/M06; embeddings позднее |
| B-403 | NACE normalization, mismatch/retry/budget/abstain | M03/M04 |
| B-404 | 50 размеченных случаев, calibration/holdout | M05 |
| B-501 | Canonicalization vectors и digest-bound approval | R02/R10 |
| B-502 | Availability group leases, durable fence/epoch | R01/R04/R09 |
| B-503 | Executor journal, independent watchdog, reboot | R03/R05/R06/R07/R11 |
| B-504 | Cooldown, circuit breaker, shadow report | R08; запуск R1 отдельным решением |
| B-601 | Inventory и provisioning четырёх узлов | DEPLOYMENT; реальные providers/ASN |
| B-602 | Матрица приложений и отказ обновления подписки | C01/C04 |
| B-603 | Проверка двух VPN+ маршрутов и нагрузки N-1 | O02; оператор/регион/время |
| B-701 | Зашифрованный backup, restore и reconciliation | O01/O05; RPO/RTO измерены |
| B-702 | SSRF/egress, права, журналы и ротация ключей | O03/O04/O05 |
| B-703 | Инструкция клиента, поддержки и оператора | Оплата/выдача/возврат/авария |
| B-704 | Фиксация версий/лицензий и release checklist | Закрытые обязательные сценарии |

Все 43 исходных сценария занесены в [реестр](../config/acceptance.json) со статусом `not_run`. Его можно использовать как основу CI и приёмочных отчётов. Успешная проверка файлов не меняет эти статусы.

## Готовый продукт

Владелец может запустить сервис по инструкции на чистой машине, клиент может оплатить и подключиться, оператор может восстановить данные и отозвать доступ. Для каждого заявленного свойства есть результат испытания и версия сборки. Документация описывает фактические ограничения; цены и доступность VPN+ не подменяются тестовыми значениями.

Календарные оценки уточняются после этапа 1 и первого реального клиента. Длительность сетевой приёмки зависит от доступа к нужным операторам, а не только от объёма кода.
