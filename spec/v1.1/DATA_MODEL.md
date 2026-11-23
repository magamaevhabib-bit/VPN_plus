# Данные и связи

Личная ссылка восстанавливается из зашифрованного token_secret_ref; token_hash используется для проверки, не восстановления.

Рабочие данные и RAG логически разделены схемами/ролями доступа, даже если находятся в одной PostgreSQL. Схема [db/001_core.sql](db/001_core.sql) — стартовая спецификация без доказательства выполнения на PostgreSQL. Секреты во внешнем secret store/защищённых локальных файлах; в таблицах ссылки и hashes.

## Основные сущности

| Группа | Таблицы | Главное ограничение |
|---|---|---|
| Клиенты и тарифы | users, plans, devices | Telegram id unique; тариф версионируется; устройства не определяются только IP |
| Продажи | orders, payments, payment_allocations, refunds, grant_events | Уникальный charge; одна выделенная оплата на заказ; все дополнительные реальные платежи сохраняются для возврата/разбора |
| Права | subscriptions, subscription_grants, access_credentials, entitlements | Каждая оплаченная выдача применяется один раз; срок и отзыв контролируются на узлах |
| Узлы | nodes, plan_groups, node_state, config_revisions | desired/applied version; хэш и версия шаблона отдельно от пользователей |
| Доставка | outbox | Один business key, lease, retry, dead-letter состояние |
| Мониторинг | probe_events, incidents | event_id unique, свежесть, scope, состояние unknown |
| RAG | knowledge_sources, knowledge_chunks, runbooks | URL+commit+license+hash; approved только с доказательством теста |
| Решения | model_decisions, repair_operations | Модель/политика, evidence, точный plan digest, lease/fence |
| Аудит | audit_events | Кто, что, объект, timestamp, hashes; без секретов |

```mermaid
erDiagram
  USERS ||--o{ ORDERS : creates
  ORDERS ||--o{ PAYMENTS : receives
  PAYMENTS ||--o| PAYMENT_ALLOCATIONS : allocates
  ORDERS ||--o| SUBSCRIPTION_GRANTS : grants
  USERS ||--o| SUBSCRIPTIONS : owns
  SUBSCRIPTIONS ||--o{ ENTITLEMENTS : authorizes
  NODES ||--o{ ENTITLEMENTS : enforces
  INCIDENTS ||--o{ REPAIR_OPERATIONS : diagnoses
  RUNBOOKS ||--o{ REPAIR_OPERATIONS : supplies
```

## Инварианты транзакций

1. Подтверждённый платёж связан с исходным заказом, пользователем, снимком суммы/валюты/тарифа. Дополнительный настоящий charge по уже оплаченному заказу записывается, но не выдаёт второй период автоматически: задача разбора/возврата.
2. Payment allocation, расчёт grants и outbox создаются атомарно. Вызов удалённого VPN API не помещается внутрь долгой SQL-транзакции.
3. Subscription row lock сериализует покупки/продления. Период каждого purchase grant фиксируется по confirmed_at с сохранением original_period_start/end. delivery_status и grant_status разделены; отмена refund и перепроекция оставшихся будущих периодов отражены в grant_events. История исходных периодов не перезаписывается. `subscription_grants.order_id` unique предотвращает повторное начисление; различать оплаченный grant и фактическую активацию.
4. Состояние active означает выполненное условие выдачи, а не только successful_payment. В MVP для полной активации нужны все включённые тарифом узлы; частичную выдачу явно показывать degraded, повторять доставку, не скрывать неработающий резерв.
5. FK дополнительно связывают payment allocation с тем же order, grant с order/user/plan, credential с subscription/device. Смена активного тарифа запрещена приложением; исторический plan_id grant остаётся неизменным. Версия прав на узле монотонна. Отозванные credentials не возвращаются после rollback конфигурации или restore старой БД; при восстановлении сначала reconciliation и локальные tombstones.
6. availability_groups, node_availability_groups и repair_group_leases описывают общие резервируемые множества по стабильным кодам услуг. Протокол атомарного захвата, fencing и восстановления epoch описан в EXECUTOR_CONTRACT.md; одних SQL таблиц недостаточно. План ремонта привязан к точной ревизии и сроку действия evidence. Два узла одного тарифа не изменяются одновременно.
7. Значения времени — timestamptz UTC; отображение пользователю в согласованном часовом поясе. Денежные суммы — integer units, без float.
8. Embedding model/version/dimensions обязательны, если embedding заполнен. Индекс/таблица создаются после выбора размерности; на старте `vector` без фиксированной размерности не индексируется ANN.

SQL CHECK не проверяет всё межтабличное состояние. В реализации нужны FK, транзакции, индексы, отдельные роли, migration tests и приложение. В примере нет complete RBAC, RLS или автоматического проверенного fencing; не считать их реализованными.

## Локальные данные узла

Отдельный durable entitlement ledger: credential_id, desired_version, valid_from, valid_until, authorization_lease_until, revoked_at/tombstone, monotonic deadline, последнее доверенное время и подтверждение от control plane. Хранит ключи только там, где это необходимо ядру. После рестарта сначала восстанавливает отзыв/сроки и только потом выдаёт новые подключения. При недостоверном времени или отказе scheduler применяется fail-closed; детали и 15-минутная lease описаны в PAYMENTS_AND_SUBSCRIPTIONS.md. Шаблон VPN-конфигурации и ledger прав имеют разные жизненные циклы.

## API проекта — проектируемые, не upstream endpoints

- POST /internal/health-events — приём подписанных проб.
- GET /subscriptions/{secret_token} — персональная выдача; токен редактируется в access logs.
- POST /internal/repair-proposals — только backend/worker.
- POST /admin/repairs/{id}/approve — digest-bound approval.
- POST /admin/subscriptions/{id}/rotate — смена URL и отдельно credentials по необходимости.
- GET /readyz, GET /healthz — без персональных данных.

Не путать эти маршруты с подтверждёнными API NACE, Telegram или Xray.
