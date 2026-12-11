# TD 3 report, 11/12/2026

Sub-group DIA5-G5 (Sam Olivares, Etienne Padelo, Armand Bussolino, Shayan Karimi; Kerry Assohoun absent on 11/12/2026), instructor Paul Gabriel. Data of the day: course site, `students/td3-day/`, published 11/12/2026 13:30, copied as received in `td3/` (`day-prices.csv`, `traces-day-model.csv`, `traces-day-model.jsonl`, `modified-case-en.md`). Questions and references are the TD 1 ones, unchanged (`questions-td1.json`, `reference-td1.csv`, 20/20). No new network call was made: every figure is recomputed from the traces.

## What we did

| Step | Pair | Completed | Evidence |
|---|---|---|---|
| 1. Configuration table on the data of the day | A (Etienne, Shayan) | yes | [`td3/config_table.py`](../td3/config_table.py), [`td3/configuration-table.csv`](../td3/configuration-table.csv), hand calculation and checks in [`td3/README.md`](../td3/README.md) |
| 2. Use case, decision, three slides | B (Sam) | yes | [`td3/decision.md`](../td3/decision.md), [`td3/slides.html`](../td3/slides.html) |
| 3. Tipping point, uncertainty, limits | C (Armand) | yes | [`td3/analysis.md`](../td3/analysis.md), [`td3/analysis.py`](../td3/analysis.py) |
| 4. Cross-reviews | A reviewed by B, B by C, C by A and B | yes | [`td3/review-A.md`](../td3/review-A.md), [`td3/review-B.md`](../td3/review-B.md), [`td3/review-C.md`](../td3/review-C.md) |
| 5. Modified case of the day (120B withdrawn) | B (Sam), line-by-line part A (Etienne) | yes | [`td3/modified-case-table.csv`](../td3/modified-case-table.csv), [`td3/modified-case.md`](../td3/modified-case.md) |
| 6. Every figure of slide 3 linked to its evidence | C (Armand), checked by A and B | yes | [`td3/slide3-sources.md`](../td3/slide3-sources.md) |

Rebuild everything from the repository root, with no network and no key:

```powershell
python td3/config_table.py              # td3/configuration-table.csv
python td3/config_table.py --modified   # td3/modified-case-table.csv
python td3/analysis.py --error-cost 200 --abstention-cost 2
```

## Step 1: the configuration table

Cost rule: (input tokens x input price + output tokens x output price) / 1,000,000, with the Groq Developer prices of 2026-12-02 (120B 0.33 / 0.71, 20B 0.17 / 0.36, Qwen 0.80 / 4.00 USD per million tokens). Reasoning tokens are already inside `tokens_completion` on Groq. A refused call stays in `attempts` and `access_failures` and costs 0. A model with no dated paid route (Cohere, Dots, the day model) makes the total N/A, never 0; the known subtotal and its coverage are given instead. Real spend (0 USD, free plans) is a separate column, never added to the API equivalent.

| Configuration | Right / wrong / no answer | API equivalent per question (USD) |
|---|---|---|
| 1. 20B alone | 17 / 3 / 0 | 0.00019638 |
| 2. 120B alone | 20 / 0 / 0 | 0.00037722 |
| 3. Day model alone (Ling, replayed) | 18 / 2 / 0 | N/A (coverage 0/20) |
| 4. TD 2 quorum 2-of-3 (120B, Cohere, Qwen) | 14 / 2 / 4 | N/A (known 0.027306 for 39/59 calls) |
| 5. Day quorum 2-of-3 (120B, 20B, Ling) | 20 / 0 / 0 | N/A (known 0.011472 for 40/60 calls) |
| 6. TD 2 routing rule (F1/F3 to 20B, age families to 120B) | 20 / 0 / 0 | 0.00030606 |
| 7. 3-of-5 quorum of TD 1 (optional) | 15 / 1 / 4 | N/A |

Checks: one call computed by hand (120B on C01: (638 x 0.33 + 107 x 0.71) / 1,000,000 = 0.00028651 USD) and two lines drawn at random (4 and 6) recomputed from the raw traces with a separate script: same values.

## Step 2: decision

Use case: a revenue figure on a customer-facing dashboard. Cost of a wrong answer 200 USD, of an abstention 2 USD (Lecture 3, slide 31). Total per question = calls + (wrong / 20) x 200 + (no answer / 20) x 2.

- 20B alone: 30.00019638 USD per question (3 wrong).
- 120B alone: 0.00037722 USD per question.
- Routing rule, calls only: 0.00030606 USD per question.
- **Recommended: the routing rule with its customer check**, a 2-of-3 quorum (20B, 120B, Qwen) on F1/F3 and an approved SQL check on age questions; a figure that fails or misses its check is withheld for a person. 20 / 0 / 0 for 0.00089667 USD per question. It is chosen for the protection against a wrong figure, not for the lowest call cost: 0.0005 USD per question more than the 120B alone, far below one error.

## Step 3: tipping point and uncertainty

- 20B alone vs routing: the routing wins as soon as an error costs more than 0.00073 USD.
- 120B alone vs routing (calls only): the routing stays cheaper until the 20B price is multiplied by 1.931.
- 0 wrong out of 20 is not 0 %: the 95 % Wilson interval goes from 0 % to 16.1 %. At this upper bound, the routing rule without a check could cost 32.23 USD per question (16 times an abstention), so the check is required.

## Step 4: cross-reviews

- Pair A (hand calculation) reviewed by Sam: no correction.
- Pair B (decision) reviewed by Armand: the recommended configuration was costed without its quorum. Corrected in `decision.md`, slide 3 and `slide3-sources.md` (row 15): 0.00089667 USD per question; "We recommend testing" replaced by "We recommend".
- Pair C (analysis) reviewed by Etienne and by Sam: all figures recomputed and correct; one sentence on the price increase and one comparison in section 3 (upper bound against observed value) corrected in `analysis.md`.

## Step 5: modified case (120B withdrawn, HTTP 404)

| Configuration | Before | After |
|---|---|---|
| 20B alone | 17 / 3 / 0 | unchanged |
| 120B alone | 20 / 0 / 0 | 0 / 0 / 20 |
| Day model alone | 18 / 2 / 0 | unchanged |
| TD 2 quorum | 14 / 2 / 4 | 10 / 2 / 8 |
| Day quorum | 20 / 0 / 0 | 15 / 0 / 5 |
| Routing rule | 20 / 0 / 0 | 12 / 0 / 8 (C10, C18 fall back to 20B) |

The recommendation does not change. With its check, it goes from 0.00089667 to 0.80054018 USD per question: the withdrawal costs 0.79964351 USD per question, almost all of it the 8 abstentions sent to a person.

## Limitations

- The 20 questions are related to each other and do not come from real traffic; reference values exist only on this test bench.
- One run per model and per question; the day model is replayed, not called.
- The paid Groq route is assumed to serve the same weights as the free route used in TD 1.

## Production monitoring

In production there is no reference value. We would follow the rate of access failures (404, 429) per model, the abstention rate, the disagreement rate of the quorum, the failures of the SQL check, and the dated prices; hand-check a random sample every week to estimate the real error rate; and send every abstention or failed check to a person.

## Contributions

- Pair A: Etienne Padelo (configuration table and script, hand calculation, README, review of pair C, line-by-line part of the modified case, this report), Shayan Karimi (checks of the table, draft slides 1-2 in `td3/slides/`).
- Pair B: Sam Olivares (`decision.md`, `slides.html`, `modified-case.md`, reviews of pairs A and C).
- Pair C: Armand Bussolino (`analysis.md`, `analysis.py`, `slide3-sources.md`, review of pair B).
- Kerry Assohoun: absent on 11/12/2026.
