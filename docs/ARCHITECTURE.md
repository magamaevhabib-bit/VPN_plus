# Архитектура реализации — выбранный стек

04.11.2026 владелец выбрал Xray + Remnawave и выборочное переиспользование Remnashop. Решение: [ADR-0001](adr/0001-remnawave.md). Исходная спецификация v1.1 сохранена; её требования к платежам, отзыву и ремонту действуют как критерии приёмки.

## Компоненты и владение состоянием

```mermaid
flowchart LR
  TG["Telegram transport / компоненты Remnashop"] --> APP["Наш backend"]
  APP --> BILL[("Наш PostgreSQL: grants / outbox / audit / RAG")]
  BILL --> WORK["Наш worker"]
  WORK --> AD["Типизированный REST adapter"]
  AD --> RW["Remnawave API / jobs / scheduler"]
  RW --> RWDB[("Отдельная БД Remnawave")]
  RW --> VK["Отдельный Valkey Remnawave"]
  RW --> NA["Node A: bundled Xray"]
  RW --> NB["Node B: bundled Xray"]
  CLIENT["Тестовый VPN-клиент"] --> NA
  CLIENT --> NB
  PROBE["Фактические node/tunnel evidence"] --> WORK
  WORK --> MODEL["RAG / NACE: shadow"]
```

Диаграмма описывает целевую связь. Сейчас написаны адаптер и invoice builder, подготовлена Compose-конфигурация. Наш API, billing worker, миграции и node enforcement ещё не реализованы; контейнерный runtime в этой среде недоступен.

| Состояние | Владелец | Правило |
|---|---|---|
| Orders/payments/allocations/grants/refunds | Только наша БД | Периоды от confirmed_at, сериализация покупок, атомарный outbox |
| Desired entitlement revision / tombstone | Наш billing ledger | Старое сообщение не может отменить новый отзыв |
| Пользователь/expiry/squads в панели | Проекция Remnawave | Исправляется reconciliation; админ панели не является вторым биллингом |
| Доставка конкретному узлу | Node evidence collector | HTTP 2xx панели не повышает applied_version |
| Xray config и процесс | Remnawave Node как единственный конфигурационный writer | Отдельного параллельного Xray daemon нет |
| Lease/локальный отзыв | Единая будущая enforcement boundary | Все full-sync/start/restart/rollback учитывают актуальный durable ledger |
| Knowledge/policy/repair epoch/fence | Наш worker + executor | Отдельно от версий оплаченных прав; shadow до испытаний |

Remnawave API публикует события доставки и возвращает результат записи пользователя, не ожидая node apply: [users.service.ts 3.4.8](https://github.com/remnawave/backend/blob/3.4.8/src/modules/users/users.service.ts). Адаптер возвращает только `awaiting_node_evidence`, `node_acknowledged=false`. Его ответ не является статусом active подписки.

## Разделение данных и процессов

Наш backend/worker остаются одним кодовым проектом. У Remnawave собственные API/processor/scheduler, PostgreSQL и Valkey. Billing PG17/pgvector и Remnawave PG18 — раздельные БД, роли и volumes; их схемы не смешиваются. В дальнейшем общий PostgreSQL server возможен лишь отдельным решением после проверки версии и изоляции.

Remnawave seed выполняет flushdb своей Redis-базы: [config.seed.ts](https://github.com/remnawave/backend/blob/3.4.8/prisma/seed/config.seed.ts). Наш outbox, leases и платёжное состояние в Valkey не размещаются. После рестарта панели требуется reconciliation desired state.

Из Remnashop v0.8.2 адаптирован invoice builder; MIT notice сохранён в [THIRD_PARTY_NOTICES](../THIRD_PARTY_NOTICES.md). UI/локализация переносятся выборочно позднее. Purchase/UoW, scheduler, direct provision и remnapy 2.7.0 не включаются во второй рабочий backend.

## Выбранные версии и действительный уровень проверки

- Remnawave backend 3.4.8; Node 3.4.4.
- Node Dockerfile по умолчанию включает Xray v26.10.31 и объявляет linux/amd64 + linux/arm64.
- Наш API adapter использует проверенный REST contract 3.4.8: numeric user id, PATCH по username, абсолютный expireAt.
- Python 3.12 — целевой runtime нашего проекта; в этой среде in-process tests выполнены на имеющемся Python 3.15.2.
- OCI digests, фактические архитектуры образов и trusted checksum запущенного core пока не проверены.

Точный источник и границы проверки: [stack.selection.json](../config/stack.selection.json), [отчёт совместимости](../reports/compatibility-2026-11-04.md). Совпадение source build defaults не объявляется успешной интеграцией.

## Единственная граница исполнения прав

Контракт 900-секундной freshness lease сохранён. Обычные поля expiry в панели не доказывают автономный отзыв при изоляции управления. Простого sidecar, удаляющего пользователей, недостаточно: следующий full sync может вернуть их.

До продаж требуется enforcement PoC: durable per-credential revision/tombstones, signed lease, trusted time/monotonic deadline, startup/full-sync/reconnect/rollback через одну границу применения. Она не должна конкурировать с Remnawave за конфиг или процесс. Если нужного upstream hook нет, допустим узкий Node fork/extension с AGPL obligations и оценкой сопровождения; он ещё не выбран и не реализован.

Длительная потеря управления может закрыть оплаченный доступ по min(valid_until, lease_until). Watchdog должен переживать restart policy/s6; окончание уже открытых сессий проверяется отдельно. Эти условия остаются блокерами production, а не флагами в Compose.

## Локальная и будущая топология

В PoC два bridge-node с портами данных 18443/19443 на loopback; это позволяет моделировать partial delivery, но не независимые ASN и два VPN+ маршрута. Management node endpoints наружу не публикуются. TLS edge публикуется только на localhost:13443.

На VPS позднее: Control-1, 2 обычных и 2 VPN+ узла в согласованных failure domains, внешняя probe и backup location. Реальный VPN+ и N-1 подтверждаются в целевых сетях. Инструкции стенда: [LOCAL_LAB](LOCAL_LAB.md).
