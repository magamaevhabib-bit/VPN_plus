# Обзор исходного комплекта

Проверен локальный архив v1.1, а не развёрнутый сервис. Два ZIP в Downloads имели одинаковый SHA-256. Исходные материалы сохранены в `spec/v1.1/`, оригинал — в `reference/`. Точные hashes и исключение `.env` находятся в [source-lock](../config/source-lock.json).

## Что уже подготовлено в архиве

22 документа покрывают продукт, архитектуру, платежи, данные, мониторинг, модель/RAG, ремонт, развёртывание и эксплуатацию. Есть стартовая SQL-спецификация, пять JSON Schema, четыре искусственных примера, shadow policy и каталог источников. В истории комплекта заявлено независимое ревью; это заявление автора материалов, нового независимого ревью в этом чате не проводилось.

## Что предстоит разработать

Backend API, Telegram bot transport, payment handler, outbox worker, migration runner, core adapter, локальный entitlement scheduler, probes, policy engine, executor/watchdog, API клиента модели, RAG ingestion и автоматизированные интеграционные проверки. В архиве нет исходников работающего приложения, контейнеров сервиса, настроенных серверов или клиентских приложений.

## Условия, влияющие на реализацию

| Область | Наблюдение по спецификации | Следствие для этапов |
|---|---|---|
| Платёж | Оплаченный период начинается от confirmed_at, включая задержку выдачи | Нужны статусы N/M и отдельная compensation/refund операция |
| Возврат | Full refund конкретного charge отменяет свой grant | Ledger и reproject tests раньше UI |
| Смена тарифа | До окончания всех paid periods запрещена | Plan lock/check нужны и в checkout, и при payment |
| Доступность | Control partition >15 минут может закрыть весь доступ | До продажи согласовать эксплуатационное ограничение и управление |
| VPN+ | Две VPS не гарантируют два независимых маршрута | Topology и target-network evidence до обещаний |
| Client failover | Подписка сама не управляет установленным приложением | Manual/automatic проверяются раздельно |
| SQL | Стартовая схема, не исполненная миграция | Выполнение в одноразовой БД, затем migration history и роли |
| Схемы | Исполнитель ссылается на RepairPlan; примеров обоих нет | Offline registry; golden vectors и semantic validation в B-501 |
| Runbook | Пример draft, без test evidence и pinned core | Не переводить его в approved только потому, что JSON валиден |
| Sources | Изменяемые upstream links, без production approval | Pin/license/notice audit конкретной сборки на соответствующем этапе |

Это обзор проектных условий, не security audit и не доказательство работоспособности. Архитектурные контракты комплекта здесь не изменялись.

## Перепроверенные публичные страницы

03.11.2026 открыты первичные страницы: [Telegram Stars](https://core.telegram.org/bots/payments-stars), [NACE models](https://console.nace.ai/docs/drex/reference/models), [jsonschema validation](https://python-jsonschema.readthedocs.io/en/stable/validate/), [PyPI jsonschema 4.26.0](https://pypi.org/project/jsonschema/4.26.0/), [pgvector Docker tags](https://github.com/pgvector/pgvector#docker), [лицензия pgvector v0.8.7](https://raw.githubusercontent.com/pgvector/pgvector/v0.8.7/LICENSE). Аккаунты/API не вызывались. Остальные ссылки/лицензии комплекта в рамках подготовки заново не аттестованы.
