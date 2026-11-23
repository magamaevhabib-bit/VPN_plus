# Первичные источники и лицензии

Проверено 03.11.2026 по GitHub и официальным документациям. Выбор основан на upstream проектах с документацией/сопровождением, а не на случайных подборках. Звёзды не приводятся: они меняются и не являются доказательством качества. Для production нужен lockfile версий и проверка точного commit/tag: ссылки на main/testing ниже изменяемые.

Архитектура и тексты этого пакета составлены заново. Сторонний код, веса и целые тексты документации сюда не скопированы. Разрешение на коммерческое использование конкретной зависимости определяется её лицензией и способом интеграции; таблица не заменяет проверку поставляемой сборки.

| Проект | Роль | Проверенный файл лицензии | Условие для нашего проекта |
|---|---|---|---|
| [Xray-core](https://github.com/XTLS/Xray-core) | Кандидат VPN-core | [MPL-2.0](https://github.com/XTLS/Xray-core/blob/main/LICENSE) | Сохранять notices; при распространении покрытого кода/изменений соблюдать требования MPL |
| [aiogram](https://github.com/aiogram/aiogram) | Telegram bot | [MIT](https://github.com/aiogram/aiogram/blob/dev-3.x/LICENSE) | Сохранять copyright и permission notice |
| [pgvector](https://github.com/pgvector/pgvector) | Векторный индекс в PostgreSQL | [PostgreSQL License](https://github.com/pgvector/pgvector/blob/master/LICENSE) | Сохранять notices; embeddings даёт отдельная выбранная модель |
| [Prometheus](https://github.com/prometheus/prometheus) | Метрики | [Apache-2.0](https://github.com/prometheus/prometheus/blob/main/LICENSE) | License/NOTICE и отметки изменений при распространении |
| [blackbox_exporter](https://github.com/prometheus/blackbox_exporter) | HTTP/DNS/TCP проверки | [Apache-2.0](https://github.com/prometheus/blackbox_exporter/blob/master/LICENSE) | Не заменяет тестовую VPN-сессию |
| [Alertmanager](https://github.com/prometheus/alertmanager) | Группировка и доставка тревог | [Apache-2.0](https://github.com/prometheus/alertmanager/blob/main/LICENSE) | Не выполняет ремонт; использовать webhook в свой worker |
| [Ansible](https://github.com/ansible/ansible) | Опциональный исполнитель утверждённых playbooks | [GPLv3 COPYING](https://github.com/ansible/ansible/blob/devel/COPYING) | README указывает v3-or-later; коллекции и module_utils проверять отдельно |
| [sing-box](https://github.com/SagerNet/sing-box) | Опциональный движок/клиент | [GPL-3.0-or-later + дополнительное условие](https://github.com/SagerNet/sing-box/blob/testing/LICENSE) | При распространении клиента проверить source obligations; не использовать чужой бренд как свой |
| [Remnawave backend](https://github.com/remnawave/backend) | Опциональная готовая панель | [LICENCE](https://github.com/remnawave/backend/blob/main/LICENCE) | AGPL-3.0 по метаданным; изменённый заголовок файла требует проверки pinned release, сетевые условия §13 учитывать |
| [Drex decision models](https://github.com/nace-ai/drex-decision-models) | Модель решений / runtime | [Runtime Apache-2.0](https://github.com/nace-ai/drex-decision-models/blob/main/LICENSE) | Лицензия runtime не распространяется автоматически на веса |

## Особое внимание: NACE

[Веса Drex v2.0](https://github.com/nace-ai/drex-decision-models/blob/main/models/drex-v2.0/LICENSE) имеют modified Open RAIL-M с коммерческими ограничениями, включая пороги выручки/финансирования и конкурирующее использование. [Drex DLM](https://github.com/nace-ai/drex-decision-models/blob/main/models/drex-dlm/LICENSE.md) — CC BY-NC 4.0: для платного сервиса без отдельного разрешения не подходит. При self-hosting проверять именно выбранные веса и все ограничения.

Использование платного hosted API проверяется по условиям API, обработке данных и доступности аккаунта; лицензия скачиваемых весов сама по себе не описывает весь договор hosted API. В проекте не предполагается бесплатный или бесконечный доступ и не обходятся лицензионные ограничения.

## Официальные спецификации поведения

- [NACE: миграция Jev → Drex](https://console.nace.ai/docs/drex/guides/migrate-from-typesafe).
- [NACE: модели](https://console.nace.ai/docs/drex/reference/models), [вопросы](https://console.nace.ai/docs/drex/guides/questions), [ответы](https://console.nace.ai/docs/drex/guides/reading-answers).
- [NACE: обзор, Workspaces и Search](https://console.nace.ai/docs).
- [Telegram: цифровые продажи / Stars](https://core.telegram.org/bots/payments-stars).
- [Telegram Bot API](https://core.telegram.org/bots/api).
- [Project X: официальная документация](https://xtls.github.io/), сверять API с pinned Xray release.

## Перед заимствованием или развёртыванием

Записать package/repository, version/commit/digest, LICENSE/NOTICE URL и hash, способ использования (сервер/API/распространение клиента), модификации и обязательства. Лицензия README и лицензия кода могут различаться. Отсутствие лицензии не означает разрешение копирования. GitHub-звёзды не заменяют этот этап.

Если производная AGPL-сетевая программа требует предоставления соответствующих исходников пользователям, запланировать такой доступ. Разделение процессов через API полезно технически, но не объявляется автоматической юридической гарантией независимости произведений.
