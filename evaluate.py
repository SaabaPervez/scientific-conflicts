"""Compare model outputs with the gold labels and build the results tables.

Conflict type is scored automatically. Claim match and explanation quality are scored by
hand in results/manual_scores.csv (created on the first run with empty cells):
    claim_correct      yes / partial / no
    explanation_score  1 (wrong) to 5 (as good as the gold explanation)

Writes:
    results/review.md   gold label next to every model answer, to help with manual scoring
    results/results.md  one row per pair and strategy, plus a per-strategy summary

Usage:
    python3 evaluate.py
"""
import csv
import glob
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(ROOT, "results")
SCORES_CSV = os.path.join(RESULTS, "manual_scores.csv")
STRATEGIES = ["zero_shot", "few_shot", "structured"]
FIELDS = ["pair_id", "strategy", "claim_correct", "explanation_score", "notes"]


def load_gold():
    gold = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "gold", "*.json"))):
        g = json.load(open(path))
        gold[g["pair_id"]] = g
    return gold


def load_outputs():
    outputs = {}
    for path in sorted(glob.glob(os.path.join(RESULTS, "outputs", "*", "*.json"))):
        o = json.load(open(path))
        outputs[(o["pair_id"], o["strategy"])] = o
    return outputs


def load_scores(keys):
    scores = {}
    if os.path.exists(SCORES_CSV):
        with open(SCORES_CSV) as fh:
            for row in csv.DictReader(fh):
                scores[(row["pair_id"], row["strategy"])] = row
    # Add a blank row for every new (pair, strategy) so the CSV is ready to fill in.
    for key in keys:
        scores.setdefault(key, {"pair_id": key[0], "strategy": key[1],
                                "claim_correct": "", "explanation_score": "", "notes": ""})
    with open(SCORES_CSV, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        for key in sorted(scores, key=order):
            writer.writerow({f: scores[key].get(f, "") for f in FIELDS})
    return scores


def order(key):
    pair_id, strategy = key
    return (pair_id, STRATEGIES.index(strategy) if strategy in STRATEGIES else 99)


def write_review(gold, outputs):
    lines = ["# Gold labels vs. model answers", ""]
    for pair_id, g in gold.items():
        lines += ["## %s: %s vs. %s" % (pair_id, g["paper_a"]["title"], g["paper_b"]["title"]), "",
                  "**Gold** (`%s`)" % g["conflict_type"], "",
                  "- Claim: " + g["conflicting_claim"],
                  "- Explanation: " + g["explanation"], ""]
        for strategy in STRATEGIES:
            o = outputs.get((pair_id, strategy))
            if not o:
                continue
            out = o.get("output")
            if out is None:
                lines += ["**%s**: PARSE ERROR - %s" % (strategy, o.get("parse_error")), ""]
                continue
            mark = "correct" if out["conflict_type"] == g["conflict_type"] else "WRONG"
            lines += ["**%s** (`%s`, type %s, model %s)" % (strategy, out["conflict_type"], mark, o["model"]), "",
                      "- Claim: " + out["conflicting_claim"],
                      "- Explanation: " + out["explanation"], ""]
    with open(os.path.join(RESULTS, "review.md"), "w") as fh:
        fh.write("\n".join(lines))


def write_results(gold, outputs, scores):
    rows = ["| Pair | Strategy | Gold type | Predicted type | Type correct | Claim correct | Explanation (1-5) |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    summary = {}
    for key in sorted(outputs, key=order):
        pair_id, strategy = key
        o, g, s = outputs[key], gold[pair_id], scores.get(key, {})
        predicted = o["output"]["conflict_type"] if o.get("output") else "parse error"
        correct = predicted == g["conflict_type"]
        rows.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            pair_id, strategy, g["conflict_type"], predicted, "yes" if correct else "no",
            s.get("claim_correct") or "-", s.get("explanation_score") or "-"))
        agg = summary.setdefault(strategy, {"n": 0, "type": 0, "claim": 0.0, "expl": []})
        agg["n"] += 1
        agg["type"] += correct
        agg["claim"] += {"yes": 1, "partial": 0.5}.get((s.get("claim_correct") or "").strip().lower(), 0)
        if (s.get("explanation_score") or "").strip():
            agg["expl"].append(float(s["explanation_score"]))

    lines = ["# Results", "", "Model: " + ", ".join(sorted({o["model"] for o in outputs.values()})), "", *rows, "",
             "| Strategy | Type accuracy | Claim correct (partial = 0.5) | Mean explanation score |",
             "| --- | --- | --- | --- |"]
    for strategy in STRATEGIES:
        if strategy not in summary:
            continue
        a = summary[strategy]
        mean = "%.1f" % (sum(a["expl"]) / len(a["expl"])) if a["expl"] else "-"
        lines.append("| %s | %d / %d | %g / %d | %s |" % (strategy, a["type"], a["n"], a["claim"], a["n"], mean))
    with open(os.path.join(RESULTS, "results.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    gold, outputs = load_gold(), load_outputs()
    if not outputs:
        raise SystemExit("No outputs found. Run: python3 run.py")
    scores = load_scores(outputs.keys())
    write_review(gold, outputs)
    write_results(gold, outputs, scores)
    print("\nWrote results/review.md, results/results.md; fill in results/manual_scores.csv and re-run.")


if __name__ == "__main__":
    main()
