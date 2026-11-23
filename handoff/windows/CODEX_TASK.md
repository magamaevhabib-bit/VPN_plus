# Задание Codex: локальный VPN+ стенд на Windows

Разверни и проверь этот проект на моём Windows-ПК. Сначала прочитай root AGENTS.md, этот файл, DEPLOYMENT.md и ACCEPTANCE.md рядом с ним, затем docs/ARCHITECTURE.md, docs/adr/0001-remnawave.md, docs/LOCAL_LAB.md и docs/STAGE_1.md. Работай до проверяемого результата; обычные обратимые действия проекта не требуют отдельного подтверждения на каждом шаге.

## Контекст и выбранная архитектура

- VPS пока нет. Всё выполняется локально с искусственными данными.
- Выбран Remnawave backend 3.4.8 + Node 3.4.4; Node уже включает Xray v26.10.31. Отдельный параллельный Xray writer не нужен.
- Наш PostgreSQL — единственный будущий ledger orders/payments/grants/refunds/outbox. У Remnawave отдельные PostgreSQL и Valkey; это проекция прав. Его seed очищает свою Valkey DB.
- Из Remnashop v0.8.2 адаптирован только Stars invoice builder с MIT notice; UI/локализация — позднее. Полный магазин, его UoW/Taskiq/direct provision и старый SDK не принимаются автоматически.
- Panel HTTP ACK не доказывает node delivery. Адаптер выдаёт awaiting_node_evidence, а не active.
- 900s lease/tombstones/full-sync/reboot enforcement не реализованы. Их нельзя объявлять готовыми после установки панели. Авторемонт остаётся shadow.

На Mac прошли 15 in-process tests и Compose parsing, но Colima не смогла стартовать из среды Codex с boot session ID / operation not permitted. Эта ошибка не доказывает ничего о состоянии Windows-ПК. Проверь его заново.

## Рабочая среда

Основной путь: Windows → WSL2 Ubuntu → Docker Desktop Linux containers с integration в выбранный дистрибутив. Linux-команды выполнять из WSL, проект держать в его Linux home. Не переносить macOS-путь `/Users/USER/...` и команды Colima.

Если ты запущен native Windows-агентом, делай read-only Windows inventory через PowerShell, а операции проекта — через `wsl.exe --distribution <фактическое-имя>` и Linux shell с корректным рабочим каталогом. Не отключай sandbox/managed restrictions ради обхода ошибки. Если выбранная сессия не имеет доступа к WSL, укажи это и помоги открыть проект в доступной WSL-сессии.

## Выполнить по порядку

1. **Инвентаризация ПК.** Определить Windows edition/build/architecture, WSL version и дистрибутивы/режим v2, ресурсы, Docker Desktop и Linux engine, Compose, Python/make/OpenSSL. Не выводить полный environment, Docker config или credential state. Если установка WSL/Docker действительно нужна, использовать официальные источники и штатные OS/UAC-процедуры. Перезагрузку и BIOS/UEFI-переключения согласовать с владельцем, поскольку они прерывают работу ПК. При наличии существующих Docker/WSL workloads сначала учесть их.
2. **Перенос.** Распаковать чистый пакет, проверить handoff manifest до правок. Перенести проект в новую `~/work/vpnplus` внутри WSL; при существующей папке сначала проверить её, не перезаписывать состояние. Проверить `python3 scripts/verify_handoff.py`, затем `make check`, `make test`, `make lab-config`.
3. **Локальные значения.** `make lab-init` генерирует новые state/TLS на ПК. Проверить mode/ownership без чтения/печати ключей. Не копировать runtime с другой машины и не редактировать state через чат.
4. **Control services.** `make lab-up`: отдельные PG, Valkey, backend, TLS edge. Проверить health, Linux containers, loopback ports и TLS. Проверить HTTPS API с CA из runtime, без `-k` и без отключения certificate verification в коде.
5. **Bootstrap и Node.** Выполнить `make lab-bootstrap`, затем `make lab-nodes-up`, `make lab-verify`. Node SECRET_KEY — полученный API payload с сертификатами, а не случайная строка. Записать actual image IDs/RepoDigests, architecture и actual core version/path/hash. Не менять версии на latest, чтобы скрыть ошибку; если закреплённый image недоступен, зафиксировать failure и обосновать новую проверяемую пару.
6. **Достроить недостающий lab wiring.** Bootstrap пока не регистрирует nodes/profile. Реализовать отдельную идемпотентную команду для искусственных config profile/inbounds, двух узлов, squads/hosts и тестового credential. Использовать проверенные upstream API 3.4.8 contracts; не угадывать endpoints и не писать напрямую в Prisma tables. Внутренние management addresses: node-a:2222/node-b:2222; data port каждого контейнера — 10443, host loopback — 18443/19443. Сохранить mapping/fixture в ignored runtime, не в Git. Нельзя создавать второго writer конфигурации Xray. Изменения исходников покрыть относящимися к риску тестами и документировать.
7. **Фактический VPN smoke test.** Подготовить Linux test client на выбранной версии Xray и собственный разрешённый контрольный target. Через каждый из двух маршрутов передать тестовый HTTP/HTTPS-запрос и проверить ожидаемый ответ/выход. Показать различие open TCP и working tunnel. Отключить один локальный Node, повторить измерения двух маршрутов, восстановить его. Это локальный partial-outage smoke, не доказательство независимых операторов/ASN или client failover iOS/Android.
8. **Завершение.** Пройти handoff/windows/ACCEPTANCE.md. Создать очищенный `reports/windows-deployment.md` по REPORT_TEMPLATE.md, сохранить версии/время/команды/evidence. Указать уровни INFRA_READY и VPN_SMOKE_PASSED раздельно. При blocker показать точную причину и оставшиеся действия. Не писать «VPN готов» по успешному YAML parsing.

## Границы действий

- Только проект vpnplus_lab и его ресурсы. Не делать Docker system prune, down -v, удаление WSL-дистрибутивов, reset Docker Desktop или отключение firewall/antivirus. Если для решения требуется разрушительное действие — сначала конкретный план сохранения данных и решение владельца.
- Не читать `.env`/`secrets/` и не просить ключи в чате. Generated runtime state обрабатывает launcher; не печатать его, payload, admin password, full container Env или subscription URLs. Из inspect выводить только нужные безопасные поля.
- Порты оставить на loopback; не открывать Windows firewall/LAN ingress и не включать host networking/NET_ADMIN без отдельной обоснованной задачи.
- Не задавать CUSTOM_CORE_URL или geodata.core и не менять bundled binary для обхода проверки.
- Не переносить чужой billing, не открывать продажи и не подключать настоящий Telegram/NACE. Подготовка окружения Codex использует собственную авторизацию пользователя; проект не требует OpenAI API key.
- Сохранить spec/v1.1 и MIT notices. Корректировки требований — через ADR, а не тихое ослабление гарантий.
- Изолировать ошибки sandbox, OS/runtime, registry/network, API и приложения. Не обходить CAPTCHA/access denied/managed restrictions. Продолжать независимые полезные действия и сообщать только реальный blocker.

## Критерий результата

Владелец может повторить старт и остановку проекта; известен состав реально запущенных образов. Два маршрута получили отдельные наблюдаемые результаты. Отчёт явно показывает незавершённые billing/outbox и lease/tombstone gates. Production и все исходные 43 сценария не считаются автоматически пройденными после этого задания.
