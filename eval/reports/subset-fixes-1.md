# Model bench: subset-fixes-1

Run at 2026-12-09 17:16 · dev threads D017 D022 D023 D027 D029 D033 D048 D051 D057 D058 · single-model chain, real calls, no cache, default tool failures

| model | intent acc | field acc | avg calls | avg tokens | max tokens | LLM failed | needs_human |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | 0.80 | 0.964 | 1.40 | 2155 | 2647 | 0 | 0 |

| model | thread | field acc | missed fields | calls | tokens | mode | seconds |
|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite | D017 | 1.00 | - | 1 | 1906 | llm | 6.9 |
| gemini-3.5-flash-lite | D022 | 0.91 | issue_category | 2 | 2615 | llm | 12.8 |
| gemini-3.5-flash-lite | D023 | 1.00 | - | 1 | 1935 | llm | 12.5 |
| gemini-3.5-flash-lite | D027 | 0.91 | urgency | 1 | 1868 | llm | 3.2 |
| gemini-3.5-flash-lite | D029 | 0.91 | mood | 1 | 1752 | llm | 4.2 |
| gemini-3.5-flash-lite | D033 | 1.00 | - | 2 | 2607 | llm | 5.4 |
| gemini-3.5-flash-lite | D048 | 1.00 | - | 1 | 1948 | llm | 3.0 |
| gemini-3.5-flash-lite | D051 | 1.00 | - | 1 | 1855 | llm | 5.2 |
| gemini-3.5-flash-lite | D057 | 0.91 | issue_category | 2 | 2647 | llm | 9.9 |
| gemini-3.5-flash-lite | D058 | 1.00 | - | 2 | 2413 | llm | 4.2 |
