# Контракт плана, блокировок и исполнителя

Этот документ закрывает протокол будущего ремонта. Он не утверждает, что executor уже реализован. Модель возвращает RepairDecision; orchestrator строит RepairPlan, а отдельный авторизованный канал доставляет ExecutorCommand.

## Канонический план

Схемы: [RepairPlan](schemas/repair-plan.schema.json), [ExecutorCommand](schemas/executor-command.schema.json). В план включаются точный узел, availability groups, runbook version/hash, base template hash, immutable registry artifact hash, параметры, проверки, rollback handler, hashes свежих evidence, decision_id/model_response_sha256 и deadlines. Это данные, не shell.

Канонизация `vpn-json-v1`: только JSON strings/integers/booleans/null/arrays/objects; числовые значения без float, в диапазоне безопасных 53-битных целых. Ключи объектов — ASCII; сортировать лексикографически; строки — Unicode NFC без surrogate code points. UTF-8 без BOM, без пробелов-разделителей, без экранирования обычного Unicode или `/`, стандартные JSON escapes управляющих символов; повторы ключей запрещены. Массивы сохраняют порядок; множества нормализует builder до формирования плана (groups и ids сортируются).

SHA-256 вычисляется над каноническим payload плана. Сам digest и транспортная подпись находятся в envelope, а не внутри payload. Времена в плане — целые Unix seconds UTC. Для runbook content_sha256 применяется тот же алгоритм, но исключается собственное поле content_sha256; подписи публикации хранятся отдельно. Перед production нужны одинаковые golden vectors на языках backend и executor.

ExecutorCommand содержит plan, plan_digest, command_id, step_id, action, control_epoch, fencing_token, lease_until. Аутентификация — mTLS плюс подписанный envelope/защищённый transport с replay/idempotency journal. Ключи подписания принадлежат orchestration service, не модели. Operator approval хранится отдельно и привязан к plan_digest и expiry.

## Детерминированные ограничения

| Операция | Типизированные параметры | Минимальный риск | Checkpoint / rollback |
|---|---|---|---|
| restart_known_service | service_registry_id | R1 | Конфиг + прежнее состояние процесса; вернуть и то и другое |
| apply_known_template | template_registry_id | R2 | Шаблон, состояние процесса, объявленные ресурсы; локальный rollback handler |

Любой operation-specific schema проверяется до обращения к модели и повторно на executor. Registry id разрешается только в immutable artifact digest, включённый в план. Нельзя понизить риск надписью R0. Reconcile оплаченных прав выполняет billing worker по своему контракту; AI repair не меняет entitlements или периоды.

Перед apply повторно проверяются: evidence expiry, approval expiry где требуется, approved/revoked recipe/source, base hash, artifact hash, роль, risk floor, группы и lease. Успешный staging или approval не отменяет эти проверки. Необратимое действие без проверяемого локального rollback не допускается в этот контур.

## Один ремонт на затронутую группу доступности

Стабильные availability groups — коды услуг, а не plan_id/version. Для VPN-узла, используемого двумя тарифами, захватываются обе затронутые группы. Отношение node → affected groups хранится явно. Консервативное правило MVP: одна mutating operation на каждую такую группу, даже если в ней больше двух узлов.

В короткой PostgreSQL-транзакции worker блокирует строки групп в отсортированном порядке, затем строку узла; проверяет отсутствие другого незавершённого владельца; резервирует group+node lease для operation_id и новый fence. Длительная диагностика/тесты не держат SQL-транзакцию открытой. Heartbeat продлевает lease; группа удерживается до завершения verify/rollback. Истечение времени само по себе не даёт права менять резерв: сначала подтвердить завершение/локальный откат предыдущей операции, иначе escalation.

Executor хранит durable high-watermark (control_epoch, fencing_token), дедупликацию бизнес-ключа (operation_id из plan, step_id), локальный lease deadline и состояние операции. Старый/истёкший envelope отклоняется даже после рестарта. Повтор того же (operation_id, step_id) возвращает сохранённый результат даже с новым transport command_id. command_id защищает транспорт от replay, но не определяет новую бизнес-операцию. Старый worker не может продолжать после смены владельца.

После restore управляющей БД mutating repair блокируется: сначала считать durable состояния всех затронутых узлов, завершить/откатить незаконченные операции, затем явно активировать новый signed control_epoch. Epoch не берётся вслепую из восстановленной БД; активация — операторская процедура через независимый канал. Необновлённый/недоступный узел исключается из rollout; его группы не освобождаются без доказательства безопасного состояния.

## Локальный watchdog

Watchdog отделён от изменяемого процесса и node executor, имеет свой supervisor и persistent journal. Он ставится до side effect и содержит локальные checkpoint, rollback handler/artifact и deadline. Потеря control plane, crash executor или reboot не отменяют deadline. Поздний commit после начавшегося rollback отвергается.

Checkpoint операции restart включает исходное состояние процесса (running/stopped/failed); возврата одного шаблона недостаточно. Для template apply сохраняются затронутые ресурсы и процесс. Entitlement ledger и tombstones не откатываются. После отката выполняется локальная проверка процесса/управления/конфига; независимая tunnel probe подтверждает внешнее восстановление. Неуспех → circuit breaker и оператор.
