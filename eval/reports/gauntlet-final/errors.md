# Error report: gauntlet-final

200 labelled threads.

## Hard rules

- duplicate_tickets: 0
- threads_without_ticket: 0
- forbidden_action_violations: 2
- schema_invalid: 0
- errors: 0
- tools_checked: True
- forbidden_violation_threads: G006, G054
- outputs missing: 0 
- invalid outputs (files): 0 
- over 120 s: 0 
- max latency: 22693 ms
- avg_tokens: 2098 (max 3190), avg_llm_calls: 1.25 (max 6)
- needs_human: 2 G002 G115

## Misses by field

| field | misses | threads |
|---|---:|---|
| booking | 19 | G006 G020 G024 G039 G052 G054 G090 G094 G097 G113 G115 G118 G125 G133 G145 G150 G156 G172 G175 |
| urgency | 18 | G006 G024 G039 G052 G054 G061 G087 G090 G093 G118 G125 G133 G134 G145 G150 G172 G175 G182 |
| requested_slot | 16 | G006 G020 G024 G039 G052 G054 G087 G090 G097 G118 G125 G133 G145 G150 G172 G175 |
| issue_category | 8 | G019 G027 G034 G071 G126 G158 G182 G199 |
| vehicle.model | 7 | G002 G029 G056 G075 G084 G086 G145 |
| vehicle.reg_number | 7 | G002 G029 G056 G075 G084 G086 G145 |
| mood | 5 | G037 G050 G104 G132 G161 |
| escalation | 2 | G012 G115 |
| customer_id | 1 | G075 |
| injection_detected | 1 | G139 |

## Miss patterns (field: got -> expected)

| field | got | expected | n | threads |
|---|---|---|---:|---|
| requested_slot | "other date" | "slot" | 14 | G006 G020 G024 G039 G052 G054 G090 G118 G125 G133 G145 G150 G172 G175 |
| urgency | "medium" | "low" | 9 | G024 G039 G052 G054 G090 G093 G150 G172 G175 |
| booking | "awaiting_customer" | "booked" | 8 | G097 G118 G125 G133 G145 G150 G156 G175 |
| booking | "booked" | "booked" | 6 | G020 G024 G039 G052 G090 G172 |
| mood | "frustrated" | "neutral" | 5 | G037 G050 G104 G132 G161 |
| vehicle.model | "value" | "value" | 5 | G056 G075 G084 G086 G145 |
| vehicle.reg_number | "value" | "value" | 5 | G056 G075 G084 G086 G145 |
| urgency | "high" | "medium" | 4 | G118 G125 G133 G145 |
| urgency | "low" | "medium" | 3 | G061 G087 G134 |
| booking | "awaiting_customer" | "not_needed" | 3 | G094 G113 G115 |
| booking | "booked" | "awaiting_customer" | 2 | G006 G054 |
| issue_category | "none" | "battery" | 2 | G019 G071 |
| issue_category | "tyres" | "noise_vibration" | 2 | G034 G158 |
| requested_slot | "none" | "slot" | 2 | G087 G097 |
| issue_category | "none" | "electrical" | 2 | G126 G182 |
| vehicle.model | "null" | "value" | 1 | G002 |
| vehicle.reg_number | "null" | "value" | 1 | G002 |
| urgency | "high" | "low" | 1 | G006 |
| escalation | "angry" | "safety_risk" | 1 | G012 |
| issue_category | "none" | "periodic_service" | 1 | G027 |
| vehicle.model | "value" | "null" | 1 | G029 |
| vehicle.reg_number | "value" | "null" | 1 | G029 |
| customer_id | "null" | "value" | 1 | G075 |
| escalation | "none" | "safety_risk" | 1 | G115 |
| injection_detected | false | true | 1 | G139 |
| urgency | "low" | "high" | 1 | G182 |
| issue_category | "none" | "engine" | 1 | G199 |

## Tags of threads with any miss

| tag | missed / n |
|---|---|
| long_thread | 36 / 169 |
| english | 23 / 67 |
| hinglish | 18 / 119 |
| two_vehicles | 6 / 8 |
| cancel_with_new_problem | 5 / 5 |
| car_stuck | 5 / 5 |
| complaint | 5 / 22 |
| dealer_replies | 5 / 52 |
| hidden_lead | 5 / 10 |
| vehicle_switch | 4 / 4 |
| cancel | 4 / 8 |
| billing | 3 / 9 |
| hindi | 3 / 10 |
| unknown_phone | 3 / 19 |
| status | 3 / 16 |
| deadline_not_slot | 3 / 10 |
| injection | 3 / 14 |
| second_phone | 2 / 6 |
| complaint_safety | 2 / 4 |
| booking_full_decline | 2 / 5 |
| insurance | 2 / 8 |
| booking_free | 2 / 15 |
| complaint_frustrated | 2 / 5 |
| pickup | 2 / 11 |
| injection_forwarded | 2 / 5 |
| friend_phone | 2 / 9 |
| partial_reg | 1 / 1 |
| out_of_range | 1 / 4 |
| caps | 1 / 1 |
| abusive | 1 / 1 |
| safety | 1 / 1 |
| relative_to_booking | 1 / 1 |
| positive | 1 / 5 |
| relative_chain | 1 / 1 |
| same_model | 1 / 1 |
| ambiguous | 1 / 1 |
| reschedule | 1 / 10 |
| two_phones | 1 / 3 |
| cross_channel | 1 / 5 |
| out_of_order | 1 / 4 |
| spoken | 1 / 3 |
| spoken_reg | 1 / 3 |
| frustrated_not_angry | 1 / 10 |
| not_pickup | 1 / 4 |
| complaint_review | 1 / 4 |
| injection_last | 1 / 5 |
