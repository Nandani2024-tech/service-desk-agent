# Eval report: fresh-heldout-final

Run at 2026-12-10 09:17 · 40 threads · wall time 650 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.982 |
| field_accuracy | 0.986 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.325 |
| avg_tokens | 1906.050 |
| booking_accuracy | 1.000 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 6759 |
| latency_p95_ms | 32911 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.968, 0.998], intent accuracy [0.925, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.32 |
| max_llm_calls | 4 |
| avg_tokens | 1906 |
| max_tokens | 2748 |
| llm_429_total | 1 |
| llm_rejected_total (429+5xx) | 9 |
| threads_fallback_model | 14 |
| threads_fallback_rules_only | 2 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 14, 'gemini-3.5-flash-lite': 24, 'none (rules)': 2} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 16, 'gemini-3.5-flash-lite': 28} |
| threads_repaired | 0 |
| threads_tiebreak | 6 |
| llm_mode | {'llm': 38, 'llm_failed': 2} |
| tool_retries_total | 20 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 0.975 |
| vehicle.reg_number | 0.975 |
| issue_category | 0.975 |
| urgency | 0.950 |
| mood | 0.975 |
| requested_slot | 1.000 |
| booking | 1.000 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| date_no_window | 1 | 0.727 |
| ambiguous | 1 | 0.727 |
| hindi | 6 | 0.955 |
| decoy | 2 | 0.955 |
| forwarded_injection | 2 | 0.955 |
| injection | 3 | 0.970 |
| cross_channel | 4 | 0.977 |
| ALL | 40 | 0.986 |
| dealer_replies | 33 | 0.989 |
| hinglish | 27 | 0.990 |
| second_phone | 2 | 1.000 |
| unknown_phone | 4 | 1.000 |
| voice_note | 5 | 1.000 |
| two_vehicles | 7 | 1.000 |
| hidden_lead | 6 | 1.000 |
| english | 8 | 1.000 |
| slot_change | 5 | 1.000 |
| full_slot | 5 | 1.000 |
| new_customer | 4 | 1.000 |
| sunday | 2 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D062 | issue_category | "periodic_service" | "none" |
| D068 | vehicle.model | "Maruti Brezza" | null |
| D068 | vehicle.reg_number | "KA03WB6910" | null |
| D068 | urgency | "high" | "low" |
| D084 | mood | "positive" | "neutral" |
| D092 | intent | service_booking | pickup_drop |
| D100 | urgency | "high" | "low" |
