# Диагностика Windows / WSL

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
