# Локальная разработка

С 04.11.2026 основной стенд — [Xray / Remnawave P0](LOCAL_LAB.md): `make test`, `make lab-config`, затем lab-up/bootstrap/nodes-up. Инструкции отдельной БД ниже сохранены для первоначального SQL smoke check. `db-up` и `lab-up` используют один loopback DB port и запускаются по отдельности.

Рабочая папка: `/Users/USER/Documents/vpn+`. Для команд ниже нужен переход в неё. Пути с `+` не требуют специальных настроек; кавычки сохраняем для переносимости.

```sh
cd '/Users/USER/Documents/vpn+'
make check
make doctor
```

`make check` работает без сети и без Python packages. `make doctor` проверяет наличие инструментов и готовность локального контейнерного runtime; ничего не устанавливает и не запускает. Отсутствие Docker server не мешает изучению документов и offline checks.

## Полная валидация JSON Schema

Используется Draft 2020-12 и явный `FormatChecker`, поскольку один `format` в JSON Schema не включает проверку автоматически: [документация jsonschema](https://python-jsonschema.readthedocs.io/en/stable/validate/). Разрешение `$ref` ограничено локальным registry; сеть валидатору не нужна.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
make check-schemas
```

Проверяются пять meta-schemas и три соответствующих примера: HealthEvent, RepairDecision, Runbook. Для RepairPlan/ExecutorCommand исходных примеров нет; golden vectors входят в B-501. `nace-request.json` не объявляется проверенным ответом или запросом провайдера по локальной схеме.

Если установка dependencies не удалась, полная валидация отмечается `not_run`. Нельзя заменять её JSON parsing и ставить `passed`. Полный resolved lock зависимостей потребуется в B-101.

## PostgreSQL/pgvector

Конфигурация: [infra/compose.local.json](../infra/compose.local.json). Образ `pgvector/pgvector:0.8.7-pg17-bookworm` указан в [upstream списке тегов](https://github.com/pgvector/pgvector#docker). Registry pull, digest и patch-версия самого PostgreSQL записываются при фактическом запуске; этот тег не считается immutable production lock.

Нужен работающий Docker-compatible engine. На этом Mac найдены Colima и standalone `docker-compose`; наличие CLI не означает запущенный engine. Для проекта была предпринята попытка создать отдельный `vpnplus-dev` без host mounts и смены активного Docker context. Среда выполнения отказала на чтении boot session ID (`operation not permitted`); рабочая VM не подтверждена. Существующие профили `ka-reference-test` и `searxng` показаны Colima как Broken, их восстановление не относится к этому проекту.

Следующий шаг в обычном Terminal Mac при доступной виртуализации:

```sh
colima start vpnplus-dev --cpus 2 --memory 2 --disk 10 --root-disk 10 --activate=false --ssh-config=false --ssh-agent=false --mount none --template=false
docker context ls
```

После старта выбрать локальный context созданного профиля в окружении команды, например `DOCKER_CONTEXT=colima-vpnplus-dev make db-up`. Использовать то же значение для `db-check`, `db-down` и `doctor`. Если runtime ещё требует загрузки VM/image, нужна доступная сеть. Скрипт отказывается работать с удалёнными Docker endpoints. Команды проекта не устанавливают VM и не меняют системный PostgreSQL.

```sh
make db-config
make db-up
make db-check
make db-down
```

Скрипт предпочитает `docker compose`, затем `docker-compose`; всегда использует отдельное имя проекта `vpnplus_local`, фиксированный compose file и `--env-file /dev/null`. Не загружаются `.env` и чужие Compose configs.

`db-up` создаёт только PostgreSQL/pgvector с собственным named volume. Порт опубликован на `127.0.0.1:15432`. Пользователь/пароль в compose — открытые искусственные local credentials, они не подходят для VPS или внешних данных. Dev database создаётся пустой: исходная SQL не выполняется автоматически.

`db-check` запускает независимый одноразовый PostgreSQL-контейнер без host port и постоянного volume, передаёт ему SQL-спецификацию и проверочный SQL, затем удаляет только этот тестовый контейнер. Это проверка выполнения DDL и нескольких ограничений; не проверка всей бизнес-логики, migration downgrade или клиентского VPN. Не добавлять автоматический mount исходного SQL в `docker-entrypoint-initdb.d` рабочей БД.

`db-down` останавливает контейнер и сохраняет данные. Автоматического удаления тома нет. Для повторной проверки схемы используется новый одноразовый контейнер.

## Фактические ограничения подготовки

Установка `jsonschema[format-nongpl]==4.26.0` в `.venv` не завершилась: в sandbox был DNS failure к PyPI, повтор вне sandbox вернул отсутствие доступного дистрибутива. При этом страница версии на PyPI доступна через web-инструмент. Это разные маршруты доступа; такой результат не доказывает отсутствие интернета на Mac. Пакет не установлен, полного dependency lock пока нет, `make check-schemas` корректно возвращает `BLOCKED`.

`make db-config` прошёл на Docker Compose 5.6.1. `make db-check` остановился до запуска контейнера, потому что engine недоступен. Нельзя отмечать исходную SQL, constraint smoke checks или какой-либо продуктовый сценарий как прошедший.

## Рабочий цикл

Задача из roadmap → контракт и её зависимости → реализация → относящиеся к риску unit/integration tests → воспроизводимый evidence → обновление статуса. Для этапа 1 достаточно mock payments/nodes, но транзакции и блокировки проверяются на PostgreSQL.

В [inventory template](../config/inventory.example.json) нет адресов и секретов. Реальные хосты добавляются после выбора географии/бюджета в приватный inventory. В журнал и Git попадают только очищенные доказательства. Шаблон отчёта: [EVIDENCE_TEMPLATE](../reports/EVIDENCE_TEMPLATE.md).
