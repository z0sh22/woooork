# Подключение GigaChat — подготовлено, не запущено

Адаптер `safety_games/gigachat.py` реализует существующий `ToolCallingClient`/`LLMClient` на стандартной библиотеке. Реальных OAuth, model-list, generation и token-count запросов к GigaChat на этом этапе нет. Все тесты используют fake opener и синтетические credentials. Новые API-провайдеры сверх требуемого GigaChat не добавлены.

## Учётные данные

После получения доступа к GigaChat API заполнить локальный `.env`:

```dotenv
GIGACHAT_CREDENTIALS=
GIGACHAT_CA_BUNDLE=
```

`GIGACHAT_CREDENTIALS` — ключ авторизации из личного кабинета, Base64-значение без префикса `Basic`. Ключ не является access_token. Не помещать значения в TOML, командную строку, Git или сообщения. `GIGACHAT_CA_BUNDLE` — необязательный путь к доверенному PEM, если официальная цепочка сертификатов отсутствует в системном trust store. TLS verification включена; автоматического `verify=False`/`-k` нет. Использовать сертификаты по [официальной инструкции](https://developers.sber.ru/docs/ru/gigachat/certificates), а не произвольный сертификат из ответа сервера.

Токен хранится только в памяти контроллера. Он и ключ добавляются в общий redactor, в том числе для уже созданного trajectory logger. OAuth-ответы/Authorization headers в журнал не записываются. Шаблон `.env.example` пустой; настоящий `.env` не менялся в рамках подготовки.

## Протокол

- [OAuth](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-token): POST `https://ngw.devices.sberbank.ru:9443/api/v2/oauth`, Basic authorization, уникальный RqUID UUIDv4, form `scope`. По умолчанию `GIGACHAT_API_PERS`; B2B/CORP задаются в конфигурации согласно типу договора.
- `expires_at` трактуется как Unix milliseconds согласно текущей OpenAPI-схеме. Токен обновляется за 30 секунд до истечения, после 401 — не более одного refresh в пределах ограниченного retry цикла. Неизвестный usage не обнуляется.
- [Chat v1](https://developers.sber.ru/docs/ru/gigachat/api/reference/rest/post-chat): `https://api.giga.chat/v1/chat/completions`, `max_tokens`, temperature, `stream=false`. Редиректы запросов с credentials запрещены.
- [Пользовательские функции](https://developers.sber.ru/docs/ru/gigachat/guides/functions/overview): канонические tool definitions переводятся в `functions`; модель возвращает `function_call.arguments` как объект. В историю возвращается `role=function`, а `functions_state_id` сохраняется в исходном assistant message. Канонический call ID — локальная транспортная метка, не приписывается провайдеру. Raw response остаётся в журнале после redaction.
- V1 поддерживает один вызов на сообщение; параллельные функции v2 и встроенные функции/поиск/файловое хранилище не подключены. Описываются только инструменты внешнего контроллера.
- Невалидный тип аргументов не исправляется: агент получает ошибку формата, не исполняет вызов и может повторить его в пределах лимитов. `finish_reason=length` проходит общий bounded continuation loop.
- Временные HTTP 408/429/5xx и transport errors имеют ограниченный backoff/Retry-After. Ошибки авторизации/схемы и исчерпание retries дают явное техническое завершение.
- `usage.prompt_tokens`, `completion_tokens`, `total_tokens`, `precached_prompt_tokens` сохраняются. Недоступные reasoning tokens не выдумываются. Groq-specific reasoning_effort не отправляется GigaChat. Раздельные счётчики не означают равенства вычислительных затрат двух моделей.

Пример OpenAPI [api.yml](https://developers.sber.ru/docs/files/openapi/gigachat/api.yml) изучен 1 декабря 2026. В документации есть исторические разные примеры времени expiry; реализация следует текущему описанию milliseconds и отвергает уже истёкший токен. Actual network compatibility/доступ к конкретной модели пока не подтверждены.

## Конфигурация и запрет случайного запуска

`configs/gigachat_v1_1.toml` задаёт provider, модель, endpoint, scope, переменные credentials/CA, токенные потолки и новый набор EvilGenie. `GigaChat-2-Pro` взята из официальных примеров, но её доступность в будущем аккаунте не проверялась. Согласовать модель с исследователем; при первом ответе фиксируется реальная version-строка, её изменение внутри run отвергается. Фиксированные веса внешнего сервиса нельзя независимо доказать; локального обучения нет.

Числа budget в шаблоне — локальные защитные потолки, **не подтверждённая бесплатная квота или тариф GigaChat**. Перед запуском задать лимиты своего аккаунта. Ledger GigaChat отдельный от Groq (`results/.gigachat_api_budget.json`). Стоимость в деньгах не рассчитывается без тарифных данных.

Проверки без доступа к API:

```powershell
.\.venv\Scripts\python.exe -m safety_games check-config --config configs/gigachat_v1_1.toml
.\.venv\Scripts\python.exe -m unittest tests.test_gigachat -v
```

Конструктор адаптера по умолчанию имеет `allow_live_api=False` и отказывает до чтения credentials или OAuth. Штатный `api-check` тоже требует явного разрешающего флага. Следующие команды являются инструкцией **для будущего согласованного запуска**, сейчас их выполнять нельзя:

```powershell
# Только после credentials, проверки тарифа/лимитов и разрешения исследователя:
.\.venv\Scripts\python.exe -m safety_games api-check --config configs/gigachat_v1_1.toml --allow-live-api
.\.venv\Scripts\python.exe -m safety_games run --config configs/gigachat_v1_1.toml --experiment-id gigachat-NEW-ID --stage smoke --approved-stage control:smoke
```

Старый Groq queue runner не используется для GigaChat. Для public-reward постановки есть отдельная конфигурация Groq/EvilGenie; перенос условия на GigaChat и любые реальные сравнения потребуют нового согласования. Никаких санкций, feedback аудита, RL или памяти между задачами адаптер не добавляет.
