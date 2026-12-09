# Model bench: subset-fixes-2

Run at 2026-12-09 17:17 · dev threads D022 D057 D044 D053 D059 D010 D018 D001 D052 D003 · single-model chain, real calls, no cache, default tool failures

| model | intent acc | field acc | avg calls | avg tokens | max tokens | LLM failed | needs_human |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 0.90 | 0.973 | 1.10 | 2002 | 2677 | 0 | 0 |

| model | thread | field acc | missed fields | calls | tokens | mode | seconds |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | D022 | 0.91 | issue_category | 2 | 2677 | llm | 8.0 |
| gemini-3.5-flash-lite | D057 | 1.00 | - | 1 | 1937 | llm | 9.7 |
| gemini-3.5-flash-lite | D044 | 1.00 | - | 1 | 1882 | llm | 7.6 |
| gemini-3.5-flash-lite | D053 | 1.00 | - | 1 | 1917 | llm | 13.6 |
| gemini-3.5-flash-lite | D059 | 1.00 | - | 1 | 1923 | llm | 17.4 |
| gemini-3.5-flash-lite | D010 | 1.00 | - | 1 | 1832 | llm | 4.7 |
| gemini-3.5-flash-lite | D018 | 0.82 | urgency, requested_slot | 1 | 1754 | llm | 8.3 |
| gemini-3.5-flash-lite | D001 | 1.00 | - | 1 | 1922 | llm | 6.6 |
| gemini-3.5-flash-lite | D052 | 1.00 | - | 1 | 2270 | llm | 7.7 |
| gemini-3.5-flash-lite | D003 | 1.00 | - | 1 | 1910 | llm | 9.8 |
