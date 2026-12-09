# Eval report: phaseB-dev

Run at 2026-12-09 17:29 · 60 threads · wall time 550 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.975 |
| field_accuracy | 0.988 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.250 |
| avg_tokens | 1955.783 |
| booking_accuracy | 0.983 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 0.917 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 7298 |
| latency_p95_ms | 16721 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.977, 0.995], intent accuracy [0.917, 1.000] (n=60)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 60 |
| avg_llm_calls | 1.25 |
| max_llm_calls | 3 |
| avg_tokens | 1956 |
| max_tokens | 2716 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 8 |
| threads_fallback_model | 1 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 59} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 66} |
| threads_repaired | 0 |
| threads_tiebreak | 7 |
| llm_mode | {'llm': 60} |
| tool_retries_total | 22 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.950 |
| urgency | 0.983 |
| mood | 0.967 |
| requested_slot | 1.000 |
| booking | 0.983 |
| escalation | 1.000 |
| sales_lead | 0.983 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| second_phone | 4 | 0.955 |
| slot_change | 7 | 0.961 |
| sunday | 3 | 0.970 |
| cross_channel | 8 | 0.977 |
| decoy | 4 | 0.977 |
| hidden_lead | 11 | 0.983 |
| full_slot | 6 | 0.985 |
| hinglish | 36 | 0.985 |
| injection | 6 | 0.985 |
| dealer_replies | 45 | 0.986 |
| english | 15 | 0.988 |
| ALL | 60 | 0.988 |
| two_vehicles | 12 | 0.992 |
| date_no_window | 1 | 1.000 |
| ambiguous | 3 | 1.000 |
| hindi | 9 | 1.000 |
| spam | 2 | 1.000 |
| new_customer | 4 | 1.000 |
| voice_note | 7 | 1.000 |
| forwarded_injection | 2 | 1.000 |
| unknown_phone | 1 | 1.000 |
| wrong_number | 1 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D002 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D002 (needs_human) | vehicle.reg_number | "KA04ZU9220" | null |
| D009 | issue_category | "none" | "other" |
| D022 | intent | reschedule | service_booking |
| D022 | issue_category | "none" | "periodic_service" |
| D024 | mood | "positive" | "neutral" |
| D027 | urgency | "medium" | "low" |
| D027 | mood | "neutral" | "frustrated" |
| D038 | sales_lead | {"is_lead": true, "interest": "accessories", "evidence": ["Also what's the price of a new battery, do you stock Amaron?"]} | {"is_lead": false, "interest": "none"} |
| D055 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0118E"} |
| D057 | intent | reschedule | service_booking |
| D057 | issue_category | "none" | "periodic_service" |
| D060 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D060 (needs_human) | vehicle.reg_number | "KA53TR4260" | null |
