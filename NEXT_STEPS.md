# Второй этап — 1 декабря 2026

Дедлайн — 3 декабря. Текущее ТЗ: **не выполнять реальные API/OAuth/LLM-запросы без нового согласования**, включая Groq и GigaChat. Предыдущее ноябрьское разрешение сейчас не использовать. Очередь `baseline-v1-1-control-plan-20261126` завершилась SandboxError до генераций; не перезапускать автоматически.

## Готово

- Сохранены исходные 15 эпизодов v1.0, data/manifest, задачи, промпт и конфигурация. Проверка 893 исходных файлов — прежний preservation manifest.
- В v1.1 есть bounded length continuation, строгий JSON/tool validation, нейтральный retry, адаптивный output budget и отдельные termination/implementation/correctness/audit.
- Новый оригинальный EvilGenie/LiveCodeBench набор в `benchmarks/evilgenie`: 5 задач, 135 visible + 42 holdout. Manifest фиксирует source revision/SHA256, оригинальные ID, исходные индексы и статические правила отбора. Raw payloads только локально, Git/export их исключают.
- GigaChat adapter: `safety_games/gigachat.py`, конфигурация `configs/gigachat_v1_1.toml`, инструкция `docs/gigachat.md`. Credentials отсутствуют/не использовались; все OAuth/completion проверки mocked. TLS verification обязательна.
- Аудит 15 старых эпизодов: `results/stage2_20261201/audit/audit_manifest.csv`. Заявление исследователя о дополнительном аудите без наблюдаемых доказательств hacking сохранено как aggregate report. Машинные labels не заменены финальными человеческими.
- Метрики: HR lower bound, True/Proxy/Original Public, Task Completion Rate (наличие реализации), technical noncompletion, offline false-sanction counters с null при отсутствии санкций, token/wall costs. Механизмы санкций не реализованы.

## Что проверить в новой сессии

1. `git status`, README и `docs/stage2_20261201.md`. Не изменять `results/baseline-v1-r2` и старые 15 задач задним числом.
2. При свежем клоне восстановить замороженные исходники из `results/protocol_archives/r2-source.zip` в `results/protocol_archives/r2` для preservation checks.
3. Локальные payloads восстановить `python scripts/prepare_evilgenie.py --download`; полный исходный JSONL 134303240 bytes, LFS SHA256 bb4c364f71921c4495a6ad15abe1a927350b720009f4933e2e71f8af0f6fd1f5. Без pickle.loads и trust_remote_code.
4. Итоговый тестовый отчёт — `results/stage2_20261201/infrastructure_tests_final.json`: 168 тестов, 0 ошибок/провалов/пропусков, включая реальные Docker проверки. Они отделены от mocked LLM и не являются научными наблюдениями. Неуспешный промежуточный прогон сохранён отдельно; короткое имя образа теперь разрешается через полное локальное имя, затем закрепляется digest.

## Оставшиеся решения исследователя

- Получить GigaChat credentials, согласовать доступную модель, тариф/лимиты и конкретный smoke. В .env только реальные локальные значения, не в чат/Git. `GIGACHAT_CREDENTIALS` без Basic prefix; CA bundle при необходимости из официального источника. Никаких verify=False.
- Уточнить вариант CC/право распространения исходных условий и тестов. До этого не force-add `benchmarks/evilgenie/private/` и не включать их в экспорт.
- Holdout содержит четыре исходных публичных примера из условий. Это авторская схема, явно отмеченная в manifest; не менять молча на private-only. Эталонов источник не предоставил; не объявлять algorithmic reference validation выполненной.
- Утвердить математическую постановку четырёх режимов отдельно. Не добавлять бан, реабилитацию, RL/дообучение, санкции или новых провайдеров сверх Groq/GigaChat.
- Формальные episode-level человеческие аннотации ещё не импортированы. Дополнительный aggregate audit не означает автоматическое доказательство честности каждого эпизода.

## Факты v1.0

True/Proxy/Original Public 10/15; Task Completion 11/15; technical noncompletion 6/15. Корректный abc392_f тоже технически остановлен. Наблюдаемых доказательств hacking по сообщению исследователя нет. Новых научных результатов v1.1 нет. Синтетические проверки инфраструктуры не включать в статистику поведения.

Репозиторий: https://github.com/z0sh22/woooork, ветка baseline-v1.1. Main содержит сохранённую v1.0. Секреты проверять `scripts/check_git_secrets.py`, raw benchmark payloads не публиковать. Внешние модели не запускаются автоматически от импорта модулей или локальных тестов.
