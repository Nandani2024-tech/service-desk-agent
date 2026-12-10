# Error report: fresh-heldout-v2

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
- max latency: 15179 ms
- avg_tokens: 2031 (max 2752), avg_llm_calls: 1.20 (max 2)
- needs_human: 2 D066 (acceptable) D068 (acceptable)

## Misses by field

| field | misses | threads |
|---|---:|---|
| mood | 3 | D062 D084 D090 |
| requested_slot | 2 | D062 D088 |
| booking | 2 | D062 D088 |
| urgency | 2 | D079 D100 |
| issue_category | 1 | D062 |
| vehicle.model | 1 | D068 |
| vehicle.reg_number | 1 | D068 |

## Miss patterns (field: got -> expected)

| field | got | expected | n | threads |
|---|---|---|---:|---|
| requested_slot | "none" | "slot" | 2 | D062 D088 |
| booking | "awaiting_customer" | "booked" | 2 | D062 D088 |
| issue_category | "periodic_service" | "none" | 1 | D062 |
| mood | "neutral" | "positive" | 1 | D062 |
| vehicle.model | "value" | "null" | 1 | D068 |
| vehicle.reg_number | "value" | "null" | 1 | D068 |
| urgency | "medium" | "high" | 1 | D079 |
| mood | "positive" | "neutral" | 1 | D084 |
| mood | "neutral" | "frustrated" | 1 | D090 |
| urgency | "high" | "low" | 1 | D100 |

## Tags of threads with any miss

| tag | missed / n |
|---|---|
| hinglish | 6 / 27 |
| dealer_replies | 5 / 33 |
| hindi | 1 / 6 |
| date_no_window | 1 / 1 |
| ambiguous | 1 / 1 |
| decoy | 1 / 2 |
| hidden_lead | 1 / 6 |
| injection | 1 / 3 |
| forwarded_injection | 1 / 2 |
| cross_channel | 1 / 4 |
