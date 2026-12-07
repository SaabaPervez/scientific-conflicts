"""Run every prompting strategy on every paper pair and save the model's JSON answers.

Reads data/inputs/<pair_id>.json (made by fetch_papers.py) and prompts/<strategy>.txt.
Writes results/outputs/<strategy>/<pair_id>.json, containing the parsed answer, the raw
model text, the model name and the exact prompt sent.

Usage:
    python3 run.py                                   # Gemini (default), all strategies, all pairs
    python3 run.py --provider openai --model gpt-4o-mini
    python3 run.py --strategies zero_shot few_shot --pairs pair1
"""
import argparse
import datetime
import glob
import json
import os
import re

import llm

ROOT = os.path.dirname(os.path.abspath(__file__))
STRATEGIES = ["zero_shot", "few_shot", "structured"]
CONFLICT_TYPES = [
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
]


def read(*parts):
    with open(os.path.join(ROOT, *parts)) as fh:
        return fh.read().strip()


def paper_text(paper):
    return "Title: %s\nAbstract: %s" % (paper["title"], paper["abstract"])


def build_prompt(strategy, pair):
    template = read("prompts", strategy + ".txt")
    return (template
            .replace("{{CONFLICT_TYPES}}", read("prompts", "conflict_types.txt"))
            .replace("{{PAPER_A}}", paper_text(pair["paper_a"]))
            .replace("{{PAPER_B}}", paper_text(pair["paper_b"])))


def normalise_type(label):
    """Map variants such as 'Definition / scope mismatch' onto the six canonical labels."""
    key = re.sub(r"[^a-z]+", "_", str(label).lower()).strip("_")
    if key in CONFLICT_TYPES:
        return key
    keywords = {"contradict": 0, "method": 1, "replicat": 2, "definition": 3, "scope": 3,
                "effect": 4, "magnitude": 4, "outdated": 5}
    for word, index in keywords.items():
        if word in key:
            return CONFLICT_TYPES[index]
    return key  # left as is; evaluate.py will count it as wrong


def parse_json(text):
    """Parse the model's answer, tolerating code fences or text around the JSON object."""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise
        return json.loads(text[start:end + 1])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--provider", default="gemini", choices=sorted(llm.PROVIDERS))
    parser.add_argument("--model", default=None, help="model name; defaults depend on the provider (see llm.py)")
    parser.add_argument("--strategies", nargs="+", default=STRATEGIES, choices=STRATEGIES)
    parser.add_argument("--pairs", nargs="+", default=None, help="pair ids, e.g. pair1 pair3 (default: all)")
    parser.add_argument("--out-dir", default=os.path.join(ROOT, "results", "outputs"))
    args = parser.parse_args()

    input_paths = sorted(glob.glob(os.path.join(ROOT, "data", "inputs", "*.json")))
    if not input_paths:
        raise SystemExit("No inputs found. Run: python3 fetch_papers.py")
    pairs = [json.load(open(p)) for p in input_paths]
    if args.pairs:
        pairs = [p for p in pairs if p["pair_id"] in args.pairs]

    system = read("prompts", "system.txt")
    for strategy in args.strategies:
        os.makedirs(os.path.join(args.out_dir, strategy), exist_ok=True)
        for pair in pairs:
            prompt = build_prompt(strategy, pair)
            raw, model = llm.complete(args.provider, system, prompt, args.model)
            record = {
                "pair_id": pair["pair_id"],
                "strategy": strategy,
                "provider": args.provider,
                "model": model,
                "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
            }
            try:
                answer = parse_json(raw)
                record["output"] = {
                    "conflicting_claim": answer.get("conflicting_claim", ""),
                    "conflict_type": normalise_type(answer.get("conflict_type", "")),
                    "explanation": answer.get("explanation", ""),
                }
                record["full_answer"] = answer  # includes the structured analysis, if any
                status = record["output"]["conflict_type"]
            except (json.JSONDecodeError, AttributeError) as err:
                record["output"] = None
                record["parse_error"] = str(err)
                status = "PARSE ERROR"
            record["raw_response"] = raw
            record["prompt"] = {"system": system, "user": prompt}
            out_path = os.path.join(args.out_dir, strategy, pair["pair_id"] + ".json")
            with open(out_path, "w") as fh:
                json.dump(record, fh, indent=2, ensure_ascii=False)
            print("%-11s %-6s -> %s" % (strategy, pair["pair_id"], status))


if __name__ == "__main__":
    main()
