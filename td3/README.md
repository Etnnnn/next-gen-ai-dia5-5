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
| three slides | `td3/slides.html` (Sam Olivares): slides 1, 2 and 3, the deck presented at the oral. Earlier draft of slides 1 and 2, not presented: `td3/slides/slides-1-2.pptx` (Shayan Karimi; built by `td3/slides/slides_data.py` then `td3/slides/build_slides_1_2.js`; sources of each figure in the speaker notes) | 2 |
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

## Checks of the table (pair A, Shayan Karimi, 11/12/2026)

Recomputed from the raw traces with a separate script, not with `config_table.py`:

1. **The hand calculation lands on its line.** The C01 call above (0.00028651 USD) is one of the 20 calls summed in line 2 (`gpt-oss-120b alone`, 0.007544 USD).
2. **Two lines drawn at random** (fixed seed 20261211, lines 4 and 6):

| Line | Value | Recomputed from `traces-td1.csv` | In `configuration-table.csv` | Result |
|---|---|---|---|---|
| 4. 2-of-3 quorum of TD 2 | attempts / access failures | 63 / 4 | 63 / 4 | same |
| 4. 2-of-3 quorum of TD 2 | known usage / costed attempts | 59 / 39 | 59 / 39 | same |
| 4. 2-of-3 quorum of TD 2 | input / output tokens | 35,960 / 9,678 | 35,960 / 9,678 | same |
| 4. 2-of-3 quorum of TD 2 | API equivalent | known subtotal 0.027306 USD, total N/A (cohere) | 0.027306 (coverage 39/59), N/A | same |
| 4. 2-of-3 quorum of TD 2 | `cost_native` | empty on Groq, 0 on OpenRouter | real spend 0, with this evidence | same |
| 6. routing rule of TD 2 | input / output tokens | 12,814 / 4,712 | 12,814 / 4,712 | same |
| 6. routing rule of TD 2 | API equivalent | 0.006121 USD (20/20 costed) | 0.006121 | same |

3. **Prices.** `td3/day-prices.csv` holds the two updated prices of the day (`gpt-oss-120b` 0.33 / 0.71, `gpt-oss-20b` 0.17 / 0.36), `qwen3.8-27b` unchanged at 0.80 / 4.00, and N/A for cohere, dots and the day model, with date and source on every line.
4. **Two separate columns.** Real spend and API equivalent are never added together on any line.
5. **Reproducible.** `python td3/config_table.py` rewrites `configuration-table.csv` with no difference.

## Notes on the table

- The day model `inclusionai/ling-3.0-flash-sante:free` has no endpoint serving a paid route (`day-prices.csv`): every line that contains it is N/A, with its known subtotal and coverage.
- Cohere and Dots have no documented paid route of the exact same model: N/A as well.
- Line 6 is the routing rule as it calls models (F1 and F3 -> gpt-oss-20b, age families -> gpt-oss-120b). The checks the rule adds for a customer figure (2-of-3 quorum on F1/F3, deterministic check on age families) are not in this line.
- `elapsed_seconds` is the sum of the latencies of the calls (sequential calls assumed).
