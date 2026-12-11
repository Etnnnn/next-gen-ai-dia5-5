# TD3 decision

## Use case

The assistant returns a revenue figure for a customer-facing dashboard.

## Cost assumptions

- Incorrect answer: USD 200.
- Abstention: USD 2.

These are scenario assumptions from Lecture 3, slide 31.
## Comparison

Total cost per question = API-equivalent call cost per question
+ (incorrect answers / 20) * USD 200
+ (abstentions / 20) * USD 2.

| Configuration | Incorrect | Abstentions | API-equivalent calls (USD/question) | Error cost (USD/question) | Abstention cost (USD/question) | Total (USD/question) |
|---|---:|---:|---:|---:|---:|---:|
| GPT-OSS-120B alone | 0 of 20 | 0 of 20 | 0.00037722 | 0.00 | 0.00 | 0.00037722 |
| TD2 2-of-3 quorum | 2 of 20 | 4 of 20 | N/A | 20.00 | 0.40 | N/A |
| Day 2-of-3 quorum | 0 of 20 | 0 of 20 | N/A | 0.00 | 0.00 | N/A |
| GPT-OSS-20B alone | 3 of 20 | 0 of 20 | 0.00019638 | 30.00 | 0.00 | 30.00019638 |
| TD2 routing rule | 0 of 20 | 0 of 20 | 0.00030606 | 0.00 | 0.00 | 0.00030606 |

Source: td3/configuration-table.csv, configurations 1, 2, 4, 5 and 6.
When the API-equivalent call cost is N/A, the total is N/A.

## Recommendation

We recommend testing the TD2 routing rule for the customer dashboard.
On this batch, it answered 20 of 20 correctly and had the lowest
total among configurations with a known API-equivalent call cost:
USD 0.00030606 per question, versus USD 0.00037722 for the 120B alone.
The measured difference was USD 0.00007116 per question.

For customer-facing period and product questions (F1 and F3), require
a 2-of-3 quorum using 20B, 120B and Qwen. For questions involving age,
validate the figure with an approved SQL query on the source data.
Apply the relevant check to every fallback result. If the check fails
or cannot run, withhold the figure for manual review.

The table reports the measured routing calls. The additional model
calls for the customer quorum must be priced before confirming the
cost advantage in production. The recorded actual spend for the
measured routing configuration was USD 0.00 for the batch.

## Verified TD2 quorum results

The TD2 2-of-3 quorum answered 14 of 20 questions correctly, answered
2 of 20 incorrectly, and abstained on 4 of 20.
The wrong consensuses were on C10, C19.
Source: vote-td2-2of3-vs-3of5.csv, columns case_id, ref_ok_2of3, vote_2of3 and reference.

Under the assumptions of USD 200 per error and USD 2 per abstention, errors cost USD 20.00 per question and abstentions cost USD 0.40 per question. The subtotal is USD 20.40 per question before API call costs.

## Verified TD1 120B results

GPT-OSS-120B answered 20 of 20 questions correctly, answered 0 of 20
incorrectly, and abstained on 0 of 20. The model was correct on 6 of 6
period questions, 5 of 5 age questions, 4 of 4 product questions, and
5 of 5 combined questions.

Source: td1/results/five-model-summary-en.csv, row openai/gpt-oss-120b.

The observed error and abstention costs are both USD 0.00 per question.
The total cost per question therefore equals the API-equivalent call cost
per question once the TD3 table is available. For the customer-facing use
case, the figure must pass the deterministic SQL check before publication.
