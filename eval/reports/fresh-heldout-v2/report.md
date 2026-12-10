# Eval report: fresh-heldout-v2

Run at 2026-12-10 09:42 · 40 threads · wall time 230 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 1.000 |
| field_accuracy | 0.977 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.200 |
| avg_tokens | 2031.325 |
| booking_accuracy | 0.950 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 4765 |
| latency_p95_ms | 11165 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.955, 0.995], intent accuracy [1.000, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.20 |
| max_llm_calls | 2 |
| avg_tokens | 2031 |
| max_tokens | 2752 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 0 |
| threads_fallback_model | 1 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 39} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 47} |
| threads_repaired | 0 |
| threads_tiebreak | 8 |
| llm_mode | {'llm': 40} |
| tool_retries_total | 7 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.975 |
| urgency | 0.950 |
| mood | 0.925 |
| requested_slot | 0.950 |
| booking | 0.950 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| decoy | 2 | 0.955 |
| forwarded_injection | 2 | 0.955 |
| hinglish | 27 | 0.966 |
| hidden_lead | 6 | 0.970 |
| injection | 3 | 0.970 |
| cross_channel | 4 | 0.977 |
| ALL | 40 | 0.977 |
| dealer_replies | 33 | 0.978 |
| second_phone | 2 | 1.000 |
| unknown_phone | 4 | 1.000 |
| hindi | 6 | 1.000 |
| voice_note | 5 | 1.000 |
| two_vehicles | 7 | 1.000 |
| date_no_window | 1 | 1.000 |
| ambiguous | 1 | 1.000 |
| english | 8 | 1.000 |
| slot_change | 5 | 1.000 |
| full_slot | 5 | 1.000 |
| new_customer | 4 | 1.000 |
| sunday | 2 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D062 | issue_category | "periodic_service" | "none" |
| D062 | mood | "neutral" | "positive" |
| D062 | requested_slot | null | {"date": "2027-01-15", "window": "evening"} |
| D062 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0115E"} |
| D068 (needs_human) | vehicle.model | "Maruti Brezza" | null |
| D068 (needs_human) | vehicle.reg_number | "KA03WB6910" | null |
| D079 | urgency | "medium" | "high" |
| D084 | mood | "positive" | "neutral" |
| D088 | requested_slot | null | {"date": "2027-01-14", "window": "morning"} |
| D088 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0114M"} |
| D090 | mood | "neutral" | "frustrated" |
| D100 | urgency | "high" | "low" |
