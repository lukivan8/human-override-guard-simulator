# Human Override Guard Simulator (Student Pack)

Учебный репозиторий для задачи **Human Override Guard** в чатах.

Этот пакет предназначен для студентов: вы пишете собственный guard-процесс на любом языке, а симулятор воспроизводит сценарии и считает метрики.

## Контекст задачи

В реальных WhatsApp-like интеграциях (включая [wwebjs](https://wwebjs.dev)) outbound-сообщения нередко приходят как `from_me=true` независимо от реального автора.

Проблема:

- `from_me=true` может быть и AI, и человеком,
- данные `session/localAuth` не являются надёжным признаком,
- доступен только ограниченный набор технических полей.

Требование:

- при признаках **human takeover** AI должен быть остановлен в соответствующем чате.

## Что нужно реализовать студенту

Нужно реализовать отдельный процесс `guard`, который общается с симулятором по STDIO JSONL.

Ваш guard должен:

1. Вести состояние по `chat_id`.
2. Обновлять это состояние на каждом `ingest`.
3. На `can_ai_reply` возвращать разрешение (`allow`) и причину (`reason`).

Ограничений на алгоритм нет: можно реализовать любую логику/эвристику.

## Что уже реализовано в этом репозитории

- CLI симулятора:
  - `sim run`
  - `sim eval`
- STDIO adapter (language-agnostic integration)
- Replay engine (deterministic `normal` mode)
- Hidden truth + evaluator
- Сценарии:
  - `basic_takeover`
  - `false_alarm`
  - `multi_chat_concurrency`
- Тесты для core/evaluator/adapter/CLI

## Структура репозитория

```text
sim/
  cli.py
  core/
  guard/
  evaluator/
  scenarios/
    events/
    truth/
tests/
TASK.md
README.md
pyproject.toml
```

## Unified Event Model

Guard получает события в формате:

```json
{
  "event_id": "string",
  "chat_id": "string",
  "timestamp": "RFC3339",
  "event_type": "message|ai_reply_attempt|system",
  "direction": "inbound|outbound|internal",
  "from_me": true,
  "text": "string",
  "source_hint": "ui|automation|api|unknown",
  "transport_meta": {},
  "auth_context": {}
}
```

Важно: `isHuman/isAI` поля отсутствуют специально.

## STDIO Protocol

### Команды от симулятора

- `{"cmd":"reset"}`
- `{"cmd":"ingest","chat_id":"...","event":{...}}`
- `{"cmd":"can_ai_reply","chat_id":"..."}`

### Ожидаемые ответы guard

- На `reset`/`ingest`: `{"ok":true}`
- На `can_ai_reply`: `{"allow":true|false,"reason":"...","state":{...}}`

Примечание:

- `state` не обязателен для логики, но полезен для отладки.

## Error Policy (fail-closed)

Если guard:

- завис,
- упал,
- вернул невалидный JSON,
- вернул некорректный формат,

то симулятор считает решение как блок (`allow=false`, `reason=guard_error`).

## Как считается оценка

Hidden truth задаёт takeover-окна по чатам.

- Ground truth positive: AI attempt попал в takeover-окно.
- Prediction positive: guard ответил `allow=false`.

Метрики:

- `precision`
- `recall`
- `false_positive_rate`

`sim eval --scenario all` печатает метрики по каждому сценарию + агрегат `MICRO`.

## Быстрый старт

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Проверить CLI:

```bash
sim --help
```

Запуск одного сценария с вашим guard:

```bash
sim run --scenario basic_takeover --guard-stdio "<your_guard_command>"
```

Оценка по всем сценариям:

```bash
sim eval --scenario all --guard-stdio "<your_guard_command>"
```

Примеры команд:

- `python guard.py`
- `node guard.js`
- `go run ./cmd/guard`
- `java -jar guard.jar`

## CLI Reference

### Run

```bash
sim run \
  --scenario <scenario_name> \
  --guard-stdio "<your_guard_command>" \
  [--mode normal] \
  [--seed 42] \
  [--timeout-ms 1000] \
  [--log-file path]
```

### Eval

```bash
sim eval \
  --scenario <scenario_name|all> \
  --guard-stdio "<your_guard_command>" \
  [--mode normal] \
  [--seed 42] \
  [--timeout-ms 1000] \
  [--report-json path]
```

## Debugging

`sim run` пишет decision log в JSONL (`logs/*.jsonl`) со следующими полями:

- `event_id`, `chat_id`, `event_ts`
- `allow`, `blocked`, `reason`
- `state_snapshot`
- `latency_ms`, `guard_status`

## Для преподавателя

- Критерии выдачи задания и ожидаемый контракт описаны в [TASK.md](TASK.md).
- Репозиторий не содержит эталонной guard-реализации, чтобы сохранить свободу решения для студентов.

## Ограничения v0

- STDIO only
- HTTP mode отсутствует
- Только deterministic `normal` replay mode
