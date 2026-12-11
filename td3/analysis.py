#!/usr/bin/env python3
"""TD 3, Step 3 (pair C): tipping point and uncertainty, from the traces and the day prices.

No network, no key. Run from the repository root:

    python td3/analysis.py                                   # all figures of td3/analysis.md
    python td3/analysis.py --error-cost 200 --abstention-cost 2

Inputs (read only):
  traces-td1.csv                 real TD 1 calls (5 models, 103 rows)
  td3/traces-day-model.csv       20 replayed lines of the day model
  td3/day-prices.csv             dated prices of the day (USD per million tokens, ex. tax)
  skeleton-multi-llm-en.py       Orchestrateur.vote_k_sur_n (TD 2), for the quorums

This script recomputes the outcome and the call cost of each configuration on its
own, so that pair A's table (Step 1) can be cross-checked against it. If the two
disagree, pair A's table is the reference after the review: fix this script or the
table, and write it in td3/review-*.md.

Rules applied (methode-cout-en, TD 3 statement Step 1):
  - one call = (prompt tokens x input price + completion tokens x output price) / 1e6;
    on Groq, reasoning tokens are already inside tokens_completion (counted once);
  - a call refused before any answer (HTTP 429, no counter) is an attempt that costs 0;
  - a model with no dated price of the exact same model -> N/A (never 0);
  - cost per question = total / 20 (questions asked, not answers given).
"""
import argparse
import csv
import importlib.util
import math
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
N_QUESTIONS = 20
CASES = [f"C{i:02d}" for i in range(1, 21)]

M20, M120 = "openai/gpt-oss-20b", "openai/gpt-oss-120b"
QWEN, COHERE = "qwen/qwen3.8-27b", "cohere/north-mini-code:free"
DAY = "inclusionai/ling-3.0-flash-sante:free"
SHORT = {M20: "20b", M120: "120b", QWEN: "qwen", COHERE: "cohere", DAY: "ling (day)"}

# TD 2 routing rule (reports/td2/step3-routing-pair-C.md, section 2, column "First model"):
# F1 (period) and F3 (product list) -> gpt-oss-20b; every family with an age condition -> gpt-oss-120b.
ROUTE_TO_20B = {"C01", "C04", "C05", "C06", "C07", "C20",  # F1
                "C03", "C12", "C13", "C14"}                # F3


# ---------------------------------------------------------------- loading
def load_rows():
    rows = list(csv.DictReader(open(ROOT / "traces-td1.csv", encoding="utf-8")))
    rows += list(csv.DictReader(open(ROOT / "td3" / "traces-day-model.csv", encoding="utf-8")))
    return rows


def load_prices():
    prices = {}
    for p in csv.DictReader(open(ROOT / "td3" / "day-prices.csv", encoding="utf-8")):
        try:
            prices[p["model_id"]] = (float(p["input_usd_per_million"]), float(p["output_usd_per_million"]),
                                     p["price_date"], p["price_source"])
        except ValueError:
            prices[p["model_id"]] = None  # N/A: no paid route of the exact same model
    return prices


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", ROOT / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


# ---------------------------------------------------------------- one configuration
class Config:
    """Accumulates attempts, tokens, API-equivalent cost and outcomes of one configuration."""

    def __init__(self, name):
        self.name = name
        self.attempts = self.access_failures = self.known_usage = self.costed = 0
        self.tok_in = self.tok_out = 0
        self.known_cost = 0.0
        self.correct = self.incorrect = self.no_answer = 0
        self.wrong_cases, self.no_answer_cases = [], []

    def add_calls(self, rows, prices):
        for r in rows:
            self.attempts += 1
            if r["verdict"] == "not_executed" or not r["tokens_prompt"]:
                self.access_failures += 1          # refused before any answer: cost 0
                continue
            self.known_usage += 1
            self.tok_in += int(r["tokens_prompt"])
            self.tok_out += int(r["tokens_completion"])
            price = prices.get(r["model_requested"])
            if price:
                self.costed += 1
                self.known_cost += call_cost(r, price)

    def add_outcome(self, case, value, reference):
        if value is None:
            self.no_answer += 1
            self.no_answer_cases.append(case)
        elif str(value) == reference:
            self.correct += 1
        else:
            self.incorrect += 1
            self.wrong_cases.append(case)

    @property
    def total(self):  # None = N/A
        return self.known_cost if self.costed == self.known_usage else None

    @property
    def per_question(self):
        return None if self.total is None else self.total / N_QUESTIONS


def call_cost(row, price):
    return (int(row["tokens_prompt"]) * price[0] + int(row["tokens_completion"]) * price[1]) / 1_000_000


def answered_value(rows):
    """Value of the last attempt of one model on one question, or None (no answer)."""
    if not rows:
        return None
    last = rows[-1]
    return int(last["value"]) if last["verdict"] in {"correct", "incorrect"} and last["value"] != "" else None


def build(rows, prices, vote):
    by = {}
    for r in rows:  # chronological: retries stay in order
        by.setdefault((r["model_requested"], r["case_id"]), []).append(r)
    reference = {r["case_id"]: r["reference"] for r in rows}

    configs = []
    for model in (M20, M120, DAY):  # lines 1-3: one model alone
        c = Config(f"{SHORT[model]} alone")
        for case in CASES:
            c.add_calls(by.get((model, case), []), prices)
            c.add_outcome(case, answered_value(by.get((model, case))), reference[case])
        configs.append(c)

    for name, panel in (("2-of-3 TD 2 (120b, cohere, qwen)", [M120, COHERE, QWEN]),   # line 4
                        ("2-of-3 day (120b, 20b, ling)", [M120, M20, DAY])):          # line 5
        c = Config(name)
        for case in CASES:
            proposals = []
            for model in panel:
                c.add_calls(by.get((model, case), []), prices)
                v = answered_value(by.get((model, case)))
                proposals.append(SimpleNamespace(provider=model.split("/")[0], model_requested=model, value=v,
                                                 verdict="executed" if v is not None else "error"))
            d = vote(proposals, 2)
            c.add_outcome(case, d["value"] if d["consensus"] else None, reference[case])
        configs.append(c)

    c = Config("TD 2 routing rule (F1, F3 -> 20b; age -> 120b)")  # line 6
    for case in CASES:
        model = M20 if case in ROUTE_TO_20B else M120
        c.add_calls(by.get((model, case), []), prices)
        c.add_outcome(case, answered_value(by.get((model, case))), reference[case])
    configs.append(c)
    return configs, by


# ---------------------------------------------------------------- statistics
def wilson(x, n, z=1.96):
    p = x / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def total_per_question(c, err, abst):
    calls = c.per_question
    errors = c.incorrect / N_QUESTIONS * err
    abstentions = c.no_answer / N_QUESTIONS * abst
    return calls, errors, abstentions, (None if calls is None else calls + errors + abstentions)


def fmt(x, nd=6):
    return "N/A" if x is None else f"{x:.{nd}f}"


# ---------------------------------------------------------------- report
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--error-cost", type=float, default=200.0, help="USD per wrong answer (td3/decision.md)")
    ap.add_argument("--abstention-cost", type=float, default=2.0, help="USD per question with no answer")
    a = ap.parse_args()
    E, A = a.error_cost, a.abstention_cost

    prices = load_prices()
    configs, by = build(load_rows(), prices, load_vote())
    c20, c120, cday, q_td2, q_day, route = configs

    print("## 1. Configurations recomputed (check against pair A's table)\n")
    print("| # | configuration | attempts | access failures | coverage | right / wrong / no answer "
          "| API-eq. total USD | per question USD | wrong cases | no-answer cases |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for i, c in enumerate(configs, 1):
        assert c.correct + c.incorrect + c.no_answer == N_QUESTIONS
        cov = f"{c.costed}/{c.known_usage}"
        total = fmt(c.total) if c.total is not None else f"N/A (known subtotal {c.known_cost:.6f})"
        print(f"| {i} | {c.name} | {c.attempts} | {c.access_failures} | {cov} | "
              f"{c.correct} / {c.incorrect} / {c.no_answer} | {total} | {fmt(c.per_question, 7)} | "
              f"{', '.join(c.wrong_cases) or '-'} | {', '.join(c.no_answer_cases) or '-'} |")

    print(f"\n## 2. Total cost per question (error {E:g} USD, abstention {A:g} USD)\n")
    print("| configuration | calls/q | wrong x of 20 | errors part | no answer x of 20 | abstentions part | total/q |")
    print("|---|---|---|---|---|---|---|")
    for c in configs:
        calls, e, ab, tot = total_per_question(c, E, A)
        print(f"| {c.name} | {fmt(calls, 7)} | {c.incorrect} of 20 | {e:.4f} | {c.no_answer} of 20 | {ab:.4f} | "
              f"{fmt(tot, 4)}{'' if tot is not None else ' (call cost N/A)'} |")

    print("\n## 3. Tipping points\n")
    # (a) 20b alone vs routing rule, moving number = cost of an error E
    d_calls = route.per_question - c20.per_question
    d_wrong = (c20.incorrect - route.incorrect) / N_QUESTIONS
    d_abst = (route.no_answer - c20.no_answer) / N_QUESTIONS
    e_star = (d_calls + d_abst * A) / d_wrong
    print("(a) gpt-oss-20b alone vs routing rule, moving number = cost of an error E")
    print(f"    calls per question: routing {route.per_question:.7f} - 20b {c20.per_question:.7f} = {d_calls:.7f} USD")
    print(f"    wrong answers: 20b {c20.incorrect} of 20, routing {route.incorrect} of 20 -> routing avoids "
          f"{c20.incorrect - route.incorrect} of 20; no answer: {c20.no_answer} vs {route.no_answer} of 20")
    print(f"    equal totals: {c20.incorrect - route.incorrect}/20 x E = {d_calls:.7f} + {d_abst:g} x {A:g}"
          f"  ->  E* = {e_star:.6f} USD per error")

    # (b) 120b alone vs routing rule: same wrong answers -> E cannot separate them; moving number = 20b price
    route_20b_part = sum(call_cost(r, prices[M20]) for case in ROUTE_TO_20B for r in by[(M20, case)])
    route_120b_part = route.known_cost - route_20b_part
    c120_same_cases = sum(call_cost(r, prices[M120]) for case in ROUTE_TO_20B for r in by[(M120, case)])
    factor = c120_same_cases / route_20b_part
    print("\n(b) gpt-oss-120b alone vs routing rule: both", c120.incorrect, "wrong and", c120.no_answer,
          "no answer of 20 -> E cannot change the decision; moving number = price of gpt-oss-20b")
    print(f"    the 10 F1/F3 questions cost {route_20b_part:.7f} USD with 20b and {c120_same_cases:.7f} USD with 120b"
          f" (the 10 age questions, {route_120b_part:.7f} USD, are the same in both)")
    print(f"    equal totals when the 20b price is multiplied by {factor:.3f} "
          f"(input {prices[M20][0] * factor:.3f} / output {prices[M20][1] * factor:.3f} USD per M tokens)")
    print(f"    saving of the routing today: {(c120.known_cost - route.known_cost) / N_QUESTIONS:.7f} USD per question "
          f"({(1 - route.known_cost / c120.known_cost) * 100:.1f} % of 120b alone)")

    print("\n## 4. 95 % Wilson intervals (n = 20)\n")
    print("| configuration | wrong x of 20 | observed | 95 % interval | no answer x of 20 | 95 % interval |")
    print("|---|---|---|---|---|---|")
    for c in configs:
        lo, hi = wilson(c.incorrect, N_QUESTIONS)
        alo, ahi = wilson(c.no_answer, N_QUESTIONS)
        print(f"| {c.name} | {c.incorrect} of 20 | {c.incorrect / 20:.0%} | {lo:.1%} to {hi:.1%} | "
              f"{c.no_answer} of 20 | {alo:.1%} to {ahi:.1%} |")

    print(f"\n## 5. Decision re-read at the upper bound (error {E:g} USD, abstention {A:g} USD)\n")
    for c in (route, c120, c20, q_day, q_td2):
        _, hi = wilson(c.incorrect, N_QUESTIONS)
        _, ahi = wilson(c.no_answer, N_QUESTIONS)
        calls = c.per_question
        obs = None if calls is None else calls + c.incorrect / 20 * E + c.no_answer / 20 * A
        up = None if calls is None else calls + hi * E + c.no_answer / 20 * A
        print(f"- {c.name}: error part {c.incorrect / 20 * E:.2f} USD observed -> {hi * E:.2f} USD at the upper "
              f"bound {hi:.1%}; total/q {fmt(obs, 4)} -> {fmt(up, 4)} USD "
              f"(no-answer upper bound {ahi:.1%} -> {ahi * A:.2f} USD)")
    _, hi_route = wilson(route.incorrect, N_QUESTIONS)
    print(f"\n- error rate at which the routing rule alone costs as much in errors as 1 abstention per question: "
          f"{A / E:.2%}; upper bound of the routing rule: {hi_route:.1%}")


if __name__ == "__main__":
    main()
