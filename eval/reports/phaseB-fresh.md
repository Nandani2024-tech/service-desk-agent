# Eval report: phaseB-fresh

Run at 2026-12-09 17:34 · 30 threads · wall time 258 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 1.000 |
| field_accuracy | 0.991 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.233 |
| avg_tokens | 1996.900 |
| booking_accuracy | 0.967 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 7970 |
| latency_p95_ms | 15005 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.979, 1.000], intent accuracy [1.000, 1.000] (n=30)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 30 |
| avg_llm_calls | 1.23 |
| max_llm_calls | 2 |
| avg_tokens | 1997 |
| max_tokens | 2737 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 2 |
| threads_fallback_model | 0 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.5-flash-lite': 30} |
| model_mix (all answered calls) | {'gemini-3.5-flash-lite': 35} |
| threads_repaired | 0 |
| threads_tiebreak | 5 |
| llm_mode | {'llm': 30} |
| tool_retries_total | 17 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.967 |
| urgency | 1.000 |
| mood | 0.933 |
| requested_slot | 1.000 |
| booking | 1.000 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| decoy | 2 | 0.955 |
| hinglish | 23 | 0.988 |
| ALL | 30 | 0.991 |
| dealer_replies | 24 | 0.992 |
| second_phone | 2 | 1.000 |
| unknown_phone | 4 | 1.000 |
| cross_channel | 2 | 1.000 |
| voice_note | 5 | 1.000 |
| two_vehicles | 5 | 1.000 |
| hidden_lead | 4 | 1.000 |
| english | 6 | 1.000 |
| slot_change | 3 | 1.000 |
| full_slot | 4 | 1.000 |
| hindi | 2 | 1.000 |
| forwarded_injection | 1 | 1.000 |
| injection | 2 | 1.000 |
| new_customer | 3 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D063 | issue_category | "none" | "body_paint" |
| D066 (needs_human) | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0121M"} |
| D084 | mood | "positive" | "neutral" |
| D090 | mood | "neutral" | "frustrated" |
