# Regulatory Radar Widget

Reads the news feeds of 6 European financial regulators once a day (ESMA, ECB, EBA, AMF, BaFin, FCA) and keeps only the enforcement actions: a fine, a ban, a sentence or another sanction already decided.

- **Widget:** https://mithrandir108.github.io/regulatory-radar-widget/enforcement-widget.html
- **Type:** AI Workflow. 1 model step, everything else is code.
- **Model:** Qwen3.5-4B, an open model from Hugging Face (Apache 2.0). It runs on the free GitHub runner: no key, $0. The same code runs on Claude with `ANTHROPIC_API_KEY` & `MODEL`.

## How it works

1. Fetch the 6 feeds. 20 s limit per feed.
2. The model reads each new article once & fills a strict form: outcome, yes or no, summary.
3. The code checks the form, asks for a sanction word in the article, and drops any figure the article does not contain.
4. The 5 latest actions are published. No action, or a failed run: the last good widget stays online.

## 4 production invariants

| Invariant | Value |
|---|---|
| Strict timeout | 20 s per feed, 180 s per model call, 90 min per run |
| Validated output | Forced form, checked again in code |
| Token & cost cap | 60 articles, 300 output tokens each, 80,000 tokens per run |
| Structured log | JSON lines with `trace_id`. 1 line per run in `data/runs.jsonl`: error share, cost, tokens |

A run turns red when every feed fails, or when more than 20% of the articles get a model error.

## Run it

```bash
pip install -r requirements.txt
python -m unittest discover tests          # no key, no network
export MODEL=claude-haiku-5-5 ANTHROPIC_API_KEY=...
python enforcement_watch.py --dry-run      # writes to out/ only
python evals/run.py                        # 40 labelled articles x 3
```

## Evals

40 real articles that this widget published in 2026, labelled by hand: 20 decide the gate, 20 were kept aside. The gate: 0 look-alikes published & 9 of 10 real actions found. Put the label `run-evals` on a pull request to run them on the open model. Reports: `evals/reports/`.

## Limits

- The BaFin feed address answers 404 since at least Dec 29, 2026. 5 regulators are read until it is replaced. The run log names it in `feeds_failed`.
- The widget is a reading aid. Read the regulator's page before you act.
