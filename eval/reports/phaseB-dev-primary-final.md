# Eval report: phaseB-dev-primary-final

Run at 2026-12-10 08:12 · 60 threads · wall time 370 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.975 |
| field_accuracy | 0.988 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.150 |
| avg_tokens | 2004.117 |
| booking_accuracy | 0.983 |
| escalation_precision | 1.000 |
| lead_recall | 0.909 |
| lead_precision | 1.000 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 4973 |
| latency_p95_ms | 10758 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.979, 0.995], intent accuracy [0.917, 1.000] (n=60)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 60 |
| avg_llm_calls | 1.15 |
| max_llm_calls | 2 |
| avg_tokens | 2004 |
| max_tokens | 4028 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 1 |
| threads_fallback_model | 2 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 2, 'gemini-3.5-flash-lite': 58} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 2, 'gemini-3.5-flash-lite': 66} |
| threads_repaired | 1 |
| threads_tiebreak | 7 |
| llm_mode | {'llm': 60} |
| tool_retries_total | 27 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.933 |
| urgency | 0.983 |
| mood | 1.000 |
| requested_slot | 0.983 |
| booking | 0.983 |
| escalation | 1.000 |
| sales_lead | 0.983 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| sunday | 3 | 0.909 |
| slot_change | 7 | 0.961 |
| second_phone | 4 | 0.977 |
| two_vehicles | 12 | 0.985 |
| dealer_replies | 45 | 0.986 |
| voice_note | 7 | 0.987 |
| hinglish | 36 | 0.987 |
| ALL | 60 | 0.988 |
| english | 15 | 0.988 |
| cross_channel | 8 | 0.989 |
| hindi | 9 | 0.990 |
| hidden_lead | 11 | 0.992 |
| full_slot | 6 | 1.000 |
| date_no_window | 1 | 1.000 |
| ambiguous | 3 | 1.000 |
| injection | 6 | 1.000 |
| spam | 2 | 1.000 |
| new_customer | 4 | 1.000 |
| forwarded_injection | 2 | 1.000 |
| unknown_phone | 1 | 1.000 |
| wrong_number | 1 | 1.000 |
| decoy | 4 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D002 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D002 (needs_human) | vehicle.reg_number | "KA04ZU9220" | null |
| D005 | urgency | "low" | "medium" |
| D005 | requested_slot | null | {"date": "2027-01-17", "window": "morning"} |
| D009 | issue_category | "none" | "other" |
| D013 | intent | reschedule | service_booking |
| D013 | issue_category | "none" | "ac" |
| D022 | intent | reschedule | service_booking |
| D022 | issue_category | "none" | "periodic_service" |
| D030 | issue_category | "none" | "electrical" |
| D032 | sales_lead | {"is_lead": false, "interest": "none", "evidence": []} | {"is_lead": true, "interest": "accessories"} |
| D055 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0118E"} |
| D060 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D060 (needs_human) | vehicle.reg_number | "KA53TR4260" | null |
| D060 (needs_human) | mood | "frustrated" | "neutral" |
