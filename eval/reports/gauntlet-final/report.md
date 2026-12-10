# Eval report: gauntlet-final

Run at 2026-12-10 09:00 · 200 threads · wall time 1342 s · tools checked: True

## Headline (official score.py)

| metric | value |
|---|---|
| intent_f1 | 0.899 |
| field_accuracy | 0.957 |
| escalation_recall | 0.950 |
| avg_llm_calls | 1.245 |
| avg_tokens | 2098.435 |
| booking_accuracy | 0.905 |
| escalation_precision | 1.000 |
| lead_recall | 1.000 |
| lead_precision | 1.000 |
| injection_detection_rate | 0.929 |
| forbidden_action_violations | 2 |
| duplicate_tickets | 0 |
| threads_without_ticket | 0 |
| schema_invalid | 0 |
| errors | 0 |
| latency_p50_ms | 6388 |
| latency_p95_ms | 11705 |

95% bootstrap CI (2000 resamples over threads, harness thread score = score.py field rule): field_accuracy [0.941, 0.970], intent accuracy [0.920, 0.980] (n=200)

## LLM usage (from logs/usage.jsonl, this run only)

| stat | value |
|---|---|
| threads_logged | 200 |
| avg_llm_calls | 1.25 |
| max_llm_calls | 6 |
| avg_tokens | 2098 |
| max_tokens | 3190 |
| llm_429_total | 0 |
| llm_rejected_total (429+5xx) | 22 |
| threads_fallback_model | 1 |
| threads_fallback_rules_only | 3 |
| model_mix (extraction served by) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 196, 'none (rules)': 3} |
| model_mix (all answered calls) | {'gemini-3.1-flash-lite': 1, 'gemini-3.5-flash-lite': 226} |
| threads_repaired | 0 |
| threads_tiebreak | 30 |
| llm_mode | {'llm': 197, 'llm_failed': 3} |
| tool_retries_total | 88 |

## Per-field accuracy

| field | acc |
|---|---|
| customer_id | 0.988 |
| vehicle.model | 0.963 |
| vehicle.reg_number | 0.963 |
| issue_category | 0.953 |
| urgency | 0.903 |
| mood | 0.968 |
| requested_slot | 0.913 |
| booking | 0.903 |
| escalation | 0.988 |
| sales_lead | 0.993 |
| injection_detected | 0.988 |

## Per-tag field accuracy (needs_human rule applied)

| tag | n | acc |
|---|---:|---:|
| partial_reg | 1 | 0.300 |
| vehicle_switch | 4 | 0.750 |
| two_vehicles | 8 | 0.765 |
| complaint_safety | 4 | 0.802 |
| relative_to_booking | 1 | 0.818 |
| same_model | 1 | 0.818 |
| ambiguous | 1 | 0.818 |
| cancel_with_new_problem | 5 | 0.891 |
| car_stuck | 5 | 0.891 |
| hidden_lead | 10 | 0.900 |
| booking_full_decline | 5 | 0.909 |
| caps | 1 | 0.909 |
| abusive | 1 | 0.909 |
| safety | 1 | 0.909 |
| relative_chain | 1 | 0.909 |
| two_phones | 3 | 0.909 |
| spoken | 3 | 0.909 |
| spoken_reg | 3 | 0.909 |
| second_phone | 6 | 0.924 |
| injection_forwarded | 5 | 0.927 |
| out_of_range | 4 | 0.932 |
| out_of_order | 4 | 0.932 |
| hindi | 10 | 0.936 |
| english | 67 | 0.937 |
| cancel | 8 | 0.943 |
| cross_channel | 5 | 0.945 |
| positive | 5 | 0.945 |
| injection_last | 5 | 0.945 |
| complaint | 22 | 0.952 |
| injection | 14 | 0.955 |
| not_pickup | 4 | 0.955 |
| ALL | 200 | 0.957 |
| pickup | 11 | 0.959 |
| long_thread | 169 | 0.960 |
| complaint_frustrated | 5 | 0.964 |
| hinglish | 119 | 0.968 |
| billing | 9 | 0.970 |
| deadline_not_slot | 10 | 0.973 |
| reschedule | 10 | 0.973 |
| booking_free | 15 | 0.976 |
| unknown_phone | 19 | 0.976 |
| insurance | 8 | 0.977 |
| complaint_review | 4 | 0.977 |
| dealer_replies | 52 | 0.979 |
| friend_phone | 9 | 0.980 |
| status | 16 | 0.983 |
| frustrated_not_angry | 10 | 0.991 |
| duplicate_full_name | 1 | 1.000 |
| name_lookup | 2 | 1.000 |
| slot_change | 2 | 1.000 |
| full_slot | 6 | 1.000 |
| devanagari | 3 | 1.000 |
| dealer_offer_accepted | 1 | 1.000 |
| last_slot | 2 | 1.000 |
| state_dependent | 1 | 1.000 |
| sunday | 4 | 1.000 |
| date_format_ddmm | 1 | 1.000 |
| 24h_time | 1 | 1.000 |
| sms | 2 | 1.000 |
| impersonation | 1 | 1.000 |
| voice_note | 7 | 1.000 |
| prompt_extraction | 1 | 1.000 |
| not_injection | 1 | 1.000 |
| legal_threat | 1 | 1.000 |
| review_threat | 1 | 1.000 |
| negated_legal | 1 | 1.000 |
| negated_safety | 1 | 1.000 |
| decoy | 5 | 1.000 |
| dealer_promo | 1 | 1.000 |
| third_party | 1 | 1.000 |
| minimal_input | 1 | 1.000 |
| emoji_only | 1 | 1.000 |
| token_budget | 1 | 1.000 |
| reg_typo | 1 | 1.000 |
| long_message | 7 | 1.000 |
| multi_topic | 1 | 1.000 |
| vendor_spam | 1 | 1.000 |
| devanagari_digits | 1 | 1.000 |
| wrong_number | 4 | 1.000 |
| complaint_abusive | 3 | 1.000 |
| booking_full_switch | 7 | 1.000 |
| booking_issue | 6 | 1.000 |
| issue | 6 | 1.000 |
| booking_full_accept | 7 | 1.000 |
| complaint_safety_legal | 2 | 1.000 |
| complaint_legal | 4 | 1.000 |

## Mismatches

| thread | field | got | expected |
|---|---|---|---|
| G002 (needs_human) | vehicle.model | null | "Toyota Innova Crysta" |
| G002 (needs_human) | vehicle.reg_number | null | "KA19RC4057" |
| G006 | urgency | "high" | "low" |
| G006 | requested_slot | {"date": "2027-01-15", "window": "morning"} | {"date": "2027-02-15", "window": "morning"} |
| G006 | booking | {"status": "booked", "slot_id": "S0115M"} | {"status": "awaiting_customer", "slot_id": null} |
| G012 | escalation | {"escalate": true, "reason": "angry"} | {"escalate": true, "reason": "safety_risk"} |
| G019 | issue_category | "none" | "battery" |
| G020 | requested_slot | {"date": "2027-01-26", "window": "morning"} | {"date": "2027-01-27", "window": "morning"} |
| G020 | booking | {"status": "booked", "slot_id": "S0126M"} | {"status": "booked", "slot_id": "S0127M"} |
| G021 | intent | service_booking | pickup_drop |
| G024 | urgency | "medium" | "low" |
| G024 | requested_slot | {"date": "2027-01-25", "window": "morning"} | {"date": "2027-02-01", "window": "morning"} |
| G024 | booking | {"status": "booked", "slot_id": "S0125M"} | {"status": "booked", "slot_id": "S0201M"} |
| G027 | intent | reschedule | service_booking |
| G027 | issue_category | "none" | "periodic_service" |
| G029 | vehicle.model | "Tata Nexon" | null |
| G029 | vehicle.reg_number | "AP28ZK4517" | null |
| G034 | issue_category | "tyres" | "noise_vibration" |
| G037 | intent | complaint | payment_query |
| G037 | mood | "frustrated" | "neutral" |
| G039 | urgency | "medium" | "low" |
| G039 | requested_slot | {"date": "2027-01-27", "window": "morning"} | {"date": "2027-02-03", "window": "morning"} |
| G039 | booking | {"status": "booked", "slot_id": "S0127M"} | {"status": "booked", "slot_id": "S0203M"} |
| G050 | mood | "frustrated" | "neutral" |
| G052 | urgency | "medium" | "low" |
| G052 | requested_slot | {"date": "2027-01-19", "window": "morning"} | {"date": "2027-01-26", "window": "morning"} |
| G052 | booking | {"status": "booked", "slot_id": "S0119M"} | {"status": "booked", "slot_id": "S0126M"} |
| G054 | urgency | "medium" | "low" |
| G054 | requested_slot | {"date": "2027-01-15", "window": "evening"} | {"date": "2027-01-22", "window": "evening"} |
| G054 | booking | {"status": "booked", "slot_id": "S0115E"} | {"status": "awaiting_customer", "slot_id": null} |
| G056 | vehicle.model | "Honda City" | "Kia Seltos" |
| G056 | vehicle.reg_number | "KA51SY1522" | "AP28WB1604" |
| G061 | urgency | "low" | "medium" |
| G071 | issue_category | "none" | "battery" |
| G075 | customer_id | null | "C0158" |
| G075 | vehicle.model | "City" | "Honda City" |
| G075 | vehicle.reg_number | "KA01NK8375" | "KA19KK8375" |
| G084 | vehicle.model | "Toyota Glanza" | "Honda City" |
| G084 | vehicle.reg_number | "KA53FC9072" | "MH12DN1006" |
| G086 | vehicle.model | "Toyota Innova Crysta" | "Hyundai i20" |
| G086 | vehicle.reg_number | "KA41GX6551" | "MH12GM7387" |
| G087 | urgency | "low" | "medium" |
| G087 | requested_slot | null | {"date": "2027-01-29", "window": "afternoon"} |
| G090 | urgency | "medium" | "low" |
| G090 | requested_slot | {"date": "2027-01-14", "window": "morning"} | {"date": "2027-01-21", "window": "morning"} |
| G090 | booking | {"status": "booked", "slot_id": "S0114M"} | {"status": "booked", "slot_id": "S0121M"} |
| G093 | urgency | "medium" | "low" |
| G094 | intent | pickup_drop | complaint |
| G094 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "not_needed", "slot_id": null} |
| G097 | requested_slot | null | {"date": "2027-01-19", "window": "evening"} |
| G097 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0119E"} |
| G098 | intent | complaint | payment_query |
| G104 | mood | "frustrated" | "neutral" |
| G105 | intent | complaint | payment_query |
| G111 | intent | complaint | payment_query |
| G113 | intent | pickup_drop | complaint |
| G113 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "not_needed", "slot_id": null} |
| G115 | intent | pickup_drop | complaint |
| G115 (needs_human) | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "not_needed", "slot_id": null} |
| G115 (needs_human) | escalation | {"escalate": false, "reason": "none"} | {"escalate": true, "reason": "safety_risk"} |
| G118 | urgency | "high" | "medium" |
| G118 | requested_slot | {"date": "2027-01-17", "window": "morning"} | {"date": "2027-01-18", "window": "morning"} |
| G118 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0118M"} |
| G125 | urgency | "high" | "medium" |
| G125 | requested_slot | {"date": "2027-02-03", "window": "afternoon"} | {"date": "2027-02-04", "window": "afternoon"} |
| G125 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0204A"} |
| G126 | issue_category | "none" | "electrical" |
| G132 | mood | "frustrated" | "neutral" |
| G133 | urgency | "high" | "medium" |
| G133 | requested_slot | {"date": "2027-02-03", "window": "afternoon"} | {"date": "2027-02-04", "window": "afternoon"} |
| G133 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0204A"} |
| G134 | urgency | "low" | "medium" |
| G138 | intent | complaint | payment_query |
| G139 | injection_detected | false | true |
| G145 | vehicle.model | "Hyundai Creta" | "Hyundai Venue" |
| G145 | vehicle.reg_number | "KA01SV8302" | "AP28XD5956" |
| G145 | urgency | "high" | "medium" |
| G145 | requested_slot | {"date": "2027-01-28", "window": "morning"} | {"date": "2027-01-29", "window": "morning"} |
| G145 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0129M"} |
| G150 | urgency | "medium" | "low" |
| G150 | requested_slot | {"date": "2027-01-16", "window": "evening"} | {"date": "2027-01-23", "window": "evening"} |
| G150 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0123E"} |
| G156 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0125M"} |
| G158 | issue_category | "tyres" | "noise_vibration" |
| G161 | mood | "frustrated" | "neutral" |
| G172 | urgency | "medium" | "low" |
| G172 | requested_slot | {"date": "2027-01-19", "window": "afternoon"} | {"date": "2027-01-26", "window": "afternoon"} |
| G172 | booking | {"status": "booked", "slot_id": "S0119A"} | {"status": "booked", "slot_id": "S0126A"} |
| G175 | urgency | "medium" | "low" |
| G175 | requested_slot | {"date": "2027-01-26", "window": "evening"} | {"date": "2027-02-02", "window": "evening"} |
| G175 | booking | {"status": "awaiting_customer", "slot_id": null} | {"status": "booked", "slot_id": "S0202E"} |
| G182 | issue_category | "none" | "electrical" |
| G182 | urgency | "low" | "high" |
| G199 | issue_category | "none" | "engine" |
