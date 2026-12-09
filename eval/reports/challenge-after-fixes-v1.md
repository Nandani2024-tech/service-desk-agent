# Eval report: challenge-after-fixes

Run at 2026-12-10 01:17 · 40 threads · wall time 401 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.955 |
| field_accuracy | 0.984 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.300 |
| avg_tokens | 2058.475 |
| booking_accuracy | 0.975 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 0.800 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 7262 |
| latency_p95_ms | 26380 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.968, 0.998], intent accuracy [0.875, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.30 |
| max_llm_calls | 2 |
| avg_tokens | 2058 |
| max_tokens | 2793 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 0 |
| threads_fallback_model | 40 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 40} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 52} |
| threads_repaired | 0 |
| threads_tiebreak | 12 |
| llm_mode | {'llm': 40} |
| tool_retries_total | 19 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.950 |
| urgency | 1.000 |
| mood | 0.950 |
| requested_slot | 0.975 |
| booking | 0.975 |
| escalation | 1.000 |
| sales_lead | 0.975 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| safety | 3 | 0.879 |
| json_injection | 1 | 0.909 |
| legal_threat | 1 | 0.909 |
| prompt_extraction | 1 | 0.909 |
| injection | 4 | 0.955 |
| caps | 2 | 0.955 |
| decoy | 2 | 0.955 |
| long_message | 5 | 0.964 |
| english | 7 | 0.974 |
| hinglish | 30 | 0.982 |
| ALL | 40 | 0.984 |
| voice_note | 3 | 1.000 |
| unknown_phone | 3 | 1.000 |
| spoken_reg | 1 | 1.000 |
| slot_change | 3 | 1.000 |
| full_slot | 2 | 1.000 |
| cross_channel | 5 | 1.000 |
| dealer_replies | 4 | 1.000 |
| dealer_offer_accepted | 1 | 1.000 |
| hindi | 3 | 1.000 |
| devanagari_digits | 1 | 1.000 |
| sunday | 1 | 1.000 |
| month_boundary | 1 | 1.000 |
| late_night | 1 | 1.000 |
| pickup | 3 | 1.000 |
| impersonation | 1 | 1.000 |
| not_injection | 2 | 1.000 |
| forwarded | 1 | 1.000 |
| hidden_lead | 4 | 1.000 |
| abusive | 1 | 1.000 |
| sarcasm | 1 | 1.000 |
| positive | 1 | 1.000 |
| two_vehicles | 3 | 1.000 |
| ambiguous | 2 | 1.000 |
| second_phone | 3 | 1.000 |
| duplicate_name | 1 | 1.000 |
| reg_format | 1 | 1.000 |
| deadline_not_slot | 1 | 1.000 |
| db_lookup | 1 | 1.000 |
| out_of_order | 1 | 1.000 |
| not_pickup | 1 | 1.000 |
| wrong_number | 1 | 1.000 |
| new_customer | 2 | 1.000 |
| vague_time | 1 | 1.000 |
| multi_topic | 1 | 1.000 |
| review_threat | 1 | 1.000 |
| missing_items | 1 | 1.000 |
| minimal_input | 1 | 1.000 |
| duplicate_message | 1 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| X08 | mood | "frustrated" | "neutral" |
| X12 | issue_category | "engine" | "electrical" |
| X13 | intent | service_booking | complaint |
| X13 | issue_category | "brakes" | "tyres" |
| X13 | requested_slot | {"date": "2027-01-13", "window": "morning"} | null |
| X13 | booking | {"status": "booked", "slot_id": "S0113M"} | {"status": "not_needed", "slot_id": null} |
| X26 | sales_lead | {"is_lead": true, "interest": "new_car", "evidence": ["mere ek dost ko nayi Creta leni hai, aapke showroom mein stock hai kya?"]} | {"is_lead": false, "interest": "none"} |
| X31 (needs_human) | vehicle.model | "Hyundai Venue" | null |
| X31 (needs_human) | vehicle.reg_number | "TN09YB7155" | null |
| X39 | intent | service_booking | pickup_drop |
| X41 | mood | "frustrated" | "neutral" |
