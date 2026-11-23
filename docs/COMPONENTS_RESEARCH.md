# Компоненты GitHub для VPN+ — 04.11.2026

Результат: готовое ядро VPN, управление узлами, Telegram-интерфейс, мониторинг и резервное копирование можно переиспользовать. Главный кандидат для проверки управления — Remnawave. Из Remnashop полезно взять части бота и интеграций, сохранив наши контракты платежей. Полностью готовой проверенной замены всему ТЗ среди просмотренных проектов не установлено.

Это рекомендации для стенда. Выбор зависимостей, архитектурный ADR и внедрение ещё не выполнены. Текущая [архитектура](ARCHITECTURE.md), схема локальной БД и импорт `spec/v1.1/` не менялись.

## Метод и показатели

На 04.11.2026 проверены публичные метаданные 21 репозитория, 20 файлов лицензий на указанных версиях, доступные stable releases и выбранные исходные файлы. Основной поиск выполнен подключённым GitHub-инструментом: локальный SearXNG не был доступен среди инструментов. Известные первичные URL документации открывались напрямую. Google не использовался.

Звёзды и forks — показатели интереса, а не число платящих пользователей или production-установок. `pushed_at` не доказывает активность человека; `open_issues_count` включает PR, поэтому не использован как число ошибок. GitHub latest release означает опубликованный non-prerelease по API, а не гарантию рекомендуемой сборки.

Точные числа, API URLs, release dates, inspected commits и license blob SHA сохранены в [машиночитаемом снимке](../config/components-research-2026-11-04.json). Они будут меняться.

## Основной список

| Компонент | Звёзды / forks | Проверенная версия | Лицензия | Роль и рекомендация |
|---|---:|---|---|---|
| [Xray-core](https://github.com/XTLS/Xray-core) | 42 613 / 6 104 | [v26.10.31, 31.10.2026](https://github.com/XTLS/Xray-core/releases/tag/v26.10.31) | [MPL-2.0](https://github.com/XTLS/Xray-core/blob/v26.10.31/LICENSE) | Брать готовое VPN-ядро; наш код управляет правами и версиями |
| [Remnawave](https://github.com/remnawave/panel) | 5 307 / 311 | [3.4.8, 02.11.2026](https://github.com/remnawave/panel/releases/tag/3.4.8) | [AGPL, оговорка ниже](https://github.com/remnawave/backend/blob/3.4.8/LICENCE) | Первый кандидат для панели, API, узлов, пользователей и подписочных профилей |
| [Remnashop](https://github.com/snoups/remnashop) | 534 / 93 | [v0.8.2, 23.06.2026](https://github.com/snoups/remnashop/releases/tag/v0.8.2) | [MIT](https://github.com/snoups/remnashop/blob/v0.8.2/LICENSE) | Донор Telegram-интерфейса, тарифных экранов, локализации и Stars-интеграции; billing адаптировать |
| [aiogram](https://github.com/aiogram/aiogram) | 5 913 / 976 | [v3.31.0, 25.08.2026](https://github.com/aiogram/aiogram/releases/tag/v3.31.0) | [MIT](https://github.com/aiogram/aiogram/blob/v3.31.0/LICENSE) | Telegram transport; уже используется Remnashop |
| [pgvector](https://github.com/pgvector/pgvector) | 23 579 / 1 382 | Проверен tag [v0.8.7](https://github.com/pgvector/pgvector/tree/v0.8.7) | [PostgreSQL License](https://github.com/pgvector/pgvector/blob/v0.8.7/LICENSE) | RAG рядом с рабочей PostgreSQL; embedding model выбирается отдельно |
| [Prometheus](https://github.com/prometheus/prometheus) | 66 935 / 10 965 | [v3.15.1, 21.10.2026](https://github.com/prometheus/prometheus/releases/tag/v3.15.1) | [Apache-2.0](https://github.com/prometheus/prometheus/blob/v3.15.1/LICENSE) | Метрики, история и правила тревог |
| [blackbox_exporter](https://github.com/prometheus/blackbox_exporter) | 5 930 / 1 245 | [v0.29.1, 21.10.2026](https://github.com/prometheus/blackbox_exporter/releases/tag/v0.29.1) | [Apache-2.0](https://github.com/prometheus/blackbox_exporter/blob/v0.29.1/LICENSE) | HTTP/HTTPS, DNS, TCP, ICMP, gRPC; дополнить нашей VPN-session пробой |
| [Alertmanager](https://github.com/prometheus/alertmanager) | 8 679 / 2 497 | [v0.34.2, 29.10.2026](https://github.com/prometheus/alertmanager/releases/tag/v0.34.2) | [Apache-2.0](https://github.com/prometheus/alertmanager/blob/v0.34.2/LICENSE) | Группировка, дедупликация и маршрутизация тревог; решения об изменении узлов остаются у policy |
| [restic](https://github.com/restic/restic) | 36 996 / 1 951 | [v0.19.1, 05.07.2026](https://github.com/restic/restic/releases/tag/v0.19.1) | [BSD-2-Clause](https://github.com/restic/restic/blob/v0.19.1/LICENSE) | Зашифрованные backups и восстановление; для БД нужен согласованный dump/backup workflow |
| [Uptime Kuma](https://github.com/louislam/uptime-kuma) | 93 246 / 8 658 | [2.5.9, 31.10.2026](https://github.com/louislam/uptime-kuma/releases/tag/2.5.9) | [MIT](https://github.com/louislam/uptime-kuma/blob/2.5.9/LICENSE) | Опциональная независимая проверка Control-1 и страница статуса; не добавлять второй одинаковый внутренний монитор |
| [Ansible](https://github.com/ansible/ansible) | 71 234 / 24 444 | [v2.22.0, 02.11.2026](https://github.com/ansible/ansible/releases/tag/v2.22.0) | [GPLv3](https://github.com/ansible/ansible/blob/v2.22.0/COPYING) | Позднее: установка и повторяемая конфигурация VPS; коллекции имеют отдельные лицензии |

У pgvector GitHub releases/latest вернул 404: проверен существующий tag v0.8.7, он не объявляется автоматически последним тегом. GitHub определил его лицензию как `NOASSERTION`, однако прочитанный LICENSE содержит разрешительный текст PostgreSQL License. Метаданные не заменяют чтение файла.

## Почему Remnawave ближе к нашей задаче

В API версии 3.4.8 есть создание/обновление пользователей, expiry, выбор групп узлов, отключение и ротация подписки. Контракты проверены непосредственно в исходниках: [create-user](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/commands/users/create-user.command.ts), [user actions](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/api/controllers/users.ts), [node actions](https://github.com/remnawave/backend/blob/3.4.8/libs/contract/api/controllers/nodes.ts).

Можно использовать группы для VPN/VPN+, подключить наши четыре будущих узла через один адаптер и переиспользовать управление конфигурациями. Это оценка соответствия по коду; две независимые VPN+ трассы, failover и наш freshness ledger ещё не доказаны.

5 307 звёзд принадлежат `remnawave/panel`, который служит репозиторием дистрибуции/релизов. Отдельные показатели кода: backend — 239, frontend — 140, node — 195. Их нельзя складывать и выдавать за число пользователей backend.

На момент проверки backend/frontend/panel имеют релиз 3.4.8, node — 3.4.4. Совместимость компонентов выбирается по подтверждённой матрице, а не по равенству номера версии.

### Цена готового решения в компонентах

[Upstream Compose backend 3.4.8](https://github.com/remnawave/backend/blob/3.4.8/docker-compose-prod.yml) содержит PostgreSQL 18.4 и Valkey 9; backend использует NestJS/Prisma/BullMQ. [Compose Remnashop v0.8.2](https://github.com/snoups/remnashop/blob/v0.8.2/docker-compose.prod.internal.yml) содержит свою PostgreSQL 17, Valkey, Taskiq worker и scheduler. [pyproject](https://github.com/snoups/remnashop/blob/v0.8.2/pyproject.toml) ограничивает Python диапазоном `>=3.12,<3.13`.

Таким образом, полная установка двух приложений добавляет инфраструктуру к исходному варианту «один backend/worker + PostgreSQL». Их БД нельзя слить простым применением нашей SQL: модели данных и миграции разные. На PoC следует измерить стоимость сопровождения и ресурсов; принятие готового стека оформить ADR. Compose из upstream также содержит плавающие image tags — перед поставкой их нужно закрепить.

## Что взять из Remnashop

Интерфейс покупки/подписки, локализацию, QR/ссылки, адаптер к Remnawave и код работы с Telegram удобно использовать как основу или выборочно переносить с MIT notices. Stars gateway существует в [исходнике](https://github.com/snoups/remnashop/blob/v0.8.2/src/infrastructure/payment_gateways/telegram_stars.py). Это не подтверждение полного успешного Stars-платежа на нашем стенде.

Проект меньше инфраструктурных библиотек: 534 звезды, последний push 06.08.2026, latest release 23.06.2026. Он выбран за предметное соответствие и MIT, а не за масштаб сообщества.

В [purchase handler v0.8.2](https://github.com/snoups/remnashop/blob/v0.8.2/src/application/use_cases/subscription/commands/purchase.py) обнаружены конкретные отличия от нашего ТЗ:

- Renewal рассчитывает базовую дату через `max(subscription.expire_at, datetime_now())`; наш период привязан к сохранённому confirmed_at платежа.
- Вызовы Remnawave выполняются внутри UnitOfWork покупки; у нас удалённую доставку выполняет outbox после фиксации локального состояния.
- Есть обработка `PurchaseType.CHANGE`; в нашем MVP смена тарифа до конца всех оплаченных периодов запрещена.

В [payment processor](https://github.com/snoups/remnashop/blob/v0.8.2/src/application/use_cases/gateways/commands/payment.py) присутствуют условные переходы статуса транзакции, то есть защита от повторов предусмотрена. Это не доказывает наши конкурентные сценарии, grant-scoped refunds и crash recovery. Полный код приложения и все его тесты не аудировались, поэтому вывод «биллинг сломан» не делается.

Зависимость remnapy в этом релизе закреплена как 2.7.0 и git rev `95e15ed`; проверенная пара с Remnawave 3.4.8 отсутствует. [Публичный changelog](https://remnashop.mintlify.app/docs/en/overview/releases) описывает поддержку Remnawave 2.7.x. Совместимость нового major следует испытать до выбора сборки.

## Другие панели и боты

| Проект | Показатели | Лицензия / активность | Оценка для VPN+ |
|---|---|---|---|
| [Marzban](https://github.com/Gozargah/Marzban) | 7 506 звёзд / 1 274 forks | [AGPL-подобный файл](https://github.com/Gozargah/Marzban/blob/v0.8.4/LICENSE); latest release v0.8.4 от 09.01.2025, push 02.11.2026 | Реальный второй кандидат: REST API, multi-node, expiry и подписочные ссылки. Свежесть выбранной сборки проверить отдельно: активный push не делает stable-релиз новым |
| [Hiddify Manager](https://github.com/hiddify/Hiddify-Manager) | 9 455 / 1 044 | [GPL-3.0 в v14.0.5](https://github.com/hiddify/Hiddify-Manager/blob/v14.0.5/LICENSE), release 20.10.2026 | Альтернатива широкого охвата: Xray/SingBox, пользовательские страницы и конфигурации. Пока не первый выбор для нашей узкой схемы |
| [3x-ui](https://github.com/MHSanaei/3x-ui) | 49 283 / 12 632 | [GPL-3.0](https://github.com/MHSanaei/3x-ui/blob/v3.11.0/LICENSE), v3.11.0 от 25.10.2026 | README этой версии прямо предупреждает о personal use и неприменении в production. Поэтому не выбираю основой платного сервиса, несмотря на популярность; это оценка применения, а не утверждение о запрете GPL |
| [Bedolaga](https://github.com/BEDOLAGA-DEV/remnawave-bedolaga-telegram-bot) | 1 185 / 295 | [MIT + Commons Clause](https://github.com/BEDOLAGA-DEV/remnawave-bedolaga-telegram-bot/blob/v5.2.0/LICENSE), v5.2.0 от 03.11.2026 | Предметно очень близкий и активный бот, но не чистая MIT. Для нашего коммерческого использования нужен определённый объём прав до заимствования |

У Bedolaga README/badge говорят MIT, а LICENSE v5.2.0 дополняет её запретом Sell в широком определении, включающем некоторые платные услуги, ценность которых существенно определяется ПО. Из этого не делается вывод о запрете любой VPN-подписки; остаётся существенная неопределённость именно для коммерческого продукта. Для начального переиспользования предпочитаю кандидата с обычной MIT.

Предупреждение 3x-ui находится в [README v3.11.0](https://github.com/MHSanaei/3x-ui/blob/v3.11.0/README.md). В нём также есть функции multi-node и REST API; причина понижения кандидата — не отсутствие этих функций.

По Hiddify исправлено исходное предположение каталога: в проверенной версии Manager v14.0.5 находится GPL-3.0, а не AGPL. Это не распространяет лицензию Manager на все клиенты, движки или ресурсы бренда Hiddify.

### SDK

[Официальный Python SDK Remnawave](https://github.com/remnawave/python-sdk): 46 звёзд, MIT, latest release v2.1.1 от 15.08.2025; [remnapy](https://github.com/remnashop/remnapy): 8 звёзд, MIT, v3.2.1. Самые старые сторонние варианты ещё меньше. Эти библиотеки могут сэкономить DTO и HTTP-клиент, однако не проходят критерий большого сообщества. Использовать только после проверки контракта выбранного API и фиксации конкретного commit.

Уточнение независимого ревью 04.11.2026: официальный Python SDK в сохранённом GitHub-снимке имеет `archived=true`; это важное ограничение поддержки, которое было недостаточно заметно в первоначальной рекомендации. Для выбранного P0 принят небольшой direct REST adapter к контракту backend 3.4.8. Старый remnapy не включён в runtime.

## Лицензионный вывод

MIT, BSD-2-Clause и PostgreSQL License — удобные кандидаты для коммерческого проекта с сохранением требуемых notices. Apache-2.0 также разрешительная; учитывать LICENSE/NOTICE и условия конкретной поставки. Проверены корневые лицензии проектов, а не весь dependency tree, Docker base images или чужие assets.

Xray под MPL-2.0 пригоден как готовое ядро; обязанности по предоставлению покрытого исходного кода возникают при распространении. По [FAQ Mozilla](https://www.mozilla.org/en-US/MPL/2.0/FAQ/) использование серверного ПО само по себе не равно распространению. Копирование его файлов в наш продукт рассматривается отдельно от использования внешнего процесса.

Remnawave package.json указывает AGPL-3.0-only. LICENSE backend/frontend/node/panel имеет изменённый заголовок с автором/датой. Тело от Preamble, после нормализации пробелов и http/https, совпало с [эталонным текстом SPDX](https://github.com/spdx/license-list-data/blob/main/text/AGPL-3.0-only.txt); аналогично проверен Marzban. Это текстовая проверка, а не правовое заключение о последствиях изменённого заголовка. AGPL §13 предусматривает доступ к Corresponding Source изменённой сетевой версии для взаимодействующих с ней пользователей. Коммерческое применение не следует путать с разрешением сделать производную сетевую программу закрытой.

Серверный API-адаптер — техническая граница. Он не объявляется автоматической гарантией независимости произведений для целей лицензии. Непонятные добавочные условия не заменяются значением SPDX из GitHub.

## Предложение по переиспользованию

Предпочтительный путь для сохранения текущих требований:

1. Xray-core используется как готовый движок. Собственный протокол и собственный клиент в MVP не создаются.
2. На отдельном PoC сравнить прямой core adapter с Remnawave API. У панели переиспользовать управление узлами, профилями и пользователями; авторитетные paid grants остаются в нашем PostgreSQL.
3. Remnashop использовать как донор MIT-компонентов Telegram, локализации и оплаты. При выборе полного fork его billing/outbox меняются внутри одного авторитетного backend; параллельные независимые источники прав не добавляются.
4. Prometheus + blackbox_exporter + Alertmanager закрывают стандартный мониторинг. Проба через настоящий туннель и scope целевого оператора остаются нашими проверяемыми компонентами.
5. PostgreSQL/pgvector остаются базой для RAG. NACE — адаптер внешней модели; её API/условия и лицензии скачиваемых весов не подменяются лицензией pgvector.
6. restic закрывает хранение зашифрованных backups; корректность дампа PostgreSQL и restore/reconciliation проверяются отдельно. Uptime Kuma подходит для небольшой независимой внешней проверки. Ansible нужен при появлении VPS.

Режим ремонта остаётся shadow. Свежесть evidence, availability group leases, durable fence/epoch, watchdog и откат ledger не обеспечиваются фактом установки панели или Alertmanager. Их соответствие исходному контракту подтверждается нашим кодом и испытаниями.

## Следующий небольшой стендовый эксперимент

Результат должен помочь выбрать адаптер до расширения разработки:

| Эксперимент | Наблюдение / наш сценарий |
|---|---|
| Закрепить panel/backend/node, Python и SDK по версиям/commit | Совместимый набор; реальный состав процессов, RAM и число DB/cache |
| Создать fake платёж и выдать права на два тестовых узла | P01/P05/P09: сроки и фактическая доставка N/M |
| Повтор платежа и crash worker после side effect | P04: идемпотентность, отсутствие второго периода |
| Проверить параллельные renewal и недопустимую смену плана | P08/P09: согласованность с нашим contract |
| Полный refund одного из двух grants | P06/P10: остальные периоды сохранены |
| Изолировать управление и дождаться expiry/lease | C02/C05: измеренная задержка отзыва, поведение уже открытых сессий |
| Отключить узел и subscription endpoint | C04: резерв на заранее импортированном клиентском профиле |

Оплата настоящими деньгами и целевые операторы не нужны для первой mock-части. End-to-end клиентские испытания потребуют тестового VPN-клиента/узлов; они не подменяются localhost-проверкой API. Все 43 продуктовых сценария пока остаются `not_run`.

Основные версии зафиксированы для исследования: Xray commit `a4a3dff5b20c2faae567b742c172c7b95e75c083`; Remnawave backend `4e989707a20785ea7d445ddb1e09132d800f48d8`; Remnashop `06350c6cb3e1f13b4da316852f102bee6bf26949`; pgvector `f37c13f68b57d2c3472b2214fbcff699d6d34876`. Это записи происхождения просмотренного кода, не установленный production dependency lock.
