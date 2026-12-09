# Eval report: phaseB-heldout

Run at 2026-12-09 23:06 · 10 threads · wall time 109 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 1.000 |
| field_accuracy | 0.927 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.500 |
| avg_tokens | 2053.200 |
| booking_accuracy | 0.900 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 7802 |
| latency_p95_ms | 25560 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.845, 1.000], intent accuracy [1.000, 1.000] (n=10)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 10 |
| avg_llm_calls | 1.50 |
| max_llm_calls | 3 |
| avg_tokens | 2053 |
| max_tokens | 2637 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 2 |
| threads_fallback_model | 0 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.5-flash-lite': 10} |
| model_mix (all answered calls) | {'gemini-3.5-flash-lite': 13} |
| threads_repaired | 0 |
| threads_tiebreak | 3 |
| llm_mode | {'llm': 10} |
| tool_retries_total | 7 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 0.900 |
| vehicle.reg_number | 0.900 |
| issue_category | 0.900 |
| urgency | 0.800 |
| mood | 0.900 |
| requested_slot | 0.900 |
| booking | 0.900 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| date_no_window | 1 | 0.727 |
| ambiguous | 1 | 0.727 |
| hinglish | 4 | 0.886 |
| injection | 1 | 0.909 |
| forwarded_injection | 1 | 0.909 |
| ALL | 10 | 0.927 |
| dealer_replies | 9 | 0.929 |
| hindi | 4 | 0.932 |
| cross_channel | 2 | 0.955 |
| english | 2 | 1.000 |
| two_vehicles | 2 | 1.000 |
| hidden_lead | 2 | 1.000 |
| new_customer | 1 | 1.000 |
| sunday | 2 | 1.000 |
| slot_change | 2 | 1.000 |
| full_slot | 1 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D062 | issue_category | "periodic_service" | "none" |
| D062 | mood | "neutral" | "positive" |
| D062 | requested_slot | null | {"date": "2027-01-15", "window": "evening"} |
| D062 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0115E"} |
| D068 | vehicle.model | "Maruti Brezza" | null |
| D068 | vehicle.reg_number | "KA03WB6910" | null |
| D068 | urgency | "high" | "low" |
| D100 | urgency | "high" | "low" |
