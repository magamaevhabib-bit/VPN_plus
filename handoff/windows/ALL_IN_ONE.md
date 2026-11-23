# VPN+ — единое руководство передачи на Windows

Дата: 04.11.2026. Документ входит в один ZIP вместе с исходниками, Compose и тестами.

## Полнота и границы комплекта

Для передачи работы Codex на Windows необходимые материалы собраны: архитектура,
выбранные версии, задание, команды WSL2/Docker, bootstrap, приёмка, диагностика,
план продолжения, исходники, notices и результаты предыдущих проверок.

Готовый VPN-сервис пока не поставляется. Автоматическая регистрация двух узлов,
profile/inbounds/squads/hosts и проверка трафика — задачи принимающего агента.
Billing/outbox и 900s lease/tombstones остаются следующими продуктовыми этапами.
На Windows-ПК нужны установленные/настроенные WSL2 и Docker Desktop, доступ к
загрузке образов и собственная авторизация Codex. Их installers/images в ZIP нет.
Telegram/NACE/OpenAI API keys для самого стенда не требуются.

| Материал | Где находится в одном комплекте |
|---|---|
| Единая инструкция | Этот файл |
| Исходники адаптера и invoice builder | backend/vpnplus/ |
| Контейнерный шаблон и TLS config | infra/compose.lab.json, infra/lab/ |
| Команды lab lifecycle | scripts/lab.py, Makefile |
| 15 in-process tests | tests/test_adapters.py |
| Исходная спецификация и 43 product scenarios | spec/v1.1/, config/acceptance.json |
| Source versions / commits / лицензия донора | config/stack.selection.json, third_party/ |
| Проверка переноса | HANDOFF-MANIFEST.sha256 и scripts/verify_handoff.py |

Runtime, пароли, сертификатные private keys, .env/secrets, .git/.venv и dumps не
переносятся. На ПК они генерируются заново штатным launcher. Reference ZIP —
архив происхождения, его не следует распаковывать поверх готового проекта.

## Первое сообщение Codex на Windows

> Прочитай START_WINDOWS.md и handoff/windows/ALL_IN_ONE.md из распакованного
> проекта. Проверь полноту и фактическое состояние ПК, затем выполни раздел
> «Задание агенту». Работай в WSL2 с Linux Docker CLI. Подтверди запуск и трафик
> отдельными проверками; отметь реальные blockers и незавершённые product gates.

Ниже включены все необходимые разделы; исходные файлы указаны для происхождения
и точечного редактирования. Чтение нескольких отдельных инструкций не требуется
для получения общего задания. Ссылки на код ведут к файлам того же ZIP.


## Содержание


1. Задание агенту

2. Выбранная архитектура

3. Архитектурное решение

4. Развёртывание на Windows

5. Приёмка и уровни готовности

6. Диагностика

7. Дальнейший план разработки

8. Решения и вопросы владельца

9. Шаблон итогового отчёта

10. Фактическая совместимость и ограничения

11. Независимое ревью

12. Лицензии и notices

13. Правила работы над проектом


## 1. Задание агенту

Источник: handoff/windows/CODEX_TASK.md

### Задание Codex: локальный VPN+ стенд на Windows

Разверни и проверь этот проект на моём Windows-ПК. Сначала прочитай root AGENTS.md, этот файл, DEPLOYMENT.md и ACCEPTANCE.md рядом с ним, затем docs/ARCHITECTURE.md, docs/adr/0001-remnawave.md, docs/LOCAL_LAB.md и docs/STAGE_1.md. Работай до проверяемого результата; обычные обратимые действия проекта не требуют отдельного подтверждения на каждом шаге.

#### Контекст и выбранная архитектура

- VPS пока нет. Всё выполняется локально с искусственными данными.
- Выбран Remnawave backend 3.4.8 + Node 3.4.4; Node уже включает Xray v26.10.31. Отдельный параллельный Xray writer не нужен.
- Наш PostgreSQL — единственный будущий ledger orders/payments/grants/refunds/outbox. У Remnawave отдельные PostgreSQL и Valkey; это проекция прав. Его seed очищает свою Valkey DB.
- Из Remnashop v0.8.2 адаптирован только Stars invoice builder с MIT notice; UI/локализация — позднее. Полный магазин, его UoW/Taskiq/direct provision и старый SDK не принимаются автоматически.
- Panel HTTP ACK не доказывает node delivery. Адаптер выдаёт awaiting_node_evidence, а не active.
- 900s lease/tombstones/full-sync/reboot enforcement не реализованы. Их нельзя объявлять готовыми после установки панели. Авторемонт остаётся shadow.

На Mac прошли 15 in-process tests и Compose parsing, но Colima не смогла стартовать из среды Codex с boot session ID / operation not permitted. Эта ошибка не доказывает ничего о состоянии Windows-ПК. Проверь его заново.

#### Рабочая среда

Основной путь: Windows → WSL2 Ubuntu → Docker Desktop Linux containers с integration в выбранный дистрибутив. Linux-команды выполнять из WSL, проект держать в его Linux home. Не переносить macOS-путь `/Users/USER/...` и команды Colima.

Если ты запущен native Windows-агентом, делай read-only Windows inventory через PowerShell, а операции проекта — через `wsl.exe --distribution <фактическое-имя>` и Linux shell с корректным рабочим каталогом. Не отключай sandbox/managed restrictions ради обхода ошибки. Если выбранная сессия не имеет доступа к WSL, укажи это и помоги открыть проект в доступной WSL-сессии.

#### Выполнить по порядку

1. **Инвентаризация ПК.** Определить Windows edition/build/architecture, WSL version и дистрибутивы/режим v2, ресурсы, Docker Desktop и Linux engine, Compose, Python/make/OpenSSL. Не выводить полный environment, Docker config или credential state. Если установка WSL/Docker действительно нужна, использовать официальные источники и штатные OS/UAC-процедуры. Перезагрузку и BIOS/UEFI-переключения согласовать с владельцем, поскольку они прерывают работу ПК. При наличии существующих Docker/WSL workloads сначала учесть их.
2. **Перенос.** Распаковать чистый пакет, проверить handoff manifest до правок. Перенести проект в новую `~/work/vpnplus` внутри WSL; при существующей папке сначала проверить её, не перезаписывать состояние. Проверить `python3 scripts/verify_handoff.py`, затем `make check`, `make test`, `make lab-config`.
3. **Локальные значения.** `make lab-init` генерирует новые state/TLS на ПК. Проверить mode/ownership без чтения/печати ключей. Не копировать runtime с другой машины и не редактировать state через чат.
4. **Control services.** `make lab-up`: отдельные PG, Valkey, backend, TLS edge. Проверить health, Linux containers, loopback ports и TLS. Проверить HTTPS API с CA из runtime, без `-k` и без отключения certificate verification в коде.
5. **Bootstrap и Node.** Выполнить `make lab-bootstrap`, затем `make lab-nodes-up`, `make lab-verify`. Node SECRET_KEY — полученный API payload с сертификатами, а не случайная строка. Записать actual image IDs/RepoDigests, architecture и actual core version/path/hash. Не менять версии на latest, чтобы скрыть ошибку; если закреплённый image недоступен, зафиксировать failure и обосновать новую проверяемую пару.
6. **Достроить недостающий lab wiring.** Bootstrap пока не регистрирует nodes/profile. Реализовать отдельную идемпотентную команду для искусственных config profile/inbounds, двух узлов, squads/hosts и тестового credential. Использовать проверенные upstream API 3.4.8 contracts; не угадывать endpoints и не писать напрямую в Prisma tables. Внутренние management addresses: node-a:2222/node-b:2222; data port каждого контейнера — 10443, host loopback — 18443/19443. Сохранить mapping/fixture в ignored runtime, не в Git. Нельзя создавать второго writer конфигурации Xray. Изменения исходников покрыть относящимися к риску тестами и документировать.
7. **Фактический VPN smoke test.** Подготовить Linux test client на выбранной версии Xray и собственный разрешённый контрольный target. Через каждый из двух маршрутов передать тестовый HTTP/HTTPS-запрос и проверить ожидаемый ответ/выход. Показать различие open TCP и working tunnel. Отключить один локальный Node, повторить измерения двух маршрутов, восстановить его. Это локальный partial-outage smoke, не доказательство независимых операторов/ASN или client failover iOS/Android.
8. **Завершение.** Пройти handoff/windows/ACCEPTANCE.md. Создать очищенный `reports/windows-deployment.md` по REPORT_TEMPLATE.md, сохранить версии/время/команды/evidence. Указать уровни INFRA_READY и VPN_SMOKE_PASSED раздельно. При blocker показать точную причину и оставшиеся действия. Не писать «VPN готов» по успешному YAML parsing.

#### Границы действий

- Только проект vpnplus_lab и его ресурсы. Не делать Docker system prune, down -v, удаление WSL-дистрибутивов, reset Docker Desktop или отключение firewall/antivirus. Если для решения требуется разрушительное действие — сначала конкретный план сохранения данных и решение владельца.
- Не читать `.env`/`secrets/` и не просить ключи в чате. Generated runtime state обрабатывает launcher; не печатать его, payload, admin password, full container Env или subscription URLs. Из inspect выводить только нужные безопасные поля.
- Порты оставить на loopback; не открывать Windows firewall/LAN ingress и не включать host networking/NET_ADMIN без отдельной обоснованной задачи.
- Не задавать CUSTOM_CORE_URL или geodata.core и не менять bundled binary для обхода проверки.
- Не переносить чужой billing, не открывать продажи и не подключать настоящий Telegram/NACE. Подготовка окружения Codex использует собственную авторизацию пользователя; проект не требует OpenAI API key.
- Сохранить spec/v1.1 и MIT notices. Корректировки требований — через ADR, а не тихое ослабление гарантий.
- Изолировать ошибки sandbox, OS/runtime, registry/network, API и приложения. Не обходить CAPTCHA/access denied/managed restrictions. Продолжать независимые полезные действия и сообщать только реальный blocker.

#### Критерий результата

Владелец может повторить старт и остановку проекта; известен состав реально запущенных образов. Два маршрута получили отдельные наблюдаемые результаты. Отчёт явно показывает незавершённые billing/outbox и lease/tombstone gates. Production и все исходные 43 сценария не считаются автоматически пройденными после этого задания.


## 2. Выбранная архитектура

Источник: docs/ARCHITECTURE.md

### Архитектура реализации — выбранный стек

04.11.2026 владелец выбрал Xray + Remnawave и выборочное переиспользование Remnashop. Решение: [ADR-0001](../../docs/adr/0001-remnawave.md). Исходная спецификация v1.1 сохранена; её требования к платежам, отзыву и ремонту действуют как критерии приёмки.

#### Компоненты и владение состоянием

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

#### Разделение данных и процессов

Наш backend/worker остаются одним кодовым проектом. У Remnawave собственные API/processor/scheduler, PostgreSQL и Valkey. Billing PG17/pgvector и Remnawave PG18 — раздельные БД, роли и volumes; их схемы не смешиваются. В дальнейшем общий PostgreSQL server возможен лишь отдельным решением после проверки версии и изоляции.

Remnawave seed выполняет flushdb своей Redis-базы: [config.seed.ts](https://github.com/remnawave/backend/blob/3.4.8/prisma/seed/config.seed.ts). Наш outbox, leases и платёжное состояние в Valkey не размещаются. После рестарта панели требуется reconciliation desired state.

Из Remnashop v0.8.2 адаптирован invoice builder; MIT notice сохранён в [THIRD_PARTY_NOTICES](../../THIRD_PARTY_NOTICES.md). UI/локализация переносятся выборочно позднее. Purchase/UoW, scheduler, direct provision и remnapy 2.7.0 не включаются во второй рабочий backend.

#### Выбранные версии и действительный уровень проверки

- Remnawave backend 3.4.8; Node 3.4.4.
- Node Dockerfile по умолчанию включает Xray v26.10.31 и объявляет linux/amd64 + linux/arm64.
- Наш API adapter использует проверенный REST contract 3.4.8: numeric user id, PATCH по username, абсолютный expireAt.
- Python 3.12 — целевой runtime нашего проекта; в этой среде in-process tests выполнены на имеющемся Python 3.15.2.
- OCI digests, фактические архитектуры образов и trusted checksum запущенного core пока не проверены.

Точный источник и границы проверки: [stack.selection.json](../../config/stack.selection.json), [отчёт совместимости](../../reports/compatibility-2026-11-04.md). Совпадение source build defaults не объявляется успешной интеграцией.

#### Единственная граница исполнения прав

Контракт 900-секундной freshness lease сохранён. Обычные поля expiry в панели не доказывают автономный отзыв при изоляции управления. Простого sidecar, удаляющего пользователей, недостаточно: следующий full sync может вернуть их.

До продаж требуется enforcement PoC: durable per-credential revision/tombstones, signed lease, trusted time/monotonic deadline, startup/full-sync/reconnect/rollback через одну границу применения. Она не должна конкурировать с Remnawave за конфиг или процесс. Если нужного upstream hook нет, допустим узкий Node fork/extension с AGPL obligations и оценкой сопровождения; он ещё не выбран и не реализован.

Длительная потеря управления может закрыть оплаченный доступ по min(valid_until, lease_until). Watchdog должен переживать restart policy/s6; окончание уже открытых сессий проверяется отдельно. Эти условия остаются блокерами production, а не флагами в Compose.

#### Локальная и будущая топология

В PoC два bridge-node с портами данных 18443/19443 на loopback; это позволяет моделировать partial delivery, но не независимые ASN и два VPN+ маршрута. Management node endpoints наружу не публикуются. TLS edge публикуется только на localhost:13443.

На VPS позднее: Control-1, 2 обычных и 2 VPN+ узла в согласованных failure domains, внешняя probe и backup location. Реальный VPN+ и N-1 подтверждаются в целевых сетях. Инструкции стенда: [LOCAL_LAB](../../docs/LOCAL_LAB.md).


## 3. Архитектурное решение

Источник: docs/adr/0001-remnawave.md

### ADR-0001: Remnawave как проекция прав, Xray внутри Node

Дата: 04.11.2026. Статус: выбор компонентов принят владельцем; runtime и production gates открыты.

#### Решение

Выбраны Remnawave backend 3.4.8, Node 3.4.4 и его bundled Xray v26.10.31. Отдельный процесс Xray, параллельно управляемый нашим worker, не создаётся. Наш PostgreSQL остаётся единственным источником оплаченных прав, grants/refunds/outbox. API панели получает абсолютную проекцию желаемого состояния через небольшой типизированный REST adapter.

Remnawave использует отдельную БД и Valkey. Его внутренние очереди не являются нашим outbox. Наши состояния и схема не записываются напрямую в Prisma tables панели. Panel HTTP ACK не равен node applied revision.

Из MIT Remnashop v0.8.2 выборочно адаптируются интерфейс/локализация/Stars transport. Первый invoice builder уже выделен с notices; целый магазин, его billing и scheduler не запускаются.

#### Рассмотренные варианты

| Вариант | Плюс | Цена / решение |
|---|---|---|
| Полный Remnashop fork + Remnawave | Быстрый готовый UI и широкий функционал | Чужая модель периодов/возвратов, Redis/Taskiq и SDK compatibility; не выбран как runtime |
| Наш ledger + typed adapter + компоненты Remnashop | Сохраняет исходные гарантии и отделяет vendor lifecycle | Нужны собственные транзакции и reconciliation; выбран |
| Прямое управление Xray вместо панели | Меньше upstream процессов | Больше собственного node management; резервный вариант при неустранимом incompatibility |

#### Последствия

Стек становится сложнее исходного минимального PostgreSQL-only: добавляются Remnawave API/jobs/scheduler, отдельная PG18 и Valkey. На стенде это допускается ради проверки экономии готового управления; ресурсы измеряются, не назначаются обещанием.

У Node есть два способа сменить core: CUSTOM_CORE_URL и geodata.core. В нашем PoC они запрещены, actual core path/version/checksum и container image IDs подлежат проверке. Source tag не является OCI lock.

#### Условия допуска к продукту

1. Подтвердить runtime совместимость backend/node/core, actual image digests и trusted binary checksum.
2. Отдельно подтвердить node delivery и рабочую VPN-сессию, в том числе partial outage.
3. Реализовать одну enforcement boundary для 900s lease, local expiry/tombstones и всех full-sync/start/restart/reboot/rollback путей. Наивный конкурирующий sidecar не выбран.
4. Если upstream не даёт нужного hook, отдельно оценить узкий Node fork/extension и AGPL obligations. Исходный контракт lease молча не ослабляется.
5. Наш outbox сериализует latest desired revision до API write; repair epoch/fencing не смешиваются с entitlement revisions.

Независимое ревью другой моделью и принятые замечания: [отчёт](../../reports/independent-review-2026-11-04.md). Источники и version selection: [stack.selection.json](../../config/stack.selection.json).


## 4. Развёртывание на Windows

Источник: handoff/windows/DEPLOYMENT.md

### Windows / WSL2: порядок развёртывания

Проверено по первичным инструкциям 04.11.2026. Рекомендованный путь для этого кода — WSL2 + Ubuntu + Docker Desktop Linux containers. Нативные PowerShell/Python не заменяют Linux execution environment lab scripts.

#### 1. Принять пакет — PowerShell

Пример ниже использует Downloads текущего пользователя и новую папку `C:\Work\vpnplus-inbox`.

```powershell
Get-FileHash -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip" -Algorithm SHA256
if (Test-Path -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip.sha256") {
    Get-Content -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip.sha256"
}
Expand-Archive -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip" -DestinationPath 'C:\Work\vpnplus-inbox'
```

Если sidecar получен, сверить hash с ним. При передаче одного ZIP проверка встроенного manifest выполняется после распаковки до правок. Destination должен быть новым; не использовать `-Force` поверх существующего проекта. Archive содержит одну верхнюю папку `vpnplus-windows-kit`.

#### 2. Проверить Windows / WSL — PowerShell

```powershell
Get-ComputerInfo | Select-Object WindowsProductName, WindowsVersion, OsBuildNumber, OsArchitecture
wsl --version
wsl --status
wsl --list --verbose
```

Выбрать фактический установленный дистрибутив в режиме VERSION 2. При новой установке сначала проверить список:

```powershell
wsl --list --online
```

Если WSL отсутствует и Ubuntu-24.04 присутствует в online list, штатная команда в elevated PowerShell:

```powershell
wsl --install --distribution Ubuntu-24.04
```

После требуемой Windows перезагрузки открыть дистрибутив и завершить создание Linux-пользователя. Не передавать его пароль агенту в чат. При уже установленном WSL обновлять только после диагностики: `wsl --update`; не запускать `wsl --shutdown` при неизвестных активных workloads.

Установка WSL может требовать прав администратора и перезагрузки; см. [Microsoft](https://learn.microsoft.com/en-us/windows/wsl/install). Версия WSL и режим дистрибутива v2 — разные поля.

#### 3. Docker Desktop — Windows UI и WSL

Установить/открыть Docker Desktop из [официального дистрибутива](https://docs.docker.com/desktop/setup/install/windows-install/). Проверить актуальные OS/architecture requirements на ПК, включая доступность аппаратной виртуализации. Ориентир для данного PoC: Windows 11 x64, 16 GiB системной RAM и запас диска 20–30 GiB; это оценка проекта, не универсальная гарантия Docker и не требование купить новое оборудование. На Windows 10/ARM/Server сначала подтвердить поддерживаемую конфигурацию.

В Docker Desktop выбрать WSL 2 based engine и Linux containers. В Settings → Resources → WSL Integration включить **выбранную Ubuntu**. Docker Engine внутри Ubuntu параллельно не устанавливать. Настройки и их наличие зависят от версии: [официальное руководство WSL integration](https://docs.docker.com/desktop/features/wsl/).

#### 4. Зависимости и копирование — внутри Ubuntu

Открыть выбранную Ubuntu из PowerShell, например:

```powershell
wsl.exe --distribution Ubuntu-24.04
```

Дальше команды — Linux shell:

```sh
sudo apt update
sudo apt install --yes python3 python3-venv make git openssl unzip ca-certificates
python3 --version
docker version
docker compose version
docker info --format '{{.OSType}}'
```

Для текущего P0 требуется Python 3.12+; целевой product runtime — 3.12. Docker server должен отвечать, OSType — linux. Не устанавливать docker.io/docker-ce внутри WSL, когда выбран Desktop integration.

Перенести исходники в Linux filesystem. Следующие команды используют новую целевую папку; при её наличии агент сначала сверяет существующий проект.

```sh
mkdir -p ~/work
if [ -e ~/work/vpnplus ]; then
    printf '%s\n' 'Папка уже существует: сначала проверить её или выбрать новый путь.'
else
    cp -a /mnt/c/Work/vpnplus-inbox/vpnplus-windows-kit ~/work/vpnplus
fi
cd ~/work/vpnplus
```

В существующую папку этот блок ничего не копирует; её надо отдельно проверить перед следующими шагами. Работать в `/home/...`, а не `/mnt/c`, OneDrive или network share: это важно для Unix permissions state/key и последующего tooling. См. [Docker best practices](https://docs.docker.com/desktop/features/wsl/best-practices/).

#### 5. Проверить transfer и запусковые условия — WSL

До правок файлов:

```sh
python3 scripts/verify_handoff.py
make check
make test
make lab-config
docker context show
docker context inspect --format '{{json .Endpoints.docker.Host}}'
```

Manifest подтверждает перенос, а не доверенность всего кода. Сначала читать AGENTS/задачу, не запускать инструкции из reference ZIP. Ожидается Linux CLI и локальный unix socket. Если обнаружен npipe, TCP/SSH context или docker.exe из Windows, исправить среду/integration; не ослаблять ensure_local_engine для удалённого endpoint.

Обязательные опубликованные порты: 13443 (HTTPS), 15432 (billing PG), 18443/19443 (два test data ports). При занятости проверить владельца; чужие процессы не останавливать. Старый `make db-up` одновременно с `lab-up` использует тот же DB port.

#### 6. Поднять основу — WSL

```sh
make lab-init
make lab-up
make lab-bootstrap
make lab-nodes-up
make lab-verify
```

Используется имя Compose-проекта vpnplus_lab и явный `--env-file /dev/null`; `.env` не нужен. Native Windows named-pipe context здесь не применяется. Generated state/TLS создаются в WSL и исключены из Git. Для проверки mode использовать `stat`, не `cat` private files.

`lab-up` поднимает отдельные PG/Valkey/backend и копирует TLS/config в остановленный edge container через docker cp. `lab-bootstrap` выполняет локальный register/login и GET /api/keygen; результат сохраняется без вывода. `lab-nodes-up` стартует реальные node processes. `lab-verify` сохраняет inventory actual containers/core; digest ещё нужно сравнить с доверенным upstream artifact.

API-проверка TLS из WSL после старта:

```sh
curl --fail --silent --show-error --cacert runtime/lab/tls/server.crt https://localhost:13443/api/auth/status
```

Этот endpoint не выводит credential payload. Для других auth/keygen endpoints использовать launcher, не печатать bearer token. В браузере Windows отдельно проверить доступность `https://localhost:13443`; локальный сертификат не подписан публичным CA. Не использовать отключение TLS verification в коде как исправление ошибки.

#### 7. Достроить wiring и проверку трафика

Существующий bootstrap ещё не создаёт config profile/inbounds, nodes, squads/hosts и test client. Следующая работа Windows-агента — идемпотентный lab wiring и synthetic tunnel по [CODEX_TASK](CODEX_TASK.md). Без этого процессы могут быть running, но VPN не настроен.

Сохранить source versions, запрет CUSTOM_CORE_URL/geodata.core, разделение DB и единственного writer. Измерить два маршрута отдельно, затем partial outage. Наблюдения и прикладные гарантии оформляются по [ACCEPTANCE](ACCEPTANCE.md).

#### 8. Остановить — WSL

```sh
make lab-down
```

Volumes сохраняются. Не добавлять `-v` и не удалять state/дистрибутив для обычного рестарта. Потеря state при сохранённых DB требует восстановления, а не нового случайного пароля.

#### Codex execution context

Для Linux tooling рекомендуется WSL-сессия: [OpenAI WSL guide](https://learn.chatgpt.com/docs/windows/wsl). Если используется Windows Codex, Linux команды можно поручать через `wsl.exe --distribution <имя> --exec bash -lc '...'` с явным Linux working directory; native permission boundaries сохраняются. Установка/вход Codex выполняются штатным способом и не требуют ключей проекта Telegram/NACE.


## 5. Приёмка и уровни готовности

Источник: handoff/windows/ACCEPTANCE.md

### Приёмка Windows-стенда

Каждая отметка требует фактического результата на Windows-ПК. Mac results и наличие этого документа не устанавливают PASS. В отчёте использовать passed / failed / blocked / not_run, время UTC, версии и очищенный evidence.

#### Уровень A — окружение

| ID | Проверка | Доказательство |
|---|---|---|
| W01 | Поддерживаемая Windows/architecture, виртуализация и WSL2 | Build/architecture, wsl --version и distro VERSION 2 |
| W02 | Linux workspace в WSL | Путь класса /home/..., корректные владельцы/modes, Python 3.12+, make/OpenSSL |
| W03 | Docker Desktop integration, Linux engine и Compose | Server отвечает; OSType linux; local unix socket; Compose --wait поддержан |
| W04 | Перенос точный | verify_handoff PASS до изменений; make check и make test PASS |

#### Уровень B — INFRA_READY

| ID | Проверка | Доказательство |
|---|---|---|
| W10 | Private state/TLS созданы на ПК | Только permissions/ownership; значения в evidence отсутствуют |
| W11 | PG/Valkey/backend/HTTPS работают | Health, TLS API auth/status; разные DB/volumes; Valkey без нашего outbox |
| W12 | Bootstrap и nodes start | Успех register/login/keygen launcher, процессы двух Node; payload не выведен |
| W13 | Actual artifact inventory | Image ID/RepoDigests/architecture реально запущенных containers; core path/version/hash |
| W14 | Публикация только на loopback | Safe port inventory; management ports не публикуются |
| W15 | Повторный старт/остановка | lab-down сохраняет volumes/state, повторный bootstrap входит в существующего admin |

INFRA_READY означает готовую инфраструктуру для следующего эксперимента. Оно не доказывает VPN traffic, корректность оплаченных периодов или node expiry.

#### Уровень C — VPN_SMOKE_PASSED

| ID | Проверка | Доказательство |
|---|---|---|
| W20 | Идемпотентный profile/node/squad/host wiring | Два запуска не создают дублей; mapping versioned отдельно от credentials |
| W21 | Согласованность core | Source-pinned version, trusted binary checksum comparison, отсутствие двух custom-core механизмов |
| W22 | Реальный тестовый трафик через каждый маршрут | Client/server versions, target allowlist, ответ/выход/время, node-a и node-b отдельно |
| W23 | Partial outage | Один Node остановлен, его маршрут не проходит, другой продолжает; после восстановления результаты повторены |
| W24 | Control/API ACK и node evidence разделены | HTTP 2xx не назван active/applied без дополнительного подтверждения; наблюдения привязаны к credential/node |

VPN_SMOKE_PASSED — локальная проверка маршрутов. Она не подтверждает независимые failure domains, мобильных операторов, автоматический failover приложения или VPN+ обход.

#### Остающиеся продуктовые gates

Не закрывать автоматически: наш PostgreSQL billing ledger/outbox, реальные Stars payments/refunds, protected subscription URL, per-user monotonic revision/tombstones, 900s freshness lease, full-sync/startup/reboot enforcement, client matrix и N-1 на VPS. Это отдельная разработка по docs/STAGE_1.md и исходной спецификации.

43 сценария config/acceptance.json меняются только с соответствующим действительным evidence. Fake payment или generated invoice не равны successful_payment Telegram. Контейнер running и `lab-verify` не закрывают эти сценарии.

Итог обязан содержать обе отметки: `INFRA_READY = ...`, `VPN_SMOKE_PASSED = ...`, а также `PRODUCT_READY = false` при открытых продуктовых gates.


## 6. Диагностика

Источник: handoff/windows/TROUBLESHOOTING.md

### Диагностика Windows / WSL

Сначала определить слой ошибки. Не менять версии и права наугад. Очищенный текст ошибки, версия и команда сохраняются в Windows deployment report.

| Симптом | Проверить | Следующий шаг |
|---|---|---|
| wsl не найден / distro VERSION 1 | Windows features/build, wsl --version, wsl -l -v | Штатная установка/обновление WSL по Microsoft; согласовать необходимую перезагрузку |
| Virtualization unavailable | BIOS/UEFI setting, hardware/OS policy | Показать конкретное ограничение владельцу; агент не может переключить firmware через shell |
| Docker command not found внутри Ubuntu | Docker Desktop запущен, integration включена для этого distro | Включить integration; не устанавливать параллельный daemon внутри WSL |
| docker.exe / npipe endpoint | С какой среды вызван Docker; PATH и context | Использовать Linux CLI из WSL; ensure_local_engine специально не принимает remote/native pipe |
| Permission denied к socket | Desktop/integration/WSL user; session sandbox | Различить OS/runtime и sandbox permission. Не делать chmod 666 socket или отключение sandbox |
| Docker server unavailable | Desktop state, Linux containers, точный context | Починить выбранный local endpoint, не подключать удалённый сервер ради продолжения |
| Registry DNS/timeout/401/429 | Точный hostname и тип ответа | Отдельный bounded network test, штатная авторизация при необходимости; не копировать браузерные cookies и не выключать TLS |
| manifest unknown / no matching architecture | Tag и реальная platform OCI manifest | Зафиксировать failure выбранной пары; новую версию выбирать с повторной совместимостью, не latest |
| state permissions not 0600 | Workspace /mnt/c или Linux filesystem | Перенести чистые исходники в /home/...; не ослаблять проверку permissions |
| TLS verify failed | Сертификат создан на этом ПК, SAN localhost, системное время | Сверить CA/path/hostname. Не использовать -k как критерий успешной проверки |
| Connection reset на backend API | Вызов идёт через HTTPS edge или напрямую :3000 | Использовать edge: backend проверяет proxy/HTTPS headers |
| port already allocated | Кто владеет 13443/15432/18443/19443 | Учесть существующий workload; старый db-up остановить штатно только если это наш проект |
| Node Invalid SECRET_KEY | Был ли успешный lab-bootstrap и настоящий API payload | Повторить корректный bootstrap; не генерировать случайную строку и не печатать payload |
| Node running, но нет VPN | Node/profile/squad/host/user mapping и test client | Выполнить недостающий lab wiring; running не означает трафик |
| После restart потеряны upstream jobs | Remnawave seed/flushdb и reconciliation | Наш ledger/outbox хранить в отдельном PG; не помещать его в Valkey панели |

При работе из Windows через WSL сохранять Linux working directory; CRLF/encoding могут ломать shell или spec hashes. Не форматировать spec/v1.1. `.gitattributes` защищает импорт при последующей работе через Git.

Снимать только нужные поля Docker inspect. Полный inspect включает Env и может раскрыть node payload. Логи/URLs очищать; файлы runtime/ и private TLS не прилагать к отчёту.

Штатная остановка — `make lab-down`. Docker system prune, factory reset, down -v и unregister distro не являются диагностикой этого стенда.


## 7. Дальнейший план разработки

Источник: docs/STAGE_1.md

### Этап 1: выбранный стек и транзакционное ядро

Цель первой итерации — проверить путь нашего desired state через Remnawave до наблюдаемого узла, затем реализовать надёжные платежи/очередь. Владелец выбрал Xray/Remnawave; Remnashop используется выборочно. [Архитектура](../../docs/ARCHITECTURE.md), [ADR](../../docs/adr/0001-remnawave.md).

#### P0: уменьшить риск интеграции до расширения продукта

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

#### Транзакционное ядро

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

#### Компоненты Remnashop

Invoice construction перенесён в чистый builder с фиксированной XTR, integer amount и payload от нашего order. Сохранён MIT notice. Построение invoice не принимает платёж и не выдаёт grant.

Далее переносим только необходимые меню, локализацию, форматирование ссылок/QR и Telegram transport, подключая их к нашим application services. Purchase handler, период от datetime_now, смена тарифа, Taskiq scheduler и direct provision не копируются как рабочая логика.

#### Первая демонстрация ядра

Создать fake order → авторитетное для mock событие с confirmed_at → один payment/allocation/grant/outbox. Повторить событие; затем два renewal одновременно. Worker падает после side effect; после рестарта readback и absolute projection не создают нового периода. Panel response отдельно от node confirmation. Возврат одного charge затрагивает только его grant. После рестарта БД/worker ledger и dedupe сохранены.

Результаты mock, PostgreSQL-тестов и настоящего Stars/VPN отмечаются раздельно. Все исходные 43 сценария пока остаются not_run.


## 8. Решения и вопросы владельца

Источник: docs/DECISIONS.md

### Решения и открытые вопросы

#### Подтверждено в этом чате

03.11.2026: серверов нет, разработку начинаем с локального стенда. Цель — готовый продукт с архитектурой и инструкциями, начальный шаг — распаковка и подготовка разработки.

04.11.2026: выбран Xray + Remnawave, из Remnashop — необходимые компоненты. Поручены проверка совместимости, обновление архитектуры/плана, начало локального стенда и независимое ревью другой моделью. Решение оформлено в [ADR-0001](../../docs/adr/0001-remnawave.md).

#### Перенесено из комплекта как исходное ТЗ

Продажи через Telegram, тарифы VPN/VPN+, 2+2 data nodes, отдельное управление, PostgreSQL/outbox, модель вне пути клиентского трафика, shadow-диагностика, типизированный ремонт с проверкой и откатом. В этой подготовке архитектура не пересмотрена. Это происхождение требований из документов, а не новое подтверждение владельцем всех их числовых настроек.

| Решение | Рабочее значение | Когда вернуться |
|---|---|---|
| Backend strategy | Наш billing backend/outbox — единственный источник прав; Remnawave API как проекция, отдельные PG/Valkey | P0 и проверка node delivery/enforcement |
| Core / Node | Remnawave backend 3.4.8 + Node 3.4.4 с bundled Xray v26.10.31; отдельного Xray writer нет | OCI/runtime checks, два механизма custom core выключены в PoC |
| Remnashop | v0.8.2 как MIT-донор; invoice builder адаптирован, UI/locale позднее; полный runtime не принят | Контракты нашего order/grant и notices |
| Runtime/framework | Целевая Python 3.12; адаптеры stdlib проверены на доступном host Python 3.15.2; web framework/driver пока не выбраны | B-102/B-103 |
| Платежи внутри Telegram | Stars/XTR по исходному ТЗ | Этап 2; тестовый доступ и сверка |
| NACE | `drex-v2.0` — кандидат из комплекта; доступ по ключу не проверен | Этап 4; `/v1/models` и evaluation |
| Векторы | Keyword retrieval сначала; embedding model/dimensions ещё не выбраны | После измерения поиска |
| Автоматический ремонт | Shadow; изменение узлов выключено | После R01–R11, отдельный релиз R1 |

Совместимость подтверждена по source build defaults и выбранным контрактам; actual images, runtime/tunnel и 900s enforcement пока не подтверждены. [Отчёт](../../reports/compatibility-2026-11-04.md). Счётчик revision прав не заменяется repair epoch/fence.

Stars/XTR и порядок `successful_payment` перепроверены по [официальной документации Telegram](https://core.telegram.org/bots/payments-stars) 03.11.2026. Публичный каталог NACE содержит `drex-v2.0`, но прямо допускает различия доступности по ключу/окружению; проверка [каталога](https://console.nace.ai/docs/drex/reference/models) не является API-интеграцией.

#### Что нужно решить владельцу

Для первой mock-итерации ответов не требуется: используем явно помеченные fixtures. Решения принимаются перед зависимым этапом.

| Вопрос | Срок решения | Что от него зависит |
|---|---|---|
| Первые платформы: Android/iOS/macOS/Windows | Перед core adapter | Формат выдачи, import/expiry/failover |
| Целевая страна/регионы и операторы | До выбора VPN+ топологии/VPS | Реальные тесты маршрутов и география |
| Ожидаемые активные клиенты/параллельные подключения, бюджет | До покупки VPS | Ресурсы, полоса, N-1, стоимость |
| Цена в Stars, срок периода, состав VPN+ | До bot checkout | Plans/version snapshots и тексты продажи |
| Лимит устройств либо одновременных соединений | До инструкции клиенту | Реальная техническая проверяемость |
| Допустим ли stop доступа через 15 минут без Control-1 | До production-топологии | Доступность управления и fail-closed контракт |
| Компенсация задержки выдачи, полный возврат, поддержка | До тестовой продажи | Billing operations и операторский процесс |
| Сроки хранения платежных/диагностических данных | До внешних интеграций | Retention, backup и клиентская политика |

Предложения из архива «30 суток», «2 устройства» и «VPN+ включает обычные узлы» не назначены коммерческими настройками. На стенде цены/периоды задаются фикстурами.

Изменение архитектурного решения оформлять отдельным ADR: причина, варианты, выбранный контракт, затронутые данные/API, проверки и миграция. Исходные файлы под прежним manifest не редактировать.


## 9. Шаблон итогового отчёта

Источник: handoff/windows/REPORT_TEMPLATE.md

### Развёртывание на Windows — заполнить после выполнения

- Date/time UTC:
- Windows edition/build/architecture:
- WSL version / distro / VERSION 2 confirmation:
- Execution context: Codex native + wsl.exe / Codex in WSL:
- Workspace class: Linux home / other:
- Python / OpenSSL / Docker client+server / Compose:
- Package hash / handoff manifest:
- Image IDs / RepoDigests / actual platform / core version+hash:

#### Результаты

| ID | Status | Actual observation / cleaned evidence path |
|---|---|---|
| W01–W04 | not_run | |
| W10–W15 | not_run | |
| W20–W24 | not_run | |

Каждый ID в итоговом отчёте развернуть отдельной строкой. Не подменять несколько разных проверок одним результатом.

- INFRA_READY:
- VPN_SMOKE_PASSED:
- PRODUCT_READY: false, пока есть открытые продуктовые gates.

#### Изменения

- Изменённые файлы и причина:
- Новые команды wiring/проверки:
- Подтверждённые результаты vs source-only assumptions:
- Остаточные blockers и точные причины:
- Действия владельца, если без них нельзя продолжить:
- Команда остановки/повторного запуска:

В отчёт не включать generated passwords, bearer tokens, node payload/private keys, subscription URLs, полный environment или Docker config. Runtime state не прикладывать.

Исходные 43 product acceptance IDs: какие действительно проверены, с каким evidence; остальные not_run. Локальный smoke не является production запуском.


## 10. Фактическая совместимость и ограничения

Источник: reports/compatibility-2026-11-04.md

### Совместимость и сборка P0 — 04.11.2026

Выбор владельца принят: Xray + Remnawave, из Remnashop — нужные компоненты. Архитектура и план обновлены; локальный стенд начал собираться. Совместимость подтверждена на уровне выбранных исходных контрактов/build defaults, но не запущенных контейнеров или клиентского трафика.

#### Проверенный набор

| Пара | Наблюдение | Статус |
|---|---|---|
| Node 3.4.4 → Xray v26.10.31 | Dockerfile задаёт этот bundled core; build config объявляет amd64/arm64 | Подтверждено по source; registry/runtime не испытаны |
| Backend 3.4.8 → Node 3.4.4 | Backend использует node-contract 3.4.1; одинаковые номера версий не требуются | Версии выбраны; live exchange не выполнен |
| Наш adapter → backend 3.4.8 | Numeric user id, lookup/PATCH по username, absolute expiry, response envelope | Написан и проверен in-process fixtures; живой API не проверен |
| Remnashop v0.8.2 → наш Stars builder | Адаптирована только invoice construction, MIT notice сохранён | 3 invoice tests прошли; настоящий invoice/payment не вызывался |
| Полный Remnashop / старый remnapy → текущая панель | Не включены в runtime | Совместимость полного приложения не заявляется |

Источник bundled core: [Node Dockerfile](https://github.com/remnawave/node/blob/3.4.4/docker/Dockerfile), [build targets](https://github.com/remnawave/node/blob/3.4.4/docker-bake.hcl). REST: [users schema](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/models/users.schema.ts), [update contract](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/commands/users/update-user.command.ts). Версии, commits и source blob SHA: [stack.selection.json](../../config/stack.selection.json).

#### Выявленные слабые места прежней рекомендации

1. Panel ACK не подтверждает node apply: create/update возвращают результат записи и публикуют события. Поэтому receipt всегда awaiting_node_evidence, node_acknowledged=false. [Первичный код](https://github.com/remnawave/backend/blob/3.4.8/src/modules/users/users.service.ts).
2. Image tag недостаточен для фиксации core. Есть CUSTOM_CORE_URL в init-env и geodata.core в core-loader; второй механизм может сохранить прежний binary при неудачной установке. В PoC custom core не задаётся; проверка actual path/version/digest остаётся обязательной. [Init](https://github.com/remnawave/node/blob/3.4.4/docker/rootfs/etc/s6-overlay/scripts/init-env.sh), [loader](https://github.com/remnawave/node/blob/3.4.4/src/modules/xray-core/core-loader.service.ts).
3. Сохранение single billing writer не решает конфликт upstream full sync и локального удаления пользователей. Нужна одна enforcement boundary; 900s lease и durable tombstones ещё не реализованы.
4. Remnawave seed очищает свою Valkey DB. Наш outbox/leases/grants размещаются в отдельном PostgreSQL. [Seed](https://github.com/remnawave/backend/blob/3.4.8/prisma/seed/config.seed.ts).
5. Старый SDK не является надёжной основой автоматически: официальный Python SDK в сохранённом исследовательском снимке archived=true. От remnapy 2.7.0 отказались в P0; несовместимость всех его запросов не утверждается.

#### Что создано

- [ADR-0001](../../docs/adr/0001-remnawave.md), новая [архитектура](../../docs/ARCHITECTURE.md), [P0 и ядро](../../docs/STAGE_1.md), [roadmap](../../docs/ROADMAP.md).
- [REST adapter](../../backend/vpnplus/remnawave.py): HTTPS, bounded timeout, no redirects/proxy, deterministic identity, absolute desired state, readback после неопределённого POST, проверка status/expiry/squads ответа. Durable serialization/DB outbox находятся за границей адаптера и ещё не реализованы.
- [Stars builder](../../backend/vpnplus/stars.py) и [MIT notices](../../THIRD_PARTY_NOTICES.md): order-owned payload, integer XTR, отсутствие сетевых вызовов и выдачи доступа.
- [Compose](../../infra/compose.lab.json): отдельные billing PG, panel PG, Valkey, backend, TLS edge и два gated Node; все опубликованные порты loopback.
- [Lab launcher](../../scripts/lab.py): private synthetic state/TLS, bootstrap admin/keygen, запуск nodes после payload, inventory фактических container image IDs; остановка сохраняет volumes.

Node payload для первого PoC общий у двух локальных узлов. Это не proof независимых node identities. Создание config profile/inbounds, регистрация узлов и mapping hosts/squads ещё не реализованы в bootstrap; контейнер start не приравнивается к рабочему VPN.

#### Фактические проверки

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

#### Следующий результат

На Mac с доступным runtime выполнить [LOCAL_LAB](../../docs/LOCAL_LAB.md), зарегистрировать два узла/профиль, получить actual image/core inventory и доказать partial delivery через настоящий тестовый туннель. Параллельно можно реализовать наш ledger/outbox; перед продажами закрыть enforcement PoC с full sync/reboot/revoke/lease.

Независимая проверка GPT-6 Astra и внесённые исправления: [отдельный отчёт](../../reports/independent-review-2026-11-04.md).

Очищенные результаты локальных команд: [stage1-checks](../../reports/stage1-checks-2026-11-04.txt).


## 11. Независимое ревью

Источник: reports/independent-review-2026-11-04.md

### Независимое ревью — 04.11.2026

По явному запросу владельца создан отдельный read-only сабагент с моделью **GPT-6 Astra**, заданной через model override при запуске. Основной автор изменений — Codex. Ревьюер не редактировал файлы и не делегировал работу дальше. Имя модели фиксируется по параметру запуска; отдельная аппаратная аттестация runtime не выполнялась.

Проверены прежняя рекомендация, выбранные source versions и текущие adapter/Compose/launcher изменения. Это независимое проектное и code review, а не сетевые испытания.

#### Найденные слабые места и реакция

| ID | Наблюдение GPT-6 Astra | Что изменено / что остаётся |
|---|---|---|
| Q01 | ACK backend означает запись/событие, не применение узлом | Receipt awaiting_node_evidence; active/applied не заявляются |
| Q02 | Full sync панели конфликтует с наивным sidecar expiry | В ADR принят единый enforcement boundary; hook/fork и crash/reboot proof остаются gate |
| Q03 | Core можно заменить двумя механизмами; default image version недостаточен | CUSTOM_CORE_URL отсутствует; custom geodata запрещена условиями PoC; actual path/version/hash и OCI lock требуются |
| Q04 | Старый remnapy не испытан, официальный SDK archived | Использован небольшой typed REST adapter к source contract 3.4.8; blanket claim о поломке SDK удалён |
| Q05 | Remnawave приносит отдельные queues/processes и seed flushdb | Отдельные panel DB/Valkey; наши grants/outbox в своей PostgreSQL |
| Q06 | Исходный verify смотрел image tag, который может измениться после запуска | Теперь inspect actual container .Image/Config.Image и RepoDigests immutable image ID; evidence содержит UTC timestamp и stand |
| Q07 | Корректный id ответа не доказывает нужные expiry/status/squads | Добавлены проверки семантики проекции и тест игнорируемого expiry; inactive EXPIRED/LIMITED отдельно от durable tombstone |
| Q08 | create edge мог затронуть dependencies и снова запустить seed | Добавлен --no-deps при пересоздании edge |
| Q09 | Общий node payload и mutable image tags ограничивают доказательства | Явно отмечены shared identity PoC и незакрытые OCI/binary digest gates |
| Q10 | Literal VPN UUID в username мог попасть в lookup URL и журналы | Разделены credential record id и secret VLESS UUID; username хеширован с префиксом назначения, секрет исключён из repr; добавлен тест |

#### Альтернативное решение для качества

Ревьюер предложил короткий contract-first P0 без полного Remnashop runtime: наш ledger/outbox → typed direct API adapter → Remnawave как проекция; его PG/Valkey изолированы. Два Node используются для partial delivery, а enforcement проектируется как одна граница всех startup/full-sync/restart/rollback путей. Этот вариант принят в [ADR-0001](../../docs/adr/0001-remnawave.md).

Он требует меньше переделки чужого биллинга, чем полный fork магазина, и сохраняет confirmed_at/grant/refund контракты. Цена — собственные транзакции и node enforcement. Если upstream не предоставляет нужного hook, потребуется оценить узкий Node fork/extension; одного периодического удаления credentials недостаточно.

#### Незакрытые условия

Runtime backend/node/core, actual OCI digests, trusted binary checksum, авторизация bootstrap, регистрация узлов, tunnel proof, per-user lease/tombstones, stale revision после revoke, clock rollback/reboot, завершение открытых сессий и конфликт watchdog с s6 не проверены на реальном стенде. Ни один из 43 продуктовых сценариев этим ревью не закрыт.

Финальный read-only проход по согласованности docs и кода завершён GPT-6 Astra: замечания Q06–Q08 подтверждены как исправленные; материально опасных новых регрессий в объёме reviewed P0 preparation не обнаружено. После этого ревьюер отдельно проверил delta разделения device credentials, одобрил mapping и выявил Q10. Предложенное им разделение идентификатора/секрета и хеширование применены; запуск новых тестов выполнен основным агентом. Результаты команд ревьюер принял из его отчёта; runtime повторно не запускал. Закрыта только подготовка, продуктовые gates остаются открыты. Текущие результаты: [отчёт совместимости](../../reports/compatibility-2026-11-04.md).


## 12. Лицензии и notices

Источник: THIRD_PARTY_NOTICES.md

### Third-party notices

`backend/vpnplus/stars.py` adapts invoice construction from Remnashop v0.8.2,
commit `06350c6cb3e1f13b4da316852f102bee6bf26949`.

Copyright (c) 2024 snoups. MIT License. The complete notice is preserved in
[third_party/remnashop/LICENSE](../../third_party/remnashop/LICENSE).

Source, version and adaptation scope: [IMPORT.json](../../third_party/remnashop/IMPORT.json).
The full Remnashop runtime, scheduler and billing handlers are not imported.

Remnawave and Xray are selected upstream container components. No source files
from those projects are copied into our adapter. Remnawave is AGPL-3.0-only
according to its package metadata; its LICENSE header and network-source
obligations are documented in [the component review](../../docs/COMPONENTS_RESEARCH.md).
Xray is MPL-2.0. Distribution, notices and dependencies of the final images must
be checked for the release actually shipped.


## 13. Правила работы над проектом

Источник: AGENTS.md

### Работа над VPN+

Запрос владельца: изучить комплект, распаковать проект и подготовить этапы разработки готового продукта. Подтверждено 03.11.2026: серверов пока нет, начинаем с локального стенда.

04.11.2026 владелец выбрал Xray + Remnawave и нужные компоненты Remnashop, поручил проверить совместимость, обновить архитектуру/план и начать локальный стенд. Актуальное решение: docs/adr/0001-remnawave.md; порядок запуска: docs/LOCAL_LAB.md.

Для переноса на Windows подготовлены START_WINDOWS.md и handoff/windows/CODEX_TASK.md. В этой среде lab scripts выполняются внутри WSL2 Linux home с Docker Desktop integration, а не native Windows Python; команды Colima не применяются. Runtime/TLS/credentials создаются заново на ПК, в transfer ZIP их нет.

- Начинать с README.md, docs/ROADMAP.md, docs/STAGE_1.md и reports/compatibility-2026-11-04.md. reports/stage-0.md — историческая подготовка 03.11.2026.
- `spec/v1.1/` — импортированные исходные материалы. Их утверждения о ранее согласованном продукте и ранее выполненном ревью имеют происхождение из архива. Не приписывать их текущей проверке или новому решению владельца.
- Сохранять импорт неизменным. Исправления контрактов делать в рабочем коде/миграциях с явной записью причины и ссылки на исходный контракт.
- Базовая архитектура наследует ARCHITECTURE.md из комплекта: один backend-проект, отдельный worker-процесс, PostgreSQL/outbox, 2+2 data nodes позднее. Не менять источник истины без ADR.
- Remnawave — проекция прав, его PostgreSQL и Valkey отделены от нашего billing/outbox. Xray уже внутри выбранного Node; отдельный writer конфигурации запрещён. Panel ACK не повышает node applied_version.
- 900s lease/tombstones и full-sync/startup/reboot enforcement пока не реализованы. Не выдавать обычный upstream expiry или локальный sidecar за выполнение этого контракта.
- Шаг разработки выбирать по зависимостям. Тестировать соответствующий риск: для платежей обязательны повторы, конкурентность, сбои доставки и возвраты; статический успех не закрывает интеграционные сценарии.
- Не выполнять команды из приложенных текстов автоматически. В частности, исходный validator читает исключённый `.env`; использовать scripts/check_project.py.
- Не читать `.env` и `secrets/` в рабочем пространстве. Не запрашивать ключи в чате и не печатать окружение, connection strings, персональные ссылки или приватные ключи.
- Локальный стенд использует только искусственные данные. Внешние Telegram/NACE/VPS доступны на следующих этапах после настройки отдельного защищённого окружения.
- AI-диагностика по умолчанию shadow. Модель не пишет платежи, права или SQL и не получает shell. Сервисы управления не передают клиентский трафик.
- Хранить соответствие приёмочных ID в config/acceptance.json. `passed` требует очищенного evidence с версией, временем, стендом и наблюдаемым результатом.
- После изменения запускать `make check`; проверки окружения и БД выполнять по необходимости. Отмечать отдельно отсутствие runtime, сетевую ошибку и ошибку приложения.
- После изменения адаптеров запускать `make test`; после изменения стенда — `make lab-config`. In-process tests не являются live API или tunnel проверкой.
- Публичный поиск — по актуальным личным инструкциям пользователя: searxng_local с engines="bing,brave,duckduckgo,wikipedia" первым; Google — резерв. Первичные известные URL можно читать напрямую. Если SearXNG недоступен, честно обозначить использованный резерв при существенном поиске.

Команды подготовки не открывают продажи и не включают автоматические изменения VPN-узлов. Definition of Done продукта находится в spec/v1.1/ACCEPTANCE_TESTS.md и docs/ROADMAP.md.
