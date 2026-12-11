# TD3 modified case

## Revised decision (Pair B)

The 120B is withdrawn. Its attempted calls return HTTP 404 before
producing an answer. The use case remains a revenue figure shown on
a customer dashboard. We keep the Lecture 3, slide 31 assumptions of
USD 200 per incorrect answer and USD 2 per abstention.

The source is `td3/modified-case-table.csv`, configurations 1 to 6.
All cost columns below are in USD per question. Error and abstention
costs are calculated over all 20 questions.

| Configuration | Correct | Incorrect | Abstentions | API-equivalent calls | Error cost | Abstention cost | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| 20B alone | 17 of 20 | 3 of 20 | 0 of 20 | 0.00019638 | 30.00 | 0.00 | 30.00019638 |
| 120B alone | 0 of 20 | 0 of 20 | 20 of 20 | 0.00000000 | 0.00 | 2.00 | 2.00000000 |
| Day model alone | 18 of 20 | 2 of 20 | 0 of 20 | N/A | 20.00 | 0.00 | N/A |
| TD2 2-of-3 quorum | 10 of 20 | 2 of 20 | 8 of 20 | N/A | 20.00 | 0.80 | N/A |
| Day 2-of-3 quorum | 15 of 20 | 0 of 20 | 5 of 20 | N/A | 0.00 | 0.50 | N/A |
| TD2 routing rule | 12 of 20 | 0 of 20 | 8 of 20 | 0.00009718 | 0.00 | 0.80 | 0.80009718 |

The recommendation remains the TD2 routing rule. It has the lowest
total among configurations with a known total in the modified table.
For period and product questions, the customer quorum still requires
two matching values. With the 120B unavailable, both remaining members
(20B and Qwen) must agree. For age questions, any fallback result must
pass the approved SQL check. If the required check cannot be completed,
withhold the figure and send the question for manual review.

The measured routing case moves from 20 correct answers and no
abstentions to 12 correct answers and 8 abstentions. Its call cost
falls by USD 0.00020888 per question, while abstentions add USD 0.80.
The withdrawal therefore adds USD 0.79979112 per question:
USD 0.80009718 minus USD 0.00030606. This estimate uses the calls
priced in the two tables. Additional calls for the customer quorum
need to be priced separately.

## What changes, line by line

Source: `td3/configuration-table.csv` (before) and `td3/modified-case-table.csv`
(after), rebuilt with `python td3/config_table.py --modified`. Right / wrong /
no answer are out of 20. A refused call stays in `attempts` and in
`access_failures`, has no tokens and costs 0.

| Line | Attempts | Access failures | Coverage of the price | API equivalent | Right / wrong / no answer |
|---|---|---|---|---|---|
| 1. 20B alone | 20 -> 20 | 0 -> 0 | 20/20 -> 20/20 | 0.003928 -> 0.003928 | 17/3/0 -> 17/3/0 |
| 2. 120B alone | 20 -> 20 | 0 -> 20 | 20/20 -> 0 calls with tokens | 0.007544 -> 0 | 20/0/0 -> 0/0/20 |
| 3. Day model alone | 20 -> 20 | 0 -> 0 | 0/20 -> 0/20 | N/A -> N/A | 18/2/0 -> 18/2/0 |
| 4. TD2 2-of-3 quorum | 63 -> 63 | 4 -> 24 | 39/59 -> 19/39 | N/A (0.027306 known) -> N/A (0.019762 known) | 14/2/4 -> 10/2/8 |
| 5. Day 2-of-3 quorum | 60 -> 60 | 0 -> 20 | 40/60 -> 20/40 | N/A (0.011472 known) -> N/A (0.003928 known) | 20/0/0 -> 15/0/5 |
| 6. TD2 routing rule | 20 -> 22 | 0 -> 10 | 20/20 -> 12/12 | 0.006121 -> 0.001944 | 20/0/0 -> 12/0/8 |

1. **20B alone** never calls the 120B: the line does not change.
2. **120B alone**: each of the 20 calls is an HTTP 404 refusal. The attempts stay
   at 20, all of them are access failures, there are no tokens, the cost is 0,
   and no question gets an answer.
3. **Day model alone** never calls the 120B: the line does not change.
4. **TD2 quorum** (120B, Cohere, Qwen): the 20 calls to the 120B become refusals
   (the 4 access failures of TD2 + 20 HTTP 404 = 24). The 120B stays in
   n = 3 and does not vote, so Cohere and Qwen must agree. They agree on 12
   questions: 10 right, and the 2 wrong consensuses of TD2 (C10, C19) remain.
   The 4 questions the 120B had decided become abstentions. The known subtotal
   loses the 120B calls; the total stays N/A because Cohere has no price.
5. **Day quorum** (120B, 20B, Ling): 20B and Ling must agree. They agree and are
   right on 15 questions; they differ on 5. No wrong answer appears. The known
   subtotal is now the 20B calls only; the total stays N/A because Ling has no
   price.
6. **TD2 routing rule**: the 10 F1/F3 questions still go to the 20B (10 right).
   The 10 age questions go to the 120B and are refused. The rule sends F2b and
   F1+F2b to the 20B when the 120B is unavailable: C10 and C18 are answered,
   both right. The 8 other age questions (C02, C08, C09, C11, C15, C16, C17,
   C19) have no answer. Attempts: 20 answered calls become 12 answered calls
   plus 10 refusals = 22.

## Does the recommendation change, and what the withdrawal costs

The recommendation does not change: the TD2 routing rule, with its customer
check (`td3/decision.md`). In the modified case, the quorum on F1/F3 has 20B
and Qwen as voting members; both are right on the 10 F1/F3 questions, so these
10 figures are still published. Its calls cost 0.00009718 (routing calls,
`td3/modified-case-table.csv`, line 6) + 0.00044300 (Qwen on the 10 F1/F3
questions, 0.00886 / 20, `td3/review-B.md`, item 7) = 0.00054018 USD per
question.

| Recommended configuration (with its check) | Right / wrong / no answer | Calls | Errors | Abstentions | Total per question |
|---|---|---|---|---|---|
| Before the withdrawal | 20 / 0 / 0 | 0.00089667 | 0.00 | 0.00 | 0.00089667 |
| After the withdrawal | 12 / 0 / 8 | 0.00054018 | 0.00 | 0.80 | 0.80054018 |

The withdrawal costs **0.80054018 - 0.00089667 = 0.79964351 USD per question**
for our use case: almost all of it is the 8 abstentions sent to a person
(8 / 20 x 2 USD). Without the customer quorum, the same difference is
0.79979112 USD per question (section above).
