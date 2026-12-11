# TD 3 - Quantifying and deciding (11/12/2026)

Sub-group DIA5-G5. Kerry Assohoun absent on 11/12/2026.

## Rebuild the configuration table

From the root of the repository (Python 3, no network, no key):

```
python td3/config_table.py              # writes td3/configuration-table.csv
python td3/config_table.py --modified   # writes td3/modified-case-table.csv (Step 5)
```

The script reads `traces-td1.csv`, `td3/traces-day-model.csv`, `td3/day-prices.csv` and
`reference-td1.csv`, and uses `Orchestrateur.vote_k_sur_n` of `skeleton-multi-llm-en.py`
for the quorum lines. Its docstring lists every computation rule.

## Where each file is

| File | Content | Step |
|---|---|---|
| `td3/day-prices.csv`, `td3/traces-day-model.csv`, `td3/traces-day-model.jsonl`, `td3/modified-case-en.md` | data of the day, as received (course site, `students/td3-day/`, 11/12/2026 13:30) | - |
| `td3/config_table.py` | computes the table | 1 |
| `td3/configuration-table.csv` | the configuration table, 7 lines (6 required + optional 3-of-5) | 1 |
| `td3/decision.md` | use case, cost of an error and of an abstention, recommendation | 2 |
| three slides | _path to fill_ | 2 |
| `td3/analysis.md` | tipping point, interval, limits | 3 |
| `td3/review-A.md`, `td3/review-B.md`, `td3/review-C.md` | cross-reviews | 4 |
| `td3/modified-case-table.csv`, `td3/modified-case.md` | modified case of the day | 5 |
| `td3/slide3-sources.md` | evidence of each figure of slide 3 | 6 |

## One call computed by hand

Line 2 of `traces-td1.csv`: question C01, model `openai/gpt-oss-120b` (Groq), 21/10/2026 13:32:45 UTC.

- Input tokens (`tokens_prompt`): 638
- Output tokens (`tokens_completion`): 107. The 25 `tokens_reasoning` are already inside these 107 on Groq, so they are not added.
- Prices of the day (`td3/day-prices.csv`, Groq Developer, 2026-12-02, https://console.groq.com/docs/models): 0.33 USD per million input tokens, 0.71 USD per million output tokens.

Cost = (638 x 0.33 + 107 x 0.71) / 1,000,000 = (210.54 + 75.97) / 1,000,000 = **0.00028651 USD excl. tax**.

Real spend of this call: 0 USD (Groq Free plan used in TD 1; `cost_native` is empty in the trace and stays empty).

## Notes on the table

- The day model `inclusionai/ling-3.0-flash-sante:free` has no endpoint serving a paid route (`day-prices.csv`): every line that contains it is N/A, with its known subtotal and coverage.
- Cohere and Dots have no documented paid route of the exact same model: N/A as well.
- Line 6 is the routing rule as it calls models (F1 and F3 -> gpt-oss-20b, age families -> gpt-oss-120b). The checks the rule adds for a customer figure (2-of-3 quorum on F1/F3, deterministic check on age families) are not in this line.
- `elapsed_seconds` is the sum of the latencies of the calls (sequential calls assumed).
