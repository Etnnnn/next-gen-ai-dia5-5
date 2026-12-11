# TD 3, Step 4: cross-review of pair B (Step 2)

- **Reviewed**: Sam Olivares (pair B), commit `854b156`: `td3/decision.md`.
- **Reviewer**: Armand Bussolino (pair C), 11/12/2026.
- **Reference used for the recomputation**: `td3/configuration-table.csv` (pair A, `python td3/config_table.py`), `traces-td1.csv`, `td3/day-prices.csv`.

## What was recomputed

1. **Use case and costs.**
   - The use case is named: a revenue figure on a customer-facing dashboard.
   - The cost of an error (200 USD) and of an abstention (2 USD) are written, with their origin: Lecture 3, slide 31, example values for "figure shown to a customer".
   - These are the same values as `td3/analysis.md`.
2. **The five totals per question**, with `total = calls/20 + (wrong/20) x 200 + (no answer/20) x 2`:
   - 120b alone: 0.00037722 + 0/20 x 200 + 0/20 x 2 = **0.00037722 USD**;
   - 20b alone: 0.00019638 + 3/20 x 200 + 0 = 0.00019638 + 30.00 = **30.00019638 USD**;
   - TD 2 routing rule: 0.00030606 + 0 + 0 = **0.00030606 USD**;
   - TD 2 quorum: calls N/A, errors 2/20 x 200 = 20.00, abstentions 4/20 x 2 = 0.40, so the total is **N/A** (subtotal 20.40 USD before calls);
   - day quorum: calls N/A, errors 0, abstentions 0, so the total is **N/A**.

   All five values are the same as in `decision.md`.
3. **Frequencies.** Every frequency is written "x of 20". It was read again in `td3/configuration-table.csv`, configurations 1, 2, 4, 5 and 6: 0/0, 3/0, 2/4, 0/0, 0/0. All correct.
4. **Difference between 120b alone and the routing rule.** 0.00037722 − 0.00030606 = 0.00007116 USD per question. Correct.
5. **TD 2 quorum results.** Wrong consensus on C10 and C19, abstentions on C09, C15, C16 and C17. The same in `vote-td2-2of3-vs-3of5.csv` and in section 1 of `python td3/analysis.py`.
6. **Recommended configuration and its check.** The routing rule, with a 2-of-3 quorum (20b, 120b, qwen) on F1/F3 and an approved SQL check on age questions. This is the same check as the TD 2 rule (`reports/td2/step3-routing-pair-C.md`, section 2, "Figure shown to a customer" column), and the fallback is covered ("apply the relevant check to every fallback result").
7. **New recomputation: the cost of the recommended configuration *with* its customer check.** It is not in the table.
   - The quorum adds a 120b call and a qwen call on each of the 10 F1/F3 questions.
   - From the trace lines of `traces-td1.csv` and the day prices (`td3/day-prices.csv`, lines 2 to 4):
     - the 20b and 120b calls of the routing rule: 0.00612115 USD;
     - 120b on the 10 F1/F3 questions: 0.00295233 USD;
     - qwen on the 10 F1/F3 questions: 0.00886000 USD;
     - total 0.01793348 USD for 40 calls, so **0.00089667 USD per question**.
   - The vote on F1/F3 gives 10 of 10 right, because the three models are correct on all ten. The outcome stays 20 / 0 / 0.

## What was found

1. **Main finding: the recommendation compares the routing rule *without* its check against 120b alone.**
   - With the customer check that the recommendation requires (2-of-3 quorum on F1/F3), the routing costs **0.00089667 USD** per question in calls.
   - That is 2.4 times 120b alone (0.00037722 USD), with the same 0 of 20 wrong.
   - The sentence "the lowest total among configurations with a known API-equivalent call cost: 0.00030606" is true for the measured line, but not for the configuration that is actually recommended.
   - The difference is 0.0005 USD per question, far below one error (200 USD). So it does not change the order against 20b alone or the quorums. It does change the order against 120b alone, if 120b alone also gets a check.
2. **The cheaper check gives back the advantage.**
   - The approved SQL check runs on the local base and calls no model.
   - If it is used on **every** family, F1/F3 included, instead of the quorum, the routing keeps 0.00030606 USD per question in calls. That is still the lowest.
   - The TD 2 rule allows it: the "amount paid out" column already uses the reference query on F1/F3.
3. **"We recommend testing the TD2 routing rule."** The word "testing" weakens the recommendation. The marking scale asks for one recommended configuration and its check.
4. **Day model alone (configuration 3) is missing from the comparison.** This is not required, since at least three configurations is enough. It is worth one line on slide 3, because 2 of 20 wrong and no paid route rule it out.

## What was fixed

To apply in `td3/decision.md` by pair B before the commit after the review:

- **Finding 1.** Add a row "TD2 routing rule + customer quorum on F1/F3": 0 of 20 wrong, 0 of 20 no answer, calls 0.00089667 USD, total 0.00089667 USD. Source: this review, item 7.
- **Finding 2.** Choose and write one option:
  - **(a)** keep the quorum on F1/F3. The recommendation is then justified by the protection against a wrong value, not by the lowest cost: 0.0005 USD per question more than 120b alone;
  - **(b)** use the approved SQL check on every family. The cost stays at 0.00030606 USD per question, and this is the lowest.

  Either way, write the check that matches the figure.
- **Finding 3.** Replace "We recommend testing" with "We recommend".
- **Finding 4.** Optional.

| Finding | Status |
|---|---|
| 1 | to fix by pair B |
| 2 | to fix by pair B |
| 3 | to fix by pair B |
| 4 | optional |
