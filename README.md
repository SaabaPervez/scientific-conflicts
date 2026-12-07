# Detecting scientific conflicts with prompting

Assignment 1 of *Engineering with Generative AI* (Winter Semester 2026/27). An LLM reads the abstracts of two papers that disagree, then names the conflicting claim, classifies the conflict type and explains it. Three prompting strategies are compared against hand-written gold labels.

## Paper pairs

| Pair | Paper A | Paper B | Gold conflict type |
| --- | --- | --- | --- |
| pair1 | [Madaan et al. 2023, Self-Refine](https://arxiv.org/abs/2303.17651) | [Huang et al. 2023, LLMs Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) | methodological_disagreement |
| pair2 | [Kosinski 2023 (v1), Theory of Mind May Have Spontaneously Emerged in LLMs](https://arxiv.org/abs/2302.02083v1) | [Ullman 2023, LLMs Fail on Trivial Alterations to ToM Tasks](https://arxiv.org/abs/2302.08399) | contradictory_results |
| pair3 | [Kaplan et al. 2020, Scaling Laws for Neural Language Models](https://arxiv.org/abs/2001.08361) | [Hoffmann et al. 2022, Training Compute-Optimal LLMs](https://arxiv.org/abs/2203.15556) | effect_size_disagreement |

Gold labels, with section and table references, are in `data/gold/`.

**Report:** [report/report.pdf](report/report.pdf) (two pages; source `report/report.html`, rebuilt with `report/build_pdf.sh`).
**Model used for the reported results:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic), called through the Claude Code CLI on 8 December 2026.

## Layout

```
data/gold/pairN.json        gold labels (one per pair)
data/inputs/pairN.json      exact title + abstract text given to the model (made by fetch_papers.py)
prompts/system.txt          shared system prompt
prompts/conflict_types.txt  the six conflict types, inserted into every prompt
prompts/zero_shot.txt       strategy 1: direct instruction
prompts/few_shot.txt        strategy 2: one worked example (LK-99, not a test pair)
prompts/structured.txt      strategy 3: extract and compare evidence before answering
fetch_papers.py             downloads abstracts (and PDFs with --pdfs) from arXiv
run.py                      runs strategies x pairs, writes results/outputs/<strategy>/<pair>.json
evaluate.py                 scores outputs, writes results/results.md and results/review.md
llm.py                      small clients for Gemini, OpenAI-compatible APIs, Anthropic and the Claude Code CLI
```

## How to run

Requires Python 3.9 or newer; no packages to install (standard library only).

```bash
# 1. Abstracts are already in data/inputs/. To re-download them (and the PDFs for Assignment 2):
python3 fetch_papers.py --pdfs

# 2. Run all strategies on all pairs. The committed results used Claude Opus 5.5 through the
#    Claude Code CLI (needs `claude` installed and logged in; no API key):
python3 run.py --provider claude-cli --model claude-opus-5-5
#    Or use an API key for another provider (temperature 0):
export GEMINI_API_KEY=...            # free key: https://aistudio.google.com/apikey
python3 run.py                       # default: --provider gemini --model gemini-2.5-flash
#   or: export OPENAI_API_KEY=...;    python3 run.py --provider openai --model gpt-4o-mini
#   or: export ANTHROPIC_API_KEY=...; python3 run.py --provider anthropic --model claude-haiku-5-5
#   Any OpenAI-compatible API (Groq, OpenRouter, Ollama): also set OPENAI_BASE_URL.

# 3. Score
python3 evaluate.py                  # writes results/results.md, results/review.md, results/manual_scores.csv
#    fill in claim_correct (yes/partial/no) and explanation_score (1-5) in results/manual_scores.csv
python3 evaluate.py                  # re-run to put the manual scores into results/results.md
```

`python3 run.py --provider mock --out-dir /tmp/mock` tests the code path without an API key; its answers are placeholders, not results.

The Claude Code CLI does not expose temperature, so `claude-cli` runs use the model's default sampling; repeated runs may differ slightly. The outputs in `results/outputs/` are the ones reported.

Each output file stores the parsed answer (`output`), the full answer (for the structured strategy this includes the per-paper extraction), the raw model text, the model name, a timestamp and the exact prompt sent.
