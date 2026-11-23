# Развёртывание на Windows — заполнить после выполнения

- Date/time UTC:
- Windows edition/build/architecture:
- WSL version / distro / VERSION 2 confirmation:
- Execution context: Codex native + wsl.exe / Codex in WSL:
- Workspace class: Linux home / other:
- Python / OpenSSL / Docker client+server / Compose:
- Package hash / handoff manifest:
- Image IDs / RepoDigests / actual platform / core version+hash:

## Результаты

| ID | Status | Actual observation / cleaned evidence path |
|---|---|---|
| W01–W04 | not_run | |
| W10–W15 | not_run | |
| W20–W24 | not_run | |

Каждый ID в итоговом отчёте развернуть отдельной строкой. Не подменять несколько разных проверок одним результатом.

- INFRA_READY:
- VPN_SMOKE_PASSED:
- PRODUCT_READY: false, пока есть открытые продуктовые gates.

## Изменения

- Изменённые файлы и причина:
- Новые команды wiring/проверки:
- Подтверждённые результаты vs source-only assumptions:
- Остаточные blockers и точные причины:
- Действия владельца, если без них нельзя продолжить:
- Команда остановки/повторного запуска:

В отчёт не включать generated passwords, bearer tokens, node payload/private keys, subscription URLs, полный environment или Docker config. Runtime state не прикладывать.

Исходные 43 product acceptance IDs: какие действительно проверены, с каким evidence; остальные not_run. Локальный smoke не является production запуском.
