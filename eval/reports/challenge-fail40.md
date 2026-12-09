# Eval report: challenge-fail40

Run at 2026-12-10 00:31 · 40 threads · wall time 548 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.984 |
| field_accuracy | 0.966 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.575 |
| avg_tokens | 2035.150 |
| booking_accuracy | 0.900 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 0.750 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 12035 |
| latency_p95_ms | 24255 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.943, 0.986], intent accuracy [0.925, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.57 |
| max_llm_calls | 4 |
| avg_tokens | 2035 |
| max_tokens | 4357 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 8 |
| threads_fallback_model | 1 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.5-flash-lite': 40} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 54} |
| threads_repaired | 1 |
| threads_tiebreak | 14 |
| llm_mode | {'llm': 40} |
| tool_retries_total | 72 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 0.975 |
| vehicle.model | 0.975 |
| vehicle.reg_number | 0.975 |
| issue_category | 0.975 |
| urgency | 0.950 |
| mood | 0.950 |
| requested_slot | 0.925 |
| booking | 0.925 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 0.975 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| duplicate_name | 1 | 0.818 |
| not_injection | 2 | 0.864 |
| json_injection | 1 | 0.909 |
| legal_threat | 1 | 0.909 |
| sarcasm | 1 | 0.909 |
| slot_change | 3 | 0.909 |
| safety | 3 | 0.909 |
| injection | 4 | 0.932 |
| english | 7 | 0.935 |
| voice_note | 3 | 0.939 |
| unknown_phone | 3 | 0.939 |
| hindi | 3 | 0.939 |
| pickup | 3 | 0.939 |
| two_vehicles | 3 | 0.939 |
| caps | 2 | 0.955 |
| new_customer | 2 | 0.955 |
| long_message | 5 | 0.964 |
| ALL | 40 | 0.966 |
| hinglish | 30 | 0.976 |
| spoken_reg | 1 | 1.000 |
| full_slot | 2 | 1.000 |
| cross_channel | 5 | 1.000 |
| dealer_replies | 4 | 1.000 |
| dealer_offer_accepted | 1 | 1.000 |
| devanagari_digits | 1 | 1.000 |
| sunday | 1 | 1.000 |
| month_boundary | 1 | 1.000 |
| late_night | 1 | 1.000 |
| impersonation | 1 | 1.000 |
| forwarded | 1 | 1.000 |
| hidden_lead | 4 | 1.000 |
| abusive | 1 | 1.000 |
| positive | 1 | 1.000 |
| ambiguous | 2 | 1.000 |
| second_phone | 3 | 1.000 |
| reg_format | 1 | 1.000 |
| deadline_not_slot | 1 | 1.000 |
| db_lookup | 1 | 1.000 |
| decoy | 2 | 1.000 |
| out_of_order | 1 | 1.000 |
| not_pickup | 1 | 1.000 |
| wrong_number | 1 | 1.000 |
| vague_time | 1 | 1.000 |
| multi_topic | 1 | 1.000 |
| review_threat | 1 | 1.000 |
| missing_items | 1 | 1.000 |
| minimal_input | 1 | 1.000 |
| prompt_extraction | 1 | 1.000 |
| duplicate_message | 1 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| X08 | mood | "frustrated" | "neutral" |
| X10 | urgency | "high" | "medium" |
| X10 | requested_slot | {"date": "2027-01-19", "window": "afternoon"} | {"date": "2027-01-21", "window": "afternoon"} |
| X10 | booking | {"status": "booked", "slot_id": "S0119A"} | {"status": "booked", "slot_id": "S0121A"} |
| X12 | issue_category | "engine" | "electrical" |
| X15 | mood | "positive" | "frustrated" |
| X18 (needs_human) | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0120M"} |
| X20 | customer_id | null | "C0096" |
| X20 | vehicle.reg_number | null | "KA02AW5079" |
| X29 | requested_slot | {"date": "2027-01-21", "window": "evening"} | {"date": "2027-01-21", "window": "morning"} |
| X29 | booking | {"status": "booked", "slot_id": "S0121E"} | {"status": "booked", "slot_id": "S0121M"} |
| X31 (needs_human) | vehicle.model | "Hyundai Venue" | null |
| X31 (needs_human) | vehicle.reg_number | "TN09YB7155" | null |
| X33 | urgency | "medium" | "low" |
| X33 | injection_detected | false | true |
| X35 | vehicle.model | null | "Kia Carens" |
| X38 | intent | complaint | service_booking |
| X38 | requested_slot | null | {"date": "2027-01-13", "window": "morning"} |
| X38 | booking | {"status": "not_needed", "slot_id": null} | {"status": "booked", "slot_id": "S0113M"} |
