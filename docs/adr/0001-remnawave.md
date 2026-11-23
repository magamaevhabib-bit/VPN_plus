# ADR-0001: Remnawave как проекция прав, Xray внутри Node

Дата: 04.11.2026. Статус: выбор компонентов принят владельцем; runtime и production gates открыты.

## Решение

Выбраны Remnawave backend 3.4.8, Node 3.4.4 и его bundled Xray v26.10.31. Отдельный процесс Xray, параллельно управляемый нашим worker, не создаётся. Наш PostgreSQL остаётся единственным источником оплаченных прав, grants/refunds/outbox. API панели получает абсолютную проекцию желаемого состояния через небольшой типизированный REST adapter.

Remnawave использует отдельную БД и Valkey. Его внутренние очереди не являются нашим outbox. Наши состояния и схема не записываются напрямую в Prisma tables панели. Panel HTTP ACK не равен node applied revision.

Из MIT Remnashop v0.8.2 выборочно адаптируются интерфейс/локализация/Stars transport. Первый invoice builder уже выделен с notices; целый магазин, его billing и scheduler не запускаются.

## Рассмотренные варианты

| Вариант | Плюс | Цена / решение |
|---|---|---|
| Полный Remnashop fork + Remnawave | Быстрый готовый UI и широкий функционал | Чужая модель периодов/возвратов, Redis/Taskiq и SDK compatibility; не выбран как runtime |
| Наш ledger + typed adapter + компоненты Remnashop | Сохраняет исходные гарантии и отделяет vendor lifecycle | Нужны собственные транзакции и reconciliation; выбран |
| Прямое управление Xray вместо панели | Меньше upstream процессов | Больше собственного node management; резервный вариант при неустранимом incompatibility |

## Последствия

Стек становится сложнее исходного минимального PostgreSQL-only: добавляются Remnawave API/jobs/scheduler, отдельная PG18 и Valkey. На стенде это допускается ради проверки экономии готового управления; ресурсы измеряются, не назначаются обещанием.

У Node есть два способа сменить core: CUSTOM_CORE_URL и geodata.core. В нашем PoC они запрещены, actual core path/version/checksum и container image IDs подлежат проверке. Source tag не является OCI lock.

## Условия допуска к продукту

1. Подтвердить runtime совместимость backend/node/core, actual image digests и trusted binary checksum.
2. Отдельно подтвердить node delivery и рабочую VPN-сессию, в том числе partial outage.
3. Реализовать одну enforcement boundary для 900s lease, local expiry/tombstones и всех full-sync/start/restart/reboot/rollback путей. Наивный конкурирующий sidecar не выбран.
4. Если upstream не даёт нужного hook, отдельно оценить узкий Node fork/extension и AGPL obligations. Исходный контракт lease молча не ослабляется.
5. Наш outbox сериализует latest desired revision до API write; repair epoch/fencing не смешиваются с entitlement revisions.

Независимое ревью другой моделью и принятые замечания: [отчёт](../../reports/independent-review-2026-11-04.md). Источники и version selection: [stack.selection.json](../../config/stack.selection.json).
