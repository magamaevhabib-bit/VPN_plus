# Этап 1: выбранный стек и транзакционное ядро

Цель первой итерации — проверить путь нашего desired state через Remnawave до наблюдаемого узла, затем реализовать надёжные платежи/очередь. Владелец выбрал Xray/Remnawave; Remnashop используется выборочно. [Архитектура](ARCHITECTURE.md), [ADR](adr/0001-remnawave.md).

## P0: уменьшить риск интеграции до расширения продукта

| ID | Задача | Текущий результат / готовность |
|---|---|---|
| B-101a | Зафиксировать upstream versions и способ запуска | Source версии и bundled core проверены; Compose и команды подготовлены |
| B-101b | Поднять отдельные billing PG, Remnawave PG/Valkey/API и TLS edge | Compose parsed, dev TLS/state созданы; запуск blocked окружением |
| B-101c | Bootstrap admin, настоящий node certificate payload; два Node | Команды написаны; live bootstrap/nodes не выполнены |
| B-101d | Проверить OCI digests, actual running images и core | Инвентаризатор написан; registry/runtime/checksum gates остаются |
| B-101e | Typed REST adapter без старого SDK | Реализован; in-process tests пройдены, live contract ещё нет |
| B-101f | Node ACK и synthetic tunnel после panel write | Не реализовано; 2xx остаётся awaiting_node_evidence |
| B-101g | Enforcement PoC: tombstones, lease, full-sync/startup/reboot | Не реализовано; определить hook/fork, не создавать второго writer |

В B-101f создать пользователя с детерминированным именем/credential, отключить один узел и подтвердить честное N/M. В B-101g проверить revoke(r+1) → late grant(r), старый full snapshot, rollback часов, потерю управления и конфликт watchdog с s6. До этих доказательств нет production допуска.

P0 не требует Telegram/NACE ключей. Нужны работающий локальный container runtime и тестовый клиент для настоящего tunnel. Offline HTTP fixtures не заменяют этот тест.

## Транзакционное ядро

| ID | Реализация | Готовность |
|---|---|---|
| B-102 | API/worker одного проекта, настройки, redacted logging, DB readiness | HTTP API и worker запускаются с проверкой доступности своей БД |
| B-103 | Версионированные миграции из SQL-спецификации | Up на пустой billing БД, FK/unique/roles проверены; схема Remnawave отдельна |
| B-104 | User/plan version/order/payment allocation/subscription/grant | Immutable order snapshots, integer XTR, UTC |
| B-105 | Подтверждённый платёж → grant + outbox атомарно | Charge unique, order/user/amount/currency проверены |
| B-106 | Concurrent renewal и запрет mid-period смены тарифа | P04/P08/P09 на PostgreSQL |
| B-107 | Claim/lease/retry/dead outbox и per-credential serialization | Перед HTTP повторно читается latest desired revision; stale grant не отправляется |
| B-108 | Projection revision отдельно от node applied revision | Panel ACK не закрывает выдачу; N/M только по фактическому evidence |
| B-109 | Grant-scoped full refund и reproject audit | P06/P07/P10, повтор не отменяет чужие периоды |
| B-110 | Восстановление после side effect/рестарта и инструкция демонстрации | Crash/concurrency suite на PostgreSQL и выбранном adapter, затем live VPN |

Транзакционное ядро можно писать параллельно незавершённому enforcement PoC; открытие продаж зависит от его результата.

## Компоненты Remnashop

Invoice construction перенесён в чистый builder с фиксированной XTR, integer amount и payload от нашего order. Сохранён MIT notice. Построение invoice не принимает платёж и не выдаёт grant.

Далее переносим только необходимые меню, локализацию, форматирование ссылок/QR и Telegram transport, подключая их к нашим application services. Purchase handler, период от datetime_now, смена тарифа, Taskiq scheduler и direct provision не копируются как рабочая логика.

## Первая демонстрация ядра

Создать fake order → авторитетное для mock событие с confirmed_at → один payment/allocation/grant/outbox. Повторить событие; затем два renewal одновременно. Worker падает после side effect; после рестарта readback и absolute projection не создают нового периода. Panel response отдельно от node confirmation. Возврат одного charge затрагивает только его grant. После рестарта БД/worker ledger и dedupe сохранены.

Результаты mock, PostgreSQL-тестов и настоящего Stars/VPN отмечаются раздельно. Все исходные 43 сценария пока остаются not_run.
