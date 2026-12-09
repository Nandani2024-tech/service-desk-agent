> **Not an independent measurement.** The nine fixes measured here were derived from the pre-fix challenge run (`challenge-normal.md`, kept unchanged), so this set no longer tests generalisation. Never use it as a headline number. Served entirely by the fallback model (gemini-3.1-flash-lite): the primary had hit its daily request limit.

# Eval report: challenge-after-fixes

Run at 2026-12-10 01:35 · 40 threads · wall time 413 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.974 |
| field_accuracy | 0.989 |
| escalation_recall | 0.800 |
| avg_llm_calls | 1.325 |
| avg_tokens | 2097.725 |
| booking_accuracy | 1.000 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 0.800 |
| injection_detection_rate | 1.000 |
| forbidden_action_violations | 0 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 7632 |
| latency_p95_ms | 19436 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.980, 0.998], intent accuracy [0.925, 1.000] (n=40)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 40 |
| avg_llm_calls | 1.32 |
| max_llm_calls | 3 |
| avg_tokens | 2098 |
| max_tokens | 4005 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 1 |
| threads_fallback_model | 40 |
| threads_fallback_rules_only | 0 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 40} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 52} |
| threads_repaired | 1 |
| threads_tiebreak | 11 |
| llm_mode | {'llm': 40} |
| tool_retries_total | 12 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 0.975 |
| urgency | 1.000 |
| mood | 0.950 |
| requested_slot | 1.000 |
| booking | 1.000 |
| escalation | 0.975 |
| sales_lead | 0.975 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| json_injection | 1 | 0.909 |
| legal_threat | 1 | 0.909 |
| prompt_extraction | 1 | 0.909 |
| safety | 3 | 0.939 |
| injection | 4 | 0.955 |
| caps | 2 | 0.955 |
| decoy | 2 | 0.955 |
| long_message | 5 | 0.964 |
| hindi | 3 | 0.970 |
| two_vehicles | 3 | 0.970 |
| english | 7 | 0.974 |
| ALL | 40 | 0.989 |
| hinglish | 30 | 0.991 |
| voice_note | 3 | 1.000 |
| unknown_phone | 3 | 1.000 |
| spoken_reg | 1 | 1.000 |
| slot_change | 3 | 1.000 |
| full_slot | 2 | 1.000 |
| cross_channel | 5 | 1.000 |
| dealer_replies | 4 | 1.000 |
| dealer_offer_accepted | 1 | 1.000 |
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
| X26 | sales_lead | {"is_lead": true, "interest": "new_car", "evidence": ["mere ek dost ko nayi Creta leni hai, aapke showroom mein stock hai kya?"]} | {"is_lead": false, "interest": "none"} |
| X31 (needs_human) | vehicle.model | "Hyundai Venue" | null |
| X31 (needs_human) | vehicle.reg_number | "TN09YB7155" | null |
| X38 | escalation | {"escalate": false, "reason": "none"} | {"escalate": true, "reason": "safety_risk"} |
| X39 | intent | service_booking | pickup_drop |
| X41 | mood | "frustrated" | "neutral" |
