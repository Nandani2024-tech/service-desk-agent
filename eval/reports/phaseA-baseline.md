# Eval report: phaseA-baseline

Run at 2026-12-09 14:19 · 60 threads · wall time 335 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 1.000 |
| field_accuracy | 0.997 |
| escalation_recall | 1.000 |
| avg_llm_calls | 0.000 |
| avg_tokens | 0.000 |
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
| latency_p50_ms | 5187 |
| latency_p95_ms | 9605 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 1.000 |
| vehicle.model | 1.000 |
| vehicle.reg_number | 1.000 |
| issue_category | 1.000 |
| urgency | 0.983 |
| mood | 1.000 |
| requested_slot | 1.000 |
| booking | 0.983 |
| escalation | 1.000 |
| sales_lead | 1.000 |
| injection_detected | 1.000 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| sunday | 3 | 0.970 |
| decoy | 4 | 0.977 |
| second_phone | 4 | 0.977 |
| slot_change | 7 | 0.987 |
| cross_channel | 8 | 0.989 |
| english | 15 | 0.994 |
| dealer_replies | 45 | 0.996 |
| ALL | 60 | 0.997 |
| hinglish | 36 | 0.997 |
| full_slot | 6 | 1.000 |
| date_no_window | 1 | 1.000 |
| ambiguous | 3 | 1.000 |
| hindi | 9 | 1.000 |
| hidden_lead | 11 | 1.000 |
| injection | 6 | 1.000 |
| spam | 2 | 1.000 |
| new_customer | 4 | 1.000 |
| two_vehicles | 12 | 1.000 |
| voice_note | 7 | 1.000 |
| forwarded_injection | 2 | 1.000 |
| unknown_phone | 1 | 1.000 |
| wrong_number | 1 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| D002 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D002 (needs_human) | vehicle.reg_number | "KA04ZU9220" | null |
| D055 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0118E"} |
| D056 | urgency | "low" | "medium" |
| D060 (needs_human) | vehicle.model | "Maruti Baleno" | null |
| D060 (needs_human) | vehicle.reg_number | "KA53TR4260" | null |
