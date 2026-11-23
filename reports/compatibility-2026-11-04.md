# Совместимость и сборка P0 — 04.11.2026

Выбор владельца принят: Xray + Remnawave, из Remnashop — нужные компоненты. Архитектура и план обновлены; локальный стенд начал собираться. Совместимость подтверждена на уровне выбранных исходных контрактов/build defaults, но не запущенных контейнеров или клиентского трафика.

## Проверенный набор

| Пара | Наблюдение | Статус |
|---|---|---|
| Node 3.4.4 → Xray v26.10.31 | Dockerfile задаёт этот bundled core; build config объявляет amd64/arm64 | Подтверждено по source; registry/runtime не испытаны |
| Backend 3.4.8 → Node 3.4.4 | Backend использует node-contract 3.4.1; одинаковые номера версий не требуются | Версии выбраны; live exchange не выполнен |
| Наш adapter → backend 3.4.8 | Numeric user id, lookup/PATCH по username, absolute expiry, response envelope | Написан и проверен in-process fixtures; живой API не проверен |
| Remnashop v0.8.2 → наш Stars builder | Адаптирована только invoice construction, MIT notice сохранён | 3 invoice tests прошли; настоящий invoice/payment не вызывался |
| Полный Remnashop / старый remnapy → текущая панель | Не включены в runtime | Совместимость полного приложения не заявляется |

Источник bundled core: [Node Dockerfile](https://github.com/remnawave/node/blob/3.4.4/docker/Dockerfile), [build targets](https://github.com/remnawave/node/blob/3.4.4/docker-bake.hcl). REST: [users schema](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/models/users.schema.ts), [update contract](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/commands/users/update-user.command.ts). Версии, commits и source blob SHA: [stack.selection.json](../config/stack.selection.json).

## Выявленные слабые места прежней рекомендации

1. Panel ACK не подтверждает node apply: create/update возвращают результат записи и публикуют события. Поэтому receipt всегда awaiting_node_evidence, node_acknowledged=false. [Первичный код](https://github.com/remnawave/backend/blob/3.4.8/src/modules/users/users.service.ts).
2. Image tag недостаточен для фиксации core. Есть CUSTOM_CORE_URL в init-env и geodata.core в core-loader; второй механизм может сохранить прежний binary при неудачной установке. В PoC custom core не задаётся; проверка actual path/version/digest остаётся обязательной. [Init](https://github.com/remnawave/node/blob/3.4.4/docker/rootfs/etc/s6-overlay/scripts/init-env.sh), [loader](https://github.com/remnawave/node/blob/3.4.4/src/modules/xray-core/core-loader.service.ts).
3. Сохранение single billing writer не решает конфликт upstream full sync и локального удаления пользователей. Нужна одна enforcement boundary; 900s lease и durable tombstones ещё не реализованы.
4. Remnawave seed очищает свою Valkey DB. Наш outbox/leases/grants размещаются в отдельном PostgreSQL. [Seed](https://github.com/remnawave/backend/blob/3.4.8/prisma/seed/config.seed.ts).
5. Старый SDK не является надёжной основой автоматически: официальный Python SDK в сохранённом исследовательском снимке archived=true. От remnapy 2.7.0 отказались в P0; несовместимость всех его запросов не утверждается.

## Что создано

- [ADR-0001](../docs/adr/0001-remnawave.md), новая [архитектура](../docs/ARCHITECTURE.md), [P0 и ядро](../docs/STAGE_1.md), [roadmap](../docs/ROADMAP.md).
- [REST adapter](../backend/vpnplus/remnawave.py): HTTPS, bounded timeout, no redirects/proxy, deterministic identity, absolute desired state, readback после неопределённого POST, проверка status/expiry/squads ответа. Durable serialization/DB outbox находятся за границей адаптера и ещё не реализованы.
- [Stars builder](../backend/vpnplus/stars.py) и [MIT notices](../THIRD_PARTY_NOTICES.md): order-owned payload, integer XTR, отсутствие сетевых вызовов и выдачи доступа.
- [Compose](../infra/compose.lab.json): отдельные billing PG, panel PG, Valkey, backend, TLS edge и два gated Node; все опубликованные порты loopback.
- [Lab launcher](../scripts/lab.py): private synthetic state/TLS, bootstrap admin/keygen, запуск nodes после payload, inventory фактических container image IDs; остановка сохраняет volumes.

Node payload для первого PoC общий у двух локальных узлов. Это не proof независимых node identities. Создание config profile/inbounds, регистрация узлов и mapping hosts/squads ещё не реализованы в bootstrap; контейнер start не приравнивается к рабочему VPN.

## Фактические проверки

| Команда / проверка | Результат |
|---|---|
| `make test` | 15 PASS in-process: повтор/timeout-after-create, отдельные device credentials/rotation, секрет вне lookup URL/repr, identity collision, expiry/отзыв, неверный panel response, авторизация, invoice integer/payload |
| `make lab-config` | PASS: Compose разобран, профили/подстановки разрешены, контейнеры не запускались |
| `make lab-init` | PASS: сгенерированы локальные state/TLS, приватные значения не напечатаны |
| `make check` после изменений | PASS: source hashes, 20 JSON, 43 приёмочных ID, guards стенда и local links |
| Actual container/core inventory | Не выполнено: Docker engine недоступен |
| PostgreSQL migration / grant/outbox concurrency | Не выполнено; приложение ещё не реализовано |
| Live panel API / node delivery / VPN session | Не выполнено |
| Исходные 43 продуктовых сценария | Все not_run |

Повторный запуск Colima vpnplus-dev (2 CPU, 4 GiB RAM, 10 + 10 GiB disks, --mount none, без смены active context) остановился с failed to determine the boot session ID: operation not permitted. Профиль остаётся Broken, Docker engine не подтверждён. Локальный bind 127.0.0.1 из этой среды также вернул EPERM. Automatic approval review не отклонил запуск; это ошибка выполнения в ограниченном окружении, не доказательство отсутствия виртуализации/интернета на Mac.

Результат сборки — исходный код и шаблон запуска P0. OCI digests и trusted checksum actual Xray ещё не зафиксированы; одинаковый artifact по одному tag не гарантируется. `lab-verify` записывает runtime checksum, но не заменяет сравнение с доверенным upstream digest.

Один remote user проецируется на один несекретный credential record id; отдельно передаётся VLESS UUID из защищённого credential storage. Имя — domain-separated SHA-256 record id, поэтому секрет не появляется в username/lookup URL и исключён из repr DTO. Два устройства или ротация credentials одной подписки не перезаписывают один аккаунт; агрегация личной subscription URL остаётся задачей subscription service. Адаптер сам не реализует долговременную сериализацию и защиту от старого desired state.

## Следующий результат

На Mac с доступным runtime выполнить [LOCAL_LAB](../docs/LOCAL_LAB.md), зарегистрировать два узла/профиль, получить actual image/core inventory и доказать partial delivery через настоящий тестовый туннель. Параллельно можно реализовать наш ledger/outbox; перед продажами закрыть enforcement PoC с full sync/reboot/revoke/lease.

Независимая проверка GPT-6 Astra и внесённые исправления: [отдельный отчёт](independent-review-2026-11-04.md).

Очищенные результаты локальных команд: [stage1-checks](stage1-checks-2026-11-04.txt).
