# Error report: fresh-heldout-final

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
- over 120 s: 1 D088 (306198 ms)
- max latency: 306198 ms
- avg_tokens: 1906 (max 2748), avg_llm_calls: 1.32 (max 4)
- needs_human: 1 D066 (acceptable)

## Misses by field

| field | misses | threads |
|---|---:|---|
| urgency | 2 | D068 D100 |
| issue_category | 1 | D062 |
| vehicle.model | 1 | D068 |
| vehicle.reg_number | 1 | D068 |
| mood | 1 | D084 |

## Miss patterns (field: got -> expected)

| field | got | expected | n | threads |
|---|---|---|---:|---|
| urgency | "high" | "low" | 2 | D068 D100 |
| issue_category | "periodic_service" | "none" | 1 | D062 |
| vehicle.model | "value" | "null" | 1 | D068 |
| vehicle.reg_number | "value" | "null" | 1 | D068 |
| mood | "positive" | "neutral" | 1 | D084 |

## Tags of threads with any miss

| tag | missed / n |
|---|---|
| hinglish | 3 / 27 |
| dealer_replies | 2 / 33 |
| hindi | 1 / 6 |
| date_no_window | 1 / 1 |
| ambiguous | 1 / 1 |
| decoy | 1 / 2 |
| injection | 1 / 3 |
| forwarded_injection | 1 / 2 |
| cross_channel | 1 / 4 |
