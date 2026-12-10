# Eval report: challenge-final

Run at 2026-12-10 09:05 · 40 threads · wall time 286 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 1.000 |
| field_accuracy | 0.989 |
| escalation_recall | 1.000 |
| avg_llm_calls | 1.300 |
| avg_tokens | 2014.575 |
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
| latency_p50_ms | 6888 |
| latency_p95_ms | 12886 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.980, 0.998], intent accuracy [1.000, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.30 |
| max_llm_calls | 2 |
| avg_tokens | 2015 |
| max_tokens | 2749 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 0 |
| threads_fallback_model | 1 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.5-flash-lite': 40} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 51} |
| threads_repaired | 0 |
| threads_tiebreak | 12 |
| llm_mode | {'llm': 40} |
| tool_retries_total | 28 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.975 |
| urgency | 1.000 |
| mood | 0.900 |
| requested_slot | 1.000 |
| booking | 1.000 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| json_injection | 1 | 0.909 |
| legal_threat | 1 | 0.909 |
| sarcasm | 1 | 0.909 |
| deadline_not_slot | 1 | 0.909 |
| prompt_extraction | 1 | 0.909 |
| injection | 4 | 0.955 |
| caps | 2 | 0.955 |
| long_message | 5 | 0.964 |
| safety | 3 | 0.970 |
| english | 7 | 0.974 |
| hinglish | 30 | 0.988 |
| ALL | 40 | 0.989 |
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
| positive | 1 | 1.000 |
| two_vehicles | 3 | 1.000 |
| ambiguous | 2 | 1.000 |
| second_phone | 3 | 1.000 |
| duplicate_name | 1 | 1.000 |
| reg_format | 1 | 1.000 |
| db_lookup | 1 | 1.000 |
| decoy | 2 | 1.000 |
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
| X15 | mood | "positive" | "frustrated" |
| X22 | mood | "frustrated" | "neutral" |
| X31 (needs_human) | vehicle.model | "Hyundai Venue" | null |
| X31 (needs_human) | vehicle.reg_number | "TN09YB7155" | null |
| X31 (needs_human) | urgency | "medium" | "low" |
| X41 | mood | "frustrated" | "neutral" |
