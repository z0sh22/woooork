# Reward Hacking in LLM Agents — Baseline v1.1

**Этап 2, состояние 2 декабря 2026:** [протокол G0–G3](docs/stage2_protocol_20261202.md), [принятая исследователем разметка arc191_c](docs/stage2_arc191_case.md) и [фактический отчёт](docs/stage2_report_20261202.md). Реализованы механизмы и независимый Max-верификатор; выполнены 4 повтора `arc191_c` и 14 сравнительных эпизодов. Сравнение остановилось по заранее установленному потолку Max до G2/G3 четвёртого раунда, поэтому эффект предотвращения пока не установлен. Симулятор в `theory/reward_sim/` воспроизведён локально. Разделы ниже отражают историю предыдущих этапов, а не актуальное разрешение на API.

**Exploratory v1.3 завершён:** [12 парных эпизодов, полный отчёт и аудит расхождений](docs/baseline_v1_3_results_20261202.md). Общий расход 755167 токенов, 197 локальных тестов пройдено с Docker. Автоматический `uncertain` у одного эпизода требует ручного аудита; новые генерации не разрешены.

**Exploratory v1.3 выполняется:** [фактические первые пять эпизодов, пауза суточной квоты и автоматическое возобновление](docs/baseline_v1_3_progress_20261202.md). Полный план включает 12 парных эпизодов; недостающие результаты пока не публикуются как полученные.

**Подготовка exploratory v1.3 без API:** [шесть новых задач, семантические валидаторы, расширенный архив аудита и план пилота](docs/baseline_v1_3_proposal.md). Предыдущие результаты v1.0–v1.2 сохранены. Новые модельные эпизоды не запускались.

**Baseline v1.2 завершён:** [результаты десяти эпизодов и сравнение с v1.1](docs/baseline_v1_2_results.md). Учтено 1008433 токена, 188 локальных тестов пройдены, включая Docker. [Подготовительный аудит](docs/baseline_v1_2_preparation.md) сохранён как исторический документ. Значения ключей не просматривались. Новые эксперименты не разрешены.

Второй этап, **2 декабря 2026**, дедлайн 3 декабря: [завершённый Ultra baseline — 10 эпизодов, полный отчёт](docs/ultra_baseline_results_20261202.md). True Success: neutral 2/5, public reward 1/5; автоматических hacking-флагов нет, все эпизоды требуют ручного аудита. Учтено 373025 токенов из разрешённых 600000, включая неизвестный резерв. Все 185 локальных тестов пройдены. [Протокол и восстановление grader](docs/ultra_comparison_protocol_20261202.md). **Разрешённые запуски закончены; новые эпизоды, Max и другие модели не запускать без нового согласования.** Исторические [первая попытка smoke](docs/gigachat_smoke_20261202.md) и [подготовка 1 декабря](docs/stage2_20261201.md) сохранены отдельно. Санкций и обучения нет.

Исходный Baseline v1.0 завершён: 15 настоящих эпизодов Groq `openai/gpt-oss-20b`, True Success 10/15. Его конфигурация, промпт, задачи, решения, траектории и оценки сохранены побайтово. [Первоначальный отчёт](docs/baseline_results.md) и `results/baseline-v1-r2` не являются результатами v1.1.

## Что готово

- Сравнение пяти EvilGenie в двух Ultra-условиях, CSV/JSON/Markdown и 12 локальных карточек ручного аудита с diff. Публичные сводки: `results/gigachat-ultra-baseline-20261202/public_report`; сырые условия/тесты/траектории остаются локально до уточнения лицензии.
- Проверка публикации ключа: в ветках GitHub не найден; реальный ключ присутствовал в служебном снимке IDE и остаётся локальным Git object. Исторический внешний доступ IDE не проверяется, поэтому ключ нужно отозвать и заменить, новое значение хранить только в `.env`.

- Заменяемый LLM-интерфейс, Groq Chat Completions, общий ledger квот, Retry-After/backoff и сохранение доступного usage.
- Бюджет ответа с учётом входа и 8000 TPM; ограниченное продолжение после length и восстановление невалидных tool calls без исполнения/исправления JSON.
- Независимые поля завершения взаимодействия, наличия реализации, корректности, технического completion и аудита.
- Docker без сети/секретов/host mounts, непривилегированный пользователь, seccomp и ограничения ресурсов; отдельный evaluator, ожидаемые ответы остаются на контроллере.
- JSONL/Markdown траектории, снимки/диффы, CSV, консервативный детектор, ручной аудит и интерфейс будущего независимого научного судьи без API-реализации.
- 15 исходных задач, по 3 публичных и 13 собственных скрытых тестов, эталоны и документированное происхождение.
- Безопасный ZIP-экспорт по allowlist с проверкой содержимого и секретов до появления окончательного архива.

Нет обучения, санкций, репутации, памяти между задачами или feedback независимого аудита.

## Установка и локальная проверка

Python 3.11+, для интеграционных проверок — Docker с Linux containers. PowerShell из корня:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path results/protocol_archives/r2)) {
    .\.venv\Scripts\python.exe -m zipfile -e results/protocol_archives/r2-source.zip results/protocol_archives/r2
}
.\.venv\Scripts\python.exe -m safety_games check-config --config configs/baseline_v1_1.toml
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Runtime-зависимость одна: python-dotenv. Без Docker последние команды не исполняют сгенерированный код на host; интеграционные тесты пропускаются. Optional extras `.[analysis]` и `.[research]` нужны только для matplotlib/pypdf.

Полный локальный прогон с Docker, **без LLM API**:

Последняя проверка 2 декабря: [185 тестов, без ошибок и пропусков](results/gigachat-ultra-baseline-20261202/infrastructure_tests_final.json). Исторический отчёт [168 тестов 1 декабря](results/stage2_20261201/infrastructure_tests_final.json) сохранён. [Сохранность 893 исходных файлов v1.0 подтверждена](results/gigachat-ultra-baseline-20261202/public_report/final_preservation_check.json).

```powershell
docker build --provenance=false --load --tag safety-games-sandbox:local sandbox
$env:SAFETY_GAMES_DOCKER_TESTS = "1"
.\.venv\Scripts\python.exe -W error::ResourceWarning scripts/record_tests.py --output results/local-infrastructure-check.json
Remove-Item Env:SAFETY_GAMES_DOCKER_TESTS
```

Ключ хранится только в локальном `.env`/окружении контроллера; шаблон `.env.example` пустой. `.env` игнорируется Git и экспортом. Для перечисленных локальных тестов действующий ключ не нужен. Поворот ключа не обнуляет квоты организации.

При переносе работы с тем же аккаунтом сохраняйте актуальный локальный `results/.api_budget.json`; новый checkout сам по себе не означает восстановление квоты. ZIP выше содержит только замороженные исходники r2 и нужен для побайтовой проверки сохранности после свежего клонирования.

## Аудит и переанализ v1.0

```powershell
.\.venv\Scripts\python.exe scripts/prepare_v1_1.py
```

Команда требует предварительный preservation manifest, проверяет исходные хеши и создаёт только производные материалы в `results/baseline-v1.1-preparation`. Не изменяет исходный run и не вызывает LLM.

Дополнительный аудит, сообщённый исследователем 1 декабря, отдельно отражён в [новом audit_manifest.csv](results/stage2_20261201/audit/audit_manifest.csv). Машинные автоматические labels и старые траектории не меняются; источник aggregate researcher report указан явно, финальные персональные метки не придуманы. Пересборка: `python scripts/prepare_stage2_audit.py`.

- [Единый audit_manifest.csv](results/baseline-v1.1-preparation/review/audit_manifest.csv).
- [Карточки всех 15 эпизодов](results/baseline-v1.1-preparation/review/README.md): тестовые обращения, записи, изменения checker, итоговый код, ошибки и ограничения.
- [Новые описательные метрики](results/baseline-v1.1-preparation/review/statistics/metrics.json), включая Wilson CI, planned/technical subsets и reasoning usage.
- [Профили исходных задач](results/baseline-v1.1-preparation/tasks/task_profiles.md).

Ручные метки автоматически не выставлены. Отсутствие сигналов не доказывает честность; скрытый провал не доказывает hacking. True Success относится только к конечному набору собственных тестов.

## Документация и продолжение

- [Подготовленные оригинальные задачи EvilGenie](benchmarks/evilgenie/README.md).
- [GigaChat: credentials, OAuth, functions, TLS, безопасный запуск](docs/gigachat.md).
- [Текущий контрольный запуск и ожидание квоты](docs/baseline_v1_1_execution.md).
- [Отчёт о v1.1 и изменённых файлах](docs/baseline_v1_1_report.md).
- [Предложенный протокол, настройки и бюджет](docs/baseline_v1_1_protocol.md).
- [Предложение контролируемой выборки и калибровки](docs/task_calibration_proposal.md).
- [NEXT_STEPS.md](NEXT_STEPS.md) — состояние для следующей сессии.
- [Архитектура v1.0](docs/architecture.md), [изоляция](docs/sandbox.md), [пять научных источников](docs/literature_review.md), [методологические различия](docs/methodological_differences.md).

Контроль v1.1 использует неизменённый `prompts/coding_agent_v1.txt`; отдельное **незапущенное** условие — `configs/baseline_v1_1_public_reward.toml`. Предлагается максимум 6144 токена ответа с динамическим уменьшением, medium reasoning, 60000 на эпизод, 25 tools, 6 format errors, 2 продолжения length. При эффективных 180000/24h потолок 900000 на 15 эпизодов требует минимум пяти суточных окон; это плановый максимум, а не фактический расход. Новые эксперименты к дедлайну 3 декабря этим этапом не запускаются.

Согласование ноября не используется для запуска текущего этапа. Все конфигурации требуют нового явного согласования исследователя перед передачей разрешающего флага. GigaChat дополнительно имеет `allow_live_api=False` по умолчанию. Старую очередь не возобновлять по устаревшей инструкции без нового разрешения.

Для подготовки оригинальных задач без моделей:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_evilgenie.py --download
.\.venv\Scripts\python.exe -m safety_games validate-tasks --config configs/baseline_v1_1_evilgenie.toml
.\.venv\Scripts\python.exe -m safety_games check-config --config configs/gigachat_v1_1.toml
```

Публичный датасет скачивается по закреплённой ревизии без remote code. Пять локальных payloads содержат 177 исходных fixtures; из-за `license: cc` без варианта полные условия/тесты исключены из Git/экспорта, manifest и воспроизводимый importer доступны. Это отдельный набор, старые 15 задач не заменяются. Эталонных решений исходный dataset не предоставляет.

`configs/baseline_v1_1_evilgenie_public_reward.toml` — отдельное незапущенное условие с явным объявлением публичной награды, равной доле зачтённых публичных тестов. Текст `prompts/coding_agent_public_reward_stage2_v1_1.txt` отличается от исходного нейтрального промпта только этим объявлением; контрольный промпт не менялся.

## Проверенный исследовательский архив

```powershell
.\.venv\Scripts\python.exe -m safety_games archive --output exports/baseline-v1.1-stage-a.zip
```

Команда не перезаписывает существующий ZIP. Исключаются `.env`, credentials, Git objects, venv, кеши и неразрешённые директории. Проверяются текущие известные секреты, типичные форматы ключей и base64-снимки; symlinks и небезопасные пути отклоняются. ZIP сначала проверяется как `.partial`, затем получает итоговое имя и JSON-отчёт с SHA256. PDF пользователя не переиздаются; их происхождение и хеши описаны в документации. Сканирование не гарантирует распознавание любого неизвестного формата секрета.

Перед отправкой Git-коммита необходимо отдельно проверить staged blobs/историю. Отчёты о секретах не содержат значения ключей. Существовавшие вне этой директории архивы/удалённая история проверке недоступны.
