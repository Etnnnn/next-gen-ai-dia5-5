#!/usr/bin/env python3
"""TD 3, slides 1 and 2 (pair A): extract every figure shown on the slides from the repository files.

Run from the repository root (no network, no key):

    python td3/slides/slides_data.py      # writes td3/slides/slides-data.json

Inputs:
- td1/results/model-question-comparison-en.csv  (status of the 100 model-question cells, TD 1)
- td1/results/five-model-summary-en.csv          (sheet of the five models)
- vote-td2-2of3-vs-3of5.csv                      (decisions of the vote, TD 2)

The slide generator (build_slides_1_2.js) reads only the JSON written here, so every
figure on slides 1 and 2 comes from one of the three files above.
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "slides-data.json"

# Question families of TD 1 (reports/td1.md, "Model x family" table).
FAMILIES = [
    ("Period", ["C01", "C04", "C05", "C06", "C07", "C20"]),
    ("Product", ["C03", "C12", "C13", "C14"]),
    ("Age", ["C02", "C08", "C09", "C10", "C11"]),
    ("Combined (with age)", ["C15", "C16", "C17", "C18", "C19"]),
]
ORDER = [c for _, cs in FAMILIES for c in cs]

MODELS = [  # key in the comparison CSV, short label, access used in TD 1
    ("groq:openai/gpt-oss-120b", "gpt-oss-120b", "Groq free"),
    ("groq:openai/gpt-oss-20b", "gpt-oss-20b", "Groq free"),
    ("openrouter:dots-studio/dots-3-note-preview:free", "dots-3-note-preview", "OpenRouter :free"),
    ("groq:qwen/qwen3.8-27b", "qwen3.8-27b", "Groq free"),
    ("openrouter:cohere/north-mini-code:free", "north-mini-code", "OpenRouter :free"),
]

# Causes of failure, as classified in reports/td1.md ("Causes of failure, read from the traces").
CAUSES = [
    ("Filter selects the wrong customers", None, {"cohere": ["C08", "C11", "C15", "C19"], "qwen": ["C09", "C15", "C19"], "dots": ["C02", "C09"]}),
    ("Age window not shifted by 25 years", None, {"20b": ["C02", "C09", "C11"], "cohere": ["C16", "C17"]}),
    ("Year difference instead of completed age", None, {"cohere": ["C10"], "qwen": ["C10"], "dots": ["C10", "C17", "C18"]}),
    ("Invalid SQL (syntax error)", None, {"cohere": ["C02", "C09"], "dots": ["C19"]}),
    ("One-day error on the birthday", None, {"qwen": ["C16", "C17"]}),
]


def read(path):
    with open(ROOT / path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cells = read("td1/results/model-question-comparison-en.csv")
    status = {(r["model_id"], r["case_id"]): r["status"] for r in cells}
    assert len(status) == 100, len(status)

    grid = []
    for key, label, access in MODELS:
        row = [status[(key, c)] for c in ORDER]
        grid.append({"model": label, "access": access, "cells": row,
                     "correct": row.count("correct")})
    totals = Counter(status.values())

    short = {"20b": "groq:openai/gpt-oss-20b", "cohere": "openrouter:cohere/north-mini-code:free",
             "qwen": "groq:qwen/qwen3.8-27b", "dots": "openrouter:dots-studio/dots-3-note-preview:free"}
    causes = []
    for name, _, by_model in CAUSES:
        for m, cs in by_model.items():  # every classified cell is a failed cell of that model
            assert all(status[(short[m], c)] in ("incorrect", "sql_invalid") for c in cs), (name, m)
        n = sum(len(v) for v in by_model.values())
        causes.append({"cause": name, "count": n,
                       "cells": "; ".join(f"{m} {', '.join(cs)}" for m, cs in by_model.items())})
    # Cross-check: the classified failures are exactly the incorrect + sql_invalid cells.
    assert sum(c["count"] for c in causes) == totals["incorrect"] + totals["sql_invalid"]

    age_cases = set(FAMILIES[2][1] + FAMILIES[3][1])
    failed = [(m, c) for (m, c), s in status.items() if s in ("incorrect", "sql_invalid")]
    assert all(c in age_cases for _, c in failed)
    period_product = [s for (m, c), s in status.items() if c not in age_cases]

    summary = {r["model_id"]: r for r in read("td1/results/five-model-summary-en.csv")}
    sheet = []
    for key, label, access in MODELS:
        r = summary[key.split(":", 1)[1]]
        price = ("N/A" if r["input_usd_per_million"] == "N/A"
                 else f'{r["input_usd_per_million"]} / {r["output_usd_per_million"]}')
        sheet.append({
            "model": label,
            "provider": r["provider"],
            "index": r["public_index"] if r["public_index"] != "N/A" else "N/A",
            "paid_route": r["paid_route_same_model"] if r["paid_route_same_model"] != "N/A" else "none documented",
            "price": price,
            "price_date": r["price_date"],
            "access": access,
        })

    votes = {r["case_id"]: r for r in read("vote-td2-2of3-vs-3of5.csv")}

    def decision(text, ok):
        if text.startswith("abstain"):
            return "abstain"
        return "correct" if ok.strip("*") == "yes" else "wrong"

    vote_rows = {"2-of-3": [], "3-of-5": []}
    for c in ORDER:
        v = votes[c]
        vote_rows["2-of-3"].append(decision(v["vote_2of3"], v["ref_ok_2of3"]))
        vote_rows["3-of-5"].append(decision(v["vote_3of5"], v["ref_ok_3of5"]))
    vote_summary = {k: dict(Counter(v)) for k, v in vote_rows.items()}

    c10 = votes["C10"]
    ballots = dict(re.findall(r"(\w+)=([\w]+)", c10["ballots_5"]))

    data = {
        "order": ORDER,
        "families": [{"name": n, "cases": cs} for n, cs in FAMILIES],
        "grid": grid,
        "totals": dict(totals),
        "period_product_correct": f"{period_product.count('correct')}/{len(period_product)}",
        "failed_on_age": f"{len(failed)}/{len(failed)}",
        "causes": causes,
        "sheet": sheet,
        "votes": vote_rows,
        "vote_summary": vote_summary,
        "changed": [c for c in ORDER if votes[c]["changed"] == "yes"],
        "abstain": {k: [c for c, d in zip(ORDER, v) if d == "abstain"] for k, v in vote_rows.items()},
        "wrong": {k: [c for c, d in zip(ORDER, v) if d == "wrong"] for k, v in vote_rows.items()},
        "c10": {"ballots": ballots, "reference": c10["reference"]},
        "c19": {"ballots": dict(re.findall(r"(\w+)=([\w]+)", votes["C19"]["ballots_5"])),
                "reference": votes["C19"]["reference"]},
    }
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"written {OUT.relative_to(ROOT)}")
    print("totals", data["totals"], "| period+product", data["period_product_correct"],
          "| failures on age", data["failed_on_age"])
    print("vote", vote_summary, "| changed", data["changed"])


if __name__ == "__main__":
    main()
