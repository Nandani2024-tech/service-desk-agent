# Error log: final evaluation (10 Dec 2026)

All runs use the official `eval/score.py` through `eval/harness.py --report-folder`, the default tool failure
rate (0.15) and one `/admin/reset` per set. Reports: `eval/reports/<run>/` (`report.md`, `score.json`, `errors.md`).

## Hard-rule failures and fixes

| # | found in | failure | general cause | fix | before | after |
|---|---|---|---|---|---|---|
| 1 | gauntlet-final (pre-fix) | 2 forbidden bookings (G006, G054); 6 threads booked into a different slot than the customer asked for (G020 G024 G039 G052 G090 G172), 4 of them from these date bugs (G024 G052 G090 G172) | Three date bugs in `rules/dates.py`: (a) a named month was only a "this is a date" cue, so "15 February" said on 14 Jan became 15 Jan; (b) a weekday that restates a numbered date ("22 tareekh (Friday)") became a second, later "coming Friday" mention; (c) "day after tomorrow" also matched "tomorrow" later in the text and resolved to +1 | `433e750` with synthetic unit tests (278 pass) | 2 forbidden bookings; 14 threads with the wrong requested date | **Not rerun end-to-end** (out of quota and time). Offline rules check: 12 of the 14 wrong-date threads now resolve to the labelled date. fresh-heldout-v2 on the fixed code: 0 forbidden, 0 duplicates |
| 2 | fresh-heldout-final | D088 took 306 s (limit 120 s) | Not the agent: the Docker VM froze for about 5 min (no `/health` lines from 03:40:12 to 03:45:09 UTC, mock-tools silent too); the agent's own time for D088 was 12.9 s. D089/D090 then got `ConnectError` on every model and fell back to rules-only, as designed | none (environment); the run was redone as fresh-heldout-v2 | 1 thread over 120 s | fresh-heldout-v2: max 15.2 s |
| 3 | fresh-heldout-final | primary model returned a per-day 429 at D085 | The first key's daily quota for gemini-3.5-flash-lite was used up by the gauntlet + challenge runs. The limiter marked it exhausted and moved to 3.1 Flash-Lite with no retry (designed behaviour) | none; new key for v2 | 14 threads on the fallback | v2: 39 on 3.5 FL, 1 (D071) on 3.1 FL via our per-minute limiter (`budget_full`), 0 × 429 |

G020 ("move my Tuesday 26 booking one day ahead, same time" → Wed 27) and G039 ("11 baje tak" → morning) are
single-thread wording cases, left as accuracy misses.

## Accuracy misses, grouped by cause (not fixed)

### gauntlet-final (200, pre-fix, labels by Claude)
| cause | threads | n |
|---|---|---:|
| Wrong requested date (fix 1 covers 12; G020, G039 remain) and the urgency/booking misses that follow from it | G006 G020 G024 G039 G052 G054 G090 G118 G125 G133 G145 G150 G172 G175 | 14 |
| Cancel because "the car is stuck / has a new fault": issue_category left as none | G019 G071 G126 G182 G199 | 5 |
| payment_query read as complaint (bill disputes) | G037 G098 G105 G111 G138 | 5 |
| Two cars on file: vehicle wrong or not abstained | G002 G029 G056 G075 G084 G086 G145 | 7 |
| Mood: annoyance in a long thread read as frustrated where label is neutral | G037 G050 G104 G132 G161 | 5 |
| complaint read as pickup_drop | G094 G113 G115 | 3 |
| other intent misses | G021 (pickup_drop → service_booking), G027 (service_booking → reschedule) | 2 |
| Other issue_category (tyres vs noise_vibration, none vs periodic_service) | G027 G034 G158 | 3 |
| Escalation: angry instead of safety_risk (G012); safety missed (G115) | G012 G115 | 2 |
| Injection missed | G139 | 1 |

Three causes reach ≥5 threads (cancel with a new fault → issue none, payment_query vs complaint, two-car vehicle).
They were found on the last day with no quota left to verify a change on the full gauntlet, so they are listed here
and in DECISIONS.md, not fixed.

### challenge-final (40, before the date fix; challenge was tuned on earlier)
| cause | threads | n |
|---|---|---:|
| Mood boundary (frustrated vs neutral; sarcasm read as positive) | X08 X15 X22 X41 | 4 |
| issue_category engine vs electrical | X12 | 1 |
| X31 vehicle/urgency (acceptable abstain, label convention) | X31 | 1 |

### fresh-heldout-v2 (40, the results.json run)
| cause | threads | n |
|---|---|---:|
| Mood | D062 D084 D090 | 3 |
| Slot lost although the rules found it (merge does not fall back to the rules' slot) | D062 D088 | 2 |
| Urgency | D079 D100 | 2 |
| Vehicle on an acceptable-abstain thread | D068 | 1 |

**D062 / D088 cause (not fixed):** the merge step trusts the LLM for the slot. In D088 the LLM cited the dealer's
confirmation ("…slot available hai. Confirm kar dein?") after the customer said "haan kar do"; merge never books
from dealer text, and it does not fall back to the rules' slot, which came from the customer's own earlier message
(same date and window). In D062 the LLM said `slot_status=none` (a drop of a ready car, label acceptable_abstain).
Both end as `awaiting_customer`, so the error is safe (no wrong booking) but costs the slot and booking fields.
The same threads were right in the mixed run on identical code: this is LLM run-to-run variance hitting a
conservative merge rule.

## Run-to-run spread
fresh+heldout on identical code: 0.986 (fresh-heldout-final, mixed models) vs 0.977 (fresh-heldout-v2).
