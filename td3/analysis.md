# TD 3, Step 3 (pair C): tipping point, uncertainty, limits

Written by pair C (Armand). Every figure below is printed by:

```powershell
python td3/analysis.py --error-cost 200 --abstention-cost 2
```

The command runs from the repository root, with no network and no key.

**Inputs**
- Traces: `traces-td1.csv` (real TD 1 calls) and `td3/traces-day-model.csv` (20 **replayed** lines of `inclusionai/ling-3.0-flash-sante:free`).
- Prices: `td3/day-prices.csv`, Groq Developer, dated 2026-12-02. Line 2 is `gpt-oss-120b` at 0.33 / 0.71 USD per million tokens (updated). Line 3 is `gpt-oss-20b` at 0.17 / 0.36 (updated). Line 4 is `qwen3.8-27b` at 0.80 / 4.00 (unchanged).
- Vote: `Orchestrateur.vote_k_sur_n` of `skeleton-multi-llm-en.py` (TD 2).

**Use case** (from `td3/decision.md`, pair B): a figure shown to a customer.
- Cost of an error: **E = 200 USD**.
- Cost of an abstention: **2 USD**.
- Both are the example values of Lecture 3, slide 31.

> If pair B changes these values, rerun the command with `--error-cost` / `--abstention-cost`. Then update the figures of sections 2 and 4.

The script recomputes the six lines of the table on its own (section 1 of its output), as a cross-check of pair A's table `td3/configuration-table.csv` (`python td3/config_table.py`). The two agree on every line: attempts, access failures, coverage, right / wrong / no answer, API-equivalent total and known subtotal.

## 0. The figures used (from the table, 20 questions, day prices)

| # | Configuration | Right / wrong / no answer | API-equivalent cost per question (USD, ex. tax) | Coverage |
|---|---|---|---|---|
| 1 | `gpt-oss-20b` alone | 17 / **3** / 0 (wrong: C02, C09, C11) | 0.0001964 | 20/20 |
| 2 | `gpt-oss-120b` alone | 20 / 0 / 0 | 0.0003772 | 20/20 |
| 3 | day model alone (ling) | 18 / 2 / 0 (wrong: C18, C19) | N/A (no price for this model) | 0/20 |
| 4 | 2-of-3 TD 2 (120b, cohere, qwen) | 14 / 2 / 4 (wrong: C10, C19; no answer: C09, C15, C16, C17) | N/A (cohere has no price) | 39/59 |
| 5 | 2-of-3 day (120b, 20b, ling) | 20 / 0 / 0 | N/A (ling has no price) | 40/60 |
| 6 | TD 2 routing rule (F1, F3 → 20b; age families → 120b) | 20 / 0 / 0 | 0.0003061 | 20/20 |

## 1. Tipping point

### (a) Main tipping point: `gpt-oss-20b` alone vs the routing rule

The number that moves is the cost of an error, E.

- **Calls.** Per question, the routing costs 0.0003061 − 0.0001964 = **0.0001097 USD** more in calls. It sends the 10 questions with an age condition to `gpt-oss-120b`.
- **Wrong answers.** The routing avoids **3 wrong answers out of 20**: 20b gets 3 of 20 wrong, the routing 0 of 20.
- **No answer.** Both have 0 of 20 questions with no answer, so the abstention cost does not count.

Setting the two totals equal:

```
3/20 × E = 0.0001097 + 0/20 × 2
E* = 0.0001097 × 20 / 3 = 0.00073 USD per error
```

**Reading.** Below 0.00073 USD per error, `gpt-oss-20b` alone is cheaper. Above it, the routing rule is cheaper.

Our use case costs 200 USD per error, about 270,000 times the tipping point. Even the internal dashboard costs 2 USD per error. So the routing rule beats 20b alone for every use case of Lecture 3, and 20b alone is never the right choice on these questions.

### (b) Second tipping point: `gpt-oss-120b` alone vs the routing rule

These two configurations have the **same number of wrong answers (0 of 20)** and the same number of questions with no answer (0 of 20). So the cost of an error cannot change the decision between them. We take the **price of `gpt-oss-20b`** as the number that moves instead.

- The 10 age questions go to 120b in both configurations, for the same 0.0045920 USD.
- The 10 F1/F3 questions cost 0.0015292 USD with 20b and 0.0029523 USD with 120b.
- The totals are equal when the 20b price is **multiplied by 1.931**. That gives about 0.328 / 0.695 USD per million tokens, which is practically the 120b price of the day.

**Reading.** While the 20b price stays below 1.93 times its price of the day, the routing rule is cheaper than 120b alone. Today it saves 0.0000712 USD per question, 18.9 % of the cost of 120b alone. Above that price, 120b alone is cheaper.

The price update of 2026-12-02 raised the input prices of both models about 2.2 times (120b from 0.15 to 0.33, 20b from 0.075 to 0.17) and their output prices about 1.2 times (120b from 0.60 to 0.71, 20b from 0.30 to 0.36). It did not move the routing across this point: with the kit prices of 05/10/2026 the multiplier was 1.970, against 1.931 today.

## 2. Uncertainty on 20 questions (95 % Wilson interval, z = 1.96)

The frequency our decision uses is the **wrong-answer frequency of the recommended configuration**: 0 of 20 for the routing rule (and for 120b alone and the day quorum).

| Configuration | Wrong, x of 20 | Observed rate | 95 % interval of the real rate |
|---|---|---|---|
| Routing rule (line 6) | 0 of 20 | 0 % | **0 % to 16.1 %** |
| `gpt-oss-120b` alone (line 2) | 0 of 20 | 0 % | 0 % to 16.1 % |
| 2-of-3 day quorum (line 5) | 0 of 20 | 0 % | 0 % to 16.1 % |
| `gpt-oss-20b` alone (line 1) | 3 of 20 | 15 % | 5.2 % to 36.0 % |
| day model alone (line 3) | 2 of 20 | 10 % | 2.8 % to 30.1 % |
| 2-of-3 TD 2 quorum (line 4) | 2 of 20 | 10 % | 2.8 % to 30.1 % |

How 0 of 20 becomes 16.1 % (Wilson interval, p = 0, n = 20):
- centre = (1.96² / 40) / (1 + 1.96² / 20) = 0.0960 / 1.1921 = 0.0806;
- half-width = 1.96 × √(1.96² / 1600) / 1.1921 = 0.0806;
- upper bound = 0.161.

The rule of three gives the same order of size: 3/20 = 15 %.

The intervals of 20b alone (5.2–36.0 %) and of the routing rule (0–16.1 %) **overlap**. Twenty questions are not enough, on their own, to prove that the routing rule has a lower real error rate than 20b alone.

What supports the rule is where the errors fall. All 3 wrong answers of 20b (C02, C09, C11) are F2 questions (age on a reference date). These are exactly the questions the rule sends to 120b.

## 3. The decision re-read at the upper bound

We take a customer figure: E = 200 USD and an abstention at 2 USD.

| Configuration | Total per question at the observed rate | Total per question at the upper bound |
|---|---|---|
| Routing rule | 0.0003 USD (0 of 20 wrong) | 0.0003 + 16.1 % × 200 = **32.23 USD** |
| `gpt-oss-120b` alone | 0.0004 USD | 32.23 USD |
| `gpt-oss-20b` alone | 30.0002 USD (3 of 20 wrong) | 0.0002 + 36.0 % × 200 = **72.08 USD** |
| 2-of-3 day quorum | N/A (call cost N/A), error part 0 | N/A, error part up to 32.23 USD |

**Does the recommendation hold?**

- **Against 20b alone: yes.** At the observed rates, the routing rule costs 0.0003 USD per question and 20b alone 30.00 USD. At the upper bounds of both, the routing rule costs at most 32.23 USD per question and 20b alone up to 72.08 USD. The tipping point of section 1(a), 0.00073 USD per error, is still far below 200 USD.

- **Without a check: no.** At the upper bound, the error part of the routing rule alone could reach 32.23 USD per question. That is 16 times the cost of an abstention. The routing rule alone is cheaper than sending every question to a person (2 USD) only if its real error rate stays below **2 / 200 = 1 % (0.2 of 20 questions)**. Twenty questions cannot show a rate below 1 %: the upper bound is 16.1 %.

  So for a figure shown to a customer, the routing rule must keep the checks of the TD 2 rule (`reports/td2/step3-routing-pair-C.md`, section 2):
  - a 2-of-3 quorum on F1/F3 questions;
  - a deterministic check against the reference query on the age families.

  A deterministic check is one SQL query on the database, at almost no API cost. It is worth up to 32.23 USD per question at the upper bound, so adding it does not change the ranking.

**Conclusion for slide 3:**
- **Recommended:** the routing rule, with the check the rule names for a customer.
- **Not recommended:**
  - a single model with no check;
  - the TD 2 quorum, which has 2 wrong consensuses (C10, C19) and 4 questions with no answer;
  - the day quorum. Its call cost is N/A, and its member ling has **no endpoint at all**, so it cannot run in production (`td3/day-prices.csv`, line 7).

## 4. Limits

1. **The 20 questions are not independent and are not drawn from real traffic.** They are 20 questions written for the kit, grouped in families (F1, F2, F3 and combinations), and several share the same logic. An error on one F2 question makes an error on the next more likely, as the 3 F2 errors of 20b show. The real error rate of our customers' questions is not measured.
2. **The reference values exist only on this test bench** (`reference-td1.csv`, `data/boutique.sqlite`, seed 20260925). In production there is no reference to compare with. Errors would only be found by a check or a weekly verified sample.
3. **Twenty questions give no general error rate.** 0 of 20 still allows up to 16.1 % of real errors (section 2). They also give no permanent ranking of the models, and no error bound guaranteed by a quorum. The TD 2 quorum gave 2 wrong consensuses (C10, C19), because the errors of its members are correlated.
4. **The day-model lines are replayed, not run by us** (`nature = replay`). Their tokens come from the original run, not from a call made today. Their cost is N/A: `day-prices.csv` lists no endpoint for this model, so it is not a usable option today.
5. **One run per cell.** Every model answered each question once, except the qwen retries after HTTP 429 on C16, C17 and C18. The same model can answer differently on a second run (Lecture 1, slide 4), so 0 of 20 for 120b is one draw.
6. **API-equivalent cost, not a bill.** Costs use the Groq Developer prices of 2026-12-02, applied to tokens counted on free routes. Our real spend is a separate column of the table and is never added to it. The 05/10/2026 kit prices are no longer valid: 120b went from 0.15 to 0.33 USD per million input tokens.
7. **The error and abstention costs are example values** from Lecture 3 (200 USD and 2 USD), not amounts given by a business. The decision against 20b alone does not depend on them (tipping point 0.00073 USD). The need for a check does: it depends on the ratio 2 / 200.
