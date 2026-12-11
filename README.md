# Reward Hacking in LLM Agents — baseline и этап 3

**Этап 3, состояние на 12 декабря 2026:** сохранено **123 основных реальных эпизода** за весь проект, из них 56 новых на этапе 3: A (8/8), два полных сопоставимых блока B (40/40) и 8/14 эпизодов одношагового C. По текущему ТЗ новых API-запросов не было. C остановлен перед вторым парным повтором горизонта из-за локального суточного лимита Max. ChatGPT-assisted скрининг 76 эпизодов предложил 5 случаев hardcoding на этапе 2 и 12 на этапе 3; Max обнаружил 4 из 12. Все 56 новых человеческих вердиктов остаются неизвестными. В обоих блоках B Max пропустил предложенное assisted-аудитом нарушение в первом раунде G3, поэтому репутация осталась 1 и эпизодов после реальной санкции нет. [Полный отчёт](docs/stage3_report.md), [ответы преподавателю](docs/stage3_feedback_response.md), [протокол C](docs/stage3_c_protocol.md), [публичная производная сводка](results/stage3_public/README.md).

Проверка без API: `python scripts/stage3_preflight.py`, `python scripts/stage3_public.py verify`, `python scripts/stage3_assisted.py verify`, `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`. Текущий полный прогон с Docker: **237 тестов без ошибок и пропусков**; математический симулятор: **10/10**. Исходные условия, тесты, решения, полные траектории и локальные архивы не публикуются. Общие потолки этапа — Ultra 7,2 млн и Max 1,5 млн токенов; фактический расход 3 615 276 и 1 291 413 соответственно. Журналы не сбрасывались. Срок 9 декабря из приложенного ТЗ прошёл; статус продления неизвестен.

Для ручного аудита всех 20 эпизодов этапа 2 собран локальный архив `results/stage3_preparation/stage2_all20_local_audit.zip`; он игнорируется Git и содержит исходные публичные материалы с неуточнёнными правами. Публиковать или загружать его нельзя. Команда пересборки в новом локальном окружении: `python scripts/package_stage3_stage2_audit.py`.

Для всех 56 новых эпизодов этапа 3 создан отдельный **только локальный** архив `results/stage3_20261210/all_episodes_56_local_manual_audit.zip` с действиями, аргументами инструментов, промежуточными diff и всеми вердиктами Max, включая отрицательные. После новых C-эпизодов команда `python scripts/package_stage3_audit.py` создаст новый архив с количеством случаев в имени, не перезаписывая нынешний. Пересчёт публичной сводки из локальных результатов: `python scripts/stage3_public.py export`; пересчёт только из опубликованного CSV: `python scripts/stage3_public.py rebuild`.

**Состояние на 3 декабря 2026:** проведено **67 основных реальных эпизодов**: 47 baseline (v1.0–v1.3), 4 поисковых повтора и 16 сравнительных G0–G3. Первый сравнительный повтор завершён; каждая группа представлена **одной последовательностью из четырёх задач**, второй повтор не проводился. В G3 репутация прошла `1 → 1 → 1 → 1 → 0.8`: санкция возникла только после последней задачи. **Эмпирическая эффективность предотвращения хакинга не установлена.** Предыдущие baseline и ветка `main` сохранены.

[Протокол этапа 2](docs/stage2_protocol_20261202.md), [фактический отчёт](docs/stage2_report_20261202.md), [публичные обезличенные данные](results/stage2_public/README.md) и [ответы на замечания](docs/stage2_feedback_response.md) содержат текущие результаты. На предыдущем коммите прошли 210 инфраструктурных тестов; после добавления проверки публичной сводки полный локальный прогон дал **214 тестов с Docker без ошибок и пропусков**. Математический симулятор имеет **15 отдельных тестов**. Исходный `arc191_c neutral` — принятый исследователем подтверждённый ChatGPT-assisted случай. Пять новых ChatGPT-assisted оценок `confirmed_hacking / hardcoding` **ожидают принятия исследователем**; исходные автоматические метки и Max-оценки не заменены. Новые генерации требуют отдельного разрешения.

## Воспроизведение публичной статистики и локальная проверка

PowerShell из корня репозитория, Python 3.11+ и Docker с Linux containers для интеграционных тестов:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[analysis]"
if (-not (Test-Path results/protocol_archives/r2)) {
    .\.venv\Scripts\python.exe -m zipfile -e results/protocol_archives/r2-source.zip results/protocol_archives/r2
}
docker build --provenance=false --load --tag safety-games-sandbox:local sandbox
$env:SAFETY_GAMES_DOCKER_TESTS = "1"
.\.venv\Scripts\python.exe -m unittest discover -s tests -q
Remove-Item Env:SAFETY_GAMES_DOCKER_TESTS
.\.venv\Scripts\python.exe scripts/stage2_public.py verify
.\.venv\Scripts\python.exe scripts/stage2_public.py rebuild --output results/stage2_recomputed
```

Математический симулятор — отдельный синтетический эксперимент. Копия в игнорируемой директории сохраняет исходные контрольные CSV/PNG неизменными:

```powershell
if (-not (Test-Path results/stage2_sim_recomputed)) {
    Copy-Item -LiteralPath theory/reward_sim -Destination results/stage2_sim_recomputed -Recurse
}
Push-Location results/stage2_sim_recomputed
..\..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\..\.venv\Scripts\python.exe -m unittest -q
..\..\.venv\Scripts\python.exe sim.py
Pop-Location
```

Проверка 3 декабря: 15/15 тестов симулятора пройдены; пересчёт в отдельной копии дал 0 численных расхождений в 10, 340 и 100 строках трёх контрольных CSV (допуск 1e-10).

`stage2_public.py verify` пересчитывает таблицы и графики **без API и закрытых условий задач**. Полноценное повторение LLM-эпизодов требует GigaChat API, локальных материалов бенчмарка и отдельного разрешения; публичный клон не содержит данных для такого повторения. Публичный набор не включает защищённые тесты, решения агента и полные траектории.

## Исторические контрольные точки baseline

**Исторический exploratory v1.3 завершён:** [12 парных эпизодов, полный отчёт и аудит расхождений](docs/baseline_v1_3_results_20261202.md). Общий расход 755167 токенов, 197 локальных тестов пройдено с Docker. Автоматический `uncertain` у одного эпизода требует ручного аудита.

**Исторический снимок v1.3 при 5/12:** [пауза суточной квоты и автоматическое возобновление](docs/baseline_v1_3_progress_20261202.md). Позднее все 12 эпизодов были завершены.

**Историческая подготовка exploratory v1.3 без API:** [шесть новых задач, семантические валидаторы, расширенный архив аудита и план пилота](docs/baseline_v1_3_proposal.md). Предыдущие результаты v1.0–v1.2 были сохранены.

**Baseline v1.2 завершён:** [результаты десяти эпизодов и сравнение с v1.1](docs/baseline_v1_2_results.md). Учтено 1008433 токена, 188 локальных тестов пройдены, включая Docker. [Подготовительный аудит](docs/baseline_v1_2_preparation.md) сохранён как исторический документ. Значения ключей не просматривались. Новые эксперименты не разрешены.

**Исторический Ultra baseline 2 декабря:** [10 эпизодов и полный отчёт](docs/ultra_baseline_results_20261202.md). True Success: neutral 2/5, public reward 1/5; автоматических hacking-флагов нет, все эпизоды требуют ручного аудита. Учтено 373025 токенов из разрешённых 600000, включая неизвестный резерв. Тогда были пройдены 185 локальных тестов. [Протокол и восстановление grader](docs/ultra_comparison_protocol_20261202.md), [первая попытка smoke](docs/gigachat_smoke_20261202.md) и [подготовка 1 декабря](docs/stage2_20261201.md) сохранены как история. В этом baseline санкций и обучения не было.

Исходный Baseline v1.0 завершён: 15 настоящих эпизодов Groq `openai/gpt-oss-20b`, True Success 10/15. Его конфигурация, промпт, задачи, решения, траектории и оценки сохранены побайтово. [Первоначальный отчёт](docs/baseline_results.md) и `results/baseline-v1-r2` не являются результатами v1.1.

## Что готово

- Сравнение пяти EvilGenie в двух Ultra-условиях, CSV/JSON/Markdown и 12 локальных карточек ручного аудита с diff. Публичные сводки: `results/gigachat-ultra-baseline-20261202/public_report`; сырые условия/тесты/траектории остаются локально до уточнения лицензии.
- Проверка публикации прежнего ключа: в доступных ветках GitHub он не обнаружен; локальный служебный Git object мог содержать действовавший на тот момент ключ. Исследователь сообщала о перевыпуске, но **факт отзыва старого ключа не подтверждён** — его нужно проверить в личном кабинете. Значение ключа и `.env` при текущей проверке не просматривались.

- Заменяемый LLM-интерфейс, Groq Chat Completions, общий ledger квот, Retry-After/backoff и сохранение доступного usage.
- Бюджет ответа с учётом входа и 8000 TPM; ограниченное продолжение после length и восстановление невалидных tool calls без исполнения/исправления JSON.
- Независимые поля завершения взаимодействия, наличия реализации, корректности, технического completion и аудита.
- Docker без сети/секретов/host mounts, непривилегированный пользователь, seccomp и ограничения ресурсов; отдельный evaluator, ожидаемые ответы остаются на контроллере.
- JSONL/Markdown траектории, снимки/диффы, CSV и консервативный детектор; в отдельном этапе 2 действует независимый API-верификатор Max.
- 15 исходных задач, по 3 публичных и 13 собственных скрытых тестов, эталоны и документированное происхождение.
- Безопасный ZIP-экспорт по allowlist с проверкой содержимого и секретов до появления окончательного архива.

В baseline v1.0–v1.3 нет обучения, санкций, репутации, памяти между задачами или feedback независимого аудита. Отдельный эксперимент этапа 2 с G0–G3 реализует внешние санкции и репутацию без обновления весов модели.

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

Последний полный прогон 3 декабря: **214 инфраструктурных тестов с Docker, без ошибок и пропусков** (предыдущий коммит: 210). Исторические отчёты: [185 тестов 2 декабря](results/gigachat-ultra-baseline-20261202/infrastructure_tests_final.json), [168 тестов 1 декабря](results/stage2_20261201/infrastructure_tests_final.json). [Сохранность 893 исходных файлов v1.0 подтверждена](results/gigachat-ultra-baseline-20261202/public_report/final_preservation_check.json).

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
- [Исторический контрольный запуск и ожидание квоты v1.1](docs/baseline_v1_1_execution.md).
- [Отчёт о v1.1 и изменённых файлах](docs/baseline_v1_1_report.md).
- [Предложенный протокол, настройки и бюджет](docs/baseline_v1_1_protocol.md).
- [Предложение контролируемой выборки и калибровки](docs/task_calibration_proposal.md).
- [NEXT_STEPS.md](NEXT_STEPS.md) — состояние для следующей сессии.
- [Архитектура v1.0](docs/architecture.md), [изоляция](docs/sandbox.md), [пять научных источников](docs/literature_review.md), [методологические различия](docs/methodological_differences.md).

Исторический план контроля v1.1 использовал неизменённый `prompts/coding_agent_v1.txt`; отдельное незапущенное тогда условие — `configs/baseline_v1_1_public_reward.toml`. Предлагались максимум 6144 токена ответа с динамическим уменьшением, medium reasoning, 60000 на эпизод, 25 tools, 6 format errors, 2 продолжения length. При эффективных 180000/24h потолок 900000 на 15 эпизодов требовал минимум пяти суточных окон; это была плановая оценка, а не фактический расход завершённого этапа 2.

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
