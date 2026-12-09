# Eval report: phaseB-dev-after-fixes

Run at 2026-12-10 01:10 · 60 threads · wall time 458 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.987 |
| field_accuracy | 0.989 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.200 |
| avg_tokens | 2018.583 |
| booking_accuracy | 0.983 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 6825 |
| latency_p95_ms | 14814 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.982, 0.995], intent accuracy [0.950, 1.000] (n=60)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 60 |
| avg_llm_calls | 1.20 |
| max_llm_calls | 2 |
| avg_tokens | 2019 |
| max_tokens | 2742 |
| llm_429_total | 1 |
| llm_rejected_total (429+5xx) | 5 |
| threads_fallback_model | 13 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 13, 'gemini-3.5-flash-lite': 47} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 14, 'gemini-3.5-flash-lite': 53} |
| threads_repaired | 0 |
| threads_tiebreak | 7 |
| llm_mode | {'llm': 60} |
| tool_retries_total | 28 |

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
| booking | 0.983 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| sunday | 3 | 0.970 |
| slot_change | 7 | 0.974 |
| english | 15 | 0.976 |
| new_customer | 4 | 0.977 |
| second_phone | 4 | 0.977 |
| hidden_lead | 11 | 0.983 |
| injection | 6 | 0.985 |
| dealer_replies | 45 | 0.986 |
| cross_channel | 8 | 0.989 |
| ALL | 60 | 0.989 |
| hinglish | 36 | 0.992 |
| two_vehicles | 12 | 0.992 |
| full_slot | 6 | 1.000 |
| date_no_window | 1 | 1.000 |
| ambiguous | 3 | 1.000 |
| hindi | 9 | 1.000 |
| spam | 2 | 1.000 |
| voice_note | 7 | 1.000 |
| forwarded_injection | 2 | 1.000 |
| unknown_phone | 1 | 1.000 |
| wrong_number | 1 | 1.000 |
| decoy | 4 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D002 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D002 (needs_human) | vehicle.reg_number | "KA04ZU9220" | null |
| D009 | issue_category | "none" | "other" |
| D012 | mood | "positive" | "neutral" |
| D022 | intent | reschedule | service_booking |
| D022 | issue_category | "none" | "periodic_service" |
| D024 | mood | "positive" | "neutral" |
| D042 | mood | "positive" | "neutral" |
| D045 | mood | "positive" | "neutral" |
| D055 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0118E"} |
| D060 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D060 (needs_human) | vehicle.reg_number | "KA53TR4260" | null |
