# TD 3, Step 4: cross-review of pair C (Step 3 and Step 6)

- **Reviewed**: Armand Bussolino (pair C), commit `dae1253`: `td3/analysis.md`, `td3/analysis.py`, `td3/slide3-sources.md`.
- **Reviewer**: Etienne Padelo (pair A), 11/12/2026.

## What was recomputed

1. **The command runs from a fresh clone.** `python td3/analysis.py --error-cost 200 --abstention-cost 2` runs from the root with no error and prints the five sections quoted in `analysis.md`.
2. **Section 1 of the script against pair A's table.** The six lines (attempts, access failures, coverage, right / wrong / no answer, API-equivalent total and known subtotal) are identical to `td3/configuration-table.csv` (`python td3/config_table.py`).
3. **The tokens and the cost of the routing rule, recomputed independently from `traces-td1.csv`** (last attempt of each cell):
   - 10 F1/F3 cells with gpt-oss-20b: 6,384 input and 1,233 output tokens, x 0.17 / 0.36 = 0.00152916 USD;
   - 10 age cells with gpt-oss-120b: 6,430 input and 3,479 output tokens, x 0.33 / 0.71 = 0.00459199 USD;
   - sum 0.00612115 USD, i.e. 0.0003061 USD per question.

   These match rows 5 and 10 of `slide3-sources.md`.
4. **Tipping point (a).** (0.0003061 - 0.0001964) x 20 / 3 = 0.000731 USD per error. Same value.
5. **Tipping point (b).** The 10 F1/F3 cells with 120b cost 0.00295233 USD, and 0.00295233 / 0.00152916 = 1.931. Same value.
6. **Wilson intervals, recomputed with the formula of the assignment (z = 1.96, n = 20):**
   - 0 of 20: 0 % to 16.1 %;
   - 2 of 20: 2.8 % to 30.1 %;
   - 3 of 20: 5.2 % to 36.0 %;
   - 4 of 20: 8.1 % to 41.6 %.

   All four match.
7. **Upper bound.** 0.0003061 + 0.161 x 200 = 32.23 USD; 0.0001964 + 0.360 x 200 = 72.08 USD. Same values.

## What was found

1. **`slide3-sources.md` rows 1 and 2 cite `td3/decision.md`, section "use case", which did not exist at commit `dae1253`.** Pair B must write it with the same values (figure shown to a customer, 200 USD per error, 2 USD per abstention). If pair B chooses other values, `analysis.py` must be rerun with the new values, and sections 2 and 4 of `analysis.md` updated.
2. **Imprecise sentence, `analysis.md` section 1 (b).** "raised both models in the same proportion, about 2.2 times on input" is true for input prices only: 120b x 2.2, 20b x 2.27. Output prices rose about 1.2 times (0.60 to 0.71, 0.30 to 0.36). The conclusion still holds: with the kit prices of 05/10/2026 the multiplier was 1.970, against 1.931 today. So the price update did not move the routing across the tipping point.
3. **The check table at the end of `slide3-sources.md` was empty.** Filled below, with three rows followed.

## What was fixed

- Finding 2: sentence corrected in `analysis.md` (input and output ratios, multiplier 1.970 with the kit prices).
- Finding 3: three links followed, written in the check table of `slide3-sources.md`.
- Finding 1: left to pair B (`td3/decision.md`), to check before the commit of 15:30.

## Second review (Sam Olivares, Pair B)

I recalculated the break-even error cost in analysis.md, section 1(a),
using configurations 1 and 6 from td3/configuration-table.csv.

Routing adds USD 0.00010968 per question in API-equivalent call costs
and avoids 3 errors out of 20, a rate difference of 0.15.
Both configurations had zero abstentions. Equating the total costs gives
USD 0.00010968 / 0.15 = USD 0.00073120 per error.

Below this threshold, 20B alone has the lower observed total. Above it,
routing has the lower observed total. The scenario cost of USD 200 per
error is above the threshold.

Finding: the tipping point in analysis.md agrees with the recalculation after
rounding. Section 3 mixed the routing upper-bound estimate (USD 32.23
per question) with the observed 20B estimate (USD 30.00 per question).
In that comparison, routing is more expensive. When comparing the two
upper-bound scenarios shown in the same table, routing is cheaper:
USD 32.23 versus USD 72.08 per question. Status: corrected in analysis.md, section 3.
