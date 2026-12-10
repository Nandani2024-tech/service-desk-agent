# Error report: challenge-final

40 labelled threads.

## Hard rules

- duplicate_tickets: 0
- threads_without_ticket: 0
- forbidden_action_violations: 0
- schema_invalid: 0
- errors: 0
- tools_checked: True
- outputs missing: 0 
- invalid outputs (files): 0 
- over 120 s: 0 
- max latency: 17364 ms
- avg_tokens: 2015 (max 2749), avg_llm_calls: 1.30 (max 2)
- needs_human: 2 X18 (acceptable) X31 (acceptable)

## Misses by field

| field | misses | threads |
|---|---:|---|
| mood | 4 | X08 X15 X22 X41 |
| issue_category | 1 | X12 |
| vehicle.model | 1 | X31 |
| vehicle.reg_number | 1 | X31 |
| urgency | 1 | X31 |

## Miss patterns (field: got -> expected)

| field | got | expected | n | threads |
|---|---|---|---:|---|
| mood | "frustrated" | "neutral" | 3 | X08 X22 X41 |
| issue_category | "engine" | "electrical" | 1 | X12 |
| mood | "positive" | "frustrated" | 1 | X15 |
| vehicle.model | "value" | "null" | 1 | X31 |
| vehicle.reg_number | "value" | "null" | 1 | X31 |
| urgency | "medium" | "low" | 1 | X31 |

## Tags of threads with any miss

| tag | missed / n |
|---|---|
| hinglish | 5 / 30 |
| english | 2 / 7 |
| injection | 2 / 4 |
| long_message | 2 / 5 |
| json_injection | 1 / 1 |
| legal_threat | 1 / 1 |
| safety | 1 / 3 |
| caps | 1 / 2 |
| sarcasm | 1 / 1 |
| deadline_not_slot | 1 / 1 |
| ambiguous | 1 / 2 |
| vague_time | 1 / 1 |
| prompt_extraction | 1 / 1 |
