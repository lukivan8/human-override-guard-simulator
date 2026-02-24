# Student Assignment: Human Override Guard

## Objective

Implement a language-agnostic guard process that decides whether AI is allowed to send outbound messages in a chat.

The simulator will feed your process with events and evaluate your decisions.

## Constraints

- You may use any language.
- Integration must be STDIO JSONL.
- Your process must handle multiple chats (`chat_id`).
- Do not rely on a perfect author flag (`from_me` is ambiguous by design).

## Required Protocol

Input commands (one JSON per line):

1. `{"cmd":"reset"}`
2. `{"cmd":"ingest","chat_id":"...","event":{...}}`
3. `{"cmd":"can_ai_reply","chat_id":"..."}`

Output format:

- for `reset` and `ingest`: `{"ok":true}`
- for `can_ai_reply`: `{"allow":true|false,"reason":"...","state":{...}}`

## Acceptance Criteria

Your solution is considered valid if:

1. It follows the protocol without crashes/timeouts.
2. `sim eval --scenario all` completes successfully.
3. It demonstrates meaningful takeover detection logic.

## Run Commands

```bash
sim run --scenario basic_takeover --guard-stdio "<your_guard_command>"
sim eval --scenario all --guard-stdio "<your_guard_command>"
```

## Evaluation Metrics

- Precision
- Recall
- False Positive Rate

Higher recall with low false positives is preferred.

## Tips

- Keep per-chat state isolated.
- Be explicit about takeover trigger conditions.
- Return informative `reason` values for easier debugging.
