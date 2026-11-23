# Windows / WSL2: порядок развёртывания

Проверено по первичным инструкциям 04.11.2026. Рекомендованный путь для этого кода — WSL2 + Ubuntu + Docker Desktop Linux containers. Нативные PowerShell/Python не заменяют Linux execution environment lab scripts.

## 1. Принять пакет — PowerShell

Пример ниже использует Downloads текущего пользователя и новую папку `C:\Work\vpnplus-inbox`.

```powershell
Get-FileHash -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip" -Algorithm SHA256
if (Test-Path -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip.sha256") {
    Get-Content -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip.sha256"
}
Expand-Archive -LiteralPath "$env:USERPROFILE\Downloads\vpnplus-windows-kit-2026-11-04.zip" -DestinationPath 'C:\Work\vpnplus-inbox'
```

Если sidecar получен, сверить hash с ним. При передаче одного ZIP проверка встроенного manifest выполняется после распаковки до правок. Destination должен быть новым; не использовать `-Force` поверх существующего проекта. Archive содержит одну верхнюю папку `vpnplus-windows-kit`.

## 2. Проверить Windows / WSL — PowerShell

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

## 3. Docker Desktop — Windows UI и WSL

Установить/открыть Docker Desktop из [официального дистрибутива](https://docs.docker.com/desktop/setup/install/windows-install/). Проверить актуальные OS/architecture requirements на ПК, включая доступность аппаратной виртуализации. Ориентир для данного PoC: Windows 11 x64, 16 GiB системной RAM и запас диска 20–30 GiB; это оценка проекта, не универсальная гарантия Docker и не требование купить новое оборудование. На Windows 10/ARM/Server сначала подтвердить поддерживаемую конфигурацию.

В Docker Desktop выбрать WSL 2 based engine и Linux containers. В Settings → Resources → WSL Integration включить **выбранную Ubuntu**. Docker Engine внутри Ubuntu параллельно не устанавливать. Настройки и их наличие зависят от версии: [официальное руководство WSL integration](https://docs.docker.com/desktop/features/wsl/).

## 4. Зависимости и копирование — внутри Ubuntu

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

## 5. Проверить transfer и запусковые условия — WSL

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

## 6. Поднять основу — WSL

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

## 7. Достроить wiring и проверку трафика

Существующий bootstrap ещё не создаёт config profile/inbounds, nodes, squads/hosts и test client. Следующая работа Windows-агента — идемпотентный lab wiring и synthetic tunnel по [CODEX_TASK](CODEX_TASK.md). Без этого процессы могут быть running, но VPN не настроен.

Сохранить source versions, запрет CUSTOM_CORE_URL/geodata.core, разделение DB и единственного writer. Измерить два маршрута отдельно, затем partial outage. Наблюдения и прикладные гарантии оформляются по [ACCEPTANCE](ACCEPTANCE.md).

## 8. Остановить — WSL

```sh
make lab-down
```

Volumes сохраняются. Не добавлять `-v` и не удалять state/дистрибутив для обычного рестарта. Потеря state при сохранённых DB требует восстановления, а не нового случайного пароля.

## Codex execution context

Для Linux tooling рекомендуется WSL-сессия: [OpenAI WSL guide](https://learn.chatgpt.com/docs/windows/wsl). Если используется Windows Codex, Linux команды можно поручать через `wsl.exe --distribution <имя> --exec bash -lc '...'` с явным Linux working directory; native permission boundaries сохраняются. Установка/вход Codex выполняются штатным способом и не требуют ключей проекта Telegram/NACE.
