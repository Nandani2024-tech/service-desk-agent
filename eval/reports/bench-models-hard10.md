# Model bench: bench-models-hard10

Run at 2026-12-09 17:05 · dev threads D014 D022 D029 D033 D038 D044 D048 D051 D052 D057 · single-model chain, real calls, no cache, default tool failures

| model | intent acc | field acc | avg calls | avg tokens | max tokens | LLM failed | needs_human |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 0.80 | 0.973 | 1.40 | 1951 | 2413 | 0 | 0 |
| gemma-4-31b-it | 0.90 | 0.991 | 1.80 | 868 | 2042 | 5 | 0 |

| model | thread | field acc | missed fields | calls | tokens | mode | seconds |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | D014 | 1.00 | - | 1 | 1744 | llm | 6.0 |
| gemini-3.5-flash-lite | D022 | 0.91 | issue_category | 2 | 2413 | llm | 11.2 |
| gemini-3.5-flash-lite | D029 | 1.00 | - | 2 | 2154 | llm | 7.9 |
| gemini-3.5-flash-lite | D033 | 1.00 | - | 2 | 2339 | llm | 4.4 |
| gemini-3.5-flash-lite | D038 | 1.00 | - | 1 | 1529 | llm | 5.0 |
| gemini-3.5-flash-lite | D044 | 1.00 | - | 1 | 1574 | llm | 6.5 |
| gemini-3.5-flash-lite | D048 | 0.91 | requested_slot | 1 | 1686 | llm | 5.7 |
| gemini-3.5-flash-lite | D051 | 1.00 | - | 1 | 1651 | llm | 5.0 |
| gemini-3.5-flash-lite | D052 | 1.00 | - | 1 | 2041 | llm | 9.2 |
| gemini-3.5-flash-lite | D057 | 0.91 | issue_category | 2 | 2375 | llm | 8.6 |
| gemma-4-31b-it | D014 | 1.00 | - | 2 | 0 | llm_failed | 74.4 |
| gemma-4-31b-it | D022 | 0.91 | issue_category | 2 | 1681 | llm | 72.8 |
| gemma-4-31b-it | D029 | 1.00 | - | 2 | 0 | llm_failed | 71.2 |
| gemma-4-31b-it | D033 | 1.00 | - | 2 | 0 | llm_failed | 19.6 |
| gemma-4-31b-it | D038 | 1.00 | - | 2 | 0 | llm_failed | 49.8 |
| gemma-4-31b-it | D044 | 1.00 | - | 1 | 1583 | llm | 29.5 |
| gemma-4-31b-it | D048 | 1.00 | - | 1 | 1740 | llm | 44.1 |
| gemma-4-31b-it | D051 | 1.00 | - | 2 | 0 | llm_failed | 62.0 |
| gemma-4-31b-it | D052 | 1.00 | - | 2 | 2042 | llm | 70.8 |
| gemma-4-31b-it | D057 | 1.00 | - | 2 | 1633 | llm | 38.2 |
