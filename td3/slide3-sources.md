# TD 3, Step 6: every figure of slide 3 linked to its evidence

Slide 3 is "recommended configuration". Each figure below has one line.

- **Paths** start at the repository root. Commands run from the root.
- **Trace lines** are named by their `cell_id` (column 1 of the trace file). The SQL column spans several physical lines, so a line number would not be stable.
- **Price lines** are line numbers of `td3/day-prices.csv`. Line 1 is the header.

The configuration table is `td3/configuration-table.csv`. Configuration 6 (routing rule) is on physical line 7, below the header. It is rebuilt with `python td3/config_table.py`.

| # | Figure (name, value, unit) | Evidence | Inputs |
|---|---|---|---|
| 1 | Cost of an error, 200 USD | `td3/decision.md`, section "use case" (origin: Lecture 3, slide 31, example value for a figure shown to a customer) | - |
| 2 | Cost of an abstention, 2 USD | `td3/decision.md`, section "use case" (same origin) | - |
| 3 | Recommended configuration: TD 2 routing rule (F1, F3 → `gpt-oss-20b`; age families → `gpt-oss-120b`), with the customer check: 2-of-3 quorum on F1/F3, deterministic check against the reference query on age families | `reports/td2/step3-routing-pair-C.md`, section 2 (rule table, "Figure shown to a customer" column); `td3/analysis.md`, section 3 | - |
| 4 | Right / wrong / no answer of the routing rule: 20 / 0 / 0 of 20 | `python td3/analysis.py`, section 1, line 6; `td3/configuration-table.csv`, line 7 | `traces-td1.csv`: 20b cells C01, C03, C04, C05, C06, C07, C12, C13, C14, C20; 120b cells C02, C08–C11, C15–C19; `value` compared with `reference` |
| 5 | API-equivalent cost per question of the routing rule: 0.0003061 USD ex. tax | `python td3/analysis.py`, section 1, line 6 (total 0.006121 USD / 20); `td3/configuration-table.csv`, line 7, column `api_equivalent_per_question_usd_ex_tax` | 10 trace lines `groq:openai/gpt-oss-20b:C01, C03, C04, C05, C06, C07, C12, C13, C14, C20` (6,384 input + 1,233 output tokens) × `td3/day-prices.csv` line 3 (0.17 / 0.36 USD per M, 2026-12-02) = 0.0015292 USD; 10 trace lines `groq:openai/gpt-oss-120b:C02, C08, C09, C10, C11, C15, C16, C17, C18, C19` (6,430 + 3,479 tokens) × line 2 (0.33 / 0.71) = 0.0045920 USD; sum 0.0061212 / 20 |
| 6 | Real spend of the routing rule (second cost column): 0.00 USD | `td3/configuration-table.csv`, line 7, columns `actual_spend_usd_ex_tax` = 0.00 and `actual_spend_evidence` | 20 Groq calls on the Groq Free plan, `cost_native` empty; proof: TD 1 report, free plans, 21/10/2026 |
| 7 | Example of one call (README hand calculation, recomputable): `gpt-oss-120b` on C01 = 0.00028651 USD | `td3/README.md`, hand calculation | trace line `groq:openai/gpt-oss-120b:C01`: 638 input, 107 output tokens; `td3/day-prices.csv` line 2: (638 × 0.33 + 107 × 0.71) / 1,000,000 |
| 8 | Total cost per question, customer figure: routing 0.0003 USD; 120b alone 0.0004 USD; 20b alone 30.0002 USD | `python td3/analysis.py`, section 2 | rows 4–5 of this file; 20b alone: 3 of 20 wrong (cells `groq:openai/gpt-oss-20b:C02, C09, C11`), cost 0.0001964 USD per question (`td3/day-prices.csv` line 3) |
| 9 | Tipping point, 20b alone vs routing, E* = 0.00073 USD per error | `python td3/analysis.py`, section 3 (a); `td3/analysis.md`, section 1 (a) | Δ calls 0.0001097 USD per question (rows 5 and 8); routing avoids 3 of 20 wrong (C02, C09, C11) |
| 10 | Tipping point, 120b alone vs routing: the 20b price can be multiplied by up to 1.931 | `python td3/analysis.py`, section 3 (b); `td3/analysis.md`, section 1 (b) | `td3/day-prices.csv` lines 2 and 3; 120b trace lines of the 10 F1/F3 cells (0.0029523 USD) vs 20b (0.0015292 USD) |
| 11 | 95 % interval of the wrong-answer rate of the routing rule: 0 % to 16.1 % (0 of 20) | `python td3/analysis.py`, section 4; `td3/analysis.md`, section 2 (Wilson formula, z = 1.96) | row 4 of this file (0 wrong of 20) |
| 12 | Total per question at the upper bound: 32.23 USD for the routing rule without a check (vs 72.08 USD for 20b alone) | `python td3/analysis.py`, section 5; `td3/analysis.md`, section 3 | 0.0003061 + 0.161 × 200; 20b: 0.0001964 + 0.360 × 200 |
| 13 | Error rate under which the routing rule without a check costs less than an abstention: 1 % (2 / 200) | `python td3/analysis.py`, section 5, last line | rows 1 and 2 of this file |
| 14 | Limits (not independent and not real traffic; references only on this bench; replayed day model; 1 run per cell) | `td3/analysis.md`, section 4 | `reference-td1.csv`; `td3/traces-day-model.csv` (`nature = replay`); `td3/day-prices.csv` line 7 |
| 15 | API-equivalent cost per question of the routing rule with its customer quorum on F1/F3: 0.00089667 USD ex. tax | `td3/review-B.md`, item 7; `td3/decision.md`, table, last row | row 5 (0.0061212 USD) + `groq:openai/gpt-oss-120b` on the 10 F1/F3 cells (0.0029523 USD, `td3/day-prices.csv` line 2) + `groq:qwen/qwen3.8-27b` on the same cells (0.0088600 USD, line 4); sum 0.0179335 / 20 |

## Check before the commit (a member of another pair)

Follow three links and write the result here.

| Row checked | Checked by | Value found | Same as slide 3? |
|---|---|---|---|
| 5 (cost per question of the routing rule) | Etienne Padelo (pair A) | 0.0003061 USD in `td3/configuration-table.csv` line 7; recomputed from the 20 trace lines: 0.00612115 / 20 | yes |
| 9 (tipping point 20b alone vs routing) | Etienne Padelo (pair A) | `python td3/analysis.py` section 3 (a): E* = 0.000731 USD; recomputed (0.0003061 - 0.0001964) x 20 / 3 | yes |
| 11 (95 % interval, 0 of 20) | Etienne Padelo (pair A) | `python td3/analysis.py` section 4: 0.0 % to 16.1 %; recomputed with the Wilson formula, z = 1.96, n = 20 | yes |
| 4 | Sam Olivares (Pair B) | 20 correct, 0 wrong, 0 abstentions out of 20 | Yes |
| 6 | Sam Olivares (Pair B) | USD 0.00 for the batch, also USD 0.00 per question | Yes |
