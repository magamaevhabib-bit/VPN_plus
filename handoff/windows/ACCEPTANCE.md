# Приёмка Windows-стенда

Каждая отметка требует фактического результата на Windows-ПК. Mac results и наличие этого документа не устанавливают PASS. В отчёте использовать passed / failed / blocked / not_run, время UTC, версии и очищенный evidence.

## Уровень A — окружение

| ID | Проверка | Доказательство |
|---|---|---|
| W01 | Поддерживаемая Windows/architecture, виртуализация и WSL2 | Build/architecture, wsl --version и distro VERSION 2 |
| W02 | Linux workspace в WSL | Путь класса /home/..., корректные владельцы/modes, Python 3.12+, make/OpenSSL |
| W03 | Docker Desktop integration, Linux engine и Compose | Server отвечает; OSType linux; local unix socket; Compose --wait поддержан |
| W04 | Перенос точный | verify_handoff PASS до изменений; make check и make test PASS |

## Уровень B — INFRA_READY

| ID | Проверка | Доказательство |
|---|---|---|
| W10 | Private state/TLS созданы на ПК | Только permissions/ownership; значения в evidence отсутствуют |
| W11 | PG/Valkey/backend/HTTPS работают | Health, TLS API auth/status; разные DB/volumes; Valkey без нашего outbox |
| W12 | Bootstrap и nodes start | Успех register/login/keygen launcher, процессы двух Node; payload не выведен |
| W13 | Actual artifact inventory | Image ID/RepoDigests/architecture реально запущенных containers; core path/version/hash |
| W14 | Публикация только на loopback | Safe port inventory; management ports не публикуются |
| W15 | Повторный старт/остановка | lab-down сохраняет volumes/state, повторный bootstrap входит в существующего admin |

INFRA_READY означает готовую инфраструктуру для следующего эксперимента. Оно не доказывает VPN traffic, корректность оплаченных периодов или node expiry.

## Уровень C — VPN_SMOKE_PASSED

| ID | Проверка | Доказательство |
|---|---|---|
| W20 | Идемпотентный profile/node/squad/host wiring | Два запуска не создают дублей; mapping versioned отдельно от credentials |
| W21 | Согласованность core | Source-pinned version, trusted binary checksum comparison, отсутствие двух custom-core механизмов |
| W22 | Реальный тестовый трафик через каждый маршрут | Client/server versions, target allowlist, ответ/выход/время, node-a и node-b отдельно |
| W23 | Partial outage | Один Node остановлен, его маршрут не проходит, другой продолжает; после восстановления результаты повторены |
| W24 | Control/API ACK и node evidence разделены | HTTP 2xx не назван active/applied без дополнительного подтверждения; наблюдения привязаны к credential/node |

VPN_SMOKE_PASSED — локальная проверка маршрутов. Она не подтверждает независимые failure domains, мобильных операторов, автоматический failover приложения или VPN+ обход.

## Остающиеся продуктовые gates

Не закрывать автоматически: наш PostgreSQL billing ledger/outbox, реальные Stars payments/refunds, protected subscription URL, per-user monotonic revision/tombstones, 900s freshness lease, full-sync/startup/reboot enforcement, client matrix и N-1 на VPS. Это отдельная разработка по docs/STAGE_1.md и исходной спецификации.

43 сценария config/acceptance.json меняются только с соответствующим действительным evidence. Fake payment или generated invoice не равны successful_payment Telegram. Контейнер running и `lab-verify` не закрывают эти сценарии.

Итог обязан содержать обе отметки: `INFRA_READY = ...`, `VPN_SMOKE_PASSED = ...`, а также `PRODUCT_READY = false` при открытых продуктовых gates.
