#!/usr/bin/env python3
"""TD 3, Step 1 (pair A): the configuration table on the data of the day.

No network, no key. Reads the stored traces and the prices of the day, and writes
one line per configuration with the columns of configuration-comparison-en.csv.

    python td3/config_table.py                       # td3/configuration-table.csv
    python td3/config_table.py --modified            # td3/modified-case-table.csv
                                                     # (gpt-oss-120b withdrawn, HTTP 404)

Run from the root of the repository.

Inputs:
    traces-td1.csv               TD 1, 103 real attempts (5 models x 20 questions + 3 retries)
    td3/traces-day-model.csv     20 replayed lines of the day model (inclusionai/ling-3.0-flash-sante:free)
    td3/day-prices.csv           dated prices of the paid routes (prices of the day)
    reference-td1.csv            the twenty references (read only AFTER each decision)

Rules applied (assignment of TD 3, Step 1, and methode-cout-en.md):
- One call costs (input tokens x input price + output tokens x output price) / 1e6.
  Output = tokens_completion only: on the Groq routes the reasoning tokens are
  already inside tokens_completion, so tokens_reasoning is never added.
- A call that returned an answer is paid, even if the answer is wrong or invalid SQL.
- A call refused before any answer (HTTP 429, 404) stays in attempts, goes into
  access_failures, has no token counter and costs 0.
- A model with no dated paid route for the exact same model -> N/A, never 0. The
  configuration total is then N/A, and the known subtotal and the coverage
  (costed_attempts / known_usage_attempts) are written.
- The cost per question is divided by the 20 questions asked.
- Outcome of a single model: its last attempt on the question. A value equal to
  the reference is correct, another value is incorrect, no value (invalid SQL,
  not executed) is an abstention (no answer).
- Outcome of a quorum: Orchestrateur.vote_k_sur_n of skeleton-multi-llm-en.py
  (TD 2). Every member is queried on every question; a member with no value
  stays in n and does not vote.
- Routing rule (reports/td2/step3-routing-pair-C.md, atelier-routage.py): the
  first model of each family. F1 and F3 -> gpt-oss-20b; every age family -> gpt-oss-120b.
  Line 6 is the rule as it calls models (the "internal dashboard" column: no extra
  check). For a customer figure the rule adds a quorum on F1/F3 or a deterministic
  check on age families: see limitations.
"""
import argparse
import csv
import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
TD3 = ROOT / "td3"

M120 = ("groq", "openai/gpt-oss-120b")
M20 = ("groq", "openai/gpt-oss-20b")
QWEN = ("groq", "qwen/qwen3.8-27b")
COHERE = ("openrouter", "cohere/north-mini-code:free")
DOTS = ("openrouter", "dots-studio/dots-3-note-preview:free")
DAY = ("openrouter", "inclusionai/ling-3.0-flash-sante:free")
WITHDRAWN = M120  # modified case of the day

CASES = ["C%02d" % i for i in range(1, 21)]
FAMILY_OF = {}
for fam, cells in {
    "F1": ["C01", "C04", "C05", "C06", "C07", "C20"], "F2": ["C02", "C08", "C09", "C11"],
    "F2b": ["C10"], "F3": ["C03", "C12", "C13", "C14"], "F1+F2": ["C15"], "F2+F3": ["C16"],
    "F1+F2+F3": ["C17", "C19"], "F1+F2b": ["C18"],
}.items():
    for c in cells:
        FAMILY_OF[c] = fam


def rule_first_model(case):
    """Routing rule of TD 2: cheapest eligible model of the family."""
    return M20 if FAMILY_OF[case] in ("F1", "F3") else M120


def rule_next_model(case):
    """What the rule says when gpt-oss-120b is unavailable (step3-routing-pair-C.md):
    F2b and F1+F2b -> gpt-oss-20b; the other age families -> defer, else paid 120b,
    else abstain. Withdrawn model: no paid route either, so no next model (None)."""
    return M20 if FAMILY_OF[case] in ("F2b", "F1+F2b") else None


def load_vote():
    spec = importlib.util.spec_from_file_location("student_skeleton", ROOT / "skeleton-multi-llm-en.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return lambda proposals, k: module.Orchestrateur.vote_k_sur_n(None, proposals, k)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_prices():
    prices = {}
    for r in read_csv(TD3 / "day-prices.csv"):
        key = (r["provider"], r["model_id"])
        if r["input_usd_per_million"] in ("", "N/A"):
            prices[key] = None
        else:
            prices[key] = {"in": float(r["input_usd_per_million"]), "out": float(r["output_usd_per_million"]),
                           "date": r["price_date"], "source": r["price_source"]}
    return prices


def load_attempts(modified):
    """attempts[(provider, model)][case] = list of attempt rows, in chronological order."""
    attempts = {}
    for path in (ROOT / "traces-td1.csv", TD3 / "traces-day-model.csv"):
        for r in read_csv(path):
            attempts.setdefault((r["provider"], r["model_requested"]), {}).setdefault(r["case_id"], []).append(r)
    if modified:
        # Modified case: every question sent to the withdrawn model is one refused call.
        attempts[WITHDRAWN] = {c: [{"case_id": c, "provider": WITHDRAWN[0], "model_requested": WITHDRAWN[1],
                                    "value": "", "verdict": "not_executed", "http_status": "404",
                                    "tokens_prompt": "", "tokens_completion": "", "cost_native": "",
                                    "latency_ms": "", "nature": "modified case (HTTP 404)"}]
                               for c in CASES}
    return attempts


def answered(row):
    return row.get("http_status") == "200" and row.get("tokens_prompt", "") != ""


def value_of(row):
    """The value a model proposes: only an executed SQL with a value counts."""
    if row and row.get("verdict") in ("correct", "incorrect") and row.get("value", "") != "":
        return int(row["value"])
    return None


class Line:
    def __init__(self, name, panel, threshold, nature):
        self.name, self.panel, self.threshold, self.nature = name, panel, threshold, nature
        self.calls = []          # every attempt row actually sent
        self.outcomes = []       # (case, value or None)

    def add_calls(self, rows):
        self.calls.extend(rows)

    def row(self, prices, refs, trace_files, limitations):
        correct = sum(1 for c, v in self.outcomes if v is not None and v == refs[c])
        incorrect = sum(1 for c, v in self.outcomes if v is not None and v != refs[c])
        abstentions = sum(1 for c, v in self.outcomes if v is None)
        assert correct + incorrect + abstentions == 20, self.name
        access_failures = sum(1 for r in self.calls if not answered(r) and r.get("http_status") not in ("", None))
        usage = [r for r in self.calls if answered(r)]
        costed, subtotal, dates, sources = 0, 0.0, set(), set()
        for r in usage:
            p = prices.get((r["provider"], r["model_requested"]))
            if p is None:
                continue
            costed += 1
            subtotal += (int(r["tokens_prompt"]) * p["in"] + int(r["tokens_completion"]) * p["out"]) / 1e6
            dates.add(p["date"])
            sources.add(p["source"])
        complete = costed == len(usage)
        natives = [r.get("cost_native", "") for r in usage]
        groq_calls = sum(1 for r in usage if r["provider"] == "groq")
        or_calls = len(usage) - groq_calls
        evidence = []
        if or_calls:
            evidence.append("%d OpenRouter :free calls with cost_native = 0 in the trace" % or_calls)
        if groq_calls:
            evidence.append("%d Groq calls on the Groq Free plan (cost_native empty, 0 from the plan used, "
                            "TD 1 report: free plans, 21/10/2026)" % groq_calls)
        spend = sum(float(x) for x in natives if x not in ("",)) if natives else 0.0
        elapsed = sum(float(r["latency_ms"]) for r in self.calls if r.get("latency_ms")) / 1000
        return {
            "configuration": self.name,
            "panel": " | ".join("%s:%s" % m for m in self.panel),
            "threshold": self.threshold,
            "case_ids": "C01-C20",
            "nature": self.nature,
            "questions_submitted": 20,
            "correct": correct,
            "incorrect": incorrect,
            "abstentions": abstentions,
            "access_failures": access_failures,
            "attempts": len(self.calls),
            "known_usage_attempts": len(usage),
            "costed_attempts": costed,
            "input_tokens": sum(int(r["tokens_prompt"]) for r in usage),
            "output_tokens": sum(int(r["tokens_completion"]) for r in usage),
            "elapsed_seconds": round(elapsed, 1),
            "actual_spend_usd_ex_tax": "%.2f" % spend,
            "actual_spend_evidence": "; ".join(evidence) or "no answered call",
            "api_equivalent_usd_ex_tax": "%.6f" % subtotal if complete else "N/A",
            "known_subtotal_usd_ex_tax": "" if complete else "%.6f (coverage %d/%d)" % (subtotal, costed, len(usage)),
            "api_equivalent_per_question_usd_ex_tax": "%.8f" % (subtotal / 20) if complete else "N/A",
            "price_date": "; ".join(sorted(dates)) or "N/A",
            "price_source": "td3/day-prices.csv (%s)" % "; ".join(sorted(sources)) if sources else "td3/day-prices.csv: no dated paid route",
            "trace_file": trace_files,
            "limitations": limitations,
        }


def single(name, model, attempts, nature, trace):
    line = Line(name, [model], "1 of 1", nature)
    for c in CASES:
        rows = attempts.get(model, {}).get(c, [])
        line.add_calls(rows)
        line.outcomes.append((c, value_of(rows[-1]) if rows else None))
    return line


def quorum(name, panel, k, attempts, vote, nature):
    line = Line(name, panel, "%d of %d" % (k, len(panel)), nature)
    for c in CASES:
        props = []
        for m in panel:
            rows = attempts.get(m, {}).get(c, [])
            line.add_calls(rows)
            v = value_of(rows[-1]) if rows else None
            props.append(SimpleNamespace(provider=m[0], model_requested=m[1], value=v,
                                         verdict="executed" if v is not None else "error"))
        d = vote(props, k)  # never sees the reference
        line.outcomes.append((c, d["value"] if d["consensus"] else None))
    return line


def routing(attempts, modified):
    line = Line("6. routing rule of TD 2", [M20, M120], "first model of the family (no quorum)", "real")
    for c in CASES:
        model = rule_first_model(c)
        rows = attempts.get(model, {}).get(c, [])
        line.add_calls(rows)
        v = value_of(rows[-1]) if rows else None
        if modified and model == WITHDRAWN:
            nxt = rule_next_model(c)
            if nxt is not None:
                rows = attempts.get(nxt, {}).get(c, [])
                line.add_calls(rows)
                v = value_of(rows[-1]) if rows else None
            else:
                v = None  # deferral or abstention: no answer today
        line.outcomes.append((c, v))
    return line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modified", action="store_true", help="modified case of the day: gpt-oss-120b withdrawn")
    ap.add_argument("--out", help="output CSV path")
    args = ap.parse_args()

    vote = load_vote()
    prices = load_prices()
    attempts = load_attempts(args.modified)
    refs = {r["case_id"]: int(r["revenue_cents"]) for r in read_csv(ROOT / "reference-td1.csv")}
    td1, day = "traces-td1.csv", "td3/traces-day-model.csv"
    mod = " Modified case: gpt-oss-120b withdrawn, its calls are HTTP 404 refusals." if args.modified else ""

    lines = [
        (single("1. gpt-oss-20b alone", M20, attempts, "real", td1), td1,
         "One run at temperature 0 on 20 questions; paid Groq Developer route assumed to serve the same weights as the free route."),
        (single("2. gpt-oss-120b alone", M120, attempts, "real", td1), td1,
         "One run on 20 questions; reasoning tokens counted once (inside tokens_completion)." + mod),
        (single("3. day model alone (inclusionai/ling-3.0-flash-sante:free)", DAY, attempts, "replay", day), day,
         "Replayed lines: counters of the pilot run, not consumption of the day; no endpoint serves a paid route, so the API equivalent is N/A."),
        (quorum("4. 2-of-3 quorum of TD 2", [M120, COHERE, QWEN], 2, attempts, vote, "real"), td1,
         "Cohere has no documented paid route of the exact same model: total N/A. Qwen C16-C18 retries after HTTP 429 counted." + mod),
        (quorum("5. 2-of-3 quorum of the day", [M120, M20, DAY], 2, attempts, vote, "real + replay"), td1 + "; " + day,
         "Day model replayed and without paid route: total N/A, known subtotal = the two GPT-OSS members." + mod),
        (routing(attempts, args.modified), td1,
         "Rule as it calls models (F1/F3 -> 20b, age families -> 120b), internal-dashboard column: the customer column adds a 2-of-3 quorum on F1/F3 or a deterministic check on age families, not costed here." + mod),
        (quorum("7. 3-of-5 quorum of TD 1 (optional)", [M120, COHERE, QWEN, M20, DOTS], 3, attempts, vote, "real"), td1,
         "Cohere and Dots have no paid route: total N/A." + mod),
    ]
    out_rows = [line.row(prices, refs, trace, lim) for line, trace, lim in lines]
    out = Path(args.out) if args.out else TD3 / ("modified-case-table.csv" if args.modified else "configuration-table.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)
    for r in out_rows:
        print("%-62s correct %2d  wrong %2d  none %2d | attempts %3d  refused %2d  costed %3d/%-3d | API eq. %s  per q. %s  (subtotal %s) | spend %s"
              % (r["configuration"], r["correct"], r["incorrect"], r["abstentions"], r["attempts"],
                 r["access_failures"], r["costed_attempts"], r["known_usage_attempts"],
                 r["api_equivalent_usd_ex_tax"], r["api_equivalent_per_question_usd_ex_tax"],
                 r["known_subtotal_usd_ex_tax"] or "-", r["actual_spend_usd_ex_tax"]))
    print("written:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
