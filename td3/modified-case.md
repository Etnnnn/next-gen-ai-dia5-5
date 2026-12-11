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
