# Backend и worker: границы будущего кода

Начата первая часть этапа 1: `vpnplus/remnawave.py` — типизированная REST-проекция к Remnawave 3.4.8; `vpnplus/stars.py` — invoice builder, адаптированный из MIT Remnashop. HTTP API, worker, миграции и платёжный ledger ещё не реализованы. Адаптер не считается самостоятельным готовым backend.

Один Python package с модулями `api`, `billing`, `subscriptions`, `outbox`, `nodes`, `monitoring`, `knowledge`, `decisions`, `repair`, `audit`, `settings`. Отдельные process entrypoints для API и worker используют общую domain/application логику. Telegram — транспорт к application services.

Адаптеры payment/node/model заменяются fake-реализациями на первом стенде. SQL-транзакции ограничивают запись состояния; сетевые side effects выполняет worker после commit. Outbox и идемпотентность обеспечиваются схемой и приложением, а не только retry decorator.

Целевая версия Python — 3.12; in-process tests выполнены на доступном host 3.15.2. Framework, DB driver и migration tool фиксируются в B-102/B-103. `make test` не требует сторонних packages. Durable per-credential serialization/latest revision должны появиться в worker до использования адаптера для настоящих прав.

Panel receipt всегда `awaiting_node_evidence`, `node_acknowledged=false`. Status/expiry/squads ответа проверяются, но это не доказательство node apply. Никаких relative extend/reset или прямого Xray management у адаптера нет.

Задачи и демонстрация: [STAGE_1](../docs/STAGE_1.md). Контракты: [DATA_MODEL](../spec/v1.1/DATA_MODEL.md), [PAYMENTS](../spec/v1.1/PAYMENTS_AND_SUBSCRIPTIONS.md), [EXECUTOR](../spec/v1.1/EXECUTOR_CONTRACT.md).
