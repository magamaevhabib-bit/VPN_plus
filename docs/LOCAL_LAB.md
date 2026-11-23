# Локальный стенд Xray / Remnawave

Для Windows использовать [отдельную инструкцию передачи](../handoff/windows/README.md). Команды Colima ниже относятся только к Mac; в Windows основной путь — WSL2 + Docker Desktop.

Стадия: сборка P0. Compose parsed и adapter tests прошли; фактические контейнеры пока не запущены из-за ограничений среды Codex. Состав: billing PG17/pgvector, отдельные Remnawave PG18 и Valkey, backend 3.4.8, HTTPS edge и два Node 3.4.4 с Xray v26.10.31.

## Проверки без VM

```sh
cd '/Users/USER/Documents/vpn+'
make check
make test
make lab-config
make lab-init
```

`lab-config` использует искусственные подстановки, не читает .env и не печатает resolved config. `lab-init` создаёт только сгенерированное локальное состояние и self-signed TLS: runtime/lab/state.json и TLS key имеют mode 0600, директория — 0700. Эти значения не предназначены для внешних сервисов. Runtime исключён из Git. Приватные значения не выводятся.

Наш адаптер использует HTTPS с проверкой сертификата, bounded timeout, отключёнными redirect и ambient proxy. Он не использует старый Python SDK. In-process tests не проверяют живую панель или VPN.

## Запуск на Mac с доступной виртуализацией

```sh
colima start vpnplus-dev --cpus 2 --memory 4 --disk 10 --root-disk 10 --activate=false --ssh-config=false --ssh-agent=false --mount none --template=false
docker context ls
DOCKER_CONTEXT=colima-vpnplus-dev make lab-up
DOCKER_CONTEXT=colima-vpnplus-dev make lab-bootstrap
DOCKER_CONTEXT=colima-vpnplus-dev make lab-nodes-up
DOCKER_CONTEXT=colima-vpnplus-dev make lab-verify
```

Использовать локальный context, созданный Colima. `lab-up` отказывается от TCP/SSH remote Docker endpoints. Начальная оценка 4 GiB RAM/2 CPU относится к тестовой VM; достаточность ещё не измерена. Профиль сейчас показан Broken: если команда вновь завершается boot session ID / operation not permitted, исправляется доступ runtime в обычной среде Mac, а успех запуска не заявляется.

Порядок запуска: PG + Valkey → Remnawave migration/seed → HTTPS edge → регистрация/логин созданного локального admin → GET /api/keygen → profile nodes. Node SECRET_KEY содержит сертификаты и приватный ключ; случайная строка его не заменяет.

Встроенный seed панели обслуживает только её БД и очищает только её Valkey. Наши billing migrations намеренно не запускаются автоматически. Первого admin создаёт локальный bootstrap, не Prisma seed.

TLS/config для edge передаются docker cp в отдельный остановленный контейнер; host mounts не нужны даже с Colima --mount none. Они не встраиваются в дистрибутивный image. HTTPS проверяется клиентом через сгенерированный server.crt. В браузере сертификат локальный и не принадлежит публичному CA.

## Границы текущей сборки

- HTTPS публикуется только на localhost:13443; billing PG — 127.0.0.1:15432. Старый `make db-up` и новый `lab-up` одновременно используют один порт, поэтому запускается один вариант.
- Management port узлов не публикуется; data ports — 127.0.0.1:18443 и 19443. Bridge topology на Mac ещё не испытана и не является тестом разных операторов.
- Nodes start означает работающий процесс, а не регистрацию узла в панели или прохождение трафика. API bootstrap пока получает только admin session и node payload. Создание профиля/inbounds, регистрация двух узлов, squad/host mapping и synthetic tunnel входят в следующий B-101f.
- Один seed-generated node payload используется обоими локальными узлами. Это искусственный PoC; независимая node identity/revocation для production остаётся отдельной проверкой.
- CUSTOM_CORE_URL отсутствует в Compose; geodata.core через profile/config не разрешается в эксперименте. Runtime path/version inventory должен обнаружить подмену, но это не постоянно действующая policy enforcement.
- `lab-verify` берёт image IDs реально созданных контейнеров и их RepoDigests, а не текущее значение image tag. Также записывает core path/version/SHA-256. Trusted upstream binary checksum ещё надо получить и сравнить. Данные сохраняются в reports/lab-runtime.json только после успешного запуска команды.
- Нет работающего billing API/worker, локального lease scheduler или авторемонта. Отдельного платежного Remnashop runtime нет. Настоящие Telegram/NACE ключи не требуются.

Tags в шаблоне не заменяют digest lock. Во время первого успешного pull/start зафиксировать OCI digests/architecture и сформировать immutable deployment lock. Не считать шаблон Compose воспроизводимой идентичной сборкой до этого шага.

## Остановка

```sh
DOCKER_CONTEXT=colima-vpnplus-dev make lab-down
```

Останавливается только проект vpnplus_lab; volumes сохраняются. Команда не удаляет DB или state. После потери локального state при сохранённых DB bootstrap не должен создавать нового admin или молча сбрасывать данные — требуется процедура восстановления.

План и доказательства: [STAGE_1](STAGE_1.md), [совместимость](../reports/compatibility-2026-11-04.md), [независимое ревью](../reports/independent-review-2026-11-04.md).
